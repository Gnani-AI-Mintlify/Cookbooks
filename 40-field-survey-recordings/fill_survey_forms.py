"""Turn household survey interviews, recorded offline, into filled questionnaires with Prisma Batch.

Make the sample interviews once (Timbre 3 voices the enumerators and the households):
    python3 fill_survey_forms.py make-sample
Fill the questionnaire from every recording not sent before (Prisma Batch with noise clean-up,
then answers matched to questions on your computer):
    python3 fill_survey_forms.py fill
Compare the filled answers with the right answers for the sample (free, no network):
    python3 fill_survey_forms.py check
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
import shutil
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

AUDIO = AudioConfig(sample_rate=16000)  # what a phone's voice recorder keeps: plenty for speech, small files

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
TYPES = ("text", "number", "choice", "yes_no", "phone")
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
LAST_CALL = [0.0]  # when the last Prisma call went out
YES_WORDS = ["हाँ", "हां", "हा", "जी हाँ", "बिल्कुल", "ज़रूर", "yes", "haan"]
NO_WORDS = ["नहीं", "नही", "ना", "जी नहीं", "no"]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Words to digits: Prisma's codemix format writes Hindi numbers as words
# ---------------------------------------------------------------------------

def fold(text: str) -> str:
    """One spelling for matching: drop the nukta dot and chandrabindu, lower-case Latin letters.

    Prisma can write हज़ार or हजार and गाँव or गांव for the same word.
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
    "साठ इकसठ बासठ तिरसठ/तिरेसठ चौंसठ पैंसठ छियासठ सड़सठ/सरसठ अड़सठ उनहत्तर "
    "सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर/सतत्तर अठहत्तर उन्यासी/उनासी "
    "अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी/अठासी नवासी "
    "नब्बे इक्यानवे बानवे/बानबे तिरानवे/तिरानबे चौरानवे/चौरानबे पचानवे/पंचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे"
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
PLUS_PART = {fold("साढ़े"): 0.5, fold("साढे"): 0.5, fold("सवा"): 0.25, fold("पौने"): -0.25}  # साढ़े सात हज़ार = 7,500
NEGATIVES = {fold(w) for w in ("नहीं", "नही", "बिना", "not", "no", "without")}
REPEAT = {"double": 2, "triple": 3, fold("डबल"): 2, fold("ट्रिपल"): 3}
CURRENCY = {fold(w) for w in ("रुपये", "रुपए", "रुपया", "रुपयों", "रूपये", "रूपए", "रु", "rupees", "rupee", "rs", "inr")}
DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
DIGITS_RE = re.compile(r"₹?(\d[\d,]*(?:\.\d+)?)(?:/-)?")
PUNCT = ".,!?;:।\"'()[]{}…–—-"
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
SOME_WORDS = {fold(w) for w in ("कुछ", "कई", "चंद", "few", "some", "several", "many", "couple", "of")}  # 'कुछ हज़ार' is not 1,000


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


def piece_value(words: list[tuple]) -> str:
    """Digits for one number: added up if it has a सौ/हज़ार-type word, else digits said one after another."""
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
        return str(int(round(total + current)))
    out, i = "", 0  # no multiplier: a phone number read digit by digit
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
        if kind in ("unit", "digits"):
            out += str(int(value))
        i += 1
    return out


def ends_run(word: dict, nxt: dict) -> bool:
    """A full stop ends a number. A comma does too, except between single digits read out one by one."""
    if set(word["trail"]) & SENTENCE_END:
        return True
    if "," not in word["trail"]:
        return False
    single = [bool(w["kind"]) and (w["kind"][0] == "repeat" or (w["kind"][0] == "unit" and w["kind"][1] < 10))
              for w in (word, nxt)]
    return not all(single)


NONE_RE = re.compile("|".join(fold(w) for w in ("एक भी नहीं", "एक भी नही", "कोई नहीं", "कोई नही")))  # 'not even one' is 0
SPLIT_HYPHEN_RE = re.compile(r"(?<=[^\s/])-(?=[^\s-])")


NOTHING_ELSE_RE = re.compile("|".join(fold(w) for w in ("और कुछ नहीं", "कुछ और नहीं", "nothing else")))


def number_doubt(text: str) -> str | None:
    """Why a number that was found may not be what the household meant, or None."""
    tokens = join_points(split_money(SPLIT_HYPHEN_RE.sub(" ", text)).split())
    keys = [fold(t.strip(PUNCT)) for t in tokens]
    kinds = [word_kind(k) if k else None for k in keys]
    for t in text.split():
        parts = [word_kind(fold(p.strip(PUNCT))) for p in t.split("-") if p.strip(PUNCT)]
        if len(parts) > 1 and all(parts):
            return "heard a range, like 'two-three'"
    if NEGATIVES & set(keys):
        return "heard a 'no' or 'not' with the number"
    for i in range(1, len(keys)):  # 'दो तीन' is "two or three", not 23
        a, b = kinds[i - 1], kinds[i]
        if a and b and a[0] in ("unit", "digits") and b[0] in ("unit", "digits") and not is_compound((*a, keys[i - 1]), (*b, keys[i])):
            return "heard two numbers together, like 'two three'"
        if a and b and (a[0] in ("unit", "digits") and b[0] in ("half", "frac")  # 'दो सवा दो सौ' is 200 to 225
                        or a[0] == "frac" and b[0] in ("unit", "digits")):  # 'ढाई तीन हज़ार'
            return "heard two numbers together, like 'two three'"
    for i, k in enumerate(kinds):
        whole = k and k[0] == "digits" and float(k[1]).is_integer()
        if k and k[0] == "digits" and not whole and (i + 1 == len(kinds) or not kinds[i + 1] or kinds[i + 1][0] != "mult"):
            return "heard a decimal number, like 2.5"  # '2.5 लाख' is 2,50,000, but 2.5 children is a mistake
        if k and k[0] == "mult" and i and not kinds[i - 1] and (keys[i - 1] in SOME_WORDS or re.search(r"\d", keys[i - 1])):
            return "heard a rough number, like 'a few thousand'"
    sizes = [k[1] for k in kinds if k and k[0] == "mult"]
    if len(sizes) != len(set(sizes)):  # 'सौ दो सौ', 'हज़ार दो हज़ार'
        return "heard two numbers together, like 'two three'"
    if any(k and k[0] in ("half", "frac") for k in kinds) and not any(k and k[0] == "mult" for k in kinds):
        return "heard a fraction, like 'two and a half'"
    return None


def word_re(words: str) -> re.Pattern:
    """Matches any of these as whole words, in the spelling norm() gives."""
    return re.compile(r"(?<!\S)(?:" + "|".join(fold(w).replace("_", " ") for w in words.split()) + r")(?!\S)")


# Lengths of time. "तीन साल" is an age, not three children, and "रोज़ का चार सौ" is not a month's income.
PERIODS = {
    "day": word_re("दिन दिनों रोज़ रोज़ाना दिहाड़ी दैनिक प्रतिदिन day days daily"),
    "week": word_re("हफ़्ता हफ़्ते हफ़्तों सप्ताह साप्ताहिक week weeks weekly"),
    "month": word_re("महीना महीने महीनों माह मासिक month months monthly"),
    "season": word_re("फ़सल सीज़न season"),
    "year": word_re("साल सालों सालाना वर्ष वर्षों वार्षिक year years yearly annual annually"),
}
AGE_ASKED_RE = re.compile(r"उम्र (?:कितनी|क्या)|कितनी उम्र|कब से|कितने समय|how old|how long|(?:कितन\S*|how many) (?:\S+ )?"
                          r"(?:साल|वर्ष|महीन|माह|दिन|हफ्त|year|month|week|day)")
LIMIT_RE = re.compile(r"से (?:भी )?(?:कम|ज्यादा|अधिक|ऊपर|नीचे)|(?<!\S)तक(?!\S)|(?:less|more|fewer) than|\b(?:under|over|below|above|up to|at least)\b")
GROUPS = word_re("दर्जन दर्जनों जोड़ी जोड़े कोड़ी dozen dozens pair pairs")
PEOPLE = word_re("पति पत्नी घरवाले घरवाली सास ससुर माँ माता पिता पापा मम्मी बाप दादा दादी नाना नानी भाई बहन भाभी देवर ननद जेठ जेठानी देवरानी बहू "
                 "बेटा बेटे बेटी बेटियाँ लड़का लड़के लड़की लड़कियाँ बच्चा बच्चे बच्ची बच्चियाँ बच्चों पोता पोते पोती दामाद चाचा चाची दोनों "
                 "husband wife son sons daughter daughters mother father brother sister child children")
IN_ALL = word_re("कुल टोटल मिलाकर मिलाके मिला_के मिला_कर समेत सहित total altogether including")
# "बीपीएल था, कट गया" and "नल सूख गया है": the card or the tap is named, but the household may not have it now.
NO_LONGER = word_re("था थे थी पहले बंद बन्द कट_गया कट_गयी कट_गई खराब ख़राब सूख_गया सूख_गई सूख_गयी सूखा टूट_गया टूट_गई टूटा रद्द खो_गया गुम "
                    "closed stopped cancelled broken used_to no_longer")
HEADS = word_re("लोग जने जन सदस्य people members")
SINCE_BEFORE_RE = re.compile(r"(?<!\S)पहले (?:ही )?से(?!\S)")


def period_doubt(q: dict, heard: str) -> str | None:
    """Why the number may count years, or be for a day or a year instead of what the question asks, or None."""
    said, ask = norm(heard), norm(q.get("ask", ""))
    if AGE_ASKED_RE.search(ask):
        return None
    for period in PERIODS.values():
        if (match := period.search(said)) and not period.search(ask):
            return f"heard '{match[0]}', which is not what the question asks for"
    words = said.split()
    for before, word in zip(words, words[1:]):  # "तीन साल", but not "बारह हज़ार महीना"
        kind = word_kind(before)
        if kind and kind[0] in ("unit", "digits", "frac") and kind[1] < 100 and any(p.fullmatch(word) for p in PERIODS.values()):
            return f"heard '{before} {word}', which may be an age or a length of time"
    return None


def people_doubt(heard: str) -> str | None:
    """'पति-पत्नी और दो बच्चे' is four people, not two. Someone named without a number means the total isn't clear."""
    said = norm(heard.replace("-", " "))
    if IN_ALL.search(said):
        return None
    words = said.split()
    first = next((i for i, w in enumerate(words) if HEADS.fullmatch(w)), len(words))
    if first < len(words) and not any(PEOPLE.fullmatch(w) for w in words[:first]) and words[first + 1:first + 2] != ["और"] \
            and fold("भी") not in words:
        return None  # "तीन लोग: मैं, बेटा और बहू" gives the total first, then names them
    named = {w for i, w in enumerate(words) if PEOPLE.fullmatch(w) and words[i + 1:i + 2] not in (["के"], ["की"], ["का"])}
    if fold("मैं") in words and (i := words.index(fold("मैं"))) + 1 < len(words) and words[i + 1] in ("और", "मेरे", "मेरी", "मेरा"):
        named.add("मैं")
    return "heard people named one by one, so the number may be only some of them" if len(named) > 1 else None


def no_longer(heard: str) -> str | None:
    match = NO_LONGER.search(SINCE_BEFORE_RE.sub(" ", norm(heard)))
    return f"heard '{match[0]}', so it may not be true any more" if match else None


def nothing_there(q: dict, heard: str) -> bool:
    """'बच्चे हैं ही नहीं' to "do the children go to the anganwadi?" is not a no: there are no children."""
    if not re.search(r"\S+(?:ता|ती|ते) (?:है|हैं)(?!\S)", norm(q.get("ask", ""))) and not re.search(r"^(?:do|does) ", norm(q.get("ask", ""))):
        return False
    said = norm(heard)
    there = re.search(r"(\S+) (?:(?:तो|अभी|कोई|ही) )*(?:नहीं|नही) (?:है|हैं)(?!\S)", said)
    return bool(re.search(r"(?:है|हैं) ही (?:नहीं|नही)(?!\S)|\bno (?:children|kids)\b", said)
                or there and not re.search(r"(?:ता|ती|ते)$|^(?:जी|नहीं|नही|हां)$", there[1]))


def numbers_in(text: str) -> list[str]:
    """Every number in a sentence, as digits: 'साढ़े सात हज़ार रुपये' -> ['7500'], 'नौ आठ सात छह, ...' -> ['9876...']."""
    parsed = []
    for tok in join_points(split_money(SPLIT_HYPHEN_RE.sub(" ", text)).split()):  # 'दो-तीन हज़ार' is two numbers
        core = tok.strip(PUNCT)
        trail = tok[len(tok.rstrip(PUNCT)):]
        parsed.append({"key": fold(core), "trail": trail, "kind": word_kind(core) if core else None})
    for i, p in enumerate(parsed):  # "and" and "double" only count between number words
        if p["kind"] and p["kind"][0] in ("and", "repeat"):
            nxt = parsed[i + 1]["kind"] if i + 1 < len(parsed) else None
            prev = parsed[i - 1]["kind"] if i > 0 else None
            if not nxt or nxt[0] not in ("unit", "digits") or (p["kind"][0] == "and" and (not prev or prev[0] != "mult")):
                p["kind"] = None
    found, i = [], 0
    while i < len(parsed):
        if not parsed[i]["kind"]:
            i += 1
            continue
        j = i  # a run of number words, ended by a full stop or a non-number word
        while j + 1 < len(parsed) and parsed[j + 1]["kind"] and not ends_run(parsed[j], parsed[j + 1]):
            j += 1
        run = [(p["kind"][0], p["kind"][1], p["key"]) for p in parsed[i:j + 1]]
        has_mult = any(w[0] in ("mult", "frac", "half") for w in run)
        pieces, current = [], []
        for w in run:  # 'एक पच्चीस हज़ार' is two numbers: a unit straight after a unit starts a new one
            if (has_mult and current and w[0] in ("unit", "digits") and current[-1][0] in ("unit", "digits")
                    and not is_compound(current[-1], w)):
                pieces.append(current)
                current = []
            current.append(w)
        pieces.append(current)
        found += [d for d in (piece_value(p) for p in pieces) if d]
        i = j + 1
    return found


# ---------------------------------------------------------------------------
# Check survey.json and the recordings before anything is sent
# ---------------------------------------------------------------------------

def norm(text: str) -> str:
    """Text for matching phrases: one spelling, no tags or punctuation, single spaces."""
    text = fold(TAG_RE.sub(" ", text))
    return " ".join(w.strip(PUNCT) for w in text.split() if w.strip(PUNCT))


def text_list(value, where: str, allow_empty: bool = True) -> list[str]:
    if not isinstance(value, list) or (not value and not allow_empty):
        raise ValueError(f"{where} must be a list of words in square brackets, like [\"राशन\"].")
    if any(not isinstance(v, str) or not v.strip() for v in value):
        raise ValueError(f"{where} has an empty or non-text entry.")
    return value


def load_survey(path: Path) -> dict:
    survey = load_json(path)
    if "questions" not in survey:
        raise ValueError(f"{path.name} needs a 'questions' list.")
    questions = survey["questions"]
    if not isinstance(questions, list) or not questions:
        raise ValueError(f"{path.name} has no questions. Add at least one under \"questions\".")
    if survey.get("format", "codemix") not in FORMATS:
        raise ValueError(f"'format' in {path.name} must be one of: {', '.join(FORMATS)}.")
    codes = [c.strip() for c in survey.get("language_code", "hi-IN,en-IN").split(",")]
    if len(codes) > 4 or any(c not in LANGUAGES for c in codes):
        raise ValueError(f"language_code {survey.get('language_code')!r} in {path.name} must be 1 to 4 of: "
                         f"{', '.join(sorted(LANGUAGES))}, separated by commas.")
    speakers = survey.get("speakers", 2)
    if not isinstance(speakers, int) or not 2 <= speakers <= 6:
        raise ValueError(f"'speakers' in {path.name} must be a whole number from 2 to 6.")
    for field in ("keyterms", "unsure_words", "correction_words"):
        text_list(survey.get(field, []), f"'{field}' in {path.name}")
    ids = [q["id"] for q in questions]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Question ids in {path.name} must be unique.")
    terms = list(survey.get("keyterms", []))
    for q in questions:
        if q["type"] not in TYPES:
            raise ValueError(f"Question {q['id']}: 'type' must be one of: {', '.join(TYPES)}.")
        if not isinstance(q["ask"], str) or not q["ask"].strip():
            raise ValueError(f"Question {q['id']}: 'ask' must be the question as the enumerator says it.")
        terms += text_list(q["listen_for"], f"Question {q['id']}: 'listen_for'", allow_empty=False)
        text_list(q.get("drop", []), f"Question {q['id']}: 'drop'")
        if q["type"] == "choice":
            options = q["options"]
            if not isinstance(options, list) or len(options) < 2:
                raise ValueError(f"Question {q['id']}: a choice question needs at least 2 options.")
            for opt in options:
                if not str(opt["value"]).strip():
                    raise ValueError(f"Question {q['id']}: every option needs a 'value'.")
                terms += text_list(opt["say"], f"Question {q['id']}, option {opt['value']}: 'say'", allow_empty=False)
        if q["type"] == "number":
            low, high = q.get("min", 0), q.get("max", 10**9)
            if not all(isinstance(v, (int, float)) for v in (low, high)) or low > high:
                raise ValueError(f"Question {q['id']}: 'min' and 'max' must be numbers, with min no bigger than max.")
    # Every word the questionnaire listens for is also a keyterm, so Prisma spells it the way the rules expect.
    survey["all_keyterms"] = list(dict.fromkeys(t for t in terms if "<|" not in t and "|>" not in t))
    if len(survey["all_keyterms"]) > 200:
        raise ValueError(f"{path.name} has {len(survey['all_keyterms'])} keyterms, counting every listen_for and "
                         "option word; Prisma takes up to 200. Remove some.")
    return survey


def find_recordings(folder: Path, survey_name: str) -> list[dict]:
    if not folder.is_dir():
        raise ValueError(f"{folder} is missing. Run make-sample first, or check 'recordings' in {survey_name}.")
    files = sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in AUDIO_TYPES)
    if not files:
        raise ValueError(f"There are no recordings in {folder}. Copy the interviews from the phones into it.")
    seen, recordings = {}, []
    for path in files:
        if path.stem in seen:
            raise ValueError(f"{seen[path.stem]} and {path.name} have the same name. "
                             "Each household needs one recording with its own name.")
        seen[path.stem] = path.name
        seconds = 0.0
        if path.suffix.lower() == ".wav":
            with wave.open(str(path)) as w:
                if w.getsampwidth() != 2 or w.getnchannels() not in (1, 2):
                    raise ValueError(f"{path.name} must be a 16-bit mono or stereo WAV.")
                seconds = w.getnframes() / w.getframerate()
        if path.stat().st_size > MAX_UPLOAD_MB * 1024 * 1024:
            raise ValueError(f"{path.name} is over {MAX_UPLOAD_MB} MB. Convert it to MP3 or split it first.")
        recordings.append({"id": path.stem, "path": path, "seconds": seconds,
                           "sha1": hashlib.sha1(path.read_bytes()).hexdigest()})
    return recordings


# ---------------------------------------------------------------------------
# Prisma Batch: one job per recording, all started at once, then polled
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
            response = getattr(requests, method)(url, headers=headers, timeout=(5, 120), **kwargs)  # 5 seconds to connect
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


def prisma_config(survey: dict) -> dict:
    return {
        "model": STT_MODEL,
        "language_code": survey.get("language_code", "hi-IN,en-IN"),  # up to 4 hints, main language first
        "format": survey.get("format", "codemix"),  # codemix: English words like BPL stay in English letters
        "with_denoise": True,  # wind, livestock and neighbours: Prisma cleans the noise up before it listens
        "with_diarization": True,  # one phone, two people: Prisma tells the voices apart
        "num_speakers": survey.get("speakers", 2),  # an upper bound, not a target
        "keyterms": survey["all_keyterms"],
    }


def run_jobs(jobs: list[dict], key: str, poll: float, timeout: float, finished, remember) -> list[str]:
    """Upload and start every recording, then poll until each job finishes.

    finished(job) runs as each transcript arrives (in job['doc']), so one bad recording never throws away the others.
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


# ---------------------------------------------------------------------------
# Answers: find each question in the enumerator's speech, take what the household says next
# ---------------------------------------------------------------------------

def asks(question: dict, text: str) -> bool:
    said = f" {norm(text)}"  # from the start of a word: "ration" is not in "registration"
    return any(f" {norm(p)}" in said for p in question["listen_for"])


def has_phrase(phrases: list[str], text: str) -> bool:
    said = f" {norm(text)} "
    return any(f" {norm(p)} " in said for p in phrases)


def after_last(phrases: list[str], text: str) -> str | None:
    """The words after the last correction phrase ('चार... नहीं नहीं, पाँच' -> 'पाँच'), or None if there is none."""
    words = text.split()
    keys = [fold(w.strip(PUNCT)) for w in words]
    best = None
    for phrase in phrases:
        p = norm(phrase).split()
        for i in range(len(keys) - len(p) + 1):
            if keys[i:i + len(p)] == p and (best is None or i + len(p) > best):
                best = i + len(p)
    return None if best is None else " ".join(words[best:])


ENDINGS = ("", fold("ों"), fold("ें"), fold("यों"), "s", "es")  # टैंकरों, taps


def match_options(options: list[dict], heard: str) -> tuple[list[str], list[str]]:
    """(options said as whole words, longer words that only contain one). "नल" (tap) is inside "नलकूप", a borewell.

    Where two options overlap, the longer phrase counts: "bore well" is not also "well"."""
    words = [w for w in re.split(r"[\s\-–—/]+", norm(heard)) if w]
    hits, partial = [], []
    for option in options:
        for phrase in option["say"]:
            p = [w for w in re.split(r"[\s\-–—/]+", norm(phrase)) if w]
            for i in range(len(words) - len(p) + 1):
                if words[i:i + len(p) - 1] == p[:-1] and words[i + len(p) - 1] in [p[-1] + end for end in ENDINGS]:
                    hits.append((i, i + len(p), option["value"]))
            partial += [(i, w) for i, w in enumerate(words) if len(p) == 1 and p[0] in w]
    hits = [h for h in hits if not any(o[0] <= h[0] and h[1] <= o[1] and o[1] - o[0] > h[1] - h[0] for o in hits)]
    used = {i for a, b, _ in hits for i in range(a, b)}
    values = {value for _, _, value in hits}
    return ([o["value"] for o in options if o["value"] in values],
            list(dict.fromkeys(w for i, w in partial if i not in used)))


def parse_answer(q: dict, heard: str, survey: dict) -> tuple:
    """(value, status) for one answer. status is 'ok', or 'check: ' and the reason."""
    if not norm(heard):
        return None, "check: no answer heard"
    value, why = None, None
    if q["type"] == "text":
        drop = {norm(w) for w in q.get("drop", [])}
        kept = [w.strip(PUNCT) for w in TAG_RE.sub(" ", heard).split() if norm(w) and norm(w) not in drop]
        value = " ".join(kept) or None
        why = None if value else "nothing left after the dropped words"
    elif q["type"] == "number":
        corrected = after_last(survey.get("correction_words", []), heard)
        used = corrected if corrected is not None and numbers_in(corrected) else heard
        numbers = numbers_in(NONE_RE.sub(" ", fold(used))) or (["0"] if NONE_RE.search(fold(used)) else [])
        distinct = list(dict.fromkeys(int(n) for n in numbers))
        if not distinct:
            why = "no number heard"
        else:
            value = distinct[0]
            if len(distinct) > 1 and corrected is None:
                why = "heard more than one number: " + ", ".join(str(n) for n in distinct)
            elif not q.get("min", 0) <= value <= q.get("max", 10**9):
                why = f"{value} is outside {q.get('min', 0)} to {q.get('max', 10**9)}"
            else:
                why = number_doubt(used) or period_doubt(q, used)
                if why is None and LIMIT_RE.search(norm(used)):
                    why = "heard a limit, like 'less than 10,000', not a number"
                if why is None and GROUPS.search(norm(used)):
                    why = "heard a number of dozens or pairs"
                if why is None and value < 100:
                    why = people_doubt(used)
    elif q["type"] == "choice":
        found, partial = match_options(q["options"], heard)
        if len(found) == 1:
            value = found[0]
            said = next(o["say"] for o in q["options"] if o["value"] == value)
            in_option = any(norm(s) in norm(heard) and NEGATIVES & set(norm(s).split()) for s in said)
            if NEGATIVES & set(NOTHING_ELSE_RE.sub(" ", norm(heard)).split()) and not in_option:
                why = "heard a 'no' or 'not' with the option"
            elif partial:
                why = f"also heard '{partial[0]}', which may be another answer"
            else:
                why = no_longer(heard)
        elif partial and not found:
            why = f"heard '{partial[0]}', which is close to an option but not the same word"
        else:
            why = "heard more than one option: " + ", ".join(found) if found else "none of the options heard"
    elif q["type"] == "yes_no":
        yes = has_phrase(survey.get("yes_words", YES_WORDS), heard)
        no = has_phrase(survey.get("no_words", NO_WORDS), heard)
        value = "yes" if yes and not no else "no" if no and not yes else None
        why = None if value else ("heard both yes and no" if yes else "no yes or no heard")
        if value == "yes":
            why = no_longer(heard)
        elif value == "no" and nothing_there(q, heard):
            why = "the household may have nobody or nothing the question asks about"
    elif q["type"] == "phone":
        corrected = after_last(survey.get("correction_words", []), heard)
        if corrected is not None and any(len(n) == 10 for n in numbers_in(corrected)):
            heard = corrected  # "90000 00001, नहीं नहीं, 90000 00002": the second one
        numbers = numbers_in(heard)
        full = [n for n in numbers if len(n) == 10]
        whole = full[0] if full else "".join(numbers)
        value = whole or None
        if not whole:
            why = "no phone number heard"
        elif len(whole) != 10 or whole[0] not in "6789":
            why = f"heard {len(whole)} digits, not a 10-digit mobile number"
        elif len(set(full)) > 1:
            why = "heard more than one phone number: " + ", ".join(dict.fromkeys(full))
        elif full and any(len(n) > 1 for n in numbers[numbers.index(whole) + 1:] if n != whole):
            why = "heard more digits after the phone number"
        elif NEGATIVES & set(norm(heard).split()):
            why = "heard a 'no' or 'not' with the number"
    if (why is None or why.startswith("heard a 'no'")) and has_phrase(survey.get("unsure_words", []), heard):
        why = "the answer sounds unsure"
    return value, ("ok" if why is None else f"check: {why}")


def fill_interview(survey: dict, doc: dict) -> tuple[dict, list[dict]]:
    """Prisma's segments -> {question id: answer}, and the transcript with enumerator/household labels."""
    segs = sorted(({"start": float(s.get("start_time", 0)), "end": float(s.get("end_time", 0)),
                    "speaker": s.get("speaker_id"), "text": (s.get("text") or "").strip()}
                   for s in doc.get("segments", []) if (s.get("text") or "").strip()), key=lambda s: s["start"])
    questions = survey["questions"]
    # The enumerator is the voice that asks the questions, whichever speaker id Prisma gave them.
    counts: dict = {}
    for seg in segs:
        counts[seg["speaker"]] = counts.get(seg["speaker"], 0) + sum(asks(q, seg["text"]) for q in questions)
    enumerator = max(counts, key=counts.get) if counts else None
    marks, asked = [], set()
    for i, seg in enumerate(segs):
        if seg["speaker"] != enumerator:
            continue
        for q in questions:  # questions can be asked in any order, but each counts once
            if q["id"] not in asked and asks(q, seg["text"]):
                asked.add(q["id"])
                marks.append((i, q))
                break
    answers = {q["id"]: {"value": None, "status": "not asked", "heard": "", "at": None} for q in questions}
    for n, (i, q) in enumerate(marks):
        end = marks[n + 1][0] if n + 1 < len(marks) else len(segs)
        replies = [s for s in segs[i + 1:end] if s["speaker"] != enumerator]
        heard = " ".join(s["text"] for s in replies)
        at = replies[0]["start"] if replies else segs[i]["start"]
        if not replies and "?" in segs[i]["text"]:  # both voices in one segment: the answer follows the question
            heard = segs[i]["text"].split("?", 1)[1].strip()
        value, status = parse_answer(q, heard, survey)
        answers[q["id"]] = {"value": value, "status": status, "heard": heard, "at": round(at, 1)}
    transcript = [{"start": round(s["start"], 1), "end": round(s["end"], 1),
                   "speaker": "enumerator" if s["speaker"] == enumerator else "household", "text": s["text"]}
                  for s in segs]
    return answers, transcript


def stamp(seconds: float | None) -> str:
    return "" if seconds is None else f"{int(seconds // 60):02d}:{int(seconds % 60):02d}"


def shown(value) -> str:
    return "-" if value is None else str(value)


# ---------------------------------------------------------------------------
# fill: new recordings in, one filled questionnaire per household out
# ---------------------------------------------------------------------------

NOT_ASKED = {"value": None, "status": "not asked", "heard": "", "at": None}


def saved_value(item: dict, qid: str) -> str:
    value = item["answers"].get(qid, NOT_ASKED)["value"]
    return "" if value is None else str(value)


def read_corrections(survey: dict, interviews: list[dict], out: Path) -> dict:
    """What the supervisor changed in answers.csv, so rebuilding the file never loses it.

    A cell that differs from what this program last wrote there was changed by hand. Kept in corrections.json."""
    table, kept = out / "answers.csv", out / "corrections.json"
    corrections = load_json(kept) if kept.exists() else {}
    rows, readable = [], True
    if table.exists():
        try:
            with open(table, newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows, readable = list(reader), "household" in (reader.fieldnames or [])
        except UnicodeDecodeError:
            readable = False
    if not readable:
        raise ValueError(f"Can't read your corrections in {table}, so it was not replaced. In Excel, save it as "
                         "'CSV UTF-8 (Comma delimited)', then run again.")
    saved = out / "answers_saved.json"
    before = load_json(saved) if saved.exists() else {
        i["id"]: {q["id"]: saved_value(i, q["id"]) for q in survey["questions"]} for i in interviews}
    heard = {i["id"]: {q["id"]: saved_value(i, q["id"]) for q in survey["questions"]} for i in interviews}
    lost = {name for name in (rows[0] if rows else {}) if name} - {
        "household", "recording", "seconds", "to_check", *(q["id"] for q in survey["questions"])}  # columns added by hand
    for row in rows:
        if row["household"] not in before:  # Excel turns 0141 into 141
            same = [hh for hh in before if hh.lstrip("0") == (row["household"] or "").strip().lstrip("0")]
            if len(same) == 1:
                row["household"] = same[0]
            elif any(isinstance(cell, str) and cell.strip() for cell in row.values()):
                lost.add(f"household {row['household']}")
        for qid, was in before.get(row["household"], {}).items():
            now = (row.get(qid) or "").strip()
            if qid not in row or now == was.strip():
                continue
            if "??" in now and "??" not in was:  # Excel's plain CSV turns Hindi into ?????
                raise ValueError(f"The Hindi in {table} was lost when it was saved, so nothing was changed. In Excel, save it "
                                 "as 'CSV UTF-8 (Comma delimited)'. To start again from the recordings, delete answers.csv; "
                                 "corrections from earlier runs are kept.")
            if re.fullmatch(r"\d(?:\.\d+)?E\+\d+", now):
                print(f"  {row['household']} {qid}: Excel shortened the number to {now}, so it was not kept. Widen the column "
                      "in Excel until every digit shows, type it again and save.")
                continue
            fixed = corrections.setdefault(row["household"], {})
            fixed[qid] = {"value": now, "instead_of": fixed[qid]["instead_of"] if qid in fixed else was}
    for hh, fixed in corrections.items():
        for qid, fix in list(fixed.items()):
            if hh in heard and heard[hh].get(qid) != fix["instead_of"]:  # filled again, and the answer came out different
                print(f"  {hh} {qid}: the recording now gives {shown(heard[hh].get(qid) or None)}, so your earlier correction "
                      f"{fix['value']!r} was dropped. Check it again.")
                del fixed[qid]
            elif fix["value"] == fix["instead_of"]:  # changed back by hand
                del fixed[qid]
    if lost:
        copy = out / f"answers_{time.strftime('%Y-%m-%d_%H%M%S')}.csv"
        shutil.copyfile(table, copy)
        print(f"  Note: answers.csv has something this program can't put back: {', '.join(sorted(lost))}. "
              f"Your file is kept as {copy.name}. Copy any corrections from it by hand.")
    corrections = {hh: fixed for hh, fixed in corrections.items() if fixed}
    if corrections or kept.exists():
        kept.write_text(json.dumps(corrections, ensure_ascii=False, indent=2), encoding="utf-8")
    if corrections:
        print(f"  Kept {sum(map(len, corrections.values()))} answer(s) corrected by hand in answers.csv.")
    return corrections


def write_tables(survey: dict, out: Path) -> tuple[int, int]:
    """answers.csv and review.md from every interview filled so far. Returns (interviews, answers to check)."""
    interviews = [load_json(p) for p in sorted((out / "interviews").glob("*.json"))]
    questions = survey["questions"]
    corrections = read_corrections(survey, interviews, out)
    rows, review, to_check = [], [f"# Answers to check: {survey.get('survey', '')}", "",
                                  "Each row is an answer the program was not sure about. Listen to the recording "
                                  "at the time shown, then correct answers.csv by hand.", ""], 0
    for item in interviews:
        fixed = {qid: fix["value"] for qid, fix in corrections.get(item["id"], {}).items()}
        flagged = [(q, item["answers"].get(q["id"], NOT_ASKED)) for q in questions
                   if item["answers"].get(q["id"], NOT_ASKED)["status"] != "ok" and q["id"] not in fixed]
        to_check += len(flagged)
        row = {"household": item["id"], "recording": item["recording"], "seconds": item["seconds"]}
        row.update({q["id"]: fixed.get(q["id"], saved_value(item, q["id"])) for q in questions})
        row["to_check"] = " ".join(q["id"] for q, _ in flagged)
        rows.append(row)
        if flagged:
            review += [f"## {item['id']} ({item['recording']})", "",
                       "| At | Question | Heard | Saved | Why |", "|---|---|---|---|---|"]
            for q, a in flagged:
                why = a["status"].removeprefix("check: ")
                review.append(f"| {stamp(a['at']) or '-'} | {q.get('label', q['id'])} | {a['heard'] or '-'} | "
                              f"{shown(a['value'])} | {why} |")
            review.append("")
    if not to_check:
        review.append("Nothing to check.")
    with open(out / "answers.csv", "w", newline="", encoding="utf-8-sig") as f:  # -sig: Excel shows Hindi
        writer = csv.DictWriter(f, fieldnames=["household", "recording", "seconds",
                                               *[q["id"] for q in questions], "to_check"])
        writer.writeheader()
        writer.writerows(rows)
    written = {row["household"]: {q["id"]: str(row[q["id"]]) for q in questions} for row in rows}
    (out / "answers_saved.json").write_text(json.dumps(written, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "review.md").write_text("\n".join(review), encoding="utf-8")
    return len(interviews), to_check


def fill(args) -> None:
    survey = load_survey(args.survey)
    folder = args.audio or args.survey.parent / survey.get("recordings", "sample_recordings")
    recordings = find_recordings(folder, args.survey.name)
    synced_file = args.out / "synced.json"
    synced = load_json(synced_file) if synced_file.exists() else {}
    test = "test:" if os.getenv("TIMBRE_DRY_RUN") else ""  # a free test must not make a real run skip the recording
    if test and any(not str(saved).startswith("test:") for saved in synced.values()):
        raise ValueError(f"{args.out} holds real results. Give the free test its own folder, for example --out out/test.")
    new = [r for r in recordings if args.again or synced.get(r["id"]) != test + r["sha1"]]
    print(f"{survey.get('survey', args.survey.stem)}: {len(recordings)} recording(s) in {folder.name}, "
          f"{len(new)} not sent before.")
    for r in recordings:
        state = "new" if r in new else "already filled"
        length = f"{r['seconds']:5.1f}" if r["seconds"] else "    ?"  # only a WAV can be measured before it is sent
        print(f"  {r['path'].name:<14} {length} s  {state}")
    seconds, problems, unmeasured = 0.0, [], []
    if new:
        key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
        config = prisma_config(survey)
        jobs = [{"path": r["path"], "config": config, "rec": r} for r in new]
        (args.out / "interviews").mkdir(parents=True, exist_ok=True)
        jobs_file = args.out / "jobs.json"  # jobs that an earlier run started and never collected
        started = load_json(jobs_file) if jobs_file.exists() and not args.again else {}
        settings = hashlib.sha1(json.dumps(config, sort_keys=True).encode()).hexdigest()
        for job in jobs:
            saved = started.get(job["rec"]["id"], {})
            if saved.get("sha1") == job["rec"]["sha1"] and saved.get("settings") == settings:
                job["job_id"] = saved["job_id"]
                print(f"  {job['path'].name:<14} already sent: collecting it, not paying again")

        def remember(job: dict) -> None:
            r = job["rec"]
            started[r["id"]] = {"job_id": job["job_id"], "sha1": r["sha1"], "settings": settings}
            if not job["job_id"]:
                del started[r["id"]]
            jobs_file.write_text(json.dumps(started, indent=2), encoding="utf-8")

        def finished(job: dict) -> None:  # saved one by one, so a later problem never costs a finished interview
            nonlocal seconds
            r = job["rec"]
            if not r["seconds"] and os.getenv("TIMBRE_DRY_RUN"):  # a free test: nothing was heard, so nothing to measure
                unmeasured.append(r["id"])
            else:
                r["seconds"] = r["seconds"] or float(job["doc"].get("duration_seconds") or 0)  # non-WAV: Prisma's measure
            seconds += r["seconds"]
            answers, transcript = fill_interview(survey, job["doc"])
            item = {"id": r["id"], "recording": r["path"].name, "seconds": round(r["seconds"], 1),
                    "answers": answers, "transcript": transcript}
            (args.out / "interviews" / f"{r['id']}.json").write_text(
                json.dumps(item, ensure_ascii=False, indent=2), encoding="utf-8")
            for q in survey["questions"]:
                a = answers[q["id"]]
                print(f"  {r['id']}  {q['id']:<16} {shown(a['value'])[:24]:<24}  {a['status']}")
            synced[r["id"]] = test + r["sha1"]
            synced_file.write_text(json.dumps(synced, ensure_ascii=False, indent=2), encoding="utf-8")
            job["job_id"] = None  # collected
            remember(job)

        problems = run_jobs(jobs, key, args.poll, args.timeout, finished, remember)
    else:
        args.out.mkdir(parents=True, exist_ok=True)
        print("  Nothing new to send. Add --again to send every recording again.")
    if unmeasured:
        print(f"  The length of {len(unmeasured)} recording(s) can't be measured in a free test, because only WAV files can be. "
              "They are not in the total below: a real run costs more than it says.")
    count, to_check = write_tables(survey, args.out) if (args.out / "interviews").exists() else (0, 0)
    print(f"Saved {count} questionnaire(s) to answers.csv, and {to_check} answer(s) to check to review.md, "
          f"in {args.out}. Prisma audio: {seconds:.1f} s. Billable characters: 0")
    if problems:
        for problem in problems:
            print(f"  NOT FILLED  {problem}")
        raise ValueError(f"{len(problems)} recording(s) were not filled (listed above). The others are saved. "
                         "Run the same command again: it picks up only the ones that are missing.")


# ---------------------------------------------------------------------------
# check: the filled answers against the right ones (free)
# ---------------------------------------------------------------------------

def same(expected, got) -> bool:
    if expected is None or got is None:
        return expected is None and got is None
    if isinstance(expected, (int, float)):
        return str(got).isdigit() and int(got) == expected
    return norm(str(expected)) == norm(str(got))


def check(args) -> None:
    expected = {i["id"]: i["expected"] for i in load_json(args.expected)["interviews"]}
    folder = args.answers
    if not folder.is_dir():
        raise ValueError(f"{folder} is missing. Run fill first.")
    filled = {p.stem: load_json(p) for p in sorted(folder.glob("*.json")) if p.stem in expected}
    if not filled:
        raise ValueError(f"None of the interviews in {folder} are in {args.expected.name}. Run fill on the sample first.")
    right = total = flagged = flagged_wrong = 0
    for hh, item in filled.items():
        wrong = []
        for qid, want in expected[hh].items():
            got = item["answers"].get(qid, {})
            ok = same(want, got.get("value"))
            total += 1
            right += ok
            if got.get("status", "not asked") != "ok":
                flagged += 1
            if not ok:
                wrong.append(f"{qid}: expected {shown(want)}, got {shown(got.get('value'))} ({got.get('status', 'missing')})")
                flagged_wrong += got.get("status", "not asked") != "ok"
        print(f"  {hh}  {len(expected[hh]) - len(wrong)} of {len(expected[hh])} right")
        for line in wrong:
            print(f"      {line}")
    print(f"{right} of {total} answers match {args.expected.name}. {flagged} were flagged for checking; "
          f"{total - right - flagged_wrong} wrong answer(s) were not flagged.")


# ---------------------------------------------------------------------------
# make-sample: voice the sample interviews with Timbre 3, as a phone on a doorstep would record them
# ---------------------------------------------------------------------------

TURN_GAP_S = 0.7  # silence between turns


def noise(n: int, kind: str, rng: random.Random, rate: int) -> list[float]:
    """Background noise with an RMS of 1: hiss (a cheap microphone), wind (gusts) or voices (people nearby)."""
    out, low = [], 0.0
    phase = rng.random() * 6.28
    for i in range(n):
        white = rng.gauss(0, 1)
        if kind == "hiss":
            out.append(white)
            continue
        low = 0.97 * low + 0.03 * white  # low rumble
        t = i / rate
        if kind == "wind":  # gusts that rise and fall every few seconds
            out.append(low * (0.5 + 0.5 * abs(math.sin(6.28 * t / 4.3 + phase))) + 0.1 * white)
        else:  # voices: muffled talk that rises and falls a few times a second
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
    keep_sample(args.out, HERE / "sample_recordings", args.force)
    interviews = load_json(args.sample)["interviews"]
    for item in interviews:  # check every interview before the first paid request
        if set(item["voices"]) != {"enumerator", "respondent"}:
            raise ValueError(f"{item['id']}: 'voices' needs exactly an enumerator and a respondent.")
        for role, voice in item["voices"].items():
            check_voice(voice, f"{item['id']} {role}")
        spec = item.get("noise")
        if spec and (spec.get("kind") not in ("hiss", "wind", "voices") or not 0 <= spec.get("snr_db", -1) <= 40):
            raise ValueError(f"{item['id']}: 'noise' needs kind hiss, wind or voices, and snr_db from 0 to 40.")
        for turn in item["turns"]:
            if turn["speaker"] not in item["voices"]:
                raise ValueError(f"{item['id']}: speaker {turn['speaker']!r} must be enumerator or respondent.")
            check_tags(turn["text"])

    client, rate, billable = TimbreClient(), AUDIO["sample_rate"], 0
    args.out.mkdir(parents=True, exist_ok=True)
    for item in interviews:
        track = array("h", bytes(int(0.6 * rate) * 2))
        for turn in item["turns"]:
            audio = client.synthesize(turn["text"], voice=item["voices"][turn["speaker"]], model=MODEL,
                                      language=item["language"], audio_config=AUDIO)
            billable += len(turn["text"])
            with wave.open(io.BytesIO(audio)) as w:
                if w.getframerate() != rate or w.getsampwidth() != 2:
                    raise ValueError(f"Expected {rate} Hz 16-bit audio, got {w.getframerate()} Hz.")
                clip = array("h", w.readframes(w.getnframes()))
            if turn["speaker"] == "respondent":  # further from the phone than the enumerator holding it
                clip = array("h", (int(s * 0.7) for s in clip))
            track.extend(clip)
            track.extend(array("h", bytes(int(TURN_GAP_S * rate) * 2)))
            print(f"  {item['id']}  {turn['speaker']:<10} {len(clip) / rate:4.1f}s  {turn['text'][:56]}")
        spec = item.get("noise")
        track = add_noise(track, spec, random.Random(item["id"]), rate)
        out = args.out / f"{item['id']}.wav"
        with wave.open(str(out), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(track.tobytes())
        where = f", {spec['kind']} noise at {spec['snr_db']} dB" if spec else ""
        print(f"  -> {out.name}  {len(track) / rate:.1f} s, {rate // 1000} kHz mono{where}")
    print(f"Saved {len(interviews)} interview(s) to {args.out}. Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    m = sub.add_parser("make-sample", help="voice the sample interviews with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_interviews.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_recordings")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")

    f = sub.add_parser("fill", help="send new recordings to Prisma and fill one questionnaire per household")
    f.add_argument("--survey", type=Path, default=HERE / "survey.json")
    f.add_argument("--audio", type=Path, help="folder with the recordings (default: 'recordings' in survey.json)")
    f.add_argument("--out", type=Path, default=HERE / "out" / "survey")
    f.add_argument("--again", action="store_true", help="send every recording again, not just new ones")
    f.add_argument("--poll", type=float, default=10, help="seconds between status checks")
    f.add_argument("--timeout", type=float, default=900, help="give up waiting after this many seconds")

    c = sub.add_parser("check", help="compare the filled answers with the right ones (free)")
    c.add_argument("--answers", type=Path, default=HERE / "out" / "survey" / "interviews")
    c.add_argument("--expected", type=Path, default=HERE / "sample_interviews.json")

    args = parser.parse_args()
    {"make-sample": make_sample, "fill": fill, "check": check}[args.command](args)


if __name__ == "__main__":
    run(main)
