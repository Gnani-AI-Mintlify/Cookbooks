"""Turn recorded customer calls into a redacted, searchable archive with Prisma Batch, and measure how accurate it is.

Make the sample calls once (Timbre 3 voices the agents and customers):
    python3 archive_calls.py make-sample
Archive the calls (Prisma Batch, then amounts, account numbers and redaction on your computer):
    python3 archive_calls.py archive
Measure accuracy on the labelled sample, with and without keyterms and denoising:
    python3 archive_calls.py evaluate
Search the archive (free, no network):
    python3 archive_calls.py search NEFT
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import random
import re
import tempfile
import time
import unicodedata
import wave
from array import array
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

PHONE = AudioConfig(sample_rate=8000)  # narrowband telephony, what a call-centre recorder keeps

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


BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
AUDIO_TYPES = {".aac", ".amr", ".flac", ".m4a", ".mp3", ".mp4", ".ogg", ".opus", ".wav", ".webm"}
MAX_UPLOAD_MB = 10  # direct upload limit per file
FORMATS = ("codemix", "transcribe", "verbatim")
LANGUAGES = {"hi-IN", "en-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "pa-IN", "ta-IN", "te-IN",
             "indic-auto", "auto"}
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
LAST_CALL = [0.0]  # when the last Prisma call went out

# The four settings evaluate compares. archive uses the last one.
SETTINGS = {
    "plain": {"keyterms": False, "denoise": False},
    "denoise": {"keyterms": False, "denoise": True},
    "keyterms": {"keyterms": True, "denoise": False},
    "both": {"keyterms": True, "denoise": True},
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Words to digits: Prisma's codemix format writes numbers as words
# ---------------------------------------------------------------------------

def fold(text: str) -> str:
    """One spelling for matching: drop the nukta dot and chandrabindu, lower-case Latin letters.

    Prisma can write हज़ार or हजार and पाँच or पांच for the same word.
    """
    text = unicodedata.normalize("NFC", text)  # also splits ड़ into ड + nukta, so the next line removes it
    return text.replace("़", "").replace("ँ", "ं").lower()


# Hindi 0 to 99, one entry per number, spelling variants separated by "/". Every one is a separate word.
HINDI_0_99 = (
    "शून्य/जीरो/ज़ीरो एक दो तीन चार पाँच/पांच छह/छः/छे/छै सात आठ नौ "
    "दस ग्यारह बारह तेरह चौदह पंद्रह/पन्द्रह सोलह सत्रह/सत्तरह अठारह/अट्ठारह उन्नीस "
    "बीस इक्कीस बाईस/बाइस तेईस/तेइस चौबीस पच्चीस छब्बीस सत्ताईस/सत्ताइस अट्ठाईस/अठाईस/अट्ठाइस उनतीस/उन्तीस "
    "तीस इकतीस/इकत्तीस बत्तीस तैंतीस/तेंतीस चौंतीस/चौतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस/उन्तालीस "
    "चालीस इकतालीस बयालीस/ब्यालीस तैंतालीस/तिरालीस चवालीस/चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास/उन्चास "
    "पचास इक्यावन/इकयावन बावन तिरपन/तिरेपन चौवन/चौव्वन पचपन छप्पन सत्तावन अट्ठावन/अठावन उनसठ "
    "साठ इकसठ बासठ तिरसठ/तिरेसठ चौंसठ/चौसठ पैंसठ छियासठ सड़सठ/सरसठ अड़सठ उनहत्तर "
    "सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर/सतत्तर अठहत्तर उन्यासी/उनासी "
    "अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी/अठासी नवासी "
    "नब्बे इक्यानवे/इक्यानबे बानवे/बानबे तिरानवे/तिरानबे चौरानवे/चौरानबे पचानवे/पंचानवे/पचानबे/पंचानबे छियानवे/छियानबे "
    "सत्तानवे/सत्तानबे अट्ठानवे/अट्ठानबे/अठानवे/अठानबे निन्यानवे/निन्यानबे"
).split()
ENGLISH_UNITS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                 "fifteen sixteen seventeen eighteen nineteen").split()
ENGLISH_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
                "eighty": 80, "ninety": 90}

NUMBER_WORDS: dict[str, int] = {fold(w): n for n, words in enumerate(HINDI_0_99) for w in words.split("/")}
NUMBER_WORDS.update({w: n for n, w in enumerate(ENGLISH_UNITS)})
NUMBER_WORDS.update(ENGLISH_TENS)
MULTIPLIERS = {fold(w): m for w, m in [("सौ", 100), ("हज़ार", 1000), ("लाख", 100_000), ("करोड़", 10_000_000),
                                        ("hundred", 100), ("thousand", 1000), ("lakh", 100_000), ("lakhs", 100_000),
                                        ("lac", 100_000), ("crore", 10_000_000), ("crores", 10_000_000)]}
FRACTIONS = {fold("डेढ़"): 1.5, fold("ढाई"): 2.5}
PLUS_PART = {fold("साढ़े"): 0.5, fold("साढे"): 0.5, fold("सवा"): 0.25, fold("पौने"): -0.25}  # साढ़े तीन हज़ार = 3,500
REPEAT = {"double": 2, "triple": 3, fold("डबल"): 2, fold("ट्रिपल"): 3}
CURRENCY = {fold(w) for w in ("रुपये", "रुपए", "रुपया", "रुपयों", "रूपये", "रूपए", "रुपीज़", "रु", "rupees", "rupee", "rs", "inr")}
DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
DIGITS_RE = re.compile(r"₹?(\d[\d,]*(?:\.\d+)?)(?:/-)?")
PUNCT = ".,!?;:।\"'()[]{}…–—"
SENTENCE_END = set(".?!।")


def word_kind(core: str) -> tuple[str, float] | None:
    """What a single word is, if it is part of a number."""
    key = fold(core)
    digits = DIGITS_RE.fullmatch(key.translate(DEVANAGARI_DIGITS))
    if digits:
        number = digits.group(1).replace(",", "")
        return "digits", float(number) if "." in number else int(number)
    if key in NUMBER_WORDS:
        return "unit", NUMBER_WORDS[key]
    if key in MULTIPLIERS:
        return "mult", MULTIPLIERS[key]
    if key in FRACTIONS:
        return "frac", FRACTIONS[key]
    if key in PLUS_PART:
        return "half", PLUS_PART[key]
    if key in REPEAT:
        return "repeat", REPEAT[key]
    if key == "and":
        return "and", 0
    return None

POINT_WORDS = {fold(w) for w in ("point", "पॉइंट", "पॉइन्ट", "प्वाइंट", "दशमलव")}
SOME_WORDS = {fold(w) for w in ("कुछ", "कई", "चंद", "few", "some", "several", "many")}  # 'कुछ हज़ार' is not 1,000


def split_money(text: str) -> str:
    """'Rs.500' -> 'Rs 500' and '2.5lakh' -> '2.5 lakh', so the amount is a word of its own."""
    text = re.sub(r"(?<![A-Za-z\u0900-\u097f])(rs|inr|रु)\.? ?(?=\d)", lambda m: m[1] + " ", text, flags=re.I)
    return re.sub(r"(?<=\d)(?=(?:rs|rupees?|lakhs?|lac|crores?|thousand|रुपये|रुपए|लाख|हज़ार|हजार|करोड़)(?![A-Za-z]))", " ", text, flags=re.I)


def join_points(tokens: list[str]) -> list[str]:
    """'दो दशमलव पाँच लाख' and 'two point five lakh' -> '2.5 लाख'. Only before a word like lakh or rupees."""
    out, i = [], 0
    while i < len(tokens):
        whole = word_kind(out[-1]) if out and fold(tokens[i]) in POINT_WORDS else None
        digits, j = "", i + 1
        while whole and j < len(tokens) and (kind := word_kind(tokens[j])) and (kind[0] == "digits" or kind[0] == "unit" and kind[1] < 10):
            digits, j = digits + str(int(kind[1])), j + 1
        following = fold(tokens[j].strip(PUNCT)) if j < len(tokens) else ""
        if whole and whole[0] in ("unit", "digits") and digits and (following in MULTIPLIERS or following in CURRENCY):
            value = int(whole[1])
            out.pop()
            if out and value < 10 and fold(out[-1]) in ENGLISH_TENS:  # 'twenty two point five'
                value += ENGLISH_TENS[fold(out.pop())]
            out.append(f"{value}.{digits}")
            i = j
        else:
            out.append(tokens[i])
            i += 1
    return out


def is_compound(prev: tuple, word: tuple) -> bool:
    """English 'twenty five' is one number. Hindi has a word for each of 0 to 99, so it never needs this."""
    return prev[2] in ENGLISH_TENS and word[0] == "unit" and 0 < word[1] < 10 and word[2] in ENGLISH_UNITS


def piece_value(words: list[tuple]) -> tuple[str, bool]:
    """Digits for one number, and whether it has a हज़ार/lakh-sized multiplier (so it is probably money)."""
    if any(w[0] in ("mult", "frac", "half") for w in words):
        total, current, part = 0.0, 0.0, 0.0
        for kind, value, *_ in words:
            if kind in ("unit", "digits"):
                current += value + part
                part = 0.0
            elif kind == "frac":
                current += value
            elif kind == "half":
                part = value
            elif kind == "mult" and value == 100:
                current = ((current or 1) + part) * 100
                part = 0.0
            elif kind == "mult":
                total += ((current or 1) + part) * value
                current = part = 0.0
        big = any(w[0] in ("frac", "half") or (w[0] == "mult" and w[1] >= 1000) for w in words)
        return str(int(round(total + current))), big  # "दो सौ" alone could be anything; "दो हज़ार" is money
    # No multiplier: digits said one after another, like an account or phone number.
    out, i = "", 0
    while i < len(words):
        kind, value = words[i][:2]
        if kind == "repeat" and i + 1 < len(words) and words[i + 1][0] == "unit":
            out += str(int(words[i + 1][1])) * int(value)
            i += 2
            continue
        if i + 1 < len(words) and is_compound(words[i], words[i + 1]):
            out += str(int(value + words[i + 1][1]))
            i += 2
            continue
        if kind == "digits":  # as written, so an OTP keeps its leading 0
            out += re.sub(r"\D", "", words[i][2].translate(DEVANAGARI_DIGITS))
        elif kind == "unit":
            out += str(int(value))
        i += 1
    return out, False


def separate_amounts(words: list[tuple]) -> list[list[tuple]]:
    """'four thousand five hundred six thousand and three thousand' is 4500, 6000 and 3000: a second "thousand" starts a new number."""
    out, current = [], []
    for w in words:
        if w[0] == "mult":
            big = [i for i, x in enumerate(current) if x[0] == "mult" and x[1] >= 1000]
            again = (any(current[i][1] <= w[1] for i in big) if w[1] >= 1000
                     else any(x[0] == "mult" for x in current[big[-1] + 1 if big else 0:]))
            start = len(current)
            while start and current[start - 1][0] in ("unit", "digits", "frac", "half", "and"):
                start -= 1
            if again and 0 < start < len(current):
                out.append(current[:start])
                current = current[start:]
        current.append(w)
    return [*out, current]


def ends_run(word: dict, nxt: dict) -> bool:
    """A full stop ends a number. A comma does too, except between single digits read out one by one."""
    if word["decimal"] or nxt["decimal"]:
        return True
    if set(word["trail"]) & SENTENCE_END:
        return True
    if "," not in word["trail"]:
        return False
    single = [bool(w["kind"]) and (w["kind"][0] == "repeat" or (w["kind"][0] == "unit" and w["kind"][1] < 10))
              for w in (word, nxt)]
    return not all(single)


PLUS_91_RE = re.compile(r"\+91[ -]?(?=[\d(])")
SPLIT_DIGITS_RE = re.compile(r"(?<![\d,.])\d+(?:(?: ?- ?|[.।,]{1,3} | [.।] | )\d+)+(?![\d,]|\.\d)")
DATE_RE = re.compile(r"\b\d{1,2}-\d{1,2}-\d{2,4}\b|\b(?:19|20)\d{2}-(?:19|20)?\d{2}\b")
MONEY_NEXT_RE = re.compile(r" ?(?:rupee|rs\b|रुप|रूप|/-|हज़ार|हजार|लाख|thousand|lakh)", re.I)
GROUPED_RE = re.compile(r"₹?\d{1,3}(?:,\d{2,3})+(?:/-)?")  # 1,20,000: commas like these are only written in amounts


def join_split_digits(text: str) -> str:
    """'98765-43210' and '987654। 3210' become one number, so a mobile, Aadhaar or card number is still recognised.

    Only lengths those numbers have are joined, so two amounts said one after the other stay apart."""
    def join(match) -> str:
        digits, sizes = re.sub(r"\D", "", match[0]), [len(g) for g in re.findall(r"\d+", match[0])]
        if DATE_RE.search(match[0]) or MONEY_NEXT_RE.match(text, match.end()):
            return match[0]
        if re.search(r"[.।,]", match[0]) and all(g.endswith("00") for g in re.findall(r"\d+", match[0])):
            return match[0]  # "60000, 50000" is two amounts
        if re.match(r"[1-9]\d*0000[.।,]", match[0]):
            return match[0]  # "750000, 1250" too
        if "," in match[0] and (all(re.fullmatch(r"(?:19|20)\d\d", g) for g in re.findall(r"\d+", match[0]))
                                or any(MONEY_LIST.match(bare(w)) for w in text[:match.start()].split()[-3:])):
            return match[0]  # "2019, 2020, 2021", or "किस्तें 4520, 6035, 3010"
        whole = ((len(digits) == 10 and digits[0] in "6789" and min(sizes) >= (4 if re.search(r"[.।,]", match[0]) else 2))
                 or (len(digits) in (12, 16) and min(sizes) >= 4) or ("-" in match[0] and len(digits) >= 9)
                 or ("-" in match[0] and 4 <= len(digits) <= 8 and re.search(r"otp|ओटीपी", text[:match.start()], re.I)))
        return digits if whole else match[0]
    text = PLUS_91_RE.sub("", text.translate(DEVANAGARI_DIGITS))
    return SPLIT_DIGITS_RE.sub(join, text)


def to_digits(text: str, every_number: bool = False) -> tuple[list[str], list[dict]]:
    """Rewrite number words as digits. Returns the words, and where each number is.

    'पच्चीस हज़ार रुपये' -> '25000 रुपये' (an amount); 'चार पाँच शून्य एक ...' -> '4501...'.
    A single word under 10 is left alone unless next to a currency word, so 'बता दो' stays
    'बता दो' and 'the new one' stays as it is. every_number=True converts those too (for scoring).
    """
    tokens = join_points(split_money(text).split())
    parsed = []
    for tok in tokens:
        core = tok.strip(PUNCT)
        lead = tok[:len(tok) - len(tok.lstrip(PUNCT))]
        trail = tok[len(tok.rstrip(PUNCT)):]
        kind = word_kind(core) if core else None
        parsed.append({"tok": tok, "core": core, "lead": lead, "trail": trail, "key": fold(core),
                       "kind": kind, "decimal": False})
    for i, p in enumerate(parsed):  # a decimal is a number before "lakh", or as money. "8.5 percent" and "10.30 बजे" stay as said
        nxt, prev = parsed[i + 1]["key"] if i + 1 < len(parsed) else "", parsed[i - 1]["key"] if i else ""
        if p["kind"] and p["kind"][0] == "digits" and "." in p["core"] and (nxt not in MULTIPLIERS or p["trail"]):
            p["decimal"] = True
            if nxt not in CURRENCY and prev not in CURRENCY and "₹" not in (p["core"] + prev):
                p["kind"] = None
        # 'कुछ हज़ार' or '2-3 lakh' is not one thousand or one lakh: leave it as it was said
        couple = prev == "of" and i > 1 and parsed[i - 2]["key"] in ("couple", "lots", *SOME_WORDS)  # but 'a fee of hundred rupees' is 100
        vague = prev in SOME_WORDS or couple or prev and not parsed[i - 1]["kind"] and re.search(r"\d", prev) and not parsed[i - 1]["trail"]
        if p["kind"] and p["kind"][0] == "mult" and vague:
            p["kind"] = None
    # "and", "double" and "डबल" only count between number words.
    for i, p in enumerate(parsed):
        if p["kind"] and p["kind"][0] in ("and", "repeat"):
            nxt = parsed[i + 1]["kind"] if i + 1 < len(parsed) else None
            prev = parsed[i - 1]["kind"] if i > 0 else None
            if not nxt or nxt[0] not in ("unit", "digits") or (p["kind"][0] == "and" and (not prev or prev[0] != "mult")):
                p["kind"] = None  # "six hundred and fifty" is one number; "25,000 and 5,000" is two

    words_out, numbers, i = [], [], 0
    while i < len(parsed):
        if not parsed[i]["kind"]:
            words_out.append(parsed[i]["tok"])
            i += 1
            continue
        j = i  # a run of number words, ended by a full stop or a non-number word
        while j + 1 < len(parsed) and parsed[j + 1]["kind"] and not ends_run(parsed[j], parsed[j + 1]):
            j += 1
        if parsed[i]["decimal"]:  # '₹1,250.75': the paise stay in the text; the amount is in whole rupees
            numbers.append({"index": len(words_out), "digits": str(int(parsed[i]["kind"][1])), "amount": True})
            words_out.append(parsed[i]["core"] + parsed[i]["trail"])
            i += 1
            continue
        run = [(p["kind"][0], p["kind"][1], p["key"], p["core"]) for p in parsed[i:j + 1]]
        has_mult = any(w[0] in ("mult", "frac", "half") for w in run)
        pieces, current = [], []
        for w in run:  # 'दो पच्चीस हज़ार' is two numbers: a unit straight after a unit starts a new one
            if (has_mult and current and w[0] in ("unit", "digits") and current[-1][0] in ("unit", "digits")
                    and not is_compound(current[-1], w)
                    # 'पाँच हज़ार 9876543210': an amount, then a phone number
                    or has_mult and current and w[0] == "digits" and len(re.sub(r"\D", "", w[3])) >= 9):
                pieces.append(current)
                current = []
            current.append(w)
        pieces.append(current)
        pieces = [part for piece in pieces for part in separate_amounts(piece)]
        before = parsed[i - 1]["key"] if i > 0 else ""
        after = parsed[j + 1]["key"] if j + 1 < len(parsed) else ""
        for n, piece in enumerate(pieces):
            if n and piece[0][0] == "and":
                words_out.append(piece[0][3])
                piece = piece[1:]
            if any(w[0] in ("half", "frac") for w in piece) and not any(w[0] == "mult" for w in piece):
                words_out.extend(w[3] for w in piece)  # 'पौने बारह बजे' is a time: leave it as it was said
                continue
            digits, multiplied = piece_value(piece)
            if not digits:
                words_out.extend(w[3] for w in piece)
                continue
            money = ((n == len(pieces) - 1 and after in CURRENCY)
                     or (n == 0 and (before in CURRENCY or before == "₹" or parsed[i]["core"].startswith("₹"))))
            if money and not multiplied and len(digits) >= 9 and not GROUPED_RE.fullmatch(piece[0][3]):
                money = False  # nobody says a nine-digit amount digit by digit: "5000 रुपये 98765..." is a phone number
            single_small = len(piece) == 1 and piece[0][0] == "unit" and piece[0][1] < 10
            if single_small and not money and not every_number:
                words_out.append(piece[0][3])
                continue
            numbers.append({"index": len(words_out), "digits": digits, "amount": bool(money or multiplied)})
            words_out.append(digits)
        if words_out:
            words_out[-1] += parsed[j]["trail"]
        i = j + 1
    return words_out, numbers


# ---------------------------------------------------------------------------
# Find amounts and account numbers, and mask personal details
# ---------------------------------------------------------------------------

ACCOUNT_WORDS = {fold(w) for w in ("account", "acount", "a/c", "खाता", "खाते", "अकाउंट", "एकाउंट", "अकाउन्ट")}
OTP_WORDS = {fold(w) for w in ("otp", "ओटीपी")}
PAN_RE = re.compile(r"[a-z]{5}\d{4}[a-z]")
EMAIL_RE = re.compile(r"[^@\s]*@[^@\s]*")
# Transcripts often space an email out or spell it: "sunita @ example.com", "sunita at the rate example dot com".
SPACED_EMAIL_RE = re.compile(r"(?<![\w.+-])([\w.+-]+) ?(?:@|at the rate) ?([\w-]+)((?: ?(?:\.|dot) ?(?:com|in|co|org|net|edu|gov|io))+)(?![\w])",
                             re.IGNORECASE)
PINCODE_WORDS = {fold(w) for w in ("कोड", "code", "pincode", "पिनकोड")}
PAN_DIGITS = {w: str(n) for n, words in enumerate(HINDI_0_99[:10]) for w in words.split("/")}
PAN_DIGITS.update({w: str(n) for n, w in enumerate(ENGLISH_UNITS[:10])})
LETTER_NAMES = {hindi: "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i] for i, names in enumerate(
    "ए बी सी डी ई एफ/एफ़ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी डब्ल्यू एक्स वाई ज़ेड/जेड/ज़ैड".split()) for hindi in names.split("/")}
_LETTER = r"(?:[A-Z]|" + "|".join(sorted(LETTER_NAMES, key=len, reverse=True)) + r")"
_DIGIT = r"(?:\d|" + "|".join(PAN_DIGITS) + r")"
SPACED_PAN_RE = re.compile(r"(?<!\S)(?:[A-Z]{5}|[A-Z]{3}[ -]?[A-Z]{2}|" + _LETTER + r"(?:[ ,-]+" + _LETTER + r"){4})[ ,-]*" + _DIGIT +
                           r"(?:[ ,-]*" + _DIGIT + r"){3}[ ,-]*" + _LETTER + r"(?=[\s।,.?!]|$)")
NAMED_PAN_RE = re.compile(r"((?:\bpan\b|पैन)\D{0,25}?)\b([A-Z]{5}[ -]?\d{4}[ -]?[A-Z])\b", re.I)
NOT_PAN_RE = re.compile(r"(?:BLOCK|CLASS|FLOOR|PHASE|TOWER|HOUSE|ROUTE|GRADE|MODEL|MARCH|APRIL|INDIA|DELHI|TRAIN|ORDER)\b")


def one_word_email(said: str) -> str:
    said = re.sub(r"\s+" + DOT + r"\s+", ".", said, flags=re.I)
    said = re.sub(r"\s+" + LINE + r"\s+", "_", said, flags=re.I)
    said = re.sub(r"(?:^|\s+)(?:" + AT_RATE + r"|at|एट|ऐट)\s+", "@", said, flags=re.I)
    said = re.sub(r"\s+", "", said)
    return said if "@" in said else said + "@"


def join_emails(text: str, asked: str = "") -> str:
    """Write a spaced-out or spoken email as one word, so it is found like any other email."""
    for start, end in reversed(spoken_emails(text, asked)):
        text = text[:start] + one_word_email(text[start:end]) + text[end:]
    text = SPACED_EMAIL_RE.sub(lambda m: f"{m[1]}@{m[2]}" + re.sub(r" ?(?:\.|dot) ?", ".", m[3], flags=re.I), text)
    if "@" not in text:
        for start, end in reversed(half_emails(text, asked)):
            text = text[:start] + one_word_email(text[start:end]) + text[end:]
    return text


def join_pan(text: str) -> str:
    """'ABCDE 1234 F' and 'ए बी सी डी ई एक दो तीन चार एफ' -> 'ABCDE1234F'."""
    def join(m) -> str:
        if NOT_PAN_RE.match(m[0]):  # 'BLOCK 1234 A' is an address
            return m[0]
        return "".join(LETTER_NAMES.get(p) or PAN_DIGITS.get(p) or p for p in re.split(r"[ ,-]+", m[0]))
    text = NAMED_PAN_RE.sub(lambda m: m[1] + re.sub(r"[ -]", "", m[2]), text)
    return SPACED_PAN_RE.sub(join, text)


def said_digits(word: str) -> str:
    """'सात' -> '7', 'सैंतालीस' -> '47', '4719' -> '4719', and '' for any other word."""
    word = word.translate(DEVANAGARI_DIGITS)
    return word if word.isdigit() else str(NUMBER_WORDS.get(fold(word), ""))


# --- how people say an email, a PAN or a code ---

# An email read out: "anita dot sharma at the rate example dot com", "राकेश डॉट वर्मा एट द रेट एग्ज़ाम्पल डॉट कॉम".
# Every repeat below is limited, and a word never contains the signs that join words, so odd text can't slow the search down.
WORD = r"[^\s@।,.?!;:()\[\]\"'’|/_-]+"
DOT = r"(?:dot|डॉट|डाट|डौट|डोट)"
LINE = r"(?:underscore|अंडरस्कोर|hyphen|हाइफ़न|हाइफन|dash|डैश)"
JOIN = r"(?:[._-]{1,3}|\s{1,3}(?:" + DOT + "|" + LINE + r")\s{1,3})"
AT_RATE = r"(?:(?:at|एट|ऐट|अट)\s{1,3}(?:(?:the|द|दि|दी|डी)\s{1,3})?(?:rate|रेट))"
MAILBOX = r"(?:gmail|yahoo|hotmail|outlook|rediffmail|जीमेल|जी\s?मेल|याहू|हॉटमेल|आउटलुक|रेडिफमेल|रेडिफ़मेल)"
AT_SITE_RE = re.compile(r"\s{1,3}(?:(?:the|द|दि|दी|डी)\s|rate|रेट|" + MAILBOX + "|" + WORD + r"\s{1,3}" + DOT + r"\s)", re.I)  # "एट" is "at" before these
EMAIL_SHAPE_RE = re.compile(r"(?<![^\s(\"'])(?P<local>" + WORD + "(?:" + JOIN + WORD + r"){0,8})(?:\s{1,3}(?P<rate>" + AT_RATE + r")\s{1,3}|\s{0,3}(?P<sign>@)\s{0,3}"
                            r"|\s{1,3}(?:at|एट|ऐट)\s{1,3})(?P<site>(?:" + MAILBOX + "|" + WORD + ")(?:" + JOIN + WORD + r"){0,6})(?=[\s।,.?!;:)\"']|$)", re.I)
# Half an email, when the turn before asked for one: "anita dot sharma", then "at the rate example dot com".
HALF_EMAIL_RE = re.compile(r"(?<!\S)(?:(?:" + AT_RATE + r"|at|एट|ऐट|" + WORD + r")\s{1,3})?" + MAILBOX + "(?:" + JOIN + WORD + r"){0,6}(?!\w)"
                           r"|(?<!\S)" + WORD + r"(?:(?:_|\.(?=[A-Za-z]{2})|\s{1,3}(?:" + DOT + r"|underscore|अंडरस्कोर)\s{1,3})" + WORD + "){1,8}", re.I)
EMAIL_CUE_RE = re.compile(r"(?:e-?mail|ईमेल|ई-मेल|मेल आईडी|mail id)(?:\s(?:id|address|आईडी|आइडी|एड्रेस))?(?:\s(?:is|है))?[\s:,]{1,3}(?!(?:is|है|id|address|आईडी)\s)"
                          r"((?:" + WORD + r"\s{1,3}){1,4})$", re.I)
SITE_ENDS = {"com", "in", "co", "org", "net", "edu", "gov", "io", "info", "biz"}
# "Pay me at ...", "The rate is at ...": the word before "at" is not half of an address.
NOT_LOCAL = set("in me us it them him her you i we is am are was were be been now here there today tomorrow back online home office loan rate rates interest "
                "available buy bought order ordered live lives living stay staying work working look arrive reach reached call visit shop "
                "shopping meet meeting due open opens closes start starts login account booked price fixed flat house branch store stopped"
                .split())


# English digits that Prisma wrote in Hindi script: "फोर सेवन वन नाइन"
LOAN_DIGITS = {"जीरो": "शून्य", "वन": "एक", "टू": "दो", "थ्री": "तीन", "थ्रि": "तीन", "फोर": "चार", "फाइव": "पाँच", "फाईव": "पाँच", "सिक्स": "छह",
               "सेवन": "सात", "सेवेन": "सात", "एट": "आठ", "ऐट": "आठ", "नाइन": "नौ", "नाईन": "नौ"}
LOAN_REPEATS = {"डबल": 2, "ट्रिपल": 3, "double": 2, "triple": 3}


def loan_digit(word: str) -> str:
    """'फ़ोर' and 'फोर' -> 'चार', and '' for any other word."""
    return LOAN_DIGITS.get(word.replace("\u095b", "ज").replace("\u095e", "फ").replace("\u093c", ""), "")


def loan_digits(text: str, asked: str = "", least: int = 4) -> str:
    """'फोर सेवन वन नाइन' -> 'चार सात एक नौ', so the rules for Hindi digits find it.

    Only in a run of 4 digits or more (3 after a question, 2 if the answer is nothing else), because एट also means 'at'."""
    words = list(re.finditer(r"[^\s,।.?!-]+", text))
    if asked and asked_kinds(asked)[0]:
        least = 2 if all(loan_digit(w[0]) or said_digits(w[0].lower()) or w[0] in LOAN_REPEATS for w in words) else 3
    out, pos, i = [], 0, 0
    while i < len(words):
        j, count, sure, times = i, 0, False, 1
        while j < len(words) and (j == i or re.fullmatch(r"[\s,-]{1,3}", text[words[j - 1].end():words[j].start()])):
            word = words[j][0]
            digits = said_digits(word.lower())
            if word in LOAN_REPEATS:
                times = LOAN_REPEATS[word]
            elif loan_digit(word) and not (word in ("एट", "ऐट") and AT_SITE_RE.match(text, words[j].end())):
                count, times, sure = count + times, 1, sure or word not in ("एट", "ऐट")
            elif digits:
                count, times = count + len(digits) * times, 1
            else:
                break
            j += 1
        if sure and count >= least:
            for w in words[i:j]:
                if loan_digit(w[0]):
                    out += [text[pos:w.start()], loan_digit(w[0])]
                    pos = w.end()
        i = max(j, i + 1)
    return "".join(out) + text[pos:]


# Words that come before an email but are not part of it: "जी लिखिए राहुल सिंह एट एग्ज़ाम्पल डॉट कॉम"
NOT_IN_EMAIL = set("to on is at it its it's the a my your his id mail email e-mail address write contact send sent mailed and or for from please sure yes yeah ok okay "
                   "so hello hi sir madam इस को का की के पर से है हैं मेरा मेरी आपका आपकी उनका उनकी ईमेल ई-मेल मेल आईडी आइडी एड्रेस और या तो लिखिए लिखो भेजिए भेज भेजो दीजिए मुझे मैं "
                   "जी हाँ हां ओके ठीक अच्छा सर मैडम नोट कीजिए ये यह वो वह हैलो नमस्ते".split())


def email_start(text: str, start: int, asked: str) -> int:
    """Where a spoken email really begins: 'rahul dot singh 92 at example dot com' begins at rahul, not at 92."""
    def is_digits(word: str) -> bool:
        return bool(word.isdigit() or said_digits(word.lower()) or loan_digit(word))
    for _ in range(12):  # back over digits, and over a word with "dot" or "underscore" after it
        before = text[max(0, start - 100):start]
        first = re.match(WORD, text[start:])
        back = re.search(r"(?<!\S)" + WORD + r"\s{1,3}(?:" + DOT + "|" + LINE + r")\s{1,3}$", before, re.I)
        if not back and first and is_digits(first[0]):
            back = re.search(r"(?<!\S)" + WORD + r"(?:[._-]" + WORD + r"){0,4},?\s{1,3}$", before)
            if back and back[0].strip(" ,").lower() in NOT_IN_EMAIL | NOT_LOCAL:
                back = None
        if not back:
            break
        start -= len(back[0])
    cue = EMAIL_CUE_RE.search(text[max(0, start - 120):start])  # "my email is anita sharma at example dot com": the whole of it
    if cue:
        return start - len(cue[1])
    # "राहुल सिंह एट एग्ज़ाम्पल डॉट कॉम": the words before it too, if an email was asked for or they are all the turn says
    clause = re.split(r"[।,.?!;:]", text[max(0, start - 200):start])[-1]
    said = list(re.finditer(r"\S+", clause))
    words = [w[0].lower() for w in said]
    take = 0
    while take < min(6, len(words)) and words[-take - 1] not in NOT_IN_EMAIL | NOT_LOCAL:
        take += 1
    if take and ("EMAIL" in asked_kinds(asked)[0] or take == len(words) == 1):
        start -= len(clause) - said[-take].start()
    return start


def spoken_emails(text: str, asked: str = "") -> list[tuple[int, int]]:
    """(start, end) of every email in the text, however it was written down."""
    found, pos = [], 0
    while m := EMAIL_SHAPE_RE.search(text, pos):
        local, site = m["local"], m["site"].lower()
        ends = re.split(r"\s+" + DOT + r"\s+|\.", site)[1:]  # what follows each dot: "com", or "5" in "8.5 percent"
        real = bool(ends) and all(len(e) > 1 and not re.search(r"\d", e) and not said_digits(e) for e in ends)
        mailbox = re.match(MAILBOX, site)
        cue = EMAIL_CUE_RE.search(text[max(0, m.start() - 120):m.start()] + local + " ")
        if m["rate"] or m["sign"]:
            good = real or mailbox
        elif local.split()[-1].lower() in NOT_LOCAL and not cue or not real:
            good = False
        elif mailbox or re.search(r"\s" + DOT + r"\s", site):
            good = True
        else:  # "at amazon.in" is a website, "anita.sharma at example.com" an email
            good = ends[-1] in SITE_ENDS and (cue or re.search(r"[\d._-]", local) or m[0].strip() == text.strip(" ।.,?!"))
        if not good:
            pos = m.start("site")
            continue
        tight = m["sign"] and text[m.start("sign") - 1] != " "  # "sure anita@example.com": "sure" is not part of it
        found.append((m.start() if tight else email_start(text, m.start(), asked), m.end()))
        pos = m.end()
    return found


def half_emails(text: str, asked: str) -> list[tuple[int, int]]:
    """(start, end) of the parts of an email said over two turns, if the turn before asked for one."""
    found = []
    for m in HALF_EMAIL_RE.finditer(text) if "EMAIL" in asked_kinds(asked)[0] else ():
        start = max(email_start(text, m.start(), asked), found[-1][1] if found else 0)
        end = m.end()
        while (more := re.match(r"\s{1,3}(" + WORD + ")", text[end:end + 40])) and (more[1].isdigit() or said_digits(more[1].lower()) or loan_digit(more[1])):
            end += more.end()  # "rahul dot singh 92"
        found.append((start, end))
    return found


# --- which turn asked: "4719" on its own is an OTP only because the agent said "OTP बताइए" ---

ASK_WORDS = [(kind, re.compile(words, re.I)) for kind, words in (
    ("PINCODE", r"\bpin ?code|पिन ?कोड"),
    ("OTP", r"\botp\b|\bo\.? ?t\.? ?p\b|ओ ?टी ?पी|पासकोड|passcode|verification code|वेरिफिकेशन कोड|\bpin\b(?! ?code)|(?<!\S)पिन(?!\S)(?! ?कोड)|\bcvv\b|सीवीवी"),
    ("AADHAAR", r"aadh?aa?r|आधार"),
    ("PAN", r"\bpan\b|(?<!\S)पैन(?!\S)"),
    ("EMAIL", r"e-?mail|ईमेल|ई-मेल|मेल आईडी|mail id"),
    ("ACCOUNT", r"\baccount|a/c|अकाउंट|अकाउण्ट|अकाउन्ट|एकाउंट|खाता|खाते|\bloan\b|लोन"),
    ("CARD", r"\bcard\b|कार्ड"),
    ("PHONE", r"mobile|phone|मोबाइल|फ़ोन|फोन|व्हाट्सएप|whatsapp"))]
# A request, not just a mention. "मैंने OTP बता दिया" is a mention.
REQUEST_RE = re.compile(r"\btell\b|\bshare|\bgive\b|confirm|provide|\bwhat\b|have your|\bhave the\b|\bneed\b|\benter\b|\bread\b|\bsay\b|please|verify|repeat|\bsend me\b|"
                        r"बता(?! ?(?:दिया|चुक|रह))|बोलिए|कहिए|दीजिए|दीजिये|दे दो|दे दें|दे सकत|भेजिए|डालिए|लिखवा|पढ़|चाहिए|क्या है|क्या हैं|क्या था|कृपया|प्लीज", re.I)
SENT_RE = re.compile(r"\bsent\b|received|\bgot\b|\bcome\b|\bget\b|भेजा|भेजी|आया|आई होगी|मिला|गया होगा", re.I)  # "मैंने OTP भेजा है" waits for an answer
WARNING_RE = re.compile(r"never|don.?t|do not|not (?:to )?(?:share|tell|give|ask)|no ?one|any ?one|anybody|(?<!\S)मत(?!\S)|किसी (?:को|से|के)|किसी और|"
                        r"नहीं (?:माँग|मांग|पूछ|बता|दे)|(?<!\S)(?:न|ना) (?:बता|दे|दी|कर)", re.I)
# Then the answer is a count, a date, a name or money, which should stay readable.
OTHER_QUESTION_RE = re.compile(r"कितन|(?<!\S)कब(?!\S)|तारीख|जन्म|रकम|राशि|किस्त|how (?:many|much|long|old)|\bwhen\b|\bdate\b|birth|amount|salary|instal|"
                               r"help|मदद|सहायता|your (?:full |good )?name|आपका (?:पूरा |शुभ )?नाम|address|आपका पता|बजट|budget|\bbill\b", re.I)
CLOSED_RE = re.compile(r"thank|धन्यवाद|शुक्रिया|verified|\bdone\b|वेरिफ\S* हो|हो (?:गया|चुका)", re.I)
LAST_FOUR_RE = re.compile(r"last|ending|आखिरी|आख़िरी|अंतिम", re.I)  # "कार्ड के आखिरी चार अंक", not the whole card number
FULL_ANSWER = {"OTP": 4, "CARD": 4, "PINCODE": 6, "ACCOUNT": 8, "PHONE": 10, "AADHAAR": 12}  # digits
FILLERS = set("जी हाँ हां है हैं और फिर उसके बाद ओके ठीक अच्छा सर मैडम मेरा मेरी ये यह वो वह जो वही नंबर नम्बर नोट कीजिए लिखिए लीजिए सही आया आई मिला मिल गया "
              "लिखा ओटीपी कोड कार्ड अकाउंट खाता मोबाइल फ़ोन फोन पिन आखिरी आख़िरी अंक "
              "yes yeah ok okay and then it's its it is the my number sir madam please so ji haan hai right correct otp code card account phone mobile pin last digits".split())
# A number close to one of these is money, a count, a time, an address or a reference, not a code.
PLAIN_BEFORE = re.compile(r"(?:₹|rs|rupees|रु|रुपये|रुपए|बैलेंस|balance|बकाया|due|किस्त|emi|ईएमआई|reference|रेफरेंस|रेफ़रेंस|ticket|टिकट|complaint|शिकायत|order|ऑर्डर|"
                          r"invoice|amount|रकम|राशि|limit|लिमिट|in|since|by|सन|साल|bill|बिल|paid|pay|payment|पेमेंट|भुगतान|transferred|recharge|रिचार्ज|plan|प्लान|"
                          r"price|cost|कीमत|charges?|चार्ज|fee|fees|फीस|फ़ीस|flat|house|room|gate|shop|flight|train|मकान|फ्लैट|दुकान|रूम|कमरा|"
                          r"january|february|march|april|may|june|july|august|september|october|november|december|"
                          r"जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर)", re.I)
PLAIN_AFTER = re.compile(r"(?:₹|/-|%|:|रुप|रूप|रु$|টাকা|ரூபா|రూపా|ರೂಪಾ|രൂപ|રૂપિ|ਰੁਪ|rupee|rs$|सौ$|हज़ार|हजार|लाख|करोड़|hundred|thousand|lakh|crore|percent|प्रतिशत|परसेंट|"
                         r"बजे|मिनट|minute|घंट|hour|दिन|days?$|हफ्त|हफ़्त|week|महीन|month|साल|year|तारीख|लोग|people|बार$|times?$|वाल|का$|की$|के$|में$|तक$|से$|am$|pm$|"
                         r"जन|फर|फ़र|मार्च|अप्रै|मई$|जून$|जुल|अग|सित|अक्टू|नव|दिस|jan|feb|mar|apr|may$|jun|jul|aug|sep|oct|nov|dec)", re.I)


def bare(word: str) -> str:
    return word.strip("।,.?!;:()\"'-").lower()


def asked_kinds(said: str) -> tuple[list[str], bool]:
    """(what a turn asks for, whether it really asks). A mention of an OTP counts too, but only as a weak ask (False).

    "OTP किसी को मत बताइए" is a warning, and "OTP भेजा है। कितनी किस्तें चाहिए?" ends with another question: neither asks."""
    kinds, strong = [], False
    for sentence, end in re.findall(r"([^।?!.]+(?:\.(?=\S)[^।?!.]*)*)([।?!.]*)", said):
        found, last = [], 0
        for kind, words in ASK_WORDS:
            spots = list(words.finditer(sentence))
            if spots:
                found.append(kind)
                last = max(last, spots[-1].end())
        if found:
            short = len(sentence.split()) <= 5  # "account number?", "और खाता?"

            def requests(part: str) -> bool:
                return bool(REQUEST_RE.search(part) or short and ("?" in end or re.search(r"number|नंबर|नम्बर", part, re.I)))
            if not WARNING_RE.search(sentence):
                asks = requests(sentence) or "OTP" in found and bool(SENT_RE.search(sentence))
                if asks or "OTP" in found and not CLOSED_RE.search(sentence):
                    kinds, strong = found, asks
            else:  # "OTP मुझे बताइए, और किसी को मत बताइए": one part asks
                parts = re.split(r",| but | and |लेकिन|(?<!\S)और(?!\S)", sentence)
                if any(any(words.search(p) for _, words in ASK_WORDS) and REQUEST_RE.search(p) and not WARNING_RE.search(p) for p in parts):
                    kinds, strong = found, True
        if OTHER_QUESTION_RE.search(sentence, last):
            kinds, strong = [], False
    return kinds, strong


def last_ask(earlier: list[str]) -> str:
    """The turn that the next one may be answering. If nothing is still being asked, simply the turn before.

    Looks back past short turns ("एक मिनट", "जी") and digits already given. An ask is over once it was answered in
    full and the talk went on, so a bill said later is not taken for an OTP."""
    digits, talk_since, heard = 0, False, set()
    for n, said in enumerate(reversed(earlier[-8:])):
        kinds, strong = asked_kinds(said)
        if kinds and (strong or n == 0):
            whole_card = kinds == ["CARD"] and not LAST_FOUR_RE.search(said)  # often read out in four pieces
            over = talk_since and digits >= (16 if whole_card else min(FULL_ANSWER.get(k, 99) for k in kinds))
            return earlier[-1] if over else said
        words = loan_digits(said, least=2).split()
        number = "".join(said_digits(bare(w)) for w in words)
        given = len(number)
        if OTHER_QUESTION_RE.search(said) or CLOSED_RE.search(said) or len(words) > 12 and given < len(words) / 2 \
                or re.search(DOT + r"\s+(?:com|in|कॉम|इन)(?!\w)", said):
            break  # the talk has moved on
        if given >= 2:
            digits += given if number not in heard else 0  # the agent often says each piece back
            heard.add(number)
        elif not digits:
            talk_since = True
    return earlier[-1] if earlier else ""


def answer_kind(words: list[str], start: int, end: int, digits: str, asked: str) -> str:
    """What the number in words[start:end] is, if the turn answers 'asked'. "" for money, dates, counts and ordinary talk."""
    kinds, strong = asked_kinds(asked)
    kinds = [k for k in kinds if k in FULL_ANSWER]
    if not kinds or not 2 <= len(digits) <= 19:
        return ""
    rest = [bare(w) for w in words[:start] + words[end:]]
    others = sum(bool(w) and w not in FILLERS and not said_digits(w) for w in rest)
    if others and (not strong or others > 3 or len(digits) < 4) or len(digits) < 4 and not strong:
        return ""
    if any(PLAIN_BEFORE.fullmatch(bare(w)) for w in words[max(0, start - 3):start]):
        return ""
    if end < len(words) and PLAIN_AFTER.match(words[end].lower().strip("।,.?!")):
        return ""
    said = " ".join(words[start:end])
    if re.search(r"₹|\d[:.%]\d|\d,\d{2,3}(?!\d)|/-", said) or others and len(digits) < 7 and digits.endswith("000"):
        return ""
    if re.fullmatch(r"[0-3]?\d[-/.][01]?\d[-/.](?:(?:19|20)\d\d|\d\d)|(?:19|20)\d\d[-/][01]?\d[-/][0-3]?\d", said.strip("।,.?!;:()\"'")):
        return ""
    return "OTP" if "OTP" in kinds and len(digits) <= 8 else next((k for k in kinds if k != "OTP"), "OTP")


FILLERS |= set(REPEAT)


NAME_END_RE = re.compile(r"(?:[-–]?(?:bhai|ben|behen|bhen|kumari|kumar|jee|ji|भाई|बेन|कुमार|जी))?(?:['’]s)?$", re.I)  # Rameshbhai, Kulkarni-ji


def name_pieces(word: str, names: set[str]) -> str:
    """'Mr.Kulkarni' -> 'Mr.[NAME]', 'Rameshbhai' -> '[NAME]bhai', "Rohan's" -> "[NAME]'s". Other words come back unchanged."""
    def shown(piece: str) -> str | None:
        end = NAME_END_RE.search(piece)
        for name, rest in ((piece, ""), (piece[:end.start()], end[0]) if end else (piece, "")):  # Balaji is a whole name
            if fold(name) in names:
                return "[NAME]" + rest
        return None
    core = word.strip(PUNCT)  # first the whole word, so a name like D'Souza or Anne-Marie stays in one piece
    if core and shown(core):
        return word.replace(core, shown(core), 1)
    return "".join(shown(piece) or piece for piece in re.split(r"([/,.\-–—'’()\"])", word))


def near(words: list[str], index: int, vocabulary: set[str], span: int = 8) -> bool:
    return any(fold(w.strip(PUNCT)) in vocabulary for w in words[max(0, index - span):index])


PIN_WORDS = {fold(w) for w in ("pin", "mpin", "m-pin", "पिन", "एमपिन")}
CVV_WORDS = {fold(w) for w in ("cvv", "cvv2", "cvc", "सीवीवी")}
# May stand between a number and what it is: "4829 is my UPI PIN", "4719 मेरा ओटीपी है"
SECRET_FILLERS = {fold(w) for w in ("is", "was", "my", "the", "your", "upi", "atm", "card", "debit", "मेरा", "मेरी", "आपका", "यह", "ये", "वो", "ही", "तो", "यूपीआई", "एटीएम", "कार्ड", "का", "की")}


def is_secret(digits: str, words: list[str], index: int) -> bool:
    """A PIN of 4 to 6 digits or a CVV of 3 or 4, named in the same sentence before the number or right after it."""
    def fits(at: int) -> bool:
        key, following = fold(words[at].strip(PUNCT)), fold(words[at + 1].strip(PUNCT)) if at + 1 < len(words) else ""
        return (key in CVV_WORDS and len(digits) in (3, 4) or key in PIN_WORDS and following not in ("code", "कोड") and 4 <= len(digits) <= 6
                or key in OTP_WORDS and 4 <= len(digits) <= 8)
    after = words[index + 1].strip(PUNCT) if index + 1 < len(words) else ""
    if digits.endswith("000") and after not in ("", "है", "था", "hai", "is", "was") or re.fullmatch(r"(?:19|20)\d\d", digits) and after in ("में", "से", "in"):
        return False  # "PIN से 5000 निकाले", "PIN 2019 में बदला"
    for at in range(index - 1, max(-1, index - 9), -1):
        if set(words[at][-1:]) & SENTENCE_END:
            break
        if fits(at):
            return True
    for at in range(index + 1, min(len(words), index + 6)):
        if set(words[at - 1][-1:]) & SENTENCE_END:
            break
        if fits(at):
            return True
        if fold(words[at].strip(PUNCT)) not in SECRET_FILLERS:
            break
    return False


def mask_kind(digits: str, words: list[str], index: int, asked: str = "") -> str | None:
    """Which kind of personal number this is, or None for a number that can stay.

    asked is the turn before, or the one that asked, so after "OTP बताइए" a bare "4821" is still an OTP."""
    kind = answer_kind(words, index, index + 1, digits, asked)
    after = words[index + 1] if index + 1 < len(words) else ""
    year = re.fullmatch(r"(?:19|20)\d\d", digits) and after in ("में", "से", "साल", "के")
    otp_said = near(words, index, OTP_WORDS, 6)
    secret = is_secret(digits, words, index)
    if not digits.endswith("000") and not year:
        before = asked.split()[-12:]
        words, index = before + words, index + len(before)
    if len(digits) == 6 and near(words, index, PINCODE_WORDS, 3):
        return "PINCODE"
    if secret or (kind == "OTP" or otp_said) and len(digits) <= 8 and (kind or len(digits) >= 4):
        return "OTP"
    if len(digits) >= 9 and near(words, index, ACCOUNT_WORDS):
        return "ACCOUNT"
    if len(digits) == 12:  # not said after "account", so most likely an Aadhaar number
        return "AADHAAR"
    if len(digits) in (15, 16):
        return "CARD"
    if len(digits) == 10 and digits[0] in "6789":
        return "PHONE"
    if len(digits) >= 6 or kind:  # some other long number: mask it rather than guess. Or "98765" after "मोबाइल नंबर बताइए"
        return "NUMBER"
    return None


CARD_WORDS = {fold(w) for w in ("card", "कार्ड")}
AADHAAR_WORDS = {fold(w) for w in ("aadhaar", "aadhar", "adhaar", "adhar", "आधार")}
NUMBER_WORDS_BEFORE = CARD_WORDS | AADHAAR_WORDS | ACCOUNT_WORDS | {fold(w) for w in (
    "number", "नंबर", "नम्बर", "phone", "फोन", "फ़ोन", "mobile", "मोबाइल", "call", "कॉल", "whatsapp", "व्हाट्सएप")}
# After a number these show it is a count, a date or money: "[NUMBER]. 36 महीने", "10 तारीख"
COUNT_AFTER = re.compile(r"(?:₹|/-|%|रुप|रूप|rupee|rs$|हज़ार|हजार|लाख|करोड़|hundred|thousand|lakh|crore|percent|प्रतिशत|परसेंट|बजे|मिनट|minute|घंट|hour|"
                         r"दिन|days?$|हफ्त|हफ़्त|week|महीन|month|साल|year|तारीख|लोग|people|बार$|times?$|किस्त|emis?$|चेक|cheque|am$|pm$|"
                         r"जनवरी|फरवरी|फ़रवरी|मार्च|अप्रैल|मई$|जून$|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर|"
                         r"january|february|march$|april|may$|june|july|august|september|october|november|december)", re.I)
CALL_WORDS = {fold(w) for w in ("call", "कॉल", "phone", "फोन", "फ़ोन", "whatsapp", "व्हाट्सएप", "number", "नंबर")}
MONEY_LIST = re.compile(r"(?:किस्त|emis?$|amounts?$|bills?$|payments?$|cheques?$|चेक|रकम|instal)", re.I)
LIST_BEFORE = re.compile(r"(?:marks?|scores?|rates?|prices?|ages?|temperature|sugar|अंक|रेट|दाम|भाव|उम्र|शुगर)$", re.I)


def one_listed(pieces: list[str], words: list[str], start: int, rest: list[str], asked: bool) -> bool:
    """Whether numbers with only commas between them are one private number: 'call me on 98, 76, 54, 32, 10'.

    Commas also separate ordinary numbers, as in "4500, 6000, 3000", so this needs a word or a question that names the number."""
    digits, first, before = "".join(pieces), pieces[0], [bare(w) for w in words[max(0, start - 3):start]]
    if COUNT_AFTER.match(rest[0] if rest else "") or any(LIST_BEFORE.match(w) or PLAIN_BEFORE.fullmatch(w) or MONEY_LIST.match(w) for w in before):
        return False
    if all(p.endswith("00") for p in pieces) or all(re.fullmatch(r"(?:19|20)\d\d", p) for p in pieces) or first.endswith("000"):
        return False
    if len(digits) in (4, 6) and max(map(len, pieces)) <= 4 and near(words, start, OTP_WORDS | PIN_WORDS, 6):
        return True
    if any(len(p) == 10 and p[0] in "6789" or len(p) >= 12 for p in pieces) and not near(words, start, CARD_WORDS | AADHAAR_WORDS) \
            and not (asked and not rest and len(digits) > 12):  # "5010, 0234, 5678, 91" and nothing more, after "account number?"
        return False
    titled = near(words, start, NUMBER_WORDS_BEFORE - ACCOUNT_WORDS, 6)
    named = asked or titled or any(fold(w) in CALL_WORDS for w in rest[:3])
    if len(digits) == 10 and digits[0] in "6789" and (named or len(first) >= 7):
        return True
    if len(digits) == 12 and digits[0] in "23456789" or len(digits) == 16 and digits[0] in "23456" or len(digits) == 15 and digits[:2] in ("34", "37"):
        return named or len(first) >= 7
    if 9 <= len(digits) <= 19 and (asked and not rest or near(words, start, ACCOUNT_WORDS)) and (titled or asked or len(first) >= 7):
        return True
    return named and len(first) >= 6 and min(map(len, pieces)) >= 2 and not pieces[-1].endswith("00")


def one_number(pieces: list[str], words: list[str], start: int, after: str) -> bool:
    """Whether numbers with a full stop between them are one private number: 'card number 3782822463. 10005'."""
    digits, first, last = "".join(pieces), pieces[0], pieces[-1]
    if COUNT_AFTER.match(after) or any(LIST_BEFORE.match(bare(w)) for w in words[max(0, start - 3):start]):
        return False
    if len(digits) in (4, 6) and max(map(len, pieces)) <= 4 and (
            near(words, start, OTP_WORDS, 6) or not first.endswith("000") and near(words, start, PIN_WORDS, 6)
            or len(digits) == 6 and near(words, start, PINCODE_WORDS, 3)):
        return True
    named = near(words, start, NUMBER_WORDS_BEFORE)
    if first.endswith("000") and not named or all(p.endswith("00") for p in pieces) and (not named or last.endswith("000")):
        return False  # "60000. 50000" is two amounts
    card = len(digits) == 16 and digits[0] in "23456" or len(digits) == 15 and digits[:2] in ("34", "37")
    aadhaar = len(digits) == 12 and digits[0] in "23456789"
    if card and near(words, start, CARD_WORDS) or aadhaar and near(words, start, AADHAAR_WORDS):
        return True
    ends = after in ("", "है", "hai")
    sure = min(map(len, pieces)) >= 2 and (ends or not re.fullmatch(r"(?:19|20)\d\d", last))  # not "... 501002345678. 2019 में खोला"
    if sure and 9 <= len(digits) <= 19 and near(words, start, ACCOUNT_WORDS) and (
            len(first) < 9 or ends or not last.endswith("00")):  # not "... 501002345678. 2500 कटे"
        return True
    if any(len(p) == 10 and p[0] in "6789" or len(p) >= 12 for p in pieces):
        return False  # one of them is a whole number already
    if card or aadhaar or len(digits) == 10 and digits[0] in "6789":
        return True
    # A digit was missed, so the length fits nothing. The first part is masked, so the rest must be too.
    return sure and len(first) >= 6 and not last.endswith("00") and not any(PLAIN_BEFORE.fullmatch(bare(w)) for w in words[max(0, start - 3):start])


def join_stopped(words: list[str], numbers: list[dict], asked: str = "") -> tuple[list[str], list[dict]]:
    """Prisma writes a pause in a long number as a full stop or a comma: '98765432. 10'. Such parts become one number again."""
    asked_number = bool(asked_kinds(asked)[0])
    said = {n["index"]: "" if n["amount"] else n["digits"] for n in numbers}
    digits_at = [said[i] if i in said else d if len(d := said_digits(bare(w))) == 1 else "" for i, w in enumerate(words)]
    out, found, i = [], [], 0
    by_index = {n["index"]: n for n in numbers}
    while i < len(words):
        end = i
        while digits_at[i] and end + 1 < len(words) and digits_at[end + 1] and len("".join(digits_at[i:end + 2])) <= 19:
            end += 1
        while end > i:  # the longest run that is one number
            pieces, rest = digits_at[i:end + 1], [bare(w) for w in words[end + 1:end + 5]]
            if any(set(w[-1:]) & set(".।…") for w in words[i:end]):
                if one_number(pieces, words, i, rest[0] if rest else ""):
                    break
            elif any(set(w[-1:]) & set(",?") for w in words[i:end]) and one_listed(pieces, words, i, rest, asked_number):
                break
            end -= 1
        if end > i:
            digits = "".join(digits_at[i:end + 1])
            found.append({"index": len(out), "digits": digits, "amount": False})
            out.append(digits + words[end][len(words[end].rstrip(PUNCT)):])
        else:
            if i in by_index:
                found.append({**by_index[i], "index": len(out)})
            out.append(words[i])
        i = end + 1
    return out, found


# --- identity codes and passwords: "IFSC SBIN0001234", "पासपोर्ट नंबर एम एक दो तीन ...", "my password is Ramesh@123" ---

_STATES = "AN|AP|AR|AS|BH|BR|CG|CH|DD|DL|DN|GA|GJ|HP|HR|JH|JK|KA|KL|LA|LD|MH|ML|MN|MP|MZ|NL|OD|OR|PB|PY|RJ|SK|TN|TR|TS|UK|UP|WB"
_ID_SHAPES = [  # recognisable with no word around them
    ("IFSC", re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")),
    ("LICENCE", re.compile(rf"\b(?:{_STATES})[ -]?\d{{2}}[ -]?(?:19|20)\d{{2}}[ -]?\d{{7}}\b")),
    ("VEHICLE", re.compile(rf"\b(?:{_STATES})[ -]?\d{{1,2}}[ -]?[A-Z]{{1,3}}[ -]?\d{{4}}\b")),
]
_ID_LABELS = [  # (kind, what the code looks like, the words that name it)
    ("IFSC", re.compile(r"[A-Z]{4}[0O][A-Z0-9]{6}|[A-Z]{0,4}\d{5,7}"), r"\bifsc\b|आई ?एफ ?एस ?सी"),
    ("PASSPORT", re.compile(r"[A-Z]?\d{6,8}"), r"\bpassport\b|पासपोर्ट"),
    ("VOTER_ID", re.compile(r"[A-Z]{2,3}\d{6,8}"), r"\bvoter\b|\bepic\b|वोटर|मतदाता"),
    ("LICENCE", re.compile(rf"(?:{_STATES})\d{{9,15}}"), r"\blicen[cs]e\b|लाइसेंस"),
    ("VEHICLE", re.compile(rf"(?:{_STATES})\d{{1,2}}[A-Z]{{0,3}}\d{{3,4}}"), r"\b(?:vehicle|car|bike|scooter)\b|गाड़ी|गाड़ी|बाइक|वाहन|स्कूटर"),
]
_ID_FILLERS = set("code number no id card is my the its it's it this and कोड नंबर नम्बर आईडी आइडी कार्ड है हैं मेरा मेरी मेरे का की ये यह".split())
_PASSWORD = re.compile(r"(?:\bpassword\b|पासवर्ड)", re.I)
_PASSWORD_SAID = re.compile(r"\s*(?:is\b|है(?!\S)|:)\s*(?:है(?!\S)|:)?\s*", re.I)
_NOT_A_PASSWORD = set("""not wrong incorrect right correct same weak strong expired locked blocked working reset sent required needed invalid old new
    being getting given asked asking showing coming your my the a an to in on at least minimum maximum too very only also still already never always
    गलत ग़लत सही नहीं क्या भूल बदल बदलना वही पुराना नया कैसे कब कम""".split())


def _id_part(word: str) -> str | None:
    """The characters one word of a code stands for: 'एम' -> 'M', 'सात' -> '7', 'AB1234' -> itself. None for any other word."""
    core = word.strip("।,.?!;:()\"'")
    if core in LETTER_NAMES:
        return LETTER_NAMES[core]
    if said_digits(core.lower()):
        return said_digits(core.lower())
    if re.search(r"[^-][-/][^-]", core) and not re.fullmatch(r"[A-Za-z0-9/-]+", core):  # "M-एक"
        parts = [_id_part(p) for p in re.split(r"[-/]", core) if p]
        return None if None in parts else "".join(parts)
    if re.fullmatch(r"[A-Z]{1,5}|(?=[A-Za-z/-]*\d)[A-Za-z0-9/-]{2,17}", core):
        return re.sub(r"[/-]", "", core)
    return None


def private_ids(text: str) -> list[tuple[str, int, int]]:
    """(kind, start, end) of IFSC, passport, voter ID, licence and vehicle numbers, and of passwords."""
    found = [(kind, m.start(), m.end()) for kind, shape in _ID_SHAPES for m in shape.finditer(text)]
    words = [(m.group(), m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    for kind, looks, label in _ID_LABELS:
        for m in re.finditer(label, text, re.I):
            i = next((n for n, w in enumerate(words) if w[1] >= m.end()), len(words))
            skipped = 0
            while i < len(words) and skipped < 5 and (words[i][0].strip("।,.?!;:").lower() in _ID_FILLERS or not words[i][0].strip("।,.?!;:-")):
                i, skipped = i + 1, skipped + 1
            code, end, best = "", i, None
            while end < len(words) and (part := _id_part(words[end][0])) is not None and len(code + part) <= 17:
                code, end = code + part, end + 1
                if looks.fullmatch(code.upper()):
                    best = end
                if words[end - 1][0][-1] in "।?!":
                    break
            if best:
                last = words[best - 1][0]
                found.append((kind, words[i][1], words[best - 1][1] + len(last.rstrip("।,.?!;:()\"'"))))
    for m in _PASSWORD.finditer(text):
        said = _PASSWORD_SAID.match(text, m.end())
        if not said and not text[m.end():m.end() + 1].isspace():  # "password.", "passwords"
            continue
        start = said.end() if said else m.end() + len(text[m.end():]) - len(text[m.end():].lstrip())
        parts = [(w.group(), w.start(), w.end()) for w in re.finditer(r"\S+", text[start:start + 120])]
        end = 0
        for word, _, stop in parts[:10 if said else 1]:
            core = word.strip("।,.?!;:\"'").lower()
            if core in ("है", "हैं", "and", "और", "but", "लेकिन", "पर", "for", "please", "प्लीज़") or not end and core in _NOT_A_PASSWORD:
                break
            end = stop
            if word[-1] in "।,?!." and len(word) > 1:
                break
        value = text[start:start + end].rstrip("।,?!.")
        joined = "".join(said_digits(w.strip(",.").lower()) or w for w in value.split())
        digits, letters = sum(c.isdigit() for c in joined), re.search(r"[^\W\d_]", joined)
        strong = re.search(r"\S[@#$*_&!]\S?|\bat the rate\b|एट द रेट|\bhash\b|हैश|underscore|अंडरस्कोर", value, re.I)
        mixed = any(re.search(r"\d", w) and re.search(r"[^\W\d_]", w) for w in value.split())
        if value and (strong or mixed or said and digits >= 3 and (letters or len(value.split()) <= 8)):
            found.append(("PASSWORD", start, start + len(value)))
    found.sort(key=lambda f: (f[1], -f[2]))
    out = []
    for kind, a, b in found:
        if out and a < out[-1][2]:
            if b > out[-1][2]:  # two rules met: hide both
                out[-1] = (out[-1][0], out[-1][1], b)
            continue
        out.append((kind, a, b))
    return out


DOTTED_PHONE_RE = re.compile(r"(?<![\d.])([6-9]\d{2,4})\.(\d{3})\.?(\d{2,4})(?![\d.]*\d)(?<=\d\d)")  # "9876.543.210"
# "loan account number LN00452187": without its letters it is masked like any long number
LOAN_CODE_RE = re.compile(r"((?:\b(?:account|loan)\b|खाता|खाते|अकाउंट|लोन)(?:\s+(?:account|number|no\.?|id|is|अकाउंट|खाता|नंबर|संख्या|आईडी|है)){0,4}\s+)[A-Z]{1,5}-?(\d{6,})\b", re.I)
# "ramesh at the rate okaxis": a UPI ID said aloud becomes ramesh@okaxis, and is masked like an email
UPI_SAID_RE = re.compile(r"(?<!\S)(" + WORD + r")\s+(at the rate|at|एट द रेट|ऐट द रेट|एट दी रेट|एट|ऐट)\s+"
                         r"((?:ok ?(?:axis|sbi|icici|hdfc ?bank)|ybl|ibl|axl|paytm|upi|ओके ?एक्सिस|ओके ?एसबीआई|पेटीएम|वाईबीएल))(?!\w)", re.I)


def process_turn(text: str, names: set[str], asked: str = "") -> dict:
    """Digits for numbers, then amounts, account numbers and masking. Nothing leaves your computer."""
    text = re.sub(r"(?<!\S)सी[. ]?वी[. ]?वी(?!\S)", "सीवीवी", re.sub(r"\bC[. ]V[. ]V\b", "CVV", text, flags=re.I))
    text = DOTTED_PHONE_RE.sub(r"\1\2\3", LOAN_CODE_RE.sub(r"\1\2", text))
    text = UPI_SAID_RE.sub(lambda m: re.sub(r"\s+", "", f"{m[1]}@{m[3]}")  # a plain "at" counts only after "UPI": "I paid at Paytm office"
                           if " " in m[2] or re.search(r"\bupi\b|यूपीआई", text[max(0, m.start() - 40):m.start()], re.I) else m[0], text)
    ids = private_ids(text)
    for kind, a, b in reversed(ids):
        text = f"{text[:a]}[{kind}]{text[b:]}"
    words, numbers = join_stopped(*to_digits(join_split_digits(join_pan(loan_digits(join_emails(text, asked), asked)))), asked)
    amounts, accounts, masked = [], [], [kind for kind, _, _ in ids]
    for num in numbers:
        i, digits = num["index"], num["digits"]
        if num["amount"]:
            amounts.append(int(digits))
            continue
        kind = mask_kind(digits, words, i, asked)
        if not kind:
            continue
        trail = words[i][len(digits):]
        if kind in ("ACCOUNT", "CARD"):
            if kind == "ACCOUNT":
                accounts.append(digits[-4:])
            words[i] = f"[{kind} ending {digits[-4:]}]{trail}"  # the last 4 digits are enough to find a call
        else:
            words[i] = f"[{kind}]{trail}"
        masked.append(kind)
    for i, w in enumerate(words):
        core = w.strip(PUNCT)
        key = fold(core)
        kind = ("NAME" if key in names else "PAN" if PAN_RE.fullmatch(key)
                else "EMAIL" if EMAIL_RE.fullmatch(core) else None)
        if kind:
            words[i] = w.replace(core, f"[{kind}]", 1)
            masked.append(kind)
        elif (shown := name_pieces(w, names)) != w:
            words[i] = shown
            masked += ["NAME"] * (shown.count("[NAME]") - w.count("[NAME]"))
    return {"text": " ".join(words), "amounts": amounts, "account_last4": accounts, "masked": masked}


# ---------------------------------------------------------------------------
# Check calls.json and the recordings before anything is sent
# ---------------------------------------------------------------------------

def load_calls(path: Path, audio_dir: Path | None) -> dict:
    settings = load_json(path)
    for field in ("calls", "keyterms"):
        if field not in settings:
            raise ValueError(f"{path.name} needs a '{field}' field.")
    if settings.get("format", "codemix") not in FORMATS:
        raise ValueError(f"'format' in {path.name} must be one of: {', '.join(FORMATS)}.")
    calls = settings["calls"]
    if not isinstance(calls, list) or not calls:
        raise ValueError(f"{path.name} has no calls. Add at least one under \"calls\".")
    ids = [c["id"] for c in calls]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Call ids in {path.name} must be unique.")
    folder = audio_dir or path.parent / settings.get("recordings", "sample_calls")
    for call in calls:
        terms = settings["keyterms"] + call.get("names", [])
        if len(terms) > 200:
            raise ValueError(f"{call['id']} has {len(terms)} keyterms with its names; Prisma takes up to 200.")
        if any(not isinstance(t, str) or not t.strip() or "<|" in t or "|>" in t for t in terms):
            raise ValueError("Keyterms and names must be non-empty text, without '<|' or '|>'.")
        codes = [c.strip() for c in call["language_code"].split(",")]
        if len(codes) > 4 or any(c not in LANGUAGES for c in codes):
            raise ValueError(f"{call['id']}: language_code {call['language_code']!r} must be 1 to 4 of: "
                             f"{', '.join(sorted(LANGUAGES))}, separated by commas.")
        roles = call.get("channels", ["agent", "customer"])
        if len(roles) != 2 or len(set(roles)) != 2:
            raise ValueError(f"{call['id']}: 'channels' needs two different names, left first, like [\"agent\", \"customer\"].")
        if call.get("first_speaker", roles[0]) not in roles:
            raise ValueError(f"{call['id']}: 'first_speaker' must be one of {roles}.")
        audio = folder / call["audio"]
        if not audio.exists():
            raise ValueError(f"{audio} is missing. Run make-sample first, or check 'audio' and 'recordings' in {path.name}.")
        if audio.suffix.lower() not in AUDIO_TYPES:
            raise ValueError(f"{audio.name}: Prisma Batch takes {', '.join(sorted(AUDIO_TYPES))}.")
        call["path"] = audio
        call["roles"] = roles
        call["stereo"] = False
        if audio.suffix.lower() == ".wav":
            with wave.open(str(audio)) as w:
                if w.getsampwidth() != 2 or w.getnchannels() not in (1, 2):
                    raise ValueError(f"{audio.name} must be a 16-bit mono or stereo WAV.")
                call["stereo"] = w.getnchannels() == 2
                call["seconds"] = w.getnframes() / w.getframerate()
        if audio.stat().st_size > MAX_UPLOAD_MB * 1024 * 1024 * (2 if call["stereo"] else 1):
            raise ValueError(f"{audio.name} is over {MAX_UPLOAD_MB} MB per channel. Split or compress it first.")
    settings["folder"] = folder
    return settings


def split_channels(call: dict, tmp: Path) -> list[tuple[str, Path, float]]:
    """A stereo call becomes one mono file per channel, so each person is transcribed on their own."""
    if not call["stereo"]:
        return [("mixed", call["path"], call.get("seconds", 0.0))]
    with wave.open(str(call["path"])) as w:
        rate, frames = w.getframerate(), array("h", w.readframes(w.getnframes()))
    parts = []
    for side, role in enumerate(call["roles"]):
        out = tmp / f"{call['id']}_{role}.wav"
        with wave.open(str(out), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(frames[side::2].tobytes())
        parts.append((role, out, len(frames) / 2 / rate))
    return parts


# ---------------------------------------------------------------------------
# Prisma Batch: one job per file, all started at once, then polled
# ---------------------------------------------------------------------------

def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Batch API call, spaced to about 1 per second and retried on 429 and 5xx."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_CALL[0] = time.monotonic()
        try:
            response = getattr(requests, method)(url, headers=headers, timeout=120, **kwargs)
        except requests.RequestException as err:
            raise ValueError(f"Could not reach Prisma: {err.__class__.__name__}") from None
        if response.status_code in (200, 201, 202):
            return response.json()
        if response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"Prisma returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {10 * attempt}s.")
        time.sleep(10 * attempt)


def prisma_config(settings: dict, call: dict, mono: bool, keyterms: bool, denoise: bool) -> dict:
    config = {
        "model": STT_MODEL,
        "language_code": call["language_code"],  # up to 4 hints, main language first
        "format": settings.get("format", "codemix"),  # codemix: English words stay in English letters
        "with_denoise": denoise,  # Prisma cleans up background noise before it listens
    }
    if mono:  # both people on one channel: Prisma tells them apart
        config["with_diarization"] = True
        config["num_speakers"] = 2  # an upper bound, not a target
    if keyterms:  # the bank's own words, plus this customer's name so it is spelled the same way to be masked
        config["keyterms"] = list(dict.fromkeys(settings["keyterms"] + call.get("names", [])))
    return config


def run_jobs(jobs: list[dict], key: str, poll: float, timeout: float, finished, remember) -> list[str]:
    """Upload and start every file, then poll until each job finishes.

    finished(job) runs as each transcript arrives (in job['doc']), so one bad file never throws away the others.
    remember(job) keeps the job's id, so a run that stops early collects it next time instead of paying again.
    A job that already has a 'job_id' was started by an earlier run. Returns what went wrong, one line per problem."""
    problems, waiting = [], []
    for job in jobs:
        if job.get("job_id"):
            waiting.append(job)
            continue
        try:
            with open(job["path"], "rb") as f:
                made = prisma("post", BATCH_URL, key, files=[
                    ("config", (None, json.dumps(job["config"], ensure_ascii=False), "application/json")),
                    ("files", (job["path"].name, f.read())),  # the extension tells Prisma the format
                ])
            job["job_id"] = made["job_id"]
            prisma("post", f"{BATCH_URL}/{job['job_id']}/start", key)  # a job does nothing until it is started
            remember(job)
        except ValueError as err:
            problems.append(f"{job['path'].name}: {err}")
            if "GNANI_API_KEY" in str(err) or "Could not reach" in str(err):  # the rest would fail the same way
                if not waiting:
                    raise
                problems += [f"{later['path'].name}: not sent" for later in jobs[jobs.index(job) + 1:]]
                break
            continue
        waiting.append(job)
    print(f"  Waiting for {len(waiting)} Prisma job(s)...")
    began, started = time.monotonic(), len(waiting)
    while waiting:
        for job in list(waiting):
            try:
                status = prisma("get", f"{BATCH_URL}/{job['job_id']}", key)["status"]
                if status not in DONE:
                    continue
                files = prisma("get", f"{BATCH_URL}/{job['job_id']}/files", key)["data"]
                if not files or files[0]["status"] != "COMPLETED":
                    detail = files[0].get("error_message") if files else "no files in the job"
                    raise ValueError(f"Prisma could not transcribe it ({status}): {detail}")
                job["doc"] = prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour
            except ValueError as err:
                if "Could not reach" in str(err) or " tries" in str(err):  # the job is still running at Gnani: ask again
                    print(f"  {err} Still waiting for {job['path'].name}.")
                    continue
                job["job_id"] = None  # this job is no use: send the recording again next time
                remember(job)
                problems.append(f"{job['path'].name}: {err}")
            else:
                finished(job)
            waiting.remove(job)
        if waiting:
            if time.monotonic() - began > timeout:
                problems += [f"{job['path'].name}: still running after {timeout:.0f}s" for job in waiting]
                break
            time.sleep(poll)  # the docs ask for 10 s or more between polls
    print(f"  {started - len(waiting)} job(s) finished in {time.monotonic() - began:.0f}s")
    return problems


def to_turns(call: dict, parts: list[dict]) -> list[dict]:
    """Prisma segments to turns: who spoke, when, and what they said, in time order."""
    segments = []
    for part in parts:
        speaker_of: dict = {}
        for seg in part["doc"].get("segments", []):
            text = (seg.get("text") or "").strip()
            if not text:
                continue
            if part["role"] != "mixed":
                speaker = part["role"]  # stereo: the channel says who it is
            else:  # mono: the first voice Prisma hears is first_speaker, the next is the other person
                first = call.get("first_speaker", call["roles"][0])
                other = [r for r in call["roles"] if r != first][0]
                speaker = speaker_of.setdefault(seg.get("speaker_id"), first if not speaker_of else other)
            segments.append({"start": float(seg.get("start_time", 0)), "end": float(seg.get("end_time", 0)),
                             "speaker": speaker, "text": text, "language": seg.get("language_detected")})
    segments.sort(key=lambda s: s["start"])
    turns = []
    for seg in segments:
        if turns and turns[-1]["speaker"] == seg["speaker"]:
            turns[-1]["text"] += " " + seg["text"]
            turns[-1]["end"] = max(turns[-1]["end"], seg["end"])
        else:
            turns.append(dict(seg))
    return turns


def fingerprint(*parts) -> str:
    """Changes when a recording or its settings change. A free test never counts as a real run."""
    return hashlib.sha1(json.dumps([bool(os.getenv("TIMBRE_DRY_RUN")), *parts], sort_keys=True).encode()).hexdigest()


def call_mark(settings: dict, call: dict, name: str) -> str:
    """The fingerprint of one call under one setting: its recording, what Prisma is asked, and who is who."""
    audio = hashlib.sha1(call["path"].read_bytes()).hexdigest()
    return fingerprint(audio, call["roles"], call.get("first_speaker"),
                       prisma_config(settings, call, not call["stereo"], **SETTINGS[name]))


def transcribe_calls(settings: dict, calls: list[dict], setting_names: list[str], key: str, args, finished_call) -> tuple[float, list[str]]:
    """Send every call under each setting. Returns the Prisma seconds, and what went wrong, one line per problem.

    finished_call(setting, call, turns, parts) runs as soon as a call is complete. The ids of jobs still to be
    collected are kept in jobs.json, so a run that stops early picks them up next time instead of paying again."""
    jobs, waiting_for, seconds, unmeasured = [], {}, 0.0, set()
    dry_run = bool(os.getenv("TIMBRE_DRY_RUN"))
    args.out.mkdir(parents=True, exist_ok=True)
    jobs_file = args.out / "jobs.json"
    started = load_json(jobs_file) if jobs_file.exists() and not args.again and not dry_run else {}

    def save_jobs() -> None:
        if not dry_run:  # a free test has no real jobs to collect
            jobs_file.write_text(json.dumps(started, ensure_ascii=False, indent=2), encoding="utf-8")

    def remember(job: dict) -> None:
        started[job["name"]] = {"job_id": job["job_id"], "mark": job["mark"]}
        if not job["job_id"]:
            del started[job["name"]]
        save_jobs()

    def finished(job: dict) -> None:
        nonlocal seconds
        call, group = job["call"], waiting_for[job["setting"], job["call"]["id"]]
        # Prisma bills the length of every file it hears; for non-WAV files, take its own measure.
        # In a free test nothing was heard, so there is no length to take.
        if not job["seconds"] and dry_run:
            unmeasured.add(call["id"])
        else:
            job["seconds"] = job["seconds"] or float(job["doc"].get("duration_seconds") or 0)
            call.setdefault("seconds", job["seconds"])
        seconds += job["seconds"]
        if all("doc" in part for part in group):  # a stereo call is complete when both sides are in
            finished_call(job["setting"], call, to_turns(call, group), group)
            for part in group:
                started.pop(part["name"], None)
            save_jobs()

    with tempfile.TemporaryDirectory() as tmp:
        for call in calls:
            parts = split_channels(call, Path(tmp))
            layout = (f"stereo: {call['roles'][0]} left, {call['roles'][1]} right" if call["stereo"]
                      else "mono: Prisma tells the voices apart")
            length = f"{call['seconds']:5.1f}" if "seconds" in call else "    ?"
            print(f"  {call['path'].name:<14} {length} s  {layout}")
            for name in setting_names:
                mark = call_mark(settings, call, name)
                for role, path, secs in parts:
                    config = prisma_config(settings, call, role == "mixed", **SETTINGS[name])
                    job = {"name": f"{name}/{call['id']}/{role}", "setting": name, "call": call, "role": role, "path": path,
                           "config": config, "seconds": secs, "mark": mark}
                    if started.get(job["name"], {}).get("mark") == mark:
                        job["job_id"] = started[job["name"]]["job_id"]
                        print(f"  {path.name:<14} already sent: collecting it, not paying again")
                    jobs.append(job)
                    waiting_for.setdefault((name, call["id"]), []).append(job)
        problems = run_jobs(jobs, key, args.poll, args.timeout, finished, remember)
    if unmeasured:
        print(f"  The length of {len(unmeasured)} call(s) can't be measured in a free test, because only WAV files can be. "
              "They are not in the total below: a real run costs more than it says.")
    return seconds, problems


def stamp(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{int(seconds % 60):02d}"


def name_set(call: dict) -> set[str]:
    return {fold(part) for name in call.get("names", []) for part in name.split()}


# ---------------------------------------------------------------------------
# archive: transcripts in, searchable JSONL out
# ---------------------------------------------------------------------------

def archive(args) -> None:
    settings = load_calls(args.calls, args.audio)
    calls, store = settings["calls"], args.out / "calls"
    print(f"Archiving {len(calls)} call(s) from {settings['folder'].name} "
          f"(format {settings.get('format', 'codemix')}, keyterms on, denoise on):")
    marks = {call["id"]: call_mark(settings, call, "both") for call in calls}
    saved = {call["id"]: load_json(store / f"{call['id']}.json") for call in calls if (store / f"{call['id']}.json").exists()}
    dry_run = bool(os.getenv("TIMBRE_DRY_RUN"))
    if dry_run and any(not item.get("test") for item in map(load_json, store.glob("*.json"))):
        raise ValueError(f"{args.out} holds a real archive, and a free test would write over it. Give the test its own "
                         "folder, like --out out/test_mine.")
    new = [call for call in calls if args.again or dry_run or saved.get(call["id"], {}).get("mark") != marks[call["id"]]]
    if len(new) < len(calls):
        print(f"  {len(calls) - len(new)} call(s) already archived, so not sent again. Add --again to send every call again.")
        if args.keep_raw:
            print("  --keep-raw saves the raw transcripts of newly sent calls only.")
    done_now, seconds, problems = {}, 0.0, []

    def finished_call(_, call: dict, turns: list[dict], parts: list[dict]) -> None:
        """Mask one call and save it at once, so a later problem never costs a finished call."""
        names, lines = name_set(call), []
        found: dict = {"amounts": [], "account_last4": [], "masked": []}
        said = [turn["text"] for turn in turns]
        for n, turn in enumerate(turns, 1):
            done = process_turn(turn["text"], names, last_ask(said[:n - 1]))
            lines.append({"call_id": call["id"], "turn": n, "start": round(turn["start"], 2), "end": round(turn["end"], 2),
                          "speaker": turn["speaker"], "language": turn["language"] or call["language_code"], **done})
            for field in found:
                found[field] += done[field]
        counts = {k: found["masked"].count(k) for k in dict.fromkeys(found["masked"])}
        summary = {"call_id": call["id"], "seconds": round(call["seconds"], 1) if "seconds" in call else "",
                   "turns": len(turns), "amounts": " ".join(str(a) for a in dict.fromkeys(found["amounts"])),
                   "account_last4": " ".join(dict.fromkeys(found["account_last4"])),
                   "masked": " ".join(f"{k}:{v}" for k, v in counts.items())}
        if args.keep_raw:
            (args.out / "raw").mkdir(parents=True, exist_ok=True)
            for part in parts:
                (args.out / "raw" / f"{call['id']}_{part['role']}.json").write_text(
                    json.dumps(part["doc"], ensure_ascii=False, indent=2), encoding="utf-8")
        store.mkdir(parents=True, exist_ok=True)
        saved[call["id"]] = done_now[call["id"]] = {"mark": marks[call["id"]], "test": dry_run, "summary": summary, "lines": lines}
        (store / f"{call['id']}.json").write_text(json.dumps(saved[call["id"]], ensure_ascii=False, indent=2), encoding="utf-8")

    if new:
        key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
        seconds, problems = transcribe_calls(settings, new, ["both"], key, args, finished_call)

    ready = [call for call in calls if saved.get(call["id"], {}).get("mark") == marks[call["id"]]]
    if not ready:  # nothing to write, so leave any earlier archive as it is
        raise ValueError("No call was archived. " + " | ".join(problems))
    (args.out / "transcripts").mkdir(parents=True, exist_ok=True)
    lines, summaries = [], []
    for call in ready:
        item, name = saved[call["id"]], call["id"]
        lines += item["lines"]
        summaries.append(item["summary"])
        md = [f"# {name}", "", f"{settings.get('bank', '')}. Transcribed by Prisma; personal details masked. "
              "Check against the recording before you rely on it.", ""]
        for line in item["lines"]:
            md += [f"**[{stamp(line['start'])}] {line['speaker']}:** {line['text']}", ""]
            if name in done_now:
                print(f"  {name}  {stamp(line['start'])}  {line['speaker']:<9} {line['text'][:70]}")
        if name in done_now:
            s = item["summary"]
            print(f"  {name}  amounts {s['amounts'].replace(' ', ', ') or 'none'} | "
                  f"account ending {s['account_last4'].replace(' ', ', ') or 'none'} | "
                  f"masked {s['masked'].replace(' ', ', ').replace(':', ' ') or 'nothing'}")
        (args.out / "transcripts" / f"{name}.md").write_text("\n".join(md), encoding="utf-8")
    with open(args.out / "archive.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(line, ensure_ascii=False) + "\n" for line in lines)
    with open(args.out / "calls.csv", "w", newline="", encoding="utf-8-sig") as f:  # -sig: Excel shows Hindi
        writer = csv.DictWriter(f, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows(summaries)
    print(f"Saved archive.jsonl ({len(lines)} lines), calls.csv and {len(summaries)} transcript(s) to {args.out}. "
          f"Prisma audio: {seconds:.1f} s. Billable characters: 0")
    if problems:
        for problem in problems:
            print(f"  NOT ARCHIVED  {problem}")
        raise ValueError(f"{len(calls) - len(ready)} call(s) were not archived (listed above). The others are saved. "
                         "Run the same command again: it sends only what is missing.")


# ---------------------------------------------------------------------------
# evaluate: the same calls under four settings, scored against the labelled sample
# ---------------------------------------------------------------------------

def score_words(text: str) -> list[str]:
    """Words for scoring: no tags or punctuation, numbers as digits, one spelling."""
    words, _ = to_digits(TAG_RE.sub(" ", text), every_number=True)
    return [w for w in (fold(w).strip(PUNCT) for w in words) if w]


def edit_distance(ref: list[str], hyp: list[str]) -> int:
    row = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, row[0] = row[0], i
        for j, h in enumerate(hyp, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (r != h))
    return row[-1]


def evaluate(args) -> None:
    settings = load_calls(args.calls, args.audio)
    labelled = {c["id"]: c for c in load_json(args.labels)["calls"]}
    missing = [c["id"] for c in settings["calls"] if c["id"] not in labelled]
    if missing:
        raise ValueError(f"{args.labels.name} has no labels for {', '.join(missing)}. "
                         "evaluate needs the correct words for every call.")
    names = [n.strip() for n in args.settings.split(",")]
    if not names or any(n not in SETTINGS for n in names):
        raise ValueError(f"--settings takes a comma-separated list of: {', '.join(SETTINGS)}.")
    key = TimbreClient().api_key
    print(f"Measuring {len(settings['calls'])} call(s) under {len(names)} setting(s): {', '.join(names)}")
    results: dict = {name: {} for name in names}
    seconds, problems = transcribe_calls(settings, settings["calls"], names, key, args,
                                         lambda name, call, turns, _: results[name].update({call["id"]: turns}))
    if problems:
        raise ValueError("Every call is needed for the scores, and these did not finish: " + " | ".join(problems)
                         + ". Run the same command again.")

    report = {}
    for name in names:
        errors = ref_total = hits = terms = amounts_ok = amounts_all = acc_ok = acc_all = pii_ok = pii_all = 0
        extra_amounts, per_call = 0, {}
        for call in settings["calls"]:
            label = labelled[call["id"]]
            reference = " ".join(t["text"] for t in label["turns"])
            heard = " ".join(t["text"] for t in results[name][call["id"]])
            ref_words, hyp_words = score_words(reference), score_words(heard)
            wrong = edit_distance(ref_words, hyp_words)
            errors, ref_total = errors + wrong, ref_total + len(ref_words)
            ref_flat, hyp_flat = f" {' '.join(ref_words)} ", f" {' '.join(hyp_words)} "
            for term in dict.fromkeys(settings["keyterms"] + call.get("names", [])):
                t = f" {' '.join(score_words(term))} "  # whole words only: "emi" must not match "premium"
                if t.strip() and t in ref_flat:
                    terms += 1
                    hits += t in hyp_flat
            said = [t["text"] for t in results[name][call["id"]]]
            done = [process_turn(text, name_set(call), last_ask(said[:i])) for i, text in enumerate(said)]
            found_amounts = {a for d in done for a in d["amounts"]}
            found_accounts = {a for d in done for a in d["account_last4"]}
            found_masked = {m for d in done for m in d["masked"]}
            want = label.get("labels", {})
            amounts_ok += len(set(want.get("amounts", [])) & found_amounts)
            amounts_all += len(set(want.get("amounts", [])))
            extra_amounts += len(found_amounts - set(want.get("amounts", [])))
            acc_ok += len(set(want.get("account_last4", [])) & found_accounts)
            acc_all += len(set(want.get("account_last4", [])))
            pii_ok += len(set(want.get("masked", [])) & found_masked)
            pii_all += len(set(want.get("masked", [])))
            per_call[call["id"]] = {"wer": round(wrong / max(len(ref_words), 1), 3),
                                    "amounts": sorted(found_amounts), "account_last4": sorted(found_accounts),
                                    "masked": sorted(found_masked)}
        report[name] = {"wer": round(errors / max(ref_total, 1), 3), "keyterms": [hits, terms],
                        "amounts": [amounts_ok, amounts_all], "extra_amounts": extra_amounts,
                        "accounts": [acc_ok, acc_all], "masked": [pii_ok, pii_all], "calls": per_call}

    rows = ["| Setting | Word error rate | Keyterms heard | Amounts right | Account numbers right | Personal details masked |",
            "|---|---|---|---|---|---|"]
    print(f"  {'setting':<9} {'WER':>6}  keyterms  amounts  accounts  masked")
    for name, r in report.items():
        extra = f" (+{r['extra_amounts']} wrong)" if r["extra_amounts"] else ""
        print(f"  {name:<9} {r['wer']:>6.1%}  {r['keyterms'][0]:>3}/{r['keyterms'][1]:<4}  "
              f"{r['amounts'][0]:>3}/{r['amounts'][1]:<3}  {r['accounts'][0]:>4}/{r['accounts'][1]:<3}  "
              f"{r['masked'][0]:>3}/{r['masked'][1]}{extra}")
        rows.append(f"| {name} | {r['wer']:.1%} | {r['keyterms'][0]} of {r['keyterms'][1]} | "
                    f"{r['amounts'][0]} of {r['amounts'][1]}{extra} | {r['accounts'][0]} of {r['accounts'][1]} | "
                    f"{r['masked'][0]} of {r['masked'][1]} |")
    per_call_rows = ["| Call | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for call in settings["calls"]:
        per_call_rows.append(f"| {call['id']} | " + " | ".join(f"{report[n]['calls'][call['id']]['wer']:.1%}"
                                                                 for n in names) + " |")
    args.out.mkdir(parents=True, exist_ok=True)
    md = ["# Accuracy on the labelled sample", "",
          f"Prisma `{STT_MODEL}`, format `{settings.get('format', 'codemix')}`. Lower word error rate is better. "
          "Settings: `plain` (no keyterms, no denoising), `denoise`, `keyterms`, `both`.", "", *rows, "",
          "## Word error rate per call", "", *per_call_rows, ""]
    (args.out / "accuracy.md").write_text("\n".join(md), encoding="utf-8")
    (args.out / "accuracy.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    best = min(report, key=lambda n: report[n]["wer"])
    print(f"Lowest word error rate: {best}. Saved accuracy.md and accuracy.json to {args.out}. "
          f"Prisma audio: {seconds:.1f} s. Billable characters: 0")


# ---------------------------------------------------------------------------
# search: free, reads archive.jsonl only
# ---------------------------------------------------------------------------

def search(args) -> None:
    if not args.archive.exists():
        raise ValueError(f"{args.archive} is missing. Run archive first.")
    if not args.words and args.min_amount is None:
        raise ValueError("Give at least one word to search for, or --min-amount.")
    query, _ = to_digits(" ".join(args.words), every_number=True)
    query = [fold(q).strip(PUNCT) for q in query if q.strip(PUNCT)]
    hits, calls = 0, set()
    for raw in args.archive.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        line = json.loads(raw)
        text = fold(line["text"])
        if args.speaker and line["speaker"] != args.speaker:
            continue
        if args.call and line["call_id"] != args.call:
            continue
        if args.min_amount is not None and not any(a >= args.min_amount for a in line["amounts"]):
            continue
        if all(q in text for q in query):
            hits += 1
            calls.add(line["call_id"])
            print(f"  {line['call_id']}  {stamp(line['start'])}  {line['speaker']:<9} {line['text'][:90]}")
    print(f"{hits} match(es) in {len(calls)} call(s).")


# ---------------------------------------------------------------------------
# make-sample: voice the labelled calls with Timbre 3, as a call-centre recorder would keep them
# ---------------------------------------------------------------------------

TURN_GAP_S = 0.6  # silence between turns


def noise(n: int, kind: str, rng: random.Random, rate: int) -> list[float]:
    """Background noise with an RMS of 1: hiss (a bad line), street (traffic) or office (people talking)."""
    out, low, t = [], 0.0, 0.0
    phase = rng.random() * 6.28
    for i in range(n):
        white = rng.gauss(0, 1)
        if kind == "hiss":
            out.append(white)
            continue
        low = 0.95 * low + 0.05 * white  # low rumble
        t = i / rate
        if kind == "street":
            out.append(low * (0.7 + 0.3 * math.sin(6.28 * t / 3.1)) + 0.15 * white)
        else:  # office: muffled voices rise and fall a few times a second
            out.append(low * (0.4 + 0.6 * abs(math.sin(6.28 * 2.3 * t + phase))) + 0.1 * white)
    rms = math.sqrt(sum(x * x for x in out) / max(n, 1)) or 1
    return [x / rms for x in out]


def add_noise(track: array, spec: dict | None, rng: random.Random, rate: int) -> array:
    if not spec:
        return track
    voiced = [s for s in track if s]
    speech_rms = math.sqrt(sum(s * s for s in voiced) / max(len(voiced), 1)) or 1000
    level = speech_rms / 10 ** (spec["snr_db"] / 20)  # snr_db: how much louder the speech is than the noise
    bed = noise(len(track), spec["kind"], rng, rate)
    return array("h", (max(-32768, min(32767, int(s + level * b))) for s, b in zip(track, bed)))


def make_sample(args) -> None:
    keep_sample(args.out, HERE / "sample_calls", args.force)
    sample = load_json(args.sample)
    calls = sample["calls"]
    for call in calls:  # check every call before the first paid request
        if call.get("layout") not in ("stereo", "mono"):
            raise ValueError(f"{call['id']}: 'layout' must be \"stereo\" or \"mono\".")
        for role, voice in call["voices"].items():
            check_voice(voice, f"{call['id']} {role}")
        if len(call["voices"]) != 2:
            raise ValueError(f"{call['id']}: 'voices' needs exactly two people, like agent and customer.")
        spec = call.get("noise")
        if spec and (spec.get("kind") not in ("hiss", "street", "office") or not 0 <= spec.get("snr_db", -1) <= 40
                     or spec.get("on") not in (*call["voices"], "both")):
            raise ValueError(f"{call['id']}: 'noise' needs kind hiss, street or office, snr_db from 0 to 40, "
                             f"and on set to one of {list(call['voices'])} or \"both\".")
        for turn in call["turns"]:
            if turn["speaker"] not in call["voices"]:
                raise ValueError(f"{call['id']}: speaker {turn['speaker']!r} is not in 'voices'.")
            check_tags(turn["text"])

    client, rate, billable = TimbreClient(), PHONE["sample_rate"], 0
    args.out.mkdir(parents=True, exist_ok=True)
    for call in calls:
        roles = list(call["voices"])
        tracks = {role: array("h") for role in roles}
        position = int(0.5 * rate)
        for turn in call["turns"]:
            audio = client.synthesize(turn["text"], voice=call["voices"][turn["speaker"]], model=MODEL,
                                      language=call["language"], audio_config=PHONE)
            billable += len(turn["text"])
            with wave.open(io.BytesIO(audio)) as w:
                if w.getframerate() != rate or w.getsampwidth() != 2:
                    raise ValueError(f"Expected {rate} Hz 16-bit audio, got {w.getframerate()} Hz.")
                clip = array("h", w.readframes(w.getnframes()))
            for role, track in tracks.items():  # both channels advance together; only the speaker's has sound
                track.extend(array("h", bytes(2 * (position - len(track)))))
                track.extend(clip if role == turn["speaker"] else array("h", bytes(2 * len(clip))))
            print(f"  {call['id']}  {turn['speaker']:<9} {len(clip) / rate:4.1f}s  {turn['text'][:56]}")
            position += len(clip) + int(TURN_GAP_S * rate)
        end = position + int(0.5 * rate)
        for track in tracks.values():
            track.extend(array("h", bytes(2 * (end - len(track)))))
        rng, spec = random.Random(call["id"]), call.get("noise")
        out = args.out / f"{call['id']}.wav"
        with wave.open(str(out), "wb") as w:
            w.setsampwidth(2)
            w.setframerate(rate)
            if call["layout"] == "stereo":  # agent left, customer right, as most call recorders save them
                left, right = (add_noise(tracks[r], spec if spec and spec["on"] in (r, "both") else None, rng, rate)
                               for r in roles)
                both = array("h", bytes(4 * end))
                both[0::2], both[1::2] = left, right
                w.setnchannels(2)
                w.writeframes(both.tobytes())
                layout = f"stereo: left {roles[0]}, right {roles[1]}"
            else:
                mixed = array("h", (max(-32768, min(32767, a + b)) for a, b in zip(*tracks.values())))
                w.setnchannels(1)
                w.writeframes(add_noise(mixed, spec, rng, rate).tobytes())
                layout = "mono: both people on one channel"
        where = f", {spec['kind']} noise at {spec['snr_db']} dB on {spec['on']}" if spec else ""
        print(f"  -> {out.name}  {end / rate:.1f} s, {rate // 1000} kHz {layout}{where}")
    print(f"Saved {len(calls)} calls to {args.out}. Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    m = sub.add_parser("make-sample", help="voice the labelled sample calls with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_calls.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_calls")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")

    for name, helptext, out in (("archive", "transcribe, extract and mask every call, then write archive.jsonl", "archive"),
                                ("evaluate", "score Prisma on the labelled sample, with and without keyterms and denoising", "eval")):
        c = sub.add_parser(name, help=helptext)
        c.add_argument("--calls", type=Path, default=HERE / "calls.json")
        c.add_argument("--audio", type=Path, help="folder with the recordings (default: 'recordings' in calls.json)")
        c.add_argument("--out", type=Path, default=HERE / "out" / out)
        c.add_argument("--poll", type=float, default=10, help="seconds between status checks")
        c.add_argument("--timeout", type=float, default=900, help="give up waiting after this many seconds")
        c.add_argument("--again", action="store_true", help="send every call again, even if it was already sent")
        if name == "archive":
            c.add_argument("--keep-raw", action="store_true", help="also save Prisma's unmasked transcripts in raw/")
        else:
            c.add_argument("--labels", type=Path, default=HERE / "sample_calls.json")
            c.add_argument("--settings", default="plain,denoise,keyterms,both")

    s = sub.add_parser("search", help="search archive.jsonl (free)")
    s.add_argument("words", nargs="*")
    s.add_argument("--archive", type=Path, default=HERE / "out" / "archive" / "archive.jsonl")
    s.add_argument("--speaker", help="only this speaker, like agent or customer")
    s.add_argument("--call", help="only this call id")
    s.add_argument("--min-amount", type=int, help="only lines with an amount of at least this many rupees")

    args = parser.parse_args()
    {"make-sample": make_sample, "archive": archive, "evaluate": evaluate, "search": search}[args.command](args)


if __name__ == "__main__":
    run(main)
