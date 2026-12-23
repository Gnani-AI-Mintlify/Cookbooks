"""Live lecture captions: stream a classroom microphone to Prisma with monologue settings and syllabus keyterms, shown on a projector.

Turn the syllabus into keyterms and a topic once per chapter (Evon):
    python3 lecture_captions.py keyterms --syllabus syllabus.md --out class.json

Make a sample lecture to test with (Timbre 3 reads it as the teacher):
    python3 lecture_captions.py make-lecture --lecture lecture.json --out sample_lecture.wav

Caption it live, as if the class were happening now (opens http://127.0.0.1:8765):
    python3 lecture_captions.py caption --audio sample_lecture.wav --context class.json --out out
"""

from __future__ import annotations

import argparse
import asyncio
import io
import json
import os
import random
import re
import socket
import statistics
import threading
import time
import wave
import webbrowser
from array import array
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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


def clock(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{seconds % 60:04.1f}"


# ---------------------------------------------------------------------------
# keyterms: Evon reads the syllabus and lists the terms the teacher will say
# ---------------------------------------------------------------------------

EVON_TRIES = 4
MAX_TERMS = 100  # Prisma accepts up to 200; a chapter in two languages needs a few dozen

KEYTERMS_SYSTEM = (
    "You prepare live captions for a school or college class taught in {language}. From the syllabus the user "
    "sends, list the technical terms the teacher is likely to say aloud: concepts, laws, quantities, units, "
    "instruments and named people. Teachers in India mix languages, so give two lists. 'keyterms': each term in "
    "the class language, in its own script. 'english_keyterms': the English name of each term that a teacher "
    "would also say in English (for example refractive index, focal length, Snell's law), in Latin letters; "
    "include every English term the syllabus shows in brackets. Leave out everyday objects and words (water, "
    "glass, pencil), numbers, and formulas written with symbols. At most {max_terms} terms in all, each 1 to 4 "
    "words. Also write 'topic': one or two plain English sentences, ASCII only, at most 300 characters, saying "
    'what the class covers. Reply with JSON only: {{"topic": "...", "keyterms": ["..."], "english_keyterms": ["..."]}}'
)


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


def ask_evon(llm, usage: dict, system: str, user: str) -> dict:
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.0,
                **thinking_off(),  # Evon thinks by default; picking terms doesn't need it
                response_format={"type": "json_object"},
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:  # one request at a time per key, so a short wait usually works
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    reply = response.choices[0].message.content or ""
    try:
        parsed, _ = json.JSONDecoder().raw_decode(reply, max(reply.find("{"), 0))
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None
    return parsed if isinstance(parsed, dict) else {}


def clean_terms(terms, limit: int) -> list[str]:
    """Strings only, 1 to 4 words, no duplicates (ignoring case), at most `limit`."""
    seen, out = set(), []
    for term in terms if isinstance(terms, list) else []:
        term = re.sub(r"\s+", " ", str(term)).strip(" .,;:")
        if not term or len(term) > 40 or len(term.split()) > 4 or term.casefold() in seen:
            continue
        seen.add(term.casefold())
        out.append(term)
    return out[:limit]


def make_keyterms(syllabus: Path, out: Path, language: str, title: str | None) -> None:
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file.")
    import logging

    from openai import OpenAI

    logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
    llm_key = llm_api_key()
    llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)
    usage = {"calls": 0, "tokens": 0}

    text = syllabus.read_text(encoding="utf-8")
    reply = ask_evon(llm, usage, KEYTERMS_SYSTEM.format(language=language, max_terms=MAX_TERMS), text)
    native, english = reply.get("keyterms"), reply.get("english_keyterms")
    terms = clean_terms((native if isinstance(native, list) else []) + (english if isinstance(english, list) else []),
                        MAX_TERMS)
    # The topic goes in a WebSocket header, and headers carry plain ASCII only.
    topic = re.sub(r"\s+", " ", str(reply.get("topic", "")).encode("ascii", "ignore").decode()).strip()[:300]
    if not terms or not topic:
        raise ValueError("Evon did not return keyterms and a topic. Run the command again.")

    # Keep what the teacher added by hand (title, extra_keyterms); replace only Evon's part.
    context = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    first_line = next((ln.lstrip("# ").strip() for ln in text.splitlines() if ln.strip()), syllabus.stem)
    context.update({
        "title": title or context.get("title") or first_line,
        "language": language,
        "topic": topic,
        "keyterms": terms,
        "extra_keyterms": context.get("extra_keyterms", []),
        "source": syllabus.name,
    })
    out.write_text(json.dumps(context, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for i in range(0, len(terms), 6):
        print("  " + " · ".join(terms[i:i + 6]))
    print(f"Topic: {topic}")
    print(f"Saved {len(terms)} keyterms to {out}. Evon: {usage['calls']} call, {usage['tokens']} tokens")


# ---------------------------------------------------------------------------
# make-lecture: Timbre 3 reads a sample lecture into a 16 kHz classroom recording
# ---------------------------------------------------------------------------

CLASSROOM = AudioConfig(sample_rate=16000)  # wideband: what a lapel or USB mic is streamed at


def make_lecture(lecture_path: Path, out: Path, noise_db: float) -> None:
    lecture = json.loads(lecture_path.read_text(encoding="utf-8"))
    paragraphs, voice, language = lecture["paragraphs"], lecture["voice"], lecture["language"]
    for text in paragraphs:
        check_tags(text)
    if voice not in VOICES:  # check before the first paid request, not halfway through
        raise ValueError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")

    client = TimbreClient()
    rate = CLASSROOM["sample_rate"]
    track, billable = array("h", bytes(2 * rate)), 0  # one second before the teacher starts
    for text in paragraphs:
        audio = client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=CLASSROOM)
        billable += len(text)
        with wave.open(io.BytesIO(audio)) as w:
            if w.getframerate() != rate or w.getsampwidth() != 2:
                raise ValueError(f"Expected {rate} Hz 16-bit audio, got {w.getframerate()} Hz.")
            clip = array("h", w.readframes(w.getnframes()))
        print(f"  {len(track) / rate:5.1f}s  {len(clip) / rate:4.1f}s  {text[:60]}")
        track.extend(clip)
        track.extend(array("h", bytes(2 * int(lecture.get("gap_s", 1.5) * rate))))  # writing on the board

    # A ceiling fan and the room: steady low noise under the voice, so the VAD has something real to ignore.
    rng, sigma = random.Random(45), 32768 * 10 ** (noise_db / 20)
    track = array("h", (max(-32768, min(32767, s + int(rng.gauss(0, sigma)))) for s in track))
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(track.tobytes())
    print(f"Saved {out} ({len(track) / rate:.1f} s, {rate // 1000} kHz mono, voice {voice}). "
          f"Billable characters: {billable}")


# ---------------------------------------------------------------------------
# caption: Prisma realtime with monologue VAD settings, a new session every 14 minutes
# ---------------------------------------------------------------------------

STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_SAMPLES = 512  # Prisma wants 1,024-byte frames: 512 samples of 16-bit mono PCM
STREAM_RATES = (8000, 16000, 44100, 48000)
TAIL_S = 4.0  # after a session's last frame, how long to wait for its last captions
PREOPEN_S = 20.0  # open the next session this long before the switch, so no audio waits for a handshake
SWITCH_QUIET_S = 0.3  # switch sessions in a pause at least this long, not mid-word
FORCE_SWITCH_S = 30.0  # ...but no later than this after the limit (sessions end at 15 minutes)


def gnani_key() -> str:
    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    return key


def read_mono(path: Path) -> tuple[int, bytes]:
    """A classroom recording as one mono PCM stream (stereo is mixed down)."""
    with wave.open(str(path)) as w:
        rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        samples = array("h", w.readframes(w.getnframes()))
    if width != 2 or rate not in STREAM_RATES:
        raise ValueError(f"{path.name} must be 16-bit PCM at one of {STREAM_RATES} Hz "
                         f"(it is {8 * width}-bit, {rate} Hz).")
    if channels > 1:
        samples = array("h", (sum(samples[i:i + channels]) // channels for i in range(0, len(samples), channels)))
    return rate, samples.tobytes()


def all_keyterms(context: dict) -> list[str]:
    return clean_terms(list(context.get("extra_keyterms", [])) + list(context.get("keyterms", [])), 200)


def stream_headers(rate: int, context: dict, vad: dict) -> dict:
    headers = {
        "x-api-key-id": gnani_key(),
        "model": STT_MODEL,
        "language_code": context.get("language", "hi-IN"),
        "format": "transcribe",            # numbers as digits: 1.5 and 3 × 10^8 read faster than words
        "x-sample-rate": str(rate),
        # The monologue preset, tuned for one teacher on a lapel or desk mic:
        "x-vad-threshold": "0.5",          # a clean mic close to the mouth: catch a soft voice
        "x-min-silence-ms": str(vad["silence_ms"]),  # hold a sentence through the teacher's short pauses
        "x-max-speech-s": str(vad["max_speech_s"]),  # a teacher who never stops still gets captions every few seconds
        "x-min-segment-ms": "250",         # a chalk tap or a desk knock never becomes a caption
        "x-idle-timeout-sec": "600",       # the teacher may write on the board for minutes
    }
    terms = all_keyterms(context)
    if terms:
        headers["keyterms"] = json.dumps(terms)  # JSON with non-ASCII escaped, as the docs ask
    if context.get("topic"):
        if not context["topic"].isascii():
            raise ValueError("'topic' is sent as a connection header, so write it in English letters.")
        headers["topic"] = context["topic"]
    return headers


class CaptionBoard:
    """Captions shared between the streaming code and the browser page."""

    def __init__(self) -> None:
        self.items: list[dict] = []
        self.status = "Connecting..."
        self.changed = threading.Condition()

    def add(self, item: dict) -> None:
        with self.changed:
            self.items.append(item)
            self.changed.notify_all()

    def set_status(self, text: str) -> None:
        with self.changed:
            self.status = text
            self.changed.notify_all()


def loud_frames(audio: bytes, frame_bytes: int) -> list[bool]:
    """Mark each frame as speech or not: well above the room's own background noise."""
    levels = []
    for i in range(0, len(audio), frame_bytes):
        frame = array("h", audio[i:i + frame_bytes])
        levels.append((sum(s * s for s in frame) / max(1, len(frame))) ** 0.5)
    floor = sorted(levels)[len(levels) // 10] if levels else 0  # the quietest tenth is the room
    return [level > max(4 * floor, 300) for level in levels]


def speech_end_before(loud: list[bool], at_s: float, frame_s: float) -> float:
    """Lecture time (s) when the last loud frame at or before at_s ended."""
    i = min(int(at_s / frame_s), len(loud) - 1)
    while i >= 0 and not loud[i]:
        i -= 1
    return (i + 1) * frame_s if i >= 0 else max(at_s, 0.0)


def speech_start_after(loud: list[bool], at_s: float, frame_s: float, end_s: float) -> float:
    """Lecture time (s) of the first loud frame from at_s on: where the caption's speech really starts."""
    i = max(0, int(at_s / frame_s))
    while i < len(loud) and not loud[i] and (i + 1) * frame_s < end_s:
        i += 1
    return i * frame_s


async def open_session(number: int, headers: dict):
    import websockets.exceptions

    try:
        ws = await websockets.connect(STT_STREAM_URL, additional_headers=headers, open_timeout=15, max_size=2**20)
    except websockets.exceptions.InvalidStatus as err:
        code = err.response.status_code
        hint = " Check GNANI_API_KEY." if code in (401, 403) else ""
        raise ValueError(f"Prisma refused session {number} with HTTP {code}.{hint}") from None
    except (websockets.exceptions.WebSocketException, TimeoutError, OSError) as err:
        raise ValueError(f"Could not open Prisma session {number}: {err}") from None
    hello = json.loads(await ws.recv())
    if hello.get("type") != "connected":
        await ws.close()
        raise ValueError(f"Prisma did not accept session {number}: {hello.get('message', hello)}")
    return ws


async def receive(ws, number: int, clock_now, loud: list[bool], frame_s: float, vad: dict,
                  board: CaptionBoard) -> None:
    """Turn each transcript from one session into a timed caption."""
    import websockets.exceptions

    try:
        async for raw in ws:
            if isinstance(raw, bytes):
                continue
            msg = json.loads(raw)
            if msg.get("type") == "error":
                print(f"  (session {number}) Prisma: {msg.get('message')}")
                continue
            text = msg.get("text", "").strip() if msg.get("type") == "transcript" else ""
            if not text:
                continue
            heard = clock_now()  # position in the lecture, in seconds
            seconds = (msg.get("audio_duration_ms") or 0) / 1000
            if seconds >= vad["max_speech_s"] - 0.2:
                # Cut by x-max-speech-s while the teacher kept talking: the segment ended just
                # before Prisma started transcribing it.
                end = heard - (msg.get("latency") or 0) / 1000
            else:
                # Closed by silence: the teacher stopped at the last loud frame before that silence.
                end = speech_end_before(loud, heard - vad["silence_ms"] / 1000, frame_s)
            item = {
                # Prisma's segment length can include quiet before the speech, so start at the first loud frame.
                "start_s": round(speech_start_after(loud, max(0.0, end - seconds), frame_s, end), 2),
                "end_s": round(end, 2),
                "text": text,
                "delay_s": round(heard - end, 2),
                "prisma_latency_ms": msg.get("latency"),
                "session": number,
            }
            board.add(item)
            print(f"  {clock(item['start_s'])}  +{item['delay_s']:.1f}s  {text}")
    except websockets.exceptions.ConnectionClosedError as err:
        print(f"  (session {number}) closed early: {err}")


async def stream_lecture(pcm: bytes, rate: int, headers: dict, vad: dict, session_s: float,
                         board: CaptionBoard) -> tuple[float, int]:
    """Send the lecture at real-time pace; hand over to a fresh session in a pause before the 15-minute cap."""
    import websockets.exceptions

    loop = asyncio.get_running_loop()
    frame_s, frame_bytes = FRAME_SAMPLES / rate, 2 * FRAME_SAMPLES
    audio = pcm + bytes(2 * rate)  # one second of silence, so the last sentence is closed
    audio += bytes(-len(audio) % frame_bytes)
    loud = loud_frames(audio, frame_bytes)
    t0 = 0.0
    clock_now = lambda: loop.time() - t0  # noqa: E731

    number = 1
    ws = await open_session(number, headers)
    receivers = [asyncio.create_task(receive(ws, number, clock_now, loud, frame_s, vad, board))]
    retiring: list[asyncio.Task] = []
    pending, session_start, quiet_s = None, 0.0, 0.0

    async def retire(old) -> None:
        await old.send(json.dumps({"type": "commit"}))  # close the segment it was holding
        await asyncio.sleep(TAIL_S)
        await old.close()

    t0 = loop.time() + 0.2
    board.set_status("Live")
    try:
        for index in range(len(audio) // frame_bytes):
            at = index * frame_s
            age = at - session_start
            quiet_s = 0.0 if loud[index] else quiet_s + frame_s
            if pending is None and age >= session_s - PREOPEN_S:
                pending = asyncio.create_task(open_session(number + 1, headers))
            if pending is not None and pending.done() and age >= session_s and (
                    quiet_s >= SWITCH_QUIET_S or age >= session_s + FORCE_SWITCH_S):
                old, ws = ws, pending.result()
                number, session_start, pending = number + 1, at, None
                retiring.append(asyncio.create_task(retire(old)))
                receivers.append(asyncio.create_task(receive(ws, number, clock_now, loud, frame_s, vad, board)))
                print(f"  {clock(at)}  -- session {number} took over in a pause (session {number - 1} closing)")
                board.set_status(f"Live (session {number})")
            delay = t0 + at - loop.time()
            if delay > 0:  # real-time cadence, scheduled from the start so it never drifts
                await asyncio.sleep(delay)
            await ws.send(audio[index * frame_bytes:(index + 1) * frame_bytes])
        if pending is not None:  # opened for a switch the lecture ended before
            await (await pending).close()
        await retire(ws)
        await asyncio.gather(*retiring, *receivers)
    except websockets.exceptions.ConnectionClosed as err:
        raise ValueError(f"Prisma closed session {number}: {err}") from None
    return len(audio) / 2 / rate, number


PAGE = HERE / "captions.html"  # the projector screen: plain HTML, edit it freely


def lan_address() -> str:
    """This machine's address on the classroom Wi-Fi (no packets are sent)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def serve(board: CaptionBoard, config: dict, host: str, port: int) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:  # keep the terminal for captions
            pass

        def do_GET(self) -> None:
            if self.path == "/":
                body = PAGE.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if self.path != "/events":
                self.send_error(404)
                return
            # Server-Sent Events: one long response the page reads line by line. A student who
            # opens the page late gets every caption so far.
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            sent, last_status = 0, None
            try:
                self.wfile.write(f"event: config\ndata: {json.dumps(config, ensure_ascii=False)}\n\n".encode())
                while True:
                    with board.changed:
                        if sent == len(board.items) and board.status == last_status:
                            board.changed.wait(timeout=10)
                        new, status = board.items[sent:], board.status
                    for item in new:
                        data = {**item, "clock": clock(item["start_s"])}
                        self.wfile.write(f"event: caption\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode())
                    sent += len(new)
                    if status != last_status:
                        last_status = status
                        self.wfile.write(f"event: status\ndata: {json.dumps(status)}\n\n".encode())
                    self.wfile.write(b": keep-alive\n\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                return  # the page was closed

    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def srt_time(seconds: float) -> str:
    ms = round(seconds * 1000)
    return f"{ms // 3_600_000:02d}:{ms // 60_000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_outputs(board: CaptionBoard, context: dict, out: Path, source: Path) -> list[Path]:
    """captions.jsonl (raw), lecture.srt (for the recording) and lecture_notes.md (for students)."""
    out.mkdir(parents=True, exist_ok=True)
    items = sorted(board.items, key=lambda c: c["start_s"])
    jsonl = out / "captions.jsonl"
    jsonl.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in items), encoding="utf-8")

    # SRT for the class recording: no overlaps, and each caption stays up long enough to read.
    srt, cues = out / "lecture.srt", []
    for i, c in enumerate(items):
        start = max(c["start_s"], cues[-1][1] if cues else 0.0)
        end = max(c["end_s"], start + min(6.0, 1.0 + 0.05 * len(c["text"])))
        if i + 1 < len(items):
            end = min(end, max(items[i + 1]["start_s"] - 0.05, start + 0.5))
        cues.append((start, end, c["text"]))
    srt.write_text("".join(f"{n}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n\n" for n, (a, b, t) in enumerate(cues, 1)),
                   encoding="utf-8")

    # Notes: the whole lecture to read again, and which syllabus terms came up and when.
    terms, heard = all_keyterms(context), []
    for term in terms:
        hits = [c for c in items if term.casefold() in c["text"].casefold()]
        if hits:
            heard.append(f"- **{term}**: {', '.join(clock(c['start_s']) for c in hits)}")
    notes = out / "lecture_notes.md"
    lines = [f"# {context.get('title', source.stem)}", "", f"Captioned from `{source.name}`.", "",
             "## Syllabus terms in this lecture", "", *(heard or ["- none"]), "",
             "## Transcript", ""]
    lines += [f"**{clock(c['start_s'])}** {c['text']}  " for c in items]
    notes.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return [jsonl, srt, notes]


def caption(audio: Path, context_path: Path | None, out: Path, vad: dict, session_min: float,
            browser: bool, host: str, port: int) -> None:
    import websockets  # noqa: F401  (fail here, before anything starts, if it is not installed)

    context = json.loads(context_path.read_text(encoding="utf-8")) if context_path else {}
    rate, pcm = read_mono(audio)
    headers = stream_headers(rate, context, vad)
    board = CaptionBoard()
    config = {"title": context.get("title", "Lecture captions"), "keyterms": all_keyterms(context)}

    server = None
    if browser:
        server = serve(board, config, host, port)
        url = f"http://127.0.0.1:{port}"
        print(f"Captions page: {url}")
        if host != "127.0.0.1":
            print(f"Students on the same Wi-Fi can open http://{lan_address()}:{port} on their phones.")
        webbrowser.open(url)

    print(f"Streaming {audio.name} ({len(pcm) / 2 / rate:.1f} s at {rate} Hz) to {STT_MODEL} in real time, "
          f"with {len(config['keyterms'])} keyterms:")
    seconds, sessions = asyncio.run(stream_lecture(pcm, rate, headers, vad, session_min * 60, board))
    board.set_status("Class ended. Use 'Show all' to scroll back.")

    paths = write_outputs(board, context, out, audio)
    delays = [c["delay_s"] for c in board.items]
    summary = f"median {statistics.median(delays):.1f} s, max {max(delays):.1f} s" if delays else "no captions"
    print(f"Saved {len(board.items)} captions to {', '.join(str(p) for p in paths)}.")
    print(f"Caption delay after the teacher paused: {summary}. "
          f"Audio streamed to Prisma: {seconds:.1f} s in {sessions} session(s)")
    if server is not None and not os.getenv("TIMBRE_DRY_RUN"):
        print("The captions page stays open until you press Ctrl+C.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nClosed the captions page.")
        server.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    k = sub.add_parser("keyterms", help="Evon: turn a syllabus into keyterms and a topic")
    k.add_argument("--syllabus", type=Path, default=HERE / "syllabus.md")
    k.add_argument("--language", default="hi-IN", help="the language the class is taught in")
    k.add_argument("--title", default=None, help="title shown on the captions screen")
    k.add_argument("--out", type=Path, default=HERE / "class.json")
    k.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    m = sub.add_parser("make-lecture", help="Timbre 3: render the sample lecture")
    m.add_argument("--lecture", type=Path, default=HERE / "lecture.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_lecture.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    m.add_argument("--noise-db", type=float, default=-45.0, help="room noise level in dBFS (louder is closer to 0)")
    c = sub.add_parser("caption", help="Prisma: stream a lecture and show live captions")
    c.add_argument("--audio", type=Path, default=HERE / "sample_lecture.wav", help="16-bit WAV (stereo is mixed down)")
    c.add_argument("--context", type=Path, default=HERE / "class.json",
                   help="JSON with title, language, topic, keyterms and extra_keyterms")
    c.add_argument("--silence-ms", type=int, default=800,
                   help="quiet time that ends a caption (lower is faster, but splits sentences)")
    c.add_argument("--max-speech-s", type=float, default=15.0,
                   help="longest caption, in seconds of speech, when the teacher doesn't pause")
    c.add_argument("--session-minutes", type=float, default=14.0,
                   help="start a fresh Prisma session after this long (each session ends at 15 minutes)")
    c.add_argument("--browser", action=argparse.BooleanOptionalAction, default=True)
    c.add_argument("--host", default="127.0.0.1", help="0.0.0.0 lets phones on the same Wi-Fi open the page")
    c.add_argument("--port", type=int, default=8765)
    c.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()

    if args.mode == "keyterms":
        keep_sample(args.out, HERE / "class.json", args.force)
        make_keyterms(args.syllabus, args.out, args.language, args.title)
    elif args.mode == "make-lecture":
        keep_sample(args.out, HERE / "sample_lecture.wav", args.force)
        make_lecture(args.lecture, args.out, args.noise_db)
    else:
        if not 100 <= args.silence_ms <= 2000:
            raise ValueError("--silence-ms must be between 100 and 2000.")
        if not 5 <= args.max_speech_s <= 120:
            raise ValueError("--max-speech-s must be between 5 and 120.")
        if not 0.5 <= args.session_minutes <= 14.5:
            raise ValueError("--session-minutes must be between 0.5 and 14.5.")
        vad = {"silence_ms": args.silence_ms, "max_speech_s": args.max_speech_s}
        caption(args.audio, args.context, args.out, vad, args.session_minutes, args.browser, args.host, args.port)


if __name__ == "__main__":
    run(main)
