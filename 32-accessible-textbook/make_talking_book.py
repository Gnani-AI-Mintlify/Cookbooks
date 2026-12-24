"""Turn a textbook chapter (Markdown) into audio a blind student can move through by heading, with tables and maths read out properly.

Two steps, so a teacher reads every spoken line before anything is voiced:
    python3 make_talking_book.py prepare --chapter chapter.md --out out/book
    python3 make_talking_book.py render  --spoken out/book/spoken.json --voice Shivani

prepare is free: it turns tables into row-by-row speech and maths into words, by fixed rules.
render voices the checked text with Timbre 3: one clip per heading, paragraph, table, equation and
picture, a playlist per heading, and a navigation page (ncc.html) in the spirit of a DAISY talking book.
"""

from __future__ import annotations

import argparse
import html
import io
import json
import os
import re
import time
import wave
from datetime import datetime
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

AUDIO = AudioConfig(sample_rate=24000)  # speech only; small enough to copy a whole book to a phone
MAX_CHARS = 800  # longer blocks are split at sentence ends and joined back into one clip
TAIL_MS = {"heading": 800, "other": 500}  # silence after each clip, added locally, so it costs nothing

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


# The fixed words the program adds around the chapter's own text, and how it says maths, per language.
# To add a language, copy the hi-IN block, translate every value and keep the {names} as they are.
WORDS = {
    "hi-IN": {
        "stop": "।", "table": "सारणी", "figure": "चित्र", "page": "पृष्ठ",
        "size": "इसमें {cols} स्तंभ और {rows} पंक्तियाँ हैं।", "size_one": "इसमें {cols} स्तंभ और 1 पंक्ति है।",
        "row": "पंक्ति {n}।", "empty": "खाली",
        "labels": {"heading": "शीर्षक", "paragraph": "अनुच्छेद", "list": "सूची", "table": "सारणी",
                   "equation": "समीकरण", "figure": "चित्र"},
        "chapter": "पूरा अध्याय", "playlist": "इस भाग की प्लेलिस्ट",
        "how": "हर शीर्षक पर जाने के लिए अपने स्क्रीन रीडर में H दबाएँ। हर हिस्से के नीचे उसकी आवाज़ है।",
        "maths": {
            "=": "बराबर", "+": "धन", "-": "ऋण", "×": "गुणा", "\\times": "गुणा", "\\cdot": "गुणा",
            "÷": "भाग", "\\div": "भाग", "/": "बटा", ",": ",", "(": "कोष्ठक खुला", ")": "कोष्ठक बंद",
            "\\pi": "पाई", "\\Delta": "डेल्टा", "\\theta": "थीटा", "\\alpha": "अल्फ़ा", "\\lambda": "लैम्डा",
            "\\rho": "रो", "\\mu": "म्यू", "\\%": "प्रतिशत", "\\degree": "डिग्री",
        },
        "frac": "{top} बटा {bottom}", "frac_long": "भिन्न शुरू, {top}, बटा, {bottom}, भिन्न ख़त्म",
        "sqrt": "{x} का वर्गमूल", "sqrt_long": "वर्गमूल शुरू, {x}, वर्गमूल ख़त्म",
        "squared": "{x} का वर्ग", "cubed": "{x} का घन",
        "power": "{x} की घात {n}", "power_long": "{x} की घात शुरू, {n}, घात ख़त्म",
        "sub": "{x} {n}", "sub_long": "{x} पादांक शुरू, {n}, पादांक ख़त्म",
        "unit_squared": "वर्ग {u}", "unit_cubed": "घन {u}", "per": "प्रति",
        "letters": {"A": "ए", "B": "बी", "C": "सी", "D": "डी", "E": "ई", "F": "एफ़", "G": "जी", "H": "एच",
                    "I": "आई", "J": "जे", "K": "के", "L": "एल", "M": "एम", "N": "एन", "O": "ओ", "P": "पी",
                    "Q": "क्यू", "R": "आर", "S": "एस", "T": "टी", "U": "यू", "V": "वी", "W": "डब्ल्यू",
                    "X": "एक्स", "Y": "वाई", "Z": "ज़ेड"},
        "units": {"N": "न्यूटन", "Pa": "पास्कल", "m": "मीटर", "cm": "सेंटीमीटर", "mm": "मिलीमीटर",
                  "km": "किलोमीटर", "kg": "किलोग्राम", "g": "ग्राम", "s": "सेकंड", "h": "घंटा", "J": "जूल",
                  "W": "वाट", "L": "लीटर", "mL": "मिलीलीटर", "V": "वोल्ट", "A": "एम्पियर", "Ω": "ओम",
                  "°C": "डिग्री सेल्सियस", "K": "केल्विन", "Hz": "हर्ट्ज़"},
        # Short forms Hindi textbooks use in sentences. Read as written, सेमी sounds like "se-mi".
        "unit_short": {"सेमी": "सेंटीमीटर", "से.मी.": "सेंटीमीटर", "मिमी": "मिलीमीटर", "मि.मी.": "मिलीमीटर",
                       "किमी": "किलोमीटर", "कि.मी.": "किलोमीटर", "मी": "मीटर", "मी.": "मीटर",
                       "किग्रा": "किलोग्राम", "कि.ग्रा.": "किलोग्राम", "ग्रा": "ग्राम", "ग्रा.": "ग्राम",
                       "मिली": "मिलीलीटर", "ली": "लीटर", "ली.": "लीटर"},
    },
    "en-IN": {
        "stop": ".", "table": "Table", "figure": "Figure", "page": "Page",
        "size": "It has {cols} columns and {rows} rows.", "size_one": "It has {cols} columns and 1 row.",
        "row": "Row {n}.", "empty": "empty",
        "labels": {"heading": "Heading", "paragraph": "Paragraph", "list": "List", "table": "Table",
                   "equation": "Equation", "figure": "Figure"},
        "chapter": "Whole chapter", "playlist": "Playlist for this part",
        "how": "Press H in your screen reader to move from heading to heading. Each part has its audio below it.",
        "maths": {
            "=": "equals", "+": "plus", "-": "minus", "×": "times", "\\times": "times", "\\cdot": "times",
            "÷": "divided by", "\\div": "divided by", "/": "over", ",": ",", "(": "open bracket",
            ")": "close bracket", "\\pi": "pi", "\\Delta": "delta", "\\theta": "theta", "\\alpha": "alpha",
            "\\lambda": "lambda", "\\rho": "rho", "\\mu": "mu", "\\%": "percent", "\\degree": "degrees",
        },
        "frac": "{top} over {bottom}", "frac_long": "start fraction, {top}, over, {bottom}, end fraction",
        "sqrt": "the square root of {x}", "sqrt_long": "start root, {x}, end root",
        "squared": "{x} squared", "cubed": "{x} cubed", "power": "{x} to the power {n}",
        "power_long": "{x} to the power, start, {n}, end power",
        "sub": "{x} {n}", "sub_long": "{x} subscript, start, {n}, end subscript",
        "unit_squared": "square {u}", "unit_cubed": "cubic {u}", "per": "per",
        "letters": {c: c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"},
        "units": {"N": "newton", "Pa": "pascal", "m": "metre", "cm": "centimetre", "mm": "millimetre",
                  "km": "kilometre", "kg": "kilogram", "g": "gram", "s": "second", "h": "hour",
                  "J": "joule", "W": "watt", "L": "litre", "mL": "millilitre", "V": "volt",
                  "A": "ampere", "Ω": "ohm", "°C": "degree Celsius", "K": "kelvin", "Hz": "hertz"},
    },
}
KINDS = ("heading", "paragraph", "list", "table", "equation", "figure")


def words_for(language: str) -> dict:
    if language not in WORDS:
        raise ValueError(f"Language {language} has no fixed words yet. Add a block for it to WORDS "
                         f"at the top of make_talking_book.py. Ready now: {', '.join(WORDS)}.")
    return WORDS[language]


# ---------------------------------------------------------------------------
# Maths into words, by fixed rules, so the same equation always sounds the same
# ---------------------------------------------------------------------------

TEXT_RE = re.compile(r"\\(?:text|mathrm)\s*\{([^{}]*)\}")
MATHS_TOKEN = re.compile(r"\x01\d+\x01|\d{1,3}(?:,\d{2,3})*,\d{3}(?![\d,])(?:\.\d+)?|\d+(?:\.\d+)?|\\[A-Za-z]+|\\.|[A-Za-z]|[^\x00-\x7F\s×÷Ω°]+|\S")
SKIP = {"\\ ", "\\,", "\\;", "\\!", "\\quad", "\\left", "\\right"}  # spacing and sizing: nothing to say


class MathsReader:
    """Reads school maths written in LaTeX (the text between $ signs) aloud, word by word.

    Covers numbers, letters, + - = × ÷, fractions, powers, subscripts, square roots, brackets,
    a few Greek letters and units written as \\text{N/m}^2. Anything else stops with a clear error.
    """

    def __init__(self, source: str, words: dict, where: str):
        self.texts: list[str] = []

        def hold(match) -> str:  # \text{...} is taken out whole, so the spaces inside it are kept
            self.texts.append(match.group(1))
            return f" \x01{len(self.texts) - 1}\x01 "

        self.tokens = [t for t in MATHS_TOKEN.findall(TEXT_RE.sub(hold, source)) if t not in SKIP]
        self.pos, self.w, self.source, self.where = 0, words, source, where

    def fail(self, why: str) -> ValueError:
        return ValueError(f"{self.where}: the maths ${self.source}$ {why}")

    def peek(self) -> str | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self) -> str:
        if self.pos >= len(self.tokens):
            raise self.fail("ends too early. Check its { } brackets.")
        self.pos += 1
        return self.tokens[self.pos - 1]

    def read(self) -> str:
        words = self.expr(None)
        return " ".join(w for w in words if w)

    def expr(self, until: str | None) -> list[str]:
        out: list[str] = []
        while self.peek() is not None and self.peek() != until:
            out += self.with_powers(*self.atom())
        if until and self.peek() is None:
            raise self.fail(f"has a {'{' if until == '}' else '('} with no matching {until}.")
        if until:
            self.take()
        return out

    def compound(self, words: list[str]) -> bool:
        """True if a fraction's top or bottom, a root or a power holds more than one item, like a + b, 2gh or v^2.
        A number with its unit, like 20 newton or 0.08 square metre, is one item."""
        names = list(self.w["units"].values())
        units = {self.w["per"], *names, *(self.w[k].format(u=u) for k in ("unit_squared", "unit_cubed") for u in names)}
        rest = words[1:] if words and words[0][0].isdigit() else words
        if all(word in units for word in rest):
            return False
        return len(words) > 1 or " " in words[0]

    def beside(self, start: int) -> bool:
        """True if the item that began at token start has another item right next to it, as in \\frac{1}{2}m or g\\sqrt{h}."""
        def is_item(t: str | None) -> bool:
            return t is not None and not t.startswith("\x01") and (t.isalnum() or t[0].isdigit() or t[0] == "\\" and
                                                                   t not in ("\\times", "\\cdot", "\\div", "\\%"))
        before = self.tokens[start - 1] if start else None
        return is_item(self.peek()) or self.peek() in ("(", "{", "^") or is_item(before) or before in (")", "}")

    def wrap(self, key: str, start: int, **parts: list[str]) -> str:
        """\\frac and \\sqrt. With more than one item inside, or an item right beside it, the start and end are
        said too, so the student knows exactly where the fraction or root begins and ends."""
        long = self.beside(start) or any(self.compound(p) for p in parts.values())
        return self.w[key + ("_long" if long else "")].format(**{k: " ".join(v) for k, v in parts.items()})

    def group(self) -> list[str]:
        """One argument, as after \\frac or ^: {...} or a single item."""
        if self.peek() == "{":
            self.take()
            return self.expr("}")
        return self.with_powers(*self.atom())

    def atom(self) -> tuple[list[str], list[str]]:
        """Words for the next item, and the unit words if it is a unit (so a power can say "square metre")."""
        start, t = self.pos, self.take()
        w = self.w
        if t == "{":
            return self.expr("}"), []
        if t in ("}", ")"):
            raise self.fail(f"has a {t} with no matching {'{' if t == '}' else '('}.")
        if t == "(":  # the whole bracket is one item, so (a + b)^2 squares all of it
            return [w["maths"]["("], *self.expr(")"), w["maths"][")"]], []
        if t[0].isdigit():
            return [t], []
        if t.startswith("\x01"):
            return self.units(self.texts[int(t.strip("\x01"))])
        if t == "\\frac":
            top, bottom = self.group(), self.group()
            return [self.wrap("frac", start, top=top, bottom=bottom)], []
        if t == "\\sqrt":
            return [self.wrap("sqrt", start, x=self.group())], []
        if t in ("\\text", "\\mathrm"):
            raise self.fail(f"has {t} without {{ }} around its words.")
        if t in w["maths"]:
            return [w["maths"][t]], []
        if len(t) == 1 and t.upper() in w["letters"]:
            return [w["letters"][t.upper()]], []
        if t.startswith("\\"):
            raise self.fail(f"uses {t}, which has no spoken words yet. Add it to \"maths\" in WORDS at the top "
                            "of make_talking_book.py, or write it another way.")
        if not t.isascii():  # a word in the chapter's own script, such as \text{दाब}: say it as written
            return [t], []
        raise self.fail(f"uses {t!r}, which has no spoken words yet. Add it to \"maths\" in WORDS at the top "
                        "of make_talking_book.py.")

    def units(self, raw: str) -> tuple[list[str], list[str]]:
        """\\text{N/m} becomes newton per metre. Words in the chapter's own script are said as written."""
        if not re.search(r"[A-Za-z°Ω]", raw):  # \text{दाब} or \text{ और }: plain words
            return [raw.strip()], []
        parts = [p.strip() for p in raw.split("/")]
        unknown = [p for p in parts if p not in self.w["units"]]
        if unknown:
            raise self.fail(f"uses the unit {unknown[0]!r}, which has no spoken words yet. Add it to \"units\" "
                            "in WORDS at the top of make_talking_book.py.")
        words = []
        for k, p in enumerate(parts):
            words += ([self.w["per"]] if k else []) + [self.w["units"][p]]
        return words, words

    def with_powers(self, words: list[str], unit: list[str]) -> list[str]:
        while self.peek() in ("^", "_"):
            op = self.take()
            n_words = self.group()
            n_text, long = " ".join(n_words), "_long" if self.compound(n_words) else ""
            if op == "_":
                words = [self.w["sub" + long].format(x=" ".join(words), n=n_text)]
            elif unit and n_text in ("2", "3"):  # m^2 is "square metre": the power goes on the last unit
                key = "unit_squared" if n_text == "2" else "unit_cubed"
                words = words[:-1] + [self.w[key].format(u=words[-1])]
                unit = []
            else:
                key = {"2": "squared", "3": "cubed"}.get(n_text)
                words = [self.w[key].format(x=" ".join(words)) if key
                         else self.w["power" + long].format(x=" ".join(words), n=n_text)]
                unit = []
        return words


def say_maths(source: str, words: dict, where: str) -> str:
    return MathsReader(source, words, where).read()


# ---------------------------------------------------------------------------
# Reading the chapter: Markdown into blocks
# ---------------------------------------------------------------------------

INLINE_MATHS = re.compile(r"(?<![$\\])\$(?!\$)([^$\n]+?)\$(?!\$)")
PAGE_RE = re.compile(r"^<!--\s*page\s+(\S+)\s*-->$", re.I)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
IMAGE_RE = re.compile(r"^!\[(.*)\]\(([^)]*)\)$")
LIST_RE = re.compile(r"^([-*+]|\d+[.)])\s+(.+)$")


def table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def parse_chapter(path: Path, words: dict) -> list[dict]:
    """Blocks in reading order: heading, paragraph, list, table, equation and figure."""
    blocks: list[dict] = []
    para: list[str] = []
    items: list[str] = []
    page = None
    lines = path.read_text(encoding="utf-8").splitlines()

    def add(block: dict) -> None:
        nonlocal page
        if page is not None:
            block["page"] = page
            page = None
        blocks.append(block)

    def flush(n: int) -> None:
        if para:
            add({"kind": "paragraph", "source": " ".join(para), "line": n - len(para)})
            para.clear()
        if items:
            add({"kind": "list", "source": list(items), "line": n - len(items)})
            items.clear()

    i, in_code = 0, False
    while i < len(lines):
        n, line = i + 1, lines[i].strip()
        i += 1
        if line.startswith("```"):
            flush(n)
            in_code = not in_code
            continue
        if in_code:
            continue
        if not line:
            flush(n)
        elif match := PAGE_RE.match(line):
            flush(n)
            page = match.group(1)
        elif line.startswith("$$"):
            flush(n)
            body = line[2:]
            while len(body.rstrip()) < 2 or not body.rstrip().endswith("$$"):
                if i >= len(lines) or not lines[i].strip():  # an equation never spans a blank line
                    raise ValueError(f"The equation that starts on line {n} of {path.name} has no closing $$.")
                body += " " + lines[i].strip()
                i += 1
            body = body.rstrip()[:-2].strip()
            if not body:
                raise ValueError(f"The equation on line {n} of {path.name} is empty.")
            add({"kind": "equation", "source": body, "line": n})
        elif match := HEADING_RE.match(line):
            flush(n)
            add({"kind": "heading", "level": len(match.group(1)), "source": match.group(2), "line": n})
        elif line.startswith("|"):
            flush(n)
            rows = [line]
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            if len(rows) < 3 or not re.fullmatch(r"[|:\-\s]+", rows[1]):
                raise ValueError(f"The table on line {n} of {path.name} needs a header row, a line like "
                                 "|---|---| under it, and at least one row of values.")
            header, body = table_cells(rows[0]), [table_cells(r) for r in rows[2:]]
            for k, row in enumerate(body):
                if len(row) != len(header):
                    raise ValueError(f"Row {k + 1} of the table on line {n} of {path.name} has {len(row)} "
                                     f"cells, but the header has {len(header)}. Every row needs the same number of |.")
            caption = None
            last = blocks[-1] if blocks else None
            if last and last["kind"] == "paragraph" and last["source"].startswith(words["table"]) and "page" not in last:
                caption = blocks.pop()["source"]  # "सारणी 8.1: ..." right above the table is its caption
            add({"kind": "table", "source": {"caption": caption, "header": header, "rows": body}, "line": n})
        elif match := IMAGE_RE.match(line):
            flush(n)
            if not match.group(1).strip():
                raise ValueError(f"The picture on line {n} of {path.name} has no description. Write what it shows "
                                 "between [ and ], for a student who can't see it.")
            add({"kind": "figure", "source": match.group(1).strip(), "line": n})
        elif match := LIST_RE.match(line):
            if para:
                flush(n)
            items.append(match.group(2))
        else:
            if items:
                flush(n)
            para.append(line.lstrip("> ").strip())
    flush(len(lines) + 1)
    if not any(b["kind"] == "heading" for b in blocks):
        raise ValueError(f"{path.name} has no headings. Start each part with # or ## so students can move between them.")
    return blocks


def clean_inline(text: str, words: dict, where: str) -> str:
    """Markdown to plain words, with each piece of maths between $ signs said in words."""
    found: list[str] = []

    def hold(match) -> str:
        maths = match.group(1).strip()
        if not maths:
            raise ValueError(f"{where} has an empty pair of $ signs.")
        found.append(say_maths(maths, words, where))
        return f"\x00{len(found) - 1}\x00"

    text = INLINE_MATHS.sub(hold, text)  # set maths aside first, so x_1 is not taken for italics
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)  # pictures inside a line: keep the description
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)  # links: keep the link text
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"(\*\*|__|\*|_)(.+?)\1", r"\2", text)  # bold and italics
    text = expand_units(text, words)  # before the maths goes back, so only the sentence's own words change
    text = re.sub(r"\x00(\d+)\x00", lambda m: found[int(m.group(1))], text)
    return re.sub(r"\s+", " ", text).strip()


PROSE_UNITS = ("cm", "mm", "km", "kg", "mL", "Hz", "Pa", "°C", "m", "g")  # safe to expand after a number


def expand_units(text: str, words: dict) -> str:
    """'5cm' or '5 सेमी' in a sentence becomes '5 सेंटीमीटर', so the voice never spells out a short form."""
    table = {u: words["units"][u] for u in PROSE_UNITS} | {"ml": words["units"]["mL"]} | words.get("unit_short", {})
    keys = "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True))
    return re.sub(rf"(\d)\s?({keys})(?![\w\u0900-\u0963\u0966-\u097f])", lambda m: f"{m[1]} {table[m[2]]}", text)


def end_with_stop(text: str, words: dict) -> str:
    return text if text[-1:] in ".!?।:;" else text + words["stop"]


def spoken_text(block: dict, words: dict, chapter: str) -> str:
    """What the student hears for one block."""
    kind, source = block["kind"], block["source"]
    where = f"Line {block['line']} of {chapter}"
    say = lambda text: clean_inline(text, words, where)  # noqa: E731
    if kind == "equation":
        text = f"<slow> {end_with_stop(say_maths(source, words, where), words)}"  # maths is easier to follow slower
    elif kind == "list":
        text = " ".join(end_with_stop(say(item), words) for item in source)
    elif kind == "figure":
        text = f"{words['figure']}: {end_with_stop(say(source), words)}"
    elif kind == "table":
        header = [say(h) for h in source["header"]]
        rows = source["rows"]
        parts = [end_with_stop(say(source["caption"]), words)] if source["caption"] else [f"{words['table']}."]
        parts.append((words["size_one"] if len(rows) == 1 else words["size"]).format(cols=len(header), rows=len(rows)))
        for n, row in enumerate(rows, start=1):  # every value with its column name, as a screen reader does
            cells = [f"{h}: {say(c) or words['empty']}" for h, c in zip(header, row)]
            parts.append(f"{words['row'].format(n=n)} {'; '.join(cells)}{words['stop']}")
        text = " ".join(parts)
    else:
        text = say(source)
    check_tags(text)
    return text


def with_page(block: dict, words: dict) -> str:
    """The text to send to Timbre. A new printed page is said first, so the student can follow "open page 113"."""
    if block.get("page"):
        return f"{words['page']} {block['page']}{words['stop']} {block['text']}"
    return block["text"]


# ---------------------------------------------------------------------------
# prepare: the chapter into spoken.json, for a teacher to read (free, nothing is sent)
# ---------------------------------------------------------------------------

def prepare(args) -> None:
    words = words_for(args.language)
    blocks = parse_chapter(args.chapter, words)
    out_blocks, maths_count = [], 0
    print(f"Chapter {args.chapter.name}: {len(blocks)} blocks.")
    for n, block in enumerate(blocks, start=1):
        entry = {"id": f"b{n:02d}", "kind": block["kind"]}
        if block["kind"] == "heading":
            entry["level"] = block["level"]
        if "page" in block:
            entry["page"] = block["page"]
        entry["text"] = spoken_text(block, words, args.chapter.name)
        maths_count += block["kind"] == "equation" or bool(INLINE_MATHS.search(json.dumps(block["source"], ensure_ascii=False)))
        out_blocks.append(entry)
        kind = f"{block['kind']} {block['level']}" if block["kind"] == "heading" else block["kind"]
        print(f"  {entry['id']}  {kind:<10} {TAG_RE.sub('', entry['text']).strip()[:62]}")

    title = next(b["text"] for b in out_blocks if b["kind"] == "heading")
    spoken = {"_note": "Read every \"text\": it is exactly what the student will hear. Fix a line by editing its "
                       "text, keeping the quotes, then run render.",
              "chapter": args.chapter.name, "title": title, "language": args.language, "blocks": out_blocks}
    args.out.mkdir(parents=True, exist_ok=True)
    path, text = args.out / "spoken.json", json.dumps(spoken, ensure_ascii=False, indent=2)
    if path.exists() and path.read_text(encoding="utf-8") != text:  # a teacher may have corrected it: keep that copy
        kept = path.with_name(f"spoken_{datetime.now():%Y%m%d-%H%M%S-%f}.json")
        path.replace(kept)
        print(f"Note: the spoken.json already there was different. It is kept as {kept.name}, with any corrections you made.")
    path.write_text(text, encoding="utf-8")
    chars = sum(len(with_page(b, words)) for b in out_blocks)
    print(f"Saved spoken.json to {args.out}: {len(out_blocks)} clips to make, {maths_count} with maths, "
          f"about {chars} billable characters.")
    print(f"Next: read {args.out / 'spoken.json'}, then run render.")


# ---------------------------------------------------------------------------
# Audio helpers
# ---------------------------------------------------------------------------

def read_wav(data: bytes):
    with wave.open(io.BytesIO(data)) as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    if not frames and len(data) > 44:  # some streamed WAVs carry a zero data size
        frames = data[44:]
    return params, frames


def write_wav(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames)


def seconds_of(path: Path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


SENTENCE_END = re.compile(r"(?<=[.!?।])\s+")


def split_long(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Split at sentence ends and carry the active tag into the next chunk."""
    if len(text) <= max_chars:
        return [text]
    chunks, current = [], ""
    for sentence in SENTENCE_END.split(text):
        if current and len(current) + len(sentence) + 1 > max_chars:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    carried, active = [], None
    for chunk in chunks:
        first = TAG_RE.match(chunk.lstrip())
        if active and not (first and first.group(1) != "pauses"):
            chunk = f"<{active}> {chunk}"
        carried.append(chunk)
        delivery = [t for t in TAG_RE.findall(chunk) if t != "pauses"]
        if delivery:
            active = delivery[-1]
    return carried


def clip_entry(block: dict, voice: str, language: str, speed: float | None) -> dict:
    """Everything that decides how a clip sounds. The same entry means the saved clip can be used again."""
    return {"text": with_page(block, WORDS[language]), "voice": voice, "language": language, "speed": speed}


def render_clip(client: TimbreClient, manifest: dict, path: Path, block: dict, voice: str,
                language: str, speed: float | None) -> int:
    """Voice one block into one clip. Returns billable characters: 0 if this text was already voiced."""
    entry = clip_entry(block, voice, language, speed)
    old = manifest.get(path.name, {})
    if {k: old.get(k) for k in entry} == entry and path.exists():
        return 0
    for name, other in manifest.items():  # a paragraph added above shifts the numbers: reuse, don't pay again
        if name != path.name and {k: other.get(k) for k in entry} == entry and (path.parent / name).exists():
            path.write_bytes((path.parent / name).read_bytes())
            manifest[path.name] = entry
            return 0
    params, frames, billable = None, [], 0
    for chunk in split_long(entry["text"]):
        audio = client.synthesize(chunk, voice=voice, model=MODEL, language=language, speed=speed, audio_config=AUDIO)
        billable += len(chunk)
        p, f = read_wav(audio)
        params = params or p
        frames.append(f)
    ms = TAIL_MS["heading" if block["kind"] == "heading" else "other"]
    frames.append(b"\x00" * int(params.framerate * ms / 1000) * params.sampwidth * params.nchannels)
    write_wav(path, params, b"".join(frames))
    manifest[path.name] = entry
    return billable


def reuse_moved_clips(manifest: dict, wanted: dict[Path, dict]) -> None:
    """A paragraph added above shifts every number after it. Copy each clip that only moved to its new place,
    reading them all before any is overwritten, so only the new paragraph is paid for."""
    fields = ("text", "voice", "language", "speed")
    have = {json.dumps({k: old.get(k) for k in fields}): name for name, old in manifest.items()}
    moved = {}
    for path, entry in wanted.items():
        name = have.get(json.dumps({k: entry[k] for k in fields}))
        now = {k: manifest.get(path.name, {}).get(k) for k in fields}
        if name and (now != entry or not path.exists()) and (path.parent / name).exists():
            moved[path] = ((path.parent / name).read_bytes(), entry)
    for path, (audio, entry) in moved.items():
        path.write_bytes(audio)
        manifest[path.name] = entry


# ---------------------------------------------------------------------------
# render: clips, playlists and the navigation files
# ---------------------------------------------------------------------------

def load_spoken(path: Path) -> dict:
    """Read spoken.json and check every block before the first paid request."""
    spoken = json.loads(path.read_text(encoding="utf-8"))
    words_for(spoken["language"])
    blocks = spoken["blocks"]
    if not blocks:
        raise ValueError(f"{path.name} has no blocks. Run prepare first.")
    ids = [b["id"] for b in blocks]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Block ids in {path.name} must be unique.")
    for b in blocks:
        if b["kind"] not in KINDS:
            raise ValueError(f"{b['id']} in {path.name} has kind {b['kind']!r}. Use one of: {', '.join(KINDS)}.")
        if b["kind"] == "heading" and b.get("level") not in range(1, 7):
            raise ValueError(f"{b['id']} in {path.name} is a heading, so it needs a level from 1 to 6.")
        if not TAG_RE.sub("", b["text"]).strip():
            raise ValueError(f"{b['id']} in {path.name} has no text to speak.")
        if re.search(r"[\\$|]", b["text"]):
            raise ValueError(f"{b['id']} in {path.name} still has $, \\ or | in its text. "
                             "Write the maths or table out in words.")
        check_tags(b["text"])
    if not any(b["kind"] == "heading" for b in blocks):
        raise ValueError(f"{path.name} has no headings, so there is nothing to move between.")
    return spoken


def el(name: str, body: str = "", **attrs) -> str:
    """One HTML element. Built from parts so the sample-tag check never mistakes HTML for audio tags."""
    attr = "".join(f' {k.rstrip("_").replace("_", "-")}="{html.escape(str(v))}"' for k, v in attrs.items())
    return f"<{name}{attr}>{body}</{name}>"


def slug(text: str) -> str:
    """ASCII part of a heading for a file name: "8.1 बल क्या है?" becomes "8-1"."""
    return "-".join(re.findall(r"[0-9A-Za-z]+", text)).lower()[:30]


def track_name(clip: dict, length: int) -> str:
    """What a player or screen reader announces for a clip: "समीकरण: पी बराबर ...". No label twice."""
    text = clip["display"]
    if not text.startswith(clip["label"]):
        text = f"{clip['label']}: {text}"
    return text[:length]


def m3u8(title: str, clips: list[dict], prefix: str) -> str:
    lines = ["#EXTM3U", f"#PLAYLIST:{title}"]
    for c in clips:
        lines += [f"#EXTINF:{round(c['seconds'])},{track_name(c, 70)}", prefix + c["file"]]
    return "\n".join(lines) + "\n"


def remove_old_playlists(out: Path) -> None:
    """Delete the section playlists of the last render: their names are old, but the clips they play are new.

    Only the ones navigation.json lists are deleted, so a playlist you made or copied yourself stays."""
    try:
        sections = json.loads((out / "navigation.json").read_text(encoding="utf-8"))["sections"]
    except (FileNotFoundError, ValueError, KeyError, TypeError):
        return  # no earlier render, or not our file: leave everything
    for section in sections:
        (out / "sections" / Path(section["playlist"]).name).unlink(missing_ok=True)


def render(args) -> None:
    spoken = load_spoken(args.spoken)
    check_voice(args.voice, "--voice")
    if args.speed is not None and args.speed not in SPEEDS:
        raise ValueError("--speed must be 0.8, 1.0 or 1.2.")
    out = args.out or args.spoken.parent
    language, words, blocks = spoken["language"], WORDS[spoken["language"]], spoken["blocks"]

    client = TimbreClient()
    audio_dir = out / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = audio_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    clips, billable, cursor = [], 0, 0.0
    paths = [audio_dir / f"{n:03d}_{block['kind']}.wav" for n, block in enumerate(blocks, start=1)]
    try:
        reuse_moved_clips(manifest, {p: clip_entry(b, args.voice, language, args.speed) for p, b in zip(paths, blocks)})
        for n, (path, block) in enumerate(zip(paths, blocks), start=1):
            billable += render_clip(client, manifest, path, block, args.voice, language, args.speed)
            secs = seconds_of(path)
            clip = {"id": block["id"], "kind": block["kind"], "file": f"audio/{path.name}", "start": round(cursor, 2),
                    "seconds": round(secs, 2), "display": TAG_RE.sub("", block["text"]).strip(),
                    "label": words["labels"][block["kind"]], "level": block.get("level"), "page": block.get("page")}
            clips.append(clip)
            cursor += secs
            print(f"  {n:02d}  {block['kind']:<9} {secs:5.1f}s  {clip['display'][:58]}")
    finally:  # keep what was voiced, so a re-run after an error doesn't pay again
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # A heading's part runs until the next heading at the same or a higher level, so 8.2 includes example 8.1.
    sections, playlists = [], {}
    (out / "sections").mkdir(exist_ok=True)
    for k, clip in enumerate(clips):
        if clip["kind"] != "heading":
            continue
        end = next((j for j in range(k + 1, len(clips))
                    if clips[j]["kind"] == "heading" and clips[j]["level"] <= clip["level"]), len(clips))
        part = clips[k:end]
        name = f"{len(sections) + 1:02d}{'_' + slug(clip['display']) if slug(clip['display']) else ''}.m3u8"
        playlists[name] = m3u8(clip["display"], part, "../")
        sections.append({"id": clip["id"], "level": clip["level"], "title": clip["display"],
                         "playlist": f"sections/{name}", "start": clip["start"],
                         "seconds": round(sum(c["seconds"] for c in part), 1), "clips": [c["id"] for c in part]})
    remove_old_playlists(out)  # before navigation.json is written, because it lists them
    (out / "chapter.m3u8").write_text(m3u8(spoken["title"], clips, ""), encoding="utf-8")

    pages = [{"page": c["page"], "clip": c["id"], "start": c["start"]} for c in clips if c["page"]]
    nav = {"title": spoken["title"], "language": language, "voice": args.voice, "speed": args.speed,
           "total_seconds": round(cursor, 1), "sections": sections, "pages": pages,
           "clips": [{k: v for k, v in c.items() if k not in ("label", "display") and v is not None}
                     | {"text": c["display"]} for c in clips]}
    (out / "navigation.json").write_text(json.dumps(nav, ensure_ascii=False, indent=2), encoding="utf-8")
    for name, text in playlists.items():
        (out / "sections" / name).write_text(text, encoding="utf-8")
    write_ncc(out / "ncc.html", args.template, spoken, clips, sections, words, cursor)
    print(f"Saved {len(clips)} clips, {len(sections)} section playlists, chapter.m3u8, ncc.html and "
          f"navigation.json to {out} ({cursor / 60:.1f} min). Billable characters: {billable}")


def write_ncc(path: Path, template: Path, spoken: dict, clips: list[dict], sections: list[dict],
              words: dict, total: float) -> None:
    """The navigation page: real h1 to h6 headings a screen reader can jump between, each part's audio under it."""
    from string import Template

    playlist = {s["id"]: s["playlist"] for s in sections}
    body = []
    for c in clips:
        if c["page"]:
            body.append(el("p", html.escape(f"{words['page']} {c['page']}"), class_="page-normal", id=f"page-{c['page']}"))
        audio = el("audio", "", controls="controls", preload="none", src=c["file"], aria_label=track_name(c, 90))
        if c["kind"] == "heading":
            body.append(el(f"h{c['level']}", html.escape(c["display"]), id=c["id"]))
            body.append(el("p", audio + " " + el("a", html.escape(words["playlist"]), href=playlist[c["id"]]), class_="clip"))
        else:
            body.append(el("div", el("p", html.escape(c["display"])) + audio, class_=f"clip {c['kind']}", id=c["id"]))
    fields = {"lang": spoken["language"].split("-")[0], "title": html.escape(spoken["title"]),
              "how": html.escape(words["how"]), "chapter": html.escape(words["chapter"]),
              "depth": max(s["level"] for s in sections), "pages": len([c for c in clips if c["page"]]),
              "total_time": time.strftime("%H:%M:%S", time.gmtime(round(total))), "body": "\n".join(body)}
    path.write_text(Template(template.read_text(encoding="utf-8")).substitute(fields), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="turn the chapter into spoken.json for a teacher to read (free)")
    p.add_argument("--chapter", type=Path, default=HERE / "chapter.md")
    p.add_argument("--language", default="hi-IN", help="language of the chapter: hi-IN or en-IN")
    p.add_argument("--out", type=Path, default=HERE / "out/book")
    r = sub.add_parser("render", help="voice spoken.json into clips, playlists and navigation files")
    r.add_argument("--spoken", type=Path, default=HERE / "out/book/spoken.json")
    r.add_argument("--out", type=Path, help="where to save the audio book (default: the folder spoken.json is in)")
    r.add_argument("--voice", default="Shivani")
    r.add_argument("--speed", type=float, help="0.8, 1.0 or 1.2; leave out for normal speed")
    r.add_argument("--template", type=Path, default=HERE / "ncc_template.html")
    args = parser.parse_args()
    {"prepare": prepare, "render": render}[args.command](args)


if __name__ == "__main__":
    run(main)
