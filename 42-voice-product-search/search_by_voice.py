"""Voice search for a shop's product catalogue: Prisma realtime hears short spoken searches with the catalogue's brand names as keyterms, a fuzzy match finds the product across Hindi and English script, and Timbre 3 speaks the answer.

Make the sample searches once (Timbre 3 voices three shoppers):
    python3 search_by_voice.py make-sample

Search the catalogue with them, as if the shoppers were speaking into the app now:
    python3 search_by_voice.py search
"""

from __future__ import annotations

import argparse
import asyncio
import difflib
import json
import math
import os
import random
import re
import unicodedata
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

RATE = 16000  # a phone mic records 16 kHz mono; the searches, the stream and the replies all use it, so they join without resampling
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


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


# ---------------------------------------------------------------------------
# The catalogue and the sample searches, checked before anything is paid for
# ---------------------------------------------------------------------------
LANGUAGES = ("hi-IN", "en-IN", "mr-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "pa-IN", "ta-IN", "te-IN")
MAX_KEYTERMS = 200  # Prisma takes up to 200


def load_json(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def text_list(value, where: str) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(t, str) or not t.strip() for t in value):
        raise ValueError(f"{where} must be a list of words in square brackets, like [\"गरौंदा\"], with no empty entries.")
    return [t.strip() for t in value]


def load_catalogue(path: Path) -> dict:
    cat = load_json(path)
    # The realtime stream takes exactly one language. 'codemix' still writes English brand words in English letters.
    if str(cat.get("language_code", "hi-IN")).strip() not in LANGUAGES:
        raise ValueError(f"language_code {cat.get('language_code')!r} in {path.name} must be one language code: "
                         f"{', '.join(LANGUAGES)}. The live stream takes one at a time.")
    cat["language_code"] = str(cat.get("language_code", "hi-IN")).strip()
    check_voice(cat["reply_voice"], f"reply_voice in {path.name}")
    if cat.get("reply_language", "hi-IN") not in LANGUAGES:
        raise ValueError(f"reply_language in {path.name} must be one of: {', '.join(LANGUAGES)}.")
    products = cat["products"]
    if not isinstance(products, list) or not products:
        raise ValueError(f"{path.name} has no products. Add at least one under \"products\".")
    seen = set()
    for p in products:
        pid = p["id"]
        if pid in seen:
            raise ValueError(f"Product id {pid!r} is used twice in {path.name}. Every product needs its own id.")
        seen.add(pid)
        for field in ("brand", "name", "name_hi"):
            if not str(p[field]).strip():
                raise ValueError(f"Product {pid}: '{field}' is empty.")
        if not isinstance(p["price"], (int, float)) or isinstance(p["price"], bool) or p["price"] <= 0:
            raise ValueError(f"Product {pid}: 'price' must be a number in rupees, without quotes, like 245.")
        p["aliases"] = text_list(p.get("aliases", []), f"Product {pid}: 'aliases'")
        check_tags(p["name_hi"] + p.get("size_hi", ""))
    cat["keyterms"] = text_list(cat.get("keyterms", []), f"'keyterms' in {path.name}")
    cat["all_keyterms"] = build_keyterms(cat)
    if len(cat["all_keyterms"]) > MAX_KEYTERMS:
        raise ValueError(f"{path.name} gives {len(cat['all_keyterms'])} keyterms (every brand in both scripts, plus "
                         f"'keyterms'); Prisma takes up to {MAX_KEYTERMS}. Remove some, or split the catalogue.")
    return cat


def build_keyterms(cat: dict) -> list[str]:
    """Each brand in both scripts, then the store's own words. Prisma knows 'आटा' and 'toothpaste' already;
    it is the made-up brand names it can't guess, so those are what it is told to expect."""
    terms = list(cat["keyterms"])
    for p in cat["products"]:
        terms += [p["brand"], p.get("brand_hi", "")]
    terms = [t.strip() for t in terms if t and t.strip() and "<|" not in t and "|>" not in t]
    return list(dict.fromkeys(terms))


def load_searches(path: Path, cat: dict) -> dict:
    sample = load_json(path)
    shoppers = sample["shoppers"]
    for name, s in shoppers.items():
        check_voice(s["voice"], f"shopper {name}")
        if s.get("language", "hi-IN") not in LANGUAGES:
            raise ValueError(f"Shopper {name}: 'language' must be one of: {', '.join(LANGUAGES)}.")
    ids = {p["id"] for p in cat["products"]}
    seen = set()
    for q in sample["searches"]:
        if q["id"] in seen:
            raise ValueError(f"Search id {q['id']!r} is used twice in {path.name}.")
        seen.add(q["id"])
        if q["shopper"] not in shoppers:
            raise ValueError(f"Search {q['id']}: shopper {q['shopper']!r} is not in 'shoppers'. "
                             f"Use one of: {', '.join(shoppers)}.")
        if not q["text"].strip():
            raise ValueError(f"Search {q['id']}: 'text' is empty.")
        check_tags(q["text"])
        expect = q.get("expect")
        wanted = expect if isinstance(expect, list) else [expect] if expect else []
        unknown = [e for e in wanted if e not in ids]
        if unknown:  # your own catalogue with the sample searches: there is no right answer to compare with
            print(f"  Note: search {q['id']} expects {', '.join(unknown)}, which is not in the catalogue, "
                  "so it won't be marked right or wrong.")
            q["unchecked"] = True
    if any(q.get("unchecked") for q in sample["searches"]):  # another shop may well sell what this one doesn't
        for q in sample["searches"]:
            q["unchecked"] = q.get("unchecked") or q.get("expect") is None
    if not -80 <= sample.get("noise_db", -46) <= -20:
        raise ValueError(f"'noise_db' in {path.name} must be from -80 (almost silent) to -20 (very noisy).")
    return sample


# ---------------------------------------------------------------------------
# Audio helpers: 16-bit mono WAV at 16 kHz
# ---------------------------------------------------------------------------

def read_pcm(path: Path) -> bytes:
    with wave.open(str(path)) as w:
        if w.getframerate() != RATE or w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be a 16-bit mono WAV at {RATE} Hz. Convert it with ffmpeg first.")
        return w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def wav_pcm(audio: bytes) -> bytes:
    import io

    with wave.open(io.BytesIO(audio)) as w:
        if w.getframerate() != RATE or w.getsampwidth() != 2:
            raise ValueError(f"Expected {RATE} Hz 16-bit audio, got {w.getframerate()} Hz.")
        return w.readframes(w.getnframes())


def silence(seconds: float) -> bytes:
    return bytes(int(seconds * RATE) * 2)


# ---------------------------------------------------------------------------
# make-sample: each search as its own short recording, with light room noise
# ---------------------------------------------------------------------------

def make_sample(sample_path: Path, catalogue_path: Path, out: Path) -> None:
    cat = load_catalogue(catalogue_path)
    sample = load_searches(sample_path, cat)
    client, billable = TimbreClient(), 0
    rng, sigma = random.Random(41), 32768 * 10 ** (sample.get("noise_db", -46) / 20)
    for q in sample["searches"]:
        shopper = sample["shoppers"][q["shopper"]]
        clip = array("h", wav_pcm(client.synthesize(q["text"], voice=shopper["voice"], model=MODEL,
                                                    language=shopper.get("language", "hi-IN"), audio_config=AUDIO)))
        billable += len(q["text"])
        # A shopper taps the mic, waits a moment, speaks, and stops: quiet before and after, like a real search.
        clip = array("h", silence(0.4)) + clip + array("h", silence(0.8))
        noisy = array("h", (max(-32768, min(32767, s + int(rng.gauss(0, sigma)))) for s in clip))  # fan, TV
        write_wav(out / f"{q['id']}.wav", noisy.tobytes())
        print(f"  {q['id']}  {q['shopper']:<7} {len(noisy) / RATE:4.1f}s  {q['text']}")
    print(f"Saved {len(sample['searches'])} searches to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# search, part 1: one Prisma realtime session with short-command settings
# ---------------------------------------------------------------------------
STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_BYTES = 1024  # 512 samples of 16-bit PCM: 32 ms at 16 kHz, the frame size Prisma asks for
FRAME_S = 512 / RATE
SPEECH_RMS = 400    # a frame louder than this counts as the shopper speaking, for the timing only
SETTLE_S = 1.0      # after a search, how long the line must stay quiet before the next one


def stream_headers(cat: dict, key: str, keyterms: bool) -> dict:
    headers = {
        "x-api-key-id": key,
        "model": STT_MODEL,
        "language_code": cat["language_code"],
        "format": "codemix",            # English words stay in English letters; the match handles both scripts
        "x-sample-rate": str(RATE),
        # The docs' "IVR / short commands" preset: a search is two to five words, so end it after 300 ms of
        # quiet instead of the default 500, and keep a short word like "घी" (100 ms is the floor).
        "x-min-silence-ms": "300",
        "x-min-speech-ms": "100",
        "x-min-segment-ms": "100",
        "x-vad-threshold": "0.5",       # a phone held close in a quiet room: catch a soft voice
        "x-idle-timeout-sec": "60",
    }
    if keyterms:
        headers["keyterms"] = json.dumps(cat["all_keyterms"])  # JSON with non-ASCII escaped, as the docs ask
    return headers


def last_speech_frame(pcm: bytes) -> int:
    """Index of the last frame with speech in it, so timing starts when the shopper stops, not when the clip ends."""
    last = 0
    for i in range(0, len(pcm) - FRAME_BYTES + 1, FRAME_BYTES):
        samples = array("h", pcm[i:i + FRAME_BYTES])
        if math.sqrt(sum(s * s for s in samples) / len(samples)) > SPEECH_RMS:
            last = i // FRAME_BYTES
    return last


async def listen(cat: dict, clips: dict[str, bytes], key: str, keyterms: bool) -> tuple[dict, float]:
    """Stream every search through one session, at real-time pace, and return what Prisma heard for each."""
    import websockets.exceptions

    try:
        ws = await websockets.connect(STT_STREAM_URL, additional_headers=stream_headers(cat, key, keyterms),
                                      open_timeout=15, max_size=2**20)
    except websockets.exceptions.InvalidStatus as err:
        code = err.response.status_code
        hint = " Check GNANI_API_KEY." if code in (401, 403) else ""
        raise ValueError(f"Prisma refused the stream with HTTP {code}.{hint}") from None
    except (websockets.exceptions.WebSocketException, TimeoutError, OSError) as err:
        raise ValueError(f"Could not open the Prisma stream: {err}") from None

    loop = asyncio.get_running_loop()
    inbox: asyncio.Queue = asyncio.Queue()
    heard: dict[str, dict] = {}
    open_ids: set = set()
    current = [""]
    spoke_at = [0.0]  # loop time when the current search's last speech frame was sent

    def handle(msg: dict) -> None:
        kind = msg.get("type")
        if kind == "speech_start":
            open_ids.add(msg.get("utterance_id"))
        elif kind == "transcript":
            open_ids.discard(msg.get("utterance_id"))
            h = heard[current[0]]
            if msg.get("text", "").strip():
                h["texts"].append(msg["text"].strip())
                h["answer_ms"] = max(0, round((loop.time() - spoke_at[0]) * 1000))
                h["prisma_ms"].append(msg.get("latency"))
                if msg.get("detected_language_code"):
                    h["language"] = msg["detected_language_code"]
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
        for qid, pcm in clips.items():
            current[0] = qid
            heard[qid] = {"texts": [], "answer_ms": None, "prisma_ms": [], "language": None}
            audio = pcm + bytes(-len(pcm) % FRAME_BYTES)
            last = last_speech_frame(audio)
            t0 = loop.time()
            for n, i in enumerate(range(0, len(audio), FRAME_BYTES)):  # real-time pace, like a live microphone
                delay = t0 + n * FRAME_S - loop.time()
                if delay > 0:
                    await asyncio.sleep(delay)
                await ws.send(audio[i:i + FRAME_BYTES])
                if n == last:
                    spoke_at[0] = loop.time()
                while not inbox.empty():  # handle transcripts as they arrive, so the timing is real
                    handle(inbox.get_nowait())
            await ws.send(json.dumps({"type": "commit"}))  # the shopper let go of the mic button
            seconds += len(audio) / 2 / RATE
            await drain(SETTLE_S)
    except websockets.exceptions.ConnectionClosed as err:
        raise ValueError(f"Prisma closed the stream: {err}") from None
    finally:
        await ws.close()
        if receiver:
            receiver.cancel()
    return heard, seconds


# ---------------------------------------------------------------------------
# search, part 2: fuzzy match across Hindi and English script (free, on your computer)
# ---------------------------------------------------------------------------
CONSONANTS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "n",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh",
    "ष": "sh", "स": "s", "ह": "h", "ळ": "l",
}
NUKTA = {"क": "k", "ख": "kh", "ग": "g", "ज": "z", "ड": "d", "ढ": "d", "फ": "f", "य": "y"}  # ड़ is written d in brand names (Pahadi)
VOWELS = {"अ": "a", "आ": "aa", "इ": "i", "ई": "ii", "उ": "u", "ऊ": "uu", "ऋ": "ri", "ए": "e", "ऐ": "ai",
          "ओ": "o", "औ": "au", "ऑ": "o", "ऍ": "e"}
MATRAS = {"ा": "aa", "ि": "i", "ी": "ii", "ु": "u", "ू": "uu", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o",
          "ौ": "au", "ॉ": "o", "ॅ": "e"}
VIRAMA, NUKTA_SIGN = "्", "़"
SIGNS = {"ं": "n", "ँ": "n", "ः": "h"}

# Words that say how, not what: dropped before matching. Hindi and English, in both scripts where people use both.
STOP_WORDS = set("""
का की के को में से पर वाला वाली वाले दो दीजिए दिखाइए दिखाओ दिखा चाहिए मुझे हमें एक भैया जी ज़रा थोड़ा और है हैं
वो ये यह वह कोई कुछ पैकेट डिब्बा बड़ा बड़े छोटा छोटे किलो ग्राम लीटर एमएल पाव आधा डेढ़ ढाई सवा साढ़े सौ हज़ार
तीन चार पाँच पांच छह सात आठ नौ दस बीस पचास
ka ki ke ko me mein se wala wali wale do dijiye dikhao dikhaiye chahiye mujhe bhaiya ji aur hai
the a an of and please for show me i want need some get find search pack packet big small kg g gm gram
grams ml litre liter l one two three four five half
""".split())

# How people ask for things. Dropped from a search, unless a product in the catalogue has the word in its name.
ASKING_WORDS = set("""
क्या मिलेगा मिलेगी मिलेंगे मिलता मिलती मिलते मिल जाएगा जाएगी सकता सकती सकते है हो होगा होगी लेना लेनी लेने लूँगा लूँगी लेंगे ले लो
दे दें देना देनी देंगे दीजिये दीजियेगा दीजिएगा दो भेज भेजो भेजना भेजिए भेजिये ला लाओ लाना लाइए लाइये लाकर डाल डालो डालिए डालना कर करो
करना कीजिए करिए ऑर्डर आर्डर कार्ट दिखाना दिखाइये दिखाएँ बताओ बताइए बताना रखा रखते रखे रहा रही खरीदना खरीदनी चाहता चाहती चाहिये
मैं मुझको मेरे मेरा हम हमको हमारे आप आपके आपका पास यहाँ यहां इधर घर लिए लिये भाई भईया दीदी बहन अंकल आंटी साहब सेठ बेटा सुनो सुनिए
अरे अच्छा अच्छी अच्छे बढ़िया सस्ता सस्ती सस्ते ताज़ा ताज़ी नया नई थोड़ी थोड़े कितने कितना कितनी दाम कीमत रेट भी तो बस अभी आज फिर नमस्ते हेलो
हैलो प्लीज़ प्लीज कृपया वाले पैकिट पैकेट्स पाउच थैली थैला बोतल बोतलें शीशी डिब्बी डब्बा धोने धोना माँजने मांजने वाला वाली दर्जन नग पीस टिकिया सामान चीज़ कौन कौनसा कौनसी इस उस
kya milega milegi milta lena leni dena de dedo bhej bhejo lao la do you have any is there price can could would will like get
give us we our to buy order add cart my the some more also hi hello bro sir madam sell stock want looking take let bring send
bottle bottles packets pouch bag box piece pieces kilo kilos litres liters it in on at with fresh good best cheap one
""".split())


def transliterate(text: str) -> str:
    """Devanagari to rough English letters ('गरौंदा' -> 'garaundaa'), so both scripts can be compared."""
    text = unicodedata.normalize("NFD", text)  # ज़ becomes ज + nukta, so one table covers both spellings
    out, i = [], 0
    while i < len(text):
        c = text[i]
        if c in CONSONANTS:
            sound = CONSONANTS[c]
            if i + 1 < len(text) and text[i + 1] == NUKTA_SIGN:
                sound, i = NUKTA.get(c, sound), i + 1
            nxt = text[i + 1] if i + 1 < len(text) else ""
            if nxt in MATRAS:
                out.append(sound + MATRAS[nxt])
                i += 1
            elif nxt == VIRAMA:
                out.append(sound)
                i += 1
            else:
                out.append(sound + "a")  # the vowel every Hindi consonant carries unless told otherwise
        elif c in VOWELS:
            out.append(VOWELS[c])
        elif c in SIGNS:
            out.append(SIGNS[c])
        elif c != NUKTA_SIGN:
            out.append(c)
        i += 1
    return "".join(out)


def sound_key(word: str) -> str:
    """A spelling-proof key for one word: the consonants as they sound. 'Gharonda', 'गरौंदा' and 'Garonda' all give 'grnd'."""
    w = re.sub(r"[^a-z]", "", transliterate(word).lower())
    for old, new in (("x", "ks"), ("ph", "f"), ("q", "k"), ("ck", "k"), ("ch", "1"), (r"c(?=[eiy])", "s"),
                     ("c", "k"), ("1", "c"), ("sh", "s"), ("w", "v"), ("z", "s"), ("y", "i"), ("h", "")):
        w = re.sub(old, new, w)
    skeleton = re.sub(r"(.)\1+", r"\1", re.sub(r"[aeiou]", "", w))
    # Very short words ('atta', 'chai') have almost no consonants left, so keep their vowels instead.
    return skeleton if len(skeleton) >= 2 else re.sub(r"(.)\1+", r"\1", w)


def all_words(text: str) -> list[str]:
    # Every Devanagari letter and sign, but not the full stops । and ॥ that Prisma ends a Hindi sentence with.
    return re.findall(r"[\wऀ-ॣ०-ॿ]+", unicodedata.normalize("NFC", text.lower()))


def content_words(text: str) -> list[str]:
    return [w for w in all_words(text) if w not in STOP_WORDS and not w.isdigit()]


# Pack sizes, so "दस किलो", "10 kg" and "10kg" are the same size. Weights in grams, liquids in millilitres.
SIZE_UNITS = {word: (kind, times) for kind, times, words in (
    ("g", 1, "ग्राम gram grams gm gms g"), ("g", 1000, "किलो किलोग्राम kilo kilos kg kgs kilogram"),
    ("ml", 1, "एमएल मिलीलीटर मिली ml"), ("ml", 1000, "लीटर litre litres liter liters ltr l")) for word in words.split()}
FRACTIONS = {"आधा": 0.5, "आधी": 0.5, "half": 0.5, "पाव": 0.25, "डेढ़": 1.5, "ढाई": 2.5}
PLUS_PART = {"सवा": 0.25, "साढ़े": 0.5, "पौने": -0.25}  # "साढ़े सात सौ" is 750
TIMES = {"सौ": 100, "hundred": 100, "हज़ार": 1000, "हजार": 1000}
SIZE_WORD_RE = re.compile(r"\d+(?:\.\d+)?|[a-z]+|[ऀ-ॣॱ-ॿ]+")


def same_spelling(table: dict) -> dict:
    return {unicodedata.normalize("NFC", word): value for word, value in table.items()}  # ढ़ can be typed in two ways


def number_table() -> dict[str, float]:
    english = "zero one two three four five six seven eight nine ten".split()
    other = {"पांच": 5, "छः": 6, "छे": 6, "पन्द्रह": 15}
    return same_spelling({**{w: n for n, w in enumerate(HINDI_0_99)}, **{w: n for n, w in enumerate(english)},
                          **other, **FRACTIONS})


def take_sizes(text: str) -> tuple[set, str]:
    """The pack sizes in a sentence, and the sentence without them: 'आटा दस किलो' -> {('g', 10000)}, 'आटा'."""
    text = unicodedata.normalize("NFC", text.lower())
    numbers, plus, times_of = number_table(), same_spelling(PLUS_PART), same_spelling(TIMES)
    sizes, rest, last, start, total, part = set(), "", 0, None, None, 0.0
    for match in SIZE_WORD_RE.finditer(text):
        word = match.group()
        value = float(word) if word[0].isdigit() and word.isascii() else numbers.get(word)
        if value is not None or word in plus or word in times_of:
            start = match.start() if start is None else start
            if value is not None:
                total, part = (total or 0) + value + part, 0.0
            elif word in plus:
                part = plus[word]
            else:  # "सौ" alone is 100, "सवा सौ" 125, "ढाई सौ" 250
                total, part = (total if total is not None else 1 + part) * times_of[word], 0.0
        else:
            if start is not None and word in SIZE_UNITS:
                kind, times = SIZE_UNITS[word]
                sizes.add((kind, round((total if total is not None else 1 + part) * times)))
                rest, last = rest + text[last:start] + " ", match.end()
            start, total, part = None, None, 0.0
    return sizes, rest + text[last:]


def similar(a: str, b: str, loose: bool = True) -> float:
    if len(a) <= 2 or len(b) <= 2:
        return 1.0 if a == b else 0.0  # two-letter keys only count when they are the same
    score = difflib.SequenceMatcher(None, a, b).ratio()
    if loose and (a in b or b in a):  # 'Sparkleen' heard as one word with the next one still matches
        score = max(score, 0.9)
    return score


MATCH = 0.75     # two words count as the same when their keys are at least this similar
JOINED = 0.9     # two name words said as one must be closer, or 'masala' alone would match 'chhole masala'
FOUND = 0.6      # a product needs at least this score to be offered
AMBIGUOUS = 0.1  # if the second product is this close to the first, ask which one


def joined(keys: list[str]) -> list[str]:
    """Each pair of neighbouring words as one: Prisma may write 'tooth paste' for 'toothpaste', or the reverse."""
    return [a + b for a, b in zip(keys, keys[1:])]


# The last word of a name says what the product is ("Aloo Bhujia" is bhujia), unless it is one of these.
FORM_WORDS = {sound_key(w) for w in "powder bar wash paste liquid pack पाउडर बार वॉश पेस्ट लिक्विड पैक".split()}


def score(query: dict, name_keys: list[str], brand: set) -> float:
    """How well a search fits one way of writing a product's name, from 0 to 1.

    The brand counts most (0.45), then the rest of the name (0.35), then how many words said are in the name (0.2).
    So 'क्रंचू' alone scores the same for every Krunchoo product, and the app asks which one.
    """
    words, pairs = query["words"], query["pairs"]
    if not words or not name_keys:
        return 0.0
    # Joined pairs are compared strictly: 'msl' sits inside 'krncmsl', but 'masala' alone is not 'Krunchoo Masala'.
    got = {i: max([similar(n, q) for q in words] + [similar(n, q, loose=False) for q in pairs])
           for i, n in enumerate(name_keys)}
    for i, pair in enumerate(joined(name_keys)):  # a name split in two, said as one word ('facewash')
        hit = max(similar(pair, q, loose=False) for q in words)
        if hit >= JOINED:
            got[i], got[i + 1] = max(got[i], hit), max(got[i + 1], hit)
    found = {i for i, s in got.items() if s >= MATCH}
    brand_idx = [i for i, n in enumerate(name_keys) if n in brand] or [0]
    rest_idx = [i for i in range(len(name_keys)) if i not in brand_idx]
    brand_part = sum(i in found for i in brand_idx) / len(brand_idx)
    rest_part = sum(i in found for i in rest_idx) / len(rest_idx) if rest_idx else brand_part
    covered = sum(max(similar(q, n) for n in name_keys) >= MATCH
                  or max([similar(q, n, loose=False) for n in joined(name_keys)] or [0]) >= JOINED
                  for q in words) / len(words)
    return 0.45 * brand_part + 0.35 * rest_part + 0.2 * covered


def product_keys(cat: dict) -> dict[str, dict]:
    """Every way each product can be written (English name, Hindi name, aliases), and its brand in both scripts."""
    keys = {}
    for p in cat["products"]:
        brand = {sound_key(w) for name in (p["brand"], p.get("brand_hi", "")) for w in content_words(name)}
        names = [[sound_key(w) for w in content_words(name)] for name in [p["name"], p["name_hi"], *p["aliases"]]]
        keys[p["id"]] = {"brand": brand, "names": names}
    return keys


def other_forms(word: str) -> set[str]:
    """The sound keys of a word as said, and of its plain form: आटे -> आटा, बिस्कुटों -> बिस्कुट, biscuits -> biscuit."""
    word = unicodedata.normalize("NFC", word)
    plain = re.sub(r"(?<=[a-z]{3})s$", "", re.sub(r"(?:ों|ें)$", "", re.sub(r"े$", "ा", word)))
    return {sound_key(word), sound_key(plain)}


def of_that_kind(words: list[str], keys: dict) -> bool:
    """True if the words name this kind of product ('आटा', 'toothpaste', 'masala chips'), with no brand.

    Every word must fit: 'Colgate toothpaste' must not be answered with another brand. And one must be the word that
    says what the product is: 'आलू' must not be answered with aloo bhujia."""
    said = [other_forms(w) for w in words]
    pairs = [{a + b for a in one for b in two} for one, two in zip(said, said[1:])]  # 'face wash' and 'facewash' are the same

    def fits(forms: set[str], names: list[str]) -> bool:
        return any(similar(f, n, loose=False) >= JOINED for f in forms for n in names)

    for name_keys in keys["names"]:
        start = 0
        while start < len(name_keys) - 1 and name_keys[start] in keys["brand"]:
            start += 1  # only at the start: in 'Biskoot King Glucose Biscuit' the last word is not the brand
        kind = name_keys[start:]
        at = max((i for i, n in enumerate(kind) if n not in FORM_WORDS), default=-1)
        main = kind[at:at + 1] + joined(kind[max(at - 1, 0):at + 2])
        for heard in (said, pairs):
            if heard and all(fits(w, kind + joined(kind)) for w in heard) and any(fits(w, main) for w in heard):
                return True
    return False


def find(text: str, cat: dict, keys: dict) -> dict:
    if not text.strip():
        return {"result": "not heard", "products": [], "top": []}
    sizes, text = take_sizes(text)
    in_names = {w for p in cat["products"] for name in (p["name"], p["name_hi"], *p["aliases"]) for w in all_words(name)}
    said = [w for w in content_words(text) if w not in ASKING_WORDS or w in in_names]
    words = [sound_key(w) for w in said]
    # Joined pairs come from every word, so a brand split around a filler word still matches ('शुद्धि का' = 'शुद्धिका').
    query = {"words": words, "pairs": joined([sound_key(w) for w in all_words(text)])}
    ranked = sorted(((max(score(query, n, keys[p["id"]]["brand"]) for n in keys[p["id"]]["names"]), p["id"])
                     for p in cat["products"]), reverse=True)
    top = [(round(s, 2), pid) for s, pid in ranked[:3]]
    # Only the kind was said ("आटा", "toothpaste"), with no brand: offer what the shop sells of that kind.
    kind = [p for p in cat["products"] if of_that_kind(said, keys[p["id"]])]
    exact = [p for p in kind if any(set(said) <= set(content_words(name))
                                    for name in (p["name"], p["name_hi"], *p["aliases"]))]  # साबुन, not सोयाबीन
    close = [p["id"] for p in exact or kind]
    if not close:
        close = [pid for s, pid in ranked if s >= FOUND and s >= top[0][0] - AMBIGUOUS]
    if not close:
        return {"result": "not found", "products": [], "top": top}
    if sizes and len(close) > 1:  # "दस किलो वाला" picks the pack, if one of these has that size
        size_of = {p["id"]: take_sizes(p.get("size_hi", ""))[0] for p in cat["products"]}
        close = [pid for pid in close if size_of[pid] & sizes] or close
    if len(close) > 1:
        return {"result": "ask which", "products": close, "top": top}
    return {"result": "found", "products": close, "top": top}


def is_right(found: dict, expect) -> bool:
    if expect is None:
        return found["result"] in ("not found", "not heard")
    if isinstance(expect, list):
        return found["result"] == "ask which" and sorted(found["products"]) == sorted(expect)
    return found["result"] == "found" and found["products"] == [expect]


# ---------------------------------------------------------------------------
# search, part 3: the spoken reply. Prices are said by fixed rules, so they are always exact.
# ---------------------------------------------------------------------------
HINDI_0_99 = [
    "शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ",
    "दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस",
    "बीस", "इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस",
    "तीस", "इकतीस", "बत्तीस", "तैंतीस", "चौंतीस", "पैंतीस", "छत्तीस", "सैंतीस", "अड़तीस", "उनतालीस",
    "चालीस", "इकतालीस", "बयालीस", "तैंतालीस", "चवालीस", "पैंतालीस", "छियालीस", "सैंतालीस", "अड़तालीस", "उनचास",
    "पचास", "इक्यावन", "बावन", "तिरपन", "चौवन", "पचपन", "छप्पन", "सत्तावन", "अट्ठावन", "उनसठ",
    "साठ", "इकसठ", "बासठ", "तिरसठ", "चौंसठ", "पैंसठ", "छियासठ", "सड़सठ", "अड़सठ", "उनहत्तर",
    "सत्तर", "इकहत्तर", "बहत्तर", "तिहत्तर", "चौहत्तर", "पचहत्तर", "छिहत्तर", "सतहत्तर", "अठहत्तर", "उनासी",
    "अस्सी", "इक्यासी", "बयासी", "तिरासी", "चौरासी", "पचासी", "छियासी", "सत्तासी", "अट्ठासी", "नवासी",
    "नब्बे", "इक्यानवे", "बानवे", "तिरानवे", "चौरानवे", "पचानवे", "छियानवे", "सत्तानवे", "अट्ठानवे", "निन्यानवे",
]


def rupees(price) -> str:
    """615 -> 'छह सौ पंद्रह रुपये'. Above 999, or with paise, digits are kept and Timbre reads them."""
    n = int(price)
    if n != price or not 0 < n <= 999:
        return f"{price} रुपये"
    hundreds, rest = divmod(n, 100)
    words = [HINDI_0_99[hundreds], "सौ"] if hundreds else []
    if rest:
        words.append(HINDI_0_99[rest])
    return " ".join(words) + " रुपये"


MAX_NAMED = 3  # a shopper can't keep more names than this in mind


def spoken_names(chosen: list[dict]) -> list[str]:
    """Product names for a question. Two packs of one product get their size, or their price if that is the same too."""
    names = [p["name_hi"] for p in chosen]
    for extra in (lambda p: p.get("size_hi", ""), lambda p: rupees(p["price"])):
        names = [f"{n} {extra(p)}".strip() if names.count(n) > 1 else n for n, p in zip(names, chosen)]
    return names


def reply_text(found: dict, products: dict) -> str:
    if found["result"] == "found":
        p = products[found["products"][0]]
        size = f", {p['size_hi']}" if p.get("size_hi") else ""
        return f"{p['name_hi']}{size}, {rupees(p['price'])}। कार्ट में डाल दूँ?"
    if found["result"] == "ask which":
        names = spoken_names([products[pid] for pid in found["products"]])
        if len(names) > MAX_NAMED:
            names = names[:MAX_NAMED]
            return "कई चीज़ें मिलीं, जैसे " + ", ".join(names[:-1]) + f" और {names[-1]}। कौन सी चाहिए?"
        return f"{HINDI_0_99[len(names)]} चीज़ें मिलीं: " + ", ".join(names[:-1]) + f" और {names[-1]}। कौन सी चाहिए?"
    if found["result"] == "not heard":
        return "माफ़ कीजिए, आवाज़ नहीं आई। <pauses> फिर से बोलिए।"
    return "माफ़ कीजिए, यह सामान हमारे पास नहीं मिला। <pauses> ब्रांड का नाम एक बार फिर बोलिए।"


def render(texts: dict[str, str], cat: dict, out: Path, client: TimbreClient) -> tuple[dict, int]:
    """One clip per reply. A reply said before (same words, same voice) is reused from manifest.json, so it is
    paid for once, across every run that shares this folder."""
    manifest_path = out / "manifest.json"
    manifest = load_json(manifest_path) if manifest_path.exists() else {}
    voice, language = cat["reply_voice"], cat.get("reply_language", "hi-IN")
    billable = 0
    for text in dict.fromkeys(texts.values()):
        key = f"{voice}|{language}|{text}"
        name = manifest.get(key)
        if name and (out / name).exists():
            continue
        name = f"reply_{len(manifest) + 1:03d}.wav"
        client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=out / name)
        manifest[key] = name
        billable += len(text)
        # Saved after every clip, so a run stopped half-way never pays for the same reply twice.
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {qid: out / manifest[f"{voice}|{language}|{text}"] for qid, text in texts.items()}, billable


# ---------------------------------------------------------------------------
# search: listen, match, reply, save
# ---------------------------------------------------------------------------

def search(catalogue_path: Path, audio_dir: Path, sample_path: Path, out: Path, replies_dir: Path,
           keyterms: bool, reuse_heard: bool) -> None:
    import websockets  # noqa: F401  (fail here, before anything is spent, if it is not installed)

    cat = load_catalogue(catalogue_path)
    products = {p["id"]: p for p in cat["products"]}
    if not audio_dir.is_dir():
        raise ValueError(f"{audio_dir} is missing. Run make-sample first, or pass --audio with your own folder.")
    files = sorted(audio_dir.glob("*.wav"))
    if not files:
        raise ValueError(f"There are no .wav searches in {audio_dir}. Run make-sample, or record one WAV per search.")
    clips = {f.stem: read_pcm(f) for f in files}
    expect = {}
    if sample_path.exists():  # the right answers, for the sample's own searches
        expect = {q["id"]: q.get("expect") for q in load_searches(sample_path, cat)["searches"]
                  if not q.get("unchecked")}
    keys = product_keys(cat)
    heard_path = out / "heard.json"
    if reuse_heard and not heard_path.exists():
        raise ValueError(f"{heard_path} is missing. Run search once without --reuse-heard first.")

    client = TimbreClient()
    if reuse_heard:
        heard, seconds = load_json(heard_path), 0.0
        print(f"Reusing what Prisma heard from {heard_path.name} (no audio streamed).")
    else:
        print(f"{cat['store']}: {len(cat['products'])} products, "
              f"{len(cat['all_keyterms']) if keyterms else 'no'} keyterms. "
              f"Listening to {len(clips)} searches in one {STT_MODEL} session:")
        heard, seconds = asyncio.run(listen(cat, clips, client.api_key, keyterms))
        out.mkdir(parents=True, exist_ok=True)
        heard_path.write_text(json.dumps(heard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rows, texts = [], {}
    for qid in clips:
        h = heard.get(qid, {"texts": [], "answer_ms": None})
        text = " ".join(h["texts"])
        found = find(text, cat, keys)
        texts[qid] = reply_text(found, products)
        check_tags(texts[qid])
        right = is_right(found, expect[qid]) if qid in expect else None
        rows.append({"id": qid, "heard": text, "answer_ms": h.get("answer_ms"), **found,
                     "expected": expect.get(qid), "right": right, "reply": texts[qid]})
        what = ", ".join(found["products"]) or "-"
        mark = "" if right is None else ("right" if right else "wrong")
        ms = f"{h['answer_ms']}ms" if h.get("answer_ms") is not None else "-"
        print(f"  {qid}  {ms:>6}  {text[:30]:<30} -> {found['result']:<10} {what[:44]:<44} {mark}")

    files, billable = render(texts, cat, replies_dir, client)

    # What the shoppers heard, end to end: search, reply, search, reply. For demos and checking by ear.
    session = b"".join(clips[r["id"]] + silence(0.3) + read_pcm(files[r["id"]]) + silence(0.6) for r in rows)
    write_wav(out / "session.wav", session)
    for r in rows:
        r["reply_file"] = files[r["id"]].name
    times = sorted(r["answer_ms"] for r in rows if r["answer_ms"] is not None)
    summary = {"store": cat["store"], "keyterms": len(cat["all_keyterms"]) if keyterms else 0,
               "searches": len(rows), "right": sum(bool(r["right"]) for r in rows),
               "checked": sum(r["right"] is not None for r in rows),
               "median_answer_ms": times[len(times) // 2] if times else None, "results": rows}
    (out / "results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    right = f"{summary['right']}/{summary['checked']} searches gave the expected result. " if summary["checked"] else ""
    middle = f"Median answer time: {summary['median_answer_ms']} ms after the shopper stopped. " if times else ""
    print(f"Saved results.json, session.wav and the replies to {out}. {right}{middle}"
          f"Billable characters: {billable}. Audio streamed to Prisma: {seconds:.1f} s")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make-sample", help="voice the sample searches with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_searches.json")
    m.add_argument("--catalogue", type=Path, default=HERE / "catalogue.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_recordings")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    s = sub.add_parser("search", help="hear each search, find the product and speak the answer")
    s.add_argument("--catalogue", type=Path, default=HERE / "catalogue.json")
    s.add_argument("--audio", type=Path, default=HERE / "sample_recordings",
                   help="folder with one 16 kHz mono WAV per search")
    s.add_argument("--expected", type=Path, default=HERE / "sample_searches.json",
                   help="the right answers, to score the sample searches (skipped if the file is missing)")
    s.add_argument("--out", type=Path, default=HERE / "out" / "search")
    s.add_argument("--replies", type=Path, default=None,
                   help="folder for the spoken replies (default: OUT/replies). Point two runs at one folder to pay once")
    s.add_argument("--keyterms", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-keyterms listens without the brand names, to compare")
    s.add_argument("--reuse-heard", action="store_true",
                   help="match the transcripts saved in OUT/heard.json again, without streaming to Prisma")
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_recordings", args.force)
        make_sample(args.sample, args.catalogue, args.out)
    else:
        replies = args.replies or args.out / "replies"  # inside OUT, so a dry run's beeps never mix with real replies
        search(args.catalogue, args.audio, args.expected, args.out, replies, args.keyterms, args.reuse_heard)


if __name__ == "__main__":
    run(main)
