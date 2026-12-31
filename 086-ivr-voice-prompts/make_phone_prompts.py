"""Make every recording a business phone menu needs, in Hindi and English, with Gnani's Timbre 3 text to speech.

Make the sample menu's recordings and a page to try them on:
    python3 make_phone_prompts.py
Make your own:
    python3 make_phone_prompts.py --menu my_menu.json
Change a line and run it again: only that recording is made again, under the same file name.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import os
import re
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

RATE = 8000  # what a normal phone line carries. Timbre sends 8 kHz, 16-bit, mono WAV itself, so nothing is converted
AUDIO = AudioConfig(sample_rate=RATE)
EDGE = 0.1  # seconds of quiet kept around the speech
GAP = 0.5  # seconds between Hindi and English in the two recordings that hold both
LEVEL = 3500  # every recording gets this loudness, so a line made again next month still matches
MAX_OPTIONS = 5  # Exotel's guide advises 4 to 5 choices in one menu: callers forget the first ones after that
MAX_TRIES = 3  # the preview hangs up after this many wrong or missing keys in a row

KEYS = "0123456789*#"
ALWAYS = {"welcome": "The call is answered", "closed": "Someone calls outside opening hours",
          "wrong-key": "The caller presses a key that is not in the menu", "no-input": "The caller presses nothing",
          "hold": "The caller waits for a person", "goodbye": "Just before the call ends"}
BOTH = ("welcome", "closed")  # played before the caller has chosen a language, so one file holds every language
# "press 1" or "दबाइए" in a choice. "Press enquiries" and "रक्त दबाव" are ordinary words
PRESS_RE = re.compile(r"\bpress(ing)?\s+((the|key|button|number|star|hash|zero|one|two|three|four|five|six|seven|eight|nine)\b|[0-9*#])"
                      r"|दबा(इए|इये|एँ|एं|ओ|ये|कर)", re.I)
SECTIONS = ("voice", "languages", "facts", "always", "menus", "messages")
NAME_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
FACT_RE = re.compile(r"\{([^{}]*)\}")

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


# ---------------------------------------------------------------------------
# Numbers, times and keys as words: fixed rules, so a digit is never left for the voice to guess
# ---------------------------------------------------------------------------

LANGUAGES = {  # "choose" and "press" are the lines the program writes itself, so the spoken key is always the real key
    "hi": {"code": "hi-IN", "name": "हिंदी", "choose": "हिंदी के लिए {key} दबाइए।", "press": "{say} {key} दबाइए।",
           "*": "स्टार", "#": "हैश", "+": "प्लस"},
    "en": {"code": "en-IN", "name": "English", "choose": "For English, press {key}.", "press": "{say}, press {key}.",
           "*": "star", "#": "hash", "+": "plus"},
}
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


def number_words(n: int, lang: str) -> str:
    """0 to 999: 'one hundred twenty' or 'एक सौ बीस'."""
    if n >= 100:
        rest = f" {number_words(n % 100, lang)}" if n % 100 else ""
        return f"{number_words(n // 100, lang)} {'सौ' if lang == 'hi' else 'hundred'}{rest}"
    if lang == "hi":
        return HINDI_0_99[n]
    return ONES[n] if n < 20 else f"{TENS[n // 10]} {ONES[n % 10]}" if n % 10 else TENS[n // 10]


def key_words(key: str, lang: str) -> str:
    return number_words(int(key), lang) if key.isdigit() else LANGUAGES[lang][key]


def phone_words(phone: str, lang: str) -> str:
    """Digit by digit, with a short pause wherever the file has a space or a dash: '0731 000' -> 'zero seven three one, zero zero zero'."""
    groups = [" ".join(key_words(c, lang) if c.isdigit() else LANGUAGES[lang]["+"] for c in group)
              for group in re.split(r"[ -]+", phone)]
    return ", ".join(groups)


def time_words(hour: int, minute: int, lang: str) -> str:
    """'07:30' -> 'seven thirty in the morning' or 'सुबह साढ़े सात बजे'."""
    twelve, after = hour % 12 or 12, (hour + 1) % 12 or 12
    if lang == "hi":
        part = "सुबह" if 4 <= hour < 12 else "दोपहर" if 12 <= hour < 16 else "शाम" if 16 <= hour < 20 else "रात"
        if minute == 30:
            said = {1: "डेढ़", 2: "ढाई"}.get(twelve, f"साढ़े {number_words(twelve, lang)}")
        elif minute == 15:
            said = f"सवा {number_words(twelve, lang)}"
        elif minute == 45:
            said = f"पौने {number_words(after, lang)}"
        elif minute:
            return f"{part} {number_words(twelve, lang)} बजकर {number_words(minute, lang)} मिनट"
        else:
            said = number_words(twelve, lang)
        return f"{part} {said} बजे"
    if minute == 0 and twelve == 12:
        return "twelve noon" if hour else "twelve midnight"
    part = "at night" if hour < 4 or hour >= 21 else "in the morning" if hour < 12 else \
        "in the afternoon" if hour < 17 else "in the evening"
    past = "" if not minute else f" oh {number_words(minute, lang)}" if minute < 10 else f" {number_words(minute, lang)}"
    return f"{number_words(twelve, lang)}{past} {part}"


def fact_words(fact, lang: str) -> str:
    """One entry of "facts" as words. Raises ValueError if it is not a time, a phone number or a number."""
    kind, value = next(iter(fact.items())) if isinstance(fact, dict) and len(fact) == 1 else ("", None)
    if kind == "time" and isinstance(value, str) and (m := re.fullmatch(r"([01]?[0-9]|2[0-3]):([0-5][0-9])", value)):
        return time_words(int(m[1]), int(m[2]), lang)
    if kind == "phone" and isinstance(value, str) and re.fullmatch(r"\+?[0-9]+([ -]+[0-9]+)*", value):
        return phone_words(value, lang)
    if kind == "number" and type(value) is int and 0 <= value <= 999:
        return number_words(value, lang)
    raise ValueError('write it as {"time": "07:30"}, {"phone": "0731 000 1234"} or {"number": 24} (0 to 999)')


# ---------------------------------------------------------------------------
# The menu file: read it and check all of it before the first request
# ---------------------------------------------------------------------------

def read_menu(path: Path) -> dict:
    def no_twins(pairs: list) -> dict:  # JSON quietly keeps only the last of two entries with one name
        names = [name for name, _ in pairs]
        twin = next((n for n in names if names.count(n) > 1), None)
        if twin:
            raise LookupError(twin)
        return dict(pairs)

    if path.is_dir():
        raise ValueError(f"{path} is a folder. After --menu, give the name of your .json file.")
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=no_twins)
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8 text, so Hindi can't be read. Save it again as UTF-8.") from None
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} can't be read near line {err.lineno} ({err.msg}). Look there, and on the line above, "
                         "for a missing comma, quote or bracket.") from None
    except LookupError as err:
        raise ValueError(f"{path.name} has two entries named '{err.args[0]}' in the same place. Rename or delete one.") from None
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}, like the sample phone_menu.json.")
    return data


class Menu:
    """The checked menu: what to record, and where each key leads. Every problem is collected, then shown together."""

    def __init__(self, path: Path):
        data = read_menu(path)
        self.problems: list[str] = []
        unknown = [name for name in data if name not in SECTIONS]
        if unknown:  # "Voice" would be ignored, and every line made in the wrong voice
            raise ValueError(f"{path.name}: '{unknown[0]}' is not a part of a menu file. Use these names, in small letters: "
                             f"{', '.join(SECTIONS)}.")
        self.voice = data.get("voice", "Shivani")
        if self.voice not in VOICES:
            raise ValueError(f"'{self.voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
        self.languages = self.section(data, "languages")
        if not self.languages or set(self.languages) - set(LANGUAGES):
            raise ValueError(f'{path.name}: "languages" must be "hi", "en" or both, each with its key: {{"hi": "1", "en": "2"}}.')
        self.languages = {lang: str(key) for lang, key in self.languages.items()}
        self.facts = self.section(data, "facts")
        always, menus, messages = (self.section(data, name) for name in ("always", "menus", "messages"))
        if not menus:
            raise ValueError(f'{path.name} has no menu. Put at least one under "menus".')
        self.first = next(iter(menus))  # the first menu in the file is the main menu
        self.menus: dict[str, dict[str, str]] = {}
        self.then: dict[str, str] = {}
        self.recordings: list[dict] = []  # one per file: its name, when it plays, and the lines spoken in it

        self.check_keys("languages", list(self.languages.values()))
        for name, fact in self.facts.items():
            try:
                fact_words(fact, "en")
            except ValueError as err:
                self.problems.append(f'facts, "{name}": {err}.')
        for name in [*menus, *messages]:
            if not NAME_RE.fullmatch(name):
                self.problems.append(f"'{name}' becomes a file name, so use only small English letters, digits and "
                                     "hyphens, like main-menu.")
            if name in ALWAYS or name == "repeat" or (name in menus and name in messages):
                self.problems.append(f"The name '{name}' is already used. Choose another.")
        for name in [n for n in always if n not in ALWAYS]:
            self.problems.append(f'"always" has \'{name}\', which is not one of: {", ".join(ALWAYS)}. Put it under "messages".')

        for name, when in ALWAYS.items():
            self.check_names(always.get(name), name)
            lines = self.lines(always.get(name), name)
            if name == "welcome" and len(self.languages) > 1:
                lines = {lang: f"{text} {LANGUAGES[lang]['choose'].format(key=self.spoken_key(self.languages[lang], lang))}"
                         for lang, text in lines.items()}
            self.record(name, when, lines)
        for name, options in menus.items():
            self.add_menu(name, options)
        for name, message in messages.items():
            self.check_names(message, name, "then")
            self.record(name, "The caller chooses this", self.lines(message, name))
            self.then[name] = str((message if isinstance(message, dict) else {}).get("then", ""))
        self.check_routes()
        if self.problems:
            many = len(self.problems) > 1
            raise ValueError(f"{path.name} has {len(self.problems)} problem{'s' * many}. Nothing was sent.\n"
                             + "\n".join(f"  - {p}" for p in self.problems))

    def section(self, data: dict, name: str) -> dict:
        found = data.get(name, {})
        if not isinstance(found, dict):
            raise ValueError(f'"{name}" must be written with {{ and }}, like in the sample phone_menu.json.')
        return found

    def record(self, name: str, when: str, lines: dict[str, str]) -> None:
        if name in BOTH:
            self.recordings.append({"file": name, "when": when, "lines": list(lines.items())})
        else:
            self.recordings += [{"file": f"{lang}/{name}", "when": when, "lines": [(lang, text)]} for lang, text in lines.items()]

    def check_names(self, item, where: str, *others: str) -> None:
        for name in item if isinstance(item, dict) else ():
            if name not in (*LANGUAGES, *others):
                self.problems.append(f"{where}: '{name}' does nothing here. Use only {', '.join((*LANGUAGES, *others))}.")

    def lines(self, item, where: str) -> dict[str, str]:
        """The words of one entry in each language, with its facts filled in."""
        lines = {}
        for lang in self.languages:
            text = item.get(lang) if isinstance(item, dict) else None
            if not isinstance(text, str) or not text.strip():
                self.problems.append(f'{where}: the "{lang}" line is missing.')
                continue
            text = " ".join(unicodedata.normalize("NFC", text).split())
            unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
            if unknown:
                self.problems.append(f"{where} ({lang}): unknown audio tag {unknown}. Timbre drops unknown tags without telling you.")
            plain = FACT_RE.sub(" ", TAG_RE.sub(" ", text))
            if any(c.isdigit() for c in plain):
                self.problems.append(f'{where} ({lang}): there is a digit in {text[:50]!r}. Put the number under "facts" and '
                                     "write its name here, like {opens}, or write it as a word.")
            if re.search(r"[<>{}]", plain):
                self.problems.append(f"{where} ({lang}): there is a stray <, >, {{ or }} in {text[:50]!r}.")
            hindi = any("\u0900" <= c <= "\u097f" for c in plain)
            if not any(c.isalpha() for c in plain):  # a line can be only a fact, like {help_phone}
                if not FACT_RE.search(text):
                    self.problems.append(f"{where} ({lang}): there is nothing to say in {text[:50]!r}.")
            elif hindi != (lang == "hi"):
                self.problems.append(f"{where} ({lang}): " + ("write Hindi in Hindi script." if lang == "hi" else
                                                             "there is Hindi script in the English line."))
            for name in FACT_RE.findall(text):
                if name not in self.facts:
                    self.problems.append(f"{where} ({lang}): {{{name}}} is not in \"facts\".")
            lines[lang] = FACT_RE.sub(lambda m: self.fact(m[1], lang), text)
        return lines

    def fact(self, name: str, lang: str) -> str:
        try:
            return fact_words(self.facts.get(name), lang)
        except ValueError:
            return ""  # already in the list of problems

    def spoken_key(self, key, lang: str) -> str:
        return key_words(key, lang) if isinstance(key, str) and len(key) == 1 and key in KEYS else ""

    def check_keys(self, where: str, keys: list) -> None:
        for key in dict.fromkeys(map(str, keys)):
            if len(key) != 1 or key not in KEYS:
                self.problems.append(f"{where}: '{key}' is not a key on a phone. Use one of 0 to 9, * or #.")
        for key in dict.fromkeys(k for k in map(str, keys) if list(map(str, keys)).count(k) > 1):
            self.problems.append(f"{where}: key {key} is used twice. Give each choice its own key.")

    def add_menu(self, name: str, options) -> None:
        if not isinstance(options, list) or not options or not all(isinstance(o, dict) for o in options):
            self.problems.append(f"{name}: a menu is a list of choices between [ and ], each with a key.")
            self.menus[name] = {}
            return
        keys = [str(o.get("key", "")) for o in options]
        self.check_keys(name, keys)
        if len(options) > MAX_OPTIONS:
            self.problems.append(f"{name}: {len(options)} choices are too many to remember. Keep {MAX_OPTIONS} or fewer, and move "
                                 "the rest to a second menu.")
        said: dict[str, list[str]] = {lang: [] for lang in self.languages}
        for key, option in zip(keys, options):
            self.check_names(option, f"{name}, key {key}", "key", "go")
            for lang, text in self.lines(option, f"{name}, key {key}").items():
                if PRESS_RE.search(text):
                    self.problems.append(f"{name}, key {key} ({lang}): leave out 'press'. The program adds it with the right key.")
                said[lang].append(LANGUAGES[lang]["press"].format(say=text.rstrip(" ,.।"), key=self.spoken_key(key, lang)))
        self.record(name, "Main menu" if name == self.first else "The caller opens this menu",
                    {lang: " ".join(lines) for lang, lines in said.items() if lines})
        self.menus[name] = {key: str(o.get("go", "")) for key, o in zip(keys, options)}

    def check_routes(self) -> None:
        """Every choice leads somewhere, every line can be heard, and no caller gets stuck going round in circles."""
        places = {*self.menus, *self.then, "hold", "goodbye"}
        routes = {n: [to for to in go.values() if to != "repeat"] for n, go in self.menus.items()} | \
                 {n: [to] for n, to in self.then.items()}
        for name, go in self.menus.items():
            for key, to in go.items():
                if to != "repeat" and to not in places:
                    self.problems.append(f"{name}, key {key}: it goes to '{to}', which is not a menu or a message in this file.")
        for name, to in self.then.items():
            if to not in places:
                self.problems.append(f"{name}: \"then\" is '{to}'. Write where the call goes next: a menu, hold or goodbye.")
        heard, queue = set(), [self.first]
        while queue:
            name = queue.pop()
            if name not in heard:
                heard.add(name)
                queue += routes.get(name, [])
        ends = {"hold", "goodbye"}
        while more := {n for n, to in routes.items() if n not in ends and ends & set(to)}:
            ends |= more
        for name in routes:
            if name not in heard:
                self.problems.append(f"{name}: no key leads here, so no caller would hear it. Add a choice that goes to it, or delete it.")
            elif name not in ends and all(to in places for to in routes[name]):
                self.problems.append(f"{name}: a caller here can never reach a person or the end of the call. Add a choice that "
                                     "goes to hold or goodbye.")


# ---------------------------------------------------------------------------
# Audio: one saved piece per line, trimmed and at the same loudness
# ---------------------------------------------------------------------------

def read_wav(data: bytes) -> array:
    with wave.open(io.BytesIO(data), "rb") as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1 or w.getframerate() != RATE:
            raise ValueError(f"Timbre sent audio in an unexpected format. Expected 16-bit mono at {RATE} Hz. Run it again.")
        samples = array("h")
        samples.frombytes(w.readframes(w.getnframes()))
        if len(samples) != w.getnframes():
            raise EOFError("the sound is cut short")
    return samples


def to_wav(samples: array) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples.tobytes())
    return buf.getvalue()


def tidy(samples: array) -> array:
    """Cut the quiet start and end, and scale the speech to LEVEL without clipping."""
    win = RATE // 100  # 10 ms windows
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]
    if not energy or max(energy) == 0:
        raise ValueError("Timbre sent a silent recording. Run the same command again.")
    loud = [k for k, e in enumerate(energy) if e > max(energy) * 0.001]  # about 30 dB below the loudest moment
    keep = int(EDGE * RATE)
    speech = samples[max(0, loud[0] * win - keep):(loud[-1] + 1) * win + keep]
    voiced = [e for e in energy if e > max(energy) * 0.1]
    gain = min(LEVEL / (sum(voiced) / len(voiced)) ** 0.5, 30000 / max(abs(s) for s in speech))
    return array("h", (int(s * gain) for s in speech))


def save(path: Path, data: bytes) -> None:
    """Write beside the real name, then swap, so a stopped run never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    for attempt in range(5):
        try:
            part.replace(path)
            return
        except PermissionError:  # Windows: another program has the file open
            time.sleep(0.3)
    part.unlink()
    raise ValueError(f"{path.name} is open in another program. Close the preview page or player and run the same command. "
                     "Finished lines are not sent again.")


class Pieces:
    """The saved lines. A name is made from the words and the settings, so a changed line gets a new piece."""

    def __init__(self, folder: Path, voice: str):
        self.folder, self.voice = folder, voice
        self.test = bool(os.getenv("TIMBRE_DRY_RUN"))
        self.client: TimbreClient | None = None
        self.last = 0.0

    def path(self, lang: str, text: str, test: bool | None = None) -> Path:
        prefix = "test" if (self.test if test is None else test) else "gnani"  # a real run can never reuse a test beep
        settings = [text, self.voice, lang, MODEL, AUDIO, EDGE, LEVEL]
        return self.folder / f"{prefix}_{hashlib.sha256(json.dumps(settings).encode()).hexdigest()[:12]}.wav"

    def damaged(self, lang: str, text: str) -> bool:
        try:
            return not read_wav(self.path(lang, text).read_bytes())
        except (EOFError, ValueError, wave.Error):
            return True

    def make(self, lang: str, text: str) -> None:
        self.client = self.client or TimbreClient()
        wait = self.last + 1.05 - time.monotonic()  # Timbre takes 60 requests a minute per key
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        self.last = time.monotonic()
        audio = self.client.synthesize(text, voice=self.voice, language=LANGUAGES[lang]["code"], audio_config=AUDIO)
        save(self.path(lang, text), to_wav(tidy(read_wav(audio))))


def write_preview(path: Path, menu: Menu, folder: str, made: dict[str, bytes]) -> None:
    """Fill the page. It plays the same files the phone system gets. "v" makes a browser load a changed file again."""
    call = {"folder": folder, "tries": MAX_TRIES, "first": menu.first, "menus": menu.menus, "then": menu.then,
            "languages": [{"id": lang, "key": key, "name": LANGUAGES[lang]["name"]} for lang, key in menu.languages.items()],
            "files": {r["file"]: {"when": r["when"], "words": " ".join(text for _, text in r["lines"]),
                                  "v": hashlib.sha256(made[r["file"]]).hexdigest()[:8]} for r in menu.recordings}}
    # The words come from the menu file, so < and & are written as codes: they can't end the script or become HTML.
    data = json.dumps(call, ensure_ascii=False).replace("<", "\\u003c").replace("&", "\\u0026")
    page = (HERE / "preview_template.html").read_text(encoding="utf-8")
    save(path, page.replace("__TITLE__", html.escape(path.parent.name)).replace("__CALL__", data).encode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--menu", type=Path, default=HERE / "phone_menu.json", help="your menu file")
    parser.add_argument("--redo", nargs="+", default=[], metavar="FILE", help="make these again, like hi/main-menu")
    parser.add_argument("--out", type=Path, help="where to save (default: out/ and the name of the menu file)")
    args = parser.parse_args()

    menu = Menu(args.menu)
    redo = [name.replace("\\", "/").removesuffix(".wav") for name in args.redo]
    names = [r["file"] for r in menu.recordings]
    for name in redo:
        if name not in names:
            raise ValueError(f"--redo: there is no '{name}'. Choose from: {', '.join(names)}.")
    out = args.out or HERE / "out" / args.menu.stem
    if out.is_file():
        raise ValueError(f"--out must be a folder, but {out} is a file. Choose another name.")

    pieces = Pieces(out / "pieces", menu.voice)
    test = "_test" if pieces.test else ""  # beeps never go into the folder you upload from
    folder = out / f"recordings{test}"

    def to_make(test: bool) -> list[tuple[str, str]]:
        return list(dict.fromkeys(line for r in menu.recordings for line in r["lines"]
                                  if r["file"] in redo or not pieces.path(*line, test).exists()))

    todo = to_make(pieces.test)
    damaged = [r["file"] for r in menu.recordings if any(line not in todo and pieces.damaged(*line) for line in r["lines"])]
    if damaged:
        raise ValueError(f"The saved sound for {', '.join(damaged)} is damaged. Make it again: add --redo {' '.join(damaged)} "
                         "to your command. Nothing was sent.")
    characters = sum(len(text) for _, text in todo)
    print(f"Menu checked: {len(menu.menus)} menu(s), {len(names)} recordings. Lines to make: {len(todo)} ({characters} characters).")

    if pieces.test:
        real = to_make(False)
        print(f"A real run would send {len(real)} line(s), {sum(len(text) for _, text in real)} characters.")

    unfinished = out / f"to_upload{test}.txt"  # files a stopped run was saving. They count as changed until a run finishes
    waiting = unfinished.read_text(encoding="utf-8").splitlines() if unfinished.exists() else []
    changed, made = [], {}
    for r in menu.recordings:
        samples = array("h")
        for line in r["lines"]:
            if line in todo:
                pieces.make(*line)
                todo.remove(line)
            samples += (array("h", bytes(int(GAP * RATE) * 2)) if samples else samples) + read_wav(pieces.path(*line).read_bytes())
        path, made[r["file"]] = folder / f"{r['file']}.wav", to_wav(samples)
        old = path.read_bytes() if path.exists() else None
        name = path.relative_to(folder).as_posix()
        state = "new" if old is None else "changed" if old != made[r["file"]] or name in waiting else "same"
        if state != "same":
            changed.append(name)
        print(f"  {r['file'] + '.wav':<22} {len(samples) / RATE:>5.1f}s  {state}")
    if changed:
        save(unfinished, "\n".join(changed).encode("utf-8"))
    for name in changed:
        save(folder / name, made[name.removesuffix(".wav")])
    preview = out / f"preview{test}.html"
    write_preview(preview, menu, folder.name, made)

    left = sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*.wav")
                  if p.relative_to(folder).with_suffix("").as_posix() not in made)
    if left:
        print(f"Note: no longer in the menu, so you can delete them: {', '.join(left)}")
    here = Path(os.path.relpath(out)) if out.resolve().is_relative_to(Path.cwd()) else out  # a short path when it can be
    print(f"Saved to {here}. Open {preview.name} to try the menu. Files to upload: "
          f"{'all' if len(changed) == len(names) else ', '.join(changed) or 'none, nothing changed'}. Characters: {characters}")
    unfinished.unlink(missing_ok=True)


if __name__ == "__main__":
    run(main)
