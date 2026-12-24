"""Transcribe a few-minute recording in seconds: cut it at pauses, send the pieces to Prisma REST in parallel.

Make the sample voice report once (Timbre 3 voices a reporter phoning in from a flooded ghat):
    python3 transcribe_in_pieces.py make-sample
Transcribe it (pieces under 30 s, sent side by side, each second piece carrying the words before it):
    python3 transcribe_in_pieces.py transcribe
Compare the ways of sending it, and Prisma Batch, on speed and accuracy:
    python3 transcribe_in_pieces.py compare
"""

from __future__ import annotations

import argparse
import io
import json
import math
import os
import random
import re
import threading
import time
import unicodedata
import wave
from array import array
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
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

AUDIO = AudioConfig(sample_rate=16000)  # what a phone records a call at: plenty for Prisma, small to upload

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


STT_URL = "https://api.vachana.ai/stt/v3"
BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
FORMATS = ("transcribe", "verbatim", "codemix")
LANGUAGES = {"hi-IN", "en-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "pa-IN", "ta-IN", "te-IN"}
CARRY = ("pairs", "none", "chain")
METHODS = ("rest-none", "rest-pairs", "rest-chain", "batch")
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
REST_LIMIT_S = 30  # the longest clip one REST request takes
MAX_UPLOAD_MB = 10  # Batch direct upload limit per file
MP3_MINUTES = 40  # how much speech fits in one upload as a 32 kbps MP3 (9.6 MB)
MAX_MINUTES = 20  # past this, Batch is the better tool (see the README)
CONTEXT_CHARS = 1500  # how much of the earlier text goes in previous_text
LAST_CALL = [0.0]  # when the last Prisma call went out
CALL_LOCK = threading.Lock()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))  # -sig: also reads files saved "UTF-8 with BOM"


def clock(seconds: float) -> str:
    return f"{int(seconds // 60)}:{seconds % 60:04.1f}"


# ---------------------------------------------------------------------------
# Audio: read the recording and find the pauses to cut at
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> tuple[int, array]:
    try:
        w = wave.open(io.BytesIO(fix_wav_header(path.read_bytes())))  # also reads a WAV whose header has no real length
    except (EOFError, wave.Error):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it first: "
                         f"ffmpeg -i {path.name} -ac 1 -ar 16000 {path.stem}_16k.wav") from None
    with w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV. Convert it first: "
                             f"ffmpeg -i {path.name} -ac 1 -ar 16000 {path.stem}_16k.wav")
        rate = w.getframerate()
        if not 8000 <= rate <= 48000:
            raise ValueError(f"{path.name} is {rate} Hz; use 8,000 to 48,000 Hz (16,000 is plenty for speech).")
        return rate, array("h", w.readframes(w.getnframes()))


def wav_bytes(samples: array, rate: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())
    return buf.getvalue()


FRAME_S = 0.02  # loudness is measured every 20 ms


def frame_levels(samples: array, rate: int) -> list[float]:
    """Loudness (RMS) of each 20 ms frame."""
    n = int(rate * FRAME_S)
    square = getattr(math, "sumprod", None)  # Python 3.12+: much faster than a generator
    levels = []
    for i in range(0, len(samples) - n + 1, n):
        frame = samples[i:i + n]
        levels.append(math.sqrt((square(frame, frame) if square else sum(s * s for s in frame)) / n))
    return levels


def find_pauses(levels: list[float], min_pause_s: float) -> list[tuple[float, float]]:
    """Every stretch quieter than speech for at least min_pause_s, as (start, end) in seconds."""
    if not levels:
        return []
    ranked = sorted(levels)
    floor, peak = ranked[len(ranked) // 10], ranked[len(ranked) * 95 // 100]  # room noise, loud speech
    threshold = min(max(floor * 3, peak * 0.06), peak * 0.5)
    pauses, start = [], None
    for i, level in enumerate(levels + [math.inf]):  # the sentinel closes a pause at the very end
        if level < threshold and start is None:
            start = i
        elif level >= threshold and start is not None:
            if (i - start) * FRAME_S >= min_pause_s:
                pauses.append((start * FRAME_S, i * FRAME_S))
            start = None
    return pauses


def plan_pieces(total_s: float, levels: list[float], pauses: list[tuple[float, float]],
                max_s: float, min_s: float) -> list[dict]:
    """Cut points: in each window of max_s, the latest of the longest pauses, so pieces stay long and cuts land
    between sentences. With no pause in the window (someone talks for max_s without stopping), the quietest
    20 ms in its second half."""
    pieces, start = [], 0.0
    while total_s - start > max_s:
        window = [(a, b) for a, b in pauses if start + min_s < (a + b) / 2 <= start + max_s]
        if window:
            longest = max(b - a for a, b in window)
            a, b = max((p for p in window if p[1] - p[0] >= 0.6 * longest), key=lambda p: p[0])
            cut, pause = (a + b) / 2, b - a
        else:
            first, last = int((start + max_s / 2) / FRAME_S), int((start + max_s) / FRAME_S)
            quietest = min(range(first, min(last, len(levels))), key=levels.__getitem__)
            cut, pause = quietest * FRAME_S, 0.0
        pieces.append({"start_s": round(start, 2), "end_s": round(cut, 2), "cut_pause_s": round(pause, 2)})
        start = cut
    pieces.append({"start_s": round(start, 2), "end_s": round(total_s, 2), "cut_pause_s": None})
    return pieces


def wav_minutes(path: Path) -> float | None:
    """How long a WAV is, from its size, so a wrong length in the header doesn't matter. None if it isn't a plain WAV."""
    try:
        with wave.open(str(path)) as w:
            return path.stat().st_size / (w.getframerate() * w.getnchannels() * w.getsampwidth()) / 60
    except (EOFError, wave.Error):
        return None


def batch_command(path: Path) -> str:
    """The commands that send this file with Batch alone, made small enough for the upload limit first."""
    if path.stat().st_size <= MAX_UPLOAD_MB * 1024 * 1024:
        return f'compare --methods batch --audio "{path}"'
    to_mp3, minutes = f'ffmpeg -i "{path}" -vn -ac 1 -ar 16000 -b:a 32k', wav_minutes(path)
    # New names, so ffmpeg never writes over its own input.
    if minutes and minutes <= MP3_MINUTES + 0.5:
        small = path.with_name(path.stem + "_small.mp3")
        return f'{to_mp3} "{small}" and then compare --methods batch --audio "{small}"'
    parts, first = path.with_name(path.stem + "_part%d.mp3"), path.with_name(path.stem + "_part0.mp3")
    seconds = MP3_MINUTES * 60
    if minutes:  # equal parts, so there is no last part of only a moment
        seconds = math.ceil(minutes * 60 / math.ceil(minutes / (MP3_MINUTES + 0.5))) + 1
    return (f'{to_mp3} -f segment -segment_time {seconds} "{parts}" and then, for each part it makes, '
            f'compare --methods batch --audio "{first}" --out "out/{first.stem}"')


def split_recording(path: Path, max_s: float, min_pause_s: float) -> tuple[int, array, list[dict]]:
    """Read the WAV and cut it for REST. Batch takes the file as it is, so it never needs this."""
    rate, samples = read_wav(path)
    total = len(samples) / rate
    if total < 1:
        raise ValueError(f"{path.name} is {total:.1f} s long. Record at least a second of speech.")
    if total > MAX_MINUTES * 60:
        raise ValueError(f"{path.name} is {total / 60:.0f} minutes long. Pieces over REST suit recordings up to "
                         f"{MAX_MINUTES} minutes. Send this one to Prisma Batch only: {batch_command(path)}")
    levels = frame_levels(samples, rate)
    pieces = plan_pieces(total, levels, find_pauses(levels, min_pause_s), max_s, min_s=max_s / 3)
    for i, p in enumerate(pieces, 1):
        p["piece"] = i
        p["audio"] = wav_bytes(samples[int(p["start_s"] * rate):int(p["end_s"] * rate)], rate)
    return rate, samples, pieces


# ---------------------------------------------------------------------------
# Prisma REST: one request per piece, up to --workers at once, spaced about 1 a second
# ---------------------------------------------------------------------------

def gnani_key() -> str:
    return TimbreClient().api_key  # the same checks and messages as every other cookbook


def take_turn() -> None:
    """Prisma takes about 1 request per second per key: requests run side by side, but start 1.1 s apart."""
    with CALL_LOCK:
        gap = LAST_CALL[0] + 1.1 - time.monotonic()
        if gap > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(gap)
        LAST_CALL[0] = time.monotonic()


def rest_request(audio: bytes, name: str, form: dict, key: str) -> tuple[str, float]:
    """One piece. Returns its text and when the request that worked went out (time.monotonic())."""
    import requests

    for attempt in range(1, TRIES + 1):
        take_turn()
        sent = time.monotonic()
        try:
            response = requests.post(STT_URL, headers={"X-API-Key-ID": key}, data=form, timeout=60,
                                     files={"audio_file": (name, audio, "audio/wav")})
            problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
        except requests.RequestException as err:  # a dropped connection: send the piece again
            response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return response.json().get("transcript", "").strip(), sent
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem} for {name}. Sending it again in {2 * attempt}s.")
        time.sleep(2 * attempt)


def transcribe_pieces(pieces: list[dict], language: str, fmt: str, carry: str, workers: int, key: str,
                      quiet: bool = False) -> float:
    """Fill in 'text', 'context', 'sent_s' and 'back_s' on every piece. Returns the seconds until the last came back.

    carry none:  every piece at once, no context.
    carry pairs: pieces 1, 3, 5... at once; as soon as piece 1 is back, piece 2 goes with piece 1's words
                 as previous_text, and so on. Half the pieces get context, for about one extra round trip.
    carry chain: one piece at a time, each with all the words so far. Every piece gets context; slowest.
    """
    began = time.monotonic()

    def send(i: int, previous: str) -> int:
        p = pieces[i]
        form = {"model": STT_MODEL, "language_code": language, "format": fmt}
        if previous:
            form["previous_text"] = previous[-CONTEXT_CHARS:]  # the words just before this piece
        p["context"] = bool(previous)
        p["text"], sent = rest_request(p["audio"], f"piece_{p['piece']:02d}.wav", form, key)
        p["sent_s"], p["back_s"] = round(sent - began, 2), round(time.monotonic() - began, 2)
        if not quiet:
            label = "with context" if previous else "no context"
            print(f"  piece {p['piece']:<2} {clock(p['start_s'])}-{clock(p['end_s'])}  sent at {p['sent_s']:4.1f}s  "
                  f"back at {p['back_s']:4.1f}s  {label:<12}  {p['text'][:48]}")
        return i

    with ThreadPoolExecutor(max_workers=workers) as pool:
        if carry == "chain":
            for i in range(len(pieces)):
                send(i, " ".join(p["text"] for p in pieces[:i] if p["text"]))
        elif carry == "none":
            for future in [pool.submit(send, i, "") for i in range(len(pieces))]:
                future.result()
        else:  # pairs
            running = {pool.submit(send, i, "") for i in range(0, len(pieces), 2)}
            while running:
                finished, running = wait(running, return_when=FIRST_COMPLETED)
                for future in finished:
                    i = future.result()
                    if i % 2 == 0 and i + 1 < len(pieces):
                        running.add(pool.submit(send, i + 1, pieces[i]["text"]))
    return time.monotonic() - began


# ---------------------------------------------------------------------------
# Prisma Batch: the whole recording as one job, for the comparison
# ---------------------------------------------------------------------------

def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Batch API call, spaced to about 1 per second and retried on 429 and 5xx."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        take_turn()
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


def batch_transcribe(path: Path, language: str, fmt: str, key: str, poll: float, timeout: float) -> tuple[str, float, float]:
    """Upload, start, poll, download. Returns the text, the seconds from upload to text, and the recording's length
    as Prisma measured it (0 if it doesn't say)."""
    began = time.monotonic()
    config = {"model": STT_MODEL, "language_code": language, "format": fmt}
    with open(path, "rb") as f:
        job = prisma("post", BATCH_URL, key, files=[
            ("config", (None, json.dumps(config), "application/json")),
            ("files", (path.name, f.read())),  # the extension tells Prisma the format
        ])["job_id"]
    prisma("post", f"{BATCH_URL}/{job}/start", key)  # a job does nothing until it is started
    while True:
        status = prisma("get", f"{BATCH_URL}/{job}", key)["status"]
        if status in DONE:
            break
        if time.monotonic() - began > timeout:
            raise ValueError(f"The Prisma Batch job is still running after {timeout:.0f}s. Run compare again later.")
        time.sleep(poll)  # the docs ask for 10 s or more between polls
    files = prisma("get", f"{BATCH_URL}/{job}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        detail = files[0].get("error_message") if files else "no files in the job"
        raise ValueError(f"Prisma Batch could not transcribe {path.name} ({status}): {detail}")
    doc = prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour
    text = " ".join(s["text"].strip() for s in doc.get("segments", []) if s.get("text")) or doc.get("full_transcript", "")
    ends = [s.get("end_time") or 0 for s in doc.get("segments", [])]
    return text.strip(), time.monotonic() - began, float(doc.get("duration_seconds") or max(ends, default=0))


# ---------------------------------------------------------------------------
# Scoring: how many words and names differ from what was really said
# ---------------------------------------------------------------------------

PUNCT_RE = re.compile(r"[।॥,.;:!?\"'“”‘’()\[\]{}…\-–—/]")
# Prisma writes most numbers as digits ("चार नावें" -> "4 नावें"), so numbers said in words are turned into
# digits before comparing. A wrong number still counts as a wrong word.
HINDI_1_TO_99 = (
    "एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस "
    "इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस "
    "छत्तीस सैंतीस अडतीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अडतालीस "
    "उनचास पचास इक्यावन बावन तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ "
    "पैंसठ छियासठ सडसठ अडसठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर "
    "अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानबे "
    "बानबे तिरानबे चौरानबे पचानबे छियानबे सत्तानबे अट्ठानबे निन्यानबे"
).split()
NUMBER_WORDS = {w: i for i, w in enumerate(HINDI_1_TO_99, 1)}
SCALES = {"सौ": 100, "हजार": 1000, "लाख": 100_000, "करोड": 10_000_000}  # spelled as words() folds them


def number_value(word: str) -> int | None:
    if word in NUMBER_WORDS:
        return NUMBER_WORDS[word]
    if word.endswith("ों") and word[:-2] in NUMBER_WORDS:  # चौबीसों घंटे: all twenty-four hours
        return NUMBER_WORDS[word[:-2]]
    return None


def digits_for_numbers(tokens: list[str]) -> list[str]:
    """दो सौ -> 200, चौबीस -> 24, एक हज़ार दो सौ -> 1200. Other words pass through unchanged."""
    out, total, current, in_number = [], 0, 0, False
    for word in tokens + [""]:  # the empty sentinel ends a number at the very end
        value = number_value(word)
        if value is not None and current % 100 == 0:  # "दो सौ चार": a unit after a hundred joins the number
            current, in_number = current + value, True
        elif word in SCALES and in_number:
            scale = SCALES[word]
            if scale == 100:
                current = (current or 1) * 100
            else:
                total, current = total + (current or 1) * scale, 0
        else:
            if in_number:
                out.append(str(total + current))
                total, current, in_number = 0, 0, False
                if value is not None:  # two numbers in a row ("दो तीन"): start the next one
                    current, in_number = value, True
                    continue
            if word:
                out.append(word)
    return out


def words(text: str) -> list[str]:
    """Text to comparable words: no punctuation, nukta and chandrabindu folded (ज़/ज, हँ/हं are one word),
    Devanagari digits and number words as plain digits."""
    text = unicodedata.normalize("NFD", TAG_RE.sub(" ", text)).replace("़", "")  # nukta
    text = unicodedata.normalize("NFC", text).replace("ँ", "ं")  # chandrabindu -> anusvara
    text = text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    text = re.sub(r"(\d):00\b", r"\1", re.sub(r"(?<=\d),(?=\d)", "", text))  # 10:00 बजे -> 10 बजे, 1,200 -> 1200
    return digits_for_numbers(PUNCT_RE.sub(" ", text).casefold().split())


def word_errors(reference: list[str], heard: list[str]) -> int:
    """Words swapped, missed or added (word-level edit distance)."""
    row = list(range(len(heard) + 1))
    for i, ref in enumerate(reference, 1):
        prev, row[0] = row[0], i
        for j, got in enumerate(heard, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (ref != got))
    return row[-1]


def names_heard(names: list[str], reference: str, heard: str) -> tuple[int, int]:
    """How many times each name is said, and how many of those Prisma spelled exactly as in the reference."""
    ref, got = f" {' '.join(words(reference))} ", f" {' '.join(words(heard))} "
    said = right = 0
    for name in names:
        key = f" {' '.join(words(name))} "
        said += ref.count(key)
        right += min(ref.count(key), got.count(key))
    return right, said


def load_reference(path: Path) -> tuple[str, list[str]]:
    """The right transcript: sample_report.json (paragraphs and names) or a plain .txt file."""
    if path.suffix.lower() == ".json":
        data = load_json(path)
        if not isinstance(data["paragraphs"], list) or not all(isinstance(p, str) for p in data["paragraphs"]):
            raise ValueError(f"'paragraphs' in {path.name} must be a list of texts.")
        return " ".join(data["paragraphs"]), list(data.get("names", []))
    return path.read_text(encoding="utf-8-sig"), []


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def check_options(args) -> None:
    if args.language not in LANGUAGES:
        raise ValueError(f"--language {args.language} is not a Prisma language. Use one of: {', '.join(sorted(LANGUAGES))}.")
    if not 10 <= args.max_piece <= 29:
        raise ValueError("--max-piece must be between 10 and 29 seconds (one REST request takes up to 30 s).")
    if not 1 <= args.workers <= 8:
        raise ValueError("--workers must be between 1 and 8.")


def save_pieces(pieces: list[dict], out: Path, name: str) -> None:
    rows = [{k: v for k, v in p.items() if k != "audio"} for p in pieces]
    (out / name).write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def keep_earlier(out: Path, names: list[str]) -> None:
    """Results already in this folder were paid for, and you may have edited them. Move them to a folder of their own."""
    old = [out / n for n in names if (out / n).exists()]
    if not old:
        return
    when, n = datetime.fromtimestamp(max(p.stat().st_mtime for p in old)), 1
    kept = out / f"earlier_{when:%Y%m%d-%H%M%S}"
    while kept.exists():
        n += 1
        kept = out / f"earlier_{when:%Y%m%d-%H%M%S}_{n}"
    kept.mkdir()
    for path in old:
        path.replace(kept / path.name)
    print(f"Note: the earlier {', '.join(p.name for p in old)} moved to {kept}.")


def transcribe(args) -> None:
    check_options(args)
    rate, samples, pieces = split_recording(args.audio, args.max_piece, args.min_pause)
    key = gnani_key()
    total = len(samples) / rate
    args.out.mkdir(parents=True, exist_ok=True)
    print(f"{args.audio.name}: {clock(total)} long, cut at pauses into {len(pieces)} pieces "
          f"(longest {max(p['end_s'] - p['start_s'] for p in pieces):.1f} s). Sending with carry '{args.carry}':")
    took = transcribe_pieces(pieces, args.language, args.format, args.carry, args.workers, key)
    text = " ".join(p["text"] for p in pieces if p["text"])
    keep_earlier(args.out, ["transcript.txt", "pieces.json"])
    (args.out / "transcript.txt").write_text(text + "\n", encoding="utf-8")
    save_pieces(pieces, args.out, "pieces.json")
    print(f"Saved transcript.txt and pieces.json to {args.out}. Text ready {took:.1f} s after the first piece was "
          f"sent, for {clock(total)} of audio. Prisma audio: {total:.1f} s.")


def compare(args) -> None:
    check_options(args)
    reference_path = args.reference
    if reference_path is None and args.audio.resolve() == (HERE / "sample_report.wav").resolve():
        reference_path = HERE / "sample_report.json"  # the sample's own script is the right answer
    reference, names = load_reference(reference_path) if reference_path else ("", [])
    if not args.audio.is_file():
        raise ValueError(f"File not found: {args.audio}")
    pieces, total = [], 0.0
    if args.methods != ["batch"]:  # Batch alone takes MP3 and long recordings, so there is nothing to cut or check
        rate, samples, pieces = split_recording(args.audio, args.max_piece, args.min_pause)
        total = len(samples) / rate
    if "batch" in args.methods and args.audio.stat().st_size > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValueError(f"{args.audio.name} is over {MAX_UPLOAD_MB} MB, the Batch upload limit. "
                         f"To use Batch, make it smaller: {batch_command(args.audio)}"
                         + (". To compare only the REST ways, leave batch out of --methods." if pieces else ""))
    key = gnani_key()
    args.out.mkdir(parents=True, exist_ok=True)
    if pieces:
        print(f"{args.audio.name}: {clock(total)} long, {len(pieces)} pieces for REST. "
              f"Each way sends the whole recording once ({clock(total * len(args.methods))} of Prisma audio in all).")
    else:
        print(f"{args.audio.name}: sending the whole recording to Prisma Batch.")
    results, saved = [], ["compare.md", "compare.json"] + [f"pieces_{m}.json" for m in METHODS]
    for method in args.methods:
        if method == "batch":
            print(f"  batch      uploading, then checking every {args.poll:.0f} s until the job is done...")
            text, took, length = batch_transcribe(args.audio, args.language, args.format, key, args.poll, args.timeout)
            first, total = took, total or length
        else:
            for p in pieces:
                p["text"] = ""
            took = transcribe_pieces(pieces, args.language, args.format, method.split("-")[1], args.workers, key,
                                     quiet=True)
            text = " ".join(p["text"] for p in pieces if p["text"])
            first = min(p["back_s"] for p in pieces)
            keep_earlier(args.out, saved)  # not before the first way has worked
            saved = []
            save_pieces(pieces, args.out, f"pieces_{method}.json")
        row = {"method": method, "seconds": round(took, 1), "first_text_s": round(first, 1), "text": text}
        if reference:
            ref_words = words(reference)
            row["words"], row["words_wrong"] = len(ref_words), word_errors(ref_words, words(text))
            row["names_right"], row["names_said"] = names_heard(names, reference, text)
        results.append(row)
        print(f"  {method:<10} {row['seconds']:6.1f} s   {score_text(row)}")

    keep_earlier(args.out, saved)
    (args.out / "compare.json").write_text(json.dumps({"recording": args.audio.name, "seconds": round(total, 1),
                                                       "results": results}, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8")
    write_compare_md(args.out / "compare.md", args.audio.name, total, len(pieces), results, bool(reference))
    print(f"Saved compare.md and compare.json to {args.out}. Prisma audio: {total * len(args.methods):.1f} s.")


def score_text(row: dict) -> str:
    if "words" not in row:
        return "words: not checked (no --reference)"
    pct = 100 * row["words_wrong"] / max(row["words"], 1)
    names = f"   names right {row['names_right']}/{row['names_said']}" if row["names_said"] else ""
    return f"words wrong {row['words_wrong']:>3}/{row['words']} ({pct:4.1f}%){names}"


def write_compare_md(path: Path, name: str, total: float, n_pieces: int, results: list[dict], scored: bool) -> None:
    lines = [f"# {name}: REST pieces or Batch", "",
             f"Recording: {clock(total)} long" + (f", cut into {n_pieces} pieces for REST." if n_pieces else "."), "",
             "| Way | Text ready after | First text after | Words wrong | Names right |",
             "|---|---|---|---|---|"]
    for r in results:
        wrong = f"{r['words_wrong']} of {r['words']} ({100 * r['words_wrong'] / max(r['words'], 1):.1f}%)" if scored else "not checked"
        names = f"{r['names_right']} of {r['names_said']}" if scored and r["names_said"] else "not checked"
        lines.append(f"| {r['method']} | {r['seconds']:.1f} s | {r['first_text_s']:.1f} s | {wrong} | {names} |")
    for r in results:
        lines += ["", f"## {r['method']}", "", r["text"] or "(no text)"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# make-sample: voice the sample report with Timbre 3, as a phone would record it on a riverbank
# ---------------------------------------------------------------------------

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
    keep_sample(args.out, HERE / "sample_report.wav", args.force)
    report = load_json(args.sample)
    check_voice(report["voice"], args.sample.name)
    if report["language"] not in LANGUAGES:
        raise ValueError(f"'language' in {args.sample.name} must be one of: {', '.join(sorted(LANGUAGES))}.")
    paragraphs = report["paragraphs"]
    if not isinstance(paragraphs, list) or not paragraphs or not all(isinstance(p, str) and p.strip() for p in paragraphs):
        raise ValueError(f"'paragraphs' in {args.sample.name} must be a list of texts, none of them empty.")
    for text in paragraphs:
        check_tags(text)
    gap = report.get("paragraph_gap_s", 0.9)
    if not 0.2 <= gap <= 3:
        raise ValueError("'paragraph_gap_s' must be between 0.2 and 3 seconds.")
    spec = report.get("noise")
    if spec and (spec.get("kind") not in ("hiss", "wind", "voices") or not 0 <= spec.get("snr_db", -1) <= 40):
        raise ValueError("'noise' needs kind hiss, wind or voices, and snr_db from 0 to 40.")

    client, rate, billable = TimbreClient(), AUDIO["sample_rate"], 0
    track = array("h", bytes(int(0.6 * rate) * 2))  # the phone starts recording a moment before she speaks
    for i, text in enumerate(paragraphs, 1):
        audio = client.synthesize(text, voice=report["voice"], model=MODEL, language=report["language"],
                                  audio_config=AUDIO)
        billable += len(text)
        with wave.open(io.BytesIO(audio)) as w:
            if w.getframerate() != rate or w.getsampwidth() != 2:
                raise ValueError(f"Expected {rate} Hz 16-bit audio, got {w.getframerate()} Hz.")
            clip = array("h", w.readframes(w.getnframes()))
        track.extend(clip)
        track.extend(array("h", bytes(int(gap * rate) * 2)))
        print(f"  paragraph {i}  {len(clip) / rate:5.1f}s  {text[:56]}")
    track = add_noise(track, spec, random.Random(7), rate)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(wav_bytes(track, rate))
    where = f", {spec['kind']} noise at {spec['snr_db']} dB" if spec else ""
    print(f"Saved {args.out.name}: {clock(len(track) / rate)}, {rate // 1000} kHz mono{where}. Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    m = sub.add_parser("make-sample", help="voice the sample report with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_report.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_report.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")

    def common(p):
        p.add_argument("--audio", type=Path, default=HERE / "sample_report.wav", help="a 16-bit mono WAV file")
        p.add_argument("--language", default="hi-IN")
        p.add_argument("--format", choices=FORMATS, default="transcribe")
        p.add_argument("--max-piece", type=float, default=25, help="longest piece in seconds (REST takes up to 30)")
        p.add_argument("--min-pause", type=float, default=0.25, help="shortest quiet stretch to cut at, in seconds")
        p.add_argument("--workers", type=int, default=4, help="requests in flight at once")

    t = sub.add_parser("transcribe", help="cut at pauses and send the pieces to Prisma REST side by side")
    common(t)
    t.add_argument("--carry", choices=CARRY, default="pairs", help="how previous_text is passed between pieces")
    t.add_argument("--out", type=Path, default=HERE / "out")

    c = sub.add_parser("compare", help="REST with each kind of carry, and Batch: speed and accuracy")
    common(c)
    c.add_argument("--methods", nargs="+", choices=METHODS, default=list(METHODS))
    c.add_argument("--reference", type=Path, help="the right transcript (.txt, or .json like sample_report.json)")
    c.add_argument("--poll", type=float, default=10, help="seconds between Batch status checks")
    c.add_argument("--timeout", type=float, default=900, help="give up on Batch after this many seconds")
    c.add_argument("--out", type=Path, default=HERE / "out" / "compare")

    args = parser.parse_args()
    {"make-sample": make_sample, "transcribe": transcribe, "compare": compare}[args.command](args)


if __name__ == "__main__":
    run(main)
