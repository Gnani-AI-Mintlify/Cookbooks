"""Make an audio wedding invitation in Hindi and English with Gnani's Timbre 3 text to speech.

Make the sample invitation:
    python3 make_invitation.py
Also greet each guest by name:
    python3 make_invitation.py --guests sample_guests.csv
It shows how many clips it will make and asks before it uses credits. Lines that haven't changed are not made again.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import os
import re
import unicodedata
import wave
from array import array
from datetime import date, time, timedelta
from pathlib import Path
from time import sleep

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

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished run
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

VOICE = "Vasudha"  # used when the wedding file has no "voice"
RATE = 24000  # clear speech in a small file
AUDIO = AudioConfig(sample_rate=RATE)
BITRATE = 64  # kbit/s MP3: about 480 KB a minute, quick to send and to download on a phone
LEVEL = 3500  # every clip gets the same loudness, so the greeting matches the rest
GAP = 0.6  # seconds of quiet between two clips
MAX_CLIPS = 60  # the most new clips one run may make, unless --max-clips says otherwise
LANGUAGES = {"hindi": "hi-IN", "english": "en-IN"}
LINES = ("opening", "guest_opening", "invitation", "closing")
GUEST = "\ue000"  # stands in for {guest} while the line around it is checked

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
        raise ValueError(f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
                         "The API strips unknown tags without an error, so fix them first.")
    if re.search(r"[<>]", TAG_RE.sub("", text)):
        raise ValueError(f"There is a < or > that is not part of a complete tag in {text[:60]!r}. Write tags like <slow>.")


# ---------------------------------------------------------------------------
# Numbers, dates and times in words: fixed rules, so the same date is always said the same way
# ---------------------------------------------------------------------------

HINDI = ("शून्य एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस "
         "इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस "
         "सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास "
         "इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ "
         "अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी "
         "बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे "
         "छियानवे सत्तानवे अट्ठानवे निन्यानवे").split()
SMALL = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
ORDINALS = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth",
            "twelve": "twelfth"}
DAYS = {"hindi": "सोमवार मंगलवार बुधवार गुरुवार शुक्रवार शनिवार रविवार".split(),
        "english": "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()}
MONTHS = {"hindi": "जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split(),
          "english": "January February March April May June July August September October November December".split()}


def number(n: int, lang: str) -> str:
    """0 to 9999 in words."""
    if lang == "english" and n < 100:
        return SMALL[n] if n < 20 else TENS[n // 10] + (f"-{SMALL[n % 10]}" if n % 10 else "")
    if n < 100:
        return HINDI[n]
    size, word = (1000, {"hindi": "हज़ार", "english": "thousand"}) if n >= 1000 else (100, {"hindi": "सौ", "english": "hundred"})
    rest = f" {number(n % size, lang)}" if n % size else ""
    return f"{number(n // size, lang)} {word[lang]}{rest}"


def ordinal(n: int) -> str:
    head, last = re.fullmatch(r"(.*?)([a-z]+)", number(n, "english")).groups()
    return head + ORDINALS.get(last, f"{last[:-1]}ieth" if last.endswith("y") else f"{last}th")


HINDI_ORDINAL_RE = re.compile(r"(\d{1,4})(वां|वाँ|वीं|वें|वा|वी|वे|ला|ली|ले|रा|री|रे|था|थी|थे|ठा|ठी|ठे)(?![\u0900-\u0963])")


def hindi_ordinal(m: re.Match) -> str:
    """12वीं is बारहवीं. 1 to 4 and 6 have their own words (पहला, छठा), so the writer types those."""
    if int(m[1]) in (0, 1, 2, 3, 4, 6) or m[2][0] != "व":
        raise ValueError(f"Can't tell how to say {m[0]!r}. Write it in words, like पहली or छठी.")
    return number(int(m[1]), "hindi") + m[2]


def numbers_in_words(text: str, lang: str) -> str:
    """Digits typed in a name or an address: 12 is a number; 411001, 411 001 and 007 are read digit by digit."""
    # The last part is three numbers joined by / or -, which is nearly always a date
    if re.search(r"\d[:.,]\d|[₹$%]\s*\d|\d\s*%|\d\s*[/-]\s*\d+\s*[/-]\s*\d", text):
        raise ValueError(f"Can't tell how to say the number in {text[:60]!r}. Write it in words. "
                         "Dates and times go in \"date\" and \"time\".")
    if lang == "english":
        text = re.sub(r"\b(\d{1,4})(?:st|nd|rd|th)\b", lambda m: ordinal(int(m[1])), text, flags=re.I)
    else:
        text = HINDI_ORDINAL_RE.sub(hindi_ordinal, text)
    text = re.sub(r"\d{3,}(?:\s\d{3,})+", lambda m: "".join(m[0].split()), text)  # a PIN code or phone number with a space
    text = re.sub(r"(?<=\d)\s*/\s*(?=\d)", {"hindi": " बटा ", "english": " by "}[lang], text)  # house number 12/4

    def words(m: re.Match) -> str:
        n = m[0]
        said = number(int(n), lang) if len(n) < 5 and n[0] not in "0०" else " ".join(number(int(d), lang) for d in n)
        before, after = text[:m.start()][-1:], text[m.end():m.end() + 1]
        glued = before and unicodedata.category(before)[0] in "LM"  # M: a Hindi vowel sign, as in बी12
        return (" " if glued else "") + said + (" " if after.isalpha() else "")  # 14B becomes "fourteen B"

    return re.sub(r"\d+", words, text)


def say_date(day: date, lang: str) -> str:
    weekday, month = DAYS[lang][day.weekday()], MONTHS[lang][day.month - 1]
    if lang == "hindi":
        return f"{weekday}, {number(day.day, lang)} {month} {number(day.year, lang)}"
    year = f"twenty {number(day.year % 100, lang)}" if day.year % 100 > 9 else number(day.year, lang)
    return f"{weekday}, the {ordinal(day.day)} of {month}, {year}"


def say_time(day: date, at: time, lang: str) -> str:
    """The way people say it: 19:30 is शाम साढ़े सात बजे, or "seven thirty in the evening"."""
    h, m = at.hour, at.minute
    hour, following = h % 12 or 12, h % 12 + 1
    if lang == "hindi":
        special = {(1, 30): "डेढ़", (2, 30): "ढाई"}.get((hour, m))
        clock = (f"{HINDI[hour]} बजे" if m == 0 else f"{special} बजे" if special else f"सवा {HINDI[hour]} बजे" if m == 15
                 else f"साढ़े {HINDI[hour]} बजे" if m == 30 else f"पौने {HINDI[following]} बजे" if m == 45
                 else f"{HINDI[hour]} बजकर {HINDI[m]} मिनट पर")
        part = "रात" if h < 4 or h > 19 else "सुबह" if h < 12 else "दोपहर" if h < 16 else "शाम"
        said = f"{part} {clock}"
    else:
        minutes = "o'clock" if m == 0 else f"oh {SMALL[m]}" if m < 10 else number(m, lang)
        part = ("at night" if h < 4 or h > 20 else "in the morning" if h < 12 else "in the afternoon" if h < 17
                else "in the evening")
        said = "twelve noon" if (h, m) == (12, 0) else "twelve midnight" if (h, m) == (0, 0) else (
            f"{number(hour, lang)} {minutes} {part}")
    if h < 4:  # 00:40 on Sunday is Saturday night to most guests, so say both
        before = DAYS[lang][(day - timedelta(days=1)).weekday()]
        said += {"hindi": f", यानी {before} की देर रात", "english": f", that is, late on {before} night"}[lang]
    return said


# ---------------------------------------------------------------------------
# The two input files: every line is checked before the first request
# ---------------------------------------------------------------------------

NOT_UTF8 = ("{} is not saved as UTF-8 text, so Hindi can't be read. In Excel, choose File > Save As and the type "
            "'CSV UTF-8 (Comma delimited)'. In TextEdit, choose Format > Make Plain Text first.")


def read_text(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(NOT_UTF8.format(path.name)) from None
    if "???" in text:  # what Excel leaves when it saves Hindi in an old format
        raise ValueError(NOT_UTF8.format(path.name))
    return text


def nfc(text: str) -> str:
    """One stored form for each letter: ज़ can be typed as one character or as two."""
    return unicodedata.normalize("NFC", text)


def check_keys(part, allowed: tuple, where: str) -> None:
    """A misspelled name would lose a detail without a word, so stop on any name the program doesn't use."""
    if not isinstance(part, dict):
        raise ValueError(f"{where} has lost its {{ }} brackets. Compare it with wedding.json.")
    unknown = [k for k in part if k not in allowed]
    if unknown:
        raise ValueError(f"{where} has {unknown[0]!r}, which doesn't belong there. It can have only: {', '.join(allowed)}.")


def no_repeats(pairs: list[tuple]) -> dict:
    """JSON keeps only the last of two equal names, so the first would be lost."""
    names = [k for k, _ in pairs]
    twice = next((k for k in names if names.count(k) > 1), None)
    if twice:
        raise ValueError(f"The wedding file has {twice!r} twice in the same part. Delete one, or join them.")
    return dict(pairs)


class Speaker:
    """Turns written text into the exact words the voice gets."""

    def __init__(self, say: dict[str, str]):
        self.say, self.used = {nfc(k): nfc(v) for k, v in say.items()}, set()

    def words(self, text, lang: str, where: str) -> str:
        text = nfc(text) if isinstance(text, str) else ""
        for written, spoken in self.say.items():
            # Whole words only. \w leaves out Hindi vowel signs, so the Hindi letters are listed too.
            letter = r"[\w\u0900-\u0963\u0966-\u097f]"
            text, found = re.subn(rf"(?<!{letter}){re.escape(written)}(?!{letter})", lambda _: spoken, text)
            if found:
                self.used.add(written)
        check_tags(text)
        if not any(c.isalnum() or c == GUEST for c in TAG_RE.sub("", text)):
            raise ValueError(f"{where} is empty. Write what the voice should say.")
        if "{" in text or "}" in text:
            raise ValueError(f'{where} has a {{ or }} in it. {{guest}} works only in "guest_opening".')
        text = " ".join(numbers_in_words(text, lang).split())
        wrong = re.search(r"[A-Za-z]+" if lang == "hindi" else r"[\u0900-\u097f]+", TAG_RE.sub("", text))
        if wrong:
            raise ValueError(f"{where} has {wrong[0]!r} in it. Write {lang.capitalize()} lines in "
                             f"{'Hindi script (देवनागरी)' if lang == 'hindi' else 'English letters'}, so the voice reads them correctly.")
        if len(text) > 600:
            raise ValueError(f"{where} is {len(text)} characters long. Keep each line under 600.")
        return text


def load_wedding(path: Path) -> tuple[str, dict[str, dict], Speaker]:
    """Returns (voice, {language: {"opening", "guest_opening", "body": [clip texts]}}, speaker)."""
    data = json.loads(read_text(path), object_pairs_hook=no_repeats)
    check_keys(data, ("voice", *LANGUAGES, "functions", "say"), path.name)
    voice, say, functions = data.get("voice", VOICE), data.get("say", {}), data["functions"]
    if voice not in VOICES:
        raise ValueError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not isinstance(say, dict) or not all(k.strip() and isinstance(v, str) and v.strip() for k, v in say.items()):
        raise ValueError('"say" must be a list of pairs like "written": "spoken".')
    if not isinstance(functions, list) or not functions:
        raise ValueError('"functions" needs at least one function.')
    languages = [lang for lang in LANGUAGES if lang in data]
    if not languages:
        raise ValueError(f'{path.name} needs a "hindi" part, an "english" part, or both.')
    for lang in languages:
        check_keys(data[lang], LINES, f'"{lang}" in {path.name}')
    for i, f in enumerate(functions, 1):
        check_keys(f, ("date", "time", *LANGUAGES), f"Function {i}")
        for lang in LANGUAGES:
            check_keys(f.get(lang, {}), ("name", "venue", "note"), f'"{lang}" of function {i}')
    speaker, spoken = Speaker(say), {}
    whens = [read_when(f, i) for i, f in enumerate(functions, 1)]
    for lang in languages:
        lines = {k: data[lang][k] for k in LINES}
        if "{guest}" not in str(lines["guest_opening"]):
            raise ValueError(f'"guest_opening" in "{lang}" must have {{guest}} where the name goes.')
        lines["guest_opening"] = lines["guest_opening"].replace("{guest}", GUEST)
        said = {k: speaker.words(v, lang, f'"{k}" in "{lang}"') for k, v in lines.items()}
        body = [said["invitation"]]
        for i, (f, (day, at)) in enumerate(zip(functions, whens), 1):
            part = {k: speaker.words(f[lang][k], lang, f'"{k}" ({lang}) of function {i}').rstrip(" ।.,")
                    for k in ("name", "venue", "note") if k in ("name", "venue") or f[lang].get(k)}
            clock = f", {say_time(day, at, lang)}" if at and lang == "hindi" else f", at {say_time(day, at, lang)}" if at else ""
            stop, venue = ("।", "स्थान है") if lang == "hindi" else (".", "The venue is")
            end = {k: "" if v.endswith(("!", "?")) else stop for k, v in part.items()}
            text = f"{part['name'].rstrip(' !?:')}: {say_date(day, lang)}{clock}{stop} {venue} {part['venue']}{end['venue']}"
            body.append(text + (f" {part['note']}{end['note']}" if "note" in part else ""))
        spoken[lang] = {"opening": said["opening"], "guest_opening": said["guest_opening"], "body": [*body, said["closing"]]}
    for i, (day, at) in enumerate(whens, 1):
        print(f"  Function {i}: {day:%A} {day.day} {day:%B %Y}{f', {at:%H:%M}' if at else ''}{'  (this date has passed)' if day < date.today() else ''}")
    return voice, spoken, speaker


def read_when(function: dict, i: int) -> tuple[date, time | None]:
    day, at = function["date"], function.get("time")
    try:
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(day)) or not (at is None or re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(at))):
            raise ValueError
        when = date.fromisoformat(day), time.fromisoformat(at) if at else None
        if not 2000 <= when[0].year <= 2099:
            raise ValueError
        return when
    except ValueError:
        raise ValueError(f"Function {i}: can't read the date {day!r} or the time {at!r}. Write them like "
                         '"2027-11-21" (year-month-day) and "19:30" (24-hour clock, 00:00 to 23:59).') from None


QUOTES = "{}: a double quote is missing or in the wrong place. A quoted name needs one on each side: \"Meera, Ravi\"."


def load_guests(path: Path, spoken: dict, speaker: Speaker) -> list[dict]:
    """One dict per guest: the name for the file, the language, and the greeting to speak."""
    text = read_text(path)
    first = text.lstrip().split("\n")[0]
    reader = csv.reader(io.StringIO(text.lstrip()), delimiter=max(",;\t", key=first.count), skipinitialspace=True, strict=True)
    try:
        lines = [(reader.line_num, cells) for cells in reader]
    except csv.Error:  # a quote that never closes, or text after a closing quote
        raise ValueError(QUOTES.format(f"{path.name}, line {reader.line_num} or above")) from None
    heading = [cell.strip().lower() for cell in lines[0][1]] if lines else []
    names = [h for h in heading if h]
    if not {"name", "language"} <= set(names) <= {"name", "language", "say"} or len(set(names)) != len(names):
        raise ValueError(f"{path.name}: the first line must be: name,language,say")
    guests, seen = [], {}
    for line, cells in lines[1:]:
        where = f"{path.name}, line {line}"
        if any("\n" in cell for cell in cells):  # a missing quote joins this guest to the next ones
            raise ValueError(QUOTES.format(where + " or above"))
        row = dict(zip(heading, cells))
        if len(cells) > len(heading):
            raise ValueError(f'{where} has too many commas. Put double quotes around a name with a comma: "Meera, Ravi".')
        name, lang = " ".join(row.get("name", "").split()), row.get("language", "").strip().lower()
        if not name and not lang:
            continue
        if lang not in spoken:
            raise ValueError(f"{where}: the language must be {' or '.join(spoken)}, not {lang!r}.")
        said = speaker.words(row.get("say", "").strip() or name, lang, f"The guest name on {where}")
        opening = spoken[lang]["guest_opening"].replace(GUEST, said)
        file = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", name).strip(" .")[:80] or f"guest {line}"
        if seen.setdefault((file.lower(), lang), opening) != opening:
            raise ValueError(f"{where}: {name!r} is already in the list with another \"say\". Make the names different.")
        if all((g["file"].lower(), g["lang"]) != (file.lower(), lang) for g in guests):  # two same rows need one file
            guests.append({"file": file, "lang": lang, "opening": opening})
    if not guests:
        raise ValueError(f"{path.name} has no guests. Write one on each line under the heading.")
    return guests


# ---------------------------------------------------------------------------
# Audio: one saved clip per different text, joined into MP3s on your computer
# ---------------------------------------------------------------------------

def save(path: Path, data: bytes) -> None:
    """Write next to the file, then swap, so a stopped run never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    try:
        part.replace(path)
    except PermissionError:
        part.unlink()
        raise ValueError(f"Can't replace {path.name}. Close the app that is playing it, then run this again.") from None


def read_wav(data: bytes) -> array:
    with wave.open(io.BytesIO(data), "rb") as w:
        if (w.getsampwidth(), w.getnchannels(), w.getframerate()) != (2, 1, RATE):
            raise ValueError("Timbre sent audio in an unexpected format. Run the same command again.")
        samples = array("h")
        samples.frombytes(w.readframes(w.getnframes()))
        if len(samples) != w.getnframes():
            raise ValueError("Timbre sent audio that was cut short. Run the same command again.")
    return samples


def saved(path: Path) -> bool:
    """True if this clip is there and whole. A damaged one is made again."""
    try:
        return path.exists() and len(read_wav(path.read_bytes())) > 0
    except (ValueError, EOFError, wave.Error):
        return False


def tidy(samples: array) -> array:
    """Cut the quiet ends, then set the loudness, measured on the voiced part only."""
    win = RATE // 100  # 10 ms windows
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]
    if not energy or max(energy) == 0:
        raise ValueError("Timbre sent a silent clip. Run the same command again.")
    loud = [k for k, e in enumerate(energy) if e > max(energy) * 0.002]
    voiced = [e for e in energy if e > max(energy) * 0.1]
    samples = samples[max(0, loud[0] - 8) * win:(loud[-1] + 12) * win]
    gain = min(LEVEL / (sum(voiced) / len(voiced)) ** 0.5, 30000 / max(abs(s) for s in samples))
    return array("h", (int(s * gain) for s in samples))


def to_mp3(clips: list[array]) -> bytes:
    import lameenc

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(BITRATE)
    encoder.set_in_sample_rate(RATE)
    encoder.set_channels(1)
    encoder.set_quality(2)
    encoder.silence()
    quiet = bytes(2 * int(GAP * RATE))
    return bytes(encoder.encode(quiet.join(c.tobytes() for c in clips) + quiet) + encoder.flush())


def clip_path(folder: Path, text: str, voice: str, lang: str) -> Path:
    """The name comes from the words and settings, so an unchanged line is found again and never paid for twice.

    Beeps from dry_run.py start with test_, so a real run can't pick them up.
    """
    key = json.dumps([text, voice, lang, MODEL, AUDIO, LEVEL])
    return folder / f"{prefix()}clip_{hashlib.sha256(key.encode()).hexdigest()[:16]}.wav"


def prefix() -> str:
    return "test_" if os.getenv("TIMBRE_DRY_RUN") else ""


def make_clips(todo: dict[Path, tuple[str, str]], voice: str) -> None:
    client = TimbreClient()
    for i, (path, (lang, text)) in enumerate(todo.items(), 1):
        if i > 1 and not os.getenv("TIMBRE_DRY_RUN"):
            sleep(1.05)  # Timbre takes 60 requests a minute per key
        samples = tidy(read_wav(client.synthesize(text, voice=voice, language=LANGUAGES[lang], audio_config=AUDIO)))
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(samples.tobytes())
        save(path, buffer.getvalue())
        print(f"  {i:>3}  {len(samples) / RATE:>4.1f}s  {text[:60]}{'...' if len(text) > 60 else ''}")


def listen_page(rows: list[tuple[str, str, Path]]) -> str:
    """A web page with every clip next to the exact words sent, to check names and dates by ear."""
    items = "\n".join(f'<tr class="clip"><td class="what">{html.escape(what)}</td><td class="words">{html.escape(text)}'
                      f'<audio controls preload="none" src="clips/{path.name}"></audio></td></tr>' for what, text, path in rows)
    return (HERE / "listen_template.html").read_text(encoding="utf-8").replace("__ROWS__", items)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--wedding", type=Path, default=HERE / "wedding.json", help="the couple, families and functions")
    parser.add_argument("--guests", type=Path, help="a guest list (CSV): also make one file for each guest")
    parser.add_argument("--out", type=Path, help="where to save (default: out/ and the name of the wedding file)")
    parser.add_argument("--max-clips", type=int, default=MAX_CLIPS, help="the most new clips this run may make")
    parser.add_argument("--redo", metavar="WORDS", help="make the clips that contain these words again")
    parser.add_argument("--yes", action="store_true", help="don't ask before making clips")
    args = parser.parse_args()

    voice, spoken, speaker = load_wedding(args.wedding)
    guests = load_guests(args.guests, spoken, speaker) if args.guests else []
    for written in speaker.say.keys() - speaker.used:
        print(f'Note: "{written}" in "say" is not in any line, so it changes nothing. Check its spelling.')
    out = args.out or HERE / "out" / args.wedding.stem
    if out.is_file() or (out.is_dir() and any(out.iterdir()) and not (out / "clips").is_dir()):
        raise ValueError(f"{out} already has other files in it. Choose a new folder name after --out.")

    # Every file to send is an opening plus the same shared clips, so one more guest costs one short clip.
    files = [(f"{prefix()}invitation_{lang}.mp3", lang, s["opening"]) for lang, s in spoken.items()]
    files += [(f"guests/{prefix()}{g['file']} ({g['lang']}).mp3", g["lang"], g["opening"]) for g in guests]
    clips = {}  # path: (language, text)
    for _, lang, opening in files:
        for text in (opening, *spoken[lang]["body"]):
            clips.setdefault(clip_path(out / "clips", text, voice, lang), (lang, text))
    redo = unicodedata.normalize("NFC", args.redo) if args.redo else None
    if redo and not any(redo in text for _, text in clips.values()):
        raise ValueError(f"--redo: no clip has {args.redo!r} in it. Copy the words from the listening page.")
    todo = {p: c for p, c in clips.items() if not saved(p) or (redo and redo in c[1])}
    print(f"{len(files)} file(s) to send. New clips to make: {len(todo)}, {sum(len(t) for _, t in todo.values())} characters. "
          f"Already saved: {len(clips) - len(todo)}.")
    if len(todo) > args.max_clips:
        raise ValueError(f"This needs {len(todo)} new clips, and the limit is {args.max_clips}. Nothing was sent. "
                         f"If the number is right, add --max-clips {len(todo)}.")
    if todo and not args.yes and not os.getenv("TIMBRE_DRY_RUN"):
        try:
            answer = input("Make them now? This uses your Gnani credits. Type y and press Enter: ")
        except EOFError:
            answer = ""
        if answer.strip().lower() not in ("y", "yes"):
            print("Nothing was sent.")
            return
    if todo:
        make_clips(todo, voice)

    joined = {}
    for name, lang, opening in files:
        parts = [read_wav(clip_path(out / "clips", t, voice, lang).read_bytes()) for t in (opening, *spoken[lang]["body"])]
        joined[name] = to_mp3(parts)
    for name, mp3 in joined.items():
        save(out / name, mp3)
        print(f"  {len(mp3) / 1024:>4.0f} KB  {name}")
    first = {opening: name for name, _, opening in files}
    page = out / f"{prefix()}listen.html"
    save(page, listen_page([(first.get(text, lang.capitalize()), text, p) for p, (lang, text) in clips.items()]).encode())
    found = [*out.glob(f"{prefix()}invitation_*.mp3"), *(out / "guests").glob("*.mp3")]
    old = sorted(name for p in found if (name := p.relative_to(out).as_posix()) not in joined
                 and p.name.startswith("test_") == bool(prefix()))
    if old:
        print(f"Note: {len(old)} older file(s) were not updated by this run. Delete them if you don't need them: {', '.join(old[:5])}")
    here = Path(os.path.relpath(out)) if out.resolve().is_relative_to(Path.cwd()) else out  # a short path when it can be
    print(f"Saved to {here}. Open {page.name} and listen before you send anything.")


if __name__ == "__main__":
    run(main)
