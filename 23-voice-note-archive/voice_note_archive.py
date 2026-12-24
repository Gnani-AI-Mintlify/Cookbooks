"""Turn a WhatsApp chat export into a searchable voice-note archive: transcripts in any Indian language, in SQLite.

Usage:
    python3 voice_note_archive.py index --export sample_export --db out/archive.db
    python3 voice_note_archive.py search "payment" --db out/archive.db
    python3 voice_note_archive.py search "स्टॉक" --translate
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import time
from collections import Counter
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

STT_URL = "https://api.vachana.ai/stt/v3"
BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
REST_MAX_SECONDS = 29.5  # Prisma REST takes up to 30 s; longer notes go to Prisma Batch
AUDIO_TYPES = {".aac", ".amr", ".flac", ".m4a", ".mp3", ".mp4", ".ogg", ".opus", ".wav", ".webm"}
EVON_TRIES = 6  # Evon answers 429 while another request on the same key is running
LAST_CALL = [0.0]  # when the last Prisma call went out
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
LANGUAGES = {"hi-IN": "Hindi", "en-IN": "English", "bn-IN": "Bengali", "gu-IN": "Gujarati", "kn-IN": "Kannada",
             "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "ta-IN": "Tamil", "te-IN": "Telugu"}

# One line of _chat.txt. iPhone: "[18/11/26, 9:14:03 AM] Ramesh: <attached: 00000001-AUDIO-....opus>"
# Android: "18/11/26, 9:14 am - Ramesh: PTT-20261118-WA0001.opus (file attached)"
IOS_LINE = re.compile(r"^\[(\d{1,2}/\d{1,2}/\d{2,4}),? (\d{1,2}:\d{2}(?::\d{2})?)(?: ?([ap])\.?m\.?)?\] ([^:]+): (.*)$", re.I)
ANDROID_LINE = re.compile(r"^(\d{1,2}/\d{1,2}/\d{2,4}),? (\d{1,2}:\d{2}(?::\d{2})?)(?: ?([ap])\.?m\.?)? - ([^:]+): (.*)$", re.I)
ATTACHED = re.compile(r"<attached: ([^>]+)>|^(\S+\.\w+) \(file attached\)")


# ---------- 1. Read the export ----------

def parse_chat(folder: Path, month_first: bool) -> dict[str, dict]:
    """Map each attached file name to its sender and time, from the export's chat text."""
    chats = sorted(folder.glob("_chat.txt")) or sorted(folder.glob("WhatsApp Chat*.txt"))
    if not chats:
        return {}
    found = {}
    for raw in chats[0].read_text(encoding="utf-8-sig").splitlines():
        line = raw.replace("‎", "").replace(" ", " ").replace(" ", " ").strip()
        match = IOS_LINE.match(line) or ANDROID_LINE.match(line)
        if not match:
            continue  # the next line of a multi-line message
        date, clock, half, sender, body = match.groups()
        attached = ATTACHED.search(body.strip())
        if not attached:
            continue
        day, month, year = (int(x) for x in date.split("/"))
        if month_first:
            day, month = month, day
        hour, minute, *sec = (int(x) for x in clock.split(":"))
        if half:  # 12-hour clock
            hour = hour % 12 + (12 if half.lower() == "p" else 0)
        at = datetime(year + 2000 if year < 100 else year, month, day, hour, minute, sec[0] if sec else 0)
        found[attached.group(1) or attached.group(2)] = {"sender": sender.strip(), "sent_at": at.isoformat(" ")}
    return found


def audio_seconds(path: Path) -> float:
    """Length of a voice note, read from the file header (Opus, MP3, M4A, WAV...)."""
    import mutagen

    info = mutagen.File(path)
    if info is None or not getattr(info, "info", None):
        raise ValueError(f"{path.name}: not an audio file mutagen can read.")
    return float(info.info.length)


# ---------- 2. Prisma: one note in, a transcript and its language out ----------

def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Prisma call, spaced to about 1 per second and retried on 429 and 5xx."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the Batch transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_CALL[0] = time.monotonic()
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


def transcribe_short(path: Path, context: dict, key: str) -> tuple[str, str]:
    """Up to 30 s: one REST request. indic-auto detects the language for you."""
    name = path.stem + ".ogg" if path.suffix.lower() == ".opus" else path.name  # .opus is Ogg Opus inside
    form = {"model": STT_MODEL, "language_code": context["language_code"], "format": context["format"]}
    if context.get("keyterms"):
        form["keyterms"] = json.dumps(context["keyterms"], ensure_ascii=False)
    if context.get("topic"):
        form["topic"] = context["topic"]
    with open(path, "rb") as f:
        reply = prisma("post", STT_URL, key, files={"audio_file": (name, f.read())}, data=form)
    return reply.get("transcript", "").strip(), reply.get("detected_language_code") or ""


def transcribe_long(path: Path, context: dict, key: str, poll: float) -> tuple[str, str]:
    """Over 30 s: a Prisma Batch job (up to 4 h per file), polled until it finishes."""
    config = {"model": STT_MODEL, "language_code": context["language_code"], "format": context["format"]}
    config.update({k: context[k] for k in ("keyterms", "topic") if context.get(k)})
    with open(path, "rb") as f:
        job = prisma("post", BATCH_URL, key, files=[
            ("config", (None, json.dumps(config), "application/json")),
            ("files", (path.name, f.read())),
        ])
    job_id = job["job_id"]
    prisma("post", f"{BATCH_URL}/{job_id}/start", key)  # a job does nothing until it is started
    began = time.monotonic()
    while (status := prisma("get", f"{BATCH_URL}/{job_id}", key)["status"]) not in DONE:
        if time.monotonic() - began > 900:
            raise ValueError(f"Prisma job {job_id} is still {status} after 15 minutes. Run index again later.")
        time.sleep(poll)  # the docs ask for 10 s or more between polls
    files = prisma("get", f"{BATCH_URL}/{job_id}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        detail = files[0].get("error_message") if files else "no files in the job"
        raise ValueError(f"Prisma could not transcribe {path.name} ({status}): {detail}")
    doc = prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour
    segments = [s for s in doc.get("segments", []) if (s.get("text") or "").strip()]
    text = " ".join(s["text"].strip() for s in segments)
    votes = Counter(s.get("language_detected") for s in segments if s.get("language_detected"))
    language = doc.get("language_code") if doc.get("language_code") not in (None, "auto", "indic-auto") else ""
    return text, language or (votes.most_common(1)[0][0] if votes else "")


# ---------- 3. Evon: an English summary, keywords and a romanised copy, so any script finds the note ----------

ENRICH_PROMPT = (
    "You index WhatsApp voice notes from the group '{chat}' so the team can search them in any language. "
    "You get one note's transcript. It is in {language} and may mix in English. Reply with JSON only: "
    '{{"summary": one English sentence under 25 words with the people, shops, places, products, amounts and days '
    'that were said, "keywords": 4 to 8 lowercase English search words (products, shops, places, and topics such '
    'as payment, order, stock, delivery, scheme, invoice)}}. '
    "If one of these names is said, spell it like this: {names}. Never add a name, shop or place that "
    "the note doesn't say. Use only facts in the transcript."
)
# A separate call, because asked together with an English summary Evon tended to translate instead.
ROMAN_PROMPT = (
    "Transliterate a {language} WhatsApp voice-note transcript into Latin letters, the way people type {language} "
    "on WhatsApp. Change only the script: keep every {language} word, in the same order, so someone who speaks "
    "{language} can read it aloud and say the same sentence. Never translate. For example, Hindi 'पेमेंट कल आएगा' "
    "becomes 'payment kal aayega', not 'payment will come tomorrow'. Keep English words as they are, and spell "
    'these names like this: {names}. Reply with JSON only: {{"roman": "..."}}.'
)
QUERY_PROMPT = (
    "Turn a search query for a voice-note archive into the forms that may appear in it. Reply with JSON only: "
    '{"english": the query in English, 1 to 4 words, "roman": the query in the original language written in '
    'Latin letters, or the same English words if it is already English}.'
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
                temperature=0.1,
                **thinking_off(),  # Evon thinks by default; these short tasks don't need it
                response_format={"type": "json_object"},  # without it Evon sometimes closes the JSON early
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if "quota" in f"{err} {getattr(err, 'body', '')}".lower():  # a daily quota, not a busy key: waiting a minute won't help
                raise ValueError("Evon's daily token quota is used up. Notes indexed so far are saved; run index "
                                 "again after it resets to add summaries, or pass --no-llm.") from None
            if attempt == EVON_TRIES:  # Evon runs one request at a time per key, so wait for the other one to finish
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. Run index again later.") from None
            print(f"  Evon is busy, waiting {5 * attempt}s")
            time.sleep(5 * attempt)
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
        data, _ = json.JSONDecoder().raw_decode(reply, max(start, 0))  # skips a ```json fence or a lead-in line
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None
    return data if isinstance(data, dict) else {}


def latin_share(text: str) -> float:
    """Share of letters that are Latin (a-z). A romanised copy should be almost all Latin."""
    letters = [c for c in text if c.isalpha()]
    return sum(c.isascii() for c in letters) / max(1, len(letters))


def enrich(llm, usage: dict, language: str, names: str, chat: str, text: str) -> dict:
    """Two small Evon calls: English summary and keywords, then a romanised copy (asked once more if not Latin)."""
    extra = ask_evon(llm, usage, ENRICH_PROMPT.format(chat=chat, language=language, names=names), text)
    system = ROMAN_PROMPT.format(language=language, names=names)
    roman = str(ask_evon(llm, usage, system, text).get("roman", ""))
    if latin_share(roman) < 0.9:
        again = str(ask_evon(llm, usage, system + " Write every word in Latin letters.", text).get("roman", ""))
        roman = again if latin_share(again) > latin_share(roman) else roman
    extra["roman"] = roman
    return extra


def evon_client():
    llm_key = llm_api_key()
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
    import logging

    from openai import OpenAI

    logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
    return OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)


# ---------- 4. SQLite: a table of notes and a full-text index over every script ----------

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY, file TEXT NOT NULL, sha1 TEXT NOT NULL UNIQUE, chat TEXT, sender TEXT,
    sent_at TEXT, seconds REAL, language TEXT, transcript TEXT, roman TEXT, summary TEXT, keywords TEXT,
    indexed_at TEXT
);
-- trigram: matches any 3+ character piece of text in any script. The default unicode61 tokenizer
-- splits Indian-language words at vowel signs, so "पेमेंट" would also match unrelated words.
CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
    transcript, roman, summary, keywords, sender, tokenize = 'trigram'
);
"""


def open_db(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def save_fts(db: sqlite3.Connection, note_id: int) -> None:
    """Keep the search index in step with the notes table (one row per note, same rowid)."""
    db.execute("DELETE FROM notes_fts WHERE rowid = ?", (note_id,))
    db.execute("INSERT INTO notes_fts (rowid, transcript, roman, summary, keywords, sender) "
               "SELECT id, transcript, roman, summary, keywords, sender FROM notes WHERE id = ?", (note_id,))


def write_markdown(db: sqlite3.Connection, path: Path, export: Path) -> None:
    """archive.md: every note by day, readable without SQLite."""
    lines, day = [f"# Voice-note archive\n\nGenerated {datetime.now():%d %b %Y %H:%M}. "
                  "Search it with `python3 voice_note_archive.py search \"...\"`.\n"], ""
    for n in db.execute("SELECT * FROM notes ORDER BY sent_at, file"):
        if (n["sent_at"] or "")[:10] != day:
            day = (n["sent_at"] or "")[:10]
            lines.append(f"\n## {day or 'Unknown date'}\n")
        audio = os.path.relpath(export / n["file"], path.parent)
        language = LANGUAGES.get(n["language"], n["language"] or "unknown")
        lines.append(f"**{(n['sent_at'] or '')[11:16]} {n['sender'] or 'Unknown'}** · {language} · "
                     f"{n['seconds']:.0f} s · [{n['file']}](<{audio}>)\n")
        if n["summary"]:
            lines.append(f"*{n['summary']}*  ")
            lines.append(f"Keywords: {n['keywords']}\n")
        lines.append(f"> {n['transcript']}\n")
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------- Commands ----------

def index(args) -> None:
    export = args.export
    context = json.loads(args.context.read_text(encoding="utf-8")) if args.context else {}
    context.setdefault("language_code", "indic-auto")
    context.setdefault("format", "codemix")
    chat_name = context.get("chat") or export.name

    # Check everything before sending anything, so a mistake costs nothing.
    notes = sorted(p for p in export.iterdir() if p.suffix.lower() in AUDIO_TYPES)
    if not notes:
        raise ValueError(f"No voice notes in {export}. Export the chat with media, unzip it and point --export at it.")
    meta = parse_chat(export, args.month_first)
    print(f"  {len(notes)} voice notes in {export.name}, {len(meta)} matched to a sender in the chat text")
    # Names Evon must spell one way in every note: your keyterms plus everyone who sent a note.
    names = ", ".join(dict.fromkeys(context.get("keyterms", []) + sorted({m["sender"] for m in meta.values()})))

    key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
    llm = None if args.no_llm else evon_client()
    usage, prisma_seconds, new, skipped = {"calls": 0, "tokens": 0}, 0.0, 0, 0
    db = open_db(args.db)

    for path in notes:
        sha1 = hashlib.sha1(path.read_bytes()).hexdigest()
        row = db.execute("SELECT * FROM notes WHERE sha1 = ?", (sha1,)).fetchone()
        if row and (not llm or (row["summary"] and not args.redo_llm)):
            skipped += 1  # already in the archive: re-running on a bigger export only pays for new notes
            continue
        info = meta.get(path.name, {})
        if row:  # transcribed before (with --no-llm, or --redo-llm): Evon only, no new Prisma request
            note_id, text, language, seconds = row["id"], row["transcript"], row["language"], row["seconds"]
            how = "saved"
        else:
            seconds = audio_seconds(path)
            if seconds <= REST_MAX_SECONDS:
                text, language = transcribe_short(path, context, key)
                how = "REST"
            else:
                text, language = transcribe_long(path, context, key, args.poll)
                how = "Batch"
            prisma_seconds += seconds
            sent_at = info.get("sent_at") or datetime.fromtimestamp(path.stat().st_mtime).isoformat(" ", "seconds")
            note_id = db.execute(
                "INSERT INTO notes (file, sha1, chat, sender, sent_at, seconds, language, transcript, indexed_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (path.name, sha1, chat_name, info.get("sender", ""), sent_at, round(seconds, 1), language, text,
                 datetime.now().isoformat(" ", "seconds"))).lastrowid
            save_fts(db, note_id)
            db.commit()  # Prisma is paid for now: if Evon fails next, the next run asks only Evon
        if llm and text:
            extra = enrich(llm, usage, LANGUAGES.get(language, "an Indian language"), names, chat_name, text)
            keywords = extra.get("keywords") or []
            db.execute("UPDATE notes SET summary = ?, keywords = ?, roman = ? WHERE id = ?",
                       (str(extra.get("summary", "")).strip(),
                        ", ".join(keywords) if isinstance(keywords, list) else str(keywords),
                        str(extra.get("roman", "")).strip(), note_id))
        save_fts(db, note_id)
        db.commit()  # one note at a time, so a stopped run keeps what it paid for
        new += 1
        print(f"  {info.get('sender', '?')[:16]:<16} {language or '?':<6} {seconds:5.1f} s  {how:<5}  {text[:48]}")

    write_markdown(db, args.db.with_name("archive.md"), export)
    total = db.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    print(f"Indexed {new} notes ({skipped} already there, {total} in all) into {args.db} and "
          f"{args.db.with_name('archive.md').name}. Prisma audio: {prisma_seconds:.1f} s. "
          f"Evon: {usage['calls']} calls, {usage['tokens']} tokens.")


def fts_query(text: str) -> str:
    """Each word becomes a quoted phrase; trigram needs 3 or more characters per word."""
    words = [w.strip(".,!?;:'\"()") for w in text.split()]
    words = [w for w in words if len(w) >= 3]
    return " AND ".join('"' + w.replace('"', '""') + '"' for w in words)


def search(args) -> None:
    if not args.db.exists():
        raise ValueError(f"{args.db} does not exist yet. Run the index command first.")
    db = open_db(args.db)
    args.query = " ".join(args.query)
    queries, usage = [fts_query(args.query)], {"calls": 0, "tokens": 0}
    if args.translate:  # one small Evon call: also look for the English and romanised forms
        forms = ask_evon(evon_client(), usage, QUERY_PROMPT, args.query)
        queries += [fts_query(str(forms.get(k, ""))) for k in ("english", "roman")]
        print(f"  Also searching: {forms.get('english', '')!r}, {forms.get('roman', '')!r}")
    match = " OR ".join(f"({q})" for q in dict.fromkeys(q for q in queries if q))
    if not match:
        raise ValueError("Search for a word of 3 or more letters.")
    rows = db.execute(
        "SELECT n.*, snippet(notes_fts, -1, '[', ']', '…', 40) AS hit FROM notes_fts "
        "JOIN notes n ON n.id = notes_fts.rowid WHERE notes_fts MATCH ? ORDER BY bm25(notes_fts) LIMIT ?",
        (match, args.limit)).fetchall()
    print(f"{len(rows)} note(s) match {args.query!r}" + (":" if rows else "."))
    for n in rows:
        print(f"  {n['sent_at'][:16]}  {n['sender'] or 'Unknown':<16} {n['language'] or '?':<6} "
              f"{n['seconds']:4.0f} s  {n['file']}")
        if n["summary"]:
            print(f"    {n['summary']}")
        print(f"    {n['hit']}")
    if usage["calls"]:
        print(f"Evon: {usage['calls']} call, {usage['tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("index", help="transcribe new voice notes in an export and add them to the archive")
    p.add_argument("--export", type=Path, default=HERE / "sample_export", help="unzipped WhatsApp export folder")
    p.add_argument("--context", type=Path, default=HERE / "archive.json", help="language, format, topic, keyterms")
    p.add_argument("--db", type=Path, default=HERE / "out/archive.db")
    p.add_argument("--month-first", action="store_true", help="the phone writes dates as MM/DD/YY")
    p.add_argument("--no-llm", action="store_true", help="skip Evon: no summaries, keywords or romanised text")
    p.add_argument("--redo-llm", action="store_true", help="ask Evon again for saved notes (after a prompt change); no Prisma")
    p.add_argument("--poll", type=float, default=10, help="seconds between Batch status checks")
    p.set_defaults(func=index)

    p = sub.add_parser("search", help="full-text search across every language and script")
    p.add_argument("query", nargs="+", help="one word or several; a note must contain all of them")
    p.add_argument("--db", type=Path, default=HERE / "out/archive.db")
    p.add_argument("--translate", action="store_true", help="one Evon call: also search the English and romanised forms")
    p.add_argument("--limit", type=int, default=10)
    p.set_defaults(func=search)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    run(main)
