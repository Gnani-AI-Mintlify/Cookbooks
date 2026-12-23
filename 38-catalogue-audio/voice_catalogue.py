"""Turn a product catalogue CSV into spoken product descriptions in four languages: Evon translates, Timbre 3 speaks.

Re-runs compare every row with the last run, so only new or changed products are translated and voiced again.

Voice the sample catalogue (4 products, Hindi, English, Marathi and Tamil):
    python3 voice_catalogue.py
Next week's export, with one product changed, one added and one removed:
    python3 voice_catalogue.py --catalogue catalogue_week2.csv
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import re
import struct
import time
import unicodedata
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

# The output format, in one place. Ogg Opus keeps files small for a product page. For WAV instead, use
# AudioConfig(sample_rate=24000): files are named .wav and lengths are still read. A change here re-makes every clip.
AUDIO = AudioConfig(sample_rate=48000, encoding="oggopus", container="ogg")
EXT = "." + AUDIO["container"]  # .ogg, or .wav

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


def check_tags(text: str, where: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {where}: {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


LANGUAGE_NAMES = {
    "hi-IN": "Hindi", "en-IN": "Indian English", "mr-IN": "Marathi", "ta-IN": "Tamil", "te-IN": "Telugu",
    "kn-IN": "Kannada", "ml-IN": "Malayalam", "bn-IN": "Bengali", "gu-IN": "Gujarati", "pa-IN": "Punjabi",
}
# The Unicode block each language is written in, to catch a "translation" that came back in English.
SCRIPTS = {
    "hi-IN": (0x0900, 0x097F), "mr-IN": (0x0900, 0x097F), "bn-IN": (0x0980, 0x09FF), "pa-IN": (0x0A00, 0x0A7F),
    "gu-IN": (0x0A80, 0x0AFF), "ta-IN": (0x0B80, 0x0BFF), "te-IN": (0x0C00, 0x0C7F), "kn-IN": (0x0C80, 0x0CFF),
    "ml-IN": (0x0D00, 0x0D7F),
}
SKU_RE = re.compile(r"^[A-Za-z0-9._-]+$")  # the SKU becomes the file name, so keep it file-safe
# Shop exports (Shopify, WooCommerce) put HTML in descriptions. These are removed before anything is spoken.
HTML_RE = re.compile(r"</?(p|br|b|strong|i|em|u|span|div|ul|ol|li|h[1-6]|a)(\s[^<>]*)?/?>", re.I)
NUMBER_RE = re.compile(r"[0-9]+")  # 0-9 only: a Hindi digit like ३ counts as a changed number


# ---------------------------------------------------------------------------
# Read and check the settings and the catalogue, before anything is paid for
# ---------------------------------------------------------------------------

def load_store(path: Path) -> dict:
    store = json.loads(path.read_text(encoding="utf-8-sig"))  # -sig: Notepad may add an invisible mark at the start
    for key in ("source_language", "voices"):
        if key not in store:
            raise ValueError(f"{path.name} needs a {key!r} field.")
    voices = store["voices"]
    if not isinstance(voices, dict) or not voices:
        raise ValueError(f"\"voices\" in {path.name} must list at least one language and its voice, "
                         "like {\"hi-IN\": \"Shivani\"}.")
    for language, voice in voices.items():
        if language not in LANGUAGE_NAMES:
            raise ValueError(f"'{language}' in {path.name} is not a language this program knows. "
                             f"Use one of: {', '.join(LANGUAGE_NAMES)}.")
        check_voice(voice, language)
    if store["source_language"] not in LANGUAGE_NAMES:
        raise ValueError(f"source_language '{store['source_language']}' is not a language this program knows. "
                         f"Use one of: {', '.join(LANGUAGE_NAMES)}.")
    store.setdefault("max_chars", 400)
    return store


def clean_html(text: str) -> str:
    """Drop HTML tags and entities from a shop export, keep Timbre's audio tags."""
    return " ".join(html.unescape(HTML_RE.sub(" ", text)).split())


def load_catalogue(path: Path, max_chars: int) -> list[dict]:
    """The products, checked. To read another format, change only how `rows` is made: a list of dicts
    with sku, name and description keys. Everything below it stays the same."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:  # -sig: Excel adds an invisible mark at the start
            rows = list(csv.DictReader(f))
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8. In Excel, use File > Save As > "
                         "\"CSV UTF-8 (Comma delimited)\".") from None
    if not rows:
        raise ValueError(f"{path.name} has no products in it.")
    columns = [c.strip().lower() for c in rows[0].keys() if c]
    for needed in ("sku", "name", "description"):
        if needed not in columns:
            raise ValueError(f"{path.name} needs a column called {needed!r}. Its columns are: {', '.join(columns)}.")
    products, seen = [], set()
    for line, row in enumerate(rows, start=2):  # line 1 is the header
        # Skip cells past the last heading (key None); numbers from a JSON or database source become text.
        row = {k.strip().lower(): ("" if v is None else str(v)).strip() for k, v in row.items() if k}
        sku = row["sku"]
        if not SKU_RE.match(sku):
            raise ValueError(f"Line {line} of {path.name}: the SKU {sku!r} must be letters, digits, '-', '_' or '.', "
                             "with no spaces, because it becomes the audio file's name.")
        if sku in seen:
            raise ValueError(f"Line {line} of {path.name}: the SKU {sku} appears twice. Every SKU must be different.")
        seen.add(sku)
        name, description = clean_html(row["name"]), clean_html(row["description"])
        if not name or not description:
            raise ValueError(f"Line {line} of {path.name}: {sku} has an empty name or description.")
        text = spoken(name, description)
        if len(text) > max_chars:
            raise ValueError(f"Line {line} of {path.name}: {sku} is {len(text)} characters, over max_chars "
                             f"({max_chars}). Shorten the description, or raise max_chars in store.json.")
        check_tags(text, sku)
        products.append({"sku": sku, "name": name, "description": description})
    return products


def source_key(product: dict) -> str:
    """The same name and description always give the same key, wherever the row is in the file."""
    text = json.dumps([product["name"], product["description"]], ensure_ascii=False)
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]


def spoken(name: str, description: str) -> str:
    """What is said for one product, in any language. Prices are never spoken."""
    return f"{name}. {description}"


def clip_key(text: str, voice: str, language: str) -> str:
    """Changes when anything that changes the sound changes: the words, voice, language, model or audio format."""
    parts = [MODEL, voice, language, text, AUDIO]
    return hashlib.sha1(json.dumps(parts, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]


# ---------------------------------------------------------------------------
# Evon: one request per product, all languages at once
# ---------------------------------------------------------------------------

SYSTEM = (
    "You translate product listings for an Indian online store from {source} into {targets}. "
    "Write it the way a friendly shop assistant would say it aloud to a customer: simple, everyday words "
    "that people really use, not a word-for-word translation and not formal or bookish words. "
    "Where Indians normally say the English word while shopping (gas, induction, steel, cooker, handle, lid, bottle), "
    "keep that word, written in the language's own script. Keep every fact and add nothing. "
    "Brand and model names are names: write them in each language's own script as they sound. "
    "Keep every number in the digits 0-9 exactly as written, never as words or in another script's digits. "
    "Copy any audio tag such as <pauses> exactly, in English. "
    "Reply with one JSON object with exactly these keys: {codes}. "
    'Each value is {{"name": the product name, "description": the description}}, written in that language\'s own script.'
)
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out


def numbers(text: str) -> list[str]:
    """Every number, sorted, so word order can change between languages but values cannot."""
    return sorted(NUMBER_RE.findall(text))


def plain_digits(text: str) -> str:
    """Marathi, Hindi and other scripts have their own digits (३ for 3). Turn them into 0-9 so the check is fair."""
    return "".join(str(d) if (d := unicodedata.decimal(c, None)) is not None and not c.isascii() else c for c in text)


def tidy(text: str, language: str) -> str:
    """Fix two slips without asking Evon again: script digits, and the Hindi full stop (।) in a non-Devanagari language."""
    text = plain_digits(text.strip())
    if SCRIPTS.get(language) != SCRIPTS["hi-IN"]:
        text = text.replace("।", ".")
    return text


def parse_json(text: str) -> dict:
    """Evon's JSON, even with a code fence or a lead-in line around it. {} if there is none: translate() asks again."""
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        match = re.search(r"\{.*\}", text, re.S)
        return json.loads(match.group(0)) if match else {}


def check_translation(product: dict, language: str, item) -> str:
    """Empty string if this translation can be spoken as is, else what is wrong with it."""
    if not isinstance(item, dict) or not all(isinstance(item.get(k), str) and item[k].strip()
                                             for k in ("name", "description")):
        return f"{language} needs a name and a description"
    source = spoken(product["name"], product["description"])
    text = spoken(item["name"], item["description"])
    if numbers(text) != numbers(source):
        return (f"{language} must keep the numbers {', '.join(numbers(source)) or '(none)'} in digits 0-9 "
                f"(it has {', '.join(numbers(text)) or 'none'})")
    if TAG_RE.findall(text) != TAG_RE.findall(source):
        return f"{language} must keep the audio tags exactly as in the source"
    if language in SCRIPTS:
        low, high = SCRIPTS[language]
        letters = [c for c in TAG_RE.sub("", text) if c.isalpha()]
        if sum(low <= ord(c) <= high for c in letters) < len(letters) / 2:
            return f"{language} must be written in {LANGUAGE_NAMES[language]} script"
        # Evon can slip a letter from a neighbouring script into a word (a Telugu letter in Tamil, say).
        others = sorted({c for c in letters if 0x0900 <= ord(c) <= 0x0DFF and not low <= ord(c) <= high})
        if others:
            return f"{language} has letters from another script ({' '.join(others)}); use only {LANGUAGE_NAMES[language]} letters"
    return ""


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


def ask_evon(llm, usage: dict, messages: list[dict]) -> str:
    """One Evon request, retried when it is busy."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.2,
                **thinking_off(),  # a short listing doesn't need Evon to think first
                response_format={"type": "json_object"},  # without it Evon can close the JSON early
                messages=messages,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute. Products already done are kept.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    return response.choices[0].message.content or ""


def translate(llm, usage: dict, product: dict, source: str, targets: list[str]) -> tuple[dict, dict]:
    """Evon's translations, checked. Returns (good translations, {language: problem}). One retry that says what to fix."""
    codes = ", ".join(targets)
    system = SYSTEM.format(source=LANGUAGE_NAMES[source], codes=codes,
                           targets=", ".join(f"{LANGUAGE_NAMES[t]} ({t})" for t in targets))
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": json.dumps({"name": product["name"],
                                                        "description": product["description"]}, ensure_ascii=False)}]
    good, problems = {}, {}
    for _ in range(2):
        content = ask_evon(llm, usage, messages)
        try:
            answer = parse_json(content)
        except ValueError:
            answer = {}
        problems = {}
        for language in targets:
            if language in good:
                continue
            item = answer.get(language) if isinstance(answer, dict) else None
            if isinstance(item, dict):
                item = {k: tidy(v, language) if isinstance(v, str) else v for k, v in item.items()}
            problem = check_translation(product, language, item)
            if problem:
                problems[language] = problem
            else:
                good[language] = {"name": item["name"].strip(), "description": item["description"].strip()}
        if not problems:
            break
        messages += [{"role": "assistant", "content": content},
                     {"role": "user", "content": "Fix this and send the whole JSON again: "
                                                 + "; ".join(problems.values()) + "."}]
    return good, problems


# ---------------------------------------------------------------------------
# Timbre: one clip per product per language, made only when its text or voice changed
# ---------------------------------------------------------------------------

LAST_TIMBRE = [0.0]  # when the last Timbre request went out


def speak(client: TimbreClient, text: str, voice: str, language: str, path: Path) -> None:
    wait = LAST_TIMBRE[0] + 1.05 - time.monotonic()  # Timbre takes 60 requests a minute per key
    if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
        time.sleep(wait)
    LAST_TIMBRE[0] = time.monotonic()
    client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=path)


def seconds_of(path: Path) -> float | None:
    """Length of a clip in seconds. None if it isn't real audio (a free test of Ogg output)."""
    data = path.read_bytes()
    if data[:4] == b"RIFF":  # WAV: the client has already fixed the header, so the frame count is right
        import io
        import wave

        with wave.open(io.BytesIO(data)) as w:
            return w.getnframes() / w.getframerate()
    # Ogg Opus: the sample count on the last page, minus the encoder's pre-skip. No decoder needed.
    last, head = data.rfind(b"OggS"), data.find(b"OpusHead")
    if last < 0 or head < 0 or len(data) < last + 14:
        return None
    granule = struct.unpack("<q", data[last + 6:last + 14])[0]
    pre_skip = struct.unpack("<H", data[head + 10:head + 12])[0]
    return max(0.0, (granule - pre_skip) / 48000)  # Opus always counts at 48 kHz


def show(secs: float | None) -> str:
    return "  --" if secs is None else f"{secs:4.1f}s"


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# The run: plan, translate what's missing, voice what changed, tidy up what was removed
# ---------------------------------------------------------------------------

def voice_catalogue(args) -> None:
    store = load_store(args.store)
    products = load_catalogue(args.catalogue, store["max_chars"])
    source, voices = store["source_language"], store["voices"]
    targets = [lang for lang in voices if lang != source]

    out = args.out
    manifest_path, cache_path = out / "catalogue_audio.json", out / "translations.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}

    # Which products need Evon: translations are kept by the text they came from, so an unchanged row never asks again.
    need = [p for p in products if any(lang not in cache.get(source_key(p), {}) for lang in targets)]
    llm, usage = None, {"calls": 0, "tokens": 0}
    if need and args.llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_api_key(), max_retries=0)
    elif need:
        replay = json.loads(args.replay.read_text(encoding="utf-8"))
        lacking = [p["sku"] for p in need if any(lang not in replay.get(source_key(p), {}) for lang in targets)]
        if lacking:
            raise ValueError(f"{args.replay.name} has no saved translation for {', '.join(lacking)} as written now. "
                             "Leave out --no-llm so Evon translates it.")
        for p in need:
            cache[source_key(p)] = replay[source_key(p)]

    current = {p["sku"] for p in products}
    removed = [sku for sku in manifest if sku not in current]

    def planned(p: dict) -> str:
        old = manifest.get(p["sku"])
        if old is None:
            return "new"
        same_voices = {lang: c.get("voice") for lang, c in old.get("clips", {}).items()} == voices
        return "unchanged" if old.get("source") == source_key(p) and same_voices else "changed"

    status = {p["sku"]: planned(p) for p in products}
    counts = {s: sum(v == s for v in status.values()) for s in ("new", "changed", "unchanged")}
    print(f"{store.get('store', args.catalogue.name)}: {len(products)} products, "
          f"{len(voices)} languages ({', '.join(voices)})")
    print(f"Plan: {counts['new']} new, {counts['changed']} changed, {counts['unchanged']} unchanged, "
          f"{len(removed)} removed. Evon: {len(need) if llm else 0} product(s) to translate.")

    client = TimbreClient()
    billable, made, reused, report, review = 0, 0, 0, [], []
    for product in products:
        sku, key = product["sku"], source_key(product)
        texts = {source: {"name": product["name"], "description": product["description"]}}
        problems = {}
        if llm is not None and any(lang not in cache.get(key, {}) for lang in targets):
            todo = [lang for lang in targets if lang not in cache.get(key, {})]
            good, problems = translate(llm, usage, product, source, todo)
            if good:
                cache.setdefault(key, {"sku": sku, "source": texts[source]}).update(good)
                save_json(cache_path, cache)  # saved after every product, so a stopped run picks up here
        texts.update({lang: cache[key][lang] for lang in targets if lang in cache.get(key, {})})

        entry = manifest.get(sku, {})
        clips, line = {}, []
        for language, voice in voices.items():
            if language not in texts:
                problem = problems.get(language, "no translation")
                review.append(f"{sku} {language}: {problem}")
                report.append({"sku": sku, "language": language, "status": "needs review", "seconds": "",
                               "file": "", "text": problem})
                line.append(f"{language}  review")
                continue
            text = spoken(texts[language]["name"], texts[language]["description"])
            ck = clip_key(text, voice, language)
            path = out / language / f"{sku}{EXT}"
            old = entry.get("clips", {}).get(language, {})
            if old.get("key") == ck and path.exists():
                reused += 1
                clip_status = "unchanged"
            else:
                check_tags(text, f"{sku} {language}")
                speak(client, text, voice, language, path)
                billable += len(text)
                made += 1
                clip_status = "new" if not old else "changed"
            secs = seconds_of(path)
            if secs == 0.0:
                raise ValueError(f"The clip for {sku} {language} came back silent. Run it again; "
                                 "everything made so far is kept.")
            if old.get("file") and old["file"] != f"{language}/{sku}{EXT}":
                (out / old["file"]).unlink(missing_ok=True)  # the format changed: drop the old file
            clips[language] = {"file": f"{language}/{sku}{EXT}", "seconds": None if secs is None else round(secs, 1),
                               "voice": voice, "key": ck, "name": texts[language]["name"], "text": text}
            report.append({"sku": sku, "language": language, "status": clip_status,
                           "seconds": "" if secs is None else f"{secs:.1f}", "file": clips[language]["file"],
                           "text": text})
            line.append(f"{language} {show(secs)}")
        manifest[sku] = {"source": key, "clips": clips}
        save_json(manifest_path, manifest)  # after every product, so Ctrl+C or a busy API loses nothing paid for
        if status[sku] == "unchanged" and any(r["sku"] == sku and r["status"] != "unchanged" for r in report):
            status[sku] = "changed"  # e.g. a translation corrected by hand in translations.json
        print(f"  {sku:<8} {status[sku]:<9} {'  '.join(line)}  {product['name']}")

    for sku in removed:  # products no longer in the catalogue: delete their clips so the site can't play them
        for clip in manifest.pop(sku).get("clips", {}).values():
            (out / clip["file"]).unlink(missing_ok=True)
        report.append({"sku": sku, "language": "", "status": "removed", "seconds": "", "file": "", "text": ""})
        print(f"  {sku:<8} removed")
    save_json(manifest_path, manifest)
    save_json(cache_path, cache)
    with open(out / "report.csv", "w", newline="", encoding="utf-8-sig") as f:  # -sig so Excel shows Hindi correctly
        writer = csv.DictWriter(f, fieldnames=["sku", "language", "status", "seconds", "file", "text"])
        writer.writeheader()
        writer.writerows(report)
    if review:
        print("Needs review (no audio made, Evon asks again on the next run):")
        for item in review:
            print(f"  {item}")
    print(f"Saved catalogue_audio.json, translations.json and report.csv to {out}. Made {made} clips, "
          f"reused {reused}, removed {len(removed)} product(s). Billable characters: {billable}. "
          f"Evon: {usage['calls']} call(s), {usage['tokens']} tokens.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--catalogue", type=Path, default=HERE / "catalogue.csv",
                        help="the product CSV, with sku, name and description columns")
    parser.add_argument("--store", type=Path, default=HERE / "store.json", help="languages, voices and limits")
    parser.add_argument("--out", type=Path, default=HERE / "out",
                        help="where the audio goes. Use the same folder every time, so unchanged products are reused")
    parser.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-llm uses the translations saved in --replay instead of asking Evon (free)")
    parser.add_argument("--replay", type=Path, default=HERE / "sample_translations.json")
    voice_catalogue(parser.parse_args())


if __name__ == "__main__":
    run(main)
