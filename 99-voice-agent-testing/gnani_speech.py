"""Gnani's two speech services, shared by the tester and the sample agent, with one spending limit for both.

Timbre 3 turns text into speech. Prisma turns speech into text. You don't run this file.
"""

from __future__ import annotations

import array
import hashlib
import io
import json
import operator
import os
import re
import threading
import time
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

RATE = 16000  # Hz: what Prisma needs, and what many phone systems hand to an agent
FRAME = RATE // 50  # samples in 20 ms, the usual size of one piece of sound on a phone line
AUDIO = AudioConfig(sample_rate=RATE)
STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
STT_FORMAT = "codemix"  # English words come back in English letters: "Thursday को", not "थर्ज़्डै को" or "थर्सडे को"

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


# ---------------------------------------------------------------------------
# Sound helpers: 16-bit mono PCM, as bytes
# ---------------------------------------------------------------------------

def loudness(pcm: bytes) -> float:
    """Average loudness (RMS) of a piece of sound. 0 is silence, 32767 the loudest possible."""
    samples = array.array("h", pcm)
    return (sum(map(operator.mul, samples, samples)) / len(samples)) ** 0.5 if samples else 0.0


def frames(pcm: bytes) -> list[bytes]:
    """The sound in 20 ms pieces, the last one filled up with silence."""
    size = FRAME * 2
    return [pcm[i:i + size].ljust(size, b"\0") for i in range(0, len(pcm), size)]


def wav_bytes(pcm: bytes, channels: int = 1) -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)
    return buffer.getvalue()


def read_wav(data: bytes) -> bytes:
    with wave.open(io.BytesIO(data)) as w:
        return w.readframes(w.getnframes())


# ---------------------------------------------------------------------------
# The spending limit
# ---------------------------------------------------------------------------

class Purse:
    """Counts what is sent, and refuses the request that would go over the limit."""

    def __init__(self, max_characters: int, max_minutes: float):
        self.max_characters, self.max_seconds = max_characters, max_minutes * 60
        self.characters, self.seconds = 0, 0.0
        self.lock = threading.Lock()

    def spend(self, characters: int = 0, seconds: float = 0.0) -> None:
        with self.lock:
            if characters and self.characters + characters > self.max_characters:
                raise ValueError(f"Stopped at the limit of {self.max_characters} Timbre 3 characters. "
                                 "Raise --max-characters if you want to go on.")
            if seconds and self.seconds + seconds > self.max_seconds:
                raise ValueError(f"Stopped at the limit of {self.max_seconds / 60:g} minutes of Prisma audio. "
                                 "Raise --max-minutes if you want to go on.")
            self.characters += characters
            self.seconds += seconds


# ---------------------------------------------------------------------------
# Timbre 3 and Prisma, each with a store on disk
# ---------------------------------------------------------------------------

class Store:
    """Saved results, named by everything that went into them. A test run with beeps keeps nothing on disk."""

    def __init__(self, *folders: Path):
        self.folders = [] if os.getenv("TIMBRE_DRY_RUN") else list(folders)  # reads from all, writes to the last
        self.memory: dict[str, bytes] = {}

    def get(self, name: str) -> bytes | None:
        if name in self.memory:
            return self.memory[name]
        for folder in self.folders:
            if (folder / name).is_file():
                self.memory[name] = (folder / name).read_bytes()
                return self.memory[name]
        return None

    def put(self, name: str, data: bytes) -> None:
        self.memory[name] = data
        if self.folders:
            self.folders[-1].mkdir(parents=True, exist_ok=True)
            part = self.folders[-1] / f"{name}.{threading.get_ident()}.part"
            part.write_bytes(data)
            os.replace(part, self.folders[-1] / name)  # a stopped run never leaves half a file


class Voice:
    """Timbre 3."""

    def __init__(self, purse: Purse, store: Store):
        self.purse, self.store, self.client = purse, store, None

    @staticmethod
    def name(text: str, voice: str, language: str) -> str:
        """The file name of a clip: a new text, voice, language, model or format is a new name."""
        made_from = json.dumps([text, voice, language, MODEL, AUDIO], ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(made_from.encode()).hexdigest()[:16] + ".wav"

    def say(self, text: str, voice: str, language: str, saved: bool = True) -> bytes:
        """The spoken text as PCM. saved=False always asks Timbre 3 again."""
        name = self.name(text, voice, language)
        data = self.store.get(name) if saved else None
        if data is None:
            self.client = self.client or TimbreClient()
            self.purse.spend(characters=len(text))
            data = self.client.synthesize(text, voice=voice, language=language, audio_config=AUDIO)
            self.store.put(name, data)
        return read_wav(data)


class Ears:
    """Prisma, for clips of up to 30 seconds."""

    lock = threading.Lock()
    last = 0.0

    def __init__(self, purse: Purse, store: Store, saved: bool):
        self.purse, self.store, self.saved = purse, store, saved
        self.asked = 0  # requests really sent

    def hear(self, pcm: bytes, language: str) -> str:
        """The words in a piece of sound. saved=True reuses the answer for exactly the same sound."""
        name = hashlib.sha256(f"{STT_MODEL} {STT_FORMAT} {language} {RATE} ".encode() + pcm).hexdigest()[:24] + ".json"
        known = self.store.get(name) if self.saved else None
        if known is not None:
            return json.loads(known)["text"]
        self.purse.spend(seconds=len(pcm) / 2 / RATE)
        self.asked += 1
        text = self.ask(wav_bytes(pcm), language)
        self.store.put(name, json.dumps({"text": text}, ensure_ascii=False).encode())
        return text

    def ask(self, wav: bytes, language: str) -> str:
        import requests

        key = TimbreClient().api_key  # the same key, with the same checks
        for attempt in range(1, TRIES + 1):
            if not os.getenv("TIMBRE_DRY_RUN"):
                with Ears.lock:  # Prisma takes 60 requests a minute
                    time.sleep(max(0.0, Ears.last + 1.02 - time.monotonic()))
                    Ears.last = time.monotonic()
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key}, timeout=60,
                                         files={"audio_file": ("turn.wav", wav, "audio/wav")},
                                         data={"model": STT_MODEL, "language_code": language, "format": STT_FORMAT})
                if response.status_code == 200:
                    return (response.json().get("transcript") or "").strip()
                if response.status_code != 429 and response.status_code < 500:
                    hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
                    raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200].strip()}{hint}")
                problem = f"Prisma returned {response.status_code}"
            except requests.RequestException as err:
                problem = f"could not reach Prisma ({err.__class__.__name__})"
            if attempt == TRIES:
                raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
            print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
            time.sleep(2 * attempt)
        raise AssertionError("unreachable")
