"""Loan eligibility voice bot: asks about work, income and loans in Hindi, checks example rules, says the result.

Check the rules only (free, no key):
    python3 prescreen_loan.py check --work salaried --work-months 36 --income 55000 --emi 3500 --loan 250000 --loan-months 36
Make the sample callers' recordings once (Timbre 3 voices two made-up callers):
    python3 prescreen_loan.py make-sample
Take the sample calls (Prisma hears, Evon calls the calculator tool, Timbre 3 speaks):
    python3 prescreen_loan.py call
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import shutil
import sys
import time
import unicodedata
import wave
from pathlib import Path


# --- gnani-key:start ---
def load_key() -> None:
    """Read .env from this folder, or the main folder. An empty GNANI_API_KEY there doesn't hide the key in the
    main folder's .env. A key already set in the terminal is used first, and a note says so if .env has another."""
    import sys

    from dotenv import dotenv_values, load_dotenv

    terminal = os.getenv("GNANI_API_KEY", "").strip()
    files = [folder / ".env" for folder in Path(__file__).resolve().parents if (folder / ".env").is_file()]
    if files:
        load_dotenv(files[0])  # the nearest .env gives every setting; only the key can come from one further up
    saved = next((key for f in files if (key := (dotenv_values(f).get("GNANI_API_KEY") or "").strip())), "")
    if saved and not terminal:
        os.environ["GNANI_API_KEY"] = saved
    elif saved and saved != terminal and not os.getenv("TIMBRE_DRY_RUN"):
        print("Note: using the GNANI_API_KEY set in this terminal, not the one in .env. To use .env instead, run "
              "Remove-Item Env:GNANI_API_KEY (Windows) or unset GNANI_API_KEY (Mac), then try again.", file=sys.stderr)
# --- gnani-key:end ---


load_key()

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent

# --- timbre-client:start ---
MODEL = "timbre-v3.0"  # Timbre 3 model ID, kept in sync from tools/tags.json
API_URL = "https://api.vachana.ai/api/v1/tts/inference"
SPEEDS = (0.8, 1.0, 1.2)  # the only speeds Timbre 3 supports; anything between is rounded to one of these
TRIES = 4  # one request plus up to 3 retries when the API sends empty audio or a temporary error
VOICES = ("Avinash", "Shivani", "Lakshmi", "Kalpana", "Shubham", "Prakash", "Devansh", "Yashraj", "Chetana", "Vasudha", "Harshad", "Riyaa", "Tarika")  # kept in sync from tools/tags.json


class TimbreError(RuntimeError):
    """The Timbre API returned an error."""


def AudioConfig(sample_rate: int = 48000, encoding: str = "linear_pcm", container: str = "wav") -> dict:
    """Output format for a request. Defaults to 16-bit mono WAV."""
    return {"sample_rate": sample_rate, "encoding": encoding, "num_channels": 1,
            "sample_width": 2, "container": container}


def fix_wav_header(data: bytes) -> bytes:
    """Write the real length into a WAV header.

    The API streams WAVs whose header says the length is unknown (0xFFFFFFFF), so
    players and Python's wave module report about 25 hours. The audio is complete;
    only the header is wrong. Rewriting it makes every clip report its true length.
    """
    import struct

    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return data  # not a WAV (OGG and so on): leave it alone
    fmt, pcm, pos = None, None, 12
    while pos + 8 <= len(data):
        chunk_id, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        body = pos + 8
        if chunk_id == b"fmt ":
            fmt = data[body:body + size]
        elif chunk_id == b"data":
            end = body + size
            if size in (0, 0xFFFFFFFF) or end > len(data):  # unknown length: the data runs to the end
                end = len(data)
            pcm = data[body:end]
            break
        pos = body + size + (size & 1)
    if fmt is None or pcm is None or len(fmt) < 16:
        return data
    block_align = struct.unpack("<H", fmt[12:14])[0] or 1
    pcm = pcm[:len(pcm) - len(pcm) % block_align]  # whole frames only
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(pcm)) + pcm
    return b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks


def run(main) -> None:
    """Run a script's main(). A failure prints one clear line instead of a traceback."""
    import sys

    try:
        main()
    except (TimbreError, ValueError, OSError, EOFError, KeyError) as err:
        if isinstance(err, KeyError):
            message = f"Missing field {err} in an input file. Check that file for a missing or misspelled name."
        elif isinstance(err, FileNotFoundError) and err.filename:
            message = f"File not found: {err.filename}"
        else:
            message = str(err)
        sys.exit(f"Error: {message}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")
    except Exception as err:  # errors from add-on libraries: one line instead of a traceback
        library = type(err).__module__.split(".")[0]
        if library == "openai":
            sys.exit(f"Error from the LLM (Evon or the model in LLM_BASE_URL): {err}. "
                     "Check GNANI_API_KEY, or LLM_API_KEY and LLM_BASE_URL in .env.")
        if library == "wave":
            sys.exit(f"Error: could not read a WAV file ({err}). Use a 16-bit PCM .wav file.")
        raise


def keep_sample(out, default, force: bool) -> None:
    """Refuse to replace a sample file or folder this cookbook ships with, unless --force is given."""
    out, default = Path(out), Path(default)
    if not force and out.exists() and out.resolve() == default.resolve():
        raise ValueError(f"{out.name} is the sample that comes with this cookbook, so it was not replaced. "
                         f"Pass --out with a new name (for example --out out/{out.name}), or add --force to replace it.")


class TimbreClient:
    """Minimal client for the Timbre 3 REST endpoint."""

    def __init__(self, api_key: str | None = None, timeout: int = 60):
        key = (api_key or os.getenv("GNANI_API_KEY", "")).strip().strip("\"'").strip()
        if not key:
            raise TimbreError("Set GNANI_API_KEY in your environment or in a .env file.")
        if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
            raise TimbreError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters. "
                              "Paste the key into .env exactly as shown at https://app.gnani.ai, with nothing around it.")
        self.api_key = key
        self.timeout = timeout

    def synthesize(self, text: str, *, voice: str, language: str, model: str = MODEL,
                   speed: float | None = None, audio_config: dict | None = None,
                   output_file: str | Path | None = None) -> bytes:
        import requests  # imported here so offline scripts (the Pi player) don't need it

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished paid run
            raise TimbreError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")

        if speed is not None and speed not in SPEEDS:
            raise TimbreError(f"Speed {speed} is not supported. Use {', '.join(map(str, SPEEDS))}.")

        config = audio_config or AudioConfig()
        body = {"text": text, "model": model, "voice": voice, "language": language, "audio_config": config}
        if speed is not None:
            body["speed"] = speed
        import sys
        import time

        is_wav = config.get("container", "wav") == "wav"
        for attempt in range(1, TRIES + 1):
            try:
                response = requests.post(
                    API_URL,
                    headers={"X-API-Key-ID": self.api_key, "Content-Type": "application/json"},
                    json=body,
                    timeout=self.timeout,
                )
            except requests.RequestException as err:
                raise TimbreError(f"Could not reach the Timbre API: {err}") from None
            if response.status_code != 200 and response.status_code != 429 and response.status_code < 500:
                try:
                    detail = response.json().get("message") or response.text
                except ValueError:
                    detail = response.text
                hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
                raise TimbreError(f"Timbre API returned {response.status_code}: {detail.strip()}{hint}")
            # The API sometimes answers 200 with an empty WAV (header only, no sound), or a
            # temporary 429/5xx. Both usually work on the next request, so ask again.
            if response.status_code != 200:
                problem = f"the API returned {response.status_code}"
            elif len(response.content) <= (44 if is_wav else 0):
                problem = "the API sent back empty audio"
            else:
                break
            if attempt == TRIES:
                raise TimbreError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries for: {text[:40]!r}. Try again in a minute.")
            wait = 2 * attempt
            print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Sending the same request again in {wait}s, "
                  f"so this line takes a little longer.", file=sys.stderr)
            time.sleep(wait)
        audio = response.content
        if is_wav:
            audio = fix_wav_header(audio)
        if output_file is not None:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            Path(output_file).write_bytes(audio)
        return audio
# --- timbre-client:end ---

RATE = 24000  # the callers' recordings and the bot's voice share it, so a call joins into one file
AUDIO = AudioConfig(sample_rate=RATE)

# --- timbre-tags:start ---
ALLOWED_TAGS = {
    # Laughter
    "giggle", "laugh",
    # Breath
    "sigh", "exhales", "sniffles", "yawns", "coughs", "clears throat",
    # Vocal
    "whispers", "shouting", "excited",
    # Pacing
    "slow",
    # Silence
    "pauses",
}
# --- timbre-tags:end ---
TAG_RE = re.compile(r"<([^<>\n]+)>")


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


# ---------------------------------------------------------------------------
# Hindi numbers, by fixed rules: what the caller said, and what the bot says
# ---------------------------------------------------------------------------
HINDI_0_99 = (
    "शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस "
    "बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस "
    "पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस "
    "सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ "
    "इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर "
    "पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी "
    "अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे"
).split()
# Other common spellings. A word that isn't here only means the bot asks again.
OTHER_SPELLINGS = {
    "ज़ीरो zero": 0, "छः छे छ": 6, "पन्द्रह": 15, "अठाईस अठ्ठाईस": 28, "चौवालीस": 44, "अठावन": 58, "उन्नासी उन्यासी": 79,
    "अठासी": 88, "पंचानवे पंचानबे पिचानवे": 95, "इक्यानबे": 91, "बानबे": 92, "तिरानबे": 93, "चौरानबे": 94, "पचानबे": 95,
    "छियानबे": 96, "सत्तानबे": 97, "अट्ठानबे": 98, "निन्यानबे": 99, "आधा आधे half हाफ": 0.5, "पौन पौना": 0.75,
    "डेढ़": 1.5, "ढाई अढ़ाई": 2.5}
ENGLISH = {
    "one वन": 1, "two टू": 2, "three थ्री": 3, "four फोर": 4, "five फाइव": 5, "six सिक्स": 6, "seven सेवन": 7,
    "eight एट": 8, "nine नाइन": 9, "ten टेन": 10, "eleven इलेवन": 11, "twelve ट्वेल्व": 12, "thirteen थर्टीन": 13,
    "fourteen फोर्टीन": 14, "fifteen फिफ्टीन": 15, "sixteen सिक्सटीन": 16, "seventeen सेवेंटीन": 17, "eighteen एटीन": 18, "nineteen नाइनटीन": 19,
    "twenty ट्वेंटी": 20, "thirty थर्टी": 30, "forty फोर्टी": 40, "fifty फिफ्टी": 50, "sixty सिक्स्टी": 60,
    "seventy सेवेंटी": 70, "eighty एटी": 80, "ninety नाइंटी": 90,
    "ek": 1, "teen": 3, "char chaar": 4, "paanch panch": 5, "chhe chhah": 6, "saat": 7, "aath": 8, "nau": 9, "shunya": 0}
SCALES = {"सौ hundred हंड्रेड": 100, "हज़ार thousand थाउज़ेंड k": 1000, "लाख लाक lakh lakhs lac": 100000,
          "करोड़ crore crores": 10000000}
BEFORE = {"साढ़े": 0.5, "सवा": 0.25, "पौने": -0.25}  # "साढ़े तीन लाख" is 3,50,000


def plain(text: str) -> str:
    """One spelling for what Prisma and people write in several ways: no nukta, no nasal marks, Western digits."""
    text = unicodedata.normalize("NFD", text.lower()).replace("ॉ", "ा")
    text = re.sub("[\u093c\u0901\u0902\u200b-\u200d]", "", text)
    return text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))


def spread(table: dict) -> dict:
    """{'one वन': 1} -> {'one': 1, 'वन': 1}, in plain spelling."""
    return {plain(word): value for words, value in table.items() for word in words.split()}


ENGLISH_VALUE, SCALE, JOINER = spread(ENGLISH), spread(SCALES), spread(BEFORE)
VALUE = spread({w: n for n, w in enumerate(HINDI_0_99)}) | spread(OTHER_SPELLINGS) | ENGLISH_VALUE
VALUE |= {w.replace("ईस", "इस"): v for w, v in VALUE.items()}  # बाईस and बाइस
POINT = set(plain("point पॉइंट पॉइन्ट प्वाइंट दशमलव").split())
YEARS = set(plain("साल सालों वर्ष वर्षों year years ईयर इयर").split())
MONTHS = set(plain("महीना महीने महीनों माह मंथ month months").split())
YEARLY = YEARS | set(plain("सालाना सलाना वार्षिक ईयरली इयरली यर्ली बरस एनुअल पैकेज annual annually yearly annum lpa package").split())
MONTHLY = MONTHS | set(plain("मासिक मंथली प्रतिमाह monthly").split())
# Any other rhythm. The program never converts these: it asks for the monthly figure
OTHER_PERIODS = set(plain("हफ्ता हफ्ते हफ्तों सप्ताह साप्ताहिक वीक वीकली दिन दिनों रोज रोज़ाना दैनिक डेली प्रतिदिन दिहाड़ी पखवाड़ा पखवाड़े पाक्षिक सीज़न फसल "
                          "तिमाही त्रैमासिक क्वार्टर क्वार्टरली छमाही अर्धवार्षिक week weeks weekly day days daily fortnight fortnightly biweekly "
                          "quarter quarterly half-yearly").split())
WEEKDAYS = set(plain("सोमवार मंगलवार बुधवार गुरुवार वीरवार शुक्रवार शनिवार रविवार इतवार सोम मंगल बुध गुरु शुक्र शनि संडे मंडे ट्यूज़डे सैटरडे "
                     "monday tuesday wednesday thursday friday saturday sunday").split())
EVERY = set(plain("हर प्रति प्रत्येक every per each").split())
PERIOD_WORDS = YEARLY | MONTHLY | OTHER_PERIODS
RUPEES = set(plain("रुपये रुपए रुपया रुपयों रु रू rupees rupee rs").split())
THIS = set(plain("पिछले पिछली इस अगले गत last this next").split())  # "पिछले साल" is a time, not "a year"
TIMES = set(plain("बार दफ़ा टाइम किस्त किस्तें किस्तों किश्त किश्तें ईएमआई times emi emis instalments installments").split())
# Words that can stand next to a monthly amount. Any other word there, and the bot asks for the monthly figure.
SINCE = set(plain("से बाकी और बचा बचे बची पहले तक since left").split())  # after a time: "दो साल से", "दो साल बाकी"
LOANS = set(plain("लोन कर्ज़ loan loans").split())
KNOWN = set(plain(
    "है हैं हूँ था थी थे हो का के की को से में तो ही भी यह ये वह वो मैं मेरा मेरी मेरे मुझे हम हमारा हमारी अपना अपनी जी हाँ नहीं कोई और एक कुल मिलाकर टोटल सब "
    "लगभग करीब तकरीबन सिर्फ़ बस केवल अभी फ़िलहाल पूरे पूरी तारीख आस पास आसपास तक मान लीजिए यानी दरअसल सही गलत "
    "किस्त किश्त ईएमआई लोन कर्ज़ बाइक कार गाड़ी स्कूटर होम घर मकान पर्सनल गोल्ड एजुकेशन पढ़ाई मोबाइल फ़ोन टीवी फ्रिज क्रेडिट कार्ड बिल ट्रैक्टर बैंक दुकान बिज़नेस काम "
    "जाता जाती जाते जा कटता कटती कटते कट देता देती देते दे देना भरता भरती भरते भर चुकाता चुकाती चुकाते चलता चलती चल रहा रही रहे पड़ती पड़ता बनती बनता लगती लगता करता करती "
    "कमाई कमाता कमाती कमाते कमा लेता लेती लेते सैलरी सेलरी वेतन तनख्वाह पगार आमदनी इनकम मिलता मिलती मिलते मिल आता आती आते आ हाथ खाते खाता अकाउंट पाता पाती "
    "होता होती होते नेट इन हैंड बच बचता बचते नौकरी प्राइवेट सरकारी कंपनी हिसाब पैकेज निकल निकलता निकलते काटकर खर्चा कमीशन मिलाकर "
    "i is my the a in of and it about around only total pay paying have get earn make salary income loan emi bike car home hand").split())
NOT = set(plain("नहीं नही नहिं ना not no").split())


def words_of(text: str) -> list[str]:
    text = re.sub(r"(?<=\d),(?=\d{2,3}(?!\d))", "", plain(text))  # 3,50,000 -> 350000
    return re.findall(r"\d+(?:\.\d+)?|[\u0900-\u0963]+|[a-z]+|[,।.?!;-]", text)


def value_of(word: str) -> float | None:
    return float(word) if word[0].isdigit() else VALUE.get(word)


def number_at(words: list[str], start: int) -> tuple[float | None, int]:
    """The number that starts at words[start], and where it ends. 'साढ़े तीन लाख' -> 350000."""
    total, current, add, smallest = 0.0, None, 0.0, float("inf")
    begun = pos = start  # begun: where the part being read began, to give it back if it is a new number
    hundred = tens = False
    while pos < len(words):
        word, after = words[pos], words[pos + 1] if pos + 1 < len(words) else ""
        value = value_of(word)
        if word in JOINER and current is None and not add and (after in VALUE or after[:1].isdigit() or after in SCALE):
            begun, add = pos, JOINER[word]
            if after in SCALE:  # "सवा लाख" is 1,25,000
                current, add = 1 + add, 0.0
        elif value is not None:
            if current is None:
                begun = begun if add else pos
                if total and after in YEARS | MONTHS | OTHER_PERIODS:  # "तीन लाख तीन साल": the second 3 is a time
                    return total, begun
                current = value + add
            elif (hundred and value < 100 and after not in SCALE) or (tens and word in ENGLISH_VALUE and value < 10):
                current += value + add
            else:
                break  # "तीन चार लाख": two numbers
            tens = word in ENGLISH_VALUE and value in range(20, 100, 10)
            hundred, add = False, 0.0
        elif word in SCALE and (current is not None or pos == start):
            size = SCALE[word]
            if size == 100:
                current, hundred = (current or 1) * 100, True
            elif size >= smallest:  # "तीन लाख चार लाख": two amounts
                return total, begun
            else:
                total, current, smallest = total + (1 if current is None else current) * size, None, size
        elif word in POINT and current is not None and value_of(after or "-") in range(10):
            current += value_of(after) / 10
            pos += 1
        else:
            break
        pos += 1
    if current is None and not total:
        return None, start + 1
    return round(total + (current or 0), 2), pos


class Heard:
    """The amounts and times in one caller turn. A number the caller ruled out ('X नहीं') or gave as a
    range ('तीस-चालीस हज़ार') is left out, so the bot asks for it again."""

    def __init__(self, text: str):
        words = self.words = words_of(text)
        spans, pos = [], 0  # every number: its value, where it starts and where it ends
        while pos < len(words):
            value, end = number_at(words, pos) if value_of(words[pos]) is not None or words[pos] in SCALE | JOINER else (None, pos + 1)
            if value is not None:
                spans.append((value, pos, end))
            pos = max(end, pos + 1)

        everything = list(spans)

        def next_word(at: int) -> str:
            return words[at] if at < len(words) else ""

        def is_year(span) -> bool:  # "2019 से"
            return 1950 <= span[0] <= 2099 and next_word(span[2]) in ("से", "मे")

        spans = [s for s in spans if not is_year(s) and next_word(s[2]) not in ("बार", "दफा", "times")]
        is_time = [next_word(s[2]) in YEARS and s[0] <= 60 or next_word(s[2]) in MONTHS and (s[0] <= 120 or s[0] <= 480 and s[0] % 12 == 0)
                   for s in spans]  # "500 महीना" is an amount, "240 महीने" is a time
        bad = set()
        for i, (value, start, end) in enumerate(spans):
            if i + 1 < len(spans):
                between = words[end:spans[i + 1][1]]
                if set(between) <= {"से", "या", "to", "or", "-"} and not (
                        value >= 100 and (is_time[i + 1] or next_word(spans[i + 1][2]) in OTHER_PERIODS)):
                    bad |= {i, i + 1}
            after = end
            while next_word(after) in RUPEES | YEARS | MONTHS | {"है", ",", "।", "."}:
                after += 1
            if next_word(after) in NOT or start and words[start - 1] == "not":
                bad.add(i)

        self.rupees: list[float] = []  # amounts, in the order they were said
        self.months: list[int] = []  # times, in months
        self.period: dict[float, set] = {}  # for each amount: "month", "year", "other", or nothing for a plain amount
        units = {}  # which word, such as साल, belongs to which time
        for i, (value, start, end) in enumerate(spans):
            if not is_time[i]:
                continue
            per = value == 1 and next_word(end + 1) in ("मे", "का", "की", "के")  # "एक साल में छह लाख"
            if not per and not (start and words[start - 1] in EVERY):  # "हर तीन महीने में" is a rhythm, not a time
                units[end] = i
                months = value * 12 if words[end] in YEARS else value
                previous = i - 1 in units.values() and next_word(spans[i - 1][2]) in YEARS and words[end] in MONTHS
                if previous and set(words[spans[i - 1][2] + 1:start]) <= {"और"}:  # "तीन साल छह महीने"
                    months += self.months.pop() if self.months else 0
                if i not in bad and months == int(months):
                    self.months.append(int(months))
        amounts = [s for i, s in enumerate(spans) if not is_time[i] and i not in bad and (s[0] >= 100 or next_word(s[2]) in RUPEES and s[0])]
        ruled_out = {spans[i][1] for i in bad}

        def rhythm(low: int, high: int) -> tuple[set, bool]:
            """How often, in words[low:high]: "month", "year" or "other". And is there a word the program doesn't know?"""
            said, unknown, seen = set(), False, set()
            for value, start, end in everything:
                if not low <= start < high:
                    continue
                seen |= set(range(start, end))
                unit, after, then = next_word(end), next_word(end + 1), next_word(end + 2)
                if (value, start, end) in amounts:
                    continue
                if unit in YEARS | MONTHS:
                    seen.add(end)
                    if start and words[start - 1] in EVERY:
                        said.add("other" if value != 1 else "year" if unit in YEARS else "month")
                    elif after in SINCE or (after, then) == ("के", "लिए") or after == "मे" and re.match("खत्म|पूर|चुक", then) \
                            or after in ("का", "के", "की") and then in ("लोन", "कर्ज"):
                        pass  # "दो साल से", "दो साल बाकी": how long, not how often
                    elif value == 1 and not after.startswith("छोड"):  # "एक साल में छह लाख"
                        said.add("year" if unit in YEARS else "month")
                    else:
                        said.add("other")  # "तीन महीने की किस्त", "दो महीने में"
                elif unit in YEARLY | MONTHLY | TIMES:  # "हाफ ईयरली", "महीने में दो बार", "दो किस्त"
                    said |= {"year"} if unit == "lpa" else {"other"} if value != 1 else set()
                    seen.add(end)
                elif value != 1 and unit not in {"तारीख"} | LOANS and start not in ruled_out:
                    unknown = True
            for at in range(low, high):
                word, before = words[at], words[at - 1] if at > low else ""
                if at in seen or word in ",।.?!;-":
                    continue
                if word in OTHER_PERIODS | WEEKDAYS:
                    said.add("other")
                elif word in YEARLY | MONTHLY:
                    if before in THIS and next_word(at + 1) == "से":  # "पिछले साल से"
                        continue
                    fine = not before or at - 1 in seen or before in KNOWN | EVERY | RUPEES or not re.match(r"\w", before)
                    said.add("other" if not fine else "year" if word in YEARLY else "month")  # "तीसरे महीने" isn't "every month"
                elif word not in KNOWN | SINCE | EVERY | RUPEES | THIS:
                    unknown = True
            if words[low:high].count("तारीख") > 1:  # paid on two days of the month
                said.add("other")
            return said, unknown

        whole, unknown_word = rhythm(0, len(words))
        # At most one amount and one time, none ruled out: the program's own reading can be trusted without Evon's.
        # An income or EMI also needs a sentence without unknown words, which could say whose it is or how often it comes.
        self.plain_loan = not bad and len(everything) == len(amounts) + len(self.months) and max(len(amounts), len(self.months)) == 1
        self.plain_income = self.plain_loan and not unknown_word
        for value, start, end in amounts:
            low, high = start, end  # the part of the sentence around this amount
            while low and words[low - 1] not in ",।?!;":
                low -= 1
            while high < len(words) and words[high] not in ",।?!;":
                high += 1
            said, unknown = rhythm(low, high)
            if "other" in said or not said and ("other" in whole or unknown and not whole):
                said = {"other"}  # not clearly by the month or the year: the bot asks for the monthly figure
            elif not said and len(amounts) == 1:
                said = whole  # "महीने का, तीन हज़ार"
            self.rupees.append(value)
            self.period[value] = said
        self.numbers = len(spans)
        self.any_period = whole


def number_words(n: int) -> str:
    """250000 -> 'दो लाख पचास हज़ार'."""
    parts = []
    for size, name in ((10000000, "करोड़"), (100000, "लाख"), (1000, "हज़ार"), (100, "सौ")):
        count, n = divmod(n, size)
        if count:
            parts.append(f"{number_words(count)} {name}")
    if n or not parts:
        parts.append(HINDI_0_99[n])
    return " ".join(parts)


def rupee_words(n: float) -> str:
    return f"{number_words(round(n))} रुपये"


def half_words(n: float) -> str:
    """14 -> 'चौदह', 13.5 -> 'साढ़े तेरह', 1.5 -> 'डेढ़'."""
    whole = int(n)
    return number_words(whole) if n == whole else {0: "आधा", 1: "डेढ़", 2: "ढाई"}.get(whole) or f"साढ़े {number_words(whole)}"


def time_words(months: int) -> str:
    """36 -> 'तीन साल', 18 -> 'डेढ़ साल', 40 -> 'तीन साल चार महीने'."""
    if months >= 12 and months % 6 == 0:
        return f"{half_words(months / 12)} साल"
    years, rest = divmod(months, 12)
    return " ".join([f"{number_words(years)} साल"] * bool(years) + [f"{number_words(rest)} महीने"] * bool(rest or not years))


# ---------------------------------------------------------------------------
# Was that a yes? Does the caller want a person? Python decides both, from word lists
# ---------------------------------------------------------------------------
def simplified(words: str) -> set[str]:
    return {plain(w) for w in words.split()}


YES = simplified("हाँ हा जी यस ओके बिल्कुल बिलकुल yes yeah yep sure ok okay haan ji")
RIGHT = simplified("ठीक सही करेक्ट correct right theek sahi")
NO = simplified("नहीं नही नहिं ना न मत नो रुको रुकिए रुकिये लेकिन मगर पर परंतु बदल बदलो बदलना बदलिए चेंज गलत ग़लत दूसरा अलग बजाय शायद बाद "
                "no nope not don't never wait stop but change instead wrong different later maybe nahi nahin")
FILLER = simplified("है हैं हो यह ये इसे सब सारी सारा सबकुछ कुछ जानकारी बात एकदम तो बहुत अच्छा धन्यवाद शुक्रिया थैंक यू मैडम सर मैं मेरी मेरा भाई "
                    "शुरू कीजिए कीजिये करिए करिये करो करें कर दीजिए दीजिये लीजिए सकते सकती पूछिए पूछिये पूछो पूछें पूछ बोलिए बोलो बताइए बताओ आप hai "
                    "please thank thanks you it's it is that's that all this go ahead start everything ma'am sir")
# The read-back needs one of these clear answers, from the first word to the last. "हाँ बोलिए" and "सही बताइए" don't match.
CLEAR_YES_RE = re.compile(
    r"(?:(?:हा|जी|यस|ओके|yes|yeah|ok|okay|haan|ji) )*"
    r"(?:(?:(?:बिल्कुल|बिलकुल) )?|यही है |"
    r"(?:(?:यह|ये|यही|सब|सब कुछ|सबकुछ|सारी जानकारी|पूरी जानकारी|all|it's|that's|it is|that is|everything is) )?(?:(?:बिल्कुल|बिलकुल|एकदम|all) )?"
    r"(?:सही|ठीक|करेक्ट|correct|right|sahi|theek) (?:(?:है|हे|hai|बताया|बताया है) )?(?:(?:जी|हा|yes) )*)"
    r"(?:(?:धन्यवाद|शुक्रिया|थैक यू|thank you|thanks|आगे बढिए) )?")


def said_words(text: str) -> list[str]:
    return re.findall(r"[a-z']+|[\u0900-\u0963]+|\d+", plain(text))


def yes_or_no(text: str) -> str:
    """The answer to "is all this correct?": "yes" only for a clear yes with nothing else in it, "no" if any word
    refuses or changes something. Anything else is "unclear", and is asked again."""
    words = said_words(text)
    if set(words) & NO:
        return "no"
    clear = bool(set(words) & (YES | RIGHT)) and "?" not in text
    return "yes" if clear and CLEAR_YES_RE.fullmatch(" ".join(words) + " ") else "unclear"


# "May I start?" ends the call only for these, from the first word to the last. Everything else is asked again, once.
POLITE = simplified("जी अरे भाई मैडम सर धन्यवाद शुक्रिया माफ़ कीजिए थैंक यू सॉरी बिल्कुल बिलकुल अभी मुझे मैं मेरे को पास तो है हूँ अब please thank thanks you sorry sir ma'am i am i'm")
CLEAR_NO_RE = re.compile(
    r"(?:(?:(?:नही|नहि|ना|no|nope|nahi|nahin) )+|(?:नही )?(?:(?:यह|ये|कुछ|कोई|लोन|loan) )*(?:नही चाहिए|नही चाहिये|नही लेना|नही करना|चाहिए नही) |"
    r"(?:नही )?(?:(?:मशीन|आप|आपसे|किसी|से|कोई) )*बात नही (?:करनी|करना|करूगा|करूगी|करना चाहता|करना चाहती) |"
    r"(?:नही )?(?:शुरू |कुछ |सवाल )?मत (?:पूछिए|पूछो|कीजिए|करिए|करो|कर) |(?:रहने (?:दो|दीजिए|दे) )|(?:फोन |काल )?(?:बद|काट|रख) (?:करो|कीजिए|कर दो|कर दीजिए|दो|दीजिए) |"
    r"(?:टाइम|समय|वक्त|फुर्सत|जरूरत|इटरेस्ट|इटरेस्टेड|interested|दिलचस्पी) नही |not interested |no need |(?:please )?don't (?:call|ask|start)(?: me)? |stop |don't want (?:it|this|to|a loan) )+")
FRIENDLY_RE = re.compile(  # a "no" word that means yes: "क्यों नहीं", "कोई दिक्कत नहीं", "नो प्रॉब्लम"
    r"(?:(?:कोई|कुछ) )?(?:भी )?(?:दिक्कत|परेशानी|प्राब्लम|समस्या|हर्ज|ऐतराज|एतराज|मुश्किल|इश्यू|तकलीफ|टेशन|आपत्ति|चिता|फिक्र|मसला|मनाही)(?: की बात)?(?: तो)?(?: है)? नही(?: है| हे)?|"
    r"(?:क्यो|क्यू) नही|(?:नो|no|not a) (?:प्राब्लम|इश्यू|टेशन|problem|issues?|worries|tension)|why not|don't mind|"
    r"(?:ज्यादा|बहुत) (?:टाइम|समय|वक्त) (?:नही है|मत लेना|मत लीजिए|नही)")
NEVER_MIND_RE = re.compile(r"कोई बात नही(?: है)?|((?:िए|िये|जिए|जिये|छो|लो|रो) )(?:ना|न)(?!\S)|(?<=हा )(?:ना|न)(?!\S)|(?<=है )(?:ना|न)(?!\S)")
GO = simplified("पूछिए पूछिये पूछो पूछें पूछ बोलिए बोलिये बोलो बोलें बताइए बताओ कहिए शुरू चलिए चलो ज़रूर अवश्य तैयार go start ask")
WAIT = simplified("रुको रुकिए रुकिये ठहरो ठहरिए बाद मिनट शायद कौन क्यों क्या व्यस्त बिज़ी गाड़ी मीटिंग बंद रख काट कभी मना wait hold later minute maybe who why what busy driving meeting")
NEVER = simplified("नहीं नही नहिं ना न मत नो no nope not don't never nahi nahin")


def may_start(text: str) -> str:
    """The answer to "may I start?": "yes", "no" only for a refusal on the short list, or "unclear"."""
    said = " ".join(said_words(text))
    core = "".join(w + " " for w in said.split() if w not in POLITE)
    if said and CLEAR_NO_RE.fullmatch(core):
        return "no"
    kind = FRIENDLY_RE.sub(" ", said)
    words = NEVER_MIND_RE.sub(r"\1", kind).split()
    if kind == said and "?" in text or set(words) & (NEVER | WAIT):
        return "unclear"
    known = bool(words) and not set(words) - YES - RIGHT - GO - FILLER  # "ठीक है", "कर लीजिए"
    return "yes" if kind != said or set(words) & (YES | GO) or known else "unclear"


JOBS = simplified("सलाहकार एजेंट एजेन्ट मैनेजर अधिकारी ऑफिसर आफिसर आदमी व्यक्ति person agent manager representative")
PERSON_RE = re.compile(r"(?<!\S)(इसान|इन्सान|आदमी|व्यक्ति|सलाहकार|एजेट|एजेन्ट|मैनेजर|अधिकारी|ऑफिसर|आफिसर|कस्टमर केयर|"
                       r"human|person|agent|manager|representative)(?!\S)")
TALK = r"बात|जोड़|जोड|मिला|मिलवा|कनेक्ट|ट्रासफर|चाहिए|दीजिए|दे दो|बुला|लाइन|है क्या"
AFTER_RE = re.compile(rf"(?:\s+(?:से|को|के|साथ|पास|ही|भी|मेरी|हमारी|कोई|सीधे|अभी|फोन|काल|कॉल|the|please))*\s+(?:{TALK})")
ASK_RE = re.compile(r"(?:talk|speak|connect|transfer|want|need|get|give|call)\b(?:\s+\S+){0,4}\s*$")
# "मैं मैनेजर हूँ", "एजेंट का काम": the caller's own job
OWN_JOB_RE = re.compile(r"\s+(?:हू|था|थी|की (?:नौकरी|जाब|पोस्ट)|का काम|के (?:पद|तौर)|बन)|\s*$")
I_AM_RE = re.compile(r"(?<!\S)(?:i am|i'm|am|as|was)(?:\s+\S+){0,3}\s*$|(?<!\S)मै(?:\s+\S+){0,5}\s*$")


def wants_person(text: str, about_work: bool = False) -> bool:
    """'मशीन नहीं, इंसान से बात करनी है'. Not 'इंसान से बात नहीं करनी', and not 'मैं मैनेजर हूँ'.
    about_work: the bot just asked about work, so one word such as 'मैनेजर' is the caller's job."""
    said = re.sub(r"[^\w\s\u0900-\u0963,।']", " ", plain(text)).replace(",", " , ").replace("।", " , ")
    for found in PERSON_RE.finditer(said):
        before, after = said[:found.start()].split(" , ")[-1], said[found.end():].split(" , ")[0]
        if re.search(r"(?<!\S)(नही|मत)(?!\S)", after) or re.search(r"(don't|\bnot|\bno)\b[^,]*$", before):
            continue
        if AFTER_RE.match(after) or ASK_RE.search(before) and not I_AM_RE.search(before):
            return True
        if len(said.replace(",", " ").split()) <= 3 and not (
                found[1] in JOBS and (after.strip() and OWN_JOB_RE.match(after) or I_AM_RE.search(before) or about_work)):
            return True
    return False


def bare_term(text: str) -> int:
    """The answer to "in how many years?" without a unit: "तीन" is three years, "36" is 36 months. 0 if it could be either."""
    words = [w for w in words_of(text) if w not in simplified("जी हाँ है में बस करीब , ।") and w not in ",।.-"]
    value, end = number_at(words, 0) if words and value_of(words[0]) is not None else (None, 0)
    if value is None or end != len(words) or value * 12 != int(value * 12):
        return 0
    return int(value * 12) if value <= 7 else int(value) if value in range(12, 121, 12) else 0


DONT_KNOW_RE = re.compile(r"(पता|याद|मालूम|ध्यान) नही|नही (पता|याद|मालूम)|(don't|not) (know|sure|remember)|शायद|maybe")
LOAN_WORDS = simplified("लोन कर्ज़ क़र्ज़ किस्त किश्त किस्तें ईएमआई उधार loan loans emi emis debt")
ABOUT_INCOME = simplified("कमाई सैलरी सेलरी वेतन तनख्वाह पगार आमदनी इनकम income salary कमाता कमाती साल महीने महीना समय रकम year years month months")
WORK_WORDS = simplified("नौकरी जॉब कंपनी दुकान बिज़नेस बिजनेस व्यापार कारोबार धंधा काम अपना अपनी job business shop work self")


# ---------------------------------------------------------------------------
# ID numbers and secrets. They are hidden before Evon, the screen or a file sees them
# ---------------------------------------------------------------------------
ID_NAMES = {plain(w): kind for kind, words in {
    "code": "ओटीपी ओटिपी ओटीपि otp पिन पीन pin एमपिन mpin सीवीवी सिवीवी cvv सीवीसी cvc सीडबलवी एक्सपायरी expiry जन्म dob आधार आधर aadhaar aadhar adhaar adhar "
            "आधारकार्ड यूपीआई upi यूआईडी uid आईडी id कोड code पिनकोड pincode पासपोर्ट passport",
    "pan": "पैन पेन pan पैनकार्ड pancard", "password": "पासवर्ड पासवर्ड्स password पासकोड passcode"}.items() for w in words.split()}
LETTERS = {plain(name): letter for name, letter in zip(
    "ए बी सी डी ई एफ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी एक्स वाई जेड ज़ेड डब्ल्यू डबल्यू".split(), "abcdefghijklmnopqrstuvxyzzww")}
LETTERS |= {letter: letter for letter in "abcdefghijklmnopqrstuvwxyz"}
ACCOUNT = simplified("खाता खाते अकाउंट अकाउण्ट एकाउंट कार्ड मोबाइल फोन account acc card mobile phone")
NUMBER_WORDS = simplified("नंबर नम्बर नं संख्या क्रमांक अंक अंकों डिजिट number digit digits")
# Words that can stand between "OTP" and its number: "ओटीपी जो आया है वह है ..."
LINKS = NUMBER_WORDS | simplified(
    "है हैं हूँ था थी हो का के की को मेरा मेरी मेरे मुझे अपना अपनी यह ये यही वह वो वही जो तो जी हाँ आया आयी आई आए मिला अभी कार्ड खाता खाते अकाउंट बैंक "
    "डेबिट क्रेडिट एटीएम डेट तारीख लास्ट वेरिफिकेशन सिक्योरिटी कोड आखिरी पूरा लिखिए लिखो लिख लीजिए लो नोट कीजिए कर सुनिए बता बताता बताती बताऊँ रहा रही देता देती दे रहे और फिर "
    "is was my the it its it's this that number card code account bank debit credit atm verification security last digits of and then here got came received")
THESE = simplified("यह ये यही this it it's that")
# Words that show a number is being read out, from a message or off a card, even if nobody says what it is
CAME = simplified("मैसेज एसएमएस संदेश sms message whatsapp व्हाट्सएप आया आयी आई आए मिला लिखा लिखी नंबर नम्बर नं अंक अंकों डिजिट पीछे कोड ट्रांजैक्शन "
                  "number digit digits code came received back behind says")
DEVICE = simplified("कार्ड मोबाइल फोन card mobile phone")
MARKS = set(".,-_/:;।|–—")
TWICE = simplified("डबल ट्रिपल double triple")
MONEY_RE = re.compile(r"कमा|किस्त|किश्त|ईएमआई|emi|सैलरी|सेलरी|तनख|वेतन|पगार|आमदनी|इनकम|मुनाफ|लोन|कर्ज|चाहिए|मिलत|आते$|आता$|भरत|"
                      r"salary|income|earn|loan|need|want|pay")
TOKEN_RE = re.compile(r"\d{1,3}(?:,\d{2,3})*,\d{3}(?!\d)|\d+(?:\.\d+)?|[\u0900-\u0963\u0970-\u097f\u200b-\u200d]+|[A-Za-z']+|\S")
PAN_RE = re.compile(r"(?<![A-Za-z])(?:[A-Za-z]{5}\d{4}[A-Za-z]|[A-Z](?:[\s.-]*[A-Z]){4}(?:[\s.-]*\d){4}[\s.-]*[A-Z])(?![A-Za-z])")
PAPERS = simplified("पैन पेन pan पैनकार्ड pancard आधार आधर aadhaar aadhar adhaar adhar आधारकार्ड")
HIDDEN = "[hidden]"


class IdGuard:
    """Hides OTPs, PINs, card numbers and other ID numbers in one call's transcripts. It remembers the last turn,
    because people say "मेरा ओटीपी है", wait, and then say the number. An amount ("पचास हज़ार महीना") stays."""

    def __init__(self):
        self.open = self.hid = self.loose = self.secret_next = self.refused = False  # all about the turn before
        self.digits = 0  # how many digits are hidden so far: "48" may be only half of an OTP
        self.watch = ""  # "code" after an OTP or a message, "paper" after a PAN or Aadhaar card, until an ordinary answer comes
        self.tail: list[str] = []  # its last words, for "ओ टी" ... "पी 4821"
        self.last_was_id = False  # this turn says that the number in the turn before was an ID

    @staticmethod
    def names(words: list[str]) -> list[tuple[int, int, str]]:
        """Where an ID is named, however it is spelled: ओटीपी, "ओ टी पी", "O.T.P.", खाते का नंबर."""
        found, i = [], 0
        while i < len(words):
            end, kind, joined, letters = 0, "", "", ""
            for j in range(i, min(len(words), i + 12)):
                if words[j] in MARKS and j > i:
                    continue
                joined, letters = joined + words[j], letters + LETTERS.get(words[j], words[j])
                if joined in ID_NAMES or letters in ID_NAMES:
                    end, kind = j + 1, ID_NAMES.get(joined) or ID_NAMES[letters]
                if len(joined) > 14:
                    break
            if not end and re.match("ओटीपी|पासवर्ड|otp|password|aadha", words[i]):
                end, kind = i + 1, "password" if words[i][0] in "पp" else "code"
            if words[i] == plain("आधार") and words[i + 1:i + 2] in (["पर"], ["पे"]):
                end = 0  # "इस आधार पर" means "on this basis"
            if not end and words[i] in ACCOUNT | NUMBER_WORDS:
                other = NUMBER_WORDS if words[i] in ACCOUNT else ACCOUNT
                for j in range(i + 1, min(len(words), i + 5)):
                    if words[j] in other or words[i] in ACCOUNT and re.fullmatch(r"\d{6,}", words[j]):
                        end, kind = j + (words[j] in other), "code"
                        break
                    if words[j] not in LINKS | MARKS and not VALUE.get(words[j], 99) < 20:  # "कार्ड के आखिरी चार अंक"
                        break
            if end:
                found.append((i, end, kind))
            i = max(end, i + 1)
        return found

    def hide(self, text: str, asked: str = "") -> tuple[str, bool]:
        """The text with [hidden] where a number doesn't fit the question just asked, and whether anything was hidden."""
        raw = text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))
        tokens = [(m.group(), m.start(), m.end()) for m in TOKEN_RE.finditer(raw)]
        words = [(t.replace(",", "") if t[0].isdigit() else plain(t)) or " " for t, _, _ in tokens]
        size, old = len(words), self.tail
        names = [(max(0, a - len(old)), b - len(old), kind) for a, b, kind in self.names(old + words) if b > len(old)]
        kinds = {kind for _, _, kind in names}
        name_at = {i for a, b, _ in names for i in range(a, b)}
        secret: set[int] = set()  # the tokens to hide

        # Every number, then runs of them: "चार आठ, दो एक" is one run
        runs, i = [], 0
        while i < size:
            start = i
            while words[i] in TWICE and i + 1 < size:
                i += 1
            if i in name_at or value_of(words[i]) is None and words[i] not in SCALE | JOINER:
                i = start + 1
                continue
            value, end = number_at(words, i)
            if value is None:
                i = start + 1
                continue
            amount = "," in tokens[i][0] or bool(set(words[i:end]) & (set(SCALE) | set(JOINER)))
            digits = sum(len(re.sub(r"\D", "", w)) or (2 if VALUE.get(w, 0) >= 10 else 1) for w in words[i:end])
            joins = MARKS | (simplified("और फिर and then o oh ओ do") if names or self.watch else set())
            if runs and not amount and not runs[-1]["amount"] and set(words[runs[-1]["end"]:start]) <= joins:
                run = runs[-1]
                run.update(end=end, count=run["count"] + 1, digits=run["digits"] + digits,
                           small=run["small"] and digits == 1, round=run["round"] and value % 100 == 0)
            else:
                runs.append({"start": start, "end": end, "count": 1, "digits": digits, "amount": amount, "value": value,
                             "small": digits == 1, "round": value % 100 == 0 and value > 0})
            i = end

        def linked(run: dict) -> str:
            """'after' if only small words stand between an ID's name and this number, 'before' if the name comes second."""
            for a, b, _ in names:
                if b <= run["start"] and set(words[b:run["start"]]) <= LINKS | MARKS:
                    return "after"
                between = set(words[run["end"]:a])
                if a >= run["end"] and between <= LINKS | MARKS and not (  # "4,821, यह ओटीपी है", but not "45,000, ओटीपी नहीं दूँगा"
                        run["amount"] and between & MARKS and not between & THESE):
                    return "before"
            return ""

        came, device = bool(set(words) & CAME), bool(set(words) & DEVICE)

        def money(run: dict) -> bool:
            """Words close by say it is an amount: रुपये, महीना, कमाई."""
            for step, at in ((-1, run["start"] - 1), (1, run["end"])):
                for _ in range(3):
                    if not 0 <= at < size or words[at] in ("।", ",") or at in name_at:
                        break
                    if words[at] in RUPEES | PERIOD_WORDS | {"₹"} or MONEY_RE.match(words[at]):
                        return True
                    at += step
            return False

        for n, run in enumerate(runs):
            start, end, link = run["start"], run["end"], linked(run)
            after = words[end] if end < size else ""
            before = words[start - 1] if start else ""
            whole_turn = set(words[:start] + words[end:]) <= LINKS | MARKS
            next_amount = n + 1 < len(runs) and runs[n + 1]["start"] == end and runs[n + 1]["amount"]  # "तीन चार लाख"
            unit = after in RUPEES or before in RUPEES | {"₹"} or run["count"] <= 3 and (
                run["value"] < 100 and after in PERIOD_WORDS or run["value"] <= 480 and after in MONTHS or next_amount and run["small"])
            year = run["count"] == 1 and 1950 <= run["value"] <= 2099 and after in ("से", "मे")
            neat = run["count"] == 1 and run["value"] >= 100 and run["value"] % 50 == 0  # what an amount looks like
            about_money = money(run)
            if run["amount"]:
                hide = bool(link) and not about_money or came and not about_money and not neat \
                    or (self.open or self.watch == "code") and not self.hid and whole_turn and not neat and not about_money
            elif run["digits"] >= 9 and (run["count"] == 1 or run["count"] > 2 or not run["round"]):
                hide = True  # a phone, card, account or Aadhaar number, even if nobody names it
            elif link and run["digits"] >= 3 and not run["round"]:
                hide = True  # "पिन 4821 रुपये"
            elif unit or year:
                hide = False
            elif run["small"] and run["count"] >= 3:
                hide = True  # nobody says an amount one digit at a time
            elif link:
                hide = run["digits"] >= 2 or link == "after" and (not after or after in MARKS | simplified("है is"))
            elif run["digits"] <= 2 and run["count"] == 1:  # "36", "तीन": fits a question about time, but could be half an OTP
                hide = self.open and whole_turn and not names and not (self.digits >= 4 and asked == "loan_months")
            elif names or came or self.watch:
                big = neat and run["value"] % 1000 == 0 and run["digits"] >= 5
                fine = neat and (about_money or not came and (
                    self.hid or self.refused or big or self.watch == "paper" and not self.open and not names))
                hide = not (fine or kinds == {"pan"} and big)
            elif device:
                hide = not (neat and (about_money or run["digits"] >= 5))
            elif run["count"] >= 2:
                hide = run["count"] >= 3 or run["digits"] >= 6 and not run["round"]
            else:  # one plain number, and nothing strange around it: does it fit the question?
                term = asked in ("loan_months", "work_months", "") and run["value"] <= 480
                hide = not (term or (neat or about_money) and asked != "start")
            run["hidden"] = hide
            if hide:
                secret |= set(range(start, end))

        # Letters: a PAN said one letter at a time, and letters stuck to a hidden number ("rahul123")
        i = 0
        while i < size:
            end, count = i, 0
            while end < size and end not in name_at and (words[end] in LETTERS or count and words[end] in MARKS):
                count, end = count + (words[end] in LETTERS), end + 1
            run = next((r for r in runs if r["start"] == end), None)
            if count >= 3 and (names or run and run["digits"] == 4 and not run["amount"]):
                secret |= set(range(i, end)) | (set(range(run["start"], run["end"])) if run and not run["amount"] else set())
                if run and run["end"] < size and words[run["end"]] in LETTERS:
                    secret.add(run["end"])
            i = max(end, i + 1)
        for i, (token, start, end) in enumerate(tokens):
            if i in name_at or i in secret or not re.match(r"[^\W\d]", token):
                continue
            latin = token.isascii()
            if i + 1 in secret and tokens[i + 1][1] == end or latin and i - 1 in secret and tokens[i - 1][2] == start:
                secret.add(i)
            elif "pan" in kinds and (i - 1 in secret and words[i] in LETTERS or latin and words[i] not in LINKS and (
                    i + 1 in secret and len(token) == 5 or token.isupper() and 3 <= len(token) <= 10)):
                secret.add(i)

        # A password can be any word: "मेरा पासवर्ड है ..."
        stop = NOT | simplified("क्या भूल भूला याद पता मत नहीं why what don't forgot")
        for a, b, kind in names:
            if kind != "password":
                continue
            at = b
            while at < size and words[at] in LINKS | MARKS:
                at += 1
            if set(words[b:at]) & simplified("है is : -") and at < size and words[at] not in stop:
                while at < size and words[at] not in ("।", ",", "?"):
                    secret.add(at)
                    at += 1
            at = a - 1
            while at >= 0 and words[at] in LINKS:
                at -= 1
            if at >= 0 and set(words[at + 1:a]) & simplified("है is") and words[at] not in stop | MARKS:
                secret.add(at)
        if self.secret_next and not names and 0 < size <= 6 and not set(words) & (stop | YES | WORK_WORDS | PERIOD_WORDS) \
                and not any(r["amount"] for r in runs):
            secret |= set(range(size))

        parts, pos, last = [], 0, -2
        for i in sorted(secret):
            if set(words[last + 1:i]) <= MARKS and last >= 0:  # one [hidden] for the whole number
                pos = tokens[i][2]
            else:
                parts += [text[pos:tokens[i][1]], HIDDEN]
                pos = tokens[i][2]
            last = i
        safe = "".join(parts) + text[pos:]
        safe = re.sub(r"\S+@\S+", HIDDEN, PAN_RE.sub(HIDDEN, safe))  # and a UPI ID or an email address
        hid = safe != text

        ends = names and set(words[names[-1][1]:]) <= LINKS | MARKS | {"?"}
        self.refused = bool(names and set(words) & NOT)  # "ओटीपी नहीं बताऊँगा"
        self.last_was_id = bool(self.loose and names and not runs and "?" not in words
                                and set(w for i, w in enumerate(words) if i not in name_at) <= LINKS | MARKS)
        self.loose = not hid and any(r["count"] == 1 and r["digits"] >= 3 and not r["round"] for r in runs)
        self.secret_next = bool(ends and names[-1][2] == "password")
        self.open = bool(ends) or hid and bool(names or self.open)
        self.digits = self.digits + sum(run["digits"] for run in runs if run["hidden"]) if hid else 0
        answered = any(not run["hidden"] for run in runs) or set(words) & (WORK_WORDS | LOAN_WORDS)
        if names or came or hid:
            self.watch = "paper" if kinds and not hid and not came and {words[i] for i in name_at} <= PAPERS else "code"
        elif answered:
            self.watch = ""
        self.hid, self.tail = hid, ([] if names else words[-3:])
        return safe, hid


# ---------------------------------------------------------------------------
# The rules and the calculator. The rules are a made-up example: see loan_rules.json
# ---------------------------------------------------------------------------
def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))  # utf-8-sig also reads files that Notepad saved with a BOM
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8. In your editor choose Save As, then the encoding UTF-8.") from None
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} is not valid JSON: {err}") from None
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and hold named fields, like the sample.")
    return data


def group(data: dict, name: str, path: Path) -> dict:
    """A { } group inside an input file."""
    if not isinstance(data[name], dict):
        raise ValueError(f"{name} in {path.name} must be a group in curly brackets {{ }}, like the sample.")
    return data[name]


def load_rules(path: Path) -> dict:
    rules = load_json(path)

    def whole(value, name: str, low: int, high: int) -> None:
        if type(value) is not int or not low <= value <= high:
            raise ValueError(f"{name} in {path.name} must be a whole number from {low} to {high}, without quotes or commas.")

    if type(rules["example_only"]) is not bool:
        raise ValueError(f"example_only in {path.name} must be true or false, without quotes.")
    whole(rules["min_monthly_income"], "min_monthly_income", 0, 10000000)
    whole(rules["max_emi_share_percent"], "max_emi_share_percent", 1, 100)
    rate = rules["yearly_rate_percent"]
    if type(rate) not in (int, float) or not 0 < rate <= 60 or rate * 2 != int(rate * 2):
        raise ValueError(f"yearly_rate_percent in {path.name} must be above 0, up to 60, in steps of 0.5, such as 14 or 13.5.")
    for work in WORK:
        whole(group(rules, "min_months_in_work", path)[work], f"min_months_in_work: {work}", 0, 600)
    for name, high in (("loan_amount", 100000000), ("loan_months", 480)):
        low_high = group(rules, name, path)
        whole(low_high["min"], f"{name}: min", 1, high)
        whole(low_high["max"], f"{name}: max", low_high["min"], high)
    return rules


WORK = ("salaried", "self_employed")


def monthly_emi(loan: float, months: int, yearly_rate: float) -> float:
    """The standard reducing-balance EMI."""
    r = yearly_rate / 1200
    return loan * r * (1 + r) ** months / ((1 + r) ** months - 1)


def eligibility_calculator(rules: dict, facts: dict) -> dict:
    """The sums. The result is 'may_qualify' or 'person', never an approval or a rejection."""
    income, new_emi = facts["monthly_income"], monthly_emi(facts["loan"], facts["loan_months"], rules["yearly_rate_percent"])
    allowed = income * rules["max_emi_share_percent"] / 100
    need, amount, months = rules["min_months_in_work"][facts["work"]], rules["loan_amount"], rules["loan_months"]
    to_check = []
    if income < rules["min_monthly_income"]:
        to_check.append(f"Monthly income Rs {income:,.0f} is below the example minimum of Rs {rules['min_monthly_income']:,}")
    if facts["work_months"] < need:
        to_check.append(f"{facts['work_months']} months in this work, the example rule asks for {need}")
    if not amount["min"] <= facts["loan"] <= amount["max"]:
        to_check.append(f"Loan of Rs {facts['loan']:,.0f} is outside Rs {amount['min']:,} to Rs {amount['max']:,}")
    if not months["min"] <= facts["loan_months"] <= months["max"]:
        to_check.append(f"{facts['loan_months']} months to repay is outside {months['min']} to {months['max']}")
    if facts["emi"] + new_emi > allowed:
        to_check.append(f"All EMIs come to Rs {facts['emi'] + new_emi:,.0f}, above {rules['max_emi_share_percent']}% "
                        f"of income (Rs {allowed:,.0f})")
    return {"result": "person" if to_check else "may_qualify", "new_emi": round(new_emi), "all_emis": round(facts["emi"] + new_emi),
            "emi_limit": round(allowed), "to_check": to_check}


# ---------------------------------------------------------------------------
# The script: every sentence the caller can hear, checked before anything is paid for
# ---------------------------------------------------------------------------
QUESTIONS = ("work", "work_months", "work_and_months", "income", "income_period", "emi", "loan", "loan_months", "loan_and_months")
SENTENCES = {"read_back": ("work", "work_time", "income", "emi", "loan", "loan_time"), "income_month": ("month",),
             "income_year": ("year", "month"), "no_emi": (), "may_qualify": ("rate", "new_emi"), "person_result": (),
             "person_now": (), "again": (), "exact": (), "what_to_change": (), "yes_or_no": (), "only_loans": (),
             "no_ids": (), "monthly_only": (), "declined": ()}
AI_RE = re.compile(r"(?<![\w\u0900-\u0963])(?:एआई|ए\.? ?आई|आर्टिफ़?िशियल इंटेलिजेंस|A\.?I\.?|artificial intelligence)(?![\w\u0900-\u0963])", re.I)
DECISION_RE = re.compile(r"मजूर|मन्जूर|स्वीकृत|स्वीकृति|अप्रूव|गारटी|पक्का|वादा|approv|sanction|guarantee|promise")
REFUSAL_RE = re.compile(r"नामजूर|अस्वीकृत|अस्वीकार|रिजेक्ट|खारिज|अयोग्य|reject|declined|not eligible")


def says_ai(greeting: str) -> bool:
    """True if one sentence says the caller is talking to an AI. 'एआई नहीं' doesn't count."""
    for sentence in re.split(r"[।?!]|\.(?!\s?आई|\s?I\b)", greeting):
        found = AI_RE.search(sentence)
        if found and not re.match(r"\s*(?:\S+\s+){0,2}?(?:नहीं|नही|not)(?!\S)", sentence[found.end():].split(",")[0]) \
                and not re.search(r"\b(?:not|no)\b", sentence[:found.start()], re.I):
            return True
    return False


def load_script(path: Path) -> dict:
    script = load_json(path)
    for part in ("ask", "say", "work_names"):
        group(script, part, path)
    for where, name in [(script, "greeting"), (script, "lender"), (script, "voice"), *((script["ask"], q) for q in QUESTIONS),
                        *((script["say"], s) for s in SENTENCES), *((script["work_names"], w) for w in WORK)]:
        if not isinstance(where[name], str) or not where[name].strip():
            raise ValueError(f"{name} in {path.name} is empty or is not text in quotes. A caller would hear nothing.")
    if not isinstance(script["listen_for"], list) or not all(isinstance(w, str) for w in script["listen_for"]):
        raise ValueError(f"listen_for in {path.name} must be a list of words in square brackets [ ].")
    check_voice(script["voice"], path.name)
    if not says_ai(script["greeting"]):
        raise ValueError(f"The greeting in {path.name} must tell the caller they are talking to an AI, "
                         "for example: मैं एक एआई असिस्टेंट हूँ, इंसान नहीं।")
    if not PERSON_RE.search(re.sub(r"[।?,]", " ", plain(" ".join(re.split("[।?]", script["greeting"])[2:])))):
        raise ValueError(f"The greeting in {path.name} must say the caller can ask for a person (इंसान) at any time.")
    texts = {"greeting": (script["greeting"], ("lender",)), **{q: (script["ask"][q], ()) for q in QUESTIONS},
             **{s: (script["say"][s], words) for s, words in SENTENCES.items()}}
    for name, (text, allowed) in texts.items():
        check_tags(text)
        used = set(re.findall(r"\{(\w*)\}", text))
        if used != set(allowed) or re.search(r"[{}]", re.sub(r"\{\w+\}", "", text)):
            raise ValueError(f"The '{name}' sentence in {path.name} must use exactly these words in curly brackets: "
                             f"{', '.join('{' + a + '}' for a in allowed) or 'none'}.")
    for name, (text, _) in texts.items():  # a pre-screen can't approve, reject or promise anything
        for sentence in re.split("[।?!]", plain(text)):
            if REFUSAL_RE.search(sentence) or DECISION_RE.search(sentence) and not re.search(r"नही|(?<!\S)not(?!\S)", sentence):
                raise ValueError(f"The '{name}' sentence in {path.name} sounds like a loan decision: {sentence.strip()!r}. "
                                 "This call may only say that someone may qualify, or that a person will look at it.")
    if not re.search(r"सकते|सकती|सकता|may ", script["say"]["may_qualify"]):
        raise ValueError(f"The 'may_qualify' sentence in {path.name} must say the caller may qualify (हो सकते हैं), not that they do.")
    return script


# ---------------------------------------------------------------------------
# One call: what is known so far, what to say next. No AI model and no network in here
# ---------------------------------------------------------------------------
MISSES = 3  # unclear answers to one question before a person takes over
START_MISSES = 2  # unclear answers to "may I start?" before the bot says goodbye
ASK_PERIOD_ABOVE = 200000  # an income this big, without "महीने" or "साल", is asked about
LIMITS = {"work_months": (0, 720), "income_amount": (1000, 100000000), "emi_per_month": (0, 10000000),
          "loan_amount": (1000, 1000000000), "loan_months": (1, 480)}


class Prescreen:
    def __init__(self, rules: dict, script: dict):
        self.rules, self.script, self.say = rules, script, script["say"]
        self.facts: dict = {}
        self.pending_income = 0.0  # an income heard without "a month" or "a year"
        self.stage, self.asked, self.misses = "start", "start", 0
        self.status, self.sums = "", {}  # status stays empty until the call has a result
        self.guard, self.safe = IdGuard(), ""  # safe: the caller's last words, with ID numbers hidden
        self.earlier: tuple = ({}, 0.0, "start", "start")  # how the call stood before the last turn

    def greeting(self) -> str:
        return self.script["greeting"].format(lender=self.script["lender"])

    def question(self) -> str:
        """Which question comes next, or 'confirm' when everything is known."""
        facts = self.facts
        if "work" not in facts:
            return "work" if "work_months" in facts else "work_and_months"
        if "work_months" not in facts:
            return "work_months"
        if self.pending_income:
            return "income_period"
        if "monthly_income" not in facts:
            return "income"
        if "emi" not in facts:
            return "emi"
        if "loan" not in facts:
            return "loan" if "loan_months" in facts else "loan_and_months"
        return "confirm" if "loan_months" in facts else "loan_months"

    def next_line(self) -> str:
        asked = self.question()
        self.misses = self.misses if asked == self.asked else 0
        self.asked = asked
        self.stage = "confirm" if asked == "confirm" else "ask"
        return self.read_back() if asked == "confirm" else self.script["ask"][asked]

    def read_back(self) -> str:
        """Every figure the calculator will use, for the caller to check."""
        f = self.facts
        month = ("करीब " if f["monthly_income"] != round(f["monthly_income"]) else "") + rupee_words(f["monthly_income"])
        income = self.say["income_year"].format(year=rupee_words(f["yearly_income"]), month=month) if f.get("yearly_income") \
            else self.say["income_month"].format(month=month)
        return self.say["read_back"].format(
            work=self.script["work_names"][f["work"]], work_time=time_words(f["work_months"]), income=income,
            emi=f"{rupee_words(f['emi'])} महीना" if f["emi"] else self.say["no_emi"],
            loan=rupee_words(f["loan"]), loan_time=time_words(f["loan_months"]))

    def finish(self, status: str, line: str) -> str:
        self.stage, self.status = "done", status
        return self.say[line]

    def miss(self, line: str, reask: str = "") -> str:
        self.misses += 1
        if self.stage == "start" and self.misses >= START_MISSES:  # no questions without a yes
            return self.finish("not_started", "declined")
        if self.misses >= MISSES:
            self.sums = {"to_check": [f"The answer to '{self.asked}' was not clear {MISSES} times"]}
            return self.finish("person", "person_now")
        return f"{self.say[line]} {reask}".strip()

    def ask_text(self) -> str:
        if self.stage == "start":
            return re.split(r"(?<=[।!])\s*", self.greeting())[-1]  # "क्या मैं शुरू करूँ?"
        return "" if self.stage == "confirm" else self.script["ask"][self.asked]

    def hear(self, text: str, take_notes) -> str:
        """One caller turn. take_notes(words) asks Evon for the tool arguments. Returns the line to say.
        ID numbers are hidden first, so Evon, the screen and the files only ever get self.safe."""
        text, hid = self.guard.hide(text, self.asked)
        self.safe = text
        if self.guard.last_was_id:  # "4821", then "यह मेरा ओटीपी है": undo what the turn before changed
            self.facts, self.pending_income, self.stage, self.asked = self.earlier
        self.earlier = (dict(self.facts), self.pending_income, self.stage, self.asked)
        if wants_person(text, self.asked in ("work", "work_and_months")):
            return self.finish("asked_for_person", "person_now")
        if hid or self.guard.last_was_id:
            return self.miss("no_ids", self.ask_text() or self.read_back())
        heard, answer = Heard(text), yes_or_no(text)
        if self.stage == "start":
            start = may_start(text)
            if start == "no":
                return self.finish("declined", "declined")
            if start != "yes":
                return self.miss("again", self.ask_text())
            line = self.next_line()
            if not heard.numbers and not set(words_of(text)) & WORK_WORDS:
                return line
            self.note(take_notes(text), text, heard)  # "हाँ, मैं नौकरी करता हूँ ...": a yes with an answer in it
            return self.next_line() if not self.status else self.say["person_result"]
        if self.stage == "confirm":
            if answer == "yes":
                return self.result()
            if answer == "no" and not heard.numbers and not set(words_of(text)) - YES - RIGHT - NO - FILLER - set(",।.!-"):
                return self.miss("what_to_change")
            if not heard.numbers and not set(words_of(text)) & (WORK_WORDS | LOAN_WORDS | ABOUT_INCOME):
                return self.miss("yes_or_no")  # "हाँ बोलिए": not a clear yes, and nothing to correct
        elif self.asked == "loan_months" and (months := bare_term(text)):
            self.facts["loan_months"] = months
            return self.next_line()
        elif self.asked == "income_period" and heard.any_period and not heard.numbers:
            if "other" in heard.any_period:
                return self.ask_monthly("income")
            if len(heard.any_period) == 1:
                self.set_income(self.pending_income, *heard.any_period)
                return self.next_line()
        return self.note(take_notes(text), text, heard)

    def ask_monthly(self, key: str) -> str:
        """The amount was for a week, a day, three months ... It is not converted: the caller gives the monthly figure."""
        for name in ("monthly_income", "yearly_income") if key == "income" else ("emi",):
            self.facts.pop(name, None)
        self.pending_income = 0.0 if key == "income" else self.pending_income
        self.stage, self.asked = "ask", key
        return self.miss("monthly_only", self.script["ask"][key])

    def set_income(self, amount: float, period: str) -> None:
        self.facts.pop("yearly_income", None)
        if period == "year":
            self.facts["yearly_income"] = amount
        self.facts["monthly_income"] = amount / 12 if period == "year" else amount
        self.pending_income = 0.0

    def note(self, args: dict, text: str, heard: Heard) -> str:
        """Take Evon's tool arguments, but only what the caller's own words back up."""
        changed, unsure, before, not_monthly = False, False, dict(self.facts), ""
        rupees, months = list(heard.rupees), list(heard.months)
        known = {"work_months": before.get("work_months"), "emi_per_month": before.get("emi"),
                 "loan_amount": before.get("loan"), "loan_months": before.get("loan_months"),
                 "income_amount": before.get("yearly_income") or before.get("monthly_income") or self.pending_income}
        # The question just asked goes first: one number can't answer two fields.
        first = {"income": "income_amount", "emi": "emi_per_month", "loan": "loan_amount", "loan_and_months": "loan_amount",
                 "loan_months": "loan_months"}.get(self.asked)
        for field in sorted(LIMITS, key=lambda name: name != first):
            try:
                value = float(str(args[field]).replace(",", ""))
            except (KeyError, ValueError):
                continue
            if field == "emi_per_month" and not value:
                words = set(words_of(text))
                none = words & NOT or 0.0 in map(value_of, words - set(",।.?!;-"))
                if not none or DONT_KNOW_RE.search(plain(text)) or not (self.asked == "emi" and not rupees or words & LOAN_WORDS):
                    unsure = unsure or self.asked == "emi"
                    continue
                self.facts["emi"], changed = 0.0, True
                continue
            pool = months if field.endswith("_months") else rupees
            # Evon can hear "पैंतीस हज़ार" and write 45000. If the caller gave one plain number for the question just asked,
            # that number is used. It is read back before any sums, like every other.
            plain_one = heard.plain_loan if field.startswith("loan") else heard.plain_income
            if field == first and value and value not in pool and value != known[field] and len(pool) == 1 and plain_one:
                value = float(pool[0])
            # An income can be for a month or a year. An EMI only for a month. Evon may also have converted it itself.
            rhythm = {"income_amount": {"other"}, "emi_per_month": {"other", "year"}}.get(field, set())
            if value in pool and heard.period[value] & rhythm if rhythm else False:
                pool.remove(value)
                not_monthly = field
                continue
            if rhythm and value not in pool and value != known[field] and any(heard.period[r] & rhythm for r in rupees):
                not_monthly = field
                continue
            if value not in pool:
                # Evon can repeat an earlier number, or fill a field with 0. Neither is an answer.
                unsure = unsure or bool(value) and value != known[field]
                continue
            pool.remove(value)
            if not LIMITS[field][0] <= value <= LIMITS[field][1]:
                unsure = True
            elif field == "income_amount":
                said = heard.period[value]
                if said == {"year"} and args.get("income_period") != "month":
                    self.set_income(value, "year")
                elif said != {"year"} and args.get("income_period") != "year" and (said == {"month"} or not said and value < ASK_PERIOD_ABOVE):
                    self.set_income(value, "month")  # the question asked for a monthly figure
                else:  # both were said, or neither, or Evon and the rules disagree: ask
                    self.pending_income = value
                    self.facts.pop("monthly_income", None)
                changed = True
            else:
                key = {"emi_per_month": "emi", "loan_amount": "loan"}.get(field, field)
                self.facts[key] = int(value) if key.endswith("months") else value
                changed = True
        if not not_monthly and first in ("income_amount", "emi_per_month") and self.asked not in self.facts and not changed \
                and any(heard.period[r] & ({"other"} if self.asked == "income" else {"other", "year"}) for r in rupees):
            not_monthly = first  # Evon left the amount out
        if self.asked == "emi" and "emi" in self.facts and rupees and "emi" not in before:
            self.facts.pop("emi")  # "तीन हज़ार और दो हज़ार": one of them would be left out, so ask for the total
            unsure = True
        work, asked_work = args.get("work"), self.asked in ("work", "work_and_months")
        if work in WORK and work != self.facts.get("work") and (asked_work or set(words_of(text)) & WORK_WORDS):
            self.facts["work"], changed = work, True
        elif work == "other" and asked_work:
            self.sums = {"to_check": ["The caller's work is not a job or their own business"]}
            return self.finish("person", "person_result")
        if not_monthly:
            return self.ask_monthly("income" if not_monthly == "income_amount" else "emi")
        if args.get("action") == "person" and not changed and not PERSON_RE.search(plain(text)):  # "मैं एजेंट हूँ" isn't asking for one
            return self.finish("asked_for_person", "person_now")
        if changed:
            self.misses = 0
        if unsure:
            if changed:
                self.next_line()  # keep the good parts, then ask for what is still missing
            return self.miss("exact", self.ask_text() or self.read_back())
        if self.facts != before or self.pending_income and changed:
            return self.next_line()
        if self.stage == "confirm":
            return self.miss("yes_or_no") if not heard.numbers else self.miss("what_to_change")
        return self.miss("only_loans" if args.get("action") == "other" else "again", self.ask_text())

    def result(self) -> str:
        self.sums = eligibility_calculator(self.rules, self.facts)
        if self.sums["result"] == "person":
            return self.finish("person", "person_result")
        line = self.finish("may_qualify", "may_qualify")
        return line.format(rate=half_words(self.rules["yearly_rate_percent"]), new_emi=rupee_words(round(self.sums["new_emi"], -2)))


# ---------------------------------------------------------------------------
# Evon: turns the caller's words into the calculator tool's arguments. It never writes a word the caller hears
# ---------------------------------------------------------------------------
SYSTEM = (
    "You take notes on a Hindi phone call about a loan. Call eligibility_calculator once, with only what the caller said "
    "in the latest turn. Leave out every field the caller did not mention. Never guess, add up or convert an income. "
    "Amounts are in rupees: डेढ़ लाख is 150000, साढ़े तीन लाख is 350000, पैंतालीस हज़ार is 45000. "
    "Times are in months: डेढ़ साल is 18. If the caller corrects a number, send only the new one. "
    "If the caller has no loan or EMI now, emi_per_month is 0."
)
TOOL = {"type": "function", "function": {
    "name": "eligibility_calculator",
    "description": "Pass on what the caller said in the latest turn.",
    "parameters": {"type": "object", "required": ["action"], "properties": {
        "action": {"type": "string", "enum": ["answer", "person", "other"],
                   "description": "answer = gives or corrects details; person = wants to talk to a human; other = anything else"},
        "work": {"type": "string", "enum": ["salaried", "self_employed", "other"],
                 "description": "salaried = has a job; self_employed = own work, shop or business; other = no work, student, retired"},
        "work_months": {"type": "integer", "description": "how long in this work, in months"},
        "income_amount": {"type": "number", "description": "income exactly as said, not converted"},
        "income_period": {"type": "string", "enum": ["month", "year"]},
        "emi_per_month": {"type": "number", "description": "EMI of loans the caller already has"},
        "loan_amount": {"type": "number", "description": "the new loan the caller wants"},
        "loan_months": {"type": "integer", "description": "time to repay the new loan, in months"}}}}}
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out


def thinking_off() -> dict:
    """Evon thinks before it answers unless asked not to. Other LLMs may reject reasoning_effort:
    set LLM_REASONING_EFFORT= (empty) in .env to leave it out, or to low/medium/high to change it."""
    effort = os.getenv("LLM_REASONING_EFFORT", "none").strip()
    return {"reasoning_effort": effort} if effort else {}


def llm_api_key() -> str:
    """LLM_API_KEY if set. Otherwise your Gnani key, but only for a Gnani endpoint, so it never goes to another provider."""
    from urllib.parse import urlparse

    if key := os.getenv("LLM_API_KEY", "").strip():
        return key
    host = urlparse(os.getenv("LLM_BASE_URL", "").strip()).hostname or ""
    if host in ("localhost", "127.0.0.1", "::1"):
        return "not-needed"  # a local server such as Ollama takes no key
    if host and not any(host == d or host.endswith("." + d) for d in ("vachana.ai", "gnani.ai")):
        raise ValueError(f"Set LLM_API_KEY in your .env file to your key for {host}. "
                         "The Gnani key is only sent to Gnani's own endpoint.")
    return TimbreClient().api_key  # the same check, and the same message, as for the voice


def evon_client():
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
    import logging

    from openai import OpenAI
    logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
    return OpenAI(base_url=os.environ["LLM_BASE_URL"].strip(), api_key=llm_api_key(), max_retries=0, timeout=30)


def ask_evon(llm, usage: dict, question: str, text: str) -> dict:
    """One Evon request, sent again when it is busy. Returns the tool's arguments, or {} if there are none."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"].strip(), temperature=0.0, max_tokens=150, **thinking_off(),
                messages=[{"role": "system", "content": SYSTEM},
                          {"role": "user", "content": f"Question asked: {question}\nCaller's latest turn: {text}"}],
                tools=[TOOL], tool_choice="required")
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["input"] += getattr(response.usage, "prompt_tokens", 0) or 0
    usage["output"] += getattr(response.usage, "completion_tokens", 0) or 0
    calls = response.choices[0].message.tool_calls or []
    try:
        args = json.loads(calls[0].function.arguments) if calls else {}
    except json.JSONDecodeError:  # cut off or malformed: treated as not understood, so the caller is asked again
        return {}
    return args if isinstance(args, dict) else {}


# ---------------------------------------------------------------------------
# Prisma: one REST request per caller turn
# ---------------------------------------------------------------------------
STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def read_wav(path: Path) -> bytes:
    with wave.open(io.BytesIO(path.read_bytes()), "rb") as w:
        if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, RATE):
            raise ValueError(f"{path.name} must be a 16-bit mono WAV at {RATE} Hz. Convert it with: "
                             f"ffmpeg -i {path.name} -ac 1 -ar {RATE} new.wav")
        return w.readframes(w.getnframes())


def wav_bytes(pcm: bytes) -> bytes:
    made = io.BytesIO()
    with wave.open(made, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)
    return made.getvalue()


def seconds_of(pcm: bytes) -> float:
    return len(pcm) / 2 / RATE


def transcribe(path: Path, script: dict, key: str) -> str:
    import requests

    data = {"model": STT_MODEL, "language_code": "hi-IN", "format": "transcribe", "topic": "loan enquiry",
            "keyterms": json.dumps(script["listen_for"], ensure_ascii=False)}
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=data, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the turn again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return (response.json().get("transcript") or "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


# ---------------------------------------------------------------------------
# The commands: check, make-sample and call
# ---------------------------------------------------------------------------
def load_callers(path: Path, only: str = "") -> list[dict]:
    callers = load_json(path)["callers"]
    if not isinstance(callers, list) or not callers or not all(isinstance(c, dict) for c in callers):
        raise ValueError(f"callers in {path.name} must be a list with at least one caller. Copy one from sample_callers.json.")
    for caller in callers:
        if not re.fullmatch(r"[A-Za-z0-9_]+", str(caller["id"])):
            raise ValueError(f"Caller id '{caller['id']}' must be letters, numbers and _ only.")
        caller["id"] = str(caller["id"])
        check_voice(caller["voice"], f"caller {caller['id']}")
        turns = caller["turns"]
        if not isinstance(turns, list) or not turns or not all(isinstance(turn, str) and turn.strip() for turn in turns):
            raise ValueError(f"turns of caller {caller['id']} must be a list of sentences in quotes, with at least one.")
        for text in turns:
            check_tags(text)
    ids = [c["id"] for c in callers]
    if len({i.lower() for i in ids}) != len(ids):  # Windows and Mac see Ravi.wav and ravi.wav as one file
        raise ValueError(f"Two callers in {path.name} have the same id. Give each caller their own id.")
    if only and only not in ids:
        raise ValueError(f"No caller '{only}' in {path.name}. Choose one of: {', '.join(ids)}.")
    return [c for c in callers if only in ("", c["id"])]


def shown(text: str) -> str:
    return " ".join(TAG_RE.sub("", text).split())


def make_sample(path: Path, out: Path) -> None:
    client, billable, count = TimbreClient(), 0, 0
    for caller in load_callers(path):
        for n, text in enumerate(caller["turns"], start=1):
            wav = out / caller["id"] / f"turn_{n}.wav"
            client.synthesize(text, voice=caller["voice"], language="hi-IN", audio_config=AUDIO, output_file=wav)
            billable, count = billable + len(text), count + 1
            print(f"  {caller['id']:<10} turn {n}  {seconds_of(read_wav(wav)):4.1f}s  {shown(text)}")
    print(f"Saved {count} recordings to {out}. Billable characters: {billable}")


RESULTS = {"may_qualify": "may qualify for a full application", "person": "a person will look at this",
           "asked_for_person": "the caller asked for a person", "declined": "the caller did not want to start",
           "not_started": "no clear yes to start",
           "unfinished": "the call ended early"}


class Results:
    """The result files in --out. They are saved after every call, so a problem later never loses a finished call.
    calls.json holds everything; prescreens.csv is made from it. Callers from earlier runs stay in both."""

    def __init__(self, out: Path, callers: list[dict]):
        self.out, self.names = out, {}
        if out.exists() and not out.is_dir():
            raise ValueError(f"--out {out} is a file. Give a folder name.")
        out.mkdir(parents=True, exist_ok=True)
        self.calls, self.turns = self.read("calls.json", list), self.read("evon_turns.json", dict)
        again = [c["id"] for c in callers if c["id"] in {call["caller"] for call in self.calls} | set(self.turns)]
        old = [out / name for name in ("prescreens.csv", "calls.json", "evon_turns.json") if (out / name).exists()]
        try:
            edited = (out / "prescreens.csv").exists() and (out / "prescreens.csv").read_bytes() != self.csv()
        except PermissionError:
            edited = False  # open in Excel: it won't be replaced either
        if again or edited or self.broken:
            self.keep_copy(old + [out / f"{caller}.wav" for caller in again if (out / f"{caller}.wav").exists()])

    broken = False

    def read(self, name: str, kind: type):
        path = self.out / name
        if not path.exists():
            return kind()
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            if isinstance(data, kind) and (kind is dict or all(isinstance(c, dict) and "caller" in c and "row" in c for c in data)):
                return data
        except (ValueError, OSError):
            pass
        self.broken = True  # not written by this program, or changed by hand: kept as a copy, not mixed in
        return kind()

    def keep_copy(self, files: list[Path]) -> None:
        n = 1
        while (self.out / f"earlier_{n}").exists():
            n += 1
        folder = self.out / f"earlier_{n}"
        folder.mkdir()
        for path in files:
            try:
                shutil.copy2(path, folder / path.name)
            except PermissionError:
                if path.suffix != ".csv":  # calls.json has everything the CSV has, so a locked CSV can be skipped
                    raise ValueError(f"{path} is open in another program. Close it and run again.") from None
        print(f"Note: {self.out} already has results. A copy of them is now in {folder}.")

    def csv(self) -> bytes:
        text = io.StringIO(newline="")
        writer = csv.DictWriter(text, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(call["row"] for call in self.calls)
        return text.getvalue().encode("utf-8-sig")  # utf-8-sig: Excel shows Hindi properly

    def write(self, name: str, content: bytes) -> None:
        """Write a new file, then swap it in, so a crash never leaves half a file. If the old one is open in Excel,
        save under the next free name and say so."""
        path, new = self.out / name, self.out / f"{name}.new"
        path.parent.mkdir(exist_ok=True)
        new.write_bytes(content)
        for wait in (0.2, 0.5, 0):  # OneDrive or a virus scanner can hold a file for a moment
            try:
                new.replace(path)
                break
            except PermissionError:
                time.sleep(wait)
        else:
            if name not in self.names:
                n = 2
                while path.with_name(f"{path.stem}_{n}{path.suffix}").exists():
                    n += 1
                self.names[name] = path.with_name(f"{path.stem}_{n}{path.suffix}")
                print(f"  note    {path} is open in another program, such as Excel, so the results are in {self.names[name].name} instead.")
            new.replace(self.names[name])
            return
        if name in self.names:  # it was closed during the run: the usual file is complete again
            self.names.pop(name).unlink(missing_ok=True)
            print(f"  note    {path} is free again and has every call.")

    def add(self, call: dict, turns: list[dict], sound: bytes) -> None:
        self.calls = [c for c in self.calls if c["caller"] != call["caller"]] + [call]
        self.turns[call["caller"]] = turns
        for name, content in (("calls.json", self.calls), ("evon_turns.json", self.turns)):
            self.write(name, (json.dumps(content, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        self.write("prescreens.csv", self.csv())
        if sound:
            self.write(f"{call['caller']}.wav", wav_bytes(sound))


CSV_COLUMNS = ("caller", "result", "for_the_person", "work", "months_in_work", "monthly_income", "current_emi", "loan",
               "loan_months", "new_emi_estimate")


def csv_row(caller: str, call: Prescreen) -> dict:
    facts = call.facts
    return {"caller": caller, "result": RESULTS[call.status or "unfinished"], "for_the_person": "; ".join(call.sums.get("to_check", [])),
            "work": facts.get("work", ""), "months_in_work": facts.get("work_months", ""),
            "monthly_income": round(facts["monthly_income"]) if "monthly_income" in facts else "",
            "current_emi": round(facts["emi"]) if "emi" in facts else "", "loan": round(facts.get("loan", 0)) or "",
            "loan_months": facts.get("loan_months", ""), "new_emi_estimate": call.sums.get("new_emi", "")}


def take_calls(args) -> None:
    rules, script, callers = load_rules(args.rules), load_script(args.script), load_callers(args.callers, args.only)
    clips: dict = {}
    if not args.text:
        for caller in callers:
            for n in range(1, len(caller["turns"]) + 1):
                wav = args.audio / caller["id"] / f"turn_{n}.wav"
                if not wav.exists():
                    raise ValueError(f"{wav} is missing. Run make-sample first, or pass --text.")
                clips[caller["id"], n] = pcm = read_wav(wav)
                if not 0.3 <= seconds_of(pcm) <= 30:
                    raise ValueError(f"{wav.name} is {seconds_of(pcm):.1f} s. Each caller turn must be 0.3 to 30 seconds.")
    replay = {} if args.llm else load_json(args.replay)
    for caller in callers:
        saved = replay.get(caller["id"], [])
        if not args.llm and (not isinstance(saved, list) or len(saved) < len(caller["turns"])):
            raise ValueError(f"{args.replay.name} has no saved turns for '{caller['id']}'. Run without --no-llm.")
    client = None if args.text else TimbreClient()  # first, so a missing key gives its own clear message
    llm = evon_client() if args.llm else None
    results = Results(args.out, callers)
    usage, spent = {"calls": 0, "input": 0, "output": 0}, {"characters": 0, "seconds": 0.0}
    if rules["example_only"]:
        print(f"Note: {args.rules.name} holds made-up example rules, not any lender's policy.")
    made: dict[str, bytes] = {}  # sentences already spoken in this run are used again, not paid for again
    done, failed = 0, []

    def speak(line: str) -> bytes:
        print(f"  bot     {shown(line)}", flush=True)
        if client and line not in made:
            sound = client.synthesize(line, voice=script["voice"], language="hi-IN", audio_config=AUDIO)
            spent["characters"] += len(line)
            name = f"voice/{hashlib.sha1(line.encode()).hexdigest()[:12]}.wav"
            results.write(name, sound)
            with wave.open(io.BytesIO(sound)) as w:
                made[line] = w.readframes(w.getnframes())
        return made.get(line, b"")

    def take_one(caller: dict) -> None:
        call, turns = Prescreen(rules, script), []
        line = call.greeting()
        sound = [speak(line)]  # bot, caller, bot, caller ...
        for n, scripted in enumerate(caller["turns"], start=1):
            if call.status:
                print(f"  note    {len(caller['turns']) - n + 1} recorded turn(s) not used: the call was already over")
                break
            text, clip = scripted, clips.get((caller["id"], n), b"")
            if client:
                text = transcribe(args.audio / caller["id"] / f"turn_{n}.wav", script, client.api_key)
                spent["seconds"] += seconds_of(clip)
            before, noted = line, []

            def take_notes(words: str) -> dict:
                got = ask_evon(llm, usage, shown(before), words) if llm else replay[caller["id"]][n - 1].get("evon") or {}
                noted.append(got)
                return got

            line = call.hear(text, take_notes)
            if call.guard.last_was_id and turns:  # "4821", then "यह मेरा ओटीपी है"
                if turns[-1]["facts"] != call.earlier[0] and client:  # the bot may have read the number back
                    (args.out / f"voice/{hashlib.sha1(before.encode()).hexdigest()[:12]}.wav").unlink(missing_ok=True)
                    made.pop(before, None)
                turns[-1].update(caller=HIDDEN, evon={}, facts=dict(call.earlier[0]), bot=HIDDEN)
                sound[-2:] = [bytes(len(part)) for part in sound[-2:]]
                print("  note    the number in the turn before was an ID. It is taken out of the call and its files.")
            print(f"  caller  {call.safe}")
            if noted:
                print(f"    tool  eligibility_calculator({', '.join(f'{k}={v}' for k, v in noted[0].items())})")
            if call.sums.get("result"):
                print(f"    sums  new EMI Rs {call.sums['new_emi']:,}, all EMIs Rs {call.sums['all_emis']:,}, "
                      f"example limit Rs {call.sums['emi_limit']:,}")
            sound += [bytes(len(clip)) if HIDDEN in call.safe else clip, speak(line)]  # an ID is silent in the recording too
            turns.append({"caller": call.safe, "evon": noted[0] if noted else None, "facts": dict(call.facts), "bot": shown(line)})
        status = call.status or "unfinished"
        print(f"  result  {RESULTS[status]}" + "".join(f"\n          - {why}" for why in call.sums.get("to_check", [])))
        gap = bytes(RATE // 2 * 2)
        results.add({"caller": caller["id"], "result": status, "example_rules": rules["example_only"], "facts": call.facts,
                     "sums": call.sums, "row": csv_row(caller["id"], call), "greeting": call.greeting(), "turns": turns},
                    [{"heard": t["caller"], "evon": t["evon"]} for t in turns], b"".join(part + gap for part in sound) if client else b"")

    for i, caller in enumerate(callers):
        print(f"Caller {caller['id']}:")
        try:
            take_one(caller)
            done += 1
        except Exception as err:  # one caller's problem must not lose the others
            if not isinstance(err, (TimbreError, ValueError, OSError)):
                err = f"{type(err).__name__}: {err}"
            failed.append(caller["id"])
            print(f"  failed  {err}")
            if len(failed) > 1 and failed[-2] == callers[i - 1]["id"]:  # two in a row: the key or the network, not the caller
                failed += [c["id"] for c in callers[i + 1:]]
                break
    where = f" to {args.out}"
    print(f"Saved {done} call(s){where if done else ''}. Billable characters: {spent['characters']}. Prisma audio: {spent['seconds']:.1f} s. "
          f"Evon: {usage['calls']} call(s), {usage['input'] + usage['output']} tokens ({usage['output']} of them output).")
    if failed:
        raise ValueError(f"{len(failed)} call(s) not finished: {', '.join(failed)}. The reason is next to 'failed' above. "
                         f"Finished calls are saved. To take one again, add --only {failed[0]}")


def check(args) -> None:
    rules = load_rules(args.rules)
    for name in ("work_months", "income", "emi", "loan", "loan_months"):
        low = 0 if name in ("work_months", "emi") else 1
        if getattr(args, name) < low:
            raise ValueError(f"--{name.replace('_', '-')} must be {low} or more.")
    if args.loan_months > 480:
        raise ValueError("--loan-months must be 480 or less.")
    sums = eligibility_calculator(rules, {"work": args.work, "work_months": args.work_months, "monthly_income": args.income,
                                          "emi": args.emi, "loan": args.loan, "loan_months": args.loan_months})
    if rules["example_only"]:
        print(f"Note: {args.rules.name} holds made-up example rules, not any lender's policy.")
    print(f"New EMI Rs {sums['new_emi']:,}, all EMIs Rs {sums['all_emis']:,}, example limit Rs {sums['emi_limit']:,}")
    print(f"Result: {RESULTS[sums['result']]}" + "".join(f"\n  - {why}" for why in sums["to_check"]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    k = sub.add_parser("check", help="try the rules on typed numbers (free, no key)")
    k.add_argument("--work", choices=WORK, required=True)
    k.add_argument("--work-months", type=int, required=True, help="months in this work")
    k.add_argument("--income", type=int, required=True, help="rupees a month")
    k.add_argument("--emi", type=int, default=0, help="rupees a month already paid on other loans")
    k.add_argument("--loan", type=int, required=True, help="rupees wanted")
    k.add_argument("--loan-months", type=int, required=True, help="months to repay")
    k.add_argument("--rules", type=Path, default=HERE / "loan_rules.json")
    m = sub.add_parser("make-sample", help="voice the sample callers with Timbre 3")
    m.add_argument("--callers", type=Path, default=HERE / "sample_callers.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_callers")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    c = sub.add_parser("call", help="take the sample calls")
    c.add_argument("--callers", type=Path, default=HERE / "sample_callers.json")
    c.add_argument("--audio", type=Path, default=HERE / "sample_callers", help="folder with CALLER_ID/turn_N.wav")
    c.add_argument("--rules", type=Path, default=HERE / "loan_rules.json")
    c.add_argument("--script", type=Path, default=HERE / "call_script.json")
    c.add_argument("--only", default="", help="take just this caller's call")
    c.add_argument("--text", action="store_true", help="use the callers' words as text: no Prisma, no Timbre")
    c.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays --replay instead of asking Evon (free)")
    c.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    c.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()
    if args.command == "check":
        check(args)
    elif args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_callers", args.force)
        try:
            make_sample(args.callers, args.out)
        except PermissionError as err:
            raise ValueError(f"{err.filename} is open in another program. Close it and run again.") from None
    else:
        take_calls(args)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")  # Hindi in a file or a pipe on Windows
    run(main)
