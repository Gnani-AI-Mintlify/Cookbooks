"""Add audio description to a video: a voice that says what is on screen, placed in the gaps between the dialogue.

Prisma (speech-to-text) finds where people speak. Timbre 3 (text-to-speech) speaks the descriptions you wrote.

List the gaps in a video, and how much fits in each:
    python3 add_audio_description.py gaps --video sample_video.mp4
Add your descriptions:
    python3 add_audio_description.py add --video sample_video.mp4 --descriptions descriptions.txt --out out/described
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import wave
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

RATE = 48000  # the usual sample rate for video
AUDIO = AudioConfig(sample_rate=RATE)
BREATH = 0.2  # seconds kept free between dialogue and a description
APART = 0.4  # seconds kept free between two descriptions
FADE = 0.2  # seconds the original sound takes to go down and come back up. Not longer than BREATH
MIN_GAP = 1.0  # seconds; nothing useful can be said in less
CHARS_PER_SECOND = 13  # about how much Hindi Timbre 3 speaks in a second at normal speed
MAX_TEXT = 500  # characters in one description
FAST = SPEEDS[-1]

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
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")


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


def is_test_run() -> bool:
    return bool(os.getenv("TIMBRE_DRY_RUN"))


def clock(seconds: float) -> str:
    """83.42 -> 1:23.4, the way times are written in descriptions.txt."""
    tenths = round(seconds * 10)
    return f"{tenths // 600}:{tenths % 600 // 10:02d}.{tenths % 10}"


def shown(path: Path) -> Path:
    """The path as seen from the folder you are in, so messages stay readable."""
    path = path.resolve()
    return path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path


# ---------------------------------------------------------------------------
# Reading the two text files: descriptions.txt, and subtitles (.srt) that say when people speak
# ---------------------------------------------------------------------------

DESCRIPTION_RE = re.compile(r"^(?:(\d+):)?(\d+):(\d{1,2}(?:\.\d+)?)(?:\s+(.*))?$")
SRT_TIME = r"(\d+):(\d+):(\d+)[,.](\d+)"
SRT_RE = re.compile(SRT_TIME + r"\s*-->\s*" + SRT_TIME)
# A line that was meant as a time. If "->" were taken for words, a description could land on that line of dialogue.
SRT_ALMOST = re.compile(r"-->|\d+:\d+:\d+[,.]\d|^\s*\d+:\d+\S*\s*\S{1,3}\s*\d+:\d+")
TIME_RANGE = re.compile(r"^(?:[-–—]+>?|to\s)\s*\d+:\d")


def read_lines(path: Path) -> list[str]:
    if path.is_dir():
        raise ValueError(f"{path} is a folder. Give the name of a file.")
    try:
        return path.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not plain UTF-8 text. Save it again as UTF-8.") from None


def read_descriptions(path: Path, video_seconds: float) -> list[dict]:
    """[{"want": seconds, "text": ...}] in time order. A time with nothing after it is a gap left empty on purpose."""
    found = []
    for row, line in enumerate(read_lines(path), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = DESCRIPTION_RE.match(line)
        if not match or float(match[3]) >= 60:
            raise ValueError(f"{path.name}, row {row} doesn't start with a time: {line[:40]!r}. "
                             "Write minutes:seconds, a space, then the description, like 0:14.5 She opens the box.")
        want, text = int(match[1] or 0) * 3600 + int(match[2]) * 60 + float(match[3]), (match[4] or "").strip()
        if TIME_RANGE.match(text):
            raise ValueError(f"{path.name}, row {row} has two times: {line[:40]!r}. Write only the start, like 0:14.5 She opens the box.")
        text = text.lstrip("-–— ")  # "0:14.5 - She opens" is a natural way to write it
        if not text:
            continue
        check_tags(text)
        if not any(c.isalnum() for c in TAG_RE.sub("", text)):
            raise ValueError(f"{path.name}, row {row} has no words to say: {text!r}.")
        if len(text) > MAX_TEXT:
            raise ValueError(f"{path.name}, row {row} has {len(text)} characters. The most is {MAX_TEXT}. Split it in two.")
        if want >= video_seconds:
            raise ValueError(f"{path.name}, row {row} is at {clock(want)}, but the video ends at {clock(video_seconds)}.")
        found.append({"want": want, "text": text})
    if not found:
        raise ValueError(f"{path.name} has no descriptions. Write what is on screen after the times, and save the file.")
    return sorted(found, key=lambda d: d["want"])


def read_srt(path: Path) -> list[dict]:
    """[{"start", "end", "text"}] in seconds. Raises an error if a time can't be read, so no line of dialogue is missed."""
    lines = []
    for row, line in enumerate(read_lines(path), 1):
        match = SRT_RE.search(line)
        if match:
            h1, m1, s1, f1, h2, m2, s2, f2 = match.groups()
            start = int(h1) * 3600 + int(m1) * 60 + int(s1) + float(f"0.{f1}")
            end = int(h2) * 3600 + int(m2) * 60 + int(s2) + float(f"0.{f2}")
            if end <= start:
                raise ValueError(f"{path.name}, row {row}: the end is not after the start: {line.strip()!r}.")
            lines.append({"start": start, "end": end, "text": ""})
        elif SRT_ALMOST.search(line):
            raise ValueError(f"{path.name}, row {row}: can't read the time {line.strip()!r}. Write it like 00:00:13,000 --> 00:00:16,000.")
        elif lines and line.strip() and not line.strip().isdigit():
            lines[-1]["text"] = f"{lines[-1]['text']} {line.strip()}".strip()
    return lines


def write_srt(path: Path, lines: list[dict]) -> None:
    def stamp(seconds: float) -> str:
        ms = round(seconds * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    save_text(path, "".join(f"{n}\n{stamp(d['start'])} --> {stamp(d['end'])}\n{d['text']}\n\n" for n, d in enumerate(lines, 1)))


# ---------------------------------------------------------------------------
# ffmpeg: look at the video, take its sound out, put the new sound in
# ---------------------------------------------------------------------------

def ffmpeg(command: list, doing: str) -> str:
    done = subprocess.run([str(c) for c in command], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        raise ValueError(f"ffmpeg could not {doing}: {(done.stderr.strip().splitlines() or ['no reason given'])[-1]}")
    return done.stdout


def look_at(video: Path) -> dict:
    """Length in seconds, and the number of sound channels (0 for a video without sound)."""
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise ValueError("ffmpeg is not installed, or this terminal can't find it. Install it, then open a new terminal.")
    if not video.is_file():
        raise ValueError(f"File not found: {video}")
    facts = json.loads(ffmpeg(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,channels:format=duration",
                               "-of", "json", video], f"read {video.name}"))
    kinds = [s.get("codec_type") for s in facts.get("streams", [])]
    if "video" not in kinds or not facts.get("format", {}).get("duration"):
        raise ValueError(f"{video.name} is not a video that ffmpeg can read.")
    sound = next((s for s in facts["streams"] if s["codec_type"] == "audio"), {})
    return {"seconds": float(facts["format"]["duration"]), "channels": min(2, sound.get("channels", 0)),
            "subtitles": kinds.count("subtitle"), "sounds": kinds.count("audio")}


def check_picture(video: Path) -> None:
    """Try to put the first second of the picture in an MP4, so a format that can't go in is noticed before anything is sent."""
    with tempfile.TemporaryDirectory() as folder:
        try:
            ffmpeg(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", video, "-map", "0:v:0", "-t", "1", "-c", "copy",
                    Path(folder) / "try.mp4"], "copy the picture")
        except ValueError:
            raise ValueError(f"The picture in {video.name} can't be copied into an MP4 file. Convert the video first: "
                             f'ffmpeg -i "{video.name}" converted.mp4') from None


def take_sound(video: Path, facts: dict, raw: Path) -> np.ndarray:
    """The sound as (frames, channels) of 16-bit samples, kept in a file so a long film doesn't fill the memory."""
    frames, channels = round(facts["seconds"] * RATE), facts["channels"] or 1
    if facts["channels"]:  # a sound track that starts late or ends early is filled up with silence
        ffmpeg(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", video, "-map", "0:a:0", "-ac", channels, "-ar", RATE,
                "-af", f"aresample=async=1:first_pts=0,apad=whole_dur={facts['seconds']}", "-f", "s16le", raw],
               f"take the sound out of {video.name}")
        return np.memmap(raw, dtype="<i2", mode="r+")[:raw.stat().st_size // (2 * channels) * channels].reshape(-1, channels)
    return np.memmap(raw, dtype="<i2", mode="w+", shape=(frames, channels))


def write_video(video: Path, raw: Path, channels: int, both: bool, out: Path) -> None:
    """The same pictures, not re-compressed, with the described sound. both also keeps the original sound as track 2."""
    part = out.with_name("unfinished.mp4")
    command = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", video, "-f", "s16le", "-ar", RATE, "-ac", channels, "-i", raw,
               "-map", "0:v:0", "-map", "1:a:0"] + (["-map", "0:a:0"] if both else [])
    # 96 kbps per channel. At 192 kbps, ffmpeg can stall on a one-channel track that is mostly silence.
    command += ["-c:v", "copy", "-c:a", "aac", "-b:a", f"{96 * channels}k", "-metadata:s:a:0", "title=Audio description",
                "-metadata:s:a:0", "handler_name=Audio description", "-disposition:a:0", "default"]
    if both:
        command += ["-metadata:s:a:1", "title=Original", "-metadata:s:a:1", "handler_name=Original", "-disposition:a:1", "0"]
    try:
        ffmpeg([*command, "-movflags", "+faststart", part], "write described.mp4")
        part.replace(out)
    finally:
        part.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# Prisma Batch: when do people speak? It listens for words, so rain or music without singing is not taken for dialogue
# ---------------------------------------------------------------------------

BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
MAX_UPLOAD = 9_500_000  # bytes; Prisma Batch takes up to 10 MB in a direct upload
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
LAST_CALL = [0.0]


def prisma(method: str, url: str, key: str | None, **kwargs) -> dict:
    """One Batch API call, retried when Prisma is busy."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # about 1 request per second per key
        if wait > 0 and not is_test_run():
            time.sleep(wait)
        LAST_CALL[0] = time.monotonic()
        try:
            response = getattr(requests, method)(url, headers=headers, timeout=120, **kwargs)
        except requests.RequestException as err:
            raise ValueError(f"Could not reach Prisma: {err.__class__.__name__}. Check your internet connection.") from None
        if response.status_code in (200, 201, 202):
            return response.json()
        if response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"Prisma returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {5 * attempt}s.", file=sys.stderr)
        time.sleep(5 * attempt)


def hear_dialogue(video: Path, facts: dict, language: str, key: str, poll: float, timeout: float) -> list[dict]:
    """Send the sound to Prisma. Returns every piece of speech with its start and end."""
    kbps = min(24, int(MAX_UPLOAD * 8 / facts["seconds"] / 1000))  # plenty for speech, and small to upload
    if kbps < 12:
        raise ValueError(f"{video.name} is {facts['seconds'] / 60:.0f} minutes long. Prisma takes up to about 105 minutes this way. "
                         "Split the video, or give its subtitles with --dialogue.")
    with tempfile.TemporaryDirectory() as folder:
        sound = Path(folder) / "sound.ogg"
        ffmpeg(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", video, "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                "-af", "aresample=async=1:first_pts=0", "-c:a", "libopus", "-b:a", f"{kbps}k", sound], f"take the sound out of {video.name}")
        config = {"model": STT_MODEL, "language_code": language, "format": "transcribe"}
        job_id = prisma("post", BATCH_URL, key, files=[("config", (None, json.dumps(config), "application/json")),
                                                       ("files", ("sound.ogg", sound.read_bytes()))])["job_id"]
    prisma("post", f"{BATCH_URL}/{job_id}/start", key)  # a job does nothing until it is started
    print("  Prisma is listening for dialogue ...", flush=True)
    began = time.monotonic()
    while (status := prisma("get", f"{BATCH_URL}/{job_id}", key)["status"]) not in DONE:
        if time.monotonic() - began > timeout:
            raise ValueError(f"Prisma is still working after {timeout:.0f}s. Run the same command again later, or add --timeout 3600.")
        time.sleep(poll)
    files = prisma("get", f"{BATCH_URL}/{job_id}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        reason = str((files[0].get("error_message") if files else None) or status)
        if "no speech" in reason.lower():  # Prisma reports a video with only music or noise as a failed job
            return []
        raise ValueError(f"Prisma could not listen to {video.name}: {reason}")
    heard = prisma("get", files[0]["transcript_url"], None).get("segments") or []
    return [{"start": s["start_time"], "end": s["end_time"], "text": " ".join(s["text"].split())} for s in heard]


def check_fits(lines: list[dict], name: str, seconds: float) -> None:
    """Subtitles of another video, or of a longer cut, would say the wrong things about when people speak."""
    late = next((d for d in lines if d["start"] >= seconds), None)
    if late:
        raise ValueError(f"{name} has a line at {clock(late['start'])}, but the video ends at {clock(seconds)}. Use the subtitles "
                         "of this video. If they are, delete the lines after the end.")


def find_dialogue(args, facts: dict) -> list[dict]:
    """When people speak: from --dialogue, from an earlier run on the same video, or from Prisma."""
    args.out.mkdir(parents=True, exist_ok=True)
    note, srt = args.out / "about.json", args.out / "dialogue.srt"
    with open(args.video, "rb") as f:
        digest = hashlib.sha256()
        while block := f.read(1 << 20):
            digest.update(block)
    about = {"video_sha256": digest.hexdigest(), "language": args.dialogue_language, "model": STT_MODEL, "test_run": is_test_run()}
    old = json.loads(note.read_text(encoding="utf-8")) if note.exists() else {}
    if is_test_run() and old and not old["test_run"]:
        raise ValueError(f"{shown(args.out)} holds the result of a real run. Give the test its own folder, like --out out/test.")
    if args.dialogue:
        lines = read_srt(args.dialogue)
        if not lines:
            raise ValueError(f"{args.dialogue.name} has no subtitle times in it. If nobody speaks in the video, leave out --dialogue.")
        check_fits(lines, args.dialogue.name, facts["seconds"])
        note.write_text(json.dumps({"test_run": is_test_run()}), encoding="utf-8")  # so these times are never taken for Prisma's
        write_srt(srt, lines)
        print(f"  Dialogue: {len(lines)} subtitle(s) from {args.dialogue.name}")
        return lines
    if old == about and srt.exists():
        lines = read_srt(srt)
        check_fits(lines, srt.name, facts["seconds"])
        print(f"  Dialogue: {len(lines)} line(s) from {shown(srt)}, not sent again")
        return lines
    if facts["channels"]:
        lines = hear_dialogue(args.video, facts, args.dialogue_language, TimbreClient().api_key, args.poll, args.timeout)
        print(f"  Dialogue: Prisma heard {len(lines)} line(s) in {facts['seconds']:.1f}s of sound")
        if not lines:
            print("  Note: Prisma heard no words, so the whole video counts as one gap. If people do speak in it, "
                  "check --dialogue-language.")
    else:
        lines = []
        print("  This video has no sound, so the whole video is one gap.")
    write_srt(srt, lines)
    note.write_text(json.dumps(about, indent=2), encoding="utf-8")
    return lines


# ---------------------------------------------------------------------------
# Fitting: find the gaps, and a place in them for every description. No API calls here
# ---------------------------------------------------------------------------

Span = tuple[float, float]


def free_time(busy: list[Span], end: float, margin: float) -> list[Span]:
    """What is left of 0..end after taking out every busy span and a margin on both sides of it."""
    free, at = [], 0.0
    for a, b in sorted(busy):
        stop = min(a - margin, end)
        if stop > at:
            free.append((at, stop))
        at = max(at, b + margin)
    return free + ([(at, end)] if end > at else [])


def cut_out(free: list[Span], start: float, end: float) -> list[Span]:
    """The free time without start..end and the pause around it."""
    a, b = start - APART, end + APART
    return [s for x, y in free for s in ((x, min(y, a)), (max(x, b), y)) if s[1] > s[0]]


def room_near(free: list[Span], want: float, move: float) -> float:
    """The longest description that could start at most `move` seconds before or after `want`."""
    return max((b - max(a, want - move) for a, b in free if a <= want + move and b > want - move), default=0.0)


def best_start(free: list[Span], want: float, length: float, move: float) -> float | None:
    """The start closest to `want` where `length` seconds fit inside one gap, or None."""
    starts = [min(max(want, a), b - length) for a, b in free if b - a >= length]
    best = min(starts, key=lambda s: abs(s - want), default=None)
    return best if best is not None and abs(best - want) <= move + 1e-6 else None


def why_not(item: dict, gaps: list[Span], needs: float, move: float, placed: list[dict]) -> str:
    """One plain sentence for a description that was left out: what is in the way, and what to change."""
    room = room_near(gaps, item["want"], move)
    if room < MIN_GAP:
        here = next((g for g in gaps if g[0] <= item["want"] <= g[1]), None)
        if here and here[1] - here[0] >= MIN_GAP:
            return f"only {here[1] - item['want']:.1f}s are left in this gap. Write an earlier time"
        near = min((g for g in gaps if g[1] - g[0] >= MIN_GAP),
                   key=lambda g: max(g[0] - item["want"], item["want"] - g[1], 0), default=None)
        return (f"the gap here is only {here[1] - here[0]:.1f}s long" if here else "someone is speaking") + (f". The nearest gap is {clock(near[0])} to {clock(near[1])}" if near else
                                        ", and there is no gap in this video")
    if best_start(gaps, item["want"], needs, move) is not None and placed:
        other = min(placed, key=lambda p: abs(p["start"] - item["want"]))
        return f"the description at {clock(other['start'])} is already in this gap. Shorten or join the two"
    later = [b - needs for a, b in gaps if b - a >= needs and a <= item["want"] < b]
    if later and later[0] < item["want"] - move:
        return f"it starts too late in the gap to finish before the gap ends. Write its time as {clock(later[0])} or earlier"
    fits = int(len(item["text"]) * room / needs * 0.95)
    return f"it takes about {needs:.1f}s even at the fast speed, and the gap has {room:.1f}s. Shorten it to about {fits} characters"


# ---------------------------------------------------------------------------
# The voice: Timbre 3 clips, without the silence around the words
# ---------------------------------------------------------------------------

def energies(samples: np.ndarray) -> np.ndarray:
    """Mean energy of every 10 ms, over all channels."""
    hop = RATE // 100
    whole = samples[:len(samples) // hop * hop].astype(np.float64) / 32768
    return (whole ** 2).reshape(-1, hop * samples.shape[1]).mean(axis=1) if len(whole) else np.zeros(1)


def speech_level(samples: np.ndarray) -> float:
    """Average loudness of the voice, leaving out the pauses. 0 if there is only silence."""
    level = energies(samples)
    loud = level[level > np.percentile(level, 95) / 100]
    return float(np.sqrt(loud.mean())) if len(loud) else 0.0


class Voice:
    """Speaks descriptions. A clip's file name comes from its text and settings, so only new text is sent to Timbre."""

    def __init__(self, folder: Path, voice: str, language: str):
        self.client, self.folder, self.voice, self.language = TimbreClient(), folder, voice, language
        self.characters, self.used = 0, set()

    def say(self, text: str, speed: float) -> np.ndarray:
        about = json.dumps([MODEL, text, self.voice, self.language, speed, AUDIO], ensure_ascii=False, sort_keys=True)
        name = ("test-" if is_test_run() else "") + hashlib.sha256(about.encode("utf-8")).hexdigest()[:12] + ".wav"
        path = self.folder / name  # beeps from a test run have their own names, so a real run never uses them
        if not path.exists():
            audio = self.client.synthesize(text, voice=self.voice, language=self.language, speed=speed, audio_config=AUDIO)
            self.folder.mkdir(parents=True, exist_ok=True)
            path.with_suffix(".part").write_bytes(audio)
            path.with_suffix(".part").replace(path)  # so a half-written clip is never kept
            self.characters += len(text)
        self.used.add(name)
        try:
            with wave.open(str(path)) as w:
                if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (RATE, 1, 2):
                    raise wave.Error("unexpected format")
                samples = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        except (wave.Error, EOFError):
            raise ValueError(f"The saved clip {shown(path)} is damaged. Delete it and run again.") from None
        level = energies(samples[:, None])
        loud = np.flatnonzero(level > level.max() / 10000)  # 40 dB below the loudest moment is silence
        hop, keep = RATE // 100, 5  # keep 50 ms, so soft first and last sounds are not cut
        return samples[max(0, loud[0] - keep) * hop:(loud[-1] + 1 + keep) * hop] if len(loud) else samples

    def clean_up(self) -> None:
        """Delete clips of an earlier run that this result doesn't use."""
        for path in self.folder.glob("*.wav"):
            if re.fullmatch(r"(test-)?[0-9a-f]{12}\.wav", path.name) and path.name not in self.used:
                path.unlink()


def place_all(items: list[dict], gaps: list[Span], voice: Voice, move: float) -> None:
    """Give every item a "start" and a "clip", or a "problem". Earlier descriptions choose first."""
    free, placed = gaps, []
    for item in items:
        if room_near(gaps, item["want"], move) < MIN_GAP:  # hopeless, so it is not sent to Timbre
            item["problem"] = why_not(item, gaps, 0.0, move, placed)
            print(f"  {clock(item['want']):>7}  NOT ADDED        {item['text']}")
            continue
        for speed in (1.0, FAST):
            clip = voice.say(item["text"], speed)
            length = len(clip) / RATE
            start = best_start(free, item["want"], length, move)
            if start is not None:
                item.update(start=start, end=start + length, speed=speed, clip=clip)
                free = cut_out(free, start, start + length)
                placed.append(item)
                print(f"  {clock(item['want']):>7}  {clock(start)} to {clock(start + length)}"
                      f"{'  fast' if speed == FAST else '      '}  {item['text']}")
                break
            # At 1.2 a clip is usually 1/1.2 as long, but it varies. The 0.85 leaves room for a clip that turns out shorter.
            if speed == 1.0 and length / FAST * 0.85 > room_near(free, item["want"], move):
                length /= FAST  # far too long for the fast speed to help, so don't ask for it
                break
        if "start" not in item:
            item["problem"] = why_not(item, gaps, length, move, placed)
            print(f"  {clock(item['want']):>7}  NOT ADDED        {item['text']}")


def mix(sound: np.ndarray, items: list[dict], lines: list[dict], background: float) -> None:
    """Lower the original sound under each description and add the voice, as loud as the dialogue. Changes `sound`."""
    dialogue = [sound[int(d["start"] * RATE):int(d["end"] * RATE)] for d in lines[:40]]
    target = speech_level(np.concatenate(dialogue)) if dialogue else 0.0
    target = min(max(target, 0.05), 0.2)  # no dialogue, or very quiet or loud dialogue: stay in a comfortable range
    fade = round(FADE * RATE)
    for item in items:
        voice = item["clip"].astype(np.float64)
        voice *= min(target / max(speech_level(item["clip"][:, None]), 1e-4), 30000 / max(np.abs(voice).max(), 1))
        at = round(item["start"] * RATE)
        a, b = max(0, at - fade), min(len(sound), at + len(voice) + fade)
        lower = np.interp(np.arange(a, b), [at - fade, at, at + len(voice), at + len(voice) + fade], [1, background, background, 1])
        piece = sound[a:b] * lower[:, None]
        piece[at - a:at - a + len(voice)] += voice[:len(sound) - at, None]
        sound[a:b] = np.clip(np.rint(piece), -32768, 32767)


# ---------------------------------------------------------------------------
# The two commands
# ---------------------------------------------------------------------------

def list_gaps(args) -> None:
    facts = look_at(args.video)
    check_picture(args.video)  # now, because a converted video would have to be listened to again
    lines = find_dialogue(args, facts)
    gaps = [g for g in free_time([(d["start"], d["end"]) for d in lines], facts["seconds"], BREATH) if g[1] - g[0] >= MIN_GAP]
    text = ("# The gaps between dialogue. Watch the video, and write what is on screen after a time. Leave a time empty to say nothing.\n"
            "# Change a time if the thing appears later in the gap. Lines that start with # are notes.\n\n")
    for a, b in gaps:
        size = f"{clock(a)} to {clock(b)}, {b - a:.1f}s, up to about {int((b - a) * CHARS_PER_SECOND)} characters"
        text += f"# {size}\n{clock(a + 0.05)}   \n\n"
        print(f"  gap  {size}")
    save_text(args.out / "gaps.txt", text)
    print(f"Saved {len(gaps)} gap(s) to {shown(args.out / 'gaps.txt')}."
          + ("" if gaps else " There is no room for audio description between the dialogue of this video."))


def add_descriptions(args) -> None:
    if args.voice not in VOICES:
        raise ValueError(f"'{args.voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not 0 <= args.move <= 10:
        raise ValueError(f"--move {args.move} is out of range. Use a number of seconds from 0 to 10.")
    if not 0 <= args.background <= 1:
        raise ValueError(f"--background {args.background} is out of range. Use a number from 0 (silent) to 1 (not lowered).")
    result, report = args.out / "described.mp4", args.out / "report.csv"
    if args.video.resolve() == result.resolve():
        raise ValueError("The video is described.mp4 in the --out folder, and it would be replaced. Choose another --out.")
    facts = look_at(args.video)
    check_picture(args.video)
    items = read_descriptions(args.descriptions, facts["seconds"])
    voice = Voice(args.out / "clips", args.voice, args.language)  # also checks that the key looks right
    lines = find_dialogue(args, facts)
    try:
        for old in (result, report):  # a result of an earlier run must never be mistaken for this one
            old.unlink(missing_ok=True)
    except PermissionError as err:
        raise ValueError(f"{Path(err.filename).name} is open in another program. Close it and run again.") from None

    gaps = free_time([(d["start"], d["end"]) for d in lines], facts["seconds"], BREATH)
    place_all(items, gaps, voice, args.move)
    voice.clean_up()
    added, left_out = [i for i in items if "start" in i], [i for i in items if "problem" in i]
    with open(report, "w", newline="", encoding="utf-8-sig") as f:  # the -sig lets Excel show Hindi
        writer = csv.writer(f)
        writer.writerow(["written_time", "added", "start", "end", "moved_s", "speed", "text", "problem"])
        for i in items:
            place = [clock(i["start"]), clock(i["end"]), round(i["start"] - i["want"], 1), i["speed"]] if "start" in i else [""] * 4
            writer.writerow([clock(i["want"]), "yes" if "start" in i else "NO", *place, i["text"], i.get("problem", "")])
    if added:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:  # Windows keeps a mapped file locked for a moment
            raw = Path(folder) / "sound.raw"
            sound = take_sound(args.video, facts, raw)
            mix(sound, added, lines, args.background)
            channels = sound.shape[1]
            del sound  # closes the file, which writes the last changes to it
            write_video(args.video, raw, channels, args.keep_original and bool(facts["channels"]), result)
    for item in left_out:
        print(f"NOT ADDED, {clock(item['want'])}: {item['problem']}.")
    if not added:
        raise ValueError(f"None of the {len(items)} description(s) fits in a gap, so no video was made. Nothing is ever placed over dialogue.")
    if facts["subtitles"] or facts["sounds"] > 1:
        print("Note: the new video has the picture and the first sound track. Other sound tracks and built-in subtitles are left out.")
    print(f"Saved {shown(result)} with {len(added)} of {len(items)} descriptions. Characters: {voice.characters}")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi into a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name, text in (("gaps", "list the gaps between the dialogue"), ("add", "speak your descriptions and add them to the video")):
        p = sub.add_parser(name, help=text)
        p.add_argument("--video", type=Path, help="your video (default: sample_video.mp4)")
        p.add_argument("--out", type=Path, default=HERE / "out/described")
        p.add_argument("--dialogue", type=Path, help="subtitles (.srt) that say when people speak, instead of asking Prisma")
        p.add_argument("--dialogue-language", default="hi-IN", help="the language spoken in the video; for a mix, like hi-IN,en-IN")
        p.add_argument("--poll", type=float, default=10, help="seconds between checks on Prisma")
        p.add_argument("--timeout", type=float, default=1800, help="seconds to wait for Prisma")
    p.add_argument("--descriptions", type=Path, help="what to say, and when (default: descriptions.txt)")
    p.add_argument("--voice", default="Harshad", help="one of the 13 voices")
    p.add_argument("--language", default="hi-IN", help="the language of the descriptions")
    p.add_argument("--move", type=float, default=2.0, help="seconds a description may move from its time to fit")
    p.add_argument("--background", type=float, default=0.3, help="how loud the original sound stays under a description, 0 to 1")
    p.add_argument("--keep-original", action="store_true", help="also keep the original sound, as a second track")
    args = parser.parse_args()

    for code in [*args.dialogue_language.split(","), getattr(args, "language", "hi-IN")]:  # Prisma takes up to 4 languages
        if not LANGUAGE_RE.match(code):
            raise ValueError(f"'{code}' is not a language code. Write it like hi-IN or en-IN.")
    if args.out.is_file():
        raise ValueError(f"--out must be a folder, but {args.out} is a file. Choose another name.")
    if args.command == "add" and not args.descriptions:
        if args.video and args.video.resolve() != HERE / "sample_video.mp4":
            raise ValueError("Add --descriptions and the name of the file with your descriptions for this video.")
        args.descriptions = HERE / "descriptions.txt"
    args.video = args.video or HERE / "sample_video.mp4"
    list_gaps(args) if args.command == "gaps" else add_descriptions(args)


if __name__ == "__main__":
    run(main)
