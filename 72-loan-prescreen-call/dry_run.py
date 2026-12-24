"""Test prescreen_loan.py for free, against a pretend Timbre and Prisma service. No credits, no network.

    python dry_run.py prescreen_loan.py call --no-llm --out out/test
    python dry_run.py selftest

The first line takes the sample calls. The second checks what callers may say (ID numbers, half a yes, weekly
amounts) and what can go wrong (a file open in Excel, a call that fails), and prints one line for each group.

Instead of a voice, the pretend Timbre service sends back a quiet beep whose length grows
with the text (about 0.08 s per character, like a real voice). Instead of listening, the
pretend Prisma service returns what Prisma heard in each sample recording on a real run,
saved in sample_evon_turns.json. Any other recording is "heard" as a fixed Hindi sentence
("this is a sample dry-run transcript"), which the rules can't use, so the bot asks again.

Evon (the AI that fills in the calculator tool) is not pretended. Add --no-llm, so its
answers saved in sample_evon_turns.json are replayed instead. The number checks, the
read-back, the yes or no and the calculator are the real ones.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many characters a real run would bill.
"""

from __future__ import annotations

import io
import json
import math
import os
import re
import runpy
import shutil
import struct
import sys
import tempfile
import wave
from pathlib import Path

import requests

SECONDS_PER_CHAR = 0.08  # measured on live Timbre 3 audio (Hindi)
DRY_RUN_TRANSCRIPT = "यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।"  # what fake Prisma (speech-to-text) returns
LOG: list[dict] = []
HEARD: dict[tuple[str, str], str] = {}  # (caller, recording) -> what Prisma heard on a real run


class FakeResponse:
    status_code = 200

    def __init__(self, content: bytes, payload: dict | None = None):
        self.content = content
        self.payload = payload
        self.text = ""

    def json(self) -> dict:
        if self.payload is None:
            raise ValueError("not JSON")
        return self.payload


def fake_wav(text: str, cfg: dict, speed: float) -> bytes:
    """A beep as long as the line would take to say, in the format the script asked for."""
    rate = cfg.get("sample_rate", 48000)
    seconds = max(0.3, len(text) * SECONDS_PER_CHAR / speed)
    n = int(rate * seconds)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(cfg.get("num_channels", 1))
        w.setsampwidth(cfg.get("sample_width", 2))
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(800 * math.sin(i / 20))) for i in range(n)))
    data = bytearray(buf.getvalue())
    # The real API writes an "unknown length" header; copy that so the header fix gets tested too.
    data[4:8] = data[40:44] = struct.pack("<I", 0xFFFFFFFF)
    return bytes(data)


def fake_audio(body: dict) -> bytes:
    cfg = body.get("audio_config", {})
    if cfg.get("container") in {"wav", "raw", None}:
        wav = fake_wav(body.get("text", ""), cfg, body.get("speed", 1.0))
        return wav[44:] if cfg.get("container") == "raw" else wav  # raw: headerless 16-bit PCM
    return b"OggS-fake-audio"  # other formats: opaque bytes are enough


def fake_post(url, headers=None, json=None, timeout=None, stream=False, data=None, files=None, **_):
    if "/stt/" in url:  # Prisma speech-to-text: the recording's script if make-sample saved one
        form = dict(data or {})
        LOG.append({"url": url, "form": form, "files": sorted((files or {}).keys())})
        language = str(form.get("language_code", "hi-IN")).split(",")[0]
        audio = Path(getattr(((files or {}).get("audio_file") or ("", None))[1], "name", ""))
        transcript = HEARD.get((audio.parent.name, audio.name), DRY_RUN_TRANSCRIPT)
        return FakeResponse(b"", {"success": True, "transcript": transcript,
                                  "model": form.get("model", "prisma-v3.0"),
                                  "detected_language_code": language if language != "indic-auto" else "hi-IN"})
    body = json or {}  # Timbre 3 text-to-speech: a beep instead of a voice
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_audio(body))


# ---------------------------------------------------------------------------
# selftest: things callers say and things that go wrong, checked one by one. Free, no network
# ---------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
# One turn, or two turns with | between them. No digit or digit word of the secret may be left.
SECRETS = """मेरा ओ टी पी है 4821।
OTP four eight two one
ओटीपी है चार आठ दो एक
ओ.टी.पी. है 4 8 2 1
O.T.P. is 4821
o t p 482156
4821 मेरा ओटीपी है
चार आठ दो एक, यही ओटीपी है
ओटीपी है अड़तालीस इक्कीस
ओटीपी जो अभी आया है वह है चार हज़ार आठ सौ इक्कीस
ओटीपी डबल चार दो एक
ओटीपी 4,821
my otp is forty eight twenty one
मेरा पिन 4821 है
पी आई एन है चार आठ दो एक
my PIN number is 4 8 2 1
सी वी वी 482
सीवीवी चार आठ दो
CVV four eight two
यू पी आई पिन 482156 है
UPI PIN है चार आठ दो एक पाँच छह
यूपीआई पिन 4821
पैन नंबर ABCPK4821F
पी ए एन है ए बी सी पी के 4 8 2 1 एफ
मेरा पैन नंबर ए बी सी पी के चार आठ दो एक एफ है
A B C P K 4 8 2 1 F
आधार नंबर है 4821 5678 9012
मेरा आधार नंबर है चार आठ दो एक, पाँच छह सात आठ, नौ शून्य एक दो।
aadhaar card four eight two one five six seven eight nine zero one two
मेरा पासवर्ड है राहुल4821
password is rahul4821
पासवर्ड चार आठ दो एक
खाते का नंबर 4821567 है
अकाउंट नंबर है चार आठ दो एक पाँच छह
account number is 48215678
कार्ड के आखिरी चार अंक 4821
कार्ड नंबर 4821 5678 9012 3456
मेरा नंबर 4821567890 है
मेरा ओटीपी है|4821
मेरा ओ टी पी है|चार आठ दो एक
ओटीपी है चार आठ|दो एक
मेरा ओटीपी आया है|4,821
मेरा ओ|टी पी है 4821
आधार नंबर है|4821 5678 9012
कार्ड का नंबर है|चार आठ दो एक पाँच छह सात आठ
4821|यह मेरा ओटीपी है
4,821, यह ओटीपी है।
ओटीपी बताऊँ?|जी, 4,821
4821 यह वेरिफिकेशन कोड आया है
महीने के 45,000 रुपये, और ओटीपी है 4821
ओटीपी 4821 पचास हज़ार कमाता हूँ
ओटीपी 4821 महीने के 45,000 रुपये
आधार 4821 5678 9012 है, कमाई पचास हज़ार महीना""".splitlines()
# The same, with other numbers. After => the parts that must be gone.
MORE_SECRETS = """मेरा ओटीपी 4821 है => 4821
ओटीपी चार आठ दो एक => चार आठ दो एक
otp hai 482913 => 482913
OTP is 4 8 2 9 1 3 => 4 8 2 / 9 1 3
मेरा आधार नंबर 2345 6789 0123 है => 2345 / 6789 / 0123
आधार दो तीन चार पाँच छह सात आठ नौ शून्य एक दो तीन => पाँच छह / शून्य
mera aadhaar 234567890123 => 234567890123
234567890123 => 234567890123
मेरा पैन ABCDE1234F है => ABCDE / 1234
ए बी सी डी ई एक दो तीन चार एफ => एक दो तीन / सी डी
pan card number is abcde 1234 f => abcde / 1234
पैन कार्ड नंबर ए बी सी पी के वन टू थ्री फोर एल => वन टू / सी पी
मेरा पिन 4567 है => 4567
यूपीआई पिन पैंतालीस सड़सठ => पैंतालीस / सड़सठ
एटीएम का पिन 1234 => 1234
कार्ड नंबर 4111 1111 1111 1111 => 1111
4111111111111111 => 4111111111111111
कार्ड के पीछे के तीन नंबर 123 => 123
सीवीवी 737 है => 737
cvv seven three seven => seven three
खाता नंबर 50100234567890 => 50100234567890
अकाउंट नंबर पाँच शून्य एक शून्य शून्य दो तीन चार पाँच => शून्य एक
मेरा अकाउंट है 50100 234567 => 50100 / 234567
मेरा मोबाइल नंबर 9876543210 => 9876543210
नौ आठ सात छह पाँच चार तीन दो एक शून्य => सात छह
पासवर्ड है sunita123 => sunita123
पासवर्ड सुनीता एट वन टू थ्री => वन टू
ओटीपी आया है|482913 => 482913
ओटीपी आया है|हाँ|482913 => 482913
मेरा कोड आया है 482913 => 482913
मैसेज में नंबर आया है 482913 => 482913
वन टाइम पासवर्ड 5566 => 5566
ओ टी पी फोर एट टू वन => फोर एट
आधार के आखिरी चार अंक 0123 => 0123
कमाई पचास हज़ार है और ओटीपी 4821 => 4821
ओटीपी 4821 और कमाई पचास हज़ार महीना => 4821
डेबिट कार्ड 4111-1111-1111-1111 एक्सपायरी 12/27 => 1111 / 12/27
४८२१ मेरा ओटीपी है => ४८२१
मेरा ओटीपी ४८२१ है => ४८२१
ओटीपी डबल फोर टू वन => फोर टू
ओटीपी अड़तालीस इक्कीस => अड़तालीस / इक्कीस
ओटीपी है चार हज़ार आठ सौ इक्कीस => चार हज़ार आठ
ओटीपी 4,821 => 4,821
पिन कोड 560001 => 560001
आधार कार्ड पर लिखा है 2345-6789-0123 => 2345
mera pin char paanch chhe saat => char paanch
mera otp chaar aath do ek hai => aath do
खाता संख्या 12345678901 आईएफएससी HDFC0001234 => 12345678901
ओटीपी चौबीस पैंसठ है मेरा => पैंसठ
यूपीआई पिन है मेरा 9 8 7 6 => 9 8 7
ओटीपी 48 29 13 => 48 29
ओटीपी नंबर बता रहा हूँ 4821 => 4821
आधार 2345 6789|0123 => 2345 / 0123
आधार नंबर है 2345|6789|0123 => 6789 / 0123
सीवीसी 737 => 737
एमपिन 4455 => 4455
m-pin 4455 => 4455
सिक्योरिटी कोड 737 => 737
वेरिफिकेशन कोड 482913 आया => 482913
क्रेडिट कार्ड का नंबर चार एक एक एक एक एक एक एक => एक एक एक
पेन कार्ड ABCDE1234F => 1234
पासबुक नंबर 001234567 => 001234567
वोटर आईडी ABC1234567 => 1234567
आधार नंबर टू थ्री फोर फाइव सिक्स सेवन एट नाइन => फोर फाइव
ओटीपी चार आठ दो एक महीने का => चार आठ
पिन 4821 रुपये => 4821
कार्ड के पीछे 123 लिखा है => 123
कार्ड के पीछे तीन नंबर हैं 737 => 737
कार्ड के पीछे वाला नंबर 737 है => 737
कार्ड के पीछे लिखा है 737 => 737
मैसेज में 482913 आया है => 482913
जो नंबर आया है वो 482913 है => 482913
नंबर आया है 482913 => 482913
मोबाइल पर नंबर आया 482913 => 482913
मोबाइल पर आया है 482913 => 482913
एसएमएस आया है 4829 => 4829
आधार आख़िरी चार अंक 4829 => 4829
आधार के लास्ट फोर डिजिट 4829 => 4829
ओटीपी अभी अभी आया 482913 => 482913
ओटीपी शायद 4829 है => 4829
ओटीपी मेरे फोन पर आया है चार आठ दो नौ => आठ दो
मेरे पैन का नंबर है ए बी सी डी ई 1234 एफ => 1234
पैन ABCDE 1234F => 1234
खाता नंबर है 1234 5678 90 => 1234 / 5678
अकाउंट नंबर मेरा एसबीआई का 30211 => 30211
खाता नंबर एसबीआई वाला 30211456 => 30211456
कार्ड की एक्सपायरी 12/27 => 12
एक्सपायरी डेट बारह सत्ताईस => सत्ताईस
ट्रांजैक्शन पिन 8899 => 8899
नेट बैंकिंग का पासवर्ड राम एट 123 => 123
पासवर्ड राम123 है => 123
जन्म तारीख 12 05 1985 => 12 / 05 / 1985
लोन अकाउंट नंबर 4455667 => 4455667
मेरा आधार दो हज़ार तीन सौ पैंतालीस => तीन सौ
4111 1111 => 4111 / 1111
कमाई 45000, पिन 4829 => 4829
पिन 4829, कमाई 45000 => 4829
पिन चार हज़ार आठ सौ उनतीस => आठ सौ
स्क्रीन पर 7391 दिख रहा है => 7391
बैंक वालों ने 739164 भेजा => 739164
ओटीपी चाहिए क्या|हाँ जी|रुकिए|739164 => 739164
मैसेज आया है|7391 => 7391
एसएमएस देखता हूँ|सात हज़ार तीन सौ इक्यानवे => सात हज़ार
मेरा ओटीपी है|48|21 => 48 / 21
जो आया था उसमें 4500 लिखा है => 4500
मैसेज में नंबर आया है|हाँ|482913 => 482913""".splitlines()
# Turns with a real amount or time: nothing may be hidden.
AMOUNTS = """महीने के 45,000 रुपये
पचास हज़ार महीना
45000
5500
मुझे ढाई लाख रुपये चाहिए, तीन साल के लिए
तीन चार लाख
दो तीन साल से
मेरे अकाउंट में 45,000 आते हैं
खाते में 45000 रुपये आते हैं
क्रेडिट कार्ड की किस्त 3,500 रुपये महीना है
कार्ड का बिल पाँच हज़ार आता है
मैं कार्ड छापने का काम करता हूँ, पाँच साल से
इस आधार पर पचास हज़ार कमाता हूँ
ओटीपी नहीं बताऊँगा, कमाई पचास हज़ार महीना है
मैं 2019 से काम कर रहा हूँ
एक करोड़ रुपये
40000-50000
ओटीपी नहीं दूँगा|45,000 रुपये
ओटीपी 4821|पचास हज़ार महीना
ओटीपी 4821|45000
मेरा पैन कार्ड नहीं है|तीन साल
पासवर्ड नहीं बताऊँगा|3500
45,000 रुपये, ओटीपी नहीं दूँगा
45,000, ओटीपी नहीं दूँगा
I pay about 4500 a month
pin nahi bataunga|five lakh rupees
मेरी कमाई पचास हज़ार रुपये महीना है
पचपन हज़ार
मुझे 2,50,000 का लोन चाहिए
ढाई लाख चाहिए तीन साल के लिए
36 महीने
तीन साल
मैं 45 साल का हूँ
मेरी उम्र पैंतालीस साल है
2019 से काम कर रहा हूँ
मेरे पास आधार और पैन कार्ड दोनों हैं
आधार कार्ड है मेरे पास, कमाई 45000 रुपये
क्रेडिट कार्ड की किस्त 3500 रुपये है
क्रेडिट कार्ड का बिल पाँच हज़ार जाता है
खाते में 45000 आते हैं
मेरे अकाउंट में हर महीने 45000 रुपये आते हैं
बैंक अकाउंट में पचास हज़ार सैलरी आती है
बाइक की ईएमआई 3500 है
दो ईएमआई हैं तीन हज़ार और दो हज़ार
नहीं 45 नहीं 55 हज़ार
साल के छह लाख रुपये
3.5 लाख
साढ़े तीन लाख
हाथ में 32500 आते हैं
कार्ड का लोन दो लाख का है
फोन की किस्त 1500 रुपये
मोबाइल की ईएमआई 1500 है
एक दो साल से
पाँच छह साल
बारह हज़ार पाँच सौ
पिछले 5 साल से दुकान चलाता हूँ
कमाई 45000 और किस्त 3500
सैलरी 45000 रुपए अकाउंट में आती है
10 लाख चाहिए 60 महीने
1000000
250000
दस लाख
मुझे ₹300000 चाहिए
मैंने कार्ड पर 20000 का सामान लिया है उसकी 2000 किस्त
डाकघर में नौकरी, 18 महीने से
पैन कार्ड है मेरे पास|250000
आधार देना पड़ेगा क्या|36 महीने
ओटीपी नहीं दूँगा|32500
मोबाइल की दुकान है 8 साल से
फोन की दुकान है 2015 से, कमाई 32500
कार्ड छापने का काम है, 32500 कमाता हूँ
कार्ड छापने का काम है 120 महीने से
खाते में 32500 क्रेडिट होता है
अकाउंटेंट हूँ, 32500
एक एक साल
दो तीन चार लाख
यूपीआई से 32500 आते हैं
यूपीआई से 500 रोज़
पेन की फैक्ट्री में 5 साल से
पान की दुकान है, 32500 हर महीने
कोड लिखता हूँ, 85000 मिलते हैं
कार्ड का 12500 देना है
खाते में लगभग 32,500
कार्ड नंबर नहीं दूँगा, 36 महीने
बैंक अकाउंट में 28750 आता है
फोन नंबर बाद में दूँगा, 32500 कमाई है
12500 और 18000
इस आधार पर 32500
3,457 रुपये
कमाई 45,750 है
मैं मोबाइल रिपेयर करता हूँ, 25000 कमाता हूँ""".splitlines()
# After an OTP, an answer to "in how many years?" still gets through.
TERMS = ["36", "तीन", "ओटीपी 4821|36", "ओटीपी 4821|तीन", "ओटीपी नहीं दूँगा|36", "पैन कार्ड है मेरे पास|तीन साल"]
START = {  # what the bot does with an answer to "may I start?"
    "yes": ["हाँ हाँ, क्यों नहीं।", "हाँ, कोई दिक्कत नहीं", "कोई बात नहीं, पूछिए", "हाँ, पूछिए ना", "हाँ, लेकिन जल्दी कीजिए", "क्यों नहीं", "जी, बोलिए ना",
            "कोई दिक्कत नहीं है", "ठीक है, शुरू करो", "ज़रूर, पूछिए", "yes, no problem", "sure, why not", "हाँ जी, बिल्कुल", "हाँ ना", "मुझे कोई परेशानी नहीं है, पूछिए"],
    "maybe": [
        "नो प्रॉब्लम", "नो प्रॉब्लम पूछिए", "नो इश्यू", "नहीं नहीं पूछिए", "हाँ कोई बात नहीं", "जी कोई बात नहीं", "कोई बात नहीं",
        "नहीं कोई बात नहीं पूछिए", "कोई तकलीफ नहीं", "नहीं चलेगा पूछिए", "मुझे कोई आपत्ति नहीं है", "मुझे कोई आपत्ति नहीं", "कोई ऐतराज़ नहीं",
        "नहीं कोई समस्या नहीं है", "नहीं कोई परेशानी नहीं", "कोई टेंशन नहीं", "कोई प्रॉब्लम नहीं", "हाँ दिक्कत नहीं है", "दिक्कत नहीं है",
        "दिक्कत नहीं", "मना नहीं है", "मना थोड़ी है पूछिए", "कोई हर्ज नहीं", "नहीं भाई पूछो", "जी नहीं कोई दिक्कत नहीं", "परेशानी नहीं है",
        "क्यों नहीं", "क्यूँ नहीं", "हाँ क्यूं नहीं", "हाँ मुझे पता नहीं लोन मिलेगा या नहीं", "नहीं नहीं बोलिए बोलिए", "हाँ", "जी हाँ",
        "हाँ हाँ पूछिए", "जी पूछिए", "हाँ शुरू कीजिए", "ठीक है", "हाँ जी बोलिए", "हाँ क्यों नहीं", "कोई बात नहीं पूछ लीजिए", "जी बिल्कुल", "ओके",
        "यस", "हाँ जल्दी कीजिए", "हाँ मुझे लोन चाहिए", "जी मुझे लोन लेना है", "पूछो", "हाँ भाई पूछो", "हाँ जी कोई प्रॉब्लम नहीं",
        "नहीं कोई दिक्कत नहीं", "haan", "haan ji puchiye", "yes", "yes go ahead", "ok", "sure", "हाँ मगर ज़्यादा टाइम नहीं है",
        "हाँ ज्यादा समय मत लेना", "कर लीजिए", "हां जी शुरू करो", "मैं तैयार हूँ", "चलिए", "जी", "हम्म हाँ"],  # start or ask again, never the end
    "unclear": ["हाँ?", "हाँ, एक मिनट रुकिए", "कौन बोल रहा है?", "आवाज़ नहीं आ रही", "मुझे समझ नहीं आया", "नहीं नहीं, पूछिए", "जल्दी पूछिए, टाइम नहीं है", "हाँ। नहीं।", "हाँ, बाद में", "कोई बात नहीं", "हेलो", ""],
    "no": ["नहीं", "बिल्कुल नहीं", "जी नहीं", "नहीं, धन्यवाद", "मुझे नहीं चाहिए", "अभी नहीं", "मत पूछिए", "रहने दीजिए", "no", "not interested", "मेरे पास टाइम नहीं है", "नहीं भाई नहीं", "जी नहीं चाहिए", "I am not interested",
           "मुझे मशीन से बात नहीं करनी, फ़ोन बंद करो"]}
NOT_A_YES = [
    "हाँ हाँ, क्यों नहीं", "हाँ, कोई दिक्कत नहीं", "हाँ शायद", "हाँ, लेकिन लोन कम है", "हाँ?", "हो सकता है", "हाँ, हो सकता है", "कुछ सही है",
    "ठीक ही होगा", "सही कर दीजिए", "लगभग सही है", "हाँ, पर रुकिए", "पूछिए ना", "हम्म", "पता नहीं", "हाँ लेकिन कमाई गलत है",
    "हाँ पर किस्त चार हज़ार है", "करीब करीब सही है", "हाँ थोड़ा गलत है", "नहीं", "सही नहीं है", "हाँ सही नहीं है", "गलत", "हाँ एक मिनट",
    "हाँ क्या बोला", "फिर से बोलिए", "ठीक है पर लोन तीन लाख", "हाँ लोन तीन लाख का", "सब सही है बस कमाई साठ हज़ार है", "सही तो है पर",
    "हाँ सुन रहा हूँ", "मुझे नहीं पता", "हाँ होगा", "haan lekin galat hai", "yes but income is wrong", "not correct", "हाँ किस्त नहीं है", "हाँ मगर",
    "हाँ बोलिए", "क्या यह सही है", "हाँ सही है क्या", "सही है या नहीं", "हाँ सब सही है लेकिन तीन साल नहीं पाँच साल", "आप बताइए", "हाँ वैसे तो",
    "सब सही नहीं", "कुछ कुछ", "हाँ रुकिए", "सही है ना", "हाँ जो आप कहें", "इतना नहीं", "हाँ पूछिए", "जी बताइए", "हाँ बताओ", "हाँ शुरू कीजिए",
    "हाँ तो", "सही जानकारी दीजिए", "सही जानकारी बताइए", "सही सही बताइए", "ठीक से बोलिए", "सही बोलिए", "हाँ जी बोलिए ना", "हाँ मैडम", "हाँ सर बोलिए",
    "जी सर", "हाँ बात कीजिए", "जी शुरू करें", "सही करिए", "इसे सही कीजिए", "इसे ठीक से करो", "हाँ सब बताइए", "सब कुछ ठीक कर दीजिए",
    "कमाई सही कर दीजिए", "हाँ मैं", "हाँ मेरी जानकारी", "हाँ यह क्या है", "go ahead", "okay go ahead", "right start", "ठीक ठीक बताइए", "हाँ जी पूछो",
    "हाँ हाँ बोलो", "सही बात पूछिए", "सब सही तो है ना", "सही हो", "हाँ हो", "बिल्कुल बोलिए", "सही होगा", "ठीक ठाक है", "जी हाँ?"]
A_YES = [
    "हाँ", "जी हाँ", "हाँ सही है", "हाँ सब सही है", "बिल्कुल सही", "जी सब ठीक है", "सही है", "जी", "हाँ जी सही है", "एकदम सही", "हाँ बिल्कुल ठीक है",
    "ठीक है", "हाँ जी सब सही बताया", "यस सही है", "जी हाँ बिल्कुल सही है आगे बढ़िए", "हां यही है", "हाँ हाँ सही है", "haan sahi hai", "yes correct",
    "yes"]
JOBS = ["मैं मैनेजर हूँ", "मैं एजेंट हूँ", "मैनेजर हूँ", "मैनेजर", "मैं बीमा एजेंट हूँ, तीन साल से", "मैं मैनेजर हूँ, मुझे लोन चाहिए", "बैंक मैनेजर की नौकरी", "I am a manager",
        "मैं एक अधिकारी हूँ", "एजेंट का काम करता हूँ"]
PEOPLE = ["मुझे इंसान से बात करनी है", "इंसान", "मैनेजर से बात कराइए", "एजेंट से जोड़ दीजिए", "मशीन नहीं, इंसान चाहिए", "कोई इंसान है क्या?", "I want to talk to a manager", "connect me to an agent",
          "मैं मैनेजर हूँ, लेकिन मुझे इंसान से बात करनी है"]
NOT_MONTHLY = {  # question: answers that are not a monthly figure
    "emi": [
        "हर हफ्ते पाँच सौ रुपये भरता हूँ", "हफ्ते के 500 रुपये", "रोज़ सौ रुपये देता हूँ", "500 रुपये प्रतिदिन", "हर पंद्रह दिन में दो हज़ार",
        "तिमाही छह हज़ार जाती है", "हर तीन महीने में 6,000 रुपये", "तीन महीने में छह हज़ार", "साल के साठ हज़ार किस्त है", "सालाना 60,000",
        "500 rupees weekly", "छमाही दस हज़ार", "हर सोमवार पाँच सौ रुपये", "महीने में दो बार हज़ार रुपये", "हफ्ते में एक बार पाँच सौ",
        "दो महीने का छह हज़ार", "हर दूसरे महीने चार हज़ार", "दो हज़ार हर पंद्रह दिन", "बारह हज़ार एक क्वार्टर में", "पखवाड़े के दो हज़ार",
        "हर हफ्ते 500 जाते हैं", "हफ्ते के 1000 रुपये", "हफ़्ते में एक बार 800 रुपये", "साप्ताहिक किस्त 1200 है", "रोज़ 100 रुपये देता हूँ",
        "रोज के सौ रुपये", "डेली 200 कलेक्शन वाला आता है", "दिन के 150 रुपये", "प्रतिदिन 300", "तीन महीने में 6000 देता हूँ",
        "हर तीन महीने में छह हज़ार", "तीन महीने का 6000", "तिमाही 6000", "छह महीने में 12000", "हर छह महीने पर बारह हज़ार", "छमाही 12000 रुपये",
        "साल में एक बार 24000", "साल के 24000 देता हूँ", "सालाना 24000", "सालाना किस्त चौबीस हज़ार", "हर पंद्रह दिन में 1500", "पंद्रह दिन के 1500",
        "पखवाड़े के 1500", "महीने में दो बार 1500", "महीने में दो बार जाती है 1500 की", "हर सोमवार 500 रुपये", "500 रुपये हफ्ता", "500 वीकली",
        "500 पर वीक", "500 per week", "सात दिन में 500 जाते हैं", "हर आठवें दिन 500", "हफ्ते हफ्ते 500", "दो महीने में एक बार 4000",
        "दो महीने में 4000", "हर दूसरे महीने 4000", "दो दो महीने में 4000", "एक महीना छोड़कर 4000", "क्वार्टरली 6000", "क्वॉर्टर में 6000",
        "सीज़न में 12000", "फसल पर 12000 देते हैं", "हर फसल पर 12000", "ईयरली 24000", "इयरली 24000 रुपये", "साल भर में 24000",
        "साल भर का चौबीस हज़ार", "बरस के 24000", "हाफ ईयरली 12000", "चार महीने में 8000", "चार महीने पर आठ हज़ार जाता है",
        "किस्त 6000 है तीन महीने वाली", "6000 रुपये तीन महीने पर", "6000 हर तीन महीने", "हर हफ्ते शनिवार को 700 भरता हूँ समूह का",
        "समूह लोन का 700 हफ्ता", "दस दिन में 1000", "हर दस दिन में 1000 रुपये", "रोज़ाना सौ रुपये", "रोजाना 100", "एक दिन का 100", "वीक में 500",
        "500 एक हफ्ते का", "महीने में चार बार 500", "500 महीने में चार बार", "हर बुध को 500", "हर मंगल को 500 रुपये", "मंगलवार को 500 देता हूँ",
        "संडे के संडे 500", "500 डेली", "मासिक नहीं, साप्ताहिक 500", "तीन तीन महीने पर 6000", "3 महीने में एक बार 6000 रुपये",
        "3 महीने की किस्त 6000", "तीसरे महीने 6000", "हर तीसरे महीने 6000 जाता है", "साल में दो बार 12000", "साल में दो किस्तें 12000 की",
        "महीने में दो किस्त 1500 की", "हफ्ता 500", "हर दस तारीख और पच्चीस तारीख को 2000", "एक दिन छोड़कर 200", "नवरात्रि में 5000", "हर पगार पर 900",
        "15 दिन में 1500"],
    "income": [
        "हफ्ते के पाँच हज़ार", "रोज़ के आठ सौ", "दिन के 800 रुपये", "हर हफ्ते 5,000 रुपये", "तिमाही डेढ़ लाख", "daily 800 rupees",
        "छह महीने में तीन लाख", "हफ्ते के 1000 रुपये", "साप्ताहिक किस्त 1200 है", "तीन महीने में 6000 देता हूँ", "हर तीन महीने में छह हज़ार",
        "तीन महीने का 6000", "तिमाही 6000", "छह महीने में 12000", "हर छह महीने पर बारह हज़ार", "छमाही 12000 रुपये", "हर पंद्रह दिन में 1500",
        "पंद्रह दिन के 1500", "पखवाड़े के 1500", "महीने में दो बार 1500", "महीने में दो बार जाती है 1500 की", "दो महीने में एक बार 4000",
        "दो महीने में 4000", "हर दूसरे महीने 4000", "दो दो महीने में 4000", "एक महीना छोड़कर 4000", "क्वार्टरली 6000", "क्वॉर्टर में 6000",
        "सीज़न में 12000", "फसल पर 12000 देते हैं", "हर फसल पर 12000", "चार महीने में 8000", "चार महीने पर आठ हज़ार जाता है",
        "किस्त 6000 है तीन महीने वाली", "6000 रुपये तीन महीने पर", "6000 हर तीन महीने", "दस दिन में 1000", "हर दस दिन में 1000 रुपये",
        "तीन तीन महीने पर 6000", "3 महीने में एक बार 6000 रुपये", "3 महीने की किस्त 6000", "तीसरे महीने 6000", "हर तीसरे महीने 6000 जाता है",
        "साल में दो बार 12000", "साल में दो किस्तें 12000 की", "महीने में दो किस्त 1500 की", "हाफ ईयरली 12000"]}
MONTHLY = {"emi": [("तीन हज़ार महीना", 3000), ("महीने की साढ़े तीन हज़ार", 3500), ("दो साल से तीन हज़ार महीना", 3000), ("पिछले साल से दो हज़ार की किस्त है", 2000),
                   ("3500 रुपये", 3500), ("हर महीने 3500", 3500), ("बाइक की किस्त जाती है 3500 महीने की", 3500), ("हाँ एक लोन है 3500 किस्त, दो साल बाकी है", 3500),
                   ("महीने की दस तारीख को 3500 कटते हैं", 3500), ("3500 कटते हैं एक साल और बचा है", 3500), ("एक साल से 3500 महीना दे रहा हूँ", 3500), ("500 रुपये महीना", 500), ("500 महीना", 500),
                   ("मेरी पत्नी के नाम पर है, तीन हज़ार महीना", 3000)],
           "income": [("पचास हज़ार महीना", 50000), ("साल के छह लाख", 50000), ("पिछले साल से पचास हज़ार मिलते हैं", 50000),
                      ("45000", 45000), ("करीब 45 हज़ार मिल जाते हैं", 45000), ("45000 सैलरी हर महीने की एक तारीख को", 45000), ("दुकान से पैंतीस हज़ार निकल आता है", 35000)]}
OTHER_TERMS = ["सौ दिन में", "बीस हफ्ते में", "36 किस्तों में", "चार तिमाही में"]  # a loan term that isn't in months or years


def selftest(work: Path) -> int:
    import contextlib
    import subprocess

    script = HERE / "prescreen_loan.py"
    os.environ["LLM_BASE_URL"], os.environ["LLM_MODEL"], os.environ["LLM_API_KEY"] = "http://localhost:9/v1", "pretend", ""
    sys.path.insert(0, str(HERE))
    import prescreen_loan as bot

    rules, words = bot.load_rules(HERE / "loan_rules.json"), bot.load_script(HERE / "call_script.json")
    done = {"checks": 0, "failed": 0}

    def check(name: str, results: list[tuple[str, bool]]) -> None:
        bad = [what for what, ok in results if not ok]
        done["checks"] += len(results)
        done["failed"] += len(bad)
        print(f"  {'FAIL' if bad else 'ok  '}  {name}: {len(results) - len(bad)} of {len(results)}")
        for what in bad:
            print(f"          {what}")

    def at(question: str) -> "bot.Prescreen":
        """A call that has just asked this question."""
        call, known = bot.Prescreen(rules, words), {"work": "salaried", "work_months": 36, "monthly_income": 45000.0, "emi": 0.0, "loan": 250000.0, "loan_months": 36}
        if question != "start":
            count = {"work": 0, "income": 2, "emi": 3, "loan": 4, "loan_months": 5, "confirm": 6}[question]
            call.facts = dict(list(known.items())[:count])
            call.next_line()
        return call

    # 1. ID numbers. The whole program runs, and a pretend Evon writes down everything it is sent.
    folder, sent = work / "ids", []
    folder.mkdir(parents=True)
    callers = [{"id": f"c{n}", "voice": "Prakash", "turns": ["हाँ", *turns.split("|")]} for n, turns in enumerate(SECRETS + [line.split(" => ")[0] for line in MORE_SECRETS])]
    (folder / "callers.json").write_text(json.dumps({"callers": callers}, ensure_ascii=False), encoding="utf-8")
    real, screen = (bot.ask_evon, bot.evon_client), io.StringIO()

    def evon(llm, usage, question, text):
        sent.append((len(sent), text))
        value = bot.Heard(text).rupees
        return {"action": "answer", **({"income_amount": value[0], "emi_per_month": value[0]} if value else {})}

    def run_calls(*args: str) -> str:
        """The call command, inside this program. Returns what it printed, with the error line if there is one."""
        shown, old = io.StringIO(), sys.argv
        sys.argv = [str(script), "call", *args]
        try:
            with contextlib.redirect_stdout(shown):
                bot.main()
        except (bot.TimbreError, ValueError, OSError) as err:
            print(f"Error: {err}", file=shown)
        finally:
            sys.argv = old
        return shown.getvalue()

    bot.ask_evon, bot.evon_client = evon, lambda: "pretend"
    screen = run_calls("--text", "--callers", str(folder / "callers.json"), "--out", str(folder / "out"))
    saved = {c["caller"]: c for c in json.loads((folder / "out" / "calls.json").read_text(encoding="utf-8"))}
    turns = json.loads((folder / "out" / "evon_turns.json").read_text(encoding="utf-8"))
    secret = re.compile(r"4[\s,.]*8|2[\s,.]*1|5678|9012|राहुल|rahul|[A-Z]{5}|(?:चार|four|आठ|eight|दो|two|एक|one|छह|six)(?:[\s,]+(?:चार|four|आठ|eight|दो|two|एक|one|पाँच|पांच|five|छह|six|सात|नौ|शून्य)|।|$)|अड़तालीस|forty|हज़ार आठ सौ")
    first_said = {n: turn for n, turn in enumerate(SECRETS) if turn.startswith("4821|")}  # nobody could know yet, so Evon gets this one
    results = []
    for n, line in enumerate(SECRETS):
        call, files = saved[f"c{n}"], json.dumps([saved[f"c{n}"]["turns"], turns[f"c{n}"]], ensure_ascii=False)
        left = [t["caller"] for t in call["turns"] if secret.search(t["caller"])]
        warned = any(words["say"]["no_ids"] in t["bot"] or call["result"] == "person" for t in call["turns"])
        results.append((f"{line}  ->  {[t['caller'] for t in call['turns']][1:]}", not left and warned and "4821" not in files and "4,821" not in files))
    everywhere = [screen, *(text for _, text in sent)]
    for n, line in enumerate(MORE_SECRETS, start=len(SECRETS)):
        said, parts = line.split(" => ")
        files = json.dumps([[t["caller"] for t in saved[f"c{n}"]["turns"]], turns[f"c{n}"]], ensure_ascii=False)
        gone = not any(part in text for part in parts.split(" / ") for text in [files, *(t for t in everywhere[1:] if len(part) > 3)])
        for asked in ("income", "emi", "loan", "loan_months", "confirm"):  # hidden, whatever the question was
            guard = bot.IdGuard()
            heard = [guard.hide(turn, asked)[0] for turn in said.split("|")]
            gone = gone and not any(part in turn for part in parts.split(" / ") for turn in heard)
        results.append((f"{line}  ->  {heard}", gone))
    check("ID numbers hidden in every saved file, and the caller is warned", results)
    allowed = {line.split("|")[0] for line in first_said.values()}
    check("ID numbers never sent to Evon", [(text, text in allowed or not secret.search(text)) for _, text in sent] or [("nothing was sent", True)])
    printed = [line for line in screen.splitlines() if line.startswith("  caller") and line.split(None, 1)[1] not in allowed]
    check("ID numbers never on the screen", [(line, not secret.search(line)) for line in printed])
    results = []
    for line in AMOUNTS:
        guard = bot.IdGuard()
        safe = [guard.hide(turn) for turn in line.split("|")]
        results.append((f"{line}  ->  {safe}", safe[-1] == (line.split("|")[-1], False)))
    for line in TERMS:
        guard = bot.IdGuard()
        safe = [guard.hide(turn, "loan_months") for turn in line.split("|")]
        results.append((f"{line}  ->  {safe}", safe[-1] == (line.split("|")[-1], False)))
    call = at("loan_months")
    call.hear("तीन", lambda _: {})
    results.append(("तीन is three years", call.facts.get("loan_months") == 36))
    check("real amounts and times get through", results)

    # 2. "May I start?", and the strict yes after the read-back
    results = []
    for want, lines in START.items():
        for line in lines:
            call = at("start")
            call.hear(line, lambda _: {})
            got = "no" if call.status == "declined" else "unclear" if call.stage == "start" else "yes"
            results.append((f"{line}  ->  {got}, not {want}", got == want or want == "maybe" and got != "no"))
    call = at("start")
    first, _ = call.hear("कौन बोल रहा है", lambda _: {}), call.hear("आवाज़ नहीं आ रही", lambda _: {})
    results.append(("two unclear answers end the call politely", words["say"]["again"] in first and call.status == "not_started" and not call.facts))
    check("may I start: yes, ask again, or a clear no", results)
    results = []
    for line in NOT_A_YES:
        call = at("confirm")
        call.hear(line, lambda _: {"action": "answer"})
        results.append((line, call.status == "" and not call.sums))
    check("a doubtful yes to the read-back is not a yes", results)
    results = []
    for line in ["हाँ, सब सही है।", *A_YES]:
        call = at("confirm")
        call.hear(line, lambda _: {})
        results.append((line, call.status == "may_qualify"))
    check("a plain yes to the read-back gives the result", results)

    # 3. Weekly, daily and other amounts
    results = []
    for question, lines in NOT_MONTHLY.items():
        field, fact = ("emi_per_month", "emi") if question == "emi" else ("income_amount", "monthly_income")
        for line in lines:
            value = (bot.Heard(line).rupees or [0])[0]
            for args in ({field: value}, {field: value, "income_period": "month"}, {field: value * 4}, {}):  # as said, converted, left out
                call = at(question)
                said = call.hear(line, lambda _: {"action": "answer", **args})
                results.append((f"{line} {args}  ->  {call.facts.get(fact)}, {said[:40]}", fact not in call.facts and said.startswith(words["say"]["monthly_only"])))
            call = at("confirm")
            call.hear(line, lambda _: {"action": "answer", field: value})
            results.append((f"after the read-back: {line}", fact not in call.facts and call.asked == question))
    check("weekly, daily, quarterly or yearly amounts: the bot asks for the monthly figure", results)
    results = []
    for question, lines in MONTHLY.items():
        field, fact = ("emi_per_month", "emi") if question == "emi" else ("income_amount", "monthly_income")
        for line, want in lines:
            call = at(question)
            call.hear(line, lambda _: {"action": "answer", field: bot.Heard(line).rupees[0], "income_period": "year" if "साल के" in line else "month"})
            results.append((f"{line}  ->  {call.facts.get(fact)}", call.facts.get(fact) == want))
    call = at("income")
    call.hear("छह लाख", lambda _: {"income_amount": 600000})
    said = call.hear("हफ्ते की", lambda _: {})
    results.append(("छह लाख, then हफ्ते की", "monthly_income" not in call.facts and said.startswith(words["say"]["monthly_only"])))
    check("monthly and yearly amounts still work", results)
    results = []
    for line in OTHER_TERMS:
        for months in (3, 4, 5, 12, 20, 36, 100):
            call = at("loan_months")
            call.hear(line, lambda _: {"action": "answer", "loan_months": months})
            results.append((f"{line}, Evon says {months}  ->  {call.facts.get('loan_months')}", "loan_months" not in call.facts))
    check("a loan term in days, weeks or instalments is asked again", results)

    # 4. The caller's own job, or a person?
    results = []
    for line in JOBS:
        call = at("work")
        call.hear(line, lambda _: {"action": "person", "work": "salaried"})
        results.append((line, call.status == "" and call.facts.get("work") == "salaried"))
    for line in PEOPLE:
        call = at("work")
        call.hear(line, lambda _: {})
        results.append((line, call.status == "asked_for_person"))
    check("'मैं मैनेजर हूँ' is a job, 'मैनेजर से बात' is a request", results)

    # 5. Saving. Only the pretend services are used, with the sample calls.
    bot.ask_evon, bot.evon_client = real
    out, base = work / "save", ["--no-llm", "--out", str(work / "save")]

    def ids(name: str = "prescreens.csv", where: Path = out) -> list[str]:
        return [line.split(",")[0] for line in (where / name).read_text(encoding="utf-8-sig").splitlines()[1:]]

    results = []
    run_calls(*base, "--only", "salaried")
    run_calls(*base, "--only", "tailor")
    results.append(("--only keeps the other caller", ids() == ["salaried", "tailor"]))
    said = run_calls(*base, "--only", "tailor")
    results.append(("a rerun keeps a copy of the earlier results", "earlier_1" in said and ids(where=out / "earlier_1") == ["salaried", "tailor"]
                    and (out / "earlier_1" / "tailor.wav").exists() and sorted(ids()) == ["salaried", "tailor"]))
    broken, real_post = work / "broken", requests.post

    def fails_for(name: str):
        def post(url, **kwargs):
            if name in str(getattr(((kwargs.get("files") or {}).get("audio_file") or ("", ""))[1], "name", "")):
                raise ValueError("Prisma returned 400: pretend problem")
            return real_post(url, **kwargs)
        return post

    for name, other in (("tailor", "salaried"), ("salaried", "tailor")):
        requests.post = fails_for(name)
        said = run_calls("--no-llm", "--out", str(broken / name))
        requests.post = real_post
        results.append((f"{name}'s call fails, {other}'s is saved", ids(where=broken / name) == [other] and (broken / name / f"{other}.wav").exists()
                        and f"not finished: {name}" in said and "Error:" in said))
    locked, real_replace = {"on": True}, Path.replace

    def replace(self, target):
        if locked["on"] and Path(target).name in ("prescreens.csv", "salaried.wav"):
            raise PermissionError(13, "Permission denied", str(target))
        return real_replace(self, target)

    Path.replace = replace
    try:
        said = run_calls(*base)
        results.append(("prescreens.csv is open in Excel", "is open in another program" in said and "Error" not in said
                        and sorted(ids("prescreens_2.csv")) == ["salaried", "tailor"] and (out / "salaried_2.wav").exists()))
        locked["on"] = False
        run_calls(*base)
        results.append(("Excel is closed again", sorted(ids()) == ["salaried", "tailor"]))
    finally:
        Path.replace = real_replace
    check("saving after each call", results)

    # 6. Files and keys, run as a separate program with an old Windows text encoding
    files = work / "files"
    files.mkdir()
    sample = (HERE / "sample_callers.json").read_text(encoding="utf-8")
    texts = {"empty.json": '{"callers": []}', "list.json": "[]", "word.json": '{"callers": [{"id": "a", "voice": "Prakash", "turns": "हाँ"}]}',
             "no_turns.json": '{"callers": [{"id": "a", "voice": "Prakash", "turns": []}]}', "not_text.json": '{"callers": [{"id": "a", "voice": "Prakash", "turns": [5]}]}'}
    for name, text in texts.items():
        (files / name).write_text(text, encoding="utf-8")
    copies = {}
    for name in ("sample_callers.json", "loan_rules.json", "call_script.json", "sample_evon_turns.json"):
        copies[name] = files / f"bom_{name}"
        copies[name].write_text((HERE / name).read_text(encoding="utf-8"), encoding="utf-8-sig")
    (files / "utf16.json").write_text(sample, encoding="utf-16")
    out_file = files / "a_file"
    out_file.write_text("", encoding="utf-8")
    free = ["call", "--text", "--no-llm"]
    runs = [("Hindi output to a file", [*free], "Saved 2 call(s)", True),
            ("JSON saved with a BOM", [*free, "--callers", copies["sample_callers.json"], "--rules", copies["loan_rules.json"],
                                       "--script", copies["call_script.json"], "--replay", copies["sample_evon_turns.json"]], "Saved 2 call(s)", True),
            ("empty key, call", ["call"], "Set GNANI_API_KEY in your environment or in a .env file.", False),
            ("empty key, Evon only", ["call", "--text"], "Set GNANI_API_KEY in your environment or in a .env file.", False),
            ("empty key, make-sample", ["make-sample"], "Set GNANI_API_KEY in your environment or in a .env file.", False),
            ("no callers", [*free, "--callers", files / "empty.json"], "at least one caller", False),
            ("a list, not named fields", [*free, "--callers", files / "list.json"], "must start with {", False),
            ("turns is one sentence", [*free, "--callers", files / "word.json"], "must be a list of sentences", False),
            ("no turns", [*free, "--callers", files / "no_turns.json"], "must be a list of sentences", False),
            ("a turn is a number", [*free, "--callers", files / "not_text.json"], "must be a list of sentences", False),
            ("saved as UTF-16", [*free, "--callers", files / "utf16.json"], "not saved as UTF-8", False),
            ("rules file is a list", [*free, "--rules", files / "list.json"], "must start with {", False),
            ("--out is a file", [*free, "--out", out_file], "is a file", False)]
    # A copy of the script with no .env near it, so a real key is never picked up
    shutil.copy(script, files / "prescreen_loan.py")
    for name in copies:
        shutil.copy(HERE / name, files / name)
    clean = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "GNANI_API_KEY", "TIMBRE_DRY_RUN", "LLM_API_KEY")}
    clean.update(PYTHONIOENCODING="cp1252", LLM_BASE_URL="https://api.vachana.ai/v1", LLM_MODEL="evon-v3.5", GNANI_API_KEY="", PYTHONDONTWRITEBYTECODE="1")

    def run_one(item: tuple) -> tuple[str, bool]:
        name, args, expect, works = item
        args = [str(a) for a in args]
        if args[0] == "call" and "--audio" not in args:
            args += ["--audio", str(HERE / "sample_callers")]
        if args[0] == "make-sample":
            args += ["--out", str(files / "voices")]
        if "--out" not in args:
            args += ["--out", str(files / name.replace(" ", "_").replace(",", ""))]
        ran = subprocess.run([sys.executable, str(files / "prescreen_loan.py"), *args], capture_output=True, env=clean, timeout=60)
        said = (ran.stdout + ran.stderr).decode("utf-8", "replace")
        return f"{name}: {said[-300:]}", expect in said and "Traceback" not in said and (ran.returncode == 0) == works

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as pool:
        check("files, keys and old Windows text encoding", list(pool.map(run_one, runs)))
    print(f"[dry run] {done['checks'] - done['failed']} of {done['checks']} checks passed. Nothing was sent to Gnani.")
    return 1 if done["failed"] else 0


def load_heard(replay: Path) -> None:
    """What Prisma heard in each sample recording. If the file is broken, prescreen_loan.py says so itself."""
    try:
        for caller, turns in json.loads(replay.read_text(encoding="utf-8-sig")).items():
            HEARD.update({(caller, f"turn_{n}.wav"): turn["heard"] for n, turn in enumerate(turns, start=1)})
    except (OSError, ValueError, AttributeError, TypeError, KeyError):
        pass


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")  # Hindi in a file or a pipe on Windows
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every request goes to the pretend service instead of Gnani
    if sys.argv[1] == "selftest":
        load_heard(HERE / "sample_evon_turns.json")
        os.environ["GNANI_API_KEY"] = "vach_dry_run_key"  # nothing in this mode can use a real key
        with tempfile.TemporaryDirectory(prefix="prescreen_") as work:
            raise SystemExit(selftest(Path(work)))
    script = Path(sys.argv[1]).resolve()
    load_heard(script.parent / "sample_evon_turns.json")
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        out = Path("out")
        out.mkdir(exist_ok=True)
        (out / "dry_run_requests.json").write_text(
            json.dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters")


if __name__ == "__main__":
    main()
