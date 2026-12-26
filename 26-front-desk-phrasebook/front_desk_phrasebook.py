"""A speaking phrasebook for a front desk: Prisma hears the visitor's language, Evon matches their question, Timbre answers.

Render every reply once, in every language, plus a desk page staff can tap:
    python3 front_desk_phrasebook.py build --phrasebook phrasebook.json --out out
Make the sample visitors (Timbre 3 voices four visitors asking at the desk):
    python3 front_desk_phrasebook.py make-sample --out sample_visitors
Listen to visitors and answer each one in their own language:
    python3 front_desk_phrasebook.py listen --audio sample_visitors --out out
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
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

RATE = 24000  # a desk tablet or kiosk speaker; replies and sample visitors share it so they join cleanly
AUDIO = AudioConfig(sample_rate=RATE)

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


NO_MATCH = "no_match"


def load_phrasebook(path: Path) -> dict:
    """Read the phrasebook and check every reply before anything is sent."""
    book = json.loads(path.read_text(encoding="utf-8"))
    languages = book["languages"]
    for code, lang in languages.items():
        if lang["voice"] not in VOICES:
            raise ValueError(f"'{lang['voice']}' ({code}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if book["fallback_language"] not in languages:
        raise ValueError(f"fallback_language {book['fallback_language']!r} must be one of the phrasebook's languages.")
    ids = set()
    for entry in book["phrases"] + [dict(book["no_match"], id=NO_MATCH)]:
        if entry["id"] in ids:
            raise ValueError(f"Phrase id {entry['id']!r} is used twice.")
        ids.add(entry["id"])
        missing = [code for code in languages if not entry["reply"].get(code, "").strip()]
        if missing:  # a visitor must never get silence because one translation is missing
            raise ValueError(f"Phrase {entry['id']!r} has no reply in {', '.join(missing)}.")
        for text in entry["reply"].values():
            check_tags(text)
    if sum(len(p.get("keyterms", [])) for p in book["phrases"]) > 200:
        raise ValueError("The phrasebook has more than 200 keyterms in all; Prisma takes up to 200.")
    return book


def replies(book: dict):
    """Every (phrase id, language, text) the desk can say, the no-match reply included."""
    for entry in book["phrases"] + [dict(book["no_match"], id=NO_MATCH)]:
        for code in book["languages"]:
            yield entry["id"], code, entry["reply"][code]


def clip_name(phrase_id: str, code: str) -> str:
    return f"{phrase_id}.{code}.wav"


def read_wav(path: Path) -> tuple[int, bytes]:
    try:
        w = wave.open(str(path))
    except (wave.Error, EOFError):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it first: "
                         "ffmpeg -i in.m4a -ac 1 -ar 24000 out.wav") from None
    with w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        return w.getframerate(), w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes, rate: int = RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def seconds_of(path: Path) -> float:
    rate, pcm = read_wav(path)
    return len(pcm) / 2 / rate


# ---------------------------------------------------------------------------
# build: every reply in every language, rendered once (Timbre 3), and the desk page
# ---------------------------------------------------------------------------

def build_clips(book: dict, out: Path, client: TimbreClient) -> int:
    """Render new or changed replies only, so editing one phrase costs one phrase."""
    clips = out / "clips"
    manifest_path = clips / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    billable, rendered = 0, 0
    for phrase_id, code, text in replies(book):
        name = clip_name(phrase_id, code)
        entry = {"text": text, "voice": book["languages"][code]["voice"]}  # a new voice needs a new clip too
        if manifest.get(name) == entry and (clips / name).exists():
            continue
        client.synthesize(text, voice=entry["voice"], model=MODEL, language=code,
                          audio_config=AUDIO, output_file=clips / name)
        manifest[name] = entry
        billable += len(text)
        rendered += 1
        print(f"  {phrase_id:<10} {code:<6} {seconds_of(clips / name):4.1f}s  {text}")
    clips.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total = sum(1 for _ in replies(book))
    print(f"Reply clips: {rendered} rendered, {total - rendered} already up to date, in {clips}")
    return billable


def write_desk_page(book: dict, out: Path, visits: list[dict]) -> Path:
    """One page for the desk tablet: tap a phrase to play it in any language, and see who asked what.

    desk_template.html draws the page from this JSON, so the page works offline from out/ with no server.
    """
    data = {
        "desk": book["desk"],
        "languages": {code: lang["name"] for code, lang in book["languages"].items()},
        "phrases": [{"id": entry["id"], "reply_en": entry["reply_en"],
                     "clips": {c: clip_name(entry["id"], c) for c in book["languages"]},
                     "text": {c: TAG_RE.sub("", entry["reply"][c]).strip() for c in book["languages"]}}
                    for entry in book["phrases"] + [dict(book["no_match"], id=NO_MATCH)]],
        "visits": visits,
    }
    # Escape "<" so no transcript can close the script element the data sits in.
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    page = (HERE / "desk_template.html").read_text(encoding="utf-8").replace("/*DATA*/null", blob)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "desk.html"
    path.write_text(page, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# make-sample: four visitors at the desk, voiced by Timbre 3
# ---------------------------------------------------------------------------

def make_sample(book: dict, out: Path) -> None:
    visitors = book["sample_visitors"]
    for v in visitors:
        check_tags(v["text"])
        if v["voice"] not in VOICES:
            raise ValueError(f"'{v['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    client, billable = TimbreClient(), 0
    for v in visitors:
        client.synthesize(v["text"], voice=v["voice"], model=MODEL, language=v["language"],
                          audio_config=AUDIO, output_file=out / v["file"])
        billable += len(v["text"])
        print(f"  {v['file']:<16} {seconds_of(out / v['file']):4.1f}s  {v['text']}")
    print(f"Saved {len(visitors)} visitor clips to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# listen, part 1: Prisma hears the visitor and says which language they spoke
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"

# Unicode blocks of Indian scripts. Used only when Prisma doesn't return a language code.
SCRIPTS = [(0x0900, 0x097F, "hi-IN"), (0x0980, 0x09FF, "bn-IN"), (0x0A00, 0x0A7F, "pa-IN"),
           (0x0A80, 0x0AFF, "gu-IN"), (0x0B00, 0x0B7F, "or-IN"), (0x0B80, 0x0BFF, "ta-IN"),
           (0x0C00, 0x0C7F, "te-IN"), (0x0C80, 0x0CFF, "kn-IN"), (0x0D00, 0x0D7F, "ml-IN")]


class KeyProblem(ValueError):
    """The key was refused. Every visitor would fail the same way, so the program stops instead of carrying on."""


def check_recording(path: Path) -> None:
    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. Trim it to the question.")


def transcribe(path: Path, book: dict, key: str) -> tuple[str, str]:
    """One REST request (clips up to 30 s). indic-auto detects the language for you."""
    import requests

    form = {
        "model": STT_MODEL,
        "language_code": "indic-auto",  # the visitor could speak anything; Prisma tells us what it was
        "format": "transcribe",
        "topic": book["topic"],  # a desk conversation: wards, reports, counters
        "keyterms": json.dumps([t for p in book["phrases"] for t in p.get("keyterms", [])], ensure_ascii=False),
    }
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=form, timeout=60)
            except requests.RequestException as err:
                raise ValueError(f"Could not reach Prisma: {err.__class__.__name__}") from None
        if response.status_code == 200:
            reply = response.json()
            return reply.get("transcript", "").strip(), reply.get("detected_language_code") or ""
        if response.status_code != 429 and response.status_code < 500:
            if response.status_code in (401, 403):
                raise KeyProblem(f"Prisma returned {response.status_code}: {response.text[:200]} Check GNANI_API_KEY.")
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}")
        if attempt == TRIES:
            raise ValueError(f"Prisma returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


def pick_language(detected: str, transcript: str, book: dict) -> tuple[str, str]:
    """Return (language to reply in, problem). Prisma's code first, then the script the words came back in."""
    spoken = detected.split(",")[0].strip()
    if not re.fullmatch(r"[a-z]{2}-IN", spoken):
        counts: dict[str, int] = {}
        for ch in transcript:
            for lo, hi, code in SCRIPTS:
                if lo <= ord(ch) <= hi:
                    counts[code] = counts.get(code, 0) + 1
        spoken = max(counts, key=counts.get) if counts else ""
    if spoken in book["languages"]:
        return spoken, ""
    # A language the desk has no clips for: answer in the fallback and ask staff to step in.
    return book["fallback_language"], f"check: spoke {spoken or 'unknown'}, not in phrasebook"


# ---------------------------------------------------------------------------
# listen, part 2: Evon matches what they asked to one phrase (or to none)
# ---------------------------------------------------------------------------

EVON_TRIES = 4
SYSTEM = (
    "You help at a hospital front desk. The user message is a speech transcript of a visitor, in an Indian "
    "language. Pick the one phrasebook entry that answers what the visitor wants. Entries (id: what the "
    "visitor means):\n{entries}\n"
    'If no entry fits, or the visitor wants something else, use "none". Set "sure" to false if you are '
    "guessing: a wrong direction in a hospital is worse than asking a person. "
    '"heard_en" is a translation of the visitor\'s own words into English, with any names, numbers or '
    "details they gave, so staff who don't speak the language know exactly what was asked. Never copy the "
    "entry's text into it. "
    'Reply with JSON only: {{"phrase": "the id, or none", "heard_en": "...", "sure": true}}'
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
                **thinking_off(),  # Evon thinks by default; one short match doesn't need it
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
            problem = KeyProblem if err.status_code in (401, 403) else ValueError
            raise problem(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    reply = response.choices[0].message.content or ""
    start = reply.find("{")
    try:
        parsed, _ = json.JSONDecoder().raw_decode(reply, max(start, 0))
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None
    return parsed if isinstance(parsed, dict) else {}


def match_evon(book: dict, transcript: str, llm, usage: dict) -> tuple[str, str, str]:
    """Return (phrase id or no_match, English gloss for staff, problem)."""
    entries = "\n".join(f"- {p['id']}: {p['visitor_means']}" for p in book["phrases"])
    reply = ask_evon(llm, usage, SYSTEM.format(entries=entries), transcript)
    phrase, heard_en = str(reply.get("phrase") or "none"), str(reply.get("heard_en") or "").strip()
    if phrase not in {p["id"] for p in book["phrases"]}:  # "none", or an id Evon made up
        return NO_MATCH, heard_en, "check: no phrase fits"
    if reply.get("sure") is not True:
        return NO_MATCH, heard_en, f"check: unsure, maybe {phrase}"
    return phrase, heard_en, ""


def match_keyterms(book: dict, transcript: str) -> tuple[str, str, str]:
    """--no-llm: the phrase whose keyterms appear most in what was heard. Cruder, but free and offline."""
    heard = transcript.lower()
    hits = {p["id"]: sum(t.lower() in heard for t in p.get("keyterms", [])) for p in book["phrases"]}
    best = max(hits, key=hits.get, default=None)
    if hits.get("emergency") and best != "emergency":  # words from both: never let the other reply hide an emergency
        return NO_MATCH, "", "check: unsure, maybe emergency"
    if not best or hits[best] == 0 or list(hits.values()).count(hits[best]) > 1:
        return NO_MATCH, "", "check: no keyterm matched"
    return best, "", ""


# ---------------------------------------------------------------------------
# listen, part 3: answer, log and play
# ---------------------------------------------------------------------------

def status_of(phrase: str, match_problem: str, language_problem: str) -> str:
    """What the desk log and page say. An emergency comes before every other problem.

    This program can't call anyone, so the words tell the staff what to do."""
    if phrase == "emergency":
        alert = "ALERT: emergency, CALL A NURSE NOW"
    elif "maybe emergency" in match_problem:  # not sure, so the visitor only heard "please wait"
        alert = "ALERT: maybe an emergency, GO TO THE VISITOR NOW"
    else:
        return language_problem or match_problem or "ok"
    return alert + (f" ({language_problem.removeprefix('check: ')})" if language_problem else "")


def without_evon(book: dict, transcript: str) -> tuple[str, str, str]:
    """Evon failed for this visitor: hand them to staff, and say so loudly if their words sound like an emergency."""
    emergency = any(p["id"] == "emergency" and any(t.lower() in transcript.lower() for t in p.get("keyterms", []))
                    for p in book["phrases"])
    return NO_MATCH, "", "check: Evon failed, maybe emergency" if emergency else "check: Evon failed, ask the visitor"


LOG_COLUMNS = ["date", "time", "file", "language", "detected", "transcript", "heard_en", "phrase", "status", "reply"]


def save_visit(book: dict, out: Path, visits: list[dict]) -> Path:
    """Save after every visitor, so a later failure never loses who was here. desk_log.csv keeps every session's visitors."""
    (out / "visits.json").write_text(json.dumps(visits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    page = write_desk_page(book, out, visits)
    with (out / "desk_log.csv").open("a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=LOG_COLUMNS, extrasaction="ignore").writerow(
            {"date": dt.date.today().isoformat(), **visits[-1]})
    return page


def play(path: Path) -> None:
    if os.getenv("TIMBRE_DRY_RUN"):
        return  # dry-run audio is a placeholder tone
    if sys.platform == "win32":
        import winsound  # built into Python on Windows; plays WAV files and waits until done

        winsound.PlaySound(str(path), winsound.SND_FILENAME)
        return
    player = shutil.which("afplay") or shutil.which("aplay")  # macOS, or Linux / Raspberry Pi
    if player:
        subprocess.run([player, str(path)], check=False)
    else:
        print(f"  (no audio player found, so {path.name} was not played; install aplay or open the file yourself)")


def listen(book_path: Path, audio: Path, out: Path, use_llm: bool, do_play: bool) -> None:
    book = load_phrasebook(book_path)
    files = sorted(audio.glob("*.wav")) if audio.is_dir() else [audio]
    if not files:
        raise ValueError(f"No WAV files in {audio}. Run make-sample first, or record a visitor.")
    for path in files:  # every file is opened before the first paid request
        check_recording(path)
    llm, usage = None, {"calls": 0, "tokens": 0}
    if use_llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm_key = llm_api_key()
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    client = TimbreClient()
    billable = build_clips(book, out, client)  # replies are pre-rendered: a visitor never waits on Timbre
    replies_by_id = {p["id"]: p for p in book["phrases"]} | {NO_MATCH: book["no_match"]}
    visits, seconds, conversation, failed = [], 0.0, b"", 0
    if not (log_path := out / "desk_log.csv").exists():
        with log_path.open("w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Indian scripts
            csv.writer(f).writerow(LOG_COLUMNS)
    else:
        log_path.open("a").close()  # if the log is locked, stop here, before any visitor is heard
    gap = bytes(int(0.6 * RATE) * 2)
    print(f"Listening to {len(files)} visitors with {STT_MODEL} (indic-auto):")
    for path in files:
        transcript, detected, trouble = "", "", ""
        try:
            transcript, detected = transcribe(path, book, client.api_key)
            seconds += seconds_of(path)
        except KeyProblem:
            raise
        except ValueError as err:  # this visitor goes to staff, and the next one is still heard
            trouble = str(err)
        code, problem = pick_language(detected, transcript, book) if not trouble else (book["fallback_language"], "")
        if trouble:
            phrase, heard_en, match_problem = NO_MATCH, "", "check: Prisma failed, ask the visitor"
        elif not transcript:
            phrase, heard_en, match_problem = NO_MATCH, "", "check: nothing heard"
        elif llm is not None:
            try:
                phrase, heard_en, match_problem = match_evon(book, transcript, llm, usage)
            except KeyProblem:
                raise
            except ValueError as err:
                trouble = str(err)
                phrase, heard_en, match_problem = without_evon(book, transcript)
        else:
            phrase, heard_en, match_problem = match_keyterms(book, transcript)
        status = status_of(phrase, match_problem, problem)
        clip = clip_name(phrase, code)
        visits.append({
            "time": dt.datetime.now().strftime("%H:%M:%S"), "file": path.name, "language": code,
            "language_name": book["languages"][code]["name"], "detected": detected, "transcript": transcript,
            "heard_en": heard_en, "phrase": phrase, "reply": replies_by_id[phrase]["reply"][code],
            "reply_en": replies_by_id[phrase]["reply_en"], "clip": clip, "status": status,
        })
        page = save_visit(book, out, visits)
        print(f"  {path.name:<16} {detected or '?':<6} {transcript}")
        if trouble:
            failed += 1
            print(f"  {'':<16} !! {trouble}")
        print(f"  {'':<16} -> {phrase:<10} {code:<6} {status:<6} | {heard_en}")
        if status.startswith("ALERT"):
            print(f"\a  !!!!!!!!!!!!!!!! {status}")  # \a: a beep, where the terminal allows it
        if do_play:
            play(out / "clips" / clip)
        rate, pcm = read_wav(path)
        if rate == RATE:  # visitor, then the desk's reply: one file to hear the whole exchange
            conversation += pcm + gap + read_wav(out / "clips" / clip)[1] + gap + gap

    if conversation:
        write_wav(out / "conversation.wav", conversation)
    answered = sum(v["status"] == "ok" for v in visits)
    saved = "desk_log.csv, visits.json and conversation.wav" if conversation else "desk_log.csv and visits.json"
    print(f"Saved {page.name}, {saved} to {out}. "
          f"{answered}/{len(visits)} answered from the phrasebook, the rest handed to staff. "
          f"Billable characters: {billable}. Audio sent to Prisma: {seconds:.1f} s. "
          f"Evon: {usage['calls']} calls, {usage['tokens']} tokens")
    if failed:
        raise ValueError(f"{failed} of {len(visits)} visitors could not be answered and were handed to staff. "
                         f"Everything is saved in {out}: the status column of desk_log.csv shows who they are.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    b = sub.add_parser("build", help="render every reply in every language, and the desk page")
    b.add_argument("--phrasebook", type=Path, default=HERE / "phrasebook.json")
    b.add_argument("--out", type=Path, default=HERE / "out")
    m = sub.add_parser("make-sample", help="voice the sample visitors with Timbre 3")
    m.add_argument("--phrasebook", type=Path, default=HERE / "phrasebook.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_visitors")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    li = sub.add_parser("listen", help="hear each visitor and answer in their language")
    li.add_argument("--phrasebook", type=Path, default=HERE / "phrasebook.json")
    li.add_argument("--audio", type=Path, default=HERE / "sample_visitors",
                    help="a visitor's WAV, or a folder of them (16-bit mono, up to 30 s each)")
    li.add_argument("--out", type=Path, default=HERE / "out")
    li.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                    help="--no-llm matches by keyterms instead of Evon (free, cruder, no English gloss)")
    li.add_argument("--play", action="store_true", help="play each reply on this computer's speaker")
    args = parser.parse_args()

    if args.mode == "build":
        book = load_phrasebook(args.phrasebook)
        billable = build_clips(book, args.out, TimbreClient())
        page = write_desk_page(book, args.out, [])
        print(f"Saved {page}. Billable characters: {billable}")
    elif args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_visitors", args.force)
        make_sample(load_phrasebook(args.phrasebook), args.out)
    else:
        listen(args.phrasebook, args.audio, args.out, args.llm, args.play)


if __name__ == "__main__":
    run(main)
