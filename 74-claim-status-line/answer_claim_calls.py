"""Insurance claim status voice bot: hears the claim number in Hindi or English, checks the caller, says the status.

See which digits the program finds in a sentence (free, no key):
    python3 answer_claim_calls.py digits "six one nine four, double five, two eight"
Make the sample callers once (Timbre 3 voices two made-up callers):
    python3 answer_claim_calls.py make-sample
Answer the calls: Prisma hears each turn, Evon asks for the lookup, Timbre 3 speaks the reply:
    python3 answer_claim_calls.py answer
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import string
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

RATE = 24000  # callers and replies share it, so a whole call joins into one file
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

NUMBER_LENGTH = 8  # digits in a claim number
CHECK_LENGTH = 4  # digits of the registered mobile number used as the second check
MAX_FAILED_CHECKS = 2  # then a person takes over, so nobody can keep guessing
MAX_LOST = 3  # turns in a row the bot didn't understand, then a person takes over
HELPLINE = "155255"  # Bima Bharosa, IRDAI's grievance portal: https://bimabharosa.irdai.gov.in/Home/CallCenter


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


def shown(text: str) -> str:
    """A spoken line as printed on screen: without the audio tags."""
    return " ".join(TAG_RE.sub("", text).split())


# ---------------------------------------------------------------------------
# Numbers, by fixed rules. No digit, amount or date is ever written by an AI model.
# ---------------------------------------------------------------------------
HINDI_0_99 = [
    "शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ",
    "दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस",
    "बीस", "इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस",
    "तीस", "इकतीस", "बत्तीस", "तैंतीस", "चौंतीस", "पैंतीस", "छत्तीस", "सैंतीस", "अड़तीस", "उनतालीस",
    "चालीस", "इकतालीस", "बयालीस", "तैंतालीस", "चवालीस", "पैंतालीस", "छियालीस", "सैंतालीस", "अड़तालीस", "उनचास",
    "पचास", "इक्यावन", "बावन", "तिरपन", "चौवन", "पचपन", "छप्पन", "सत्तावन", "अट्ठावन", "उनसठ",
    "साठ", "इकसठ", "बासठ", "तिरसठ", "चौंसठ", "पैंसठ", "छियासठ", "सड़सठ", "अड़सठ", "उनहत्तर",
    "सत्तर", "इकहत्तर", "बहत्तर", "तिहत्तर", "चौहत्तर", "पचहत्तर", "छिहत्तर", "सतहत्तर", "अठहत्तर", "उनासी",
    "अस्सी", "इक्यासी", "बयासी", "तिरासी", "चौरासी", "पचासी", "छियासी", "सत्तासी", "अट्ठासी", "नवासी",
    "नब्बे", "इक्यानवे", "बानवे", "तिरानवे", "चौरानवे", "पचानवे", "छियानवे", "सत्तानवे", "अट्ठानवे", "निन्यानवे",
]
ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
        "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
# Other spellings of the same digits. A word that isn't here only means the bot asks again.
OTHER_SPELLINGS = {"o": 0, "oh": 0, "ज़ीरो": 0, "जीरो": 0, "सिफ़र": 0, "छः": 6, "छे": 6, "छै": 6, "पन्द्रह": 15,
                   "वन": 1, "टू": 2, "थ्री": 3, "फोर": 4, "फ़ाइव": 5, "फाइव": 5, "सिक्स": 6, "सेवन": 7, "एट": 8, "ऐट": 8,
                   "नाइन": 9}
REPEATS = {"double": 2, "डबल": 2, "डबुल": 2, "triple": 3, "ट्रिपल": 3, "ट्रिपिल": 3}
MONTHS = {
    "hi-IN": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"],
    "en-IN": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
              "November", "December"],
}


def plain(text: str) -> str:
    """One spelling for what people and Prisma write in several ways: nukta dots, nasal marks, Hindi digits."""
    text = unicodedata.normalize("NFD", text.lower()).replace("\u093c", "").replace("\u0901", "\u0902")
    text = re.sub("[\u200b-\u200d]", "", text).replace("छ:", "छः").replace("’", "'")
    return text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))


def words_of(text: str) -> list[str]:
    return re.findall(r"\d|[\u0900-\u0963]+|[a-z']+", plain(text))


DIGIT_WORDS = {plain(w): str(n) for n, w in enumerate(HINDI_0_99)} | {w: str(n) for n, w in enumerate(ONES)} \
    | {plain(w): str(n) for w, n in OTHER_SPELLINGS.items()}
TENS_WORDS = {w: n for n, w in enumerate(TENS) if w}
REPEAT_WORDS = {plain(w): n for w, n in REPEATS.items()}
# "बता दो" is "please tell me", not "tell 2".
NOT_TWO = {plain(w) for w in "बता कर दे भेज सुना करा दिला बोल".split()}


def heard_digits(text: str) -> str:
    """Every digit in what the caller said, in order: 'डबल सात, एक' is 771, 'forty five oh two' is 4502."""
    words, digits, times, i = words_of(text), "", 1, 0
    while i < len(words):
        word = words[i]
        found = word if word.isdigit() else DIGIT_WORDS.get(word, "")
        if word == "दो" and i and words[i - 1] in NOT_TWO:
            found = ""
        if word in TENS_WORDS:  # "forty five" is 45, "forty" alone is 40
            unit = DIGIT_WORDS.get(words[i + 1], "") if i + 1 < len(words) and words[i + 1] in ONES[1:10] else ""
            found, i = f"{TENS_WORDS[word]}{unit or 0}", i + bool(unit)
        if word in REPEAT_WORDS:
            times = REPEAT_WORDS[word]
        else:
            digits += found[:1] * times + found[1:]  # "double five" repeats the next digit
            times = 1
        i += 1
    return digits


def in_order(digits: str, heard: str) -> bool:
    """True if every digit was said, in this order. Extra digits may lie between them."""
    rest = iter(heard)
    return all(d in rest for d in digits)


def number_words(n: int, code: str) -> str:
    """42650 -> 'forty two thousand six hundred fifty' or 'बयालीस हज़ार छह सौ पचास'. Up to 99,99,999."""
    if not 0 <= n <= 9999999:
        raise ValueError(f"Can't say {n} in words. Use a whole number from 0 to 9999999.")
    hindi = code == "hi-IN"

    def small(x: int) -> str:
        if hindi:
            return HINDI_0_99[x]
        return ONES[x] if x < 20 else f"{TENS[x // 10]} {ONES[x % 10]}" if x % 10 else TENS[x // 10]

    lakhs, thousands, hundreds, units = n // 100000, n // 1000 % 100, n // 100 % 10, n % 100
    parts = []
    for amount, hindi_word, english_word in ((lakhs, "लाख", "lakh"), (thousands, "हज़ार", "thousand"),
                                             (hundreds, "सौ", "hundred")):
        if amount:
            parts.append(f"{small(amount)} {hindi_word if hindi else english_word}")
    if units or not parts:
        parts.append(small(units))
    return " ".join(parts)


def digit_words(digits: str, code: str) -> str:
    """'45827713' -> 'चार पाँच आठ दो, सात सात एक तीन': groups of four or fewer, easy to check by ear."""
    names = HINDI_0_99 if code == "hi-IN" else ONES
    size = 4 if len(digits) % 4 == 0 else 3
    groups = [digits[i:i + size] for i in range(0, len(digits), size)]
    return ", ".join(" ".join(names[int(d)] for d in group) for group in groups)


def date_words(value: str, code: str, today: dt.date) -> str:
    """'2026-12-09' -> 'nine December'. In any other year the year is said too: 'nine December twenty twenty six'."""
    day = dt.date.fromisoformat(value)
    words = f"{number_words(day.day, code)} {MONTHS[code][day.month - 1]}"
    if day.year == today.year:
        return words
    if code == "hi-IN":
        return f"{words} {number_words(day.year, code)}"
    century, rest = divmod(day.year, 100)
    if rest < 10:  # 2005 is "two thousand five"
        return f"{words} {number_words(day.year, code)}"
    return f"{words} {number_words(century, code)} {number_words(rest, code)}"


# ---------------------------------------------------------------------------
# The claims and the sentences: read and checked before anything is paid for
# ---------------------------------------------------------------------------
LINES = ("greeting", "ask_number", "read_back", "ask_check", "no_match", "not_heard", "ask_more", "no_promise",
         "complaint", "anything_else", "person", "goodbye")
STATUSES = ("received", "documents_needed", "survey", "under_review", "paid", "not_approved")
FINAL = ("paid", "not_approved")  # already decided: "will I get the money?" is answered with the decision
# What the program can fill in. The words in the first list must be there, or the caller misses a fact.
FILL_IN = {"read_back": (["number"], []), "complaint": (["helpline"], []),
           "status paid": (["amount", "updated"], ["received"]), "status documents_needed": (["documents"], ["received", "updated"])}
SAYS_AI = re.compile(r"\bAI\b|एआई|ए आई")
DENIES_AI = re.compile(r"\bnot (?:\w+ ){0,3}AI\b|(?:एआई|ए आई|\bAI)(?: असिस्टेंट)?(?: से)? नहीं", re.I)
# A promise is one sentence with an outcome in it (money, approval) and something that says it is still to come.
OUTCOME = re.compile(plain(
    r"\b(?:money|payment|paid|pay|amount|rupees|cash|refund\w*|settle\w*|approv\w+|reimburse\w*|credited|payout|"
    r"claim (?:will|shall|is going|is sure|should|gets|can expect))\b|पैसे|पैसा|रकम|राशि|भुगतान|पेमेंट|रुपये|रुपए|मंज़ूर|मंजूरी|सेटल|"
    r"क्लेम (?:पास|हो)|अप्रूव"))
STILL_TO_COME = re.compile(plain(
    r"\b(?:will|shall|going to|gonna|soon|shortly|expect\w*|guarantee\w*|definitely|certainly|surely|should|tomorrow|"
    r"on (?:its|the) way|about to|next (?:week|month)|within|in (?:a |the )?(?:next |few |\w+ )?(?:hours?|days?|weeks?|months?))\b|'ll\b|"
    r"जल्द|जल्दी|गारंटी|पक्का|ज़रूर|अगले|दिन में|दिनों में|दिन के अंदर|हफ़्ते|वाला है|वाले हैं|वाली है|"
    r"(?:ेगा|ेगी|ेंगे|ेंगी|ोगा|ोगी|ोंगे|एगा|एगी|एंगे|एंगी|येगा|येगी|येंगे)(?![\u0900-\u0963])"))
# "I can't say whether the claim will be settled" is the opposite of a promise.
CANT_SAY = re.compile(plain(r"\b(?:can't|cannot|can not|don't know)\b|नहीं (?:बता|कह) सक|पता नहीं"))


def promise_in(text: str) -> str:
    """The first sentence that says what will happen to a claim or its money, or ''."""
    for sentence in re.split(r"[।.!?]|<[^<>]+>", text):
        words = plain(sentence)
        if OUTCOME.search(words) and STILL_TO_COME.search(words) and not CANT_SAY.search(words):
            return sentence.strip()
    return ""


def check_fill_in(name: str, text: str, where: str) -> None:
    """Refuse a sentence that lost its {amount}, or has a word in brackets that nothing will fill in."""
    must, may = FILL_IN.get(name, ([], ["received", "updated"] if name.startswith("status ") else []))
    try:
        found = [field + (f":{spec}" if spec else "") + (f"!{change}" if change else "")
                 for _, field, spec, change in string.Formatter().parse(text) if field is not None]
    except ValueError:
        raise ValueError(f"{where} has a curly bracket without its pair.") from None
    for field in must:
        if field not in found:
            raise ValueError(f"{where} must contain {{{field}}}, so the caller hears it.")
    for field in found:
        if field not in must + may:
            raise ValueError(f"{where} has {{{field}}}, which the program can't fill in there.")


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))  # -sig: PowerShell and Notepad can add a hidden mark
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} is not valid JSON: {err}") from None
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8. Open it in Notepad, choose Save as, "
                         "and pick UTF-8 under Encoding.") from None
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}, like the file that came with this cookbook.")
    return data


def load_lines(path: Path) -> dict:
    lines = load_json(path)
    for code, lang in lines["languages"].items():
        if code not in MONTHS:
            raise ValueError(f"{code} in {path.name} is not ready to use. This program can say numbers in "
                             f"{' and '.join(MONTHS)} only.")
        check_voice(lang["voice"], f"{path.name}, {code}")
        for kind, group, names in (("", lang, LINES), ("status ", lang["status"], STATUSES),
                                   ("next_step ", lang["next_step"], STATUSES)):
            missing = [n for n in names if not str(group.get(n, "")).strip()]
            if missing:  # a caller must never get silence because one sentence is missing
                raise ValueError(f"{code} in {path.name} has no text for: {', '.join(missing)}.")
            for name in names:
                check_tags(group[name])
                where = f"The {code} line '{kind}{name}' in {path.name}"
                check_fill_in(kind + name, group[name], where)
                if found := promise_in(group[name]):
                    raise ValueError(f"{where} sounds like a promise ('{found}'). Say what has happened, not what will.")
        greeting = lang["greeting"]
        if not SAYS_AI.search(greeting) or DENIES_AI.search(greeting):
            raise ValueError(f"The {code} greeting in {path.name} must tell the caller they are talking to an AI, "
                             "for example \"I am an AI assistant\" or \"मैं एक एआई असिस्टेंट हूँ\".")
    if lines["fallback_language"] not in lines["languages"]:
        raise ValueError(f"fallback_language in {path.name} must be one of: {', '.join(lines['languages'])}.")
    return lines


def load_claims(path: Path, lines: dict, today: dt.date) -> dict:
    """Read claims.json and build every sentence once, so a mistake shows up now and not during a call."""
    claims: dict[str, dict] = {}
    for claim in load_json(path)["claims"]:
        number = claim["claim_number"]
        for field, length in (("claim_number", NUMBER_LENGTH), ("mobile_last4", CHECK_LENGTH)):
            if not re.fullmatch(rf"[0-9]{{{length}}}", str(claim[field])) or not isinstance(claim[field], str):
                raise ValueError(f"{field} {claim[field]!r} in {path.name} must be {length} digits inside quotes.")
        if number in claims:
            raise ValueError(f"Claim {number} is in {path.name} twice. Keep one.")
        if claim["status"] not in STATUSES:
            raise ValueError(f"Claim {number}: unknown status '{claim['status']}'. Use one of: {', '.join(STATUSES)}.")
        if claim["kind"] not in ("health", "motor", "other"):
            raise ValueError(f"Claim {number}: kind must be health, motor or other.")
        if claim["status"] == "documents_needed":
            if not claim.get("documents"):
                raise ValueError(f"Claim {number}: list at least one entry in documents.")
            if claim["kind"] == "health":  # IRDAI master circular of 5 Sep 2024, health part, para 3(iii)3
                raise ValueError(f"Claim {number}: IRDAI says the insurer collects health claim documents from the "
                                 "hospital, not from the policyholder. Use another status.")
            for code, lang in lines["languages"].items():
                for document in claim["documents"]:
                    if document not in lang["documents"]:
                        raise ValueError(f"Claim {number}: '{document}' has no name in the {code} documents list.")
        if claim["status"] == "paid" and (type(claim.get("amount_rupees")) is not int or claim["amount_rupees"] < 1):
            raise ValueError(f"Claim {number}: amount_rupees must be a whole number above 0, without quotes.")
        for field in ("received_on", "updated_on"):
            try:
                dt.date.fromisoformat(claim[field])
            except (TypeError, ValueError):
                raise ValueError(f"Claim {number}: {field} must be a date like 2026-12-09.") from None
        for code, lang in lines["languages"].items():
            status_line(claim, lang, code, today)
        claims[number] = claim
    if not claims:
        raise ValueError(f"{path.name} has no claims. Add at least one.")
    return claims


def what_happened(claim: dict, lang: dict, code: str, today: dt.date) -> str:
    """The status sentence. Every fact in it comes from claims.json."""
    joiner = " और " if code == "hi-IN" else " and "
    facts = {"received": date_words(claim["received_on"], code, today),
             "updated": date_words(claim["updated_on"], code, today),
             "documents": joiner.join(lang["documents"][d] for d in claim.get("documents", [])),
             "amount": number_words(claim.get("amount_rupees", 0), code)}
    return lang["status"][claim["status"]].format(**facts)


def status_line(claim: dict, lang: dict, code: str, today: dt.date) -> str:
    """What happened, then the next step."""
    return f"{what_happened(claim, lang, code, today)} {lang['next_step'][claim['status']]}"


# ---------------------------------------------------------------------------
# One call: what to say next. No AI model and no network in here.
# ---------------------------------------------------------------------------
def word_test(words: str):
    """A test for any of these words or phrases, in the plain spelling, as whole words."""
    choices = "|".join(re.escape(plain(w)) for w in words.split("|"))
    pattern = re.compile(rf"(?<![\w\u0900-\u0963])(?:{choices})(?![\w\u0900-\u0963])")
    return lambda text: bool(pattern.search(plain(text)))


said_yes = word_test("yes|yeah|yep|right|correct|ok|okay|sure|हाँ|हां|जी|सही|ठीक|बिल्कुल|करेक्ट|यस|राइट")
said_no = word_test("no|nope|not|never|isn't|isnt|don't|dont|didn't|didnt|can't|cant|cannot|couldn't|couldnt|haven't|havent|"
                    "hasn't|hasnt|won't|wont|doesn't|doesnt|wasn't|wasnt|wrong|incorrect|नहीं|नही|मत|गलत|ग़लत|नो|नॉट|रॉन्ग")
has_more = word_test("but|question|how|what|when|why|where|which|who|help|wait|problem|लेकिन|पर|मगर|सवाल|पूछना|कैसे|क्या|"
                     "कब|क्यों|कहाँ|कौन|कितना|कितने|मदद|रुकिए|रुको|दिक्कत|परेशानी|हेल्प|प्रॉब्लम")
to_change = word_test("change|fix|correct it|correction|बदलना|बदलो|बदलिए|सही करना|सही कीजिए|सही करो|ठीक करना|ठीक कीजिए|ठीक करो")
about_mobile = word_test("mobile|phone|मोबाइल|फ़ोन|फोन")
about_claim = word_test("claim|क्लेम|claim number|पहले वाला")
asks_again = word_test("repeat|say that again|say it again|say again|once again|one more time|come again|pardon|what did you say|"
                       "दोबारा|दुबारा|फिर से|एक बार और|रिपीट|क्या कहा|क्या बोला|क्या बोले|क्या बोली")
about_hearing = word_test("understand|understood|hear|heard|clear|get that|get it|get you|follow|sure|know|idea|"
                          "समझ|समझा|समझी|सुनाई|सुना|सुन|आवाज़|आवाज|साफ़|क्लियर|पता|मालूम")
unclear = word_test("unclear|confused|confusing|कन्फ्यूज़|कन्फ्यूज")
names_person = word_test("agent|person|human|someone|somebody|operator|representative|executive|"
                         "एजेंट|एजेन्ट|इंसान|इन्सान|आदमी|ऑपरेटर|अधिकारी|कस्टमर केयर|किसी से")
wants_talk = word_test("talk|speak|connect|transfer|give me|want|need|get me|बात|मिलाइए|मिलाओ|जोड़िए|ट्रांसफर|चाहिए|कनेक्ट")
NO_PERSON = re.compile(plain(r"\b(?:don't|dont|do not|no need)\b.*\b(?:agent|person|human|someone|somebody)\b"
                             r"|(?:एजेंट|इंसान|किसी से)(?: से)?(?: बात)? (?:नहीं|मत)"))

# A goodbye is a sentence with nothing in it but these phrases. "समझ नहीं आया" and "no idea" have other words
# left over, so they never end a call.
HANG_UP = plain(r"\b(?:good ?bye|bye(?: bye)?)\b|अलविदा|बाय(?: बाय)?|(?:फ़ोन )?रखत[ाी] हूँ")
THANKS = plain(r"\b(?:thank you|thanks)(?: (?:so|very) much| a lot| again)?(?: for (?:your|the) (?:help|call|time))?\b|धन्यवाद|शुक्रिया|(?:थैंक यू|थैंक्यू|थैंक्स)"
               r"(?: (?:सो|वेरी) मच)?|नमस्ते|नमस्कार")
ALL_DONE = plain(r"\bthat(?:'s| is|s| will be|'ll be) (?:all|it)(?: for (?:now|today))?\b|\bnothing(?: else| more)?\b|"
                 r"\bno (?:more|other) questions?\b|\bi'?m (?:good|done|fine)\b|\bhave a (?:nice|good|great) day\b|"
                 r"(?:और )?कुछ (?:और )?नहीं(?: (?:पूछना|चाहिए|जानना)(?: है)?)?|(?:और )?नहीं पूछना(?: है)?|"
                 r"(?:बस )?इतना ही(?: था| है)?|बस")
PLAIN_NO = plain(r"\b(?:no|nope)\b|नहीं|नही|नो")
FILLER = plain(r"\b(?:ok|okay|alright|all right|fine|great|yes|yeah|and|then|so|now|sir|madam|ma'am)\b|"
               r"ठीक है|ओके|अच्छा|जी|हाँ|तो|फिर|चलिए|चलो|सर|मैडम|आपका|बहुत|बताने के लिए|मदद के लिए|कॉल के लिए")


def left_after(text: str, *phrases: str) -> str:
    """What is left of a sentence when these phrases are taken out as whole words. '|' marks each gap."""
    words = " ".join(words_of(text))
    for phrase in phrases:
        words = re.sub(rf"(?<![\w\u0900-\u0963])(?:{phrase})(?![\w\u0900-\u0963])", "|", words)
    return words


def is_goodbye(text: str, wants: str) -> bool:
    """A clear end to the call, or a plain 'no' to 'anything else?'. Anything else keeps the caller on the line."""
    if "?" in text or heard_digits(text):
        return False
    ending = left_after(text, HANG_UP, THANKS, ALL_DONE, PLAIN_NO)
    if "|" not in ending:
        return False
    if not re.search(r"[^\s|]", left_after(text, HANG_UP, THANKS, ALL_DONE, PLAIN_NO, FILLER).replace("'", "")):
        return True
    # "I will send the bill then, thank you": only with Evon's agreement, a polite ending and nothing negative in it.
    rest = left_after(text, HANG_UP, THANKS)
    return wants == "goodbye" and rest.rstrip().endswith("|") and not said_no(rest) and not has_more(rest) \
        and not re.search(plain(r"\bnothing\b|चाहिए"), rest)


def is_confused(text: str) -> bool:
    """'समझ नहीं आया', 'not clear', 'can you repeat that?': the caller needs to hear it again."""
    return asks_again(text) or unclear(text) or (about_hearing(text) and said_no(text) and not has_more(text))


def asks_person(text: str) -> bool:
    """'agent', or 'can I talk to someone'. 'My agent told me the claim number is ...' is not a request."""
    return names_person(text) and not NO_PERSON.search(plain(text)) and (wants_talk(text) or len(words_of(text)) <= 3)


class Call:
    """One caller. `lookup` is the only way to a claim, and it needs both numbers."""

    def __init__(self, claims: dict, lang: dict, code: str, today: dt.date):
        self.claims, self.lang, self.code, self.today = claims, lang, code, today
        self.waiting_for = "claim_number"  # then yes_or_no, mobile_digits, question
        self.number = ""
        self.claim: dict | None = None
        self.failed = self.lost = 0
        self.answer = ""  # the last thing the caller was told, to say again if they didn't follow
        self.outcome = ""  # set when the call is over

    def lookup(self, number: str, last4: str) -> dict | None:
        """The claim if both numbers match. A wrong claim number and a failed check look the same from outside."""
        claim = self.claims.get(number)
        return claim if claim and claim["mobile_last4"] == last4 else None

    def ask(self) -> str:
        """The question the call is waiting on."""
        if self.waiting_for == "yes_or_no":
            return self.lang["read_back"].format(number=digit_words(self.number, self.code))
        return self.lang[{"claim_number": "ask_number", "mobile_digits": "ask_check"}.get(self.waiting_for, "ask_more")]

    def person(self, reason: str) -> str:
        self.outcome = f"handed to a person ({reason})"
        return self.lang["person"]

    def again(self) -> str:
        self.lost += 1
        if self.lost >= MAX_LOST:
            return self.person("not understood")
        return f"{self.lang['not_heard']} {self.ask()}"

    def tell(self, answer: str) -> str:
        """An answer, then 'anything else?', so a plain no is a clear reply."""
        self.answer = f"{answer} {self.lang['anything_else']}"
        return self.answer

    def status(self) -> str:
        return self.tell(status_line(self.claim, self.lang, self.code, self.today))

    def complaint(self) -> str:
        return self.lang["complaint"].format(helpline=digit_words(HELPLINE, self.code))

    def will_it_be_paid(self) -> str:
        """'Will I get the money, and when?' A decided claim gets its decision, never 'I can't say'."""
        if self.claim["status"] == "not_approved":
            return self.tell(f"{what_happened(self.claim, self.lang, self.code, self.today)} {self.complaint()}")
        if self.claim["status"] in FINAL:
            return self.status()
        return self.tell(self.lang["no_promise"])

    def corrected(self, digits: str, heard: str) -> bool:
        """'No, the last digit is three': the changed digits must be the ones the caller just said."""
        changed = "".join(new for old, new in zip(self.number, digits) if new != old)
        return len(digits) == NUMBER_LENGTH and bool(changed) and in_order(changed, heard)

    def reply(self, text: str, noted: dict) -> str:
        """Take the caller's words and what Evon noted. Returns the sentence to say."""
        wants, heard = str(noted.get("caller_wants", "other")), heard_digits(text)
        digits = re.sub(r"\D", "", str(noted.get("digits") or ""))
        # Evon can drop or change a digit ("ग्यारह बासठ" noted as 1122). If the caller said exactly as many digits as were
        # asked for, and corrected nothing, their own words are used. The claim number is still read back.
        wanted = {"claim_number": NUMBER_LENGTH, "mobile_digits": CHECK_LENGTH}.get(self.waiting_for)
        if len(heard) == wanted and not said_no(text) and not to_change(text):
            digits = heard
        if asks_person(text) or wants == "person":
            return self.person("asked for one")
        line = self.step(text, wants, digits, heard)
        if line is None:
            return self.again()
        if not is_confused(text):
            self.lost = 0
        return line

    def is_over(self, text: str, wants: str) -> bool:
        if self.waiting_for == "question":
            return is_goodbye(text, wants)
        # Before the status, "नमस्ते" is a hello and "ठीक है, धन्यवाद" is a yes, so it takes a real goodbye.
        if not re.search(r"[^\s|]", left_after(text, plain("नमस्ते|नमस्कार"), FILLER)):
            return False
        return wants == "goodbye" and is_goodbye(text, wants) and "|" in left_after(text, HANG_UP, THANKS, ALL_DONE) \
            and ("|" in left_after(text, HANG_UP) or not said_yes(text))

    def step(self, text: str, wants: str, digits: str, heard: str) -> str | None:
        """The next line, or None if this turn didn't answer the question."""
        if self.is_over(text, wants):
            self.outcome = "answered" if self.claim else "ended by the caller"
            return self.lang["goodbye"]
        if is_confused(text) and not heard:
            self.lost += 1  # counted, so a caller who stays lost gets a person
            if self.lost >= MAX_LOST:
                return self.person("not understood")
            return self.answer if self.waiting_for == "question" else self.ask()
        if wants == "complaint":  # general information, so no check is needed
            if self.claim:
                return self.tell(self.complaint())
            return f"{self.complaint()} {self.ask()}"
        if self.waiting_for == "yes_or_no":
            if self.corrected(digits, heard):
                self.number = digits
                return self.ask()
            if said_no(text) or to_change(text):
                self.waiting_for = "claim_number"
                return self.ask()
            # The caller's own "yes" decides. A yes from the model alone doesn't count.
            if said_yes(text) and wants != "no" and digits in ("", self.number) and "?" not in text and not has_more(text):
                self.waiting_for = "mobile_digits"
                return self.ask()
            return None
        if self.waiting_for == "mobile_digits":
            if len(digits) >= 10 and digits == heard:  # the whole mobile number: its last four are enough
                digits = digits[-CHECK_LENGTH:]
            if len(digits) == NUMBER_LENGTH and in_order(digits, heard):  # "wait, the claim number is ..."
                self.number, self.waiting_for = digits, "yes_or_no"
                return self.ask()
            if (said_no(text) or to_change(text)) and about_claim(text) and not about_mobile(text):
                self.waiting_for = "claim_number"
                return self.ask()
            if len(digits) != CHECK_LENGTH or not in_order(digits, heard):
                return None
            self.claim = self.lookup(self.number, digits)
            if self.claim:
                self.waiting_for = "question"
                return self.status()
            self.failed += 1
            if self.failed >= MAX_FAILED_CHECKS:
                return self.person("details did not match")
            self.waiting_for = "claim_number"
            return self.lang["no_match"]
        if len(digits) == NUMBER_LENGTH and in_order(digits, heard):  # the first claim, or another one
            self.number, self.claim, self.waiting_for = digits, None, "yes_or_no"
            return self.ask()
        if self.claim:
            if wants in ("status", "next_step"):
                return self.status()
            if wants == "when_or_whether":
                return self.will_it_be_paid()
        return None


# ---------------------------------------------------------------------------
# Prisma: one REST request per caller turn, with the language detected for you
# ---------------------------------------------------------------------------
STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def read_wav(path: Path) -> bytes:
    try:
        w = wave.open(str(path), "rb")
    except (wave.Error, EOFError):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it with: "
                         f"ffmpeg -i {path.name} -ac 1 -ar {RATE} new.wav") from None
    with w:
        if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, RATE):
            raise ValueError(f"{path.name} must be a 16-bit mono WAV at {RATE} Hz. Convert it with: "
                             f"ffmpeg -i {path.name} -ac 1 -ar {RATE} new.wav")
        return w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def seconds(pcm: bytes) -> float:
    return len(pcm) / 2 / RATE


def transcribe(path: Path, key: str) -> tuple[str, str]:
    """One turn, up to 30 s. Returns the words and the language Prisma heard."""
    import requests

    form = {"model": STT_MODEL, "language_code": "indic-auto", "format": "transcribe"}
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f, "audio/wav")}, data=form, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the turn again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if not problem:
            answer = response.json()
            return (answer.get("transcript") or "").strip(), answer.get("detected_language_code") or ""
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


def pick_language(detected: str, text: str, lines: dict) -> str:
    """Prisma's language code first, then the letters the words came back in, then the fallback."""
    spoken = detected.split(",")[0].strip()
    if spoken in lines["languages"]:
        return spoken
    if not spoken:
        letters = "hi-IN" if re.search("[\u0900-\u097f]", text) else "en-IN" if re.search("[a-zA-Z]", text) else ""
        if letters in lines["languages"]:
            return letters
    return lines["fallback_language"]


# ---------------------------------------------------------------------------
# Evon: turns one caller sentence into one tool call. It never writes a word the caller hears.
# ---------------------------------------------------------------------------
SYSTEM = (
    "You note what a caller says on an insurance claim status line, in Hindi or English. "
    "Call look_up_claim once for the caller's latest words. Never guess a digit. "
    "digits: only digits the caller said, as 0-9. 'double five' or 'डबल पाँच' is 55. "
    "If the caller corrects the number read back to them, give the whole corrected number. "
    "If they correct themselves, keep the corrected digits. Empty if they said none."
)
TOOL = {"type": "function", "function": {
    "name": "look_up_claim",
    "description": "Note the caller's latest words. The program checks them, looks up the claim and answers.",
    "parameters": {"type": "object", "required": ["caller_wants", "digits"], "properties": {
        "caller_wants": {"type": "string", "enum": ["status", "yes", "no", "next_step", "when_or_whether", "complaint",
                                                    "person", "goodbye", "other"],
                         "description": "status = gives a number or asks for the status; yes or no = says if the number "
                                        "read back is right; when_or_whether = asks "
                                        "when money comes or if the claim will be approved; complaint = how to complain; "
                                        "person = wants a human; goodbye = ends the call"},
        "digits": {"type": "string"}}}}}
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
    return os.getenv("GNANI_API_KEY", "").strip()


def make_llm():
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
    import logging

    from openai import OpenAI

    logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
    return OpenAI(base_url=os.environ["LLM_BASE_URL"].strip(), api_key=llm_api_key(), max_retries=0, timeout=30)


def ask_evon(llm, usage: dict, call: Call, text: str) -> dict:
    """One request: the question the bot asked and the caller's words. No claim data and no earlier turns."""
    import openai

    asked = {"claim_number": f"for the {NUMBER_LENGTH}-digit claim number",
             "yes_or_no": f"if claim number {call.number} is right",
             "mobile_digits": f"for the last {CHECK_LENGTH} digits of the mobile number",
             "question": "if there is anything else, after telling the claim status"}[call.waiting_for]
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"The bot asked {asked}.\nCaller: {text}"}]
    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"].strip(), temperature=0, max_tokens=120, **thinking_off(),
                messages=messages, tools=[TOOL], tool_choice="required")
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute.") from None
            print(f"  Retrying ({attempt} of {EVON_TRIES - 1}): Evon is busy. Waiting {5 * attempt}s.")
            time.sleep(5 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["input"] += getattr(response.usage, "prompt_tokens", 0) or 0
    usage["output"] += getattr(response.usage, "completion_tokens", 0) or 0
    try:
        noted = json.loads(response.choices[0].message.tool_calls[0].function.arguments)
        return noted if isinstance(noted, dict) else {}
    except (TypeError, IndexError, ValueError):  # no usable tool call: the bot asks the caller again
        return {}


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def turn_file(audio: Path, call: dict, n: int) -> Path:
    return audio / call["id"] / f"turn_{n}.wav"


def cmd_digits(args) -> None:
    digits = heard_digits(args.text)
    print(f"  digits  {digits or '(none)'}")
    print(f"  count   {len(digits)} (a claim number has {NUMBER_LENGTH})")
    if digits:
        for code in MONTHS:
            print(f"  {code}   {digit_words(digits, code)}")


def cmd_make_sample(args) -> None:
    keep_sample(args.out, HERE / "sample_callers", args.force)
    calls = load_json(args.calls)["calls"]
    for call in calls:
        check_voice(call["voice"], call["id"])
        for text in call["turns"]:
            check_tags(text)
    client, billable = TimbreClient(), 0
    for call in calls:
        for n, text in enumerate(call["turns"], start=1):
            client.synthesize(text, voice=call["voice"], language=call["language"], audio_config=AUDIO,
                              output_file=turn_file(args.out, call, n))
            billable += len(text)
            print(f"  {call['id']:<14} turn {n}  {seconds(read_wav(turn_file(args.out, call, n))):4.1f}s  {text}")
    print(f"Saved {sum(len(c['turns']) for c in calls)} caller turns to {args.out}. Billable characters: {billable}")


def save_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def keep_earlier(out: Path, names: list[str]) -> None:
    """Copy an earlier run's results to out/earlier_1, earlier_2 ... before this run writes over them."""
    old = [out / name for name in names if (out / name).exists()]
    if not old:
        return
    n = 1
    while (out / f"earlier_{n}").exists():
        n += 1
    folder = out / f"earlier_{n}"
    folder.mkdir()
    for path in old:
        shutil.copy2(path, folder / path.name)
    print(f"Note: {out} already has results. A copy of them is now in {folder}.")


def cmd_answer(args) -> None:
    lines = load_lines(args.lines)
    claims = load_claims(args.claims, lines, args.today)
    calls = load_json(args.calls)["calls"]
    audio: dict[tuple, bytes] = {}
    for call in calls:
        for n in range(1, len(call["turns"]) + 1):
            path = turn_file(args.audio, call, n)
            if not path.exists():
                raise ValueError(f"{path} is missing. Run make-sample first.")
            audio[call["id"], n] = read_wav(path)  # every file is opened before the first paid request
            if not 0.3 <= seconds(audio[call["id"], n]) <= 30:
                raise ValueError(f"{path} is {seconds(audio[call['id'], n]):.1f} s. Each turn must be 0.3 to 30 seconds.")
    replay = {} if args.llm else load_json(args.replay)
    if missing := [] if args.llm else [c["id"] for c in calls if len(replay.get(c["id"], [])) < len(c["turns"])]:
        raise ValueError(f"{args.replay.name} has no saved notes for {', '.join(missing)}.")
    client = TimbreClient()
    llm = make_llm() if args.llm else None

    args.out.mkdir(parents=True, exist_ok=True)
    keep_earlier(args.out, ["calls.json", "turns.json", *(f"{c['id']}.wav" for c in calls)])
    spoken: dict[tuple, bytes] = {}  # the greeting is the same in every call, so it is paid for once
    log, turns, everything = [], {}, b""
    usage, heard_seconds, billable = {"calls": 0, "input": 0, "output": 0}, 0.0, 0
    gap = bytes(int(0.5 * RATE) * 2)

    def say(text: str, code: str) -> bytes:
        nonlocal billable
        check_tags(text)
        if (text, code) not in spoken:
            path = args.out / "clips" / f"{len(spoken) + 1:02d}.wav"
            client.synthesize(text, voice=lines["languages"][code]["voice"], language=code, audio_config=AUDIO,
                              output_file=path)
            spoken[text, code] = read_wav(path)
            billable += len(text)
        return spoken[text, code]

    for sample in calls:
        print(f"Call {sample['id']}:")
        sound, call, entry = b"", None, {"call": sample["id"], "outcome": "", "turns": []}
        log.append(entry)
        turns[sample["id"]] = []
        for code, lang in lines["languages"].items():  # nobody knows the caller's language yet
            sound += say(lang["greeting"], code) + gap
            print(f"  bot     {shown(lang['greeting'])}")
        for n in range(1, len(sample["turns"]) + 1):
            text, detected = transcribe(turn_file(args.audio, sample, n), client.api_key)
            heard_seconds += seconds(audio[sample["id"], n])
            if not args.llm and os.getenv("TIMBRE_DRY_RUN"):  # the pretend Prisma always hears the same sentence
                text, detected = replay[sample["id"]][n - 1]["heard"], replay[sample["id"]][n - 1]["detected"]
            if call is None:  # the language of the first turn is the language of the call
                code = pick_language(detected, text, lines)
                call = Call(claims, lines["languages"][code], code, args.today)
            if not text:
                noted = {}
            elif llm:
                noted = ask_evon(llm, usage, call, text)
            else:
                noted = replay[sample["id"]][n - 1]["noted"]
            line = call.reply(text, noted)
            sound += audio[sample["id"], n] + gap + say(line, call.code) + gap
            turns[sample["id"]].append({"heard": text, "detected": detected, "noted": noted})
            entry["turns"].append({"heard": text, "noted": noted, "said": shown(line)})
            entry["outcome"] = call.outcome or "not finished"
            print(f"  caller  {text or '(nothing heard)'}\n    evon  {json.dumps(noted, ensure_ascii=False)}\n"
                  f"  bot     {shown(line)}", flush=True)
            save_json(args.out / "calls.json", log)  # after every turn, so a stopped run keeps what happened
            save_json(args.out / "turns.json", turns)
            if call.outcome:
                break
        write_wav(args.out / f"{sample['id']}.wav", sound)
        everything += sound + gap * 2
        print(f"  -> {entry['outcome']}, {seconds(sound):.0f} s")
    print(f"Saved {len(calls)} calls to {args.out}. Billable characters: {billable}. "
          f"Prisma audio: {heard_seconds:.1f} s. "
          f"Evon: {usage['calls']} calls, {usage['input']} input and {usage['output']} output tokens.")


def a_date(value: str) -> dt.date:
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{value} is not a date like 2026-12-24") from None


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi to a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("digits", help="show the digits the program finds in a sentence (free)")
    d.add_argument("text", help="the sentence, in quotes")
    m = sub.add_parser("make-sample", help="voice the sample callers with Timbre 3")
    m.add_argument("--calls", type=Path, default=HERE / "sample_callers.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_callers")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    a = sub.add_parser("answer", help="answer every sample call")
    a.add_argument("--calls", type=Path, default=HERE / "sample_callers.json", help="who calls, and how many turns")
    a.add_argument("--audio", type=Path, default=HERE / "sample_callers",
                   help="folder with CALL_ID/turn_N.wav for every turn")
    a.add_argument("--claims", type=Path, default=HERE / "claims.json")
    a.add_argument("--lines", type=Path, default=HERE / "phone_lines.json")
    a.add_argument("--out", type=Path, default=HERE / "out")
    a.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays the notes saved in --replay instead of asking Evon (free)")
    a.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    a.add_argument("--today", type=a_date, default=dt.date.today(),
                   help="pretend it is another day, such as 2026-12-24 (dates in another year are said with the year)")
    args = parser.parse_args()
    {"digits": cmd_digits, "make-sample": cmd_make_sample, "answer": cmd_answer}[args.command](args)


if __name__ == "__main__":
    run(main)
