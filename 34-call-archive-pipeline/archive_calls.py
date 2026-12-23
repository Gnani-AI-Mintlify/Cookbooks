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
PLUS_PART = {fold("साढ़े"): 0.5, fold("साढे"): 0.5, fold("सवा"): 0.25, fold("पौने"): -0.25}  # साढ़े तीन हज़ार = 3,500
REPEAT = {"double": 2, "triple": 3, fold("डबल"): 2, fold("ट्रिपल"): 3}
CURRENCY = {fold(w) for w in ("रुपये", "रुपए", "रुपया", "रुपयों", "रूपये", "रूपए", "रुपीज़", "rupees", "rupee", "rs", "inr")}
DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
DIGITS_RE = re.compile(r"₹?(\d[\d,]*)(?:/-)?")
PUNCT = ".,!?;:।\"'()[]{}…–—"
SENTENCE_END = set(".?!।")


def word_kind(core: str) -> tuple[str, float] | None:
    """What a single word is, if it is part of a number."""
    key = fold(core)
    digits = DIGITS_RE.fullmatch(key.translate(DEVANAGARI_DIGITS))
    if digits:
        return "digits", int(digits.group(1).replace(",", ""))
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


def ends_run(word: dict, nxt: dict) -> bool:
    """A full stop ends a number. A comma does too, except between single digits read out one by one."""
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
    """'98220-14567' and '982201। 4567' become one number, so a mobile, Aadhaar or card number is still recognised.

    Only lengths those numbers have are joined, so two amounts said one after the other stay apart."""
    def join(match) -> str:
        digits, sizes = re.sub(r"\D", "", match[0]), [len(g) for g in re.findall(r"\d+", match[0])]
        if DATE_RE.search(match[0]) or MONEY_NEXT_RE.match(text, match.end()):
            return match[0]
        if re.search(r"[.।,]", match[0]) and all(g.endswith("00") for g in re.findall(r"\d+", match[0])):
            return match[0]  # "60000, 50000" is two amounts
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
    tokens = text.split()
    parsed = []
    for tok in tokens:
        core = tok.strip(PUNCT)
        lead = tok[:len(tok) - len(tok.lstrip(PUNCT))]
        trail = tok[len(tok.rstrip(PUNCT)):]
        kind = word_kind(core) if core else None
        parsed.append({"tok": tok, "core": core, "lead": lead, "trail": trail, "key": fold(core),
                       "kind": kind})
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
        run = [(p["kind"][0], p["kind"][1], p["key"], p["core"]) for p in parsed[i:j + 1]]
        has_mult = any(w[0] in ("mult", "frac", "half") for w in run)
        pieces, current = [], []
        for w in run:  # 'दो पच्चीस हज़ार' is two numbers: a unit straight after a unit starts a new one
            if (has_mult and current and w[0] in ("unit", "digits") and current[-1][0] in ("unit", "digits")
                    and not is_compound(current[-1], w)
                    # 'पाँच हज़ार 9822014567': an amount, then a phone number
                    or has_mult and current and w[0] == "digits" and len(re.sub(r"\D", "", w[3])) >= 9):
                pieces.append(current)
                current = []
            current.append(w)
        pieces.append(current)
        before = parsed[i - 1]["key"] if i > 0 else ""
        after = parsed[j + 1]["key"] if j + 1 < len(parsed) else ""
        for n, piece in enumerate(pieces):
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
                money = False  # nobody says a nine-digit amount digit by digit: "5000 रुपये 98220..." is a phone number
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
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.\w+")
# Transcripts often space an email out or spell it: "sunita @ gmail.com", "sunita at the rate gmail dot com".
SPACED_EMAIL_RE = re.compile(r"([\w.+-]+) ?(?:@|at the rate|at) ?([\w-]+)((?: ?(?:\.|dot) ?(?:com|in|co|org|net|edu|gov|io))+)(?![\w])",
                             re.IGNORECASE)
PINCODE_WORDS = {fold(w) for w in ("कोड", "code", "pincode", "पिनकोड")}


def join_emails(text: str) -> str:
    """Write a spaced-out or spoken email as one word, so it is masked like any other email."""
    return SPACED_EMAIL_RE.sub(lambda m: f"{m[1]}@{m[2]}" + re.sub(r" ?(?:\.|dot) ?", ".", m[3], flags=re.I), text)


def near(words: list[str], index: int, vocabulary: set[str], span: int = 8) -> bool:
    return any(fold(w.strip(PUNCT)) in vocabulary for w in words[max(0, index - span):index])


def mask_kind(digits: str, words: list[str], index: int, asked: str = "") -> str | None:
    """Which kind of personal number this is, or None for a number that can stay.

    asked is the turn before, so after "OTP बताइए" a bare "4821" is still an OTP."""
    after = words[index + 1] if index + 1 < len(words) else ""
    year = re.fullmatch(r"(?:19|20)\d\d", digits) and after in ("में", "से", "साल", "के")
    if not digits.endswith("000") and not year:  # "मुझे 5000 भेजने हैं" doesn't answer "OTP बताइए"
        before = asked.split()[-12:]
        words, index = before + words, index + len(before)
    if len(digits) == 6 and near(words, index, PINCODE_WORDS, 3):
        return "PINCODE"
    if near(words, index, OTP_WORDS, 6) and 4 <= len(digits) <= 8:
        return "OTP"
    if len(digits) >= 9 and near(words, index, ACCOUNT_WORDS):
        return "ACCOUNT"
    if len(digits) == 12:  # not said after "account", so most likely an Aadhaar number
        return "AADHAAR"
    if len(digits) in (15, 16):
        return "CARD"
    if len(digits) == 10 and digits[0] in "6789":
        return "PHONE"
    if len(digits) >= 6:
        return "NUMBER"  # some other long number: mask it rather than guess
    return None


def process_turn(text: str, names: set[str], asked: str = "") -> dict:
    """Digits for numbers, then amounts, account numbers and masking. Nothing leaves your computer."""
    words, numbers = to_digits(join_split_digits(join_emails(text)))
    amounts, accounts, masked = [], [], []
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
            words[i] = w.replace(core, f"[{kind}]")
            masked.append(kind)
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


def run_jobs(jobs: list[dict], key: str, poll: float, timeout: float) -> None:
    """Upload and start every file, then poll until each job finishes. Adds 'doc' to each job."""
    for job in jobs:
        with open(job["path"], "rb") as f:
            made = prisma("post", BATCH_URL, key, files=[
                ("config", (None, json.dumps(job["config"], ensure_ascii=False), "application/json")),
                ("files", (job["path"].name, f.read())),  # the extension tells Prisma the format
            ])
        job["job_id"] = made["job_id"]
        prisma("post", f"{BATCH_URL}/{job['job_id']}/start", key)  # a job does nothing until it is started
    print(f"  Waiting for {len(jobs)} Prisma job(s)...")
    began, waiting = time.monotonic(), list(jobs)
    while waiting:
        for job in list(waiting):
            status = prisma("get", f"{BATCH_URL}/{job['job_id']}", key)["status"]
            if status in DONE:
                files = prisma("get", f"{BATCH_URL}/{job['job_id']}/files", key)["data"]
                if not files or files[0]["status"] != "COMPLETED":
                    detail = files[0].get("error_message") if files else "no files in the job"
                    raise ValueError(f"Prisma could not transcribe {job['path'].name} ({status}): {detail}")
                job["doc"] = prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour
                waiting.remove(job)
        if waiting:
            if time.monotonic() - began > timeout:
                raise ValueError(f"{len(waiting)} Prisma job(s) still running after {timeout:.0f}s. Run it again later.")
            time.sleep(poll)  # the docs ask for 10 s or more between polls
    print(f"  {len(jobs)} job(s) finished in {time.monotonic() - began:.0f}s")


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


def transcribe_calls(settings: dict, setting_names: list[str], key: str, poll: float, timeout: float,
                     keep_raw: Path | None = None) -> tuple[dict, float]:
    """Send every call under each setting. Returns {setting: {call_id: turns}} and the Prisma seconds."""
    seconds, jobs = 0.0, []
    with tempfile.TemporaryDirectory() as tmp:
        for call in settings["calls"]:
            parts = split_channels(call, Path(tmp))
            layout = (f"stereo: {call['roles'][0]} left, {call['roles'][1]} right" if call["stereo"]
                      else "mono: Prisma tells the voices apart")
            length = call.get("seconds") or 0
            print(f"  {call['path'].name:<14} {length:5.1f} s  {layout}")
            for name in setting_names:
                for role, path, secs in parts:
                    config = prisma_config(settings, call, role == "mixed", **SETTINGS[name])
                    jobs.append({"setting": name, "call": call, "role": role, "path": path, "config": config,
                                 "seconds": secs})
        run_jobs(jobs, key, poll, timeout)
    for job in jobs:  # Prisma bills the length of every file it hears; for non-WAV files, take its own measure
        job["seconds"] = job["seconds"] or float(job["doc"].get("duration_seconds") or 0)
        job["call"].setdefault("seconds", job["seconds"])
        seconds += job["seconds"]
    results: dict = {name: {} for name in setting_names}
    for name in setting_names:
        for call in settings["calls"]:
            parts = [j for j in jobs if j["setting"] == name and j["call"] is call]
            results[name][call["id"]] = to_turns(call, parts)
            if keep_raw:
                keep_raw.mkdir(parents=True, exist_ok=True)
                for j in parts:
                    (keep_raw / f"{j['call']['id']}_{j['role']}.json").write_text(
                        json.dumps(j["doc"], ensure_ascii=False, indent=2), encoding="utf-8")
    return results, seconds


def stamp(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{int(seconds % 60):02d}"


def name_set(call: dict) -> set[str]:
    return {fold(part) for name in call.get("names", []) for part in name.split()}


# ---------------------------------------------------------------------------
# archive: transcripts in, searchable JSONL out
# ---------------------------------------------------------------------------

def archive(args) -> None:
    settings = load_calls(args.calls, args.audio)
    key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
    print(f"Archiving {len(settings['calls'])} call(s) from {settings['folder'].name} "
          f"(format {settings.get('format', 'codemix')}, keyterms on, denoise on):")
    results, seconds = transcribe_calls(settings, ["both"], key, args.poll, args.timeout,
                                        args.out / "raw" if args.keep_raw else None)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "transcripts").mkdir(exist_ok=True)
    lines, summary = [], []
    for call in settings["calls"]:
        names = name_set(call)
        md = [f"# {call['id']}", "", f"{settings.get('bank', '')}. Transcribed by Prisma; personal details masked. "
              "Check against the recording before you rely on it.", ""]
        found = {"amounts": [], "account_last4": [], "masked": []}
        turns = results["both"][call["id"]]
        for n, turn in enumerate(turns, 1):
            done = process_turn(turn["text"], names, turns[n - 2]["text"] if n > 1 else "")
            line = {"call_id": call["id"], "turn": n, "start": round(turn["start"], 2), "end": round(turn["end"], 2),
                    "speaker": turn["speaker"], "language": turn["language"] or call["language_code"], **done}
            lines.append(line)
            for field in found:
                found[field] += done[field]
            md.append(f"**[{stamp(turn['start'])}] {turn['speaker']}:** {done['text']}")
            md.append("")
            print(f"  {call['id']}  {stamp(turn['start'])}  {turn['speaker']:<9} {done['text'][:70]}")
        counts = {k: found["masked"].count(k) for k in dict.fromkeys(found["masked"])}
        masked = ", ".join(f"{k} {v}" for k, v in counts.items()) or "nothing"
        amounts = ", ".join(str(a) for a in dict.fromkeys(found["amounts"])) or "none"
        accounts = ", ".join(dict.fromkeys(found["account_last4"])) or "none"
        print(f"  {call['id']}  amounts {amounts} | account ending {accounts} | masked {masked}")
        summary.append({"call_id": call["id"], "seconds": round(call.get("seconds", 0), 1),
                        "turns": len(results["both"][call["id"]]), "amounts": " ".join(str(a) for a in dict.fromkeys(found["amounts"])),
                        "account_last4": " ".join(dict.fromkeys(found["account_last4"])),
                        "masked": " ".join(f"{k}:{v}" for k, v in counts.items())})
        (args.out / "transcripts" / f"{call['id']}.md").write_text("\n".join(md), encoding="utf-8")
    with open(args.out / "archive.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(line, ensure_ascii=False) + "\n" for line in lines)
    with open(args.out / "calls.csv", "w", newline="", encoding="utf-8-sig") as f:  # -sig: Excel shows Hindi
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    print(f"Saved archive.jsonl ({len(lines)} lines), calls.csv and {len(summary)} transcript(s) to {args.out}. "
          f"Prisma audio: {seconds:.1f} s. Billable characters: 0")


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
    results, seconds = transcribe_calls(settings, names, key, args.poll, args.timeout)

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
            done = [process_turn(text, name_set(call), before) for text, before in zip(said, ["", *said])]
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
