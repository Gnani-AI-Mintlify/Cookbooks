"""gnani.py: a small client for the Gnani API, shared by every cookbook in this repo.

It covers:
  * Gnani Prisma v3.0 speech-to-text: REST (clips up to 30 s), realtime WebSocket, and Batch
  * Gnani Timbre v3.0 text-to-speech: REST, streaming (SSE) and realtime WebSocket
  * Voice cloning (speaker embeddings)
  * Gnani Evon v3.5, or any OpenAI-compatible LLM, set with LLM_BASE_URL / LLM_API_KEY / LLM_MODEL

Every call supports a dry run. A dry run makes no network requests and spends no credits:
TTS returns silence of a realistic length, STT returns the reference transcript stored next
to the audio file (`<name>.ref.txt`), and the LLM returns a canned reply from the cookbook.

The same file is copied into every cookbook folder so each folder runs on its own.
The same file is copied into cookbooks 46 to 57; keep the copies identical.
"""
from __future__ import annotations

import asyncio
import base64
import difflib
import hashlib
import io
import json
import os
import random
import re
import shutil
import subprocess
import sys
import threading
import time
import unicodedata
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Iterator
from urllib.parse import urlsplit

import numpy as np

__version__ = "1.0.0"

# --------------------------------------------------------------------------------------
# Constants
# --------------------------------------------------------------------------------------
API_BASE = os.environ.get("GNANI_API_BASE", "https://api.vachana.ai").rstrip("/")
PRISMA_MODEL = "prisma-v3.0"
TIMBRE_MODEL = "timbre-v3.0"
EVON_MODEL = "evon-v3.5"
VOICE_CLONE_MODEL = "vachana-vc-v1"

# The 13 voices these cookbooks use, out of Timbre v3.0's 34. To use another, add its name here. Every voice speaks all 10 languages.
TIMBRE_VOICES = {
    "female": ["Shivani", "Lakshmi", "Kalpana", "Chetana", "Vasudha", "Riyaa", "Tarika"],
    "male": ["Avinash", "Shubham", "Prakash", "Devansh", "Yashraj", "Harshad"],
}
ALL_VOICES = TIMBRE_VOICES["female"] + TIMBRE_VOICES["male"]
LANGUAGES = ["hi-IN", "en-IN", "ta-IN", "te-IN", "kn-IN", "ml-IN", "mr-IN", "pa-IN", "bn-IN", "gu-IN"]
TIMBRE_SPEEDS = (0.8, 1.0, 1.2)
AUDIO_TAGS = (
    "<laugh>", "<giggle>", "<sigh>", "<exhales>", "<sniffles>", "<yawns>", "<coughs>", "<clears throat>",
    "<clears throat>", "<whispers>", "<shouting>", "<excited>", "<slow>", "<pauses>",
)

TTS_MAX_CHARS = 2048
STT_REST_MAX_SECONDS = 30.0
STT_STREAM_FRAME_BYTES = 1024          # 512 samples of 16-bit PCM
STT_STREAM_RATES = (8000, 16000, 44100, 48000)

# List prices from docs.gnani.ai/resources/limits-and-billing (Dec 2026, excluding GST).
# Check the current page before quoting these anywhere.
STT_RUPEES_PER_HOUR = 20.0
TTS_RUPEES_PER_10K_CHARS = 18.0

BATCH_TERMINAL = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
RETRY_STATUS = {429, 500, 502, 503, 504}

SIGNUP_BASE = "https://app.gnani.ai/voice"


def cookbook_name() -> str:
    """The cookbook folder this script runs from, e.g. '46-realtime-voice-agent'."""
    return Path(sys.argv[0]).resolve().parent.name or "cookbook"


def signup_url() -> str:
    """Where a new developer gets a free key. Tagged so Gnani can see which cookbook brought them."""
    return (f"{SIGNUP_BASE}?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks"
            f"&utm_content={cookbook_name()}")


MISSING_KEY = (
    "Error: GNANI_API_KEY is not set. Get a free key at {url} , then run the command again "
    "and paste it when asked (or put it in .env after GNANI_API_KEY=). To preview for free, add --dry-run."
)


class GnaniError(RuntimeError):
    """Raised for any problem the user can fix. The message always starts with 'Error:'."""


# --------------------------------------------------------------------------------------
# Settings
# --------------------------------------------------------------------------------------
_KEY_NOTE_SHOWN: list[bool] = []        # the note about two keys is printed once per run


def load_env(path: str | Path | None = None, quiet: bool = False) -> None:
    """Read KEY=value lines from the first .env found: next to the script, in the current folder, or in the
    main cookbooks folder. Values already set in the environment win. No external package needed.
    An empty GNANI_API_KEY in one .env doesn't hide the key in the next one."""
    here = Path(sys.argv[0]).resolve().parent
    candidates = [Path(path)] if path else [here / ".env", Path.cwd() / ".env", here.parent / ".env"]
    files = []
    for p in candidates:
        if not p.is_file():
            continue
        values = {}
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            value = value.strip()
            if value[:1] in ("'", '"') and value[0] in value[1:]:
                value = value[1:value.index(value[0], 1)]
            else:
                value = re.split(r"(?:^|\s)#", value, maxsplit=1)[0].strip()  # a note after the value is not part of it
            if value:
                values[key.strip()] = value
        files.append(values)
    if not files:
        return
    terminal = os.environ.get("GNANI_API_KEY", "").strip()
    saved = next((v["GNANI_API_KEY"] for v in files if v.get("GNANI_API_KEY")), "")
    for key, value in files[0].items():
        os.environ.setdefault(key, value)
    if saved and not terminal:
        os.environ["GNANI_API_KEY"] = saved
    elif saved and saved != terminal and not quiet and not _KEY_NOTE_SHOWN:
        _KEY_NOTE_SHOWN.append(True)
        print("Note: using the GNANI_API_KEY set in this terminal, not the one in .env. To use .env instead, run "
              "Remove-Item Env:GNANI_API_KEY (PowerShell), set GNANI_API_KEY= (Command Prompt) or "
              "unset GNANI_API_KEY (Mac), then try again.", file=sys.stderr)


def ws_base() -> str:
    if os.environ.get("GNANI_WS_BASE"):
        return os.environ["GNANI_WS_BASE"].rstrip("/")
    base = os.environ.get("GNANI_API_BASE", API_BASE).rstrip("/")
    return base.replace("https://", "wss://", 1).replace("http://", "ws://", 1)


def http_base() -> str:
    return os.environ.get("GNANI_API_BASE", API_BASE).rstrip("/")


def fail(message: str, code: int = 1) -> "None":
    """Print a friendly error and exit. Use in main() so beginners never see a traceback."""
    print(message if message.startswith("Error:") else f"Error: {message}", file=sys.stderr)
    sys.exit(code)


def run_main(main: Callable[[], None]) -> None:
    """Run a cookbook's main() and turn GnaniError and Ctrl+C into clean exits."""
    for stream in (sys.stdout, sys.stderr):          # Indian scripts print on any Windows console
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    try:
        main()
    except GnaniError as exc:
        fail(str(exc))
    except (ConnectionError, TimeoutError) as exc:
        fail(f"Error: the connection to Gnani dropped ({exc}). Check your internet and run the same command again.")
    except KeyboardInterrupt:
        print("\nStopped.", file=sys.stderr)
        sys.exit(130)


# --------------------------------------------------------------------------------------
# Usage and cost
# --------------------------------------------------------------------------------------
@dataclass
class Usage:
    requests: int = 0
    characters: int = 0
    audio_seconds: float = 0.0
    llm_calls: int = 0

    def cost_rupees(self) -> float:
        return (self.characters / 10_000) * TTS_RUPEES_PER_10K_CHARS + (self.audio_seconds / 3600) * STT_RUPEES_PER_HOUR

    def summary(self, dry_run: bool) -> str:
        parts = [f"{self.requests} request(s)"]
        if self.characters:
            parts.append(f"{self.characters} characters")
        if self.audio_seconds:
            parts.append(f"{self.audio_seconds:.1f} s of audio")
        if self.llm_calls:
            parts.append(f"{self.llm_calls} LLM call(s)")
        cost = self.cost_rupees()
        tail = f", about Rs {cost:.2f}" if cost else ""
        if self.llm_calls:
            tail += " plus LLM tokens"
        return f"[{'dry run' if dry_run else 'live'}] " + ", ".join(parts) + tail


# --------------------------------------------------------------------------------------
# Audio helpers (WAV in pure Python + numpy; other formats need ffmpeg)
# --------------------------------------------------------------------------------------
def have_ffmpeg() -> bool:
    return shutil.which("ffmpeg") is not None


def _decode_with_ffmpeg(path: Path, sample_rate: int | None) -> bytes:
    if not have_ffmpeg():
        raise GnaniError(
            f"Error: {path.name} is not a WAV file and ffmpeg is not installed. "
            "Convert it to WAV first, or install ffmpeg (see the README's Troubleshooting)."
        )
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-f", "wav", "-acodec", "pcm_s16le"]
    if sample_rate:
        cmd += ["-ar", str(sample_rate)]
    cmd += ["-"]
    out = subprocess.run(cmd, capture_output=True)
    if out.returncode != 0:
        raise GnaniError(f"Error: ffmpeg could not read {path.name}: {out.stderr.decode(errors='ignore')[:200]}")
    return out.stdout


def read_wav_bytes(data: bytes) -> tuple[np.ndarray, int]:
    """WAV bytes -> (int16 array shaped (samples, channels), sample_rate)."""
    with wave.open(io.BytesIO(data), "rb") as w:
        sr, ch, width, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    if width == 2:
        x = np.frombuffer(raw, dtype="<i2")
    elif width == 1:
        x = ((np.frombuffer(raw, dtype=np.uint8).astype(np.int16) - 128) << 8)
    elif width == 4:
        x = (np.frombuffer(raw, dtype="<i4") >> 16).astype(np.int16)
    else:
        raise GnaniError(f"Error: unsupported WAV sample width ({width} bytes). Save it as 16-bit PCM.")
    return x.reshape(-1, ch).copy(), sr


def load_audio(path: str | Path, sample_rate: int | None = None, mono: bool = True) -> tuple[np.ndarray, int]:
    """Load any audio file. Returns int16 samples, shape (n,) if mono else (n, channels)."""
    path = Path(path)
    if not path.is_file():
        raise GnaniError(f"Error: audio file not found: {path}")
    data = path.read_bytes()
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        try:
            x, sr = read_wav_bytes(data)
        except wave.Error:
            x, sr = read_wav_bytes(_decode_with_ffmpeg(path, None))
    else:
        x, sr = read_wav_bytes(_decode_with_ffmpeg(path, None))
    if mono:
        x = x.mean(axis=1).astype(np.int16) if x.shape[1] > 1 else x[:, 0]
    if sample_rate and sample_rate != sr:
        x = resample(x, sr, sample_rate)
        sr = sample_rate
    return x, sr


def resample(x: np.ndarray, sr_from: int, sr_to: int) -> np.ndarray:
    """Linear-interpolation resample. Good enough for speech recognition input."""
    if sr_from == sr_to or len(x) == 0:
        return x
    n_out = int(round(len(x) * sr_to / sr_from))
    t_in = np.arange(len(x)) / sr_from
    t_out = np.arange(n_out) / sr_to
    if x.ndim == 1:
        return np.interp(t_out, t_in, x.astype(np.float32)).astype(np.int16)
    return np.stack([np.interp(t_out, t_in, x[:, c].astype(np.float32)) for c in range(x.shape[1])], axis=1).astype(np.int16)


def wav_bytes(x: np.ndarray, sample_rate: int) -> bytes:
    x = np.asarray(x, dtype=np.int16)
    ch = 1 if x.ndim == 1 else x.shape[1]
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(x.tobytes())
    return buf.getvalue()


def write_wav(path: str | Path, x: np.ndarray, sample_rate: int) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(wav_bytes(x, sample_rate))
    return path


def silence(seconds: float, sample_rate: int) -> np.ndarray:
    return np.zeros(max(0, int(round(seconds * sample_rate))), dtype=np.int16)


def duration_of(x: np.ndarray, sample_rate: int) -> float:
    return len(x) / float(sample_rate)


def audio_duration(path: str | Path) -> float:
    path = Path(path)
    data = path.read_bytes()[:64]
    if data[:4] == b"RIFF":
        try:
            with wave.open(str(path), "rb") as w:
                return w.getnframes() / float(w.getframerate())
        except wave.Error:
            pass
    if shutil.which("ffprobe"):
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True,
        )
        try:
            return float(out.stdout.strip())
        except ValueError:
            return 0.0
    return 0.0


def mix_at(timeline: np.ndarray, clip: np.ndarray, start_s: float, sample_rate: int) -> np.ndarray:
    """Add clip into timeline at start_s, growing the timeline if needed. Returns the timeline."""
    start = int(round(start_s * sample_rate))
    end = start + len(clip)
    if end > len(timeline):
        timeline = np.concatenate([timeline, np.zeros(end - len(timeline), dtype=np.int16)])
    mixed = timeline[start:end].astype(np.int32) + clip.astype(np.int32)
    timeline[start:end] = np.clip(mixed, -32768, 32767).astype(np.int16)
    return timeline


def frame_energy_db(x: np.ndarray, sample_rate: int, frame_s: float = 0.02) -> np.ndarray:
    hop = max(1, int(sample_rate * frame_s))
    n = len(x) // hop
    if n == 0:
        return np.array([-120.0])
    frames = x[: n * hop].astype(np.float32).reshape(n, hop) / 32768.0
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    return 20 * np.log10(rms)


def speech_regions(x: np.ndarray, sample_rate: int, threshold_db: float = -40.0,
                   min_silence_s: float = 0.35, min_speech_s: float = 0.15) -> list[tuple[float, float]]:
    """Return [(start_s, end_s)] of speech, found by frame energy."""
    frame_s = 0.02
    db = frame_energy_db(x, sample_rate, frame_s)
    loud = db > threshold_db
    regions, start, quiet = [], None, 0
    for i, is_loud in enumerate(loud):
        if is_loud:
            if start is None:
                start = i
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet * frame_s >= min_silence_s:
                end = i - quiet + 1
                if (end - start) * frame_s >= min_speech_s:
                    regions.append((start * frame_s, end * frame_s))
                start, quiet = None, 0
    if start is not None:
        end = len(loud) - quiet
        if (end - start) * frame_s >= min_speech_s:
            regions.append((start * frame_s, end * frame_s))
    return regions


def split_on_silence(x: np.ndarray, sample_rate: int, max_s: float = 25.0, threshold_db: float = -40.0) -> list[tuple[int, int]]:
    """Cut audio into pieces no longer than max_s, cutting at the quietest point near each limit.
    Returns [(start_sample, end_sample)]."""
    frame_s = 0.02
    db = frame_energy_db(x, sample_rate, frame_s)
    hop = int(sample_rate * frame_s)
    max_frames = int(max_s / frame_s)
    cuts, pos = [0], 0
    total = len(db)
    while total - pos > max_frames:
        lo = pos + int(max_frames * 0.5)
        hi = pos + max_frames
        window = db[lo:hi]
        # prefer the centre of the longest run of quiet frames in the window
        quiet = window < threshold_db
        best, best_len, run_start = None, 0, None
        for i, q in enumerate(list(quiet) + [False]):
            if q and run_start is None:
                run_start = i
            elif not q and run_start is not None:
                if i - run_start > best_len:
                    best, best_len = (run_start + i) // 2, i - run_start
                run_start = None
        cut = lo + (best if best is not None else int(np.argmin(window)))
        cuts.append(cut)
        pos = cut
    pieces = []
    for a, b in zip(cuts, cuts[1:] + [total]):
        pieces.append((a * hop, min(len(x), b * hop) if b < total else len(x)))
    return [(a, b) for a, b in pieces if b - a > int(0.1 * sample_rate)]


def ffmpeg_tempo(x: np.ndarray, sample_rate: int, factor: float) -> np.ndarray:
    """Change speed without changing pitch (needs ffmpeg). factor > 1 is faster."""
    if abs(factor - 1.0) < 0.005:
        return x
    if not have_ffmpeg():
        raise GnaniError("Error: ffmpeg is needed to fit audio to an exact length. Install ffmpeg (see Troubleshooting).")
    filters, f = [], factor
    while f > 2.0:
        filters.append("atempo=2.0")
        f /= 2.0
    while f < 0.5:
        filters.append("atempo=0.5")
        f /= 0.5
    filters.append(f"atempo={f:.4f}")
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "wav", "-i", "-", "-filter:a", ",".join(filters), "-f", "wav", "-"],
        input=wav_bytes(x, sample_rate), capture_output=True,
    )
    if out.returncode != 0:
        raise GnaniError("Error: ffmpeg could not change the audio speed.")
    y, _ = read_wav_bytes(out.stdout)
    return y[:, 0]


def save_audio(path: str | Path, x: np.ndarray, sample_rate: int) -> Path:
    """Save as WAV, or as MP3 when the name ends in .mp3 and ffmpeg is installed."""
    path = Path(path)
    if path.suffix.lower() != ".mp3":
        return write_wav(path, x, sample_rate)
    if not have_ffmpeg():
        raise GnaniError("Error: saving MP3 needs ffmpeg. Install it, or use --format wav.")
    path.parent.mkdir(parents=True, exist_ok=True)
    out = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "wav", "-i", "-", "-b:a", "96k", str(path)],
                         input=wav_bytes(x, sample_rate), capture_output=True)
    if out.returncode != 0:
        raise GnaniError(f"Error: ffmpeg could not write {path.name}.")
    return path


_SILENT_MP3_FRAME = bytes.fromhex("FFFB9064") + bytes(413)   # 26 ms of silence, 128 kbps, 44.1 kHz


def _silent_audio(seconds: float, container: str, sample_rate: int) -> bytes:
    if container == "mp3":
        return _SILENT_MP3_FRAME * max(1, int(seconds / 0.026122))
    pcm = silence(seconds, sample_rate)
    if container == "raw":
        return pcm.tobytes()
    return wav_bytes(pcm, sample_rate)


def audio_looks_right(x: np.ndarray, sample_rate: int, text: str, speed: float = 1.0) -> bool:
    """Catch empty, silent or cut-off speech: at least a quarter of the expected length, and audible."""
    if len(x) == 0:
        return False
    seconds = len(x) / sample_rate
    loud = float(np.sqrt(np.mean((x.astype(np.float32) / 32768.0) ** 2)) + 1e-12)
    expected = estimate_speech_seconds(text, speed)
    return seconds >= 0.25 * expected and 20 * np.log10(loud) > -55


def estimate_speech_seconds(text: str, speed: float = 1.0) -> float:
    """Rough spoken length: ~14 characters a second at speed 1.0, plus time for pause tags."""
    clean = re.sub(r"<[^>]+>", "", text)
    pauses = text.count("<pauses>") * 0.6
    return max(0.4, len(clean.strip()) / (14.0 * speed) + pauses)


# --------------------------------------------------------------------------------------
# Text helpers
# --------------------------------------------------------------------------------------
_SENT_END = re.compile(r"(?<=[.!?।॥])\s+|\n{2,}")


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENT_END.split(text) if s and s.strip()]


def chunk_text(text: str, limit: int = 1800) -> list[str]:
    """Pack sentences into chunks under `limit` characters (Timbre takes up to 2,048)."""
    chunks, current = [], ""
    for sentence in split_sentences(text):
        while len(sentence) > limit:                      # a single very long sentence
            cut = sentence.rfind(" ", 0, limit)
            cut = cut if cut > 0 else limit
            if current:
                chunks.append(current)
                current = ""
            chunks.append(sentence[:cut].strip())
            sentence = sentence[cut:].strip()
        if len(current) + len(sentence) + 1 > limit and current:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    return chunks


def normalize(text: str) -> str:
    """Lower-case, NFC, punctuation removed, single spaces. Works for every Indic script."""
    text = unicodedata.normalize("NFC", text).lower()
    text = "".join(ch if (unicodedata.category(ch)[0] in "LMN" or ch.isspace()) else " " for ch in text)
    return re.sub(r"\s+", " ", text).strip()


def fuzzy_find(text: str, phrase: str) -> float:
    """Best similarity (0 to 1) between `phrase` and any same-length run of words in `text`."""
    t, p = normalize(text).split(), normalize(phrase).split()
    if not t or not p:
        return 0.0
    target = " ".join(p)
    best = 0.0
    for size in {max(1, len(p) - 1), len(p), len(p) + 1}:
        for i in range(0, max(1, len(t) - size + 1)):
            window = " ".join(t[i:i + size])
            best = max(best, difflib.SequenceMatcher(None, window, target).ratio())
            if best == 1.0:
                return best
    return best


def edit_distance(a: list, b: list) -> int:
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y))
        prev = cur
    return prev[-1]


def wer(reference: str, hypothesis: str) -> float:
    ref, hyp = normalize(reference).split(), normalize(hypothesis).split()
    return edit_distance(ref, hyp) / max(1, len(ref))


def cer(reference: str, hypothesis: str) -> float:
    ref, hyp = normalize(reference).replace(" ", ""), normalize(hypothesis).replace(" ", "")
    return edit_distance(list(ref), list(hyp)) / max(1, len(ref))


_SCRIPTS = [
    ("hi-IN", 0x0900, 0x097F), ("bn-IN", 0x0980, 0x09FF), ("pa-IN", 0x0A00, 0x0A7F),
    ("gu-IN", 0x0A80, 0x0AFF), ("ta-IN", 0x0B80, 0x0BFF), ("te-IN", 0x0C00, 0x0C7F),
    ("kn-IN", 0x0C80, 0x0CFF), ("ml-IN", 0x0D00, 0x0D7F),
]


def script_language(text: str) -> str:
    """Guess a language code from the script (Devanagari counts as Hindi)."""
    counts = {code: 0 for code, _, _ in _SCRIPTS}
    latin = 0
    for ch in text:
        o = ord(ch)
        if ch.isascii() and ch.isalpha():
            latin += 1
        for code, lo, hi in _SCRIPTS:
            if lo <= o <= hi:
                counts[code] += 1
    code, n = max(counts.items(), key=lambda kv: kv[1])
    return code if n > latin * 0.3 and n > 0 else "en-IN"


# ---- Romanisation and language checks ---------------------------------------------------
# All the Indian scripts below share one Unicode layout, so one table romanises them all.
_BRAHMIC_BASES = {0x0900: "deva", 0x0980: "beng", 0x0A00: "guru", 0x0A80: "gujr", 0x0B80: "taml",
                  0x0C00: "telu", 0x0C80: "knda", 0x0D00: "mlym"}
_VOWELS = {0x05: "a", 0x06: "aa", 0x07: "i", 0x08: "ee", 0x09: "u", 0x0A: "oo", 0x0B: "ri", 0x0D: "e", 0x0E: "e",
           0x0F: "e", 0x10: "ai", 0x11: "o", 0x12: "o", 0x13: "o", 0x14: "au"}
_SIGNS = {0x3E: "aa", 0x3F: "i", 0x40: "ee", 0x41: "u", 0x42: "oo", 0x43: "ri", 0x44: "ri", 0x45: "e", 0x46: "e",
          0x47: "e", 0x48: "ai", 0x49: "o", 0x4A: "o", 0x4B: "o", 0x4C: "au", 0x57: "au"}
_CONS = {0x15: "k", 0x16: "kh", 0x17: "g", 0x18: "gh", 0x19: "ng", 0x1A: "ch", 0x1B: "chh", 0x1C: "j", 0x1D: "jh",
         0x1E: "ny", 0x1F: "t", 0x20: "th", 0x21: "d", 0x22: "dh", 0x23: "n", 0x24: "t", 0x25: "th", 0x26: "d",
         0x27: "dh", 0x28: "n", 0x29: "n", 0x2A: "p", 0x2B: "ph", 0x2C: "b", 0x2D: "bh", 0x2E: "m", 0x2F: "y",
         0x30: "r", 0x31: "r", 0x32: "l", 0x33: "l", 0x34: "zh", 0x35: "v", 0x36: "sh", 0x37: "sh", 0x38: "s",
         0x39: "h", 0x58: "q", 0x59: "kh", 0x5A: "gh", 0x5B: "z", 0x5C: "r", 0x5D: "rh", 0x5E: "f", 0x5F: "y"}
_SCHWA_DROP = {"deva", "beng", "guru", "gujr"}          # "राम" is "ram", not "rama"
_OVERRIDES = {"taml": {0x24: "th"}, "mlym": {0x24: "th"}}  # Tamil and Malayalam த/ത read "th"


def _brahmic(ch: str):
    o = ord(ch)
    for base, script in _BRAHMIC_BASES.items():
        if base <= o < base + 0x80:
            return script, o - base
    return None, None


def romanise(text: str) -> str:
    """Readable Latin spelling of Indian-script text, for people who can't read the script.
    'मुझे स्टेशन जाने का रास्ता बताइए' -> 'mujhe steshan jaane kaa raastaa bataaie'.
    Latin text passes through unchanged. Not a formal scheme; made to be read aloud."""
    out, words = [], re.split(r"(\s+)", text or "")
    for word in words:
        if not word or word.isspace():
            out.append(word)
            continue
        res, pending_a, script_seen = [], False, None
        for ch in word:
            script, off = _brahmic(ch)
            if script is None:
                if pending_a:
                    res.append("a")
                    pending_a = False
                res.append(ch)
                continue
            script_seen = script
            if off in _CONS:
                if pending_a:
                    res.append("a")
                res.append(_OVERRIDES.get(script, {}).get(off, _CONS[off]))
                pending_a = True
            elif off in _SIGNS:
                res.append(_SIGNS[off])
                pending_a = False
            elif off == 0x4D:                                  # virama: no vowel
                pending_a = False
            elif off in _VOWELS:
                if pending_a:
                    res.append("a")
                    pending_a = False
                res.append(_VOWELS[off])
            elif off in (0x01, 0x02):                          # nasal sounds
                if pending_a:
                    res.append("a")
                    pending_a = False
                res.append("n")
            elif off == 0x03:
                res.append("h")
            elif 0x66 <= off <= 0x6F:
                res.append(str(off - 0x66))
            elif off == 0x64 or off == 0x65:                   # danda
                if pending_a:
                    res.append("a")
                    pending_a = False
                res.append(".")
        if pending_a and script_seen not in _SCHWA_DROP:
            res.append("a")
        word_out = "".join(res)
        if script_seen == "taml":
            word_out = word_out.replace("ngk", "ng").replace("nyj", "nj").replace("nych", "nj")
        out.append(word_out)
    return "".join(out)


_LANG_SCRIPT = {"hi-IN": "deva", "mr-IN": "deva", "bn-IN": "beng", "pa-IN": "guru", "gu-IN": "gujr", "ta-IN": "taml",
                "te-IN": "telu", "kn-IN": "knda", "ml-IN": "mlym", "en-IN": "latn"}
_SCRIPT_LANG = {"deva": "hi-IN", "beng": "bn-IN", "guru": "pa-IN", "gujr": "gu-IN", "taml": "ta-IN", "telu": "te-IN",
                "knda": "kn-IN", "mlym": "ml-IN", "latn": "en-IN"}


def main_script(text: str) -> str | None:
    """The script most letters are in: deva, taml, latn, ... (None for no letters)."""
    counts: dict[str, int] = {}
    for ch in text or "":
        script, _ = _brahmic(ch)
        if script is None and ch.isascii() and ch.isalpha():
            script = "latn"
        if script:
            counts[script] = counts.get(script, 0) + 1
    return max(counts, key=counts.get) if counts else None


def script_matches(text: str, language: str) -> bool:
    """True if the text is mostly in the script of `language`. Latin is fine for any language
    (names, English words, romanised Hindi), so only a different Indian script fails."""
    script = main_script(text)
    want = _LANG_SCRIPT.get(language)
    return script is None or want is None or script == want or script == "latn"


def ensure_language(llm, text: str, language: str) -> str:
    """If an LLM answered in the wrong script for `language`, ask it once to rewrite."""
    if llm.dry_run or script_matches(text, language) or language not in _LANG_SCRIPT:
        return text
    names = {"hi-IN": "Hindi", "mr-IN": "Marathi", "bn-IN": "Bengali", "pa-IN": "Punjabi", "gu-IN": "Gujarati",
             "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada", "ml-IN": "Malayalam", "en-IN": "English"}
    print(f"  (the reply was not in {names[language]}; asking for a rewrite)", file=sys.stderr)
    fixed = llm.chat([{"role": "system", "content": f"Rewrite the text in natural {names[language]}, in its own script. "
                                                    "Keep names and numbers. Reply with the rewritten text only."},
                      {"role": "user", "content": text}], max_tokens=900, temperature=0.1)
    return fixed or text


def file_hash(*parts: object) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(json.dumps(p, sort_keys=True, ensure_ascii=False, default=str).encode())
    return h.hexdigest()[:16]


def ref_text_for(audio_path: str | Path) -> str | None:
    """The reference transcript stored next to an audio file as <name>.ref.txt, if any."""
    p = Path(audio_path)
    ref = p.with_name(p.stem + ".ref.txt")
    return ref.read_text(encoding="utf-8").strip() if ref.is_file() else None


def parse_speaker_lines(text: str) -> list[tuple[str, str]]:
    """'Agent: hello' lines -> [('Agent', 'hello')]. Lines without a label get speaker ''."""
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^([A-Za-z][\w ]{0,20}):\s*(.+)$", line)
        out.append((m.group(1), m.group(2)) if m else ("", line))
    return out


def speaker_index(seg: dict) -> int | None:
    """0-based speaker of a Prisma Batch segment, or None if it has no speaker or no words.

    Prisma numbers speakers from 1 (1, 2, ...) and marks stretches with no speech as -1."""
    if not str(seg.get("text") or "").strip():
        return None
    try:
        sid = int(seg.get("speaker_id"))
    except (TypeError, ValueError):
        return 0                      # no diarization: one speaker
    return sid - 1 if sid >= 1 else (0 if sid == 0 else None)


# --------------------------------------------------------------------------------------
# First run: get and save the developer's own Gnani key
# --------------------------------------------------------------------------------------
def check_key(key: str) -> tuple[bool, str]:
    """Check a key with a free call (list Batch jobs). Returns (ok, message).
    Only a clear "this key is wrong" answer rejects it. A key that works for some models
    but not Batch (403 SCOPE_NOT_ALLOWED) is accepted; the real call will say if it can't be used."""
    import requests
    try:
        r = requests.get(http_base() + "/stt/v3/batch/jobs", params={"limit": 1}, timeout=20,
                         headers={"X-API-Key-ID": key, "User-Agent": f"gnani-cookbooks/{__version__} ({cookbook_name()})"})
    except requests.RequestException as exc:
        return False, f"could not reach the Gnani API ({exc.__class__.__name__}). Check your internet connection."
    if r.status_code < 400:
        return True, "key accepted"
    code = ""
    try:
        err = r.json().get("error")
        code = (err.get("type") or err.get("code") or "") if isinstance(err, dict) else str(err or "")
    except Exception:
        pass
    if r.status_code == 401 or code in ("INVALID_API_KEY", "MISSING_API_KEY"):
        return False, (f"Gnani says this key is not valid ({r.status_code} {code}).".replace(" )", ")") +
                       " Copy it again from the API keys page and paste the whole key.")
    return True, f"key saved (the check returned {r.status_code} {code}; the real run will confirm it)".replace(" )", ")")


def load_json(path: str | Path):
    """Read a JSON file you edited. A typing mistake gives the file and line, not a traceback."""
    path = Path(path)
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise GnaniError(f"Error: {path.name} has a typing mistake at or just before line {exc.lineno} ({exc.msg}). "
                         "Look for a missing or extra comma, quote or bracket.") from None
    except UnicodeDecodeError:
        raise GnaniError(f"Error: {path.name} is not saved as UTF-8. Save it again with the encoding set to UTF-8.") from None


def save_key(key: str) -> Path:
    """Write GNANI_API_KEY into .env next to the script, keeping any other lines."""
    folder = Path(sys.argv[0]).resolve().parent
    env, example = folder / ".env", folder / ".env.example"
    lines = env.read_text(encoding="utf-8").splitlines() if env.is_file() else (
        example.read_text(encoding="utf-8").splitlines() if example.is_file() else [])
    out, done = [], False
    for line in lines:
        if line.strip().startswith("GNANI_API_KEY="):
            out.append(f"GNANI_API_KEY={key}")
            done = True
        else:
            out.append(line)
    if not done:
        out.append(f"GNANI_API_KEY={key}")
    env.write_text("\n".join(out) + "\n", encoding="utf-8")
    return env


def setup_key() -> str:
    """Walk a new developer through getting a key, check it, and save it to .env."""
    url = signup_url()
    if not sys.stdin.isatty():
        raise GnaniError(MISSING_KEY.format(url=url))
    print("\nThis step runs on Gnani's API, so it needs your own Gnani API key. It takes about two minutes:")
    print(f"  1. Open {url}")
    print("  2. Sign up (new accounts get free credits) and open the API keys page.")
    print("  3. Create a key and copy it.")
    try:
        import webbrowser
        webbrowser.open(url)
    except Exception:
        pass
    import getpass
    for _ in range(3):
        key = getpass.getpass("Paste your key here and press Enter (it stays hidden as you paste): ").strip()
        if not key:
            continue
        ok, message = check_key(key)
        if ok:
            path = save_key(key)
            os.environ["GNANI_API_KEY"] = key
            print(f"{message[0].upper() + message[1:]}. Saved to {path.name}. Never share this file or upload it to GitHub.\n")
            return key
        print(f"  Sorry, {message}")
    raise GnaniError(MISSING_KEY.format(url=url))


# --------------------------------------------------------------------------------------
# HTTP client
# --------------------------------------------------------------------------------------
class Gnani:
    """One object for every Gnani API call. Pass dry_run=True to spend nothing."""

    def __init__(self, dry_run: bool = False, api_key: str | None = None, usage: Usage | None = None,
                 min_interval: float = 1.05, max_retries: int = 5, timeout: float = 120.0):
        load_env(quiet=dry_run)
        self.dry_run = dry_run
        self.key = (api_key or os.environ.get("GNANI_API_KEY", "")).strip()
        if not dry_run and not self.key:
            self.key = setup_key()
        self.usage = usage or Usage()
        self.min_interval = min_interval   # the default plan allows 1 request a second
        self.max_retries = max_retries
        self.timeout = timeout
        self._last_call = 0.0
        self._pace_lock = threading.Lock()                 # web servers call from several threads
        self._session = None
        self._mock_jobs: dict[str, dict] = {}

    # ---- plumbing -------------------------------------------------------------------
    @property
    def session(self):
        if self._session is None:
            import requests
            self._session = requests.Session()
        return self._session

    def headers(self, json_body: bool = False) -> dict:
        h = {"X-API-Key-ID": self.key, "User-Agent": f"gnani-cookbooks/{__version__} ({cookbook_name()})"}
        if json_body:
            h["Content-Type"] = "application/json"
        return h

    def _pace(self) -> None:
        with self._pace_lock:
            wait = self._last_call + self.min_interval - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self._last_call = time.monotonic()

    def request(self, method: str, path: str, *, json_body=None, data=None, files=None,
                params=None, stream: bool = False, absolute: bool = False):
        """Send one request with pacing and retries on 429 and 5xx. Raises GnaniError."""
        import requests
        url = path if absolute else http_base() + path
        last_error = ""
        for attempt in range(self.max_retries + 1):
            self._pace()
            try:
                r = self.session.request(
                    method, url, headers=self.headers(json_body is not None), json=json_body,
                    data=data, files=files, params=params, timeout=self.timeout, stream=stream,
                )
            except (requests.ConnectionError, requests.Timeout) as exc:
                last_error = f"Error: could not reach the Gnani API ({exc.__class__.__name__}). Check your internet connection."
                if attempt < self.max_retries:
                    time.sleep(min(30, 2 ** attempt) + random.random())
                    continue
                raise GnaniError(last_error) from None
            if r.status_code in RETRY_STATUS and attempt < self.max_retries:
                retry_after = r.headers.get("Retry-After", "")
                delay = float(retry_after) if retry_after.replace(".", "", 1).isdigit() else min(30, 2 ** attempt)
                time.sleep(delay + random.random())
                continue
            if r.status_code >= 400:
                raise GnaniError(explain_error(r))
            return r
        raise GnaniError(last_error or "Error: the Gnani API kept failing. Try again in a minute.")

    # ---- Timbre: text-to-speech ---------------------------------------------------------
    def _tts_payload(self, text, voice, language, speed, container, sample_rate):
        text = (text or "").strip()
        if not text or not re.sub(r"<[^>]+>", "", text).strip():
            raise GnaniError("Error: there is no text to speak (empty text, or audio tags only).")
        if len(text) > TTS_MAX_CHARS:
            raise GnaniError(f"Error: text is {len(text)} characters; Timbre takes up to {TTS_MAX_CHARS} per request. Split it first.")
        if voice not in ALL_VOICES:
            raise GnaniError(f"Error: '{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(ALL_VOICES)}.")
        if speed not in TIMBRE_SPEEDS:
            raise GnaniError(f"Error: speed must be one of {', '.join(map(str, TIMBRE_SPEEDS))}.")
        if not script_matches(text, language):                # e.g. Tamil text sent with hi-IN
            fixed = _SCRIPT_LANG.get(main_script(text), language)
            print(f"  (text is in {fixed} script, not {language}; speaking it as {fixed})", file=sys.stderr)
            language = fixed
        audio_config = {"container": container, "sample_rate": sample_rate, "num_channels": 1, "sample_width": 2}
        if container in ("wav", "raw"):
            audio_config["encoding"] = "linear_pcm"
        if container == "mp3":
            audio_config["bitrate"] = "128k"
        return text, {"text": text, "voice": voice, "model": TIMBRE_MODEL, "language": language,
                      "speed": speed, "audio_config": audio_config}

    def tts(self, text: str, voice: str = "Shivani", language: str = "hi-IN", speed: float = 1.0,
            container: str = "wav", sample_rate: int = 24000) -> bytes:
        """Text -> audio bytes (one request, up to 2,048 characters)."""
        text, payload = self._tts_payload(text, voice, language, speed, container, sample_rate)
        self.usage.requests += 1
        self.usage.characters += len(text)
        if self.dry_run:
            return _silent_audio(estimate_speech_seconds(text, speed), container, sample_rate)
        return self.request("POST", "/api/v1/tts/inference", json_body=payload).content

    def tts_pcm(self, text: str, voice: str = "Shivani", language: str = "hi-IN", speed: float = 1.0,
                sample_rate: int = 24000) -> np.ndarray:
        """Text -> int16 mono samples at sample_rate."""
        for attempt in range(2):
            x, sr = read_wav_bytes(self.tts(text, voice, language, speed, "wav", sample_rate))
            x = x[:, 0] if x.ndim > 1 else x
            if self.dry_run or audio_looks_right(x, sr, text, speed):
                break
            print(f"  (audio for \"{text[:40]}...\" came back too short or silent; {'retrying' if attempt == 0 else 'keeping it'})",
                  file=sys.stderr)
        return resample(x, sr, sample_rate)

    def tts_stream(self, text: str, voice: str = "Shivani", language: str = "hi-IN", speed: float = 1.0,
                   sample_rate: int = 24000) -> Iterator[bytes]:
        """Streaming TTS over SSE. Yields raw 16-bit PCM chunks as they arrive."""
        text, payload = self._tts_payload(text, voice, language, speed, "raw", sample_rate)
        self.usage.requests += 1
        self.usage.characters += len(text)
        if self.dry_run:
            pcm = silence(estimate_speech_seconds(text, speed), sample_rate).tobytes()
            step = sample_rate  # one second per chunk
            for i in range(0, len(pcm), step):
                yield pcm[i:i + step]
            return
        r = self.request("POST", "/api/v1/tts/sse", json_body=payload, stream=True)
        event = ""
        for raw in r.iter_lines(decode_unicode=True):
            if raw is None:
                continue
            line = raw.strip()
            if line.startswith("event:"):
                event = line[6:].strip()
            elif line.startswith("data:"):
                try:
                    data = json.loads(line[5:].strip())
                except json.JSONDecodeError:
                    continue
                if event == "error" or data.get("type") == "error":
                    raise GnaniError(f"Error: Timbre streaming failed: {data.get('message', data)}")
                audio = data.get("audio") or ""
                if audio:
                    yield base64.b64decode(audio)
                if data.get("is_final") or event == "complete":
                    break

    # ---- Voice cloning -------------------------------------------------------------------
    def clone_embedding(self, audio_path: str | Path) -> dict:
        """Reference clip (5 to 30 s, clean, consented) -> speaker embedding dict."""
        path = Path(audio_path)
        if not path.is_file():
            raise GnaniError(f"Error: reference audio not found: {path}")
        self.usage.requests += 1
        if self.dry_run:
            return {"embedding": "dry-run", "shape": [1, 768], "dtype": "torch.bfloat16"}
        r = self.request("POST", "/api/v1/tts/voice-clone/embeddings",
                         files={"audio_file": (path.name, path.read_bytes(), _mime(path))})
        body = r.json()
        emb = (body.get("data") or {}).get("voice_clone_embedding") or (body.get("data") or {}).get("speaker_embedding")
        if not emb:
            raise GnaniError("Error: the voice clone response had no embedding. Try a cleaner 10 to 30 second clip.")
        return emb

    def tts_cloned(self, text: str, embedding: dict, sample_rate: int = 24000) -> np.ndarray:
        """Speak text in a cloned voice. Returns int16 mono samples."""
        text = text.strip()
        if not text:
            raise GnaniError("Error: there is no text to speak.")
        self.usage.requests += 1
        self.usage.characters += len(text)
        if self.dry_run:
            return silence(estimate_speech_seconds(text), sample_rate)
        payload = {"text": text, "model": VOICE_CLONE_MODEL, "speaker_embedding": embedding,
                   "audio_config": {"container": "wav", "encoding": "linear_pcm", "sample_rate": sample_rate,
                                    "num_channels": 1, "sample_width": 2}}
        x, sr = read_wav_bytes(self.request("POST", "/api/v1/tts/inference", json_body=payload).content)
        return resample(x[:, 0], sr, sample_rate)

    # ---- Prisma: speech-to-text REST ----------------------------------------------------
    def stt(self, audio: str | Path | bytes, *, filename: str = "audio.wav", language: str = "indic-auto",
            fmt: str = "transcribe", keyterms: Iterable[str] | None = None, topic: str | None = None,
            previous_text: str | None = None, speaker_names: Iterable[str] | None = None,
            mock_text: str | None = None) -> dict:
        """Transcribe one clip of up to 30 seconds. Returns the API's JSON."""
        if isinstance(audio, (str, Path)):
            path = Path(audio)
            if not path.is_file():
                raise GnaniError(f"Error: audio file not found: {path}")
            data, filename = path.read_bytes(), path.name
            seconds = audio_duration(path)
            if mock_text is None:
                mock_text = ref_text_for(path)
        else:
            data = audio
            try:
                x, sr = read_wav_bytes(data)
                seconds = len(x) / sr
            except Exception:
                seconds = 0.0
        if seconds > STT_REST_MAX_SECONDS + 0.05:
            raise GnaniError(f"Error: {filename} is {seconds:.1f} s long; REST takes up to 30 s. Split it, or use Batch.")
        self.usage.requests += 1
        self.usage.audio_seconds += seconds
        if self.dry_run:
            text = mock_text if mock_text is not None else ""
            return {"success": True, "request_id": "dry-run", "transcript": text, "model": PRISMA_MODEL,
                    "detected_language_code": script_language(text) if text else None, "dry_run": True}
        form = {"model": PRISMA_MODEL, "language_code": language, "format": fmt}
        if keyterms:
            form["keyterms"] = json.dumps(list(keyterms)[:200], ensure_ascii=False)
        if topic:
            form["topic"] = topic[:1600]
        if previous_text:
            form["previous_text"] = previous_text[-600:]
        if speaker_names:
            form["speaker_names"] = json.dumps(list(speaker_names)[:4], ensure_ascii=False)
        r = self.request("POST", "/stt/v3", data=form,
                         files={"audio_file": (filename, data, _mime(Path(filename)))})
        result = r.json()
        detected = result.get("detected_language_code")
        wanted = [c.strip() for c in language.split(",")] if language not in ("indic-auto", "auto") else []
        if detected and wanted and detected not in wanted and not (detected == "hi-IN" and "mr-IN" in wanted):
            print(f"  (Prisma heard {detected}, which is not in {language}; check the language setting)", file=sys.stderr)
        if seconds > 2 and not (result.get("transcript") or "").strip() and isinstance(audio, (str, Path)):
            print(f"  ({filename}: no words were heard; check the recording has speech)", file=sys.stderr)
        return result

    # ---- Prisma: Batch ----------------------------------------------------------------
    @staticmethod
    def batch_config(language: str = "indic-auto", fmt: str = "transcribe", diarize: bool = True,
                     num_speakers: int = 2, multi_channel: bool = False, denoise: bool = False,
                     keyterms: Iterable[str] | None = None, topic: str | None = None,
                     speaker_names: Iterable[str] | None = None) -> dict:
        cfg = {"model": PRISMA_MODEL, "language_code": language, "mode": "transcribe", "format": fmt,
               "with_diarization": diarize, "num_speakers": num_speakers,
               "is_multi_channel": multi_channel, "with_denoise": denoise}
        if speaker_names:
            cfg["speaker_names"] = list(speaker_names)[:4]      # cannot be combined with keyterms/topic
        else:
            if keyterms:
                cfg["keyterms"] = list(keyterms)[:200]
            if topic and len(topic) >= 30:
                cfg["topic"] = topic[:1600]
        return cfg

    def batch_submit(self, files: list[Path] | None = None, urls: list[str] | None = None,
                     config: dict | None = None, callback_url: str | None = None, start: bool = True) -> str:
        """Create a Batch job from local files (up to 10 MB each) or public HTTPS / cloud URLs."""
        config = config or self.batch_config()
        files = [Path(f) for f in (files or [])]
        for f in files:
            if not f.is_file():
                raise GnaniError(f"Error: audio file not found: {f}")
            if f.stat().st_size > 10 * 1024 * 1024:
                raise GnaniError(f"Error: {f.name} is over 10 MB. Make a smaller copy with this command, "
                                 "use the copy, and move the big file out of the folder: "
                                 f'ffmpeg -i "{f}" -vn -ar 16000 -b:a 32k "{f.with_name(f.stem + "_small.mp3")}". '
                                 "Over 40 minutes, write 16k instead of 32k; over 80 minutes, split the recording first.")
        if not files and not urls:
            raise GnaniError("Error: no audio to transcribe. Give a folder of audio files or a list of URLs.")
        self.usage.requests += 2 if start else 1
        self.usage.audio_seconds += sum(audio_duration(f) for f in files)
        if self.dry_run:
            job_id = "dryrun-" + file_hash([str(f) for f in files], urls, config)
            self._mock_jobs[job_id] = {"files": files, "urls": urls or [], "config": config}
            return job_id
        if files:
            multipart = [("files", (f.name, f.read_bytes(), _mime(f))) for f in files]
            form = {"config": json.dumps(config, ensure_ascii=False)}
            if callback_url:
                form["callback_url"] = callback_url
            body = self.request("POST", "/stt/v3/batch/jobs", data=form, files=multipart).json()
        else:
            payload = {"config": config, "source": {"type": "cloud_storage", "auth": {"mode": "public"}, "paths": urls}}
            if callback_url:
                payload["callback_url"] = callback_url
            body = self.request("POST", "/stt/v3/batch/jobs", json_body=payload).json()
        job_id = body.get("job_id")
        if not job_id:
            raise GnaniError(f"Error: Batch did not return a job id: {str(body)[:200]}")
        if start:
            self.batch_start(job_id)
        return job_id

    def batch_start(self, job_id: str) -> dict:
        if self.dry_run or job_id.startswith("dryrun-"):
            return {"job_id": job_id, "status": "STARTING"}
        return self.request("POST", f"/stt/v3/batch/jobs/{job_id}/start").json()

    def batch_status(self, job_id: str) -> dict:
        if self.dry_run or job_id.startswith("dryrun-"):
            n = len(self._mock_jobs.get(job_id, {}).get("files", []))
            return {"job_id": job_id, "status": "COMPLETED", "progress": {"total_files": n, "completed_files": n, "failed_files": 0}}
        return self.request("GET", f"/stt/v3/batch/jobs/{job_id}").json()

    def batch_wait(self, job_id: str, poll_s: float = 15.0, timeout_s: float = 6 * 3600,
                   on_progress: Callable[[dict], None] | None = None) -> dict:
        """Poll until the job reaches a terminal status. Safe to call again after a crash."""
        deadline = time.monotonic() + timeout_s
        while True:
            status = self.batch_status(job_id)
            if on_progress:
                on_progress(status)
            if status.get("status") in BATCH_TERMINAL:
                return status
            if time.monotonic() > deadline:
                raise GnaniError(f"Error: job {job_id} is still running after {timeout_s/60:.0f} minutes. Run the same command again later to resume.")
            time.sleep(max(10.0, poll_s))

    def batch_results(self, job_id: str) -> tuple[list[dict], list[dict]]:
        """Return (transcripts, failed_files). Each transcript has segments and full_transcript."""
        if self.dry_run or job_id.startswith("dryrun-"):
            return self._mock_batch_results(job_id), []
        done, failed = [], []
        for wanted in ("COMPLETED", "FAILED", "SKIPPED"):
            cursor = None
            while True:
                params = {"limit": 100, "status": wanted}
                if cursor:
                    params["cursor"] = cursor
                page = self.request("GET", f"/stt/v3/batch/jobs/{job_id}/files", params=params).json()
                for item in page.get("data", []):
                    if item.get("status") == "COMPLETED" and item.get("transcript_url"):
                        # transcript_url is pre-signed (valid 1 hour); no API key is sent with it
                        import requests
                        r = requests.get(item["transcript_url"], timeout=self.timeout)
                        if r.status_code >= 400:
                            raise GnaniError("Error: a transcript link expired. Run the same command again to fetch fresh links.")
                        t = r.json()
                        t.setdefault("original_path", item.get("original_path"))
                        done.append(t)
                    elif item.get("status") != "COMPLETED":
                        failed.append(item)
                pag = page.get("pagination") or {}
                if not pag.get("has_more"):
                    break
                cursor = pag.get("next_cursor")
        return done, failed

    def _mock_batch_results(self, job_id: str) -> list[dict]:
        job = self._mock_jobs.get(job_id, {"files": [], "config": {}})
        out = []
        for f in job["files"]:
            ref = ref_text_for(f) or ""
            seconds = audio_duration(f) or 10.0
            lines = parse_speaker_lines(ref) or [("", "")]
            names = []
            for spk, _ in lines:
                if spk not in names:
                    names.append(spk)
            total_chars = sum(len(t) for _, t in lines) or 1
            t0, segments = 0.0, []
            for spk, text in lines:
                dur = seconds * len(text) / total_chars
                segments.append({"segment_id": len(segments), "start_time": round(t0, 2), "end_time": round(t0 + dur, 2),
                                 "text": text, "speaker_id": names.index(spk) + 1, "confidence": None,
                                 "language_detected": None, "sentiment": None, "emotion": None})
                t0 += dur
            # Like the real service: speakers are numbered from 1, and silence comes back as an empty -1 segment.
            segments.append({"segment_id": len(segments), "start_time": round(t0, 2), "end_time": round(seconds, 2),
                             "text": "", "speaker_id": -1, "confidence": None,
                             "language_detected": None, "sentiment": None, "emotion": None})
            full = " ".join(t for _, t in lines)
            out.append({"file_id": file_hash(str(f)), "job_id": job_id, "original_path": f.name,
                        "language_code": script_language(full), "duration_seconds": seconds,
                        "model": PRISMA_MODEL, "mode": "transcribe", "segments": segments,
                        "full_transcript": full, "dry_run": True, "speaker_labels": names})
        return out


def _mime(path: Path) -> str:
    return {".wav": "audio/wav", ".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".flac": "audio/flac",
            ".m4a": "audio/mp4", ".aac": "audio/aac", ".zip": "application/zip"}.get(path.suffix.lower(), "application/octet-stream")


def key_hint(answer: str, service: str = "this service") -> str:
    """What to do about a 401 or 403. Only SCOPE_NOT_ALLOWED means a good key without access."""
    if "scope" in answer.lower():
        return f"Your key works but has no access to {service}. Ask Gnani to turn it on at https://app.gnani.ai."
    return "The key is wrong or no longer active. Copy a fresh GNANI_API_KEY from https://app.gnani.ai into .env."


def explain_error(r) -> str:
    """Turn an API error response into one plain sentence."""
    code, message = "", ""
    try:
        body = r.json()
        err = body.get("error")
        detail = body.get("detail")
        if isinstance(detail, dict):              # the gateway's shape, for 401, 403 and 429
            code, message = detail.get("error_code") or "", detail.get("message", "")
        elif isinstance(err, dict):
            code, message = err.get("type") or err.get("code") or "", err.get("message", "")
        else:
            code, message = str(err or ""), body.get("message") or body.get("detail") or ""
    except Exception:
        message = (r.text or "")[:200]
    hints = {
        401: key_hint(""),
        403: key_hint(f"{code} {message}"),
        422: "The request was missing a required value.",
        429: "Too many requests at once. Wait a minute and run the same command again.",
    }
    hint = hints.get(r.status_code, "")
    if code in ("MISSING_API_KEY", "INVALID_API_KEY"):
        hint = hints[401]
    parts = [f"Error: the Gnani API returned {r.status_code}"]
    if code:
        parts[0] += f" ({code})"
    parts += [p.rstrip(".") for p in (str(message).strip(), hint) if p]
    return ". ".join(parts) + "."


# --------------------------------------------------------------------------------------
# Realtime WebSockets (Prisma streaming STT, Timbre realtime TTS)
# --------------------------------------------------------------------------------------
def explain_refusal(exc: Exception, service: str) -> str:
    """One plain sentence for a realtime connection that would not open."""
    response = getattr(exc, "response", None)
    status = getattr(response, "status_code", None) or getattr(exc, "status_code", None)
    if status in (401, 403):
        body = bytes(getattr(response, "body", None) or b"").decode("utf-8", "replace")
        return f"Error: {service} refused the realtime connection ({status}). {key_hint(body, service)}"
    if status == 429:
        return f"Error: {service} is busy (429). Wait a minute and run the same command again."
    return f"Error: could not open the {service} realtime connection ({exc.__class__.__name__}: {exc})."


async def _ws_connect(url: str, headers: dict):
    import websockets
    kwargs = {"max_size": None, "ping_interval": 20}
    if url.startswith("wss://"):
        try:                                            # use certifi's certificates, so a fresh Mac Python works
            import ssl
            import certifi
            kwargs["ssl"] = ssl.create_default_context(cafile=certifi.where())
        except ImportError:
            pass
    try:
        return await websockets.connect(url, additional_headers=headers, **kwargs)
    except TypeError:                                   # websockets < 13
        return await websockets.connect(url, extra_headers=headers, **kwargs)


# Starting points from docs.gnani.ai (Realtime streaming > VAD presets)
VAD_PRESETS = {
    "web-mic": {"x-vad-threshold": "0.5", "x-min-silence-ms": "700"},
    "telephony": {"x-vad-threshold": "0.7", "x-min-speech-ms": "200", "x-min-silence-ms": "500"},
    "short-command": {"x-min-silence-ms": "300", "x-min-speech-ms": "100", "x-min-segment-ms": "100"},
    "monologue": {"x-min-silence-ms": "800", "x-max-speech-s": "30"},
}


SPEECH_RMS = 500          # loudness (16-bit RMS, about -36 dBFS) that counts as someone speaking
SPEECH_START_S = 0.12     # this long above it starts speech; 0.6 s below it ends it


class PrismaRealtime:
    """Realtime speech-to-text over WebSocket.

        async with PrismaRealtime(client, sample_rate=16000, vad="telephony") as rt:
            asyncio.create_task(rt.stream_pcm(samples))
            async for event in rt.events():
                if event["type"] == "transcript": print(event["text"])

    In a dry run nothing is sent. Speech regions are found locally and each one is
    answered with the next sentence of `mock_text`, so the rest of the program runs as usual.

    For barge-in, speed matters: this class also watches the loudness of the audio it sends and
    puts a {"type": "speech_start"} event in the stream the moment someone starts talking,
    about 0.1 s before Prisma's own speech_start. Only the first of the two is passed on.
    """

    def __init__(self, client: Gnani, *, sample_rate: int = 16000, language: str = "indic-auto",
                 fmt: str = "transcribe", keyterms: Iterable[str] | None = None, vad: str | dict | None = None,
                 idle_timeout_s: int = 60, mock_text: str | None = None, label: str = ""):
        if sample_rate not in STT_STREAM_RATES:
            raise GnaniError(f"Error: realtime audio must be {', '.join(map(str, STT_STREAM_RATES))} Hz.")
        self.client, self.sample_rate, self.label = client, sample_rate, label
        if "," in language:      # realtime takes exactly one locale (REST and Batch accept a list)
            language = language.split(",")[0].strip()
        self.headers = {"x-api-key-id": client.key, "model": PRISMA_MODEL, "language_code": language,
                        "format": fmt, "x-sample-rate": str(sample_rate), "x-idle-timeout-sec": str(idle_timeout_s)}
        if keyterms:
            self.headers["keyterms"] = json.dumps(list(keyterms)[:200])     # ASCII-escaped JSON array
        preset = VAD_PRESETS.get(vad, {}) if isinstance(vad, str) else (vad or {})
        self.headers.update({k: str(v) for k, v in preset.items()})
        # dry run: one line of mock_text per utterance, or one sentence per utterance
        if mock_text and "\n" in mock_text.strip():
            self.mock_sentences = [l.strip() for l in mock_text.splitlines() if l.strip()]
        else:
            self.mock_sentences = split_sentences(mock_text or "") if mock_text else []
        self._ws = None
        self._queue: asyncio.Queue = asyncio.Queue()
        self._sent_samples = 0
        self._closed = False
        self._loud_s = self._quiet_s = 0.0
        self._in_speech = False

    async def __aenter__(self):
        if self.client.dry_run:
            await self._queue.put({"type": "connected", "dry_run": True})
            return self
        try:
            self._ws = await _ws_connect(ws_base() + "/stt/v3/stream", self.headers)
        except Exception as exc:
            raise GnaniError(explain_refusal(exc, "Prisma")) from None
        self._reader = asyncio.create_task(self._read())
        return self

    async def __aexit__(self, *exc):
        await self.close()

    async def _read(self):
        try:
            async for msg in self._ws:
                if isinstance(msg, (bytes, bytearray)):
                    continue
                try:
                    event = json.loads(msg)
                except json.JSONDecodeError:
                    continue
                event["label"] = self.label
                if event.get("type") == "speech_start":
                    if self._in_speech:
                        continue              # already announced from loudness, ~0.1 s sooner
                    self._in_speech = True
                await self._queue.put(event)
        except Exception as exc:
            await self._queue.put({"type": "error", "message": f"connection closed: {exc}", "label": self.label})
        finally:
            await self._queue.put({"type": "closed", "label": self.label})

    async def send_frames(self, pcm: bytes) -> None:
        """Send raw 16-bit PCM in 1,024-byte frames (pads the last one with silence)."""
        for i in range(0, len(pcm), STT_STREAM_FRAME_BYTES):
            frame = pcm[i:i + STT_STREAM_FRAME_BYTES]
            if len(frame) < STT_STREAM_FRAME_BYTES:
                frame += b"\x00" * (STT_STREAM_FRAME_BYTES - len(frame))
            if self._ws is not None:
                try:
                    await self._ws.send(frame)
                except Exception as exc:
                    if exc.__class__.__name__.startswith("ConnectionClosed"):
                        reason = getattr(getattr(exc, "rcvd", None), "reason", "") or str(exc)
                        raise GnaniError(f"Error: Prisma closed the realtime connection ({reason}).") from None
                    raise
                await self._watch(frame)

    async def _watch(self, frame: bytes) -> None:
        """Emit speech_start as soon as the audio gets loud, without waiting for a transcript."""
        s = np.frombuffer(frame, dtype=np.int16).astype(np.float32)
        seconds = len(s) / self.sample_rate
        if s.size and float(np.sqrt(np.mean(s * s))) > SPEECH_RMS:
            self._loud_s, self._quiet_s = self._loud_s + seconds, 0.0
        else:
            self._loud_s, self._quiet_s = 0.0, self._quiet_s + seconds
        if not self._in_speech and self._loud_s >= SPEECH_START_S:
            self._in_speech = True
            await self._queue.put({"type": "speech_start", "label": self.label, "source": "loudness"})
        elif self._in_speech and self._quiet_s >= 0.6:
            self._in_speech = False

    async def stream_pcm(self, samples: np.ndarray, realtime: bool = True, tail_silence_s: float = 1.0,
                         close_when_done: bool = True) -> None:
        """Stream int16 samples at real-time pace (required for good VAD), then commit."""
        samples = np.concatenate([samples.astype(np.int16), silence(tail_silence_s, self.sample_rate)])
        frame_samples = STT_STREAM_FRAME_BYTES // 2
        frame_s = frame_samples / self.sample_rate
        mock_regions = speech_regions(samples, self.sample_rate) if self.client.dry_run else []
        self.client.usage.audio_seconds += len(samples) / self.sample_rate
        self.client.usage.requests += 1
        start = time.monotonic()
        emitted = 0
        for n, i in enumerate(range(0, len(samples), frame_samples)):
            frame = samples[i:i + frame_samples].tobytes()
            await self.send_frames(frame)
            self._sent_samples = i + frame_samples
            if self.client.dry_run:
                emitted = await self._mock_emit(mock_regions, emitted, final=False)
            if realtime:
                delay = start + (n + 1) * frame_s - time.monotonic()
                if delay > 0:
                    await asyncio.sleep(delay)
            elif n % 50 == 0:
                await asyncio.sleep(0)
        await self.commit()
        if self.client.dry_run:
            await self._mock_emit(mock_regions, emitted, final=True)
            if close_when_done:
                await self._queue.put({"type": "closed", "label": self.label})
        elif close_when_done:
            await asyncio.sleep(2.0)                    # give the last transcript time to arrive
            await self.close()

    async def _mock_emit(self, regions, emitted, final):
        """Dry run: speech_start when a region begins, transcript 0.5 s after it ends."""
        now = self._sent_samples / self.sample_rate
        started = getattr(self, "_mock_started", 0)
        while started < len(regions) and (final or now >= regions[started][0]):
            await self._queue.put({"type": "speech_start", "label": self.label, "at_s": regions[started][0]})
            started += 1
        self._mock_started = started
        while emitted < len(regions) and (final or now >= regions[emitted][1] + 0.5):
            start_s, end_s = regions[emitted]
            if emitted < len(self.mock_sentences):
                text = self.mock_sentences[emitted]
                if emitted == len(regions) - 1 and len(self.mock_sentences) > len(regions):
                    text = " ".join(self.mock_sentences[emitted:])
            else:
                text = ""
            if text:
                await self._queue.put({"type": "transcript", "text": text, "is_final": True, "label": self.label,
                                       "audio_duration_ms": int((end_s - start_s) * 1000), "latency": 0,
                                       "detected_language_code": script_language(text), "at_s": end_s,
                                       "segment_index": emitted + 1})
            emitted += 1
        return emitted

    async def commit(self) -> None:
        if self._ws is not None:
            await self._ws.send(json.dumps({"type": "commit"}))

    async def update_settings(self, **settings) -> None:
        """Change language_code, format or keyterms (via bias={'list': [...]}) from the next utterance."""
        if self._ws is not None:
            await self._ws.send(json.dumps({"type": "update_settings", **settings}, ensure_ascii=False))

    async def events(self):
        while True:
            event = await self._queue.get()
            if event.get("type") == "closed":
                return
            if event.get("type") == "error" and not self.client.dry_run:
                print(f"[prisma{':' + self.label if self.label else ''}] {event.get('message')}", file=sys.stderr)
            yield event

    async def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._ws is not None:
            try:
                await self._ws.close()
            except Exception:
                pass


class TimbreRealtime:
    """Realtime text-to-speech over one WebSocket. Send one request at a time.

        async with TimbreRealtime(client, voice="Shivani", language="hi-IN") as tts:
            async for pcm in tts.speak("Namaste"):
                play(pcm)
    """

    def __init__(self, client: Gnani, *, voice: str = "Shivani", language: str = "hi-IN",
                 speed: float = 1.0, sample_rate: int = 24000):
        self.client, self.voice, self.language, self.speed, self.sample_rate = client, voice, language, speed, sample_rate
        self._ws = None
        self._lock = asyncio.Lock()

    async def _connect(self):
        try:
            self._ws = await _ws_connect(ws_base() + "/api/v1/tts", {"X-API-Key-ID": self.client.key})
        except Exception as exc:
            raise GnaniError(explain_refusal(exc, "Timbre")) from None
        self._dirty = False

    async def __aenter__(self):
        self._dirty = False
        if not self.client.dry_run:
            await self._connect()
        return self

    async def __aexit__(self, *exc):
        if self._ws is not None:
            await self._ws.close()

    async def speak(self, text: str):
        """Yield raw 16-bit PCM chunks for text. Stop iterating early to cut speech off; the
        connection is then replaced, so leftover audio from the cut reply never leaks into the next one."""
        text, payload = self.client._tts_payload(text, self.voice, self.language, self.speed, "raw", self.sample_rate)
        self.client.usage.requests += 1
        self.client.usage.characters += len(text)
        if self.client.dry_run:
            pcm = silence(estimate_speech_seconds(text, self.speed), self.sample_rate).tobytes()
            step = self.sample_rate // 5 * 2
            for i in range(0, len(pcm), step):
                await asyncio.sleep(0)
                yield pcm[i:i + step]
            return
        async with self._lock:
            if self._dirty:
                try:
                    await self._ws.close()
                except Exception:
                    pass
                await self._connect()
            finished = final_seen = False
            try:
                await self._ws.send(json.dumps(payload, ensure_ascii=False))
                while True:
                    # Each reply ends with two messages: the last chunk marked is_final, then a separate
                    # 'complete' with no data. Read through to that one, or it would end the next reply.
                    try:
                        raw = await (asyncio.wait_for(self._ws.recv(), 1.0) if final_seen else self._ws.recv())
                    except asyncio.TimeoutError:
                        finished = True                     # no closing message came; the reply is done
                        return
                    msg = json.loads(raw)
                    kind = msg.get("type")
                    if kind == "error":
                        raise GnaniError(f"Error: Timbre realtime: {msg.get('message')}")
                    data = msg.get("data") or {}
                    if data.get("audio"):
                        yield base64.b64decode(data["audio"])
                    if data.get("is_final"):
                        final_seen = True
                    elif kind == "complete":
                        finished = True
                        return
            finally:
                if not finished:
                    self._dirty = True


# --------------------------------------------------------------------------------------
# LLM: Gnani Evon v3.5 by default, any OpenAI-compatible provider via .env
# --------------------------------------------------------------------------------------
def is_gnani_url(url: str) -> bool:
    """True for Gnani's own addresses (and GNANI_API_BASE, if you set one)."""
    host = urlsplit(url).hostname or ""
    return host == urlsplit(http_base()).hostname or any(
        host == d or host.endswith("." + d) for d in ("vachana.ai", "gnani.ai"))


def llm_api_key(base_url: str) -> str:
    """LLM_API_KEY if set. Otherwise your Gnani key, but only for a Gnani address, so it never goes to another provider."""
    key = os.environ.get("LLM_API_KEY", "").strip()
    if key:
        return key
    if is_gnani_url(base_url):
        return os.environ.get("GNANI_API_KEY", "").strip()
    host = urlsplit(base_url).hostname or base_url
    if host in ("localhost", "127.0.0.1", "::1"):
        return "not-needed"  # a local server such as Ollama takes no key
    raise GnaniError(f"Error: set LLM_API_KEY in your .env file to your key for {host}. "
                     "Your Gnani key is only ever sent to Gnani.")


class LLM:
    """Chat with Gnani Evon v3.5, or any OpenAI-compatible model set in .env:

        LLM_BASE_URL=https://api.vachana.ai/v1   (default)
        LLM_API_KEY=                               (Evon uses GNANI_API_KEY; other providers need their own key)
        LLM_MODEL=evon-v3.5                        (default)

    In a dry run, `mock` (a function of the messages) supplies the reply.
    """

    def __init__(self, dry_run: bool = False, usage: Usage | None = None,
                 mock: Callable[[list[dict]], str] | None = None):
        load_env(quiet=dry_run)
        self.dry_run = dry_run
        self.usage = usage or Usage()
        self.mock = mock or (lambda messages: "This is a dry-run reply.")
        self.base_url = os.environ.get("LLM_BASE_URL", http_base() + "/v1")
        self.model = os.environ.get("LLM_MODEL", EVON_MODEL)
        self.key = "" if dry_run else llm_api_key(self.base_url)
        self._client = None
        if not dry_run and not self.key:
            self.key = setup_key()

    @property
    def client(self):
        if self._client is None:
            from openai import OpenAI
            self._client = OpenAI(base_url=self.base_url, api_key=self.key, max_retries=4, timeout=60,
                                  default_headers={"X-API-Key-ID": self.key} if is_gnani_url(self.base_url) else None)
        return self._client

    def _extra(self) -> dict:
        # Evon thinks by default; for voice we want the answer straight away.
        return {"reasoning_effort": "none"} if self.model.startswith("evon") else {}

    def chat(self, messages: list[dict], *, json_mode: bool = False, max_tokens: int = 800,
             temperature: float = 0.3) -> str:
        self.usage.llm_calls += 1
        if self.dry_run:
            return self.mock(messages)
        kwargs = dict(model=self.model, messages=messages, max_tokens=max_tokens, temperature=temperature, **self._extra())
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        try:
            resp = self.client.chat.completions.create(**kwargs)
        except Exception as exc:
            raise GnaniError(explain_llm_error(exc)) from None
        return (resp.choices[0].message.content or "").strip()

    def chat_json(self, messages: list[dict], **kw) -> dict:
        text = self.chat(messages, json_mode=True, **kw)
        return parse_json_reply(text)

    def stream(self, messages: list[dict], *, max_tokens: int = 300, temperature: float = 0.4) -> Iterator[str]:
        """Yield text pieces as the model writes them."""
        self.usage.llm_calls += 1
        if self.dry_run:
            for word in self.mock(messages).split(" "):
                yield word + " "
            return
        try:
            stream = self.client.chat.completions.create(model=self.model, messages=messages, max_tokens=max_tokens,
                                                         temperature=temperature, stream=True, **self._extra())
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as exc:
            raise GnaniError(explain_llm_error(exc)) from None


def explain_llm_error(exc: Exception) -> str:
    """One plain sentence for a failed call to Evon (or the model in LLM_BASE_URL)."""
    status = getattr(exc, "status_code", None)
    if status in (401, 403) and not os.environ.get("LLM_API_KEY", "").strip():     # the Gnani key was used
        return f"Error: Evon returned {status}. {key_hint(str(exc), 'Evon')}"
    return (f"Error: the LLM call failed ({exc.__class__.__name__}: {str(exc)[:200]}). "
            "Check LLM_BASE_URL, LLM_API_KEY and LLM_MODEL.")


def parse_json_reply(text: str) -> dict:
    """Parse a JSON object from a model reply, tolerating code fences or extra words."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n?|```$", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except json.JSONDecodeError:
                pass
    raise GnaniError("Error: the LLM did not return valid JSON. Run again, or try a different LLM_MODEL.")


# --------------------------------------------------------------------------------------
# Small conveniences used by several cookbooks
# --------------------------------------------------------------------------------------
def player():
    """Return a function play(samples, sample_rate, blocking=True) using sounddevice, or None."""
    try:
        import sounddevice as sd  # noqa: F401
    except Exception:
        return None

    def play(samples: np.ndarray, sample_rate: int, blocking: bool = True):
        import sounddevice as sd
        sd.play(samples, sample_rate, blocking=blocking)
    return play


def record_until_silence(sample_rate: int = 16000, max_s: float = 15.0, silence_s: float = 1.2,
                         threshold_db: float = -42.0) -> np.ndarray:
    """Record from the microphone until the speaker pauses (needs sounddevice)."""
    try:
        import sounddevice as sd
    except Exception:
        raise GnaniError("Error: microphone input needs the sounddevice package. Run: pip install sounddevice") from None
    block = int(sample_rate * 0.1)
    chunks, quiet, heard = [], 0.0, False
    with sd.InputStream(samplerate=sample_rate, channels=1, dtype="int16", blocksize=block) as stream:
        while sum(len(c) for c in chunks) < max_s * sample_rate:
            data, _ = stream.read(block)
            chunk = data[:, 0].copy()
            chunks.append(chunk)
            level = frame_energy_db(chunk, sample_rate, 0.1)[0]
            if level > threshold_db:
                heard, quiet = True, 0.0
            elif heard:
                quiet += 0.1
                if quiet >= silence_s:
                    break
    return np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.int16)


def print_usage(usage: Usage, dry_run: bool) -> None:
    print(usage.summary(dry_run))
    if dry_run:
        print("This was a preview: nothing was sent to Gnani and the audio is silent or simulated.")
        if not os.environ.get("GNANI_API_KEY"):
            print(f"Get your free Gnani API key at {signup_url()} , then run the same command without --dry-run.")
        else:
            print("Your key is set. Run the same command without --dry-run to get the real result.")
