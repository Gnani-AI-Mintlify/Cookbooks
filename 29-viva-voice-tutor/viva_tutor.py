"""Viva practice tutor: Timbre asks each question, Prisma hears the spoken answer, Evon marks it against a rubric, Timbre speaks feedback.

Make the sample answers once (Timbre 3 voices a student with one strong, one partial and one wrong answer):
    python3 viva_tutor.py make-sample

Run a practice viva: questions, transcripts, marks per rubric point, spoken feedback and a report:
    python3 viva_tutor.py practise --out out
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import time
import unicodedata
import wave
from difflib import SequenceMatcher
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

RATE = 24000  # questions, answers and feedback share one rate, so a practice session joins into one file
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


SAYINGS = ("score", "full", "missed", "model", "total", "pass", "practise")


def load_viva(path: Path) -> dict:
    """Read the viva file and check every voice, template and rubric before anything is sent."""
    viva = json.loads(path.read_text(encoding="utf-8"))
    for key in ("subject", "language", "examiner_voice", "student_name", "pass_percent", "say", "questions"):
        if key not in viva:
            raise ValueError(f"{path.name} needs a {key!r} field.")
    if viva["examiner_voice"] not in VOICES:
        raise ValueError(f"'{viva['examiner_voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    missing = [s for s in SAYINGS if not viva["say"].get(s, "").strip()]
    if missing:  # a student must never get silence because one template is missing
        raise ValueError(f"{path.name} has no {', '.join(missing)} template in \"say\".")
    for text in viva["say"].values():
        check_tags(text)
    ids = [q["id"] for q in viva["questions"]]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Question ids in {path.name} must be unique.")
    for q in viva["questions"]:
        for key in ("ask", "model_answer", "rubric"):
            if not q.get(key):
                raise ValueError(f"Question {q['id']} needs a {key!r} field.")
        check_tags(q["ask"])
        check_tags(q["model_answer"])
        points = [p["id"] for p in q["rubric"]]
        if len(points) != len(set(points)):
            raise ValueError(f"Rubric point ids in {q['id']} must be unique.")
        for p in q["rubric"]:
            if not isinstance(p.get("marks"), int) or p["marks"] < 1:
                raise ValueError(f"{q['id']}.{p['id']}: marks must be a whole number of 1 or more.")
            if not p.get("point") or not p.get("hint"):
                raise ValueError(f"{q['id']}.{p['id']} needs a 'point' (for marking) and a 'hint' (spoken when missed).")
            check_tags(p["hint"])
    return viva


# ---------------------------------------------------------------------------
# Audio helpers
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> tuple[int, bytes]:
    with wave.open(str(path)) as w:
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


def silence(seconds: float) -> bytes:
    return bytes(int(seconds * RATE) * 2)


def render_if_changed(client: TimbreClient, manifest: dict, key: str, text: str, path: Path,
                      voice: str, language: str) -> int:
    """Render only new or changed text, so the same questions don't cost anything on the next practice."""
    entry = {"text": text, "voice": voice, "language": language}  # a new voice needs a new clip too
    if manifest.get(key) == entry and path.exists():
        return 0
    client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=path)
    manifest[key] = entry
    return len(text)


# ---------------------------------------------------------------------------
# Prisma: one REST request per spoken answer
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def transcribe(path: Path, viva: dict, key: str) -> str:
    """One answer, up to 30 s. codemix keeps English terms (Wheatstone bridge, emf) in Latin script."""
    import requests

    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. "
                         "Keep viva answers short, or split the answer at a pause.")
    form = {
        "model": STT_MODEL,
        "language_code": viva["language"],
        "format": "codemix",
        "topic": viva.get("topic", viva["subject"]),
        "keyterms": json.dumps(viva.get("keyterms", []), ensure_ascii=False),  # the subject's technical words
    }
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f, "audio/wav")}, data=form, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the answer again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return response.json().get("transcript", "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


# ---------------------------------------------------------------------------
# Evon: judge each rubric point, with the student's own words as evidence
# ---------------------------------------------------------------------------

JUDGE_PROMPT = (
    "You are a strict but fair examiner for a {subject}. You get one viva question, its rubric, and the "
    "speech-to-text transcript of a student's spoken answer in {spoken}. Ignore spelling, grammar "
    "and the script words are written in. For each rubric point, decide whether the student states that idea "
    "correctly, in any words. A wrong reason, a vague hint or a related fact does not earn the point. "
    "Reply with JSON only, in this shape: "
    '{{"points": {{"POINT_ID":{{"covered": true, "quote": "...", "note": "..."}}}}}}. '
    "Include every point id. quote is the shortest run of words from the transcript that earns the point, copied "
    "character for character, or an empty string when covered is false. note is one short English sentence on why."
)
# How the judge prompt describes the student's speech, from "language" in viva.json.
SPOKEN = {"hi-IN": "Hindi mixed with English", "en-IN": "Indian English", "ta-IN": "Tamil mixed with English",
          "te-IN": "Telugu mixed with English", "kn-IN": "Kannada mixed with English",
          "ml-IN": "Malayalam mixed with English", "mr-IN": "Marathi mixed with English",
          "bn-IN": "Bengali mixed with English", "gu-IN": "Gujarati mixed with English",
          "pa-IN": "Punjabi mixed with English"}
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out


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


def ask_evon(llm, usage: dict, messages: list[dict]) -> dict:
    """One Evon request, retried when it is busy. Returns the JSON object it sent."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0,  # the same answer should get the same marks every time
                **thinking_off(),  # Evon thinks by default; marking a short answer doesn't need it
                response_format={"type": "json_object"},  # without it Evon sometimes closes the JSON early
                messages=messages,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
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
    messages.append({"role": "assistant", "content": reply})
    # Skip a ```json fence or a lead-in line, and merge the objects if Evon sends more than one.
    merged, pos, decoder = {}, reply.find("{"), json.JSONDecoder()
    while pos >= 0:
        try:
            part, end = decoder.raw_decode(reply, pos)
        except ValueError:
            break
        if isinstance(part, dict):
            merged.update(part)
        pos = reply.find("{", end)
    return merged


PUNCT_RE = re.compile(r"[।॥,.;:!?\"'“”‘’()\[\]{}…\-–—=]")


def norm_words(text: str) -> list[str]:
    """Lowercase words with no punctuation or tags, nukta folded, so a quote matches its transcript."""
    text = unicodedata.normalize("NFD", TAG_RE.sub(" ", text).lower()).replace("़", "")
    return PUNCT_RE.sub(" ", unicodedata.normalize("NFC", text)).split()


def found_in(quote: str, transcript: str) -> bool:
    """True if the quote is in the transcript, allowing small spelling differences."""
    q, t = norm_words(quote), norm_words(transcript)
    if not q:
        return False
    if " ".join(q) in " ".join(t):
        return True
    n = len(q)
    windows = (" ".join(t[i:i + n]) for i in range(max(1, len(t) - n + 1)))
    return max(SequenceMatcher(None, " ".join(q), w).ratio() for w in windows) >= 0.85


def problems_in(judgement: dict, question: dict, transcript: str) -> list[str]:
    """What is wrong with Evon's marking: missing points, or a quote the student never said."""
    points = judgement.get("points") if isinstance(judgement.get("points"), dict) else {}
    found = []
    for p in question["rubric"]:
        j = points.get(p["id"])
        if not isinstance(j, dict) or not isinstance(j.get("covered"), bool):
            found.append(f"point {p['id']} is missing or has no true/false 'covered'")
        elif j["covered"] and not found_in(str(j.get("quote", "")), transcript):
            found.append(f"the quote for {p['id']} is not in the transcript")
    return found


def judge_with_evon(llm, usage: dict, viva: dict, question: dict, transcript: str) -> dict:
    rubric = "\n".join(f"- {p['id']} ({p['marks']} mark{'s' if p['marks'] > 1 else ''}): {p['point']}"
                       for p in question["rubric"])
    messages = [
        {"role": "system", "content": JUDGE_PROMPT.format(
            subject=viva["subject"], spoken=SPOKEN.get(viva["language"], f"the language {viva['language']}"))},
        {"role": "user", "content": f"Question: {TAG_RE.sub('', question['ask'])}\nRubric:\n{rubric}\n"
                                    f"Model answer, for reference: {question['model_answer']}\n"
                                    f"Transcript of the student's answer: {transcript}"},
    ]
    judgement = ask_evon(llm, usage, messages)
    problems = problems_in(judgement, question, transcript)
    if problems:  # ask once more, saying exactly what to fix
        messages.append({"role": "user", "content": "Fix this and send the whole JSON again: " + "; ".join(problems)
                         + ". Quotes must be copied exactly from the transcript."})
        judgement = ask_evon(llm, usage, messages)
    return {"points": judgement.get("points") if isinstance(judgement.get("points"), dict) else {}}


# ---------------------------------------------------------------------------
# Marks and feedback: the arithmetic and the spoken words come from code and approved templates
# ---------------------------------------------------------------------------

def mark(question: dict, judgement: dict, transcript: str) -> list[dict]:
    """One row per rubric point. A point counts only if Evon said so and its quote is in the transcript."""
    rows = []
    for p in question["rubric"]:
        j = judgement["points"].get(p["id"])
        j = j if isinstance(j, dict) else {}
        quote, note = str(j.get("quote", "")).strip(), str(j.get("note", "")).strip()
        covered = j.get("covered") is True and found_in(quote, transcript)
        if j.get("covered") is True and not covered:
            note = "Not counted: the quoted words are not in the answer."
        elif not j:
            note = "Not marked."
        rows.append({"id": p["id"], "point": p["point"], "marks": p["marks"], "got": p["marks"] if covered else 0,
                     "quote": quote if covered else "", "note": note})
    return rows


def feedback_text(viva: dict, question: dict, rows: list[dict]) -> str:
    """Full marks: praise. Half or more: the hints for what was missed. Less: the model answer, read slowly."""
    say, got, total = viva["say"], sum(r["got"] for r in rows), sum(r["marks"] for r in rows)
    text = say["score"].format(name=viva["student_name"], marks=total, got=got)
    if got == total:
        return f"{text} {say['full']}"
    if 2 * got >= total:
        hints = " ".join(p["hint"] for p, r in zip(question["rubric"], rows) if not r["got"])
        return f"{text} {say['missed'].format(hints=hints)}"
    return f"{text} {say['model'].format(answer=question['model_answer'])}"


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


def write_report(viva: dict, results: list[dict], got: int, total: int, out: Path) -> None:
    report = {"subject": viva["subject"], "student": viva["student_name"], "marks": got, "out_of": total,
              "percent": round(100 * got / total) if total else 0, "questions": results}
    save_text(out / "report.json", json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    lines = [f"# {viva['subject']}: {viva['student_name']}", "",
             f"**{got} / {total}** ({report['percent']}%)", ""]
    for r in results:
        lines += [f"## {TAG_RE.sub('', r['ask']).strip()}", "", f"Heard: {r['transcript'] or '(nothing)'}", "",
                  "| Point | Marks | Evidence | Note |", "|---|---|---|---|"]
        for row in r["points"]:
            evidence = f"\"{row['quote']}\"" if row["quote"] else ""
            lines.append(f"| {row['point']} | {row['got']}/{row['marks']} | {evidence} | {row['note']} |")
        lines += ["", f"Feedback: {' '.join(TAG_RE.sub('', r['feedback']).split())}", ""]
    save_text(out / "report.md", "\n".join(lines))


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def make_sample(viva_path: Path, answers_path: Path, out: Path) -> None:
    viva = load_viva(viva_path)
    sample = json.loads(answers_path.read_text(encoding="utf-8"))
    if sample["voice"] not in VOICES:
        raise ValueError(f"'{sample['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    for text in sample["answers"].values():
        check_tags(text)
    client, billable = TimbreClient(), 0
    for q in viva["questions"]:
        text = sample["answers"][q["id"]]
        audio = client.synthesize(text, voice=sample["voice"], model=MODEL, language=viva["language"],
                                  audio_config=AUDIO)
        billable += len(text)
        with wave.open(io.BytesIO(audio)) as w:
            pcm = w.readframes(w.getnframes())
        path = out / f"{q['id']}.wav"
        write_wav(path, silence(0.6) + pcm + silence(0.6))  # a moment before and after, as a phone recording has
        print(f"  {q['id']:<18} {seconds_of(path):4.1f}s  {' '.join(TAG_RE.sub('', text).split())}")
    print(f"Saved {len(viva['questions'])} sample answers to {out}. Billable characters: {billable}")


def practise(args) -> None:
    viva = load_viva(args.viva)
    for q in viva["questions"]:
        if not (args.answers / f"{q['id']}.wav").exists():
            raise ValueError(f"{args.answers / (q['id'] + '.wav')} is missing. Record it, or run make-sample first.")
    llm, replay, usage = None, {}, {"calls": 0, "tokens": 0}
    if args.llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm_key = llm_api_key()
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key, max_retries=0)
    else:
        replay = json.loads(args.replay.read_text(encoding="utf-8"))
        absent = [q["id"] for q in viva["questions"] if q["id"] not in replay]
        if absent:
            raise ValueError(f"{args.replay.name} has no marking for {', '.join(absent)}.")

    client = TimbreClient()
    out, voice, language = args.out, viva["examiner_voice"], viva["language"]
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "audio_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    billable, prisma_seconds, session = 0, 0.0, b""
    results, judgements, got_all, total_all = [], {}, 0, 0
    total_marks = sum(p["marks"] for q in viva["questions"] for p in q["rubric"])
    print(f"{viva['subject']}: {len(viva['questions'])} questions, {total_marks} marks. "
          f"Student: {viva['student_name']}. Examiner: {voice}.")

    for q in viva["questions"]:
        ask_path, answer_path = out / "questions" / f"{q['id']}.wav", args.answers / f"{q['id']}.wav"
        billable += render_if_changed(client, manifest, f"ask:{q['id']}", q["ask"], ask_path, voice, language)
        transcript = transcribe(answer_path, viva, client.api_key)
        prisma_seconds += seconds_of(answer_path)

        if not norm_words(transcript):  # nothing heard: nothing to mark, and no Evon call to pay for
            judgement = {"points": {}}
        elif llm is not None:
            judgement = judge_with_evon(llm, usage, viva, q, transcript)
        else:
            judgement = replay[q["id"]]
        judgements[q["id"]] = judgement
        rows = mark(q, judgement, transcript)
        got, total = sum(r["got"] for r in rows), sum(r["marks"] for r in rows)
        got_all, total_all = got_all + got, total_all + total

        spoken = feedback_text(viva, q, rows)
        check_tags(spoken)
        feedback_path = out / "feedback" / f"{q['id']}.wav"
        client.synthesize(spoken, voice=voice, model=MODEL, language=language, audio_config=AUDIO,
                          output_file=feedback_path)
        billable += len(spoken)

        print(f"  {q['id']:<18} question {seconds_of(ask_path):4.1f}s  answer {seconds_of(answer_path):4.1f}s")
        print(f"    heard: {transcript}")
        for r in rows:
            evidence = f"\"{r['quote']}\"" if r["quote"] else r["note"]
            print(f"    {r['id']:<13} {r['got']}/{r['marks']}  {evidence}")
        print(f"    -> {got}/{total}  feedback {seconds_of(feedback_path):4.1f}s  "
              f"{' '.join(TAG_RE.sub('', spoken).split())}")
        results.append({"id": q["id"], "ask": q["ask"], "transcript": transcript, "marks": got, "out_of": total,
                        "points": rows, "feedback": spoken,
                        "files": {"question": f"questions/{q['id']}.wav", "feedback": f"feedback/{q['id']}.wav"}})
        rate, pcm = read_wav(answer_path)
        if rate == RATE:  # question, answer, feedback: one file to hear the whole practice
            session += read_wav(ask_path)[1] + silence(0.4) + pcm + silence(0.4) + read_wav(feedback_path)[1] + silence(1.0)

    say = viva["say"]
    passed = 100 * got_all >= viva["pass_percent"] * total_all
    closing = say["total"].format(total=total_all, got=got_all, verdict=say["pass"] if passed else say["practise"])
    check_tags(closing)
    client.synthesize(closing, voice=voice, model=MODEL, language=language, audio_config=AUDIO,
                      output_file=out / "feedback" / "total.wav")
    billable += len(closing)
    session += read_wav(out / "feedback" / "total.wav")[1]
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    write_wav(out / "session.wav", session)
    write_report(viva, results, got_all, total_all, out)
    (out / "evon_judgements.json").write_text(json.dumps(judgements, ensure_ascii=False, indent=2) + "\n",
                                              encoding="utf-8")
    percent = round(100 * got_all / total_all) if total_all else 0
    print(f"Total {got_all}/{total_all} ({percent}%): {'ready' if passed else 'needs practice'} "
          f"(pass mark {viva['pass_percent']}%)")
    print(f"Saved report.md, report.json, evon_judgements.json and session.wav to {out}. "
          f"Billable characters: {billable}. Prisma audio: {prisma_seconds:.1f} s. "
          f"Evon: {usage['calls']} call(s), {usage['tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample student answers with Timbre 3")
    m.add_argument("--viva", type=Path, default=HERE / "viva.json")
    m.add_argument("--answers-script", type=Path, default=HERE / "sample_answers.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_answers")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    p = sub.add_parser("practise", help="ask, hear, mark and give feedback for every question")
    p.add_argument("--viva", type=Path, default=HERE / "viva.json")
    p.add_argument("--answers", type=Path, default=HERE / "sample_answers",
                   help="folder with QUESTION_ID.wav for every question (16-bit mono, up to 30 s each)")
    p.add_argument("--out", type=Path, default=HERE / "out")
    p.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays the marking saved in --replay instead of asking Evon (free)")
    p.add_argument("--replay", type=Path, default=HERE / "sample_judgements.json")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_answers", args.force)
        make_sample(args.viva, args.answers_script, args.out)
    else:
        practise(args)


if __name__ == "__main__":
    run(main)
