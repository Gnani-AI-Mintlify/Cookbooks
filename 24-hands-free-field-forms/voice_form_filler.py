"""Hands-free form filling for field agents: Timbre asks each question, Prisma listens with that field's keyterms, Evon types the answer.

Make the sample answers once (Timbre 3 voices a field agent answering each question):
    python3 voice_form_filler.py make-sample --form form.json --out sample_answers

Fill the form from those answers, as if the agent were speaking now (one Prisma session for the whole form):
    python3 voice_form_filler.py fill --form form.json --answers sample_answers --out out
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import datetime as dt
import io
import json
import os
import random
import re
import time
import wave
from array import array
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

RATE = 16000  # a phone app records 16 kHz mono; prompts, answers and the stream all use it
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


TYPES = ("text", "phone", "number", "choice", "date")


def load_form(path: Path) -> dict:
    """Read the form and check every field before anything is sent."""
    form = json.loads(path.read_text(encoding="utf-8"))
    ids = set()
    for field in form["fields"]:
        fid = field["id"]
        if fid in ids:
            raise ValueError(f"Field id {fid!r} is used twice.")
        ids.add(fid)
        if field["type"] not in TYPES:
            raise ValueError(f"Field {fid!r} has type {field['type']!r}; use one of {', '.join(TYPES)}.")
        if field["type"] == "choice" and not field.get("options"):
            raise ValueError(f"Choice field {fid!r} needs 'options'.")
        if len(field.get("keyterms", [])) > 200:
            raise ValueError(f"Field {fid!r} has more than 200 keyterms; Prisma takes up to 200.")
        if not field.get("label_hi"):
            raise ValueError(f"Field {fid!r} needs 'label_hi': the read-back says it aloud.")
        check_tags(field["prompt"])
    if form["prompt_voice"] not in VOICES:
        raise ValueError(f"'{form['prompt_voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    return form


def read_pcm(path: Path) -> bytes:
    with wave.open(str(path)) as w:
        if w.getframerate() != RATE or w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV at {RATE} Hz.")
        return w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def wav_pcm(audio: bytes) -> bytes:
    with wave.open(io.BytesIO(audio)) as w:
        if w.getframerate() != RATE or w.getsampwidth() != 2:
            raise ValueError(f"Expected {RATE} Hz 16-bit audio, got {w.getframerate()} Hz.")
        return w.readframes(w.getnframes())


# ---------------------------------------------------------------------------
# make-sample: an agent's spoken answers, one WAV per field, with light outdoor noise
# ---------------------------------------------------------------------------

def make_sample(form_path: Path, out: Path, noise_db: float) -> None:
    form = load_form(form_path)
    sample = form["sample_answers"]
    if sample["voice"] not in VOICES:
        raise ValueError(f"'{sample['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    for text in sample["answers"].values():
        check_tags(text)

    client, billable = TimbreClient(), 0
    rng, sigma = random.Random(42), 32768 * 10 ** (noise_db / 20)
    for field in form["fields"]:
        text = sample["answers"].get(field["id"])
        if not text:
            continue
        clip = array("h", wav_pcm(client.synthesize(text, voice=sample["voice"], model=MODEL,
                                                    language=form["language"], audio_config=AUDIO)))
        billable += len(text)
        clip = array("h", bytes(int(0.3 * RATE) * 2)) + clip + array("h", bytes(int(0.4 * RATE) * 2))
        noisy = array("h", (max(-32768, min(32767, s + int(rng.gauss(0, sigma)))) for s in clip))  # wind, traffic
        write_wav(out / f"{field['id']}.wav", noisy.tobytes())
        print(f"  {field['id']:<15} {len(noisy) / RATE:4.1f}s  {text}")
    print(f"Saved {len(sample['answers'])} answers to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# fill, part 1: the spoken questions (Timbre 3), rendered once and reused
# ---------------------------------------------------------------------------

def render_prompts(form: dict, out: Path, client: TimbreClient) -> int:
    """One clip per question. Only sent again if its words, voice or language changed, so the app pays once."""
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    billable = 0
    out.mkdir(parents=True, exist_ok=True)
    try:
        for field in form["fields"]:
            path = out / f"{field['id']}.wav"
            wanted = {"text": field["prompt"], "voice": form["prompt_voice"], "language": form["language"]}
            if manifest.get(field["id"]) == wanted and path.exists():
                continue
            client.synthesize(field["prompt"], voice=form["prompt_voice"], model=MODEL, language=form["language"],
                              audio_config=AUDIO, output_file=path)
            manifest[field["id"]] = wanted
            billable += len(field["prompt"])
    finally:  # keep what was voiced, so a re-run after an error doesn't pay again
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return billable


# ---------------------------------------------------------------------------
# fill, part 2: one Prisma realtime session, keyterms swapped per field with update_settings
# ---------------------------------------------------------------------------

STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_BYTES = 1024  # 512 samples of 16-bit PCM: 32 ms at 16 kHz
FRAME_S = 512 / RATE
SETTLE_S = 1.2  # after an answer, how long to wait for its last transcript


def stream_headers(form: dict, key: str) -> dict:
    if not form["topic"].isascii():
        raise ValueError("'topic' is sent as a connection header, so write it in English letters.")
    return {
        "x-api-key-id": key,
        "model": STT_MODEL,
        "language_code": form.get("language", "hi-IN"),
        "format": "transcribe",       # digits for numbers and dates, which the form needs
        "topic": form["topic"],       # fixed for the session: what the whole form is about
        "x-sample-rate": str(RATE),
        "x-vad-threshold": "0.6",     # outdoors on a phone mic: wind and traffic, but the speaker is close
        "x-min-silence-ms": "800",    # people pause while reading out a number; don't cut them off
        "x-idle-timeout-sec": "120",  # the agent may look something up between fields
    }


def field_settings(field: dict) -> dict:
    """The update_settings frame for one field: only its keyterms, so a village list can't turn a mobile number into a name."""
    return {"type": "update_settings", "bias": {"list": field.get("keyterms", [])}}


async def listen_form(form: dict, answers: dict[str, bytes], key: str) -> tuple[dict[str, dict], float]:
    """Stream every answer through one session and return what Prisma heard for each field."""
    import websockets.exceptions

    try:
        ws = await websockets.connect(STT_STREAM_URL, additional_headers=stream_headers(form, key),
                                      open_timeout=15, max_size=2**20)
    except websockets.exceptions.InvalidStatus as err:
        code = err.response.status_code
        hint = " Check GNANI_API_KEY." if code in (401, 403) else ""
        raise ValueError(f"Prisma refused the stream with HTTP {code}.{hint}") from None
    except (websockets.exceptions.WebSocketException, TimeoutError) as err:
        raise ValueError(f"Could not open the Prisma stream: {err}") from None

    inbox: asyncio.Queue = asyncio.Queue()
    heard: dict[str, dict] = {}
    # Which field a transcript belongs to is decided by where its speech started in the session's audio,
    # not by when the transcript arrives. On a slow link a transcript can land after the next answer has
    # started streaming; filing it under "the current field" would shift every answer down the form.
    spans: list[tuple[float, float, str]] = []  # (start_ms, end_ms, field id) of each answer in the streamed audio
    owner: dict[str, str] = {}                  # utterance_id -> field id
    open_ids: set = set()                       # utterances Prisma opened (speech_start) that have no transcript yet
    unconfirmed: list[str] = []                 # fields whose update_settings has not been echoed yet, in send order

    def field_at(t_ms) -> str:
        """The field whose answer was streaming at t_ms (Prisma's speech_start time, in session audio)."""
        if isinstance(t_ms, (int, float)):
            for start, end, fid in spans:
                if start <= t_ms < end:
                    return fid
        return spans[-1][2]  # no usable time: the answer being streamed now

    def handle(msg: dict) -> None:
        kind = msg.get("type")
        if kind == "settings_updated" and unconfirmed:
            heard[unconfirmed.pop(0)]["keyterms_confirmed"] = True  # echoes come back in the order they were sent
        elif kind == "speech_start":
            uid = msg.get("utterance_id")
            open_ids.add(uid)
            owner[uid] = field_at(msg.get("t_ms"))
        elif kind == "transcript":
            uid = msg.get("utterance_id")
            open_ids.discard(uid)
            if msg.get("text", "").strip():
                h = heard[owner.get(uid) or field_at(None)]
                h["texts"].append(msg["text"].strip())
                h["latency_ms"].append(msg.get("latency"))
        elif kind == "error":
            raise ValueError(f"Prisma: {msg.get('message', msg)}")

    async def drain(quiet_s: float) -> None:
        """Read until every open utterance has its transcript and the line has been quiet for quiet_s."""
        deadline = loop.time() + 10
        while loop.time() < deadline:
            try:
                msg = await asyncio.wait_for(inbox.get(), 0.05 if open_ids or inbox.qsize() else quiet_s)
            except TimeoutError:
                if not open_ids:
                    return
                continue
            handle(msg)

    async def receive() -> None:  # the only reader of the socket; everything goes through the inbox
        async for raw in ws:
            if isinstance(raw, str):
                await inbox.put(json.loads(raw))

    seconds, receiver = 0.0, None
    try:
        hello = json.loads(await asyncio.wait_for(ws.recv(), 15))  # read the greeting before the reader starts
        if hello.get("type") != "connected":
            raise ValueError(f"Prisma did not accept the stream: {hello.get('message', hello)}")
        receiver = asyncio.create_task(receive())
        loop = asyncio.get_running_loop()
        for field in form["fields"]:
            pcm = answers.get(field["id"])
            if pcm is None:
                continue
            heard[field["id"]] = {"texts": [], "latency_ms": [], "keyterms_confirmed": False}
            # Swap keyterms before the answer starts. The change applies from the next speech segment.
            unconfirmed.append(field["id"])
            await ws.send(json.dumps(field_settings(field), ensure_ascii=False))
            audio = pcm + bytes(-len(pcm) % FRAME_BYTES)
            start_ms = spans[-1][1] if spans else 0.0
            spans.append((start_ms, start_ms + len(audio) / 2 / RATE * 1000, field["id"]))
            t0 = loop.time()
            for i in range(0, len(audio), FRAME_BYTES):  # real-time pace, like a live microphone
                delay = t0 + (i // FRAME_BYTES) * FRAME_S - loop.time()
                if delay > 0:
                    await asyncio.sleep(delay)
                await ws.send(audio[i:i + FRAME_BYTES])
            await ws.send(json.dumps({"type": "commit"}))  # the agent tapped "next" or went quiet: close the answer now
            seconds += len(audio) / 2 / RATE
            # Wait for this answer's transcripts before asking the next question. Anything later than that
            # is still filed under the right field by its speech_start time.
            await drain(SETTLE_S)
        await drain(3 * SETTLE_S)  # last call for late transcripts before closing the session
    except websockets.exceptions.ConnectionClosed as err:
        raise ValueError(f"Prisma closed the stream: {err}") from None
    finally:
        await ws.close()
        if receiver:
            receiver.cancel()
    return heard, seconds


# ---------------------------------------------------------------------------
# fill, part 3: Evon turns each spoken answer into a typed value; code checks it
# ---------------------------------------------------------------------------

EVON_TRIES = 4

TYPE_RULES = {
    "text": 'Return the name or text only, in the script it was spoken, without filler such as "नाम है". '
            '"value" is a string.',
    "phone": 'Return the 10-digit Indian mobile number as a string of digits only, no spaces or +91.',
    "number": 'Return the number as a JSON number. Spoken fractions count: "साढ़े तीन" is 3.5, "ढाई" is 2.5, '
              '"सवा दो" is 2.25, "पौने दो" is 1.75. Unit: {unit}.',
    "choice": 'Return the id of the one option the answer means. Options (id: label): {options}.',
    "date": 'Return the date as YYYY-MM-DD. Today is {today}. A date without a year is the most recent '
            'one on or before today.',
}

SYSTEM = (
    "You fill one field of a form from a field agent's spoken answer (a speech transcript, usually Hindi). "
    "Field: {label}. {rule} If the answer does not give a value for this field, use null. "
    'Reply with JSON only: {{"value": ..., "note": "a few English words on anything unclear, or empty"}}'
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
                **thinking_off(),  # Evon thinks by default; one field doesn't need it
                response_format={"type": "json_object"},  # without it Evon sometimes closes the JSON early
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
    start = reply.find("{")
    try:
        parsed, _ = json.JSONDecoder().raw_decode(reply, max(start, 0))
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None
    return parsed if isinstance(parsed, dict) else {}


def check_value(field: dict, value, transcript: str, today: dt.date):
    """Return (value, problem). Numbers and digits are checked in code, never taken on trust."""
    kind = field["type"]
    if kind == "phone" and not value and re.fullmatch(r"[\d\s,.।-]*\d[\d\s,.।-]*", transcript):
        value = transcript  # nothing but digits was heard ("9, 8, 7, ..."), so Evon's empty answer doesn't lose them
    if value in (None, "", []):
        return None, "no value heard"
    if kind == "phone":
        spoken = re.sub(r"\D", "", transcript)
        if len(spoken) == 10:
            value = spoken  # Prisma wrote the digits itself: trust them over a rewrite
        value = re.sub(r"\D", "", str(value))
        if not re.fullmatch(r"[6-9]\d{9}", value):
            return value, "not a 10-digit mobile number"
        return value, ""
    if kind == "number":
        try:
            number = float(value)
        except (TypeError, ValueError):
            return value, "not a number"
        number = int(number) if number.is_integer() else number
        if not field.get("min", float("-inf")) <= number <= field.get("max", float("inf")):
            return number, f"outside {field.get('min')} to {field.get('max')}"
        return number, ""
    if kind == "choice":
        ids = [o["id"] for o in field["options"]]
        return (value, "") if value in ids else (value, "not one of the options")
    if kind == "date":
        try:
            day = dt.date.fromisoformat(str(value))
        except ValueError:
            return value, "not a date"
        if day > today or (today - day).days > 120:
            return day.isoformat(), "in the future or more than 120 days ago"
        return day.isoformat(), ""
    value = str(value).strip()
    return (value, "") if 0 < len(value) <= 80 else (value, "empty or too long")


def to_value(field: dict, transcript: str, llm, usage: dict, today: dt.date) -> tuple[object, str, str]:
    """Return (value, status, note) for one field."""
    if not transcript:
        return None, "check: nothing heard", ""
    if llm is None:  # --no-llm: keep the words, a person types the value later
        return transcript, "check: not converted (--no-llm)", ""
    rule = TYPE_RULES[field["type"]].format(
        unit=field.get("unit", "as asked"), today=today.isoformat(),
        options="; ".join(f"{o['id']}: {o['label']}" for o in field.get("options", [])))
    reply = ask_evon(llm, usage, SYSTEM.format(label=field["label"], rule=rule), transcript)
    value, problem = check_value(field, reply.get("value"), transcript, today)
    return value, ("ok" if not problem else f"check: {problem}"), str(reply.get("note") or "")


# ---------------------------------------------------------------------------
# fill, part 4: the record, a CSV row and a spoken read-back
# ---------------------------------------------------------------------------

def say_value(field: dict, value) -> str:
    """How the read-back says a value: option labels, digits in groups, dates in words."""
    if field["type"] == "choice":
        label = next((o["label"] for o in field["options"] if o["id"] == value), str(value))
        return label.split(" (")[0]
    if field["type"] == "phone":
        # Digit by digit, in two groups of five: "02763" read as a number would lose its zero.
        return " ".join(value[:5]) + ", " + " ".join(value[5:])
    if field["type"] == "date":
        months = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
        day = dt.date.fromisoformat(value)
        return f"{day.day} {months[day.month - 1]}"
    if field["type"] == "number" and field["id"] == "damage_percent":
        return f"{value} प्रतिशत"
    if field["type"] == "number":
        return f"{value} {field.get('unit_hi', '')}".strip()
    return str(value)


def readback_text(form: dict, rows: list[dict]) -> str:
    fields = {f["id"]: f for f in form["fields"]}
    said = [f"{fields[r['id']]['label_hi']}: {say_value(fields[r['id']], r['value'])}"
            for r in rows if r["status"] == "ok"]
    unsure = [fields[r["id"]]["label_hi"] for r in rows if r["status"] != "ok"]
    text = "फ़ॉर्म भर गया। " + "। ".join(said) + "।"
    if unsure:
        text += " <pauses> ये दोबारा जाँच लीजिए: " + ", ".join(unsure) + "।"
    return text


def csv_header(path: Path) -> list[str]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return next(csv.reader(f), [])


def write_record(form: dict, rows: list[dict], out: Path) -> tuple[Path, Path]:
    out.mkdir(parents=True, exist_ok=True)
    record = {
        "form": form["form"],
        "filled_at": dt.datetime.now().isoformat(timespec="seconds"),
        "complete": all(r["status"] == "ok" for r in rows),
        "values": {r["id"]: r["value"] for r in rows},
        "fields": rows,
    }
    record_path = out / "record.json"
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    columns = ["filled_at", "complete"] + [f["id"] for f in form["fields"]]
    csv_path, n = out / f"{form['form']}.csv", 1  # one row per filled form; the back office imports this
    while csv_path.exists() and csv_header(csv_path) != columns:  # the form's fields changed: start a new file
        n += 1
        csv_path = out / f"{form['form']}_{n}.csv"
    new = not csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Indian scripts
        writer = csv.DictWriter(f, fieldnames=columns)
        if new:
            writer.writeheader()
        writer.writerow({"filled_at": record["filled_at"], "complete": record["complete"], **record["values"]})
    return record_path, csv_path


def fill(form_path: Path, answers_dir: Path, out: Path, use_llm: bool, reuse_heard: bool) -> None:
    import websockets  # noqa: F401  (fail here, before anything is spent, if it is not installed)

    form = load_form(form_path)
    answers = {f["id"]: read_pcm(answers_dir / f"{f['id']}.wav")
               for f in form["fields"] if (answers_dir / f"{f['id']}.wav").exists()}
    if not answers:
        raise ValueError(f"No answer WAVs in {answers_dir}. Run make-sample first, or record one WAV per field, named by its id.")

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
    billable = render_prompts(form, out / "prompts", client)
    print(f"Questions: {out / 'prompts'} ({billable} new billable characters)")

    heard_path = out / "heard.json"
    if reuse_heard and heard_path.exists():  # change the form's rules or prompts and re-convert, without re-streaming
        heard, seconds = json.loads(heard_path.read_text(encoding="utf-8")), 0.0
        print(f"Reusing what Prisma heard from {heard_path.name} (no audio streamed).")
    else:
        print(f"Listening to {len(answers)} answers in one {STT_MODEL} session, keyterms swapped per field:")
        heard, seconds = asyncio.run(listen_form(form, answers, client.api_key))
        out.mkdir(parents=True, exist_ok=True)
        heard_path.write_text(json.dumps(heard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    today, rows = dt.date.today(), []
    for field in form["fields"]:
        if field["id"] not in heard:  # still a field on the form, so the form isn't complete without it
            rows.append({"id": field["id"], "label": field["label"], "transcript": "", "value": None,
                         "status": "no recording", "note": f"{field['id']}.wav is not in the answers folder",
                         "keyterms_sent": 0, "keyterms_confirmed": 0, "prisma_latency_ms": None})
            print(f"  {field['id']:<15} {'(no ' + field['id'] + '.wav)':<36} -> {'':<20} no recording")
            continue
        h = heard[field["id"]]
        transcript = " ".join(h["texts"])
        value, status, note = to_value(field, transcript, llm, usage, today)
        rows.append({"id": field["id"], "label": field["label"], "transcript": transcript, "value": value,
                     "status": status, "note": note, "keyterms_sent": len(field.get("keyterms", [])),
                     "keyterms_confirmed": h["keyterms_confirmed"], "prisma_latency_ms": h["latency_ms"]})
        shown = "" if value is None or not use_llm else str(value)[:20]
        print(f"  {field['id']:<15} {transcript[:36]:<36} -> {shown:<20} {status}")

    text = readback_text(form, rows)
    check_tags(text)
    readback = out / "readback.wav"
    client.synthesize(text, voice=form["prompt_voice"], model=MODEL, language=form["language"],
                      audio_config=AUDIO, output_file=readback)
    billable += len(text)

    # What the agent heard, end to end: question, answer, question, answer, ... read-back. For demos and QA.
    gap = bytes(int(0.4 * RATE) * 2)
    session = b"".join(read_pcm(out / "prompts" / f"{r['id']}.wav") + gap + answers[r["id"]] + gap
                       for r in rows if r["id"] in answers)
    write_wav(out / "session.wav", session + read_pcm(readback))

    record_path, csv_path = write_record(form, rows, out)
    done = sum(r["status"] == "ok" for r in rows)
    print(f"Saved {record_path}, a row in {csv_path.name}, readback.wav and session.wav to {out}. "
          f"{done}/{len(rows)} fields filled. Billable characters: {billable}. "
          f"Audio streamed to Prisma: {seconds:.1f} s. Evon: {usage['calls']} calls, {usage['tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample answers with Timbre 3")
    m.add_argument("--form", type=Path, default=HERE / "form.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_answers")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    m.add_argument("--noise-db", type=float, default=-46.0, help="background noise level in dBFS")
    f = sub.add_parser("fill", help="ask, listen, convert and save one filled form")
    f.add_argument("--form", type=Path, default=HERE / "form.json")
    f.add_argument("--answers", type=Path, default=HERE / "sample_answers",
                   help="folder with one 16 kHz mono WAV per field, named by field id")
    f.add_argument("--out", type=Path, default=HERE / "out")
    f.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm keeps the transcripts and marks every field for checking")
    f.add_argument("--reuse-heard", action="store_true",
                   help="convert the transcripts saved in OUT/heard.json again, without streaming to Prisma")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_answers", args.force)
        make_sample(args.form, args.out, args.noise_db)
    else:
        fill(args.form, args.answers, args.out, args.llm, args.reuse_heard)


if __name__ == "__main__":
    run(main)
