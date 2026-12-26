"""Turn an hour-long hybrid meeting recording into a speaker-attributed transcript, chapters and captions.

Usage:
    python3 hybrid_transcript.py --audio review.wav --team team.json --out out/review
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import time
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

# This script doesn't speak, but it keeps the shared blocks so sync_tags.py keeps run() and the
# key checks the same as every other cookbook.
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

BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
AUDIO_TYPES = {".aac", ".amr", ".flac", ".m4a", ".mp3", ".mp4", ".ogg", ".opus", ".wav", ".webm"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # Prisma Batch direct upload limit per file
TARGET_BYTES = 9.5 * 1024 * 1024  # leave room for the Ogg container
MIN_KBPS, MAX_KBPS = 12, 24  # Opus speech stays clear at 12 kbps; above 24 adds nothing for speech-to-text
MAX_HOURS = 4  # Prisma Batch limit per file
LAST_CALL = [0.0]  # when the last Batch call went out
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
# How people introduce themselves: a cue right before the name ("मैं Kavya", "this is Kavya") or right after it ("Kavya here").
CUE_BEFORE = re.compile(r"(?:^|[\s,.।!?])(?:मैं|(?<!the )main|mai|i['’]?m|i am|this is|my name(?: is|['’]s)|मेरा नाम|mera naam|myself)[\s,:–-]+"
                        r"(?:(?:हूँ|हूं|hoon|is|है|hai)\s+)?(?:(?:यहाँ|यहां|yahan)\s+)?(?:\S+\s+(?:office\s+)?(?:से|se)\s+)?"
                        r"(?:(?:बोल|bol) \S+ (?:हूँ|हूं|hoon)\s+)?$", re.I)
CUE_AFTER = re.compile(r"^\s+(?:हूँ|हूं|hoon|(?:बोल|bol) (?:रहा|रही|raha|rahi)(?!\s+(?:है|हैं|थ|हो|hai|tha|thi|ho\b))|speaking|this side"
                       r"|(?:from (?:\S+ ){1,3})?here(?=\s*(?:$|[,.।!]|from\b|से)))", re.I)
# "मैं Kavya को भेज दूँगा" and "I'm Kavya's manager" talk about Kavya: the word after the name shows it.
NOT_INTRO = re.compile(r"^\s*(?:['’]s\b|\?|(?:(?:जी|ji)\s+)?(?:को|से|का|की|के|ने|पर|वाल\S*|"
                       r"ko|se|ka|ki|ke|ne)(?=[\s,.।!?]|$))", re.I)


# ---------- Step 1: shrink the recording so an hour fits one upload ----------

def probe_seconds(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        raise ValueError(f"ffprobe could not read {path.name}. Is it an audio or video file?") from None


def prepare_upload(audio: Path, out_dir: Path) -> tuple[Path, float]:
    """Return a file Prisma Batch accepts in one direct upload, and the recording's length.

    A 60-minute meeting recorded at 48 kHz stereo is about 650 MB. Mono 16 kHz Opus at 12 to 24 kbps
    keeps the voices clear for speech-to-text and fits up to about 1 h 45 min in 10 MB.
    """
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        if audio.stat().st_size <= MAX_UPLOAD_BYTES:  # small enough already: send it as it is
            print(f"  ffmpeg not found; {audio.name} is under 10 MB, so it goes up unchanged")
            return audio, 0.0
        raise ValueError(f"{audio.name} is over 10 MB. Install ffmpeg so the script can shrink it "
                         "(macOS: brew install ffmpeg; Ubuntu: sudo apt install ffmpeg; Windows: winget install Gyan.FFmpeg).")
    seconds = probe_seconds(audio)
    if seconds > MAX_HOURS * 3600:
        raise ValueError(f"{audio.name} is {seconds / 3600:.1f} h long. Prisma Batch takes up to {MAX_HOURS} h per file.")
    kbps = min(MAX_KBPS, int(TARGET_BYTES * 8 / seconds / 1000))
    if kbps < MIN_KBPS:
        raise ValueError(f"{audio.name} is {seconds / 60:.0f} min long: too long to fit 10 MB at {MIN_KBPS} kbps. "
                         "Split it at a break (ffmpeg -ss/-t) and transcribe each part.")
    out_dir.mkdir(parents=True, exist_ok=True)
    upload = out_dir / "upload.ogg"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(audio), "-vn", "-ac", "1", "-ar", "16000",
                    "-c:a", "libopus", "-b:a", f"{kbps}k", "-application", "voip", str(upload)], check=True)
    size = upload.stat().st_size
    if size > MAX_UPLOAD_BYTES:
        raise ValueError(f"{upload.name} came out at {size / 1e6:.1f} MB, over the 10 MB upload limit.")
    print(f"  {audio.name}: {seconds / 60:.1f} min, {audio.stat().st_size / 1e6:.1f} MB "
          f"-> {upload.name} at {kbps} kbps, {size / 1e6:.2f} MB")
    return upload, seconds


# ---------- Step 2: Prisma Batch, one job per meeting ----------

def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Batch API call, retried on 429 and 5xx like the Timbre client."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_CALL[0] = time.monotonic()
        try:
            response = getattr(requests, method)(url, headers=headers, timeout=300, **kwargs)
        except requests.RequestException as err:
            raise ValueError(f"Could not reach Prisma: {err.__class__.__name__}") from None
        if response.status_code in (200, 201, 202):
            return response.json()
        if response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"Prisma returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        wait = 10 * attempt
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {wait}s.")
        time.sleep(wait)


def transcribe_meeting(audio: Path, config: dict, key: str, poll: float, timeout: float) -> dict:
    """Send one recording to Prisma Batch and return its transcript document."""
    with open(audio, "rb") as f:
        job = prisma("post", BATCH_URL, key, files=[
            ("config", (None, json.dumps(config), "application/json")),
            ("files", (audio.name, f.read())),  # the extension tells Prisma the format
        ])
    job_id = job["job_id"]
    prisma("post", f"{BATCH_URL}/{job_id}/start", key)  # a job does nothing until it is started
    print(f"  Prisma job {job_id} started")

    began = time.monotonic()
    while True:
        status = prisma("get", f"{BATCH_URL}/{job_id}", key)["status"]
        if status in DONE:
            break
        if time.monotonic() - began > timeout:
            raise ValueError(f"Prisma job {job_id} is still {status} after {timeout:.0f}s. "
                             "Re-run later with --job-id to collect it.")
        time.sleep(poll)  # the docs ask for 10 s or more between polls
    print(f"  Prisma job {status.lower()} in {time.monotonic() - began:.0f}s")
    return fetch_transcript(job_id, key, status, audio.name)


def fetch_transcript(job_id: str, key: str, status: str, name: str) -> dict:
    files = prisma("get", f"{BATCH_URL}/{job_id}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        detail = files[0].get("error_message") if files else "no files in the job"
        raise ValueError(f"Prisma could not transcribe {name} ({status}): {detail}")
    return prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour


def to_turns(segments: list[dict]) -> list[dict]:
    """Join back-to-back segments from the same speaker into one turn. Drops no-speech segments."""
    turns = []
    for seg in segments:
        text = (seg.get("text") or "").strip()
        if not text or seg.get("speaker_id", -1) < 0:
            continue
        if turns and turns[-1]["speaker_id"] == seg["speaker_id"]:
            turns[-1]["text"] += " " + text
            turns[-1]["end"] = seg["end_time"]
        else:
            turns.append({"speaker_id": seg["speaker_id"], "start": seg["start_time"],
                          "end": seg["end_time"], "text": text})
    return turns


def stamp(seconds: float, hours: bool = False) -> str:
    h, rest = divmod(int(seconds), 3600)
    return f"{h}:{rest // 60:02d}:{rest % 60:02d}" if hours or h else f"{rest // 60:02d}:{rest % 60:02d}"


# ---------- Step 3: names from the round of introductions ----------

def spellings(member: dict) -> list[str]:
    return [member["name"], *member.get("aliases", [])]


def find_name(text: str, spelling: str) -> int:
    """Where a name starts in the text, or -1. Aliases cover names Prisma writes in Devanagari (मीनाक्षी)."""
    if spelling.isascii():
        hit = re.search(rf"\b{re.escape(spelling)}\b", text, re.I)
        return hit.start() if hit else -1
    return text.find(spelling)


def with_someone(after: str, others: list[str]) -> bool:
    """True for 'मैं Kavya और Imran को भेज दूँगा', but not for 'मैं Priya और Arjun मेरे साथ हैं' or 'मैं Kavya और मैं Pune से'."""
    second = re.match(r"\s*(?:और|aur|and)\s+(.*)", after, re.I | re.S)
    if not second or not any(second[1].lower().startswith(name.lower()) for name in others):
        return False
    return not re.search(r"मेरे साथ|mere saath|with me|यहाँ|यहां|room|\bhere\b", second[1][:60], re.I)


def is_intro(text: str, at: int, spelling: str, others: list[str] = ()) -> bool:
    """'मैं Imran, Hyderabad से', 'this is Kavya', 'Arjun here': the cue touches the name.

    'Kavya, मैं numbers share करता हूँ' has a cue too, but it is someone else talking to Kavya."""
    before, after = text[:at], text[at + len(spelling):]
    if NOT_INTRO.search(after) or with_someone(after, others):
        return False
    return bool(CUE_BEFORE.search(before) or CUE_AFTER.search(after))


def intro_at(text: str, spelling: str, others: list[str] = ()) -> int:
    """Where someone introduces themselves by this name near the start of a turn, or -1. others: the rest of the team."""
    at = find_name(text, spelling)
    while 0 <= at < 80:
        if is_intro(text, at, spelling, others):
            return at
        rest = find_name(text[at + len(spelling):], spelling)
        at = at + len(spelling) + rest if rest >= 0 else -1
    return -1


def name_speakers(turns: list[dict], members: list[dict]) -> tuple[dict[int, str], dict[int, str]]:
    """Put names on Prisma's speaker numbers.

    Hybrid meetings start with a round of 'who is on the call', so a speaker who says
    'मैं Imran' is Imran (+3). Later, 'Arjun, numbers बताओ' means the next voice is
    probably Arjun (+1) and the person who said it is not (-2).
    """
    score: dict[int, dict[str, int]] = {t["speaker_id"]: {m["name"]: 0 for m in members} for t in turns}
    for i, turn in enumerate(turns):
        hits = []  # (position, name, spelling) for each attendee named in this turn
        for m in members:
            found = [(find_name(turn["text"], s), m["name"], s) for s in spellings(m)]
            found = [h for h in found if h[0] >= 0]
            if found:
                hits.append(min(found))
        addressed, introduced = [], False
        for at, name, spelling in sorted(hits):
            # People introduce themselves near the start of their turn, and only once per turn.
            member = next(m for m in members if m["name"] == name)
            others = [s for m in members if m["name"] != name for s in spellings(m)]
            if not introduced and any(intro_at(turn["text"], s, others) >= 0 for s in spellings(member)):
                score[turn["speaker_id"]][name] += 3
                introduced = True
            else:
                score[turn["speaker_id"]][name] -= 2
                addressed.append(name)
        if len(addressed) == 1 and i + 1 < len(turns) and turns[i + 1]["speaker_id"] != turn["speaker_id"]:
            score[turns[i + 1]["speaker_id"]][addressed[0]] += 1
    names, why, unclear = {}, {}, set()
    pairs = sorted(((s, spk, name) for spk, row in score.items() for name, s in row.items() if s > 0), reverse=True)
    for s, spk, name in pairs:  # strongest evidence first, each name used once
        if spk in names or name in names.values() or spk in unclear or name in unclear:
            continue
        rivals = [(spk2, name2) for s2, spk2, name2 in pairs if s2 == s and (spk2 == spk) != (name2 == name)
                  and spk2 not in names and name2 not in names.values()]
        if rivals:  # equal evidence, such as two people for one name: leave them for you to fill in
            unclear.update((spk, name), *rivals)
            continue
        names[spk] = name
        why[spk] = "introduced themselves" if s >= 3 else f"answered when addressed by name ({s}x)"
    left_spk = [spk for spk in score if spk not in names]
    left_names = [m["name"] for m in members if m["name"] not in names.values()]
    if len(left_spk) == 1 and len(left_names) == 1 and score[left_spk[0]][left_names[0]] >= -2:
        names[left_spk[0]], why[left_spk[0]] = left_names[0], "the only attendee left"
    return names, why


# ---------- Step 4: chapters with Evon, so an hour is easy to navigate ----------

CHAPTER_PROMPT = (
    "You split a meeting transcript into chapters so people can jump to the part they need. "
    "The transcript mixes Hindi and English. Start a chapter at the opening (introductions, small talk) "
    "and a new one each time the meeting moves to a new topic or agenda item. A topic usually runs over "
    "several turns and speakers, so a reply, a question or a follow-up stays in the current chapter.{length} "
    "Never more than 15 chapters. "
    "Titles are 2 to 6 words in {language}, keeping product and tech words as the team said them. "
    'Reply with JSON only, with each start copied from the [mm:ss] of the line where the chapter begins, like: '
    '{{"chapters": [{{"start": "00:00", "title": "Introductions"}}, {{"start": "04:12", "title": "Q3 sales numbers"}}]}}'
)
LONG_MEETING = " In a long meeting, keep chapters at least 3 minutes long; merge small side topics into their neighbours."


def compact(turns: list[dict], label, limit: int = 40000) -> str:
    """The transcript for Evon, trimmed so an hour-long meeting stays well inside one request."""
    width = 400
    while True:
        lines = [f"[{stamp(t['start'])}] {label(t)}: {t['text'][:width]}" for t in turns]
        text = "\n".join(lines)
        if len(text) <= limit or width <= 80:
            return text[:limit]
        width = int(width * 0.7)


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

    for attempt in range(1, TRIES + 1):
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.1,
                **thinking_off(),  # Evon thinks by default; chapter titles don't need it
                response_format={"type": "json_object"},  # keeps the reply a single, complete JSON object
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == TRIES:  # Evon allows about 1 request per second, so a quick retry usually works
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {TRIES} tries. Try again in a minute.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    reply = response.choices[0].message.content or ""
    start = reply.find("{")
    try:
        return json.JSONDecoder().raw_decode(reply, start)[0] if start >= 0 else {}
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None


def parse_stamp(value: str) -> float | None:
    parts = re.findall(r"\d+", str(value))
    if not 2 <= len(parts) <= 3:
        return None
    seconds = 0
    for p in parts:
        seconds = seconds * 60 + int(p)
    return float(seconds)


def make_chapters(reply: dict, turns: list[dict]) -> list[dict]:
    """Keep Evon's chapters honest: snap each start to a real turn, sort, drop repeats, start at 0."""
    starts = [t["start"] for t in turns]
    chapters = {}
    for ch in reply.get("chapters", []) if isinstance(reply.get("chapters"), list) else []:
        at, title = parse_stamp(ch.get("start", "")), str(ch.get("title", "")).strip()[:60]
        if at is None or not title:
            continue
        index = min(range(len(starts)), key=lambda i: abs(starts[i] - at))
        chapters.setdefault(index, title)
    if not chapters:
        return []
    ordered = sorted(chapters.items())
    if ordered[0][0] != 0:
        ordered.insert(0, (0, "Opening"))  # everything before Evon's first chapter
    return [{"turn": i, "start": starts[i], "title": title} for i, title in ordered]


# ---------- Step 5: write the files ----------

def vtt_time(seconds: float) -> str:
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def write_vtt(path: Path, segments: list[dict], speaker_of) -> int:
    """WebVTT captions with a <v Name> voice span per cue, split so no cue runs longer than about 6 s."""
    lines, cues = ["WEBVTT", ""], 0
    for seg in segments:
        text = (seg.get("text") or "").strip()
        if not text or seg.get("speaker_id", -1) < 0:
            continue
        words = text.split()
        start, end = float(seg["start_time"]), float(seg["end_time"])
        pieces = max(1, round((end - start) / 6), -(-len(text) // 84))
        per = -(-len(words) // pieces)
        chunks = [words[i:i + per] for i in range(0, len(words), per)]
        total = sum(len(" ".join(c)) for c in chunks)
        at = start
        for chunk in chunks:
            piece = " ".join(chunk)
            stop = at + (end - start) * len(piece) / total
            safe = piece.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            cues += 1
            lines += [str(cues), f"{vtt_time(at)} --> {vtt_time(stop)}", f"<v {speaker_of(seg['speaker_id'])}>{safe}", ""]
            at = stop
    save_text(path, "\n".join(lines))
    return cues


def talk_time(turns: list[dict], members: list[dict]) -> list[dict]:
    """Seconds, share and turns per speaker. Hybrid meetings often drown out the people on the call."""
    where = {m["name"]: m.get("where", "") for m in members}
    rows: dict[str, dict] = {}
    for t in turns:
        row = rows.setdefault(t["speaker"], {"speaker": t["speaker"], "where": where.get(t["speaker"], "unknown"),
                                             "seconds": 0.0, "turns": 0})
        row["seconds"] += t["end"] - t["start"]
        row["turns"] += 1
    total = sum(r["seconds"] for r in rows.values()) or 1
    for r in rows.values():
        r["share"] = f"{100 * r['seconds'] / total:.0f}%"
        r["seconds"] = round(r["seconds"], 1)
    return sorted(rows.values(), key=lambda r: -r["seconds"])


def by_location(stats: list[dict]) -> str:
    """'room 52%, remote 48%': is the call side getting heard?"""
    total = sum(r["seconds"] for r in stats) or 1
    share: dict[str, float] = {}
    for r in stats:
        share[r["where"] or "unknown"] = share.get(r["where"] or "unknown", 0) + r["seconds"]
    return ", ".join(f"{where} {100 * sec / total:.0f}%" for where, sec in sorted(share.items(), key=lambda x: -x[1]))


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


def write_transcript(path: Path, team: dict, turns: list[dict], chapters: list[dict], stats: list[dict],
                     duration: float) -> None:
    hours = duration >= 3600
    lines = [f"# {team.get('meeting', 'Meeting')}", "",
             f"Recording: {stamp(duration, hours)}. Transcribed by Prisma with speaker labels. "
             "Check names and wording against the recording before you share it.", "", "## Attendees", ""]
    for m in team["members"]:
        lines.append(f"- {m['name']} ({m.get('where', '')}{', ' + m['city'] if m.get('city') else ''})")
    lines += ["", "## Talk time", "", "| Speaker | Where | Time | Share | Turns |", "|---|---|---|---|---|"]
    lines += [f"| {r['speaker']} | {r['where']} | {stamp(r['seconds'])} | {r['share']} | {r['turns']} |" for r in stats]
    lines += ["", f"By location: {by_location(stats)}."]
    if chapters:
        lines += ["", "## Chapters", ""]
        lines += [f"- [{stamp(c['start'], hours)}] {c['title']}" for c in chapters]
    starts = {c["turn"]: c["title"] for c in chapters}
    lines += ["", "## Transcript"]
    for i, t in enumerate(turns):
        if i in starts:
            lines += ["", f"### {starts[i]}"]
        lines += ["", f"**[{stamp(t['start'], hours)}] {t['speaker']}:** {t['text']}"]
    save_text(path, "\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--audio", type=Path, default=HERE / "review.wav")
    parser.add_argument("--team", type=Path, default=HERE / "team.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/review")
    parser.add_argument("--names", type=Path, help="an edited speakers.json from an earlier run: fixes names for free")
    parser.add_argument("--format", default="codemix", choices=["codemix", "transcribe", "verbatim"],
                        help="codemix keeps English words in Latin script, as the team said them")
    parser.add_argument("--chapter-language", default="English")
    parser.add_argument("--prisma-json", type=Path, help="reuse a saved prisma_transcript.json, skip Prisma")
    parser.add_argument("--job-id", help="collect a Prisma job that finished after --timeout, skip the upload")
    parser.add_argument("--no-llm", action="store_true", help="skip Evon: no chapters")
    parser.add_argument("--poll", type=float, default=15, help="seconds between status checks")
    parser.add_argument("--timeout", type=float, default=3600, help="give up waiting after this many seconds")
    args = parser.parse_args()

    # 1. Check everything before uploading, so a mistake costs nothing.
    team = json.loads(args.team.read_text(encoding="utf-8"))
    members = team["members"]
    if not 1 <= len(members) <= 8:
        raise ValueError("List 1 to 8 attendees in the team file (Prisma tells apart up to 8 voices).")
    if any("\n" in m["name"] or "<|" in m["name"] or "|>" in m["name"] for m in members):
        raise ValueError("Attendee names must be one line each, without '<|' or '|>'.")
    speaker_names = [m["name"] for m in members][:4]  # Prisma takes up to 4; list hard-to-spell names first
    fixed = json.loads(args.names.read_text(encoding="utf-8")) if args.names else None
    key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
    llm, usage = None, {"calls": 0, "tokens": 0}
    if not args.no_llm:
        llm_key = llm_api_key()
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI

        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    # 2. Prisma Batch: one diarized, code-mixed transcript for the whole meeting.
    config = {
        "model": STT_MODEL,
        "language_code": team.get("language_code", "hi-IN,en-IN"),  # up to 4 hints
        "format": args.format,
        "with_diarization": True,  # fail the file if diarization fails, instead of one long speaker
        "num_speakers": max(len(members), 2),  # an upper bound (up to 8), not a target
        "speaker_names": speaker_names,  # helps Prisma spell the names people say out loud
    }
    if args.prisma_json:
        doc = json.loads(args.prisma_json.read_text(encoding="utf-8"))
        print(f"  Reusing {args.prisma_json.name}, no Prisma request")
    elif args.job_id:
        doc = fetch_transcript(args.job_id, key, "COMPLETED", args.job_id)
    else:
        if args.audio.suffix.lower() not in AUDIO_TYPES:
            raise ValueError(f"{args.audio.name}: use one of {', '.join(sorted(AUDIO_TYPES))}.")
        upload, _ = prepare_upload(args.audio, args.out)
        doc = transcribe_meeting(upload, config, key, args.poll, args.timeout)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "prisma_transcript.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    segments = doc.get("segments", [])
    turns = to_turns(segments)
    if not turns:
        raise ValueError("Prisma found no speech in the recording.")
    duration = float(doc.get("duration_seconds") or turns[-1]["end"])

    # 3. Who is who: Prisma's speaker numbers, then names from introductions, or your edited speakers.json.
    labels: dict[int, str] = {}
    for t in turns:
        labels.setdefault(t["speaker_id"], f"Speaker {len(labels) + 1}")
    if fixed:
        names = {s["prisma_speaker_id"]: s["name"] for s in fixed if s.get("name")}
        why = {spk: "set in " + args.names.name for spk in names}
    else:
        names, why = name_speakers(turns, members)
    for t in turns:
        t["speaker"] = names.get(t["speaker_id"], labels[t["speaker_id"]])
    for spk, label in labels.items():
        print(f"  {label} = {names.get(spk, 'not named')} ({why.get(spk, 'no evidence: set it in speakers.json')})")

    # 4. Chapters.
    chapters = []
    if llm:
        length = LONG_MEETING if duration > 1200 else ""
        reply = ask_evon(llm, usage, CHAPTER_PROMPT.format(length=length, language=args.chapter_language),
                         compact(turns, lambda t: t["speaker"]))
        chapters = make_chapters(reply, turns)

    # 5. Files.
    stats = talk_time(turns, members)
    speakers = [{"prisma_speaker_id": spk, "label": label, "name": names.get(spk), "why": why.get(spk)}
                for spk, label in labels.items()]
    speakers_path, speakers_text = args.out / "speakers.json", json.dumps(speakers, ensure_ascii=False, indent=2)
    if args.names and speakers_path.exists() and args.names.resolve() == speakers_path.resolve():
        speakers_path.write_text(speakers_text, encoding="utf-8")  # your names, still yours: a later run without --names keeps them
    else:
        save_text(speakers_path, speakers_text)
    (args.out / "transcript.json").write_text(json.dumps({"meeting": team.get("meeting"), "duration_seconds": duration,
                                                         "speakers": speakers, "chapters": chapters, "talk_time": stats,
                                                         "turns": turns}, ensure_ascii=False, indent=2), encoding="utf-8")
    write_transcript(args.out / "transcript.md", team, turns, chapters, stats, duration)
    cues = write_vtt(args.out / "captions.vtt", segments, lambda spk: names.get(spk, labels.get(spk, "Speaker")))
    with open(args.out / "talk_time.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["speaker", "where", "seconds", "share", "turns"])
        writer.writeheader()
        writer.writerows(stats)

    chapter_at = {c["turn"]: c["title"] for c in chapters}
    for i, t in enumerate(turns):
        if i in chapter_at:
            print(f"  -- {chapter_at[i]}")
        print(f"  {stamp(t['start'])}  {t['speaker']:<10} {t['text'][:64]}")
    for r in stats:
        print(f"  talk time  {r['speaker']:<10} {r['where']:<7} {r['seconds']:6.1f} s  {r['share']:>4}  {r['turns']} turn(s)")
    print(f"  by location: {by_location(stats)}")
    prisma_seconds = 0 if (args.prisma_json or args.job_id) else duration
    print(f"Saved transcript.md, captions.vtt ({cues} cues), talk_time.csv, speakers.json, transcript.json to {args.out}. "
          f"Prisma audio: {prisma_seconds:.1f} s. Evon: {usage['calls']} call(s), {usage['tokens']} tokens. "
          "Billable characters: 0")


if __name__ == "__main__":
    run(main)
