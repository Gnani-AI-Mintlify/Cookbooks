"""Turn a creator video's audio into Hindi SRT and VTT subtitles, plus an optional Latin-script Hinglish track.

Usage:
    python3 make_subtitles.py --audio vlog.wav --video video.json --out out/vlog
"""

from __future__ import annotations

import argparse
import json
import os
import re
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
MAX_UPLOAD_MB = 10  # direct upload limit per file; bigger files go through a presigned upload
LAST_CALL = [0.0]  # when the last Prisma or Evon call went out
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}


# ---------- Prisma Batch: upload, start, wait, fetch ----------

def pace() -> None:
    """Prisma Batch and Evon each allow about 1 request per second."""
    wait = LAST_CALL[0] + 1.1 - time.monotonic()
    if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
        time.sleep(wait)
    LAST_CALL[0] = time.monotonic()


def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Batch API call, retried on 429 and 5xx like the Timbre client."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        pace()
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
        wait = 10 * attempt
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {wait}s.")
        time.sleep(wait)


def transcribe(audio: Path, config: dict, key: str, poll: float, timeout: float) -> dict:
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
            raise ValueError(f"Prisma job {job_id} is still {status} after {timeout:.0f}s. Check it later.")
        time.sleep(poll)  # the docs ask for 10 s or more between polls
    print(f"  Prisma job {status.lower()} in {time.monotonic() - began:.0f}s")

    files = prisma("get", f"{BATCH_URL}/{job_id}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        detail = files[0].get("error_message") if files else "no files in the job"
        raise ValueError(f"Prisma could not transcribe {audio.name} ({status}): {detail}")
    return prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour


# ---------- Subtitle rules: width, splitting, line breaks, timing ----------

def width(text: str) -> int:
    """Characters a viewer sees. Devanagari combining marks (्, ं, ़) take no space of their own."""
    return sum(1 for ch in text if unicodedata.category(ch) not in ("Mn", "Me", "Cf"))


SENTENCE_RE = re.compile(r"(?<=[।?!.])\s+")
CLAUSE_RE = re.compile(r"(?<=[,;:])\s+")


def split_to_fit(text: str, limit: int) -> list[str]:
    """Cut text into pieces no wider than limit: at sentence ends first, then commas, then words."""
    if width(text) <= limit:
        return [text]
    for pattern in (SENTENCE_RE, CLAUSE_RE):
        parts = [p for p in pattern.split(text) if p.strip()]
        if len(parts) > 1:
            packed = []
            for part in parts:  # join neighbours back up while they still fit
                if packed and width(packed[-1] + " " + part) <= limit:
                    packed[-1] += " " + part
                else:
                    packed.append(part)
            return [piece for p in packed for piece in split_to_fit(p, limit)]
    words = text.split()
    if len(words) == 1:
        return [text]
    middle = min(range(1, len(words)),
                 key=lambda i: abs(width(" ".join(words[:i])) - width(" ".join(words[i:]))))
    return split_to_fit(" ".join(words[:middle]), limit) + split_to_fit(" ".join(words[middle:]), limit)


def halve(text: str) -> list[str]:
    """Cut text in two near the middle: at a sentence end if it has one, else a comma, else a space."""
    for pattern in (SENTENCE_RE, CLAUSE_RE, re.compile(r"\s+")):
        cuts = [m.start() for m in pattern.finditer(text)]
        if cuts:
            at = min(cuts, key=lambda c: abs(width(text[:c]) - width(text[c:])))
            return [text[:at].strip(), text[at:].strip()]
    return [text]


def break_lines(text: str, max_line: int) -> list[str]:
    """One line if it fits, else two: balanced, after punctuation if possible, bottom line longer."""
    if width(text) <= max_line:
        return [text]
    words = text.split()
    best, best_score = None, None
    for i in range(1, len(words)):
        top, bottom = " ".join(words[:i]), " ".join(words[i:])
        over = max(width(top) - max_line, 0) + max(width(bottom) - max_line, 0)
        score = (over * 100 + abs(width(top) - width(bottom))
                 - (16 if top[-1] in ",।?!.;:" else 0) + (3 if width(top) > width(bottom) else 0))
        if best_score is None or score < best_score:
            best, best_score = [top, bottom], score
    return best


def apply_fixes(text: str, fixes: dict[str, str]) -> str:
    """Your own corrections for words Prisma keeps mishearing. Latin words match whole words only."""
    for wrong, right in fixes.items():
        if wrong.isascii():
            text = re.sub(rf"\b{re.escape(wrong)}\b", right, text, flags=re.I)
        else:
            text = text.replace(wrong, right)
    return text


def fixes_used(segments: list[dict], fixes: dict[str, str]) -> list[str]:
    """Which of your fixes changed something, so one left over from another video is noticed: 'keys -> कीस (2x)'."""
    used = []
    text = "\n".join(" ".join((seg.get("text") or "").split()) for seg in segments)
    for wrong, right in fixes.items():
        found = len(re.findall(rf"\b{re.escape(wrong)}\b", text, re.I)) if wrong.isascii() else text.count(wrong)
        used += [f"{wrong} -> {right} ({found}x)"] if found else []
        text = apply_fixes(text, {wrong: right})
    return used


def capitalise(pieces: list[str]) -> list[str]:
    """Start each sentence with a capital: Prisma often writes 'guys, ...' or 'video ...'."""
    out, new_sentence = [], True
    for p in pieces:
        out.append(p[:1].upper() + p[1:] if new_sentence else p)
        new_sentence = p.rstrip()[-1:] in "।?!."
    return out


def segments_to_cues(segments: list[dict], rules: dict, fixes: dict[str, str]) -> list[dict]:
    """Split Prisma's segments into cues. A cue never spans two segments, so never two speakers."""
    cues = []
    for seg in segments:
        text = apply_fixes(" ".join((seg.get("text") or "").split()), fixes)
        if not text or seg.get("speaker_id", 0) < 0:
            continue
        start, end = float(seg["start_time"]), float(seg["end_time"])
        pieces = split_to_fit(text, rules["max_line"] * 2)
        # Prisma times segments, not words, so share the segment's time by visible characters.
        while True:
            total = sum(width(p) for p in pieces)
            spans, at = [], start
            for p in pieces:
                length = (end - start) * width(p) / total
                spans.append((at, at + length))
                at += length
            too_long = [i for i, (s, e) in enumerate(spans) if e - s > rules["max_duration"] and len(pieces[i].split()) > 1]
            if not too_long:
                break
            i = too_long[0]  # slow speech: cut that piece in two, at a sentence end if it has one
            pieces[i:i + 1] = halve(pieces[i])
        for p, (s, e) in zip(capitalise(pieces), spans):
            cues.append({"start": s, "end": e, "text": p, "speaker_id": seg.get("speaker_id")})
    return cues


def fix_timing(cues: list[dict], rules: dict, duration: float) -> None:
    """Keep a gap between cues, then lengthen short or fast cues into the silence that follows."""
    for i, cue in enumerate(cues):
        limit = cues[i + 1]["start"] - rules["min_gap"] if i + 1 < len(cues) else duration
        cue["end"] = min(cue["end"], limit)  # back-to-back pieces of one segment need a gap
        need = max(rules["min_duration"], width(cue["text"]) / rules["max_cps"])
        if cue["end"] - cue["start"] < need:  # too fast to read: hold it on screen longer if there's room
            cue["end"] = min(cue["start"] + need, limit, cue["start"] + rules["max_duration"])


def check_cue(lines: list[str], start: float, end: float, rules: dict) -> list[str]:
    """Rule breaks a person should look at. An empty list means the cue passes."""
    problems = []
    if len(lines) > 2:
        problems.append(f"{len(lines)} lines")
    widest = max(width(line) for line in lines)
    if widest > rules["max_line"]:
        problems.append(f"line {widest} chars")
    seconds = end - start
    cps = width(" ".join(lines)) / max(seconds, 0.001)
    if cps > rules["max_cps"] + 0.05:
        problems.append(f"{cps:.0f} chars/s")
    if seconds < rules["min_duration"] - 0.01:
        problems.append(f"{seconds:.1f} s on screen")
    return problems


# ---------- Writing SRT and VTT ----------

def clock(seconds: float, sep: str) -> str:
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{sep}{ms % 1000:03d}"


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


def write_srt(path: Path, cues: list[dict], key: str) -> None:
    blocks = [f"{n}\n{clock(c['start'], ',')} --> {clock(c['end'], ',')}\n" + "\n".join(c[key])
              for n, c in enumerate(cues, 1)]
    save_text(path, "\n\n".join(blocks) + "\n")


def write_vtt(path: Path, cues: list[dict], key: str, language: str) -> None:
    blocks = [f"{n}\n{clock(c['start'], '.')} --> {clock(c['end'], '.')}\n" + "\n".join(c[key])
              for n, c in enumerate(cues, 1)]
    save_text(path, f"WEBVTT\nKind: captions\nLanguage: {language}\n\n" + "\n\n".join(blocks) + "\n")


# ---------- Evon: the same words in Latin script (Hinglish) ----------

HINGLISH_PROMPT = (
    "You write Hinglish subtitles for an Indian creator's video. Rewrite each Hindi subtitle in Latin "
    "script, the way people type Hindi on WhatsApp and Instagram: 'aaj hum aaye hain Indore ke Sarafa Bazaar'. "
    "Transliterate, do not translate. Keep every word in the same order; add nothing and drop nothing. "
    "Words already in English stay in normal English spelling. Keep numbers, ₹ and other punctuation as they are, "
    "and write the danda (।) as a full stop. Use everyday spellings without accents: hai, hain, nahi, kya, bhi, "
    "aur, mein. Reply with JSON only: an object that maps each subtitle id to its Latin text, "
    'for example {"1": "...", "2": "..."}.'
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

    for attempt in range(1, TRIES + 1):
        pace()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.1,
                **thinking_off(),  # Evon thinks by default; transliteration doesn't need it
                response_format={"type": "json_object"},  # without it Evon sometimes closes the JSON early
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == TRIES:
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
    try:
        data, _ = json.JSONDecoder().raw_decode(reply, reply.find("{"))
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None
    return data if isinstance(data, dict) else {}


def latin_problem(hindi: str, latin: str) -> str | None:
    """Why a Hinglish line can't be trusted, or None. Catches leftover Devanagari and dropped words."""
    if not latin.strip():
        return "empty"
    if any("ऀ" <= ch <= "ॿ" and ch != "।" for ch in latin):
        return "still has Devanagari"
    if not 0.6 <= len(latin.split()) / max(len(hindi.split()), 1) <= 1.6:
        return "word count differs from the Hindi"
    return None


def to_hinglish(llm, usage: dict, texts: list[str], cache: dict, batch: int, spellings: dict[str, str],
                save=lambda: None) -> dict[str, str]:
    """Latin text for every Hindi cue. Saved lines come from the cache; failures retry once.

    save() runs after every reply, so an error part-way keeps the lines already done."""
    system = HINGLISH_PROMPT
    if spellings:  # the creator's own spellings for names, dishes and places
        system += " Always spell these words this way: " + ", ".join(f"{hi} = {la}" for hi, la in spellings.items()) + "."
    todo = [t for t in dict.fromkeys(texts) if t not in cache]
    for attempt in (1, 2):
        for i in range(0, len(todo), batch):
            chunk = todo[i:i + batch]
            ids = {str(n): t for n, t in enumerate(chunk, 1)}
            reply = ask_evon(llm, usage, system, json.dumps(ids, ensure_ascii=False))
            for n, hindi in ids.items():
                latin = " ".join(str(reply.get(n, "")).split())
                if not latin_problem(hindi, latin) or attempt == 2:
                    cache[hindi] = latin
            save()
        todo = [t for t in todo if t not in cache]
        if not todo:
            break
        print(f"  {len(todo)} Hinglish line(s) did not check out; asking Evon once more")
    return cache


# ---------- Main ----------

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--audio", type=Path, default=HERE / "vlog.wav", help="the video's audio, or the video itself if under 10 MB")
    parser.add_argument("--video", type=Path, default=HERE / "video.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/vlog")
    parser.add_argument("--max-line", type=int, default=42, help="visible characters per line (2 lines per cue)")
    parser.add_argument("--max-cps", type=float, default=17, help="reading speed: visible characters per second")
    parser.add_argument("--min-duration", type=float, default=1.0)
    parser.add_argument("--max-duration", type=float, default=7.0)
    parser.add_argument("--prisma-json", type=Path, help="reuse a saved prisma_transcript.json, skip Prisma")
    parser.add_argument("--no-hinglish", action="store_true", help="skip Evon: Hindi subtitles only")
    parser.add_argument("--poll", type=float, default=10, help="seconds between status checks")
    parser.add_argument("--timeout", type=float, default=900, help="give up waiting after this many seconds")
    args = parser.parse_args()
    rules = {"max_line": args.max_line, "max_cps": args.max_cps, "min_duration": args.min_duration,
             "max_duration": args.max_duration, "min_gap": 0.083}  # 2 frames at 24 fps between cues

    # 1. Check everything before uploading, so a mistake costs nothing.
    video = json.loads(args.video.read_text(encoding="utf-8"))
    if not args.prisma_json:
        if args.audio.suffix.lower() not in AUDIO_TYPES:
            raise ValueError(f"{args.audio.name}: Prisma Batch takes {', '.join(sorted(AUDIO_TYPES))}.")
        if args.audio.stat().st_size > MAX_UPLOAD_MB * 1024 * 1024:
            raise ValueError(f"{args.audio.name} is over {MAX_UPLOAD_MB} MB. Extract mono mp3 audio first "
                             "(see the README).")
    topic = video.get("topic", "")
    if topic and not 30 <= len(topic) <= 1600:
        raise ValueError("Prisma takes a topic of 30 to 1,600 characters.")
    if len(video.get("keyterms", [])) > 200:
        raise ValueError("Prisma takes at most 200 keyterms.")

    key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
    llm, usage = None, {"calls": 0, "tokens": 0}
    if not args.no_hinglish:
        llm_key = llm_api_key()
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-hinglish.")
        import logging

        from openai import OpenAI

        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    # 2. Prisma Batch: timed segments, English words in Latin, numbers as digits.
    config = {
        "model": STT_MODEL,
        "language_code": video.get("language_code", "hi-IN,en-IN"),  # up to 4 hints
        "format": "transcribe",  # digits and ₹ read faster on screen than spelled-out numbers
        "with_diarization": video.get("speakers", 1) > 1,  # a speaker change always starts a new cue
        "num_speakers": max(video.get("speakers", 1), 1),
    }
    if topic:
        config["topic"] = topic  # what the video is about
    if video.get("keyterms"):
        config["keyterms"] = video["keyterms"]  # places, dishes and names Prisma should spell right
    args.out.mkdir(parents=True, exist_ok=True)
    if args.prisma_json:
        doc = json.loads(args.prisma_json.read_text(encoding="utf-8"))
        print(f"  Reusing {args.prisma_json.name}, no Prisma request")
    else:
        doc = transcribe(args.audio, config, key, args.poll, args.timeout)
        (args.out / "prisma_transcript.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    segments = sorted(doc.get("segments", []), key=lambda s: s["start_time"])
    if not any((s.get("text") or "").strip() for s in segments):
        raise ValueError("Prisma found no speech in the recording.")
    duration = float(doc.get("duration_seconds") or segments[-1]["end_time"])

    # 3. Segments become cues that follow the rules.
    cues = segments_to_cues(segments, rules, video.get("fixes", {}))
    used = fixes_used(segments, video.get("fixes", {}))
    if used:
        print(f"  Words changed by \"fixes\" in {args.video.name}: {', '.join(used)}")
    fix_timing(cues, rules, duration)
    for cue in cues:
        cue["hi"] = break_lines(cue["text"], rules["max_line"])

    # 4. Evon: a Latin-script Hinglish track with the same cue times.
    if llm:
        cache_path = args.out / "hinglish.json"  # re-runs only pay for new or changed lines
        spellings = video.get("spellings", {})
        saved = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
        cache = saved.get("lines", {}) if saved.get("spellings") == spellings else {}  # new spellings: start fresh

        def save() -> None:
            cache_path.write_text(json.dumps({"spellings": spellings, "lines": cache}, ensure_ascii=False, indent=2),
                                  encoding="utf-8")

        to_hinglish(llm, usage, [c["text"] for c in cues], cache, batch=30, spellings=spellings, save=save)
        for cue in cues:
            latin = cache.get(cue["text"], "")
            cue["latin"] = latin[:1].upper() + latin[1:]
            cue["latin_lines"] = break_lines(cue["latin"], rules["max_line"])

    # 5. Check every cue, print it, write the files and a report.
    flagged = []
    for n, cue in enumerate(cues, 1):
        cue["problems"] = check_cue(cue["hi"], cue["start"], cue["end"], rules)
        if llm:
            why = latin_problem(cue["text"], cue["latin"])
            cue["problems"] += ([f"Hinglish {why}"] if why else [])
            cue["problems"] += [f"Hinglish {p}" for p in check_cue(cue["latin_lines"], cue["start"], cue["end"], rules)]
        cps = width(cue["text"]) / (cue["end"] - cue["start"])
        mark = "  CHECK: " + "; ".join(cue["problems"]) if cue["problems"] else ""
        print(f"  {n:03d}  {clock(cue['start'], ',')}  {cue['end'] - cue['start']:4.1f} s  {cps:4.1f} cps  "
              f"{' / '.join(cue['hi'])}{mark}")
        if llm:
            print(f"{'':37}{' / '.join(cue['latin_lines'])}")
        if cue["problems"]:
            flagged.append(n)

    made = ["subtitles.hi.srt", "subtitles.hi.vtt"]
    write_srt(args.out / made[0], cues, "hi")
    write_vtt(args.out / made[1], cues, "hi", "hi")
    if llm:
        made += ["subtitles.hi-Latn.srt", "subtitles.hi-Latn.vtt"]
        write_srt(args.out / made[2], cues, "latin_lines")
        write_vtt(args.out / made[3], cues, "latin_lines", "hi-Latn")
    keep = ("start", "end", "speaker_id", "text", "hi", "latin", "latin_lines", "problems")
    (args.out / "cues.json").write_text(json.dumps({"rules": rules, "cues": [{k: c[k] for k in keep if k in c} for c in cues]},
                                                   ensure_ascii=False, indent=2), encoding="utf-8")
    report = [f"# Subtitle check: {video.get('title', args.audio.name)}", "",
              f"{len(cues)} cues over {duration:.1f} s. Rules: {rules['max_line']} characters a line, 2 lines, "
              f"{rules['max_cps']:g} characters a second, {rules['min_duration']:g} to {rules['max_duration']:g} s on screen.", ""]
    if used:
        report += [f"Words changed by `fixes` in {args.video.name}: {', '.join(used)}.", ""]
    if flagged:
        report += ["Watch these cues against the video before you publish:", "", "| # | Time | Text | Check |", "|---|---|---|---|"]
        report += [f"| {n} | {clock(cues[n - 1]['start'], ',')} | {cues[n - 1]['text']} | {'; '.join(cues[n - 1]['problems'])} |"
                   for n in flagged]
    else:
        report.append("Every cue passes. Cue times inside a Prisma segment are shared out by length, so still "
                      "watch the file once against the video.")
    (args.out / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    made += ["cues.json", "report.md"]

    prisma_seconds = 0 if args.prisma_json else duration
    print(f"Saved {', '.join(made)} to {args.out}. {len(cues)} cues, {len(flagged)} to check. "
          f"Prisma audio: {prisma_seconds:.1f} s. Evon: {usage['calls']} call(s), {usage['tokens']} tokens. "
          "Billable characters: 0")


if __name__ == "__main__":
    run(main)
