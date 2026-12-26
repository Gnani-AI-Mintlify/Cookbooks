"""Test capture_address.py for free, against a pretend Timbre and Prisma service. No credits, no network.

    python dry_run.py capture_address.py call --no-llm --out out/test
    python dry_run.py selftest

The first line makes the sample calls. The second checks what customers may say (check_phrases.json), whole
conversations with wrong answers from Evon mixed in, and what can go wrong with files. It prints one line for each group.

Instead of a voice, the pretend Timbre service sends back a quiet beep whose length grows
with the text (about 0.08 s per character, like a real voice). Instead of listening, the
pretend Prisma service returns what Prisma heard in each sample recording on a real run,
saved in sample_evon_turns.json. Any other recording is "heard" as a fixed Hindi sentence.

Evon (the AI that sorts the words) is not pretended. Add --no-llm, so its answers saved in
sample_evon_turns.json are replayed instead. The word checks, the PIN code check, the
read-back and the yes or no are the real ones.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many characters a real run would bill.
"""

from __future__ import annotations

import contextlib
import io
import json
import math
import os
import runpy
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import requests

SECONDS_PER_CHAR = 0.08  # measured on live Timbre 3 audio (Hindi)
DRY_RUN_TRANSCRIPT = "यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।"  # what fake Prisma (speech-to-text) returns
HERE = Path(__file__).resolve().parent
LOG: list[dict] = []
HEARD: dict[tuple[str, str], str] = {}  # (customer, recording) -> what Prisma heard on a real run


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
    n = int(rate * max(0.3, len(text) * SECONDS_PER_CHAR / speed))
    wave_shape = b"".join(struct.pack("<h", int(800 * math.sin(i * math.tau / 100))) for i in range(100))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(cfg.get("num_channels", 1))
        w.setsampwidth(cfg.get("sample_width", 2))
        w.setframerate(rate)
        w.writeframes((wave_shape * (n // 100 + 1))[:2 * n])
    data = bytearray(buf.getvalue())
    # The real API writes an "unknown length" header; copy that so the header fix gets tested too.
    data[4:8] = data[40:44] = struct.pack("<I", 0xFFFFFFFF)
    return bytes(data)


def fake_post(url, headers=None, json=None, timeout=None, data=None, files=None, **_):
    if "/stt/" in url:  # Prisma speech-to-text
        form = dict(data or {})
        LOG.append({"url": url, "form": form, "files": sorted((files or {}).keys())})
        audio = Path(getattr(((files or {}).get("audio_file") or ("", None))[1], "name", ""))
        return FakeResponse(b"", {"success": True, "transcript": HEARD.get((audio.parent.name, audio.name), DRY_RUN_TRANSCRIPT)})
    body = json or {}  # Timbre 3 text-to-speech: a beep instead of a voice
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {}), body.get("speed", 1.0)))


# ---------------------------------------------------------------------------
# selftest: free, no network, no key
# ---------------------------------------------------------------------------
NAMES = ["मीरा शर्मा", "मीरा", "Meera Sharma", "Meera"]


def asked_call(c, asked: str = "ask_address"):
    """A call after the first yes, with one question open."""
    call = c.AddressCall(c.load_script(HERE / "call_script.json"), {"id": "T", "name": NAMES[0], "name_in_english": NAMES[2], "phone": "0"})
    call.hear("हाँ", None)
    call.asked = asked
    return call


def whole_call(c, said: str, evon: dict):
    """The address in one turn, then plain answers to whatever is still asked, then a yes."""
    call = asked_call(c)
    call.hear(said, lambda question, text: evon)
    for _ in range(8):
        if call.status:
            break
        city, state = call.value("city"), c.STATE_OF.get(c.said(call.value("state"))) or c.STATE_OF.get(c.said(call.value("city")))
        for name in c.CITY_STATES.get(c.said(city), []) if city and not state else []:
            state = name
        state = state or "Maharashtra"
        names, pins = c.STATES[state]
        place = [*([] if city else [c.CITIES[state].split("|")[0]]), *([] if call.value("state") or state == "Delhi" else [names.split("|")[0]]), pins.split()[0] + "0001"]
        answer, notes = {"ask_landmark": ("सरकारी स्कूल के सामने", {"landmarks": ["सरकारी स्कूल के सामने"]}), "ask_position": ("सामने", {}), "ask_house": ("मकान नंबर 77", {}),
                         "ask_area": ("शिव कॉलोनी", {"area": "शिव कॉलोनी"}), "confirm": ("हाँ, सही है", {})}.get(call.asked, (", ".join(place), {}))
        call.hear(answer, lambda question, text, notes=notes: notes)
    return call


def unplaced(c, call, said: str) -> list[str]:
    """Words of one answer that are in no field, not in also_said, and weren't ruled out. There must be none."""
    values = [*call.placed, *call.other, *(p["value"] for pieces in call.fields.values() for p in pieces)]
    have = {k for v in values for k in c.words_of(v)}
    return [k for k in c.words_of(said) if k not in have | c.FILLER | c.NOT | c.SORRY]


def check_phrase(c, p: dict) -> tuple[object, bool]:
    """What the program makes of one line of check_phrases.json, and whether that is right."""
    kind, said, want = p["kind"], p["said"], p.get("expect")
    if kind == "stop":
        got = c.refuses_calls(said)
    elif kind == "who":
        who, words = c.who_is_it(said, NAMES, True), c.said(said)
        got = "stop" if c.refuses_calls(said) else "not_me" if who in ("wrong_number", "someone_else") else \
            "later" if c.LATER_RE.search(words) or c.BUSY_RE.search(words) else who
        return got, got in want if isinstance(want, list) else got == want
    elif kind == "pin":
        safe, hid, _ = c.Guard().hide(said, "pin")
        got = (c.find_pin(c.Tokens(c.settle(safe)[0]))[0] if not hid else "") or "ask"
    elif kind == "confirm":
        got = "yes" if c.clear_yes(said) else "not_yes"
    elif kind == "calls":  # "" = nothing against calls, "limit" = a note for a person, "stop" = never again
        got = c.call_wish(said)
        return got, got in want
    elif kind == "address":  # one whole call. "clean" ends confirmed, "person" does not, and no part gets lost
        call = whole_call(c, said, p["evon"])
        have = {k for v in [*call.notes, *call.other, *(piece["value"] for pieces in call.fields.values() for piece in pieces)] for k in c.words_of(v)}
        lost = [part for part in p["kept"] if not set(c.words_of(part)) <= have]
        return (call.status, call.notes, lost), call.status == {"clean": "confirmed", "person": "needs_person"}[want] and not lost
    elif kind == "wrong":  # after the first yes. "Don't call me" also ends the call, and also blocks the number
        call = asked_call(c)
        call.hear(said, lambda question, text: {})
        got = call.status in ("wrong_number", "do_not_call")
    elif kind == "words":  # every name whole, with Evon's help and without it, and no word lost
        got, right = [], True
        for evon in ({}, {"landmarks": p["names"]} if p["asked"] == "landmark" else dict(zip(("building", "area", "street"), p["names"]))):
            call = asked_call(c, f"ask_{p['asked']}")
            call.hear(said, lambda question, text: evon)
            have = [c.said(v) for v in [*call.other, *(piece["value"] for pieces in call.fields.values() for piece in pieces)]]
            right &= all(any(c.said(name) in v for v in have) for name in p["names"]) and not unplaced(c, call, said)
            got.append(have)
        return got, right
    elif kind == "secret":
        guard, safe = c.Guard(), []
        for turn in said.split("|"):
            text, _, late = guard.hide(turn, p["stage"])
            if late:
                safe[-1] = c.HIDDEN
            safe.append(text)
        got = " | ".join(safe)
        return got, not any(x in got for x in p["gone"]) and all(x in got for x in p.get("kept", [])) and (bool(p["gone"]) == (c.HIDDEN in got))
    else:  # parts: compared without the label words, so "302" and "फ्लैट 302" count as the same
        labels = c.FLAT | c.FLOOR | c.WING | c.NUMBER_WORD
        bare = lambda text: " ".join(k for k in c.words_of(text) if k not in labels)
        t, got = c.Tokens(c.settle(said)[0]), {}
        for field, _, a, b in c.fixed_parts(t):
            got.setdefault(field, []).append(t.slice(a, b))
        got["positions"] = [name for name, _, _ in c.find_positions(t)]
        return got, all(got["positions"] == v if f == "positions" else [bare(x) for x in got.get(f, [])] == [bare(x) for x in (v if isinstance(v, list) else [v])]
                        for f, v in want.items())
    return got, got == want


HOME = ("फ्लैट नंबर 302, बी विंग, तीसरी मंज़िल, सनराइज़ अपार्टमेंट, गली नंबर 5, कोरमंगला",
        {"flat": "302, बी विंग", "building": "सनराइज़ अपार्टमेंट", "street": "गली नंबर 5", "area": "कोरमंगला", "city": "बेंगलुरु", "state": "कर्नाटक"})  # nobody said a city
TEMPLE, CITY = ("हनुमान मंदिर के सामने", {"landmarks": ["हनुमान मंदिर"]}), "बेंगलुरु, कर्नाटक, पिन कोड 560034"
DONE = ["हाँ, बोल रही हूँ", HOME, TEMPLE, CITY]  # up to the first read-back
ALL_RIGHT = {"flat": "फ्लैट नंबर 302", "floor": "तीसरी मंज़िल", "wing": "बी विंग", "building": "सनराइज़ अपार्टमेंट", "street": "गली नंबर 5", "sector": "",
             "area": "कोरमंगला", "landmark": "हनुमान मंदिर के सामने", "city": "बेंगलुरु", "state": "कर्नाटक", "pin_code": "560034"}
# (name, turns, result, fields that must differ from ALL_RIGHT). A turn is the words, or the words and what Evon answers
CONVERSATIONS = [
    ("a plain call", [*DONE, "हाँ, सही है"], "confirmed", {}),
    ("behind, not opposite", [*DONE, "नहीं, मंदिर के सामने नहीं, मंदिर के पीछे", "हाँ, सही है"], "confirmed", {"landmark": "हनुमान मंदिर के पीछे"}),
    ("the short way", [*DONE, "सामने नहीं पीछे", "हाँ"], "confirmed", {"landmark": "हनुमान मंदिर के पीछे"}),
    ("the other way round", [*DONE, "मंदिर के बगल में है, सामने नहीं", "हाँ"], "confirmed", {"landmark": "हनुमान मंदिर के बगल"}),
    ("lane 5, no, 7", [*DONE, "गली नंबर 5 नहीं, 7", "जी हाँ, सही है"], "confirmed", {"street": "गली नंबर 7"}),
    ("5, no, 7, without a label", [*DONE, "5 नहीं 7 है", "हाँ"], "confirmed", {"street": "गली नंबर 7"}),
    ("flat 304, C wing", [*DONE, "फ्लैट 304 है, सी विंग", "हाँ सही"], "confirmed", {"flat": "फ्लैट 304", "wing": "सी विंग"}),
    ("a floor is not a flat", [*DONE, "तीसरी नहीं, चौथी मंज़िल", "हाँ"], "confirmed", {"floor": "चौथी मंज़िल"}),
    ("another building only", [*DONE, ("बिल्डिंग का नाम सनशाइन टावर्स है", {"building": "सनशाइन टावर्स", "city": "दिल्ली"}), "हाँ सही"], "confirmed", {"building": "सनशाइन टावर्स"}),
    ("another area", [*DONE, ("कोरमंगला नहीं, एचएसआर लेआउट", {"area": "एचएसआर लेआउट"}), "हाँ"], "confirmed", {"area": "एचएसआर लेआउट"}),
    ("Evon keeps the ruled-out area", [*DONE, ("कोरमंगला नहीं, एचएसआर लेआउट", {"area": "कोरमंगला"}), "हाँ सही है"], "needs_person", {}),
    ("Evon invents an area", [*DONE, "नहीं", ("इलाका गलत है", {"area": "HSR", "flat": "999"}), "हाँ"], "needs_person", {}),
    ("a yes to 'what should I change?'", [*DONE, "नहीं", "हाँ"], "", {}),
    ("another PIN code", [*DONE, "पिन कोड 560043 है", "हाँ"], "confirmed", {"pin_code": "560043"}),
    ("a yes with something added", [*DONE, "हाँ, और दूसरी मंज़िल"], "", {"floor": "दूसरी मंज़िल"}),
    ("two unclear answers", [*DONE, "पता नहीं", "देखते हैं"], "needs_person", {}),
    ("PIN code of another state, twice", ["हाँ", HOME, TEMPLE, "पुणे, महाराष्ट्र, 560034", "पुणे, महाराष्ट्र, 560034"], "needs_person", {"city": "पुणे", "state": "महाराष्ट्र"}),
    ("PIN code of another state, then right", ["हाँ", HOME, TEMPLE, "पुणे, महाराष्ट्र, 560034", "बेंगलुरु, कर्नाटक, 560034", "हाँ"], "confirmed", {}),
    ("five digits, then six", ["हाँ", HOME, TEMPLE, "बेंगलुरु, कर्नाटक", "पाँच छह शून्य तीन चार", "पाँच छह डबल ज़ीरो तीन चार", "हाँ"], "confirmed", {}),
    ("a landmark without a place word", ["हाँ", HOME, ("हनुमान मंदिर", {"landmarks": ["हनुमान मंदिर"]}), "पीछे", CITY, "हाँ"], "confirmed", {"landmark": "हनुमान मंदिर के पीछे"}),
    ("another place as the answer", ["हाँ", HOME, ("हनुमान मंदिर", {}), ("स्टेट बैंक के पीछे", {}), "पास में", CITY, "हाँ"], "confirmed", {"landmark": "हनुमान मंदिर के पास, स्टेट बैंक के पीछे"}),
    ("no, another place", ["हाँ", HOME, ("हनुमान मंदिर", {}), ("नहीं, स्टेट बैंक के पीछे", {}), CITY, "हाँ"], "confirmed", {"landmark": "स्टेट बैंक के पीछे"}),
    ("a lane in the answer", ["हाँ", ("फ्लैट 302, सनराइज़ अपार्टमेंट, कोरमंगला", {"building": "सनराइज़ अपार्टमेंट", "area": "कोरमंगला"}), ("हनुमान मंदिर", {}), "मंदिर के पीछे वाली गली नंबर 4 में", CITY, "हाँ"], "confirmed",
     {"flat": "फ्लैट 302", "floor": "", "wing": "", "street": "गली नंबर 4", "landmark": "हनुमान मंदिर के पीछे"}),
    ("call me when you reach", ["हाँ", (HOME[0] + "। पहुँचकर इसी नंबर पर फोन कर लीजिएगा।", HOME[1]), TEMPLE, CITY, "हाँ सही है, आकर फोन कर देना"], "confirmed", {}),
    ("not at night", [*DONE, "हाँ सही है, रात में फोन मत करना"], "needs_person", {}),
    ("no landmark", ["हाँ", HOME, "कोई लैंडमार्क नहीं है", CITY, "हाँ सही है"], "confirmed", {"landmark": ""}),
    ("Evon changes the place word", ["हाँ", HOME, ("हनुमान मंदिर के पास", {"landmarks": ["हनुमान मंदिर के पीछे"]})], "", {"landmark": "हनुमान मंदिर के पास", "city": "", "state": "", "pin_code": ""}),
    ("Evon leaves out a number", ["हाँ", ("302 सनराइज़ अपार्टमेंट 45 कोरमंगला", {"flat": "302", "building": "सनराइज़ अपार्टमेंट", "area": "कोरमंगला"}), TEMPLE, CITY, "हाँ, सही है"],
     "needs_person", {"flat": "302", "floor": "", "wing": "", "street": ""}),
    ("Evon misses the landmark", ["हाँ", HOME, "हनुमान मंदिर के सामने", CITY, "हाँ"], "confirmed", {}),
    ("Evon misses two landmarks", ["हाँ", HOME, "near SBI ATM, opposite the water tank", CITY, "हाँ"], "confirmed", {"landmark": "near SBI ATM, opposite the water tank"}),
    ("leave it with a neighbour", ["हाँ", HOME, "पड़ोसी के पास छोड़ दो"], "", {"landmark": "", "city": "", "state": "", "pin_code": ""}),
    ("Evon spells the area another way", ["हाँ", (HOME[0], HOME[1] | {"area": "कोरामंगला"}), TEMPLE, CITY, "हाँ"], "confirmed", {}),
    ("don't call me, at the read-back", [*DONE, "हाँ सही है, पर दोबारा कॉल मत करना"], "do_not_call", {}),
    ("a person, please", ["हाँ", "मुझे किसी इंसान से बात करनी है"], "needs_person", dict.fromkeys(ALL_RIGHT, "")),
    ("wrong number", ["रॉन्ग नंबर है"], "wrong_number", dict.fromkeys(ALL_RIGHT, "")),
    ("the husband answers", ["मैं उनका पति बोल रहा हूँ"], "someone_else", dict.fromkeys(ALL_RIGHT, "")),
    ("what is in the parcel?", ["हाँ", "पार्सल में क्या है?", HOME, TEMPLE, CITY, "हाँ"], "confirmed", {}),
    ("an OTP, then the address", ["हाँ", "मेरा ओटीपी है 4821", HOME, TEMPLE, CITY, "हाँ"], "confirmed", {}),
    ("1204, no, 1402", ["हाँ", (HOME[0].replace("302", "1204"), HOME[1] | {"flat": "1204"}), TEMPLE, CITY, "1204 नहीं, 1402", "हाँ, सही है"], "confirmed", {"flat": "फ्लैट नंबर 1402"}),
    ("wrong number after the first yes", ["हाँ", "रॉन्ग नंबर है भाई"], "wrong_number", dict.fromkeys(ALL_RIGHT, "")),
    ("wrong number at the read-back", [*DONE, "अरे ये गलत नंबर है"], "wrong_number", {}),
    ("the old flat and the new one", ["हाँ", ("पहले फ्लैट 302 में रहती थी अब फ्लैट 405, सनराइज़ अपार्टमेंट, कोरमंगला", {"building": "सनराइज़ अपार्टमेंट", "area": "कोरमंगला"}), TEMPLE, CITY, "हाँ, सही है"],
     "needs_person", {"flat": "फ्लैट 302, फ्लैट 405", "floor": "", "wing": "", "street": ""}),
    ("Evon cuts a name short", ["हाँ", ("302, सनराइज़ अपार्टमेंट, स्टेट बैंक कॉलोनी", {"flat": "302", "building": "सनराइज़ अपार्टमेंट", "area": "बैंक कॉलोनी"}), TEMPLE, CITY, "हाँ, सही है"],
     "needs_person", {"flat": "302", "floor": "", "wing": "", "street": "", "area": "बैंक कॉलोनी"}),
    ("Prisma writes a comma after जी", ["हाँ", ("जी, 1503, सनराइज़ अपार्टमेंट, कोरमंगला", {"flat": "1503", "building": "सनराइज़ अपार्टमेंट", "area": "कोरमंगला"}), TEMPLE, CITY, "हाँ, सही है"],
     "needs_person", {"flat": "1503", "floor": "", "wing": "", "street": ""}),
    ("Evon gives a place word without the place", ["हाँ", HOME, ("12 नंबर बस स्टॉप के पास", {"street": "12 नंबर बस स्टॉप", "landmarks": ["के पास"]}), CITY, "हाँ, सही है"], "confirmed", {"landmark": "12 नंबर बस स्टॉप के पास"}),
    ("a yes to 'which area?'", ["हाँ", ("302, सनराइज़ अपार्टमेंट", {"flat": "302", "building": "सनराइज़ अपार्टमेंट"}), ("हाँ, सही है", {"area": "सही"}), ("कोरमंगला", {"area": "कोरमंगला"}), TEMPLE, CITY, "हाँ, सही है"],
     "confirmed", {"flat": "302", "floor": "", "wing": "", "street": ""}),
    ("the words around an OTP, then the OTP", ["हाँ", "ओटीपी", "हाँ", "4821"], "needs_person", dict.fromkeys(ALL_RIGHT, "")),
    ("a number, then 'that was my OTP'", ["हाँ", ("4821 कोरमंगला", {"flat": "4821", "area": "कोरमंगला"}), "यह मेरा ओटीपी है"], "", dict.fromkeys(ALL_RIGHT, "")),
]

# Address words, what Evon answered for them on a real run (25 Dec 2026), and the fields the program must make of both
SORTED = [
    ("45/2, शांति निकेतन सोसाइटी, सेक्टर 21, गांधीनगर, गुजरात 382021", {"flat": "45/2", "building": "शांति निकेतन सोसाइटी", "street": "सेक्टर 21", "area": "गांधीनगर", "city": "गांधीनगर", "state": "गुजरात"},
     {"flat": "45/2", "building": "शांति निकेतन सोसाइटी", "sector": "सेक्टर 21", "city": "गांधीनगर", "state": "गुजरात", "pin_code": "382021"}),
    ("हाउस नंबर 118 गली नंबर 9 लक्ष्मी नगर दिल्ली शिव मंदिर के पीछे", {"flat": "118", "building": "लक्ष्मी नगर", "street": "गली नंबर 9", "area": "दिल्ली", "landmarks": ["शिव मंदिर के पीछे"]},
     {"flat": "हाउस नंबर 118", "building": "लक्ष्मी नगर", "street": "गली नंबर 9", "city": "दिल्ली", "landmark": "शिव मंदिर के पीछे"}),
    ("मेरा घर पानी की टंकी के बगल में है, राम नगर, दूसरी गली", {"flat": "मकान", "building": "पानी की टंकी", "street": "दूसरी गली", "area": "राम नगर", "landmarks": ["पानी की टंकी के बगल में"]},
     {"street": "दूसरी गली", "area": "राम नगर", "landmark": "पानी की टंकी के बगल"}),
    ("5th क्रॉस, 12th मेन, एचएसआर लेआउट सेक्टर 6, बेंगलुरु", {"flat": "5th क्रॉस", "street": "12th मेन", "area": "एचएसआर लेआउट सेक्टर 6", "city": "बेंगलुरु"},
     {"street": "5th क्रॉस, 12th मेन", "sector": "सेक्टर 6", "area": "एचएसआर लेआउट", "city": "बेंगलुरु"}),
    ("flat 1203, tower C, Palm Greens, sector 62, Noida, opposite metro station", {"flat": "1203", "building": "Tower C", "area": "Palm Greens", "landmarks": ["opposite metro station"], "city": "Noida"},
     {"flat": "flat 1203", "wing": "tower C", "sector": "sector 62", "area": "Palm Greens", "landmark": "opposite metro station", "city": "Noida"}),
    ("बी 7 ग्राउंड फ्लोर आनंद विहार कॉलोनी पेट्रोल पंप से पहले", {"flat": "बी 7", "building": "आनंद विहार कॉलोनी", "street": "पेट्रोल पंप से पहले"},
     {"flat": "बी 7", "floor": "ग्राउंड फ्लोर", "building": "आनंद विहार कॉलोनी", "landmark": "पेट्रोल पंप से पहले"}),
    ("गाँव रामपुर, पोस्ट बेलवा, सरकारी स्कूल के सामने, ज़िला सीवान, बिहार", {"flat": "मकान या फ्लैट नंबर", "building": "सरकारी स्कूल", "street": "गली", "area": "इलाका", "city": "सीवान", "state": "बिहार"},
     {"area": "गाँव रामपुर, पोस्ट बेलवा, ज़िला सीवान", "landmark": "सरकारी स्कूल के सामने", "state": "बिहार"}),
    ("फेज 2, प्लॉट नंबर 88, इंडस्ट्रियल एरिया, चंडीगढ़", {"flat": "प्लॉट नंबर 88", "area": "इंडस्ट्रियल एरिया", "city": "चंडीगढ़"},
     {"flat": "प्लॉट नंबर 88", "sector": "फेज 2", "area": "इंडस्ट्रियल एरिया", "city": "चंडीगढ़"}),
    ("स्टेशन रोड पर शर्मा स्वीट्स के ऊपर तीसरी मंज़िल", {"building": "शर्मा स्वीट्स", "street": "स्टेशन रोड"}, {"floor": "तीसरी मंज़िल", "street": "स्टेशन रोड", "landmark": "शर्मा स्वीट्स के ऊपर"}),
    ("ओम साईं अपार्टमेंट 302, एसबीआई एटीएम के पास, कोथरूड, पुणे", {"flat": "302", "building": "ओम साईं अपार्टमेंट", "street": "एसबीआई एटीएम के पास", "area": "कोथरूड", "city": "पुणे", "state": "महाराष्ट्र"},
     {"flat": "302", "building": "ओम साईं अपार्टमेंट", "area": "कोथरूड", "landmark": "एसबीआई एटीएम के पास", "city": "पुणे"}),
    ("मकान नंबर 14 नहीं 41, सुभाष मार्ग, बस स्टैंड के आगे वाली गली", {"flat": "41", "street": "सुभाष मार्ग", "landmarks": ["बस स्टैंड के आगे वाली गली"]},
     {"flat": "मकान नंबर 41", "street": "सुभाष मार्ग", "landmark": "बस स्टैंड के आगे वाली गली"}),
    ("doctor Mehta clinic के सामने वाली बिल्डिंग, पहली मंज़िल, आदर्श नगर", {"building": "doctor Mehta clinic के सामने वाली बिल्डिंग", "street": "पहली मंज़िल", "area": "आदर्श नगर"},
     {"floor": "पहली मंज़िल", "area": "आदर्श नगर", "landmark": "doctor Mehta clinic के सामने वाली बिल्डिंग"}),
]


def whole_run(c, out: Path) -> list[tuple[str, bool]]:
    """The sample calls with a real-looking OTP, and an internet connection that drops in the first one. Then that call again."""
    load_heard(HERE / "sample_evon_turns.json")
    HEARD["D102", "turn_2.wav"] = "मेरा ओटीपी है 4821।"
    paid, down, printed = [], True, io.StringIO()

    def post(url, json=None, files=None, **more):
        clip = Path(files["audio_file"][1].name).parts[-2:] if files else json["text"]
        if json and json["text"] in goodbye:
            raise requests.ConnectionError("the connection dropped")  # the goodbye after "don't call me" is never spoken
        if down and clip == ("D101", "turn_4.wav"):
            raise requests.ConnectionError("the connection dropped")
        paid.append(clip)
        return fake_post(url, json=json, files=files, **more)

    goodbye = json.loads((HERE / "call_script.json").read_text(encoding="utf-8-sig"))["say"]["do_not_call"]

    def run(*args: str) -> str:
        sys.argv = ["capture_address.py", "call", "--no-llm", "--out", str(out), *args]
        try:
            c.main()
        except ValueError as err:
            return str(err)
        return ""

    before, requests.post, sleep, c.time.sleep = (sys.argv, requests.post), post, c.time.sleep, lambda seconds: None
    try:
        with contextlib.redirect_stdout(printed):
            error = run()
            first = json.loads((out / "calls.json").read_text(encoding="utf-8"))
            saved = len(first)
            down = False
            fixed = run("--only", "D101")
            blocked = json.loads((out / "do_not_call.json").read_text(encoding="utf-8"))
            again = len(paid)
            run("--only", "D103")
            again = len(paid) - again
            (out / "do_not_call.json").write_text("{broken", encoding="utf-8")
            broken = run("--only", "D101")
    finally:
        (sys.argv, requests.post), c.time.sleep = before, sleep
    everything = printed.getvalue() + "".join(p.read_text(encoding="utf-8") for p in out.rglob("*") if p.suffix in (".json", ".csv"))
    calls = json.loads((out / "calls.json").read_text(encoding="utf-8"))
    return [("a dropped connection stops one call, not the others", "1 call(s) not finished: D101" in error and saved == 3),
            ("the stopped call works when it is made again", not fixed and len(calls) == 4 and calls[-1]["result"] == "confirmed"),
            ("nothing is paid for twice", len(paid) == len(set(paid))),
            ("a spoken OTP is in no file and not on the screen", "4821" not in everything and "4821" not in json.dumps(LOG, ensure_ascii=False)),
            (f"'don't call me' is saved even if the goodbye can't be spoken: {blocked} {[x['result'] for x in first]}", sorted(b["why"] for b in blocked.values()) == ["asked not to be called", "wrong number"]),
            ("a blocked number is not phoned on a rerun", again == 0),
            ("a broken do-not-call list stops the run", "do_not_call.json is not valid JSON" in broken)]


def selftest(work: Path) -> int:
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(HERE))
    import capture_address as c

    done = {"checks": 0, "failed": 0}

    def check(name: str, results: list[tuple[str, bool]]) -> None:
        bad = [text for text, fine in results if not fine]
        done["checks"] += len(results)
        done["failed"] += len(bad)
        print(f"  {'FAIL' if bad else 'ok':<5} {name}: {len(results) - len(bad)} of {len(results)}")
        for text in bad[:10]:
            print(f"        {text}")

    # 1. What people say, one phrase at a time
    phrases = json.loads((HERE / "check_phrases.json").read_text(encoding="utf-8-sig"))["phrases"]
    for kind, name in (("stop", "'don't call me' is obeyed, and similar words are not mistaken for it"), ("calls", "'call me when you reach' never blocks, and 'not at night' goes to a person"), ("who", "is it the customer?"), ("pin", "spoken PIN codes"),
                       ("secret", "OTPs, cards and phone numbers hidden, house numbers kept"), ("parts", "flat, floor, wing, lane, sector and place words"), ("confirm", "a clear yes, and nothing else, is a yes"),
                       ("words", "names stay whole, and every word lands in a field or in also_said"), ("wrong", "'wrong number' in the middle of a call"),
                       ("address", "a good address is confirmed, and any word that finds no field goes to a person")):
        check(name, [(f"{p['said']} -> {got}", fine) for p in phrases if p["kind"] == kind for got, fine in [check_phrase(c, p)]])

    # 2. Whole calls, with Evon's answers given here, some of them wrong on purpose
    script, results, sent, privacy = c.load_script(HERE / "call_script.json"), [], [], []
    for name, turns, status, changes in CONVERSATIONS:
        call = c.AddressCall(script, {"id": "T", "name": NAMES[0], "name_in_english": NAMES[2], "phone": "0"})
        lines = [call.greeting()]
        for turn in turns:
            words, evon = (turn, {}) if isinstance(turn, str) else turn
            lines.append(call.hear(words, lambda question, text, evon=evon: sent.append(text) or evon))
        got, want = {f: call.value(f) for f in c.FIELDS}, ALL_RIGHT | changes
        results.append((f"{name}: {call.status or 'still talking'} {({f: v for f, v in got.items() if v != want[f]})}", call.status == status and got == want))
        spoken = {k for turn in turns for k in c.words_of(turn if isinstance(turn, str) else turn[0])} | {"के"}
        results.append((f"{name}: a word nobody said", all(set(c.words_of(p["value"])) <= spoken or p["kind"] == "pin" for pieces in call.fields.values() for p in pieces)))
        privacy.append((f"{name}: an OTP was kept", "4821" not in json.dumps([call.turns, call.fields, call.other, lines], ensure_ascii=False)))
    check("whole calls end right, and every field holds only the customer's words", results)
    check("Evon never sees an OTP or a PIN code", [(text, "560034" not in text and "4821" not in text) for text in sent if "4821 कोर" not in text] + privacy)

    results = []
    for words in [w for w, _, _ in SORTED] + [p["said"] for p in phrases if p["kind"] == "parts" or p["kind"] == "secret" and p["stage"] == "address" and not p["gone"] and "|" not in p["said"]]:
        call = asked_call(c)
        call.hear(words, lambda question, text: {})
        lost = unplaced(c, call, words) if call.said else []  # a question such as "why an OTP?" is answered, not noted
        results.append((f"{words}: {lost}", not lost))
    check("no word of an address is lost when Evon finds nothing", results)

    results = []
    for words, evon, want in SORTED:
        call = c.AddressCall(script, {"id": "T", "name": NAMES[0], "phone": "0"})
        call.hear("हाँ", None)
        call.hear(words, lambda question, text: evon)
        got = {f: call.value(f) for f in c.FIELDS if call.value(f)}
        results.append((f"{words} -> {got} {call.notes}", got == want and not call.notes))
    check("Evon's real answers, put right by the rules", results)

    # 3. The voice reads digits as words
    check("digits read as words", [(f"{a} -> {c.speakable(a)}", c.speakable(a) == b) for a, b in {
        "302": "तीन सौ दो", "गली नंबर 5": "गली नंबर पाँच", "5th क्रॉस": "फिफ्थ क्रॉस", "1203": "एक, दो, शून्य, तीन", "45/2": "पैंतालीस बटा दो", "12B": "बारह B", "B-7": "B सात"}.items()])

    # 4. Saving: reruns, a locked file, formulas, the blocked list
    saved = []
    out = work / "saving"
    call = {"delivery": "A", "result": "confirmed", "row": {"delivery": "A", "area": "=1+1", "city": "मुंबई"}}
    with contextlib.redirect_stdout(io.StringIO()):  # its notes about copies
        first = c.Results(out, ["A"])
        first.add(call, [], b"")
        text = (out / "addresses.csv").read_bytes().decode("utf-8")
        saved.append(("the CSV opens in Excel with Hindi, and runs no formula", text.startswith("\ufeff") and "'=1+1" in text))
        second = c.Results(out, ["B"])
        second.add(call | {"delivery": "B"}, [], b"")
        saved.append(("a new call is added to the old ones", len(json.loads((out / "calls.json").read_text(encoding="utf-8"))) == 2))
        c.Results(out, ["A"])
        saved.append(("a rerun keeps a copy of the earlier results", (out / "earlier_1" / "calls.json").exists()))
        second.block("+910000000101", "asked not to be called")
        saved.append(("a blocked number is still blocked in the next run", "+910000000101" in c.Results(out, ["Z"]).blocked))
        saved.append(("the same number written another way is blocked too", all(c.Results(out, ["Z"]).is_blocked(n) for n in ("0000000101", "+91 00000 00101", "91-0000000101"))))
        (out / "do_not_call_2.json").write_text('{"+910000000102": {"why": "wrong number"}}', encoding="utf-8")
        saved.append(("do_not_call_2.json counts too, and its reason is kept", c.Results(out, ["Z"]).is_blocked("0000000102") == "wrong number"))
        second.pay_once("x", {"flat": "1"})
        saved.append(("a paid answer is kept", c.Results(out, ["Z"]).pay_once("x") == {"flat": "1"}))
        (out / "calls.json").write_text("{broken", encoding="utf-8")
        c.Results(out, ["Z"])
        saved.append(("a broken results file is copied, not lost", (out / "earlier_2" / "calls.json").exists()))
    if os.name == "nt":  # only Windows locks a file that Excel has open
        with contextlib.redirect_stdout(io.StringIO()), open(out / "addresses.csv", encoding="utf-8"):
            locked = c.Results(out, ["C"])
            locked.add(call | {"delivery": "C"}, [], b"")
        saved.append(("open in Excel: the results go to addresses_2.csv", (out / "addresses_2.csv").exists()))
        with contextlib.redirect_stdout(io.StringIO()), open(out / "do_not_call.json", encoding="utf-8"):
            c.Results(out, ["D"]).block("+910000000103", "asked not to be called")
        with contextlib.redirect_stdout(io.StringIO()):
            still = c.Results(out, ["Z"]).is_blocked("0000000103")
        saved.append(("do_not_call.json is locked: the block still counts in the next run", bool(still)))
    real = c.Results.write_json
    c.Results.write_json = lambda self, name, data: (_ for _ in ()).throw(PermissionError(13, "Permission denied")) if name == "do_not_call.json" else real(self, name, data)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            c.Results(out, ["E"])
        saved.append(("a block that can't be saved stops the run", False))
    except c.CannotBlock as err:
        saved.append(("a block that can't be saved stops the run", "nobody is phoned" in str(err)))
    finally:
        c.Results.write_json = real
    for name, data in {"empty.wav": b"", "text.wav": b"not a recording"}.items():
        (work / name).write_bytes(data)
        try:
            c.read_wav(work / name)
            error = ""
        except ValueError as err:
            error = str(err)
        saved.append((f"{name} is named in the error: {error}", name in error))
    saved += whole_run(c, work / "calls")
    check("saving, and nothing paid for twice", saved)

    # 5. Files and keys, run as a separate program with an old Windows text encoding
    files = work / "files"
    files.mkdir()
    names = ("deliveries.json", "sample_customers.json", "call_script.json", "sample_evon_turns.json")
    for name in ("capture_address.py", *names):  # no .env near this copy, so a real key is never picked up
        shutil.copy(HERE / name, files / name)
    for name in names:
        (files / f"bom_{name}").write_text((HERE / name).read_text(encoding="utf-8"), encoding="utf-8-sig")
    one = {"id": "D101", "name": "मीरा शर्मा", "phone": "1"}
    script_text = (HERE / "call_script.json").read_text(encoding="utf-8")
    made = {"empty.json": '{"deliveries": []}', "list.json": "[]", "extra.json": json.dumps({"deliveries": [one | {"address": "x"}]}), "twice.json": json.dumps({"deliveries": [one, one | {"id": "d101"}]}),
            "no_name.json": '{"deliveries": [{"id": "D101", "phone": "1"}]}', "stranger.json": json.dumps({"deliveries": [one | {"id": "X9"}]}), "broken.json": '{"deliveries": [',
            "no_ai.json": script_text.replace("एआई असिस्टेंट हूँ, इंसान नहीं", "असिस्टेंट हूँ"), "asks_otp.json": script_text.replace("छह अंकों का पिन कोड बताइए", "अपना ओटीपी बताइए"),
            "bad_voice.json": script_text.replace('"Lakshmi"', '"Laxmi"'), "bad_tag.json": script_text.replace('"again": "', '"again": "<' + "wisper> "), "bad_words.json": script_text.replace("{address}", "{adress}")}
    for name, text in made.items():
        (files / name).write_text(text, encoding="utf-8")
    (files / "utf16.json").write_text(json.dumps({"deliveries": [one]}), encoding="utf-16")
    (files / "a_file").write_text("", encoding="utf-8")
    blocked = files / "already_blocked"
    blocked.mkdir()
    (blocked / "do_not_call.json").write_text('{"+910000000101": {}}', encoding="utf-8")
    free, count = ["call", "--text", "--no-llm"], len(json.loads((HERE / "deliveries.json").read_text(encoding="utf-8"))["deliveries"])
    runs = [("Hindi output to a file", free, f"Saved {count} call(s)", True),
            ("JSON saved with a BOM", [*free, "--deliveries", "bom_deliveries.json", "--customers", "bom_sample_customers.json", "--script", "bom_call_script.json", "--replay", "bom_sample_evon_turns.json"], f"Saved {count} call(s)", True),
            ("a blocked number is not called", [*free, "--only", "D101", "--out", "already_blocked"], "skipped", True),
            ("empty key, call", ["call"], "Set GNANI_API_KEY in your environment or in a .env file.", False),
            ("empty key, make-sample", ["make-sample", "--out", "voices"], "Set GNANI_API_KEY in your environment or in a .env file.", False),
            ("make-sample over the sample", ["make-sample", "--out", "sample_customers"], "was not replaced", False),
            ("a PIN code", ["pin", "पाँच छह डबल ज़ीरो तीन चार", "--place", "कर्नाटक"], "PIN code fits Karnataka", True),
            ("a PIN code from elsewhere", ["pin", "560034", "--place", "पुणे"], "does not fit Maharashtra", True),
            ("--out is a file", [*free, "--out", "a_file"], "is a file", False), ("--only nobody", [*free, "--only", "D9"], "No delivery 'D9'", False)]
    runs += [(name, [*free, "--deliveries", f"{name}.json"], expect, False) for name, expect in {
        "empty": "at least one delivery", "list": "must start with {", "extra": "Take address out of", "twice": "have the same id", "no_name": "Missing field 'name'", "stranger": "has nobody to answer",
        "broken": "is not valid JSON", "utf16": "not saved as UTF-8", "missing": "File not found"}.items()]
    runs += [(name, [*free, "--script", f"{name}.json"], expect, False) for name, expect in {
        "no_ai": "is an AI", "asks_otp": "seems to ask for an OTP", "bad_voice": "is not a voice", "bad_tag": "Unknown audio tag(s)", "bad_words": "must use exactly these words"}.items()]
    (files / "sample_customers").mkdir()
    clean = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "GNANI_API_KEY", "TIMBRE_DRY_RUN", "LLM_API_KEY")}
    clean.update(PYTHONIOENCODING="cp1252", LLM_BASE_URL="https://api.vachana.ai/v1", LLM_MODEL="evon-v3.5", GNANI_API_KEY="", PYTHONDONTWRITEBYTECODE="1")

    def run_one(item: tuple) -> tuple[str, bool]:
        name, args, expect, works = item
        args = list(args)
        if name == "empty key, call":
            args += ["--audio", str(HERE / "sample_customers")]
        if args[0] == "call" and "--out" not in args:
            args += ["--out", f"out_{name.replace(' ', '_').replace(',', '')}"]
        ran = subprocess.run([sys.executable, "capture_address.py", *args], capture_output=True, env=clean, timeout=60, cwd=files)
        said = (ran.stdout + ran.stderr).decode("utf-8", "replace")
        return f"{name}: {said[-300:]}", expect in said and "Traceback" not in said and (ran.returncode == 0) == works

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as pool:
        check("files, keys and old Windows text encoding", list(pool.map(run_one, runs)))
    print(f"[dry run] {done['checks'] - done['failed']} of {done['checks']} checks passed. Nothing was sent to Gnani.")
    return 1 if done["failed"] else 0


def load_heard(replay: Path) -> None:
    """What Prisma heard in each sample recording. If the file is broken, capture_address.py says so itself."""
    try:
        for customer, turns in json.loads(replay.read_text(encoding="utf-8-sig")).items():
            HEARD.update({(customer, f"turn_{n}.wav"): turn["heard"] for n, turn in enumerate(turns, start=1)})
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
        os.environ["GNANI_API_KEY"] = "vach_dry_run_key"  # nothing in this mode can use a real key
        with tempfile.TemporaryDirectory(prefix="address_") as work:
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
        (out / "dry_run_requests.json").write_text(json.dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8")
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters")


if __name__ == "__main__":
    main()
