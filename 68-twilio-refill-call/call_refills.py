"""Pharmacy refill calls: Twilio phones the patient, Timbre 3 asks in Hindi, Prisma realtime hears yes, no or later.

Practice calls, with a pretend phone line and pretend patients (no phone rings):
    python3 call_refills.py simulate

See who could be called now, and why the others can't (free, nothing is dialled):
    python3 call_refills.py call --contacts my_contacts.json --script my_call_script.json

Really phone them, one at a time. Read "Before you call a real person" in the README first:
    python3 call_refills.py call --contacts my_contacts.json --script my_call_script.json --dial

Check the rules that turn an answer into yes, no or later (free), and remake the pretend patients:
    python3 call_refills.py check-answers
    python3 call_refills.py make-sample
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import csv
import datetime as dt
import hashlib
import json
import math
import os
import re
import secrets
import statistics
import string
import unicodedata
import wave
from array import array
from functools import lru_cache
from pathlib import Path
from xml.sax.saxutils import quoteattr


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

RATE = 8000  # phone lines carry 8,000 samples a second, so anything higher would be thrown away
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
# The two input files, checked before anything is sent
# ---------------------------------------------------------------------------

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))  # India has one time zone and no summer time
EARLIEST, LATEST = dt.time(10, 0), dt.time(21, 0)  # call_from and call_until can narrow this, never widen it
LINES = ("greeting", "greeting_again", "refill", "refill_again", "refill_yes", "refill_no", "call_later",
         "wrong_person", "do_not_call", "needs_person", "question")
AFTER_IDENTITY = ("refill", "refill_again", "refill_yes", "refill_no")  # only these may say the medicine's name
WORD_LISTS = ("yes_it_is_me", "yes_refill", "polite", "no", "later", "relatives", "someone_else", "stop", "symptoms", "question")


def clock(value: str, name: str, path: Path) -> dt.time:
    try:
        return dt.datetime.strptime(value, "%H:%M").time()
    except (TypeError, ValueError):
        raise ValueError(f"{name} in {path.name} must be a 24-hour time like \"10:00\".") from None


def load_script(path: Path) -> dict:
    s = json.loads(path.read_text(encoding="utf-8-sig"))
    check_voice(s["voice"], f"voice in {path.name}")
    s["call_from"], s["call_until"] = (clock(s[k], k, path) for k in ("call_from", "call_until"))
    if not EARLIEST <= s["call_from"] < s["call_until"] <= LATEST:
        raise ValueError(f"call_from and call_until in {path.name} must be between {EARLIEST:%H:%M} and {LATEST:%H:%M}, "
                         "with call_from first.")
    if not (isinstance(s["max_tries"], int) and 1 <= s["max_tries"] <= 3):
        raise ValueError(f"max_tries in {path.name} must be 1, 2 or 3.")
    if not (isinstance(s["hours_between_tries"], (int, float)) and s["hours_between_tries"] >= 4):
        raise ValueError(f"hours_between_tries in {path.name} must be 4 or more.")
    for name in LINES:
        line = s["lines"][name]
        check_tags(line)
        fields = {field for _, field, _, _ in string.Formatter().parse(line) if field is not None}
        if fields - {"shop", "name", "medicine"}:
            raise ValueError(f"The line '{name}' in {path.name} can only use {{shop}}, {{name}} and {{medicine}}.")
        if "medicine" in fields and name not in AFTER_IDENTITY:
            raise ValueError(f"The line '{name}' in {path.name} says {{medicine}}, but it can be spoken before the patient "
                             f"has confirmed who they are. Only these lines may: {', '.join(AFTER_IDENTITY)}.")
    if not re.search(r"\bAI\b|एआई", s["lines"]["greeting"]):
        raise ValueError(f"The greeting in {path.name} must say that the caller is an AI.")
    for name in WORD_LISTS:
        if not isinstance(s["words"][name], list) or not s["words"][name]:
            raise ValueError(f"The '{name}' words in {path.name} must be a list with at least one word.")
    return s


def load_contacts(path: Path) -> list[dict]:
    contacts = json.loads(path.read_text(encoding="utf-8-sig"))["contacts"]
    if not contacts:
        raise ValueError(f"{path.name} has no contacts.")
    for contact in contacts:
        for field in ("id", "name", "phone", "consent"):
            contact[field]  # a missing one stops here, by name
    ids = [c["id"] for c in contacts]
    if repeated := sorted({i for i in ids if ids.count(i) > 1}):
        raise ValueError(f"{path.name} uses the id {', '.join(repeated)} more than once. Give every reminder its own id.")
    return contacts


def spoken(script: dict, contact: dict) -> dict[str, str]:
    """Every line of the call, with this patient's details filled in."""
    return {name: script["lines"][name].format(shop=script["shop"], name=contact["name"],
                                               medicine=contact.get("medicine") or script["default_medicine"])
            for name in LINES}


# ---------------------------------------------------------------------------
# May this person be called now? Every reason not to, before a phone rings
# ---------------------------------------------------------------------------

class Records:
    """What happened on real calls, kept between runs: the tries, and the numbers never to call again."""

    def __init__(self, folder: Path):
        self.folder, self.calls, self.blocked = folder, folder / "calls.jsonl", folder / "do_not_call.json"

    def _write(self, path: Path, text: str, mode: str) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / ".gitignore").write_text("*\n", encoding="utf-8")  # phone numbers must never reach GitHub
        with open(path, mode, encoding="utf-8") as f:
            f.write(text)

    def history(self) -> list[dict]:
        if not self.calls.exists():
            return []
        return [json.loads(line) for line in self.calls.read_text(encoding="utf-8").splitlines() if line.strip()]

    def add(self, contact: dict, outcome: str) -> None:
        entry = {"at": dt.datetime.now(IST).isoformat(timespec="seconds"), "id": contact["id"], "phone": contact["phone"],
                 "outcome": outcome}
        self._write(self.calls, json.dumps(entry, ensure_ascii=False) + "\n", "a")

    def blocked_numbers(self) -> dict:
        return json.loads(self.blocked.read_text(encoding="utf-8")) if self.blocked.exists() else {}

    def block(self, phone: str, reason: str) -> None:
        numbers = self.blocked_numbers()
        numbers[phone] = {"reason": reason, "on": dt.datetime.now(IST).date().isoformat()}
        draft = self.blocked.with_suffix(".tmp")  # swapped in whole, so a crash can't leave half a list
        self._write(draft, json.dumps(numbers, indent=2) + "\n", "w")
        draft.replace(self.blocked)


ANSWERED = ("refill_yes", "refill_no", "needs_person", "wrong_person", "do_not_call")  # a person takes over from here


def why_not(contact: dict, script: dict, records: Records, now: dt.datetime) -> list[str]:
    """Every reason not to call this contact at this moment. Empty means the call may go ahead."""
    reasons, consent = [], contact["consent"]
    try:
        given_on = dt.date.fromisoformat(consent["on"]) if consent.get("on") else None
        ends = dt.date.fromisoformat(consent["until"]) if consent.get("until") else None
    except (TypeError, ValueError):
        raise ValueError(f"The consent dates of {contact['id']} must look like \"2026-11-02\".") from None
    if consent.get("given") is not True or not given_on or not str(consent.get("how") or "").strip():
        reasons.append("no consent on record")
    elif given_on > now.date():
        reasons.append("the consent date is in the future")
    elif ends and now.date() > ends:
        reasons.append(f"the consent ended on {ends}")
    if not re.fullmatch(r"\+91[6-9]\d{9}", contact["phone"], re.ASCII):
        reasons.append("not an Indian mobile number")
    if block := records.blocked_numbers().get(contact["phone"]):
        reasons.append(f"on the do-not-call list since {block['on']} ({block['reason']})")
    past = [h for h in records.history() if h["id"] == contact["id"]]
    if answered := [h["outcome"] for h in past if h["outcome"] in ANSWERED]:
        reasons.append(f"already answered ({answered[-1]})")
    # A try is written down before the phone rings, so a crash can't lead to a second call.
    tries = [h["at"] for h in past if h["outcome"] == "dialling"]
    if len(tries) - sum(h["outcome"] == "not_placed" for h in past) >= script["max_tries"]:
        reasons.append(f"already tried {script['max_tries']} time(s)")
    elif tries and now - dt.datetime.fromisoformat(tries[-1]) < dt.timedelta(hours=script["hours_between_tries"]):
        reasons.append(f"tried less than {script['hours_between_tries']} hours ago")
    else:  # someone with two reminders must not get two calls in a row
        others = [h["at"] for h in records.history() if h.get("phone") == contact["phone"] and h["outcome"] == "dialling"]
        if others and now - dt.datetime.fromisoformat(others[-1]) < dt.timedelta(hours=script["hours_between_tries"]):
            reasons.append(f"this number was called less than {script['hours_between_tries']} hours ago")
    if not script["call_from"] <= now.time() < script["call_until"]:
        reasons.append(f"outside calling hours ({script['call_from']:%H:%M} to {script['call_until']:%H:%M})")
    if not str(script.get("rules_confirmed_by") or "").strip():
        reasons.append("rules_confirmed_by is empty")
    return reasons


# ---------------------------------------------------------------------------
# What did they say? Fixed rules, no AI: yes, no, later, stop, question or unclear
# ---------------------------------------------------------------------------

# Prisma writes the English words people mix into Hindi in English letters: "मुझे call मत कीजिए". The rest is Hindi typed in
# English letters, in case it does that too.
LATIN = {w: hindi for hindi, latin in {
    "कॉल": "call calls calling", "फ़ोन": "phone phones phoning", "नंबर": "number", "ग़लत": "wrong galat", "ओके": "ok okay",
    "यस": "yes yeah", "नो": "no", "तैयार": "ready tayyar taiyar tayar", "साइड": "side", "इफ़ेक्ट": "effect effects",
    "डोज़": "dose", "एलर्जी": "allergy", "प्लीज़": "please", "ज़रूर": "sure zaroor", "बंद": "band bandh",
    "हाँ": "haan han haa", "जी": "ji jee", "नहीं": "nahi nahin nahee", "मत": "mat", "ना": "na naa", "मैं": "main mai",
    "मुझे": "mujhe", "ठीक": "theek thik", "है": "hai", "हूँ": "hoon hun hu", "बोल": "bol", "रही": "rahi", "रहा": "raha",
    "बोलिए": "boliye bolie", "कर": "kar", "करो": "karo", "करना": "karna", "कीजिए": "kijiye kijie", "दो": "do",
    "दीजिए": "dijiye dijie", "बाद": "baad", "में": "mein", "अभी": "abhi", "फिर": "phir fir", "कभी": "kabhi",
    "दोबारा": "dobara dubara", "आगे": "aage", "से": "se", "दवा": "dawa dava medicine medicines", "चाहिए": "chahiye",
    "मेरा": "mera", "मेरी": "meri", "मेरे": "mere", "वो": "wo woh vo", "ये": "ye yeh", "ही": "hi", "का": "ka", "की": "ki",
    "के": "ke", "उनका": "unka", "उनकी": "unki", "उनके": "unke", "उसका": "uska", "उसकी": "uski", "उसके": "uske", "बेटा": "beta",
    "बेटी": "beti", "पति": "pati", "पत्नी": "patni", "भाई": "bhai", "बहन": "behen bahen", "बहू": "bahu", "सास": "saas",
    "मम्मी": "mummy", "हटा": "hata", "हटाओ": "hatao", "भेज": "bhej", "बना": "bana"}.items()
    for w in latin.split()}


def plain(text: str) -> str:
    """The words only, with spellings that sound alike made equal: हाँ is हा, फ़ोन is फोन, सुनिता is सुनीता."""
    text = text.lower().replace("\u2019", "'")
    text = re.sub(r"[a-z']+", lambda word: LATIN.get(word[0], word[0]), text)
    text = re.sub("हाँजी|हांजी", "हाँ जी", text)
    text = unicodedata.normalize("NFD", text)
    # Drop the dot of ज़ and फ़ and the nasal marks, and make long and short i and u equal.
    text = text.translate({0x093C: None, 0x0901: None, 0x0902: None, 0x0940: 0x093F, 0x0942: 0x0941})
    return " ".join(re.findall(r"[\w\u0900-\u0963']+", text))


def found(text: str, phrases) -> set[str]:
    return {p for p in map(plain, phrases) if f" {p} " in f" {text} "}


def made_of(text: str, phrases) -> bool:
    """True if the whole text can be put together from these phrases, with nothing left over."""
    words, parts = text.split(), [plain(p).split() for p in phrases]
    reached = {0}
    for i in range(len(words)):
        if i in reached:
            reached |= {i + len(p) for p in parts if words[i:i + len(p)] == p}
    return bool(words) and len(words) in reached


def word_set(words: str) -> set[str]:
    return set(plain(words).split())


def starts(words: set[str], stems: set[str]) -> bool:
    """हटा also stands for हटाओ, हटाइए and हटवा."""
    return any(word.startswith(tuple(stems)) for word in words)


# What "don't call me" is made of. No list can hold every sentence, so refuses_calls() looks for kinds of words instead: what
# it is about (a call, a message, a number, a list) and what they want (not, stop, remove, complain).
CALL = word_set("कॉल कॉलिंग कॉल्स काल कोल कौल फ़ोन फ़ोन्स टेलीफ़ोन संपर्क ring ringing contact")
SERVICE = word_set("मैसेज मेसेज मैसेजेस संदेश message messages sms सर्विस सेवा service रिमाइंडर reminder reminders मशीन machine "
                   "रोबोट robot")
RECORD = word_set("नंबर नम्बर नाम name लिस्ट सूची list रिकॉर्ड record")
DONT = word_set("मत बंद बन्द डोंट डोन्ट नेवर स्टॉप don't dont never stop quit")
NOT = DONT | word_set("नहीं नही ना न नो नॉट not")
WANT = word_set("चाहिए चाहता चाहती चाहते ज़रूरत पसंद करनी करना करने भेजना भेजिए भेजो want need like")
REMOVE = word_set("हटा हटवा निकाल निकलवा डिलीट रिमूव मिटा ब्लॉक ब्लैकलिस्ट कैंसल मना छोड़ remove delete block cancel off")
COMPLAIN = word_set("शिकायत कंप्लेंट कंप्लेन पुलिस complain complaint police")
BOTHER = word_set("परेशान तंग सता डिस्टर्ब disturb bother")
YOU = word_set("आप आपने आपके तुम तुमने तुम्हारे लोग लोगों you your")
STOP = word_set("stop स्टॉप")
DOCTOR = word_set("डॉक्टर डाक्टर doctor")
MEDICINE = word_set("दवा दवाई दवाइयाँ गोली tablet")
LINE_TROUBLE = word_set("आवाज़ सुनाई नेटवर्क network बैटरी चार्ज उठा मिला देख")  # "I couldn't pick up the phone" is no refusal
GO_ON = ("बोलिए", "बताइए", "कहिए", "बोलो", "बताओ", "tell me")
_CALL, _NOT = "|".join(CALL), "|".join(NOT)
STOP_IT = re.compile(r"(?:बद|बन्द) (?:करो|करिए|किजिए\S*|करे|करना|(?:कर|करवा) (?:दो|दिजिए\S*|देना|दे))(?= |$)|मत किया कर")
THREAT = re.compile(r"पुलिस|कप्ले\S+ कर|शिकायत कर|police|complaint")
# "My phone was off" is about the phone.
SWITCHED_OFF = re.compile(r"(?:बद|बन्द) (?:हो गया|हो गइ|हो गई|था|थि|है|रह\S*|पड\S*)")
# "Don't cut the call" and "don't put the phone down" are about this call, not the next one.
KEEP_THE_LINE = re.compile(
    rf"(?:{_CALL}) (?:{_NOT}) (?:काट|रख)\S*|(?:{_CALL}) (?:काट|रख)\S* (?:{_NOT})(?= |$)|(?:{_NOT}) (?:काट|रख)\S*(?: (?:{_CALL}))?"
    rf"|(?:don't|dont|do not|दो not) (?:cut|hang|disconnect)(?: up)?(?: the)?(?: (?:{_CALL}))?")
# "I can't talk, phone me later" and "don't call now, do it in the evening" ask for a call. What comes last decides.
_LATER = "(?:बाद मे|देर मे|देर बाद|फिर कभि|दोपहर को|शाम को|रात को|सुबह|कल)"
PHONE_LATER = re.compile(rf"{_LATER} (?:(?:मुझे|आप|फिर|से|दोबारा) )*(?:{_CALL}) (?:कर|किजि|लगा)\S*(?P<rest>.*)")
NOT_NOW = re.compile(rf"अभि (?:{_CALL}) (?:मत|नहि) \S+ (?:(?:मुझे|आप) )?{_LATER} (?:(?:{_CALL}) )?(?:कर|किजि|लगा)\S*(?P<rest>.*)")
PHONE_LATER_EN = re.compile(rf"(?:नो )?(?:not now )?(?:प्लिज )?(?:{_CALL}) (?:me )?(?:back )?(?:later|tomorrow)(?: प्लिज)?")
NEVER_AGAIN = re.compile(rf"(?:(?:फिर कभि|दोबारा|दुबारा|आइदा|आगे से|अब से) (?:{_NOT})|फिर मत)(?= |$)")


def next_call(text: str) -> str:
    return " ".join(SWITCHED_OFF.sub(" ", KEEP_THE_LINE.sub(" ", text)).split())


def asks_for_a_call(text: str) -> bool:
    """Phone me, but later. Only if nothing before it or after it refuses."""
    if PHONE_LATER_EN.fullmatch(text):
        return True
    for wish in (NOT_NOW, PHONE_LATER):
        if match := wish.search(text):
            before, after = set(text[:match.start()].split()), set(match["rest"].split())
            return not (before & (CALL | DONT) or after & NOT)
    return False


def refuses_calls(text: str, phrases: list[str]) -> bool:
    """Do these words ask us not to phone? If that is likely but not certain, the answer is yes: a number blocked by
    mistake costs a few reminders, and a call after "don't call me" breaks a promise."""
    text = next_call(text)
    words = set(text.split())
    about_treatment = words & (MEDICINE | DOCTOR)  # "the doctor stopped it", "take my medicine out"
    if found(text, phrases) or starts(words, BOTHER) and words & (NOT | CALL | YOU):
        return True
    if (words & STOP or STOP_IT.search(text) or NEVER_AGAIN.search(text) or THREAT.search(text)) and not about_treatment:
        return True
    if asks_for_a_call(text):
        return False
    if starts(words, REMOVE | COMPLAIN) and (words & (RECORD | SERVICE) or words & CALL and not about_treatment):
        return True
    if words & RECORD and starts(words, word_set("काट कटवा")):
        return True
    if words & CALL and (found(text, ("रोज़", "रोज़ रोज़", "बार बार")) or words & DONT):
        return True
    if words & CALL and words & NOT:
        return not starts(words, LINE_TROUBLE)
    reminders = words & (SERVICE | RECORD) or "याद दिला" in text
    return bool(reminders and (words & DONT or words & NOT and words & WANT or "नो more" in text))


def names_of(contact: dict) -> list[str]:
    """The ways this patient's name may be written: in full, and the first name alone."""
    full = [contact["name"], *([contact["name_in_english"]] if contact.get("name_in_english") else [])]
    return [n for name in full for n in (name, name.split()[0])]


def is_me(words: dict, names: list[str]) -> list[str]:
    """The answers that mean "yes, I am the patient". A surname alone never counts: the whole family has it."""
    return [p.format(name=n) for p in words["yes_it_is_me"] for n in (names if "{name}" in p else names[:1])]


def not_the_patient(text: str, names: list[str], relatives: list[str], confirmed: bool) -> bool:
    """Does the speaker say that they are someone else, or talk about the patient as someone else?

    confirmed is True once somebody has said yes to "are you the patient?". From then on, more counts: the patient would not
    call herself by name and "she", or give another name.
    """
    def one_of(phrases) -> str:
        return "(?:" + "|".join(sorted({re.escape(plain(p)) for p in phrases}, key=len, reverse=True)) + ")"

    name, relative = one_of(names), one_of(relatives)
    address = one_of(("बेटा", "बेटी", "भाई", "बहन", "माँ", "दीदी", "दोस्त"))  # "हाँ बेटा, बोल रही हूँ" may be said to the caller
    whose = rf"(?:उनका|उनकि|उनके|उसका|उसकि|उसके|her|his|{name}(?: जि)? (?:का|कि|के)|{name}'s)"
    speaking = r"(?:हु|बोल रह\S* हु)"
    end = "(?= |$)"
    signs = [
        rf"{whose} (?:\S+ )?{relative}{end}",  # her son, Sunita's sister
        rf"मै (?:तो |हि )?{whose} \S+ हु{end}|(?<!\S)मै {name} नहि$",  # I am her driver
        rf"{whose} (?:घर|यहा|तरफ) से बोल",  # speaking from her home, on her behalf
        rf"मै (?:तो |हि |भि )?{relative} {speaking}{end}|(?<!\S)(?!{address}){relative} {speaking}{end}",  # I am the son
        rf"(?:वो|वह|ये|यह|{name}(?: जि)?) (?:तो |अब )?(?:मेरा|मेरि|मेरे|हमारि|हमारे) (?:\S+ )?{relative}(?: है|$)",  # she is my wife
        rf"(?<!\S)(?:{name}(?: जि)?|वो|वह) नहि हु{end}|(?<!\S)मै नहि हु$",  # I am not Sunita
        r"(?:ग़लत|ग़लत|गलत|रॉन्ग|रॉग) (?:नबर|नम्बर|जगह)",
        rf"(?:i'm|i am|this is) not (?:her|him|{name}){end}|(?<!\S)(?:she|he)(?:'s| is)? (?:my|not|out|at|sleeping|dead){end}",
        rf"(?:she|he) (?:passed|died)|(?:{one_of(('देहांत', 'गुज़र गई', 'गुज़र गए', 'मृत्यु'))}){end}",
    ]
    if confirmed:
        signs += [
            rf"(?<!\S){name}'s{end}|(?<!\S)not {name}{end}",
            rf"^{relative} (?:जि )?(?:घर पर|घर पे|बाहर|सो रह)(?!.* हु)",
            rf"(?<!\S)(?:वो|वह) (?!.*दवा).*(?:घर पर|घर पे|बाहर|सो रह|नहा|अस्पताल|दुनिया|नहि रहि(?! हु))",
        ]
        words = text.split()
        about_her = re.search(rf"(?<!\S){name}{end}", text) and set(words) & word_set("है गई गए गया नहीं था थी रहती is isn't not")
        if about_her and not set(words) & word_set("मैं हूँ"):
            return True  # "Sunita has gone out", "it is Sunita's phone"
        other = re.search(r"(?<!\S)मै (\S+)(?: (\S+))? बोल रह\S* हु", text)
        if other:
            said = [w for w in other.groups() if w]
            small = word_set("ही तो भी जी अभी ठीक सही सच नहीं यही खुद से पर में") | set(plain(" ".join(names)).split())
            if not set(said) & small:
                return True  # "I am Ramesh speaking"
    return any(re.search(sign, text) for sign in signs)


# The number is not the patient's (any more): never treat these as "she is only out".
NOT_HER_NUMBER = re.compile(
    r"(?:गलत|रॉन्ग|रॉग|wrong) (?:नबर|नम्बर|number|जगह)|(?:नबर|नम्बर|number) .*(?:नहि|not|बदल|changed)|(?:नया|दुसरा|new) (?:नबर|नम्बर|number)"
    r"|(?<!\S)कोइ |नहि (?:रह|जानत)|(?:don't|do not) know|दुनिया|गुजर|देहात|मृत्यु|चल बस|dead|died|passed|किराएदार")
AWAY = re.compile(r"सो रह|सोई हु|सोइ हु|नहा रह|घर (?:पर|पे|मे) नहि|बाहर|अस्पताल|नहि है अभि|अभि नहि है|sleeping|asleep|(?:she|he|name)(?:'s| is)? (?:out|not (?:here|at home|in))(?= |$)")


def right_number(text: str, names: list[str], relatives: list[str]) -> bool:
    """Someone else is speaking, but they know the patient: her family, or "she is asleep". The number is right, so it must
    not be blocked. A person reads the words and decides. Any sign that the number isn't hers keeps it a wrong number."""
    if NOT_HER_NUMBER.search(text):
        return False
    for name in sorted((plain(n) for n in names), key=len, reverse=True):
        text = re.sub(rf"(?<!\S){re.escape(name)}(?= |$|')", "name", text)
    family = "(?:" + "|".join(sorted((re.escape(plain(r)) for r in relatives), key=len, reverse=True)) + ")"
    return bool(AWAY.search(text) or re.search(
        rf"(?<!\S){family}(?= |$)|(?<!\S)(?:उनका|उनकि|उनके|her|his) (?:फोन|phone|घर)|name(?: जि)? (?:का|कि|के) (?:फोन|घर)|name's phone", text))


def about_the_speaker(text: str, names: list[str]) -> bool:
    """Something about who is speaking, or about "her". If decide() couldn't place it, a person should read it."""
    words = set(text.split())
    if re.search(r"\S(?:ऊ|ु)ग[ाि](?= |$)", text):
        return False  # "I'll collect it in the evening" is about the medicine
    return len(words) > 2 and bool(words & (word_set("मैं वो वह उनका उनकी उनके उनको उन्हें उसको i i'm she he her") | word_set(" ".join(names))))


def decide(said: str, question: str, names: list[str], words: dict) -> str:
    """The answer that needs care is yes. So a yes must be made up of accepted answers, with not one word left over.

    The rest only makes the program do less, so it is accepted more easily. question is the name of the line that was spoken:
    greeting, greeting_again, refill or refill_again. The answer is yes, no, later, stop, question, not_me, away or unclear.
    not_me is a wrong number, which is never called again. away is somebody who knows the patient, such as her son.
    """
    text = plain(said)
    first_question, again = question.startswith("greeting"), question.endswith("_again")
    if refuses_calls(text, words["stop"]):
        return "stop"
    if found(text, words["symptoms"]):
        return "question"  # whoever is speaking, a person should hear about this today
    if not_the_patient(text, names, words["relatives"], confirmed=not first_question) \
            or first_question and found(text, words["someone_else"]):
        return "away" if right_number(text, names, words["relatives"]) else "not_me"
    if found(text, words["question"]):
        return "question"
    if "?" in said:
        return "unclear"
    accepted = is_me(words, names) if first_question else words["yes_refill"]
    polite = [*words["polite"], *(GO_ON if first_question else ())]
    if found(text, words["later"]) and not re.search(r"बाद मे (?:भि )?(?:नहि|मत)(?= |$)", text):
        if not found(text, accepted) or made_of(text, [*accepted, *polite, *words["later"]]):
            return "later"
    if first_question:
        # Before the patient is known, any no ends the call and gives nothing away. "I can't hear you" isn't one.
        no = found(text, ("नहीं", "नही", "नो", "not", "ग़लत", "रॉन्ग", "रॉंग"))
        if (no or text in ("ना", "न")) and not found(text, ("हाँ", "यस", "मत", "सुनाई", "समझ", "आवाज़", "problem")):
            return "away" if AWAY.search(text) and right_number(text, names, words["relatives"]) else "no"  # "no, she is asleep"
        text = re.sub(r"^(?:हेलो|हैलो|hello) (?=.)", "", text)
    elif found(text, words["no"]) and made_of(text, [*words["no"], *polite]):
        return "no"
    if found(text, accepted) and made_of(text, [*accepted, *polite]):
        return "yes"
    if again and set(text.split()) == {plain("जी")}:
        return "yes"  # जी alone can also mean "go on", so it counts only once the question has been asked twice
    return "unclear"


def check_answers(path: Path, script: dict) -> None:
    sample = json.loads(path.read_text(encoding="utf-8-sig"))
    wrong = 0
    for a in sample["answers"]:
        got = decide(a["said"], a["question"], names_of(sample), script["words"])
        want = a["expect"]  # one answer, or "not yes", or "not yes/stop"
        good = got not in want[4:].split("/") if want.startswith("not ") else got == want
        wrong += not good
        print(f"  {'ok   ' if good else 'WRONG'} {a['question']:<14} {got:<8} {a['said'] or '(silence)'}"
              + ("" if good else f"   (should be {a['expect']})"))
    if wrong:
        raise ValueError(f"{wrong} of {len(sample['answers'])} answers were not understood as expected. Change the words in "
                         f"the call script, or expect in {path.name}.")
    print(f"All {len(sample['answers'])} answers understood as expected. Nothing was sent.")


# ---------------------------------------------------------------------------
# Sound: mu-law, the format of phone lines (Python 3.13 removed its own version, audioop)
# ---------------------------------------------------------------------------

def _to_ulaw(sample: int) -> int:
    sign, size = (0x80, -sample) if sample < 0 else (0, sample)
    size = min(size, 32635) + 132
    exponent = size.bit_length() - 8
    return ~(sign | exponent << 4 | (size >> (exponent + 3)) & 0x0F) & 0xFF


def _from_ulaw(byte: int) -> int:
    byte = ~byte & 0xFF
    size = (((byte & 0x0F) << 3) + 132 << (byte >> 4 & 7)) - 132
    return -size if byte & 0x80 else size


@lru_cache(maxsize=1)
def ulaw_tables() -> tuple[bytes, list[int]]:
    return bytes(_to_ulaw(s if s < 32768 else s - 65536) for s in range(65536)), [_from_ulaw(b) for b in range(256)]


def pcm_to_ulaw(pcm: bytes) -> bytes:
    """16-bit samples to one byte each."""
    table = ulaw_tables()[0]
    return bytes(table[s & 0xFFFF] for s in array("h", pcm))


def ulaw_to_pcm(ulaw: bytes) -> bytes:
    table = ulaw_tables()[1]
    return array("h", (table[b] for b in ulaw)).tobytes()


def read_phone_wav(path: Path) -> bytes:
    """A WAV file as mu-law."""
    with wave.open(str(path)) as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (RATE, 1, 2):
            raise ValueError(f"{path.name} must be a 16-bit mono WAV at {RATE} Hz.")
        return pcm_to_ulaw(w.readframes(w.getnframes()))


def prompts_folder(out: Path) -> Path:
    """Paid recordings are shared by every run, whatever its --out. A free test's beeps must never end up among them."""
    return out / "beeps" if os.getenv("TIMBRE_DRY_RUN") else HERE / "out" / "prompts"


def record_lines(texts: list[str], script: dict, folder: Path) -> tuple[dict[str, bytes], int]:
    """Every line as phone sound, recorded with Timbre before any phone rings. A line already recorded is reused."""
    client, sounds, billable = None, {}, 0
    for text in dict.fromkeys(texts):
        key = hashlib.sha256(f"{MODEL}|{script['voice']}|{script['language']}|{text}".encode()).hexdigest()[:16]
        path = folder / f"{key}.wav"
        if not path.exists():
            client = client or TimbreClient()
            client.synthesize(text, voice=script["voice"], language=script["language"], audio_config=AUDIO, output_file=path)
            billable += len(text)
        sounds[text] = read_phone_wav(path)
    return sounds, billable


# ---------------------------------------------------------------------------
# One phone call: play a line, listen, decide, play the next one
# ---------------------------------------------------------------------------

LISTEN_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_BYTES = 1024  # Prisma takes 1,024-byte frames: 512 samples of 16-bit mono
PAUSE_MS = 700  # a pause this long ends an answer
WAIT_S = 6.0  # silence after a question that counts as no answer
LONGEST_WAIT_S = 20.0  # even if a noisy room never goes quiet
LOUD = 500  # RMS level that counts as someone talking
KEYS = {"greeting": {"1": "yes", "2": "no"}, "refill": {"1": "yes", "2": "no", "3": "later"}}


class Call:
    def __init__(self, contact: dict, script: dict, sounds: dict[str, bytes], on_block):
        self.contact, self.words, self.texts = contact, script["words"], spoken(script, contact)
        self.names = names_of(contact)
        self.sounds = sounds  # text: mu-law
        self.on_block = on_block  # called the moment a number must not be dialled again
        self.token = secrets.token_urlsafe(16)  # names this call in web addresses, so they never hold a phone number
        self.sid = self.outcome = ""
        self.connected = False
        self.ended = asyncio.Event()  # set by Twilio's last status message
        self.done = asyncio.Event()  # set when we have heard and written down everything
        self.talk: list[dict] = []  # who said what, and when
        self.transcripts: list[str] = []
        self.prisma_s = 0.0
        self.clock = 0.0  # seconds of sound received, which is the call's own clock

    def for_staff(self) -> str:
        """Their words, only where a person has to read them before doing anything."""
        if self.outcome not in ("needs_person", "do_not_call"):
            return ""
        said = [f"\u201c{t['text']}\u201d" if not t["text"].startswith("(") else t["text"]
                for t in self.talk if t["who"] != "caller"]
        return " / ".join(said) or "(nothing was heard)"

    def note(self, who: str, text: str, answer: str = "") -> None:
        self.talk.append({"at_s": self.clock, "who": who, "text": text, "answer": answer})

    async def run(self, ws, stream_sid: str, key: str) -> None:
        """ws is Twilio's Media Streams connection. Closing it ends the call."""
        self.ws, self.stream_sid = ws, stream_sid
        self.events: asyncio.Queue = asyncio.Queue()
        self.mic: asyncio.Queue = asyncio.Queue()
        self.last_loud, self.marks = 0.0, 0
        self.started_talking = self.question_out = 0.0
        hearing = asyncio.create_task(self._prisma(key))
        jobs = [asyncio.create_task(self._from_twilio()), hearing]
        try:
            outcome, line = await self._converse()
            if outcome:
                if outcome in ("do_not_call", "wrong_person"):
                    hearing.cancel()  # this number is blocked already, so stop paying for listening
                await self._finish(outcome, line)
        finally:
            for job in jobs:
                job.cancel()
            await asyncio.gather(*jobs, return_exceptions=True)
            await ws.close()

    async def _from_twilio(self) -> None:
        pcm = b""
        async for message in self.ws:
            body = json.loads(message.data)
            if body["event"] == "media":
                sound = ulaw_to_pcm(base64.b64decode(body["media"]["payload"]))
                samples = array("h", sound)
                self.clock += len(samples) / RATE
                if math.sqrt(sum(s * s for s in samples) / max(1, len(samples))) > LOUD:
                    if self.clock - self.last_loud > PAUSE_MS / 1000:
                        self.started_talking = self.clock  # the first sound after a pause
                    self.last_loud = self.clock
                pcm += sound
                while len(pcm) >= FRAME_BYTES:
                    self.mic.put_nowait(pcm[:FRAME_BYTES])
                    pcm = pcm[FRAME_BYTES:]
            elif body["event"] == "mark":
                self.events.put_nowait(("played", body["mark"]["name"]))
            elif body["event"] == "dtmf":
                self.events.put_nowait(("key", body["dtmf"]["digit"]))
            elif body["event"] == "stop":
                for _ in range(math.ceil(1.5 * RATE * 2 / FRAME_BYTES)):  # quiet, so Prisma ends the last sentence
                    self.mic.put_nowait(bytes(FRAME_BYTES))
                break
        self.events.put_nowait(("hung_up", ""))

    async def _prisma(self, key: str) -> None:
        """Stream the patient's sound to Prisma, and put what it hears in the queue."""
        import websockets
        import websockets.exceptions

        headers = {"x-api-key-id": key, "model": STT_MODEL, "language_code": "hi-IN", "format": "transcribe",
                   "x-sample-rate": str(RATE), "x-min-silence-ms": str(PAUSE_MS), "x-max-speech-s": "12",
                   "x-idle-timeout-sec": "120"}
        ws = sender = None
        try:
            ws = await websockets.connect(LISTEN_URL, additional_headers=headers, open_timeout=10)
            hello = json.loads(await ws.recv())
            if hello.get("type") != "connected":
                raise ValueError(str(hello.get("message", hello)))

            async def send() -> None:
                while True:
                    await ws.send(await self.mic.get())
                    self.prisma_s += FRAME_BYTES / 2 / RATE

            sender = asyncio.create_task(send())
            async for raw in ws:
                message = json.loads(raw)
                if message.get("type") == "transcript" and message.get("text", "").strip():
                    self.events.put_nowait(("heard", message["text"].strip()))
                elif message.get("type") == "error":
                    raise ValueError(str(message.get("message", message)))
            raise ValueError("the connection closed")
        except (websockets.exceptions.WebSocketException, OSError, TimeoutError, ValueError) as err:
            self.events.put_nowait(("deaf", str(err)))
        finally:
            if sender:
                sender.cancel()
                await asyncio.gather(sender, return_exceptions=True)
            if ws:
                await ws.close()

    async def _say(self, line: str) -> str:
        """Send a line to the phone. Twilio sends the mark back when it has been played."""
        text = self.texts[line]
        self.marks += 1
        mark = f"{line}-{self.marks}"
        try:
            await self.ws.send_json({"event": "media", "streamSid": self.stream_sid,
                                     "media": {"payload": base64.b64encode(self.sounds[text]).decode()}})
            await self.ws.send_json({"event": "mark", "streamSid": self.stream_sid, "mark": {"name": mark}})
        except ConnectionError:
            pass  # they hung up; the queue says so next
        self.note("caller", text)
        # Where the question ends and the choices begin, going by its share of the letters. That can be a second late, and
        # an answer that starts in the question's last second is an answer to it.
        self.question_out = self.clock + (text.rfind("?") + 1) / len(text) * len(self.sounds[text]) / RATE - 1.0
        return mark

    async def _hush(self) -> None:
        """Stop talking at once."""
        try:
            await self.ws.send_json({"event": "clear", "streamSid": self.stream_sid})
        except ConnectionError:
            pass

    async def _converse(self) -> tuple[str, str]:
        """Ask who it is, then about the refill. Returns the result and the closing line that goes with it."""
        question, line, asked_again, asked_at, doubt = "greeting", "greeting", False, 0.0, False
        playing = await self._say(line)
        while True:
            try:
                kind, value = await asyncio.wait_for(self.events.get(), 0.1)
            except TimeoutError:
                quiet_s = self.clock - max(asked_at, self.last_loud)
                if playing or quiet_s < WAIT_S and self.clock - asked_at < LONGEST_WAIT_S:
                    continue
                kind, value = "silence", ""

            if kind == "played":
                if value == playing:
                    playing, asked_at = "", self.clock
                continue
            if kind == "hung_up":
                self.outcome = "hung_up"
                await self._last_words(line)
                return "", ""
            if kind == "deaf":
                self.note("problem", f"Prisma: {value}")
                await self._hush()
                return "needs_person", "needs_person"
            if kind == "key":
                answer = "stop" if value == "9" else KEYS[question].get(value, "unclear")
                self.note("patient", f"(pressed {value})", answer)
            elif kind == "silence":
                answer = "unclear"
                self.note("patient", "(silence)", answer)
            else:
                self.transcripts.append(value)
                answer = decide(value, line, self.names, self.words)
                # Everything heard is checked, also what was said over our voice. "Don't call me", "I'm not her" and a health
                # problem always count, and so does a no or later to the refill, because they only make us do less. A yes
                # said before the question is out doesn't: "हाँ" may only mean hello. After that, it counts even over the list
                # of choices. Three or more words from the line itself are our own voice, sent back by the phone line.
                does_less = answer in ("stop", "not_me", "away", "question") or question == "refill" and answer in ("no", "later")
                too_early = not does_less and (answer == "unclear" or self.started_talking < self.question_out)
                echo = len(value.split()) > 2 and plain(value) in plain(self.texts[line])
                if answer == "unclear" and question == "refill" and not echo and about_the_speaker(plain(value), self.names):
                    doubt = True  # perhaps "I'm not her" in words we don't know, so a later yes is for a person to judge
                if playing and (too_early or echo):
                    self.note("patient", value, "talked over, not used")
                    continue
                self.note("patient", value, answer)

            if playing:
                await self._hush()
            if answer == "stop":
                return "do_not_call", "do_not_call"
            if answer == "not_me":
                return "wrong_person", "wrong_person"
            if answer == "away":  # the right number, but not the patient: nothing more is said, and staff decide
                return "needs_person", "needs_person"
            if answer == "question":
                return "needs_person", "question"
            if answer == "later":
                return "call_later", "call_later"
            if answer == "no":
                return ("wrong_person", "wrong_person") if question == "greeting" else ("refill_no", "refill_no")
            if answer == "yes" and question == "refill":
                return ("needs_person", "needs_person") if doubt else ("refill_yes", "refill_yes")
            if answer == "yes":
                question, line, asked_again = "refill", "refill", False
            elif asked_again:
                return "needs_person", "needs_person"
            else:
                line, asked_again = f"{question}_again", True
            playing = await self._say(line)

    def _too_late_answer(self, value: str, line: str, unused: str) -> str:
        """The result that words said after the decision still lead to: do_not_call, wrong_person, needs_person or none."""
        self.transcripts.append(value)
        answer = decide(value, line, self.names, self.words)
        self.note("patient", value, answer if answer in ("stop", "not_me", "away") else unused)
        return {"stop": "do_not_call", "not_me": "wrong_person", "away": "needs_person"}.get(answer, "")

    async def _last_words(self, line: str) -> None:
        """They hung up. "Don't call me" said just before that is still on its way from Prisma, and it counts."""
        while self.clock - self.last_loud < 2:
            try:
                kind, value = await asyncio.wait_for(self.events.get(), 3)
            except TimeoutError:
                return
            if kind == "heard":
                if outcome := self._too_late_answer(value, line, "hung up, not used"):
                    if outcome != "needs_person":
                        self.on_block(self.contact, outcome)
                    elif self.outcome in ("do_not_call", "wrong_person"):
                        continue  # already blocked, and it stays blocked
                    self.outcome = outcome
                    return

    def _is_echo(self, value: str, line: str) -> bool:
        """Nearly every word is from the goodbye itself, so it is our own voice, sent back by the phone line."""
        said, ours = plain(value).split(), set(plain(self.texts[line]).split())
        return len(said) > 2 and sum(word in ours for word in said) >= 0.8 * len(said)

    async def _finish(self, outcome: str, line: str) -> None:
        """Say goodbye. Until the call is over, "don't call me", "I'm not her" and key 9 still count, and nothing else does."""
        self.outcome = outcome
        if outcome in ("do_not_call", "wrong_person"):
            self.on_block(self.contact, outcome)  # written down before the goodbye, in case they hang up
        last, said_it = await self._say(line), False
        give_up = asyncio.get_running_loop().time() + len(self.sounds[self.texts[line]]) / RATE + 8
        while asyncio.get_running_loop().time() < give_up:
            if said_it and (outcome in ("do_not_call", "wrong_person") or self.clock - self.last_loud > 1.5):
                return  # not while they are still speaking
            try:
                kind, value = await asyncio.wait_for(self.events.get(), 0.1)
            except TimeoutError:
                continue
            if kind == "played" and value == last:
                said_it = True
            elif kind == "hung_up":
                return await self._last_words("refill")
            elif kind == "heard" and outcome not in ("do_not_call", "wrong_person"):
                if self._is_echo(value, line):
                    self.note("patient", value, "our own voice, not used")
                elif (changed := self._too_late_answer(value, "refill", "after the goodbye began, not used")) not in ("", outcome):
                    await self._hush()
                    return await self._finish(changed, changed)
            elif kind == "key" and value == "9" and outcome != "do_not_call":
                self.note("patient", "(pressed 9)", "stop")
                await self._hush()
                return await self._finish("do_not_call", "do_not_call")


# ---------------------------------------------------------------------------
# The small web server that Twilio talks to
# ---------------------------------------------------------------------------

HANG_UP = '<?xml version="1.0" encoding="UTF-8"?><Response><Hangup/></Response>'
RING_S = 25
LONGEST_CALL_S = 180
ENDINGS = {"completed": "hung_up", "busy": "busy", "no-answer": "no_answer", "failed": "failed", "canceled": "canceled"}


class Line:
    """Places calls through Twilio, one at a time, and answers Twilio's requests about them."""

    def __init__(self, client, auth_token: str, from_number: str, public_url: str, key: str):
        from twilio.request_validator import RequestValidator

        self.client, self.validator, self.from_number, self.key = client, RequestValidator(auth_token), from_number, key
        self.public_url = public_url.rstrip("/")
        self.calls: dict[str, Call] = {}
        self.hello = secrets.token_urlsafe(8)

    async def open(self, port: int) -> None:
        from aiohttp import web

        # On Windows, Python prints a long error when the other side closes a finished connection first. It is harmless.
        asyncio.get_running_loop().set_exception_handler(
            lambda loop, info: isinstance(info.get("exception"), ConnectionResetError) or loop.default_exception_handler(info))
        app = web.Application()
        app.add_routes([web.get("/health", self._health), web.post("/voice", self._voice),
                        web.post("/status", self._status), web.get("/media", self._media)])
        self.runner = web.AppRunner(app, access_log=None)
        await self.runner.setup()
        await web.TCPSite(self.runner, "127.0.0.1", port).start()  # only this computer; a tunnel makes it reachable

    async def close(self) -> None:
        await self.runner.cleanup()

    async def _health(self, _request):
        from aiohttp import web

        return web.Response(text=self.hello)

    async def check_reachable(self) -> None:
        """Ask our own public address for a word only this run knows, so no phone rings for a broken setup."""
        import aiohttp

        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
                async with session.get(self.public_url + "/health") as reply:
                    if reply.status == 200 and (await reply.text()) == self.hello:
                        return
                    problem = f"something else answered ({reply.status})"
        except (aiohttp.ClientError, TimeoutError, OSError) as err:
            problem = str(err) or err.__class__.__name__
        raise ValueError(f"PUBLIC_URL ({self.public_url}) does not reach this program: {problem}. Nobody was called.")

    async def _form(self, request) -> tuple[Call, dict]:
        """A request's fields, once Twilio's signature proves who sent it."""
        from aiohttp import web

        form = dict(await request.post())
        if not self.validator.validate(self.public_url + request.raw_path, form, request.headers.get("X-Twilio-Signature", "")):
            raise web.HTTPForbidden(text="Not signed by Twilio.")
        call = self.calls.get(request.query.get("call", ""))
        if call is None:
            raise web.HTTPNotFound(text="No such call.")
        return call, form

    async def _voice(self, request):
        """Someone or something picked up. Twilio asks what to do."""
        from aiohttp import web

        call, form = await self._form(request)
        call.sid = form.get("CallSid", "")
        if form.get("AnsweredBy", "").startswith(("machine", "fax")):
            call.outcome = "voicemail"  # leave no message: anyone could listen to it
            return web.Response(text=HANG_UP, content_type="text/xml")
        stream = quoteattr("ws" + self.public_url.removeprefix("http") + "/media")  # https becomes wss
        return web.Response(content_type="text/xml", text=(
            f'<?xml version="1.0" encoding="UTF-8"?><Response><Connect><Stream url={stream}>'
            f'<Parameter name="call" value={quoteattr(call.token)}/></Stream></Connect><Hangup/></Response>'))

    async def _status(self, request):
        """The call is over, or nobody picked up."""
        from aiohttp import web

        call, form = await self._form(request)
        if form.get("CallStatus") in ENDINGS:
            call.outcome = call.outcome or ENDINGS[form["CallStatus"]]
            call.ended.set()
        return web.Response(status=204)

    async def _media(self, request):
        """The live sound of one call. Refused unless Twilio signed it and it names a call we just placed."""
        from aiohttp import web

        # Twilio says to check the signature here too, but not which form of the address it signs, so try each.
        address = self.public_url + request.raw_path
        forms = [f"{a}{slash}" for a in (address, "ws" + address.removeprefix("http")) for slash in ("", "/")]
        if not any(self.validator.validate(a, {}, request.headers.get("X-Twilio-Signature", "")) for a in forms):
            raise web.HTTPForbidden(text="Not signed by Twilio.")
        ws = web.WebSocketResponse(max_msg_size=2**20)
        await ws.prepare(request)
        async for message in ws:
            body = json.loads(message.data)
            if body.get("event") != "start":
                continue
            start = body["start"]
            call = self.calls.get(start.get("customParameters", {}).get("call", ""))
            if call and not call.connected and start.get("callSid") == call.sid:
                call.connected = True
                try:
                    await call.run(ws, start["streamSid"], self.key)
                finally:
                    call.done.set()
            break
        await ws.close()
        return ws

    async def place(self, call: Call) -> None:
        """Phone one person, and wait until the call is over."""
        import requests
        from twilio.base.exceptions import TwilioException

        self.calls[call.token] = call
        try:
            await asyncio.to_thread(
                self.client.calls.create, to=call.contact["phone"], from_=self.from_number,
                url=f"{self.public_url}/voice?call={call.token}",
                status_callback=f"{self.public_url}/status?call={call.token}",
                machine_detection="Enable",  # Twilio listens for an answering machine before it asks us what to do
                timeout=RING_S, time_limit=LONGEST_CALL_S)  # Twilio records nothing unless asked, and we don't ask
            await asyncio.wait_for(call.ended.wait(), RING_S + LONGEST_CALL_S + 60)
            if call.connected:
                await asyncio.wait_for(call.done.wait(), 10)  # the last words may arrive after the call has ended
        except TwilioException as err:
            call.outcome = "not_placed"
            reason = getattr(err, "msg", "") or str(err).splitlines()[0]
            raise ValueError(f"Twilio did not place the call to {call.contact['id']}: {reason}. Nobody else was called.") from None
        except requests.RequestException:
            raise ValueError(f"Lost the connection to Twilio while calling {call.contact['id']}. Look in the Twilio Console to "
                             "see if the call was made. Nobody else was called.") from None
        except TimeoutError:
            pass  # Twilio never told us how it ended
        finally:
            call.outcome = call.outcome or "unknown"
            del self.calls[call.token]


NEXT_STEP = {
    "refill_yes": "Pharmacist: check the prescription, then prepare the refill",
    "refill_no": "Nothing to prepare",
    "call_later": "Call again later",
    "wrong_person": "Don't call. Check the phone number",
    "do_not_call": "Never call this number again. Read what they said, in case they also asked for something",
    "needs_person": "Read what they said BEFORE phoning. If it could mean 'don't call me', don't phone. Otherwise phone today",
    "voicemail": "No message was left. Try again later",
    "no_answer": "Try again later",
    "busy": "Try again later",
    "hung_up": "They hung up, or the line dropped. Try again later",
    "failed": "Check the phone number",
    "canceled": "Try again later",
    "not_placed": "Twilio refused the call. Fix the problem, then run again",
    "unknown": "Look at the call in the Twilio Console",
}


def free_name(path: Path) -> Path:
    """This path, or the next free name if another program, such as Excel, keeps the file locked."""
    for n in range(1, 100):
        choice = path if n == 1 else path.with_name(f"{path.stem}_{n}{path.suffix}")
        try:
            if choice.exists():
                with open(choice, "r+b"):
                    pass
            if n > 1:
                print(f"{path.name} is open in another program, so the new one is {choice.name}.")
            return choice
        except PermissionError:
            continue
    raise ValueError(f"{path.name} can't be replaced. Close the programs that have it open, then run again.")


def write_staff_list(path: Path, calls: list[Call]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:  # the mark at the start makes Excel show Hindi properly
        rows = csv.writer(f)
        rows.writerow(["id", "name", "result", "what to do", "what they said"])
        rows.writerows([c.contact["id"], c.contact["name"], c.outcome, NEXT_STEP[c.outcome], c.for_staff()] for c in calls)


# ---------------------------------------------------------------------------
# simulate: the same calls, on a pretend phone line
# ---------------------------------------------------------------------------

PRETEND_SID, PRETEND_TOKEN = "AC" + "0" * 32, "pretend-token"
PRETEND_NUMBER = "+910000000000"  # no Indian mobile number starts with 0


def patient_clips(calls: list[dict]) -> list[tuple[str, str, str, dict]]:
    """(file name, words, voice, the part of the sample it belongs to) of everything the patients say."""
    clips = []
    for call in calls:
        parts = [r for r in call.get("replies", []) if "say" in r]
        clips += [(f"{call['id']}_{n}.wav", part["say"], call["voice"], part) for n, part in enumerate(parts, 1)]
    return clips


def load_patients(path: Path, folder: Path, only: list[str]) -> list[dict]:
    """The pretend patients, with their recordings."""
    calls = json.loads(path.read_text(encoding="utf-8-sig"))["calls"]
    if unknown := sorted(set(only) - {c["id"] for c in calls}):
        raise ValueError(f"{path.name} has no call named {', '.join(unknown)}. Choose from: {', '.join(c['id'] for c in calls)}.")
    calls = [c for c in calls if not only or c["id"] in only]
    for clip, _, _, part in patient_clips(calls):
        if not (folder / clip).exists():
            raise ValueError(f"The recording {clip} is missing from {folder}. Run make-sample first.")
        part["sound"] = read_phone_wav(folder / clip)
    return calls


def make_sample(path: Path, out: Path) -> None:
    sample = json.loads(path.read_text(encoding="utf-8-sig"))
    clips = patient_clips(sample["calls"])
    for name, text, voice, _ in clips:
        check_voice(voice, f"{name} in {path.name}")
        check_tags(text)
    client = TimbreClient()
    for name, text, voice, _ in clips:
        client.synthesize(text, voice=voice, language=sample["language"], audio_config=AUDIO, output_file=out / name)
        with wave.open(str(out / name)) as w:
            print(f"  {name:<18} {w.getnframes() / RATE:4.1f}s  {voice:<8} {text}")
    print(f"Saved {len(clips)} recordings to {out}. Billable characters: {sum(len(text) for _, text, _, _ in clips)}")


def show(call: Call) -> list[str]:
    who = {"caller": "AI", "patient": "PATIENT", "problem": "PROBLEM"}
    return [f"{t['at_s']:5.1f}s  {who[t['who']]:<7}  {t['text']}" + (f"  [{t['answer']}]" if t["answer"] else "") for t in call.talk]


async def simulate(args, script: dict, contact: dict, patients: list[dict]) -> None:
    from pretend_twilio import PretendTwilio
    from twilio.rest import Client

    key = TimbreClient().api_key
    args.out.mkdir(parents=True, exist_ok=True)
    sounds, billable = record_lines(list(spoken(script, contact).values()), script, prompts_folder(args.out))
    # In a free test nothing has to travel, so the calls can run faster than real ones.
    twilio = PretendTwilio(PRETEND_TOKEN, speed=8 if os.getenv("TIMBRE_DRY_RUN") else 1)
    line = Line(Client(PRETEND_SID, PRETEND_TOKEN, http_client=twilio), PRETEND_TOKEN, PRETEND_NUMBER,
                f"http://127.0.0.1:{args.port}", key)
    await line.open(args.port)
    calls, gaps, report = [], [], ["# Practice calls", ""]
    try:
        await line.check_reachable()
        for sample in patients:
            print(f"  {sample['id']}: {sample['title']}")
            call = Call(contact, script, sounds, lambda *_: None)  # practice never touches the real do-not-call list
            record = twilio.expect(sample)
            await line.place(call)
            calls.append(call)
            gaps += record["gaps"]
            for row in show(call):
                print(f"    {row}")
            print(f"    result: {call.outcome}" + ("" if call.outcome == sample["expect"] else f" (expected {sample['expect']})"))
            report += [f"## {sample['id']}: {sample['title']}", "", f"Result: **{call.outcome}**. {NEXT_STEP[call.outcome]}.", ""]
            report += [f"- {row.strip()}" for row in show(call)] + ([""] if call.talk else [])
            if record["said"]:
                sides = [array("h", ulaw_to_pcm(record[side])) for side in ("said", "heard")]
                with wave.open(str(free_name(args.out / f"{sample['id']}.wav")), "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(RATE)
                    w.writeframes(array("h", (max(-32768, min(32767, a + b)) for a, b in zip(*sides))).tobytes())
    finally:
        await line.close()
    staff = free_name(args.out / "staff_list.csv")
    write_staff_list(staff, calls)
    free_name(args.out / "report.md").write_text("\n".join(report).rstrip() + "\n", encoding="utf-8")
    free_name(args.out / "heard.json").write_text(json.dumps({p["id"]: c.transcripts for p, c in zip(patients, calls) if c.connected},
                                                    ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    good = sum(c.outcome == p["expect"] for p, c in zip(patients, calls))
    print(f"{good} of {len(calls)} calls ended as expected."
          + (f" The patient waited {statistics.median(gaps):.1f} s for a reply (median), {max(gaps):.1f} s at most." if gaps else ""))
    print(f"Saved the calls, report.md and {staff.name} to {args.out}. Billable characters: {billable}. "
          f"Prisma audio: {sum(c.prisma_s for c in calls):.1f} s")


# ---------------------------------------------------------------------------
# call: real people. Shows the plan, and dials only with --dial
# ---------------------------------------------------------------------------

def twilio_settings() -> dict:
    names = ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM_NUMBER", "PUBLIC_URL")
    values = {n: os.getenv(n, "").strip() for n in names}
    if missing := [n for n, v in values.items() if not v]:
        raise ValueError(f"Set {', '.join(missing)} in your .env file to make real calls. Nobody was called.")
    if not re.fullmatch(r"https://[^/\s]+/?", values["PUBLIC_URL"]):
        raise ValueError("PUBLIC_URL must be an https address with nothing after the name, like https://example.com. "
                         "Nobody was called.")
    return values


def plan(contacts: list[dict], script: dict, records: Records) -> list[dict]:
    now, ready = dt.datetime.now(IST), []
    print(f"It is {now:%H:%M} in India.")
    for contact in contacts:
        reasons = why_not(contact, script, records, now)
        if not reasons and (same := [c["id"] for c in ready if c["phone"] == contact["phone"]]):
            reasons = [f"{same[0]} calls the same number in this round"]
        print(f"  {contact['id']:<6} {'NOT called: ' + '; '.join(reasons) if reasons else 'may be called'}")
        if not reasons:
            ready.append(contact)
    return ready


async def dial(args, script: dict, ready: list[dict], records: Records, settings: dict) -> None:
    from twilio.http.http_client import TwilioHttpClient
    from twilio.rest import Client

    key = TimbreClient().api_key
    client = Client(settings["TWILIO_ACCOUNT_SID"], settings["TWILIO_AUTH_TOKEN"], http_client=TwilioHttpClient(timeout=20))
    line = Line(client, settings["TWILIO_AUTH_TOKEN"], settings["TWILIO_FROM_NUMBER"], settings["PUBLIC_URL"], key)
    calls: list[Call] = []
    billable = 0
    await line.open(args.port)
    try:
        await line.check_reachable()
        texts = [text for contact in ready for text in spoken(script, contact).values()]
        sounds, billable = record_lines(texts, script, prompts_folder(args.out))
        for contact in ready:
            # Checked again just before each call: the clock moves on, and an earlier call may have blocked this number.
            if reasons := why_not(contact, script, records, dt.datetime.now(IST)):
                print(f"  {contact['id']:<6} NOT called: {'; '.join(reasons)}")
                continue
            call = Call(contact, script, sounds, lambda c, reason: records.block(c["phone"], reason))
            calls.append(call)
            records.add(contact, "dialling")
            try:
                await line.place(call)
            finally:
                records.add(contact, call.outcome)
            print(f"  {contact['id']:<6} {call.outcome}: {NEXT_STEP[call.outcome]}")  # never what the patient said
    finally:
        await line.close()
        if calls:
            staff = args.records / f"staff_list_{dt.datetime.now(IST):%Y-%m-%d_%H%M%S}.csv"
            write_staff_list(staff, calls)
            print(f"Saved {staff}. Billable characters: {billable}. Prisma audio: {sum(c.prisma_s for c in calls):.1f} s")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make-sample", help="voice the pretend patients with Timbre 3")
    m.add_argument("--patients", type=Path, default=HERE / "sample_patients.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_patients")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    a = sub.add_parser("check-answers", help="check how answers are understood (free)")
    a.add_argument("--answers", type=Path, default=HERE / "sample_answers.json")
    s = sub.add_parser("simulate", help="practice calls on a pretend phone line")
    s.add_argument("--patients", type=Path, default=HERE / "sample_patients.json")
    s.add_argument("--audio", type=Path, default=HERE / "sample_patients", help="folder with the patients' recordings")
    s.add_argument("--only", nargs="+", default=[], metavar="ID", help="only these practice calls")
    c = sub.add_parser("call", help="show who may be called now; with --dial, phone them")
    c.add_argument("--dial", action="store_true", help="really phone people")
    c.add_argument("--records", type=Path, default=HERE / "call_records", help="tries and do-not-call list; keep this folder")
    for p in (a, s, c):
        p.add_argument("--script", type=Path, default=HERE / "call_script.json")
    for p in (s, c):
        p.add_argument("--contacts", type=Path, default=HERE / "contacts.json")
        p.add_argument("--out", type=Path, default=HERE / "out")
        p.add_argument("--port", type=int, default=8768)
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_patients", args.force)
        make_sample(args.patients, args.out)
        return
    script = load_script(args.script)
    if args.command == "check-answers":
        check_answers(args.answers, script)
        return
    contacts = load_contacts(args.contacts)
    if args.command == "simulate":
        patients = load_patients(args.patients, args.audio, args.only)
        print(f"Practice calls to {contacts[0]['name']} on a pretend phone line. No phone rings.")
        asyncio.run(simulate(args, script, contacts[0], patients))
        return

    records = Records(args.records)
    ready = plan(contacts, script, records)
    if not args.dial:
        print(f"{len(ready)} of {len(contacts)} may be called now. Nobody was called: add --dial to phone them.")
    elif not ready:
        print("Nobody was called.")
    elif os.getenv("TIMBRE_DRY_RUN"):
        raise ValueError("--dial makes real calls, so it can't be used in a free test. Use simulate.")
    else:
        asyncio.run(dial(args, script, ready, records, twilio_settings()))


if __name__ == "__main__":
    run(main)
