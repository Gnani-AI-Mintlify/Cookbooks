"""Edit a podcast from its transcript: delete words or lines in the text, and get the audio back without them.

Uses Prisma (speech-to-text) to write the transcript and to check every cut.

Make the practice recording again (Timbre 3 voices; it comes with this cookbook):
    python3 edit_podcast.py make-sample --out out/sample_podcast.wav
Write the transcript:
    python3 edit_podcast.py transcribe --audio sample_podcast.wav --out out
Delete what you don't want in out/transcript.txt, save it, then cut the audio:
    python3 edit_podcast.py cut --audio sample_podcast.wav --out out
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import time
import unicodedata
import wave
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent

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


# --- keep-edits:start ---
def save_text(path: Path, text: str, newline: str | None = None, encoding: str = "utf-8") -> None:
    """Write a file that people may edit by hand. If someone changed it since this program wrote it, their version is
    first kept under a new name. .written.json, in the same folder, remembers a fingerprint of what was written."""
    import datetime
    import hashlib

    record = path.parent / ".written.json"
    written = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    old = path.read_bytes() if path.exists() else b""
    same = old.replace(b"\r\n", b"\n") == text.encode(encoding).replace(b"\r\n", b"\n")
    if old and not same and hashlib.sha256(old).hexdigest() != written.get(path.name):
        stamp, n = f"{datetime.datetime.now():%Y%m%d-%H%M%S}", 1
        kept = path.with_name(f"{path.stem}_{stamp}{path.suffix}")
        while kept.exists():
            n += 1
            kept = path.with_name(f"{path.stem}_{stamp}_{n}{path.suffix}")
        kept.write_bytes(old)
        print(f"Note: {path.name} was edited after the last run, so that version is kept as {kept.name}.")
    path.write_text(text, encoding=encoding, newline=newline)
    written[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    record.write_text(json.dumps(written, indent=2) + "\n", encoding="utf-8")
# --- keep-edits:end ---


# ---------------------------------------------------------------------------
# Reading the recording, and finding the pauses in it
# ---------------------------------------------------------------------------

HOP_S = 0.005  # loudness is measured every 5 ms
MAX_CLIP_S = 28  # one Prisma request takes up to 30 s
PAD_S = 0.08  # soft starts and endings of words are quieter than the threshold, so keep a little around each line
FADE_S = 0.008  # each side of a join fades for 8 ms, so it doesn't click


def read_recording(path: Path) -> tuple[np.ndarray, int]:
    """The samples as (frames, channels), and the sample rate. The file is only ever read."""
    if path.suffix.lower() != ".wav":
        raise ValueError(f"{path.name} is not a .wav file. Convert it first: ffmpeg -i {path.name} -c:a pcm_s16le {path.stem}.wav")
    try:
        with wave.open(str(path)) as w:
            if w.getsampwidth() != 2:
                raise ValueError(f"{path.name} is {8 * w.getsampwidth()}-bit. Convert it to 16-bit: "
                                 f"ffmpeg -i {path.name} -c:a pcm_s16le {path.stem}_16bit.wav")
            rate, channels, data = w.getframerate(), w.getnchannels(), w.readframes(w.getnframes())
    except (wave.Error, EOFError):
        raise ValueError(f"{path.name} could not be read. Convert it to a 16-bit WAV: "
                         f"ffmpeg -i {path.name} -c:a pcm_s16le {path.stem}_16bit.wav") from None
    samples = np.frombuffer(data, dtype="<i2")
    return samples[:len(samples) - len(samples) % channels].reshape(-1, channels), rate


def loudness(samples: np.ndarray, rate: int) -> np.ndarray:
    """Loudness in dB (0 is the loudest possible) for every 5 ms, over all channels."""
    hop = round(rate * HOP_S)
    frames = len(samples) // hop
    level = np.empty(frames)
    for i in range(0, frames, 20000):  # a piece at a time, so a long recording doesn't fill the memory
        block = samples[i * hop:min(frames, i + 20000) * hop].astype(np.float64) / 32768
        level[i:i + 20000] = (block ** 2).reshape(-1, hop * samples.shape[1]).mean(axis=1)
    return 10 * np.log10(level + 1e-8)


def smooth(db: np.ndarray, frames: int) -> np.ndarray:
    return np.convolve(np.pad(db, frames // 2, mode="edge"), np.ones(frames) / frames, mode="valid")[:len(db)]


def find_lines(samples: np.ndarray, rate: int, pause_s: float) -> list[dict]:
    """Split the recording at its pauses. Each line has its start and end, and the points halfway into the pauses around it."""
    hop = round(rate * HOP_S)
    if len(samples) < rate:
        raise ValueError("The recording is empty or shorter than 1 second.")
    db = smooth(loudness(samples, rate), 5)
    quiet, loud = np.percentile(db, 5), np.percentile(db, 95)
    if loud < -55 or loud - quiet < 12:  # nothing stands out: silence, or music and noise all the way through
        raise ValueError("No pauses found: the recording is silent, or has music or steady noise all the way through. "
                         "Use the recording from before music was added.")
    speaking = db > quiet + 0.35 * (loud - quiet)
    edges = np.flatnonzero(np.diff(np.concatenate(([0], speaking.astype(np.int8), [0]))))
    spans: list[list[int]] = []
    for start, end in zip(edges[0::2], edges[1::2]):
        if spans and (start - spans[-1][1]) * HOP_S < pause_s:
            spans[-1][1] = int(end)
        else:
            spans.append([int(start), int(end)])
    spans = [s for s in spans if (s[1] - s[0]) * HOP_S >= 0.08]  # shorter than any word: a click
    pieces = []
    for start, end in spans:  # someone who talks for 28 s without a pause: split at the quietest moment
        while (end - start) * HOP_S > MAX_CLIP_S - 1:
            low, high = start + int(15 / HOP_S), start + int((MAX_CLIP_S - 1) / HOP_S)
            split = low + int(np.argmin(db[low:high]))
            pieces.append((start, split))
            start = split
        pieces.append((start, end))
    lines, pad = [], round(PAD_S * rate)
    for n, (start, end) in enumerate(pieces):
        before = 0 if n == 0 else (pieces[n - 1][1] + start) * hop // 2
        after = len(samples) if n == len(pieces) - 1 else (end + pieces[n + 1][0]) * hop // 2
        lines.append({"line": n + 1, "start": max(before, start * hop - pad), "end": min(after, end * hop + pad),
                      "from": before, "to": after})  # from/to: what goes when the whole line is cut
    return lines


def short(path: Path) -> Path:
    """The path as seen from the folder you are in, so messages stay readable."""
    return path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path


def stamp(seconds: float) -> str:
    h, rest = divmod(int(seconds), 3600)
    return f"{h}:{rest // 60:02d}:{rest % 60:02d}" if h else f"{rest // 60:02d}:{rest % 60:02d}"


# ---------------------------------------------------------------------------
# Prisma: one REST request per clip. Every answer is saved, so running again doesn't send a clip twice
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
LAST_PRISMA = [0.0]


def wav_bytes(samples: np.ndarray, rate: int) -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as w:
        w.setnchannels(samples.shape[1])
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.astype("<i2").tobytes())
    return buffer.getvalue()


def transcribe(name: str, audio: bytes, language: str, key: str) -> str:
    """The words in one clip, as they were said ("verbatim": numbers come back as words)."""
    import requests

    form = {"model": STT_MODEL, "language_code": language, "format": "verbatim"}
    for attempt in range(1, TRIES + 1):
        wait = LAST_PRISMA[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second per key
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_PRISMA[0] = time.monotonic()
        try:
            response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                     files={"audio_file": (name, audio, "audio/wav")}, data=form, timeout=60)
            problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
        except requests.RequestException as err:  # a dropped connection: send the clip again
            response, problem = None, f"Could not reach Prisma ({err.__class__.__name__})"
        if not problem:
            return (response.json().get("transcript") or "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem} on all {TRIES} tries. Try again in a minute. What was done so far is saved.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


class Listener:
    """Asks Prisma what is said in parts of the recording, and keeps every answer in work.json."""

    def __init__(self, samples: np.ndarray, rate: int, work: dict, path: Path):
        self.samples, self.rate, self.work, self.path = samples, rate, work, path
        self.key = TimbreClient().api_key  # checks that the key looks right before anything is sent
        self.seconds = 0.0

    def hear(self, parts: list[tuple[int, int]]) -> str:
        """What is heard when these parts of the recording are played one after the other."""
        name = "clip_" + "_".join(f"{a}-{b}" for a, b in parts) + ".wav"
        if len(name) > 100:
            name = f"clip_{hashlib.sha256(name.encode()).hexdigest()[:24]}.wav"
        if name not in self.work["heard"]:
            sound = join(self.samples, parts, self.rate).mean(axis=1, keepdims=True)  # one channel is enough to listen
            quiet = np.zeros((round(0.2 * self.rate), 1))
            self.work["heard"][name] = transcribe(name, wav_bytes(np.concatenate([quiet, sound, quiet]), self.rate),
                                                  self.work["language"], self.key)
            self.seconds += len(sound) / self.rate + 0.4
            self.save()
        return self.work["heard"][name]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.work, ensure_ascii=False, indent=1), encoding="utf-8")


def join(samples: np.ndarray, parts: list[tuple[int, int]], rate: int) -> np.ndarray:
    """Copy these parts one after the other. Samples are unchanged, except a short fade on each side of a join."""
    fade, out = round(FADE_S * rate), []
    for a, b in parts:
        piece = samples[a:b].copy()
        n = min(fade, len(piece) // 2)
        ramp = (np.arange(n) / max(1, n))[:, None]
        if a > 0:
            piece[:n] = np.rint(piece[:n] * ramp)
        if b < len(samples):
            piece[len(piece) - n:] = np.rint(piece[len(piece) - n:] * ramp[::-1])
        out.append(piece)
    return np.concatenate(out)


# ---------------------------------------------------------------------------
# The transcript: write it, read it back, and work out what was deleted
# ---------------------------------------------------------------------------

LINE_RE = re.compile(r"^\s*\[(\d+)\s+[\d:]+\]\s*(.*)$")
NO_WORDS = "(no words heard)"
HELP = ("# Delete words, or whole lines, that you don't want to hear. Then save this file and run: edit_podcast.py cut\n"
        "# Only delete. Don't add, change or move words. Leave the [number time] at the start of the lines you keep.\n"
        "# Lines that start with # are notes. They are ignored.\n\n")


def norm(word: str) -> str:
    """A word without capitals, apostrophes and punctuation. Marks inside a word stay: they are part of Hindi letters."""
    word = unicodedata.normalize("NFC", word).casefold().replace("’", "").replace("'", "")
    return re.sub(r"^[^\w]+|[^\w\u0900-\u0dff]+$|[।॥]+$", "", word)


def split_words(text: str) -> list[str]:
    return [w for w in text.split() if norm(w)]


def deleted_runs(old: list[str], new: list[str]) -> list[tuple[int, int]] | None:
    """Which runs of old words are missing from new, or None if new is not just old with words deleted.

    "we learnt we learnt to" -> "we learnt to" can be read two ways. The answer has the fewest cuts, and
    of a repeated phrase it cuts the first one, because the second try is usually the good one.
    """
    a, b = [norm(w) for w in old], [norm(w) for w in new]
    n, m, never = len(a), len(b), len(a) + 2
    # best[i][j][d]: fewest cuts for a[i:] against b[j:], where d says whether word i-1 was deleted
    best = [[[never, never] for _ in range(m + 1)] for _ in range(n + 1)]
    best[n][m] = [0, 0]
    for i in range(n - 1, -1, -1):
        for j in range(m, -1, -1):
            for d in (0, 1):
                keep = best[i + 1][j + 1][0] if j < m and a[i] == b[j] else never
                best[i][j][d] = min(keep, best[i + 1][j][1] + (1 - d))
    if best[0][0][0] >= never:
        return None
    runs, i, j, d = [], 0, 0, 0
    while i < n:
        if best[i][j][d] == best[i + 1][j][1] + (1 - d):  # when both are as good, delete the earlier word
            if d:
                runs[-1][1] = i + 1
            else:
                runs.append([i, i + 1])
            i, d = i + 1, 1
        else:
            i, j, d = i + 1, j + 1, 0
    return [tuple(r) for r in runs]


def read_edits(path: Path, lines: list[dict]) -> dict[int, list[tuple[int, int]] | None]:
    """{line number: runs of deleted words}, with None for a line that goes completely. Stops at anything but a deletion."""
    known, seen, edits = {ln["line"]: ln for ln in lines}, [], {}
    for row, text in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not text.strip() or text.lstrip().startswith("#"):
            continue
        found = LINE_RE.match(text)
        if not found:
            raise ValueError(f"{path.name}, row {row} has no [number time] at the start: {text.strip()[:50]!r}. "
                             "Put it back, or delete the whole row.")
        number, new = int(found[1]), found[2].strip()
        if number not in known:
            raise ValueError(f"{path.name}, row {row}: there is no line [{number}] in this recording. Only delete, don't add.")
        if seen and number <= seen[-1]:
            raise ValueError(f"{path.name}, row {row}: line [{number}] is repeated or was moved. "
                             "This program can cut lines, not move or copy them.")
        seen.append(number)
        old = split_words(known[number]["text"])
        if not old:  # a cough or a laugh: kept as long as the line is there
            if new and new != NO_WORDS:
                raise ValueError(f"{path.name}, line [{number}]: words were added: {new[:50]!r}. "
                                 "This program can only cut. It can't add or change words.")
            if not new:
                edits[number] = None
            continue
        runs = deleted_runs(old, split_words(new))
        if runs is None:
            pool = [norm(w) for w in old]
            odd = next((w for w in split_words(new) if norm(w) not in pool), None)
            what = f"{odd!r} was added or changed" if odd else "words were moved or repeated"
            raise ValueError(f"{path.name}, line [{number}]: {what}. This program can only cut. It can't add, change "
                             f"or move words. The line was: {known[number]['text'][:120]!r}")
        if runs == [(0, len(old))]:
            edits[number] = None
        elif runs:
            edits[number] = runs
    edits.update({n: None for n in known if n not in seen})
    if not edits:
        raise ValueError(f"Nothing was deleted in {path.name}, so there is nothing to cut. Delete some words, save the file, and run this again.")
    if len(edits) == len(known) and not any(edits.values()):
        raise ValueError(f"Every line in {path.name} was deleted, so there would be no audio left.")
    return edits


# ---------------------------------------------------------------------------
# Cutting between two words. Prisma gives no word times, so find a quiet gap and listen to both sides of it
# ---------------------------------------------------------------------------

GAP_DB = 15  # a quiet gap is at least this much quieter than the speech in that line
DIP_DB = 3  # words that run together may only have a small dip between them
MAX_TRIES = 6  # places to listen to for one cut point, first among the quiet gaps and then among the small dips


def alike(a: str, b: str) -> bool:
    return a == b or SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.75  # "learnt" and "learned", but not "basic" and "basically"


def matches(heard: str, want: list[str], edge: int) -> bool:
    """True if the clip has the wanted words. edge is the word next to the cut (0 or -1): that one has to be right."""
    got, want = [norm(w) for w in split_words(heard)], [norm(w) for w in want]
    if not got or not alike(got[edge], want[edge]):
        return False
    # Looser for the rest: Prisma may write "learned" in a short clip and "learnt" in the whole line.
    return SequenceMatcher(None, "".join(got), "".join(want), autojunk=False).ratio() >= 0.75


def quiet_gaps(samples: np.ndarray, rate: int, line: dict) -> list[tuple[int, float]]:
    """The dips in loudness inside a line: (middle of the dip, how long it is in seconds)."""
    hop, clip = round(rate * HOP_S), samples[line["start"]:line["end"]]
    db = smooth(loudness(clip, rate), 3)
    quiet = db < np.percentile(db, 80) - GAP_DB
    edges = np.flatnonzero(np.diff(np.concatenate(([0], quiet.astype(np.int8), [0]))))
    gaps = []
    for start, end in zip(edges[0::2], edges[1::2]):
        if start == 0 or end >= len(db):
            continue  # the pause around the line, not a gap inside it
        low = db[start:end].min()
        middle = start + int(np.mean(np.flatnonzero(db[start:end] <= low + 3)))
        gaps.append((line["start"] + middle * hop + hop // 2, (end - start) * HOP_S))
    return gaps


def small_dips(samples: np.ndarray, rate: int, line: dict) -> list[tuple[int, float]]:
    """Places inside a line that are a little quieter than the sound just before and just after them."""
    hop = round(rate * HOP_S)
    db, near, dips = smooth(loudness(samples[line["start"]:line["end"]], rate), 3), 12, []
    for i in range(near, len(db) - near):
        around = db[i - near:i + near + 1]
        if db[i] == around[near - 6:near + 7].min() and min(around[:near].max(), around[near + 1:].max()) - db[i] >= DIP_DB:
            dips.append((line["start"] + i * hop + hop // 2, 0.0))
    return dips


def find_gap(listener: Listener, line: dict, k: int) -> tuple[int, bool] | None:
    """(sample, tight) between word k-1 and word k of a line, or None if every place would clip a word.

    tight is True when the words run together and the cut is at a small dip, not in a quiet gap.
    """
    words = split_words(line["text"])
    if k in (0, len(words)):
        return line["start"] if k == 0 else line["end"], False
    weight = np.cumsum([0] + [len(norm(w)) + 2 for w in words])  # longer words take longer to say
    span = line["end"] - line["start"]
    guess = line["start"] + span * weight[k] / weight[-1]
    low, high = line["start"], line["end"]
    for find, tight in ((quiet_gaps, False), (small_dips, True)):
        gaps = find(listener.samples, listener.rate, line)
        for _ in range(MAX_TRIES):
            gaps = [g for g in gaps if low < g[0] < high]
            if not gaps:
                break
            # The nearest gap to the guess, with a preference for long ones: a real gap between words is
            # usually longer than the moment of silence inside a "t" or a "k".
            at, length = min(gaps, key=lambda g: abs(g[0] - guess) / listener.rate - 2 * min(g[1], 0.15))
            gaps.remove((at, length))
            before = listener.hear([(line["start"], at)])
            if matches(before, words[:k], -1):
                if matches(listener.hear([(at, line["end"])]), words[k:], 0):
                    return at, tight
                continue
            heard = split_words(before)
            half_said = len(heard) == k and norm(words[k - 1]).startswith(norm(heard[-1])[:3])  # "basic" for "basically"
            if len(heard) < k or half_said:
                low = at
            elif len(heard) > k:
                high = at
            guess = at + span * (weight[k] - weight[min(len(heard), len(words))]) / weight[-1]
    return None


# ---------------------------------------------------------------------------
# The commands
# ---------------------------------------------------------------------------

def fingerprint(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else hashlib.sha256(f.read()).hexdigest()


def is_test_run() -> bool:
    return bool(os.getenv("TIMBRE_DRY_RUN"))


def write_transcript(args) -> None:
    if not 0.15 <= args.pause <= 3:
        raise ValueError(f"--pause {args.pause} is out of range. Use a number of seconds from 0.15 to 3.")
    samples, rate = read_recording(args.audio)
    print(f"  {args.audio.name}: {stamp(len(samples) / rate)} long, {rate} Hz, {samples.shape[1]} channel(s)")
    lines = find_lines(samples, rate, args.pause)
    path = args.out / "work.json"
    about = {"recording": args.audio.name, "sha256": fingerprint(args.audio), "rate": rate, "language": args.language,
             "test_run": is_test_run()}  # so pretend answers from dry_run.py are never used in a real run
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if old and is_test_run() and not old.get("test_run"):
        raise ValueError(f"{short(args.out)} holds the answers of a real run. Give the test its own folder, for example --out out/test.")
    same = all(old.get(k) == v for k, v in about.items() if k != "recording")
    listener = Listener(samples, rate, {**about, "lines": [], "heard": old["heard"] if same else {}}, path)
    for ln in lines:
        ln["text"] = " ".join(listener.hear([(ln["start"], ln["end"])]).split())
        print(f"  [{ln['line']:>3} {stamp(ln['start'] / rate)}] {ln['text'] or NO_WORDS}")
    if not any(ln["text"] for ln in lines):
        raise ValueError(f"Prisma heard no words in {args.audio.name}. Check the recording, and that --language is right.")
    listener.work["lines"] = lines
    listener.save()
    text = HELP + "".join(f"[{ln['line']} {stamp(ln['start'] / rate)}] {ln['text'] or NO_WORDS}\n" for ln in lines)
    save_text(args.out / "transcript.txt", text)
    print(f"Saved {len(lines)} lines to {short(args.out / 'transcript.txt')}. Prisma audio: {listener.seconds:.1f} s.")


def plan_cuts(listener: Listener, edits: dict, lines: list[dict]) -> list[dict]:
    """Where to cut, in samples. Stops if any cut can't be made between two words, so no audio is ever half edited."""
    cuts, stuck = [], []
    for ln in lines:
        if ln["line"] not in edits:
            continue
        runs, words = edits[ln["line"]], split_words(ln["text"])
        if runs is None:
            cuts.append({"lines": [ln["line"]], "a": ln["from"], "b": ln["to"], "what": ln["text"] or NO_WORDS})
            continue
        for i, j in runs:
            first = find_gap(listener, ln, i)
            last = find_gap(listener, ln, j) if first else None
            what = " ".join(words[i:j])
            if not first or not last or last[0] <= first[0]:
                k = j if first else i
                stuck.append(f"[{ln['line']}] {what!r} (no clean gap between {words[k - 1]!r} and {words[min(k, len(words) - 1)]!r})")
            else:
                cuts.append({"lines": [ln["line"]], "a": first[0], "b": last[0], "what": what, "tight": first[1] or last[1]})
    if stuck:
        raise ValueError(f"{len(stuck)} cut(s) would clip a word, so no audio was written: {'; '.join(stuck)}. "
                         "In transcript.txt, put those words back, or delete the word next to them too, or the whole line.")
    merged: list[dict] = []
    for cut in cuts:  # lines deleted one after the other leave one join, so they are one cut
        if merged and merged[-1]["b"] == cut["a"]:
            merged[-1] = {**merged[-1], "lines": merged[-1]["lines"] + cut["lines"], "b": cut["b"],
                          "what": f"{merged[-1]['what']} / {cut['what']}"}
        else:
            merged.append(cut)
    return merged


def parts_left(cuts: list[dict], start: int, end: int) -> list[tuple[int, int]]:
    """The parts of start..end that stay."""
    parts, at = [], start
    for a, b in sorted((c["a"], c["b"]) for c in cuts):
        if b <= at or a >= end:
            continue
        if a > at:
            parts.append((at, a))
        at = max(at, b)
    return parts + ([(at, end)] if at < end else [])


def check_joins(listener: Listener, cuts: list[dict], edits: dict, lines: list[dict]) -> None:
    """Listen to the lines on both sides of each join. Adds 'check' and 'heard' to each cut."""
    kept = [ln for ln in lines if edits.get(ln["line"], ()) is not None]
    limit = MAX_CLIP_S * listener.rate
    for cut in cuts:
        near = [ln for ln in kept if ln["line"] in cut["lines"]]
        if not near:  # a whole line went: listen to the last line before it and the first one after it
            near = [ln for ln in kept if ln["line"] < cut["lines"][0]][-1:] + [ln for ln in kept if ln["line"] > cut["lines"][-1]][:1]
        parts = parts_left(cuts, near[0]["start"], near[-1]["end"])
        clips = [(near, parts)] if sum(b - a for a, b in parts) <= limit else \
                [([ln], parts_left(cuts, ln["start"], ln["end"])) for ln in near]
        want, heard = [], []
        for some, clip in clips:
            for ln in some:
                words, gone = split_words(ln["text"]), edits.get(ln["line"]) or []
                want += [w for n, w in enumerate(words) if not any(i <= n < j for i, j in gone)]
            heard.append(listener.hear(clip))
        missing, extra = compare(want, split_words(" ".join(heard)))
        cut["heard"] = " ".join(heard)
        doubts = [f"{label} {' '.join(ws)!r}" for label, ws in (("not heard", missing), ("also heard", extra)) if ws]
        if cut.get("tight"):
            doubts.append("the words run together here")
        cut["check"] = "listen: " + "; ".join(doubts) if doubts else "ok"


def compare(want: list[str], got: list[str]) -> tuple[list[str], list[str]]:
    """(words that should be there and aren't, words that are there and shouldn't be)"""
    a, b = [norm(w) for w in want], [norm(w) for w in got]
    missing, extra = [], []
    for op, i1, i2, j1, j2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal" and not alike("".join(a[i1:i2]), "".join(b[j1:j2])):  # "bake house" is "bakehouse"
            missing += want[i1:i2]
            extra += got[j1:j2]
    return missing, extra


def cut_audio(args) -> None:
    work_path, transcript = args.out / "work.json", args.transcript or args.out / "transcript.txt"
    if not work_path.exists():
        raise ValueError(f"There is no transcript in {short(args.out)} yet. Run the transcribe command first, with the same --out.")
    work = json.loads(work_path.read_text(encoding="utf-8"))
    result = args.out / "edited.wav"
    if args.audio.resolve() == result.resolve():
        raise ValueError("The recording is edited.wav in the --out folder, and it would be replaced. Pass another --out.")
    if is_test_run() and not work.get("test_run"):
        raise ValueError(f"{short(args.out)} holds the answers of a real run. Give the test its own folder, for example --out out/test.")
    if work.get("test_run") and not is_test_run():
        raise ValueError(f"The transcript in {short(args.out)} came from a test run. Run the transcribe command again, then edit the new transcript.")
    samples, rate = read_recording(args.audio)
    if fingerprint(args.audio) != work["sha256"]:
        raise ValueError(f"{args.audio.name} is not the recording this transcript was made from ({work['recording']}). "
                         "Pass that recording with --audio, or run transcribe again.")
    lines = work["lines"]
    if not lines:
        raise ValueError("The transcript was not finished. Run the transcribe command again. It carries on from where it stopped.")
    edits = read_edits(transcript, lines)
    listener = Listener(samples, rate, work, work_path)
    cuts = plan_cuts(listener, edits, lines)
    parts = parts_left(cuts, 0, len(samples))
    check_joins(listener, cuts, edits, lines)

    args.out.mkdir(parents=True, exist_ok=True)
    result.write_bytes(wav_bytes(join(samples, parts, rate), rate))
    joins = args.out / "joins"
    joins.mkdir(exist_ok=True)
    for old in joins.glob("join_*.wav"):
        old.unlink()  # from the last run, when the cuts may have been different
    rows = []
    for n, cut in enumerate(cuts, 1):
        where = str(cut["lines"][0]) if len(cut["lines"]) == 1 else f"{cut['lines'][0]}-{cut['lines'][-1]}"
        near = parts_left(cuts, max(0, cut["a"] - 2 * rate), min(len(samples), cut["b"] + 2 * rate))
        (joins / f"join_{n:02d}.wav").write_bytes(wav_bytes(join(samples, near, rate), rate))
        seconds = (cut["b"] - cut["a"]) / rate
        print(f"  cut {n:>2}  line {where:<6} {stamp(cut['a'] / rate)}  {seconds:>5.2f}s  {cut['check'].split(':')[0]:<6}  {cut['what'][:60]}")
        rows.append([n, where, f"{cut['a'] / rate:.3f}", f"{cut['b'] / rate:.3f}", f"{seconds:.3f}", cut["what"], cut["check"], cut["heard"]])
    with open(args.out / "cut_list.csv", "w", encoding="utf-8-sig", newline="") as f:  # utf-8-sig: Excel shows Hindi correctly
        csv.writer(f).writerows([["cut", "lines", "from_s", "to_s", "seconds", "words_removed", "check", "heard_after_the_cut"], *rows])
    for cut in cuts:
        if cut["check"] != "ok":
            print(f"  Listen to joins/join_{cuts.index(cut) + 1:02d}.wav (line {cut['lines'][0]}): {cut['check'][8:]}")
    left = sum(b - a for a, b in parts) / rate
    print(f"Saved {short(result)}: {stamp(len(samples) / rate)} is now {stamp(left)}. {len(cuts)} cut(s), "
          f"{sum(c['check'] == 'ok' for c in cuts)} checked ok. Prisma audio: {listener.seconds:.1f} s.")


SAMPLE_RATE = 24000  # keeps the practice recording small. Your own recording keeps its own rate


def make_sample(args) -> None:
    """Voice sample_podcast.json into one recording, with pauses and a little room hiss, as a microphone would record it."""
    default = HERE / "sample_podcast.wav"
    keep_sample(args.out, default, args.force)
    show = json.loads(args.script.read_text(encoding="utf-8"))
    for ln in show["lines"]:
        check_tags(ln["text"])
        if ln["who"] not in show["voices"]:
            raise ValueError(f"{ln['who']!r} has no voice. Add them under \"voices\" in {args.script.name}.")
        if show["voices"][ln["who"]] not in VOICES:
            raise ValueError(f"'{show['voices'][ln['who']]}' ({ln['who']}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    client, sound, chars = TimbreClient(), [np.zeros(SAMPLE_RATE // 2)], 0
    for ln in show["lines"]:
        audio = client.synthesize(ln["text"], voice=show["voices"][ln["who"]], language=show["language"],
                                  audio_config=AudioConfig(sample_rate=SAMPLE_RATE))
        with wave.open(io.BytesIO(audio)) as w:
            clip = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        chars += len(ln["text"])
        sound += [clip, np.zeros(round(ln.get("gap", 0.6) * SAMPLE_RATE))]
        print(f"  {ln['who']:<8} {len(clip) / SAMPLE_RATE:>5.1f}s  {ln['text']}")
    whole = np.concatenate(sound)
    whole = whole + np.random.default_rng(91).normal(0, 20, len(whole))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(wav_bytes(np.clip(np.rint(whole), -32768, 32767)[:, None], SAMPLE_RATE))
    print(f"Saved {short(args.out)}: {len(whole) / SAMPLE_RATE:.1f} s. Characters: {chars}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("transcribe", help="write the transcript you will edit")
    t.add_argument("--audio", type=Path, default=HERE / "sample_podcast.wav", help="your recording, a 16-bit WAV")
    t.add_argument("--out", type=Path, default=HERE / "out", help="folder for the transcript")
    t.add_argument("--language", default="en-IN", help="the language spoken, for example en-IN or hi-IN")
    t.add_argument("--pause", type=float, default=0.35, help="seconds of quiet that start a new line")
    c = sub.add_parser("cut", help="cut what you deleted out of the audio")
    c.add_argument("--audio", type=Path, default=HERE / "sample_podcast.wav", help="the same recording")
    c.add_argument("--out", type=Path, default=HERE / "out", help="the same folder as for transcribe")
    c.add_argument("--transcript", type=Path, help="the edited transcript (default: transcript.txt in --out)")
    m = sub.add_parser("make-sample", help="voice the practice recording with Timbre 3")
    m.add_argument("--script", type=Path, default=HERE / "sample_podcast.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_podcast.wav")
    m.add_argument("--force", action="store_true", help="replace the recording that comes with this cookbook")
    args = parser.parse_args()
    {"transcribe": write_transcript, "cut": cut_audio, "make-sample": make_sample}[args.command](args)


if __name__ == "__main__":
    run(main)
