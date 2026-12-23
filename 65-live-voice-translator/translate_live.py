"""Live voice translator: you speak one Indian language, the other person hears another, in a stock voice or your own cloned voice.

Make the sample speaker once (a Timbre 3 voice reads the Tamil lines and the consent statement):
    python3 translate_live.py make-sample

Translate the sample, streamed at the speed it was spoken:
    python3 translate_live.py translate --audio sample_speaker/speech.wav --out out

Clone your voice, with your spoken consent, and translate in it:
    python3 translate_live.py clone --consent consent.json --out out/my_voice.json
    python3 translate_live.py translate --my-voice out/my_voice.json --out out/cloned

Use your own microphone, in a web page (http://127.0.0.1:8765):
    python3 translate_live.py serve
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import datetime as dt
import io
import json
import math
import os
import re
import statistics
import struct
import time
import unicodedata
import wave
from array import array
from contextlib import ExitStack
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
TAG_RE = re.compile(r"<([^<>\n]+)>")

LANGUAGES = {  # code: (name, the script its letters belong to)
    "hi-IN": ("Hindi", "DEVANAGARI"), "ta-IN": ("Tamil", "TAMIL"), "te-IN": ("Telugu", "TELUGU"),
    "kn-IN": ("Kannada", "KANNADA"), "ml-IN": ("Malayalam", "MALAYALAM"), "mr-IN": ("Marathi", "DEVANAGARI"),
    "bn-IN": ("Bengali", "BENGALI"), "gu-IN": ("Gujarati", "GUJARATI"), "pa-IN": ("Punjabi", "GURMUKHI"),
    "en-IN": ("English", "LATIN"),
}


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


def check_language(code: str, where: str) -> None:
    if code not in LANGUAGES:
        raise ValueError(f"'{code}' ({where}) is not a language this program knows. Choose one of: {', '.join(LANGUAGES)}.")


def load_settings(path: Path) -> dict:
    """translator.json, checked before anything is sent."""
    s = json.loads(path.read_text(encoding="utf-8"))
    check_language(s["speak"], f"speak in {path.name}")
    check_language(s["hear"], f"hear in {path.name}")
    if s["speak"] == s["hear"]:
        raise ValueError(f"speak and hear in {path.name} are both {s['speak']}. Give two different languages.")
    if s["speaker_is"] not in ("man", "woman"):
        raise ValueError(f"speaker_is in {path.name} must be \"man\" or \"woman\".")
    check_voice(s["stock_voice"], f"stock_voice in {path.name}")
    if not str(s.get("topic", "")).isascii():
        raise ValueError(f"topic in {path.name} is sent as a connection header, so write it in English letters.")
    if not isinstance(s.get("names", {}), dict):
        raise ValueError(f"names in {path.name} must be a list of pairs in {{ }}, like \"கார்த்திக்\": \"कार्तिक\".")
    return s


def open_wav(path: Path):
    try:
        return wave.open(str(path))
    except (EOFError, wave.Error):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it to a 16-bit WAV.") from None


def read_mono(path: Path) -> tuple[int, bytes]:
    """A recording as one mono PCM stream (stereo is mixed down)."""
    with open_wav(path) as w:
        rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        data = w.readframes(w.getnframes())
    if width != 2 or rate not in STREAM_RATES:
        raise ValueError(f"{path.name} must be a 16-bit WAV at one of {STREAM_RATES} Hz (it is {8 * width}-bit, {rate} Hz).")
    samples = array("h", data)
    if channels > 1:
        samples = array("h", (sum(samples[i:i + channels]) // channels for i in range(0, len(samples), channels)))
    return rate, samples.tobytes()


def write_wav(path: Path, pcm: bytes, rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


# ---------------------------------------------------------------------------
# make-sample: Timbre 3 plays the speaker, so no real person's voice is needed
# ---------------------------------------------------------------------------

MIC = AudioConfig(sample_rate=16000)  # what a laptop or headset microphone is usually streamed at
REFERENCE = AudioConfig(sample_rate=44100)  # the highest rate voice cloning accepts: more of the voice to learn from


def make_sample(sample_path: Path, out: Path) -> None:
    sample = json.loads(sample_path.read_text(encoding="utf-8"))
    voice, language, lines, consent = sample["voice"], sample["language"], sample["lines"], sample["consent"]
    check_voice(voice, f"voice in {sample_path.name}")
    check_language(language, f"language in {sample_path.name}")
    for text in [*lines, consent]:
        check_tags(text)

    client, rate = TimbreClient(), MIC["sample_rate"]
    track, billable = array("h", bytes(rate)), 0  # half a second before Karthik starts
    for text in lines:
        audio = client.synthesize(text, voice=voice, language=language, audio_config=MIC)
        with wave.open(io.BytesIO(audio)) as w:
            clip = array("h", w.readframes(w.getnframes()))
        print(f"  {len(track) / rate:5.1f}s  {len(clip) / rate:4.1f}s  {text}")
        track.extend(clip)
        track.extend(array("h", bytes(2 * int(sample["gap_s"] * rate))))  # he waits for the translation
        billable += len(text)
    write_wav(out / "speech.wav", track.tobytes(), rate)
    client.synthesize(consent, voice=voice, language=language, audio_config=REFERENCE, output_file=out / "consent.wav")
    billable += len(consent)
    with wave.open(str(out / "consent.wav")) as w:
        length = w.getnframes() / w.getframerate()
    print(f"  consent statement  {length:.1f}s")
    print(f"Saved speech.wav ({len(track) / rate:.1f} s) and consent.wav to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# clone: spoken consent first, then a voice fingerprint in a file on this computer
# ---------------------------------------------------------------------------

CLONE_MODEL = "vachana-vc-v1"  # takes a speaker_embedding instead of a voice name and a language
EMBED_URL = "https://api.vachana.ai/api/v1/tts/voice-clone/embeddings"
STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
VOICE_MATCH_MIN = 0.70  # cosine similarity between the recording and the test clip
TEST_LINES = {  # one short line, so you can hear your cloned voice before you use it on anyone
    "hi-IN": "नमस्ते, यह मेरी आवाज़ है, और अब यह हिंदी भी बोलती है।",
    "en-IN": "Hello, this is my voice, and now it speaks English too.",
}


def post(send, what: str):
    """Send a request, retrying 429 and 5xx answers like the Timbre client does."""
    import requests

    for attempt in range(1, TRIES + 1):
        try:
            response = send()
        except requests.RequestException as err:
            raise TimbreError(f"Could not reach the API for {what}: {err}") from None
        if response.status_code == 200:
            return response
        if response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise TimbreError(f"{what} returned {response.status_code}: {response.text[:200].strip()}{hint}")
        if attempt == TRIES:
            raise TimbreError(f"{what} returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {what} returned {response.status_code}.")
        time.sleep(2 * attempt)


def check_consent(consent: dict, language: str | None) -> None:
    """Stop unless the speaker's consent is still valid and, if a language is given, covers it."""
    if dt.date.today() > dt.date.fromisoformat(consent["expires_on"]):
        raise ValueError(f"The consent from {consent['speaker']} expired on {consent['expires_on']}. "
                         "Ask the speaker again, record a new statement and run clone again.")
    if language and language not in consent["allowed_languages"]:
        raise ValueError(f"The speaker's consent covers {', '.join(consent['allowed_languages'])}, not {language}. "
                         "Use the stock voice, or ask the speaker and record a new statement.")


def embed(key: str, name: str, audio: bytes) -> dict:
    """Voice Clone Embeddings: a recording in, a voice fingerprint out."""
    import requests

    response = post(lambda: requests.post(EMBED_URL, headers={"X-API-Key-ID": key},
                                          files={"audio_file": (name, audio, "audio/wav")}, timeout=60),
                    "Voice Clone Embeddings")
    return response.json()["data"]["voice_clone_embedding"]


def voice_match(a: dict, b: dict) -> float:
    """Cosine similarity of two embeddings: near 1 is the same voice."""
    def vector(e: dict) -> list[float]:
        raw, size = base64.b64decode(e["embedding"]), math.prod(e["shape"])
        if len(raw) == size * 4:  # float32; otherwise raw bfloat16, the top half of a float32
            return list(struct.unpack(f"<{size}f", raw))
        return [struct.unpack("<f", b"\x00\x00" + raw[i:i + 2])[0] for i in range(0, len(raw), 2)]

    x, y = vector(a), vector(b)
    return sum(p * q for p, q in zip(x, y)) / (math.sqrt(sum(p * p for p in x) * sum(q * q for q in y)) or 1.0)


def clone(consent_path: Path, out: Path) -> None:
    import requests

    consent = json.loads(consent_path.read_text(encoding="utf-8"))
    check_consent(consent, None)
    phrases = consent["statement_must_include"]
    if not phrases or not consent["allowed_languages"]:
        raise ValueError(f"statement_must_include and allowed_languages in {consent_path.name} need at least one entry each.")
    for language in consent["allowed_languages"]:
        check_language(language, f"allowed_languages in {consent_path.name}")
    reference = consent_path.parent / consent["reference_file"]
    with open_wav(reference) as w:
        length = w.getnframes() / w.getframerate()
    if not 5 <= length <= 30:
        raise ValueError(f"{reference.name} is {length:.1f} s. Voice cloning needs 5 to 30 s of one person speaking clearly.")

    key, audio = TimbreClient().api_key, reference.read_bytes()
    # The recording is the consent: the speaker has to say it in the voice that gets cloned.
    heard = post(lambda: requests.post(
        STT_URL, headers={"X-API-Key-ID": key}, files={"audio_file": (reference.name, audio, "audio/wav")},
        data={"model": STT_MODEL, "language_code": consent["statement_language"], "format": "verbatim"},
        timeout=60), "Prisma").json().get("transcript", "")
    if os.getenv("TIMBRE_DRY_RUN"):
        print("  consent    not checked (the pretend Prisma can't understand words)")
    else:
        missing = [p for p in phrases if p not in heard]
        if missing:
            raise ValueError(f"The recording does not contain the consent statement (missing: {', '.join(missing)}). "
                             f"Prisma heard: {heard[:120]!r}. No voice was cloned.")
        print(f"  consent    heard in {reference.name} ({length:.1f} s): {heard[:70]}...")

    embedding = embed(key, reference.name, audio)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"consent": consent, "speaker_embedding": embedding}, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print(f"  voice      saved to {out}. Keep this file private: anyone who has it can speak in this voice.")

    language = consent["allowed_languages"][0]
    text = TEST_LINES.get(language)
    if not text:
        print(f"Cloned. Billable characters: 0. Prisma audio: {length:.1f} s")
        return
    speaker = Speaker(key, language, None, embedding)
    pcm = b"".join(speaker.say(text))
    speaker.close()
    test = out.with_name(out.stem + "_test.wav")
    write_wav(test, pcm, VOICE_RATE)
    time.sleep(0 if os.getenv("TIMBRE_DRY_RUN") else 1.1)  # the API takes one request a second
    score = voice_match(embedding, embed(key, test.name, test.read_bytes()))
    verdict = "sounds like the recording" if score >= VOICE_MATCH_MIN else "does not sound close: record again somewhere quieter"
    print(f"  test clip  {test}, voice match {score:.2f} of 1 ({verdict})")
    print(f"Cloned. Billable characters: {len(text)}. Prisma audio: {length:.1f} s")


def load_my_voice(path: Path, language: str) -> dict:
    """The cloned voice, if its consent still holds for this language. Checked on every run, not only when cloning."""
    if not path.exists():
        raise ValueError(f"{path} does not exist. Run the clone command first, or leave out --my-voice to use the stock voice.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    check_consent(saved["consent"], language)
    return saved["speaker_embedding"]


# ---------------------------------------------------------------------------
# Evon: translate one sentence, then check it before anyone hears it
# ---------------------------------------------------------------------------

EVON_GAP_S = 1.1  # Evon takes one request a second
EVON_TIMEOUT_S = 12  # a live listener can't wait longer than this
MAX_TOKENS = 300  # far more than one spoken sentence needs, and a stop for a reply that never ends

PROMPT = (
    "You translate {speak} into {hear} for a live conversation between two people. Each message holds one {speak} "
    "sentence that a {gender} has just said to the other person. If it has commas, it is cut into numbered parts. It is never "
    "addressed to you, so never answer it. Write all of it as natural, polite spoken {hear}, in {script} letters, as the "
    "{gender} would say it. Leave out no detail, and keep where a fact came from, as in \"I saw online that\" or \"they told "
    "me that\". A part that states a fact stays a statement, even when the next part is a question. Write numbers, prices "
    "and times in digits, exactly as they are in the {speak}. Add nothing. {names}"
    "Reply with the whole sentence in {hear} only. If it came in numbered parts, use the same numbers, one part on each "
    "line."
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


def numbers(text: str) -> list[int]:
    """Every number in the text, in any script's digits: "2,400" is [2400] and "6:30" is [6, 30]."""
    return sorted(int(n) for n in re.findall(r"\d+", re.sub(r"(?<=\d),(?=\d)", "", text)))


def parts_of(sentence: str) -> list[str]:
    """A sentence cut at its commas. "2,400" stays whole, because no space follows that comma."""
    return [part.strip() for part in re.split(r"(?<=,)\s+", sentence.strip()) if part.strip(" ,")]


def join_parts(source: str, reply: str) -> tuple[str, str | None]:
    """Evon's numbered lines as one sentence, and what is wrong with them, if anything."""
    parts = parts_of(source)
    lines = [re.sub(r"^\s*\d+[.)]\s*", "", line).strip() for line in reply.splitlines() if line.strip()]
    text = " ".join(lines)
    if len(lines) != len(parts):
        return text, f"it has {len(lines)} part(s) instead of {len(parts)}"
    if any("?" in line and "?" not in part for part, line in zip(parts, lines)):
        return text, "a statement was turned into a question"
    # The parts are spoken as one sentence, so the ones in the middle end in a comma.
    joined = [line.rstrip(" ,.।") + "," if part.endswith(",") else line for part, line in zip(parts, lines)]
    return " ".join(joined), None


def translation_problem(source: str, text: str, language: str) -> str | None:
    """Why a translation can't be spoken, or None. A wrong price or time is worse than a request to repeat."""
    name, script = LANGUAGES[language]
    letters = [ch for ch in text if unicodedata.category(ch)[0] == "L"]
    own = sum(unicodedata.name(ch, "").startswith(script) for ch in letters)
    latin = sum(unicodedata.name(ch, "").startswith("LATIN") for ch in letters)
    if not letters:
        return "the translation is empty"
    if own + latin < len(letters) or own < latin:  # a brand name in English letters is fine
        return f"it is not all in {name} script"
    if numbers(source) != numbers(text):
        return "the numbers don't match what was said"
    if source.rstrip().endswith("?") and "?" not in text:  # the AI answered it for the other person
        return "a question was not translated as a question"
    if len(source) > 20 and len(text) < 0.5 * len(source):  # "850 rupees" for "the taxi fare is 850 rupees"
        return "it is much shorter than what was said"
    if len(text) > 3 * len(source) + 40:
        return "it is much longer than what was said"
    return None


class Interpreter:
    """Translates with Evon, or replays saved translations in order (--no-llm)."""

    def __init__(self, settings: dict, replay: Path | None):
        self.language, self.tokens, self.calls, self.last_call = settings["hear"], 0, 0, 0.0
        self.speak, self.hear = LANGUAGES[settings["speak"]][0], LANGUAGES[settings["hear"]][0]
        self.script = LANGUAGES[settings["hear"]][1].capitalize()
        self.before = ""  # the last sentence, for context
        self.saved = json.loads(replay.read_text(encoding="utf-8"))["lines"] if replay else None
        names = settings.get("names") or {}
        self.system = PROMPT.format(
            speak=self.speak, hear=self.hear, script=self.script, gender=settings["speaker_is"],
            names=f"Write these names like this: {', '.join(f'{a} = {b}' for a, b in names.items())}. " if names else "")
        self.llm = None
        if replay:
            return
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import AsyncOpenAI

        logging.getLogger("httpx").setLevel(logging.WARNING)  # keep request URLs out of the output
        self.llm = AsyncOpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_api_key(), max_retries=0,
                               timeout=EVON_TIMEOUT_S)

    async def ask(self, source: str, fix: str | None) -> str:
        import openai

        # A labelled form, ending where the translation goes. Sent as plain chat turns, a question reads like one for
        # the AI, which then answers it instead of translating it.
        # Numbered parts, because in one piece "my son has a fever, is there a doctor?" can come back as two questions,
        # or with a detail missing. One part gets no number: "1. Your room is 204" can come back as just "204".
        parts = parts_of(source)
        if len(parts) > 1:
            numbered = "\n".join(f"{n}. {part}" for n, part in enumerate(parts, 1))
            ask = f"{self.speak}:\n{numbered}\n\n{self.hear}:"
        else:
            ask = f"{self.speak}: {source}\n{self.hear}:"
        if self.before:  # enough to know who "she" is
            ask = f"(Said just before, for context only: {self.before})\n\n{ask}"
        if fix:
            ask = f"Your last translation was refused: {fix}. Write it in {self.hear}, in {self.script} letters.\n\n{ask}"
        messages = [{"role": "system", "content": self.system}, {"role": "user", "content": ask}]
        for attempt in (1, 2):  # a live listener is waiting, so one retry and no long pauses
            await asyncio.sleep(max(0.0, self.last_call + EVON_GAP_S - time.monotonic()))
            self.last_call = time.monotonic()
            try:
                reply = await self.llm.chat.completions.create(
                    model=os.environ["LLM_MODEL"], messages=messages, temperature=0.6 if fix else 0.2, max_tokens=MAX_TOKENS,
                    **thinking_off())
                break
            except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
                if attempt == 2:
                    raise TimeoutError(f"Evon is busy ({err.__class__.__name__})") from None
            except openai.APIStatusError as err:
                hint = ("" if err.status_code not in (401, 403)
                        else " Your key needs LLM access." if "scope" in str(err).lower()
                        else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
                raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
        self.calls += 1
        self.tokens += getattr(reply.usage, "total_tokens", 0) or 0
        text = (reply.choices[0].message.content or "") if reply.choices else ""
        return re.sub(r"[<>*_`#\"“”]", "", text)  # tags and markdown would be spoken

    async def translate(self, number: int, source: str) -> tuple[str, str | None]:
        """(translation, None), or (translation, why it must not be spoken)."""
        if self.saved is not None:
            line = self.saved[number - 1]["translation"] if number <= len(self.saved) else ""
            return line, None if line else "no saved translation for this sentence"
        problem = None
        for _ in range(2):
            try:
                text, problem = join_parts(source, await self.ask(source, problem))
            except TimeoutError as err:
                return "", str(err)
            problem = problem or translation_problem(source, text, self.language)
            if problem is None:
                break
        self.before = source
        return text, problem


# ---------------------------------------------------------------------------
# Timbre realtime: one connection, one sentence at a time, sound as soon as it exists
# ---------------------------------------------------------------------------

SPEAK_URL = "wss://api.vachana.ai/api/v1/tts"
VOICE_RATE = 24000
# Raw PCM has no header, so each piece can be played the moment it arrives.
VOICE = AudioConfig(sample_rate=VOICE_RATE, container="raw")


def speakable(text: str) -> str:
    """Clock times the way people say them: "6:30" becomes "6 30", and "6:00" becomes "6".

    The cloned voice reads "6:30" out in English, as "six hours thirty minutes"."""
    return re.sub(r"\b(\d{1,2}):(\d{2})\b", lambda t: t[1] if int(t[2]) == 0 else f"{t[1]} {t[2]}", text)


class Speaker:
    """Speaks in a stock Timbre 3 voice, or in a cloned voice when an embedding is given."""

    def __init__(self, key: str, language: str, voice: str | None, embedding: dict | None):
        self.key, self.ws, self.stack, self.billable = key, None, ExitStack(), 0
        self.body = ({"model": CLONE_MODEL, "speaker_embedding": embedding} if embedding else
                     {"model": MODEL, "voice": voice, "language": language})

    def open(self) -> None:
        from websockets.sync import client

        self.close()
        try:
            self.ws = self.stack.enter_context(client.connect(
                SPEAK_URL, additional_headers={"X-API-Key-ID": self.key}, open_timeout=15, max_size=None))
        except Exception as err:  # bad key, no network, gateway refusal
            hint = " Check GNANI_API_KEY." if re.search(r"\b40[13]\b", str(err)) else ""
            raise TimbreError(f"Could not open the Timbre connection: {err}.{hint}") from None

    def close(self) -> None:
        self.stack.close()
        self.ws = None

    def say(self, text: str):
        """Yield 16-bit PCM as it arrives."""
        from websockets.exceptions import WebSocketException

        self.billable += len(text)
        for attempt in range(1, TRIES + 1):
            got, odd = False, b""
            try:
                if self.ws is None:
                    self.open()
                for chunk in self._request(text):
                    chunk = odd + chunk  # a piece can end halfway through a 16-bit sample
                    cut = len(chunk) - len(chunk) % 2
                    chunk, odd = chunk[:cut], chunk[cut:]
                    if chunk:
                        got = True
                        yield chunk
            except (WebSocketException, TimeoutError) as err:  # the connection can drop while nobody speaks
                self.close()
                if got:
                    raise TimbreError(f"The Timbre connection dropped in the middle of a sentence: {err}") from None
            if got:
                return
        raise TimbreError(f"Timbre sent no sound on all {TRIES} tries for: {text[:40]!r}. Try again in a minute.")

    def _request(self, text: str):
        self.ws.send(json.dumps({"text": text, "audio_config": VOICE, **self.body}))
        started = False
        while True:
            message = json.loads(self.ws.recv(timeout=15))
            kind, data = message.get("type"), message.get("data") or {}
            if kind == "error":
                raise TimbreError(f"Timbre said: {message.get('message', message)}")
            if kind == "start":
                started = True
            elif started and data.get("audio"):
                yield base64.b64decode(data["audio"])
            elif started and kind == "complete":  # one that comes before "start" belongs to the sentence before
                return


# ---------------------------------------------------------------------------
# The live pipeline: Prisma hears, Evon translates, Timbre speaks, all at once
# ---------------------------------------------------------------------------

LISTEN_URL = "wss://api.vachana.ai/stt/v3/stream"
STREAM_RATES = (8000, 16000, 44100, 48000)
FRAME_BYTES = 1024  # Prisma takes 1,024-byte frames: 512 samples of 16-bit mono
MAX_SPEECH_S = 12.0  # someone who never pauses is still translated this often
TAIL_S = 2.5  # after the last frame, how long to wait for the last words
PLAYER_LEAD_S = 0.1  # the player holds back this much, so a late piece doesn't cause a gap
SESSION_S = 14 * 60  # Prisma ends a session at 15 minutes


class LiveTranslator:
    """Three queues in a row, so sentence 2 is being heard while sentence 1 is being spoken."""

    def __init__(self, settings: dict, interpreter: Interpreter, speaker: Speaker, silence_ms: int, emit):
        self.settings, self.interpreter, self.speaker, self.silence_ms = settings, interpreter, speaker, silence_ms
        self.emit = emit  # emit(kind, data): "heard", "refused", "sound" and "spoken"
        self.items: list[dict] = []
        self.sound: list[tuple[float, bytes]] = []  # (when the listener hears it, PCM)
        self.streamed_s = 0.0
        self.t0 = time.monotonic()
        self.levels: list[tuple[float, float]] = []  # (time, loudness) of the frames sent
        self.closed_at = 0.0
        self.play_end = 0.0

    def now(self) -> float:
        return time.monotonic() - self.t0

    def headers(self, rate: int) -> dict:
        headers = {
            "x-api-key-id": self.speaker.key,
            "model": STT_MODEL,
            "language_code": self.settings["speak"],
            "format": "transcribe",  # numbers as digits, so they can be compared after translation
            "x-sample-rate": str(rate),
            "x-min-silence-ms": str(self.silence_ms),  # a pause this long ends the sentence
            "x-max-speech-s": str(MAX_SPEECH_S),
            "x-idle-timeout-sec": "300",  # the other person may talk for a while
        }
        if self.settings.get("topic"):
            headers["topic"] = self.settings["topic"]
        if self.settings.get("names"):
            headers["keyterms"] = json.dumps(list(self.settings["names"]))  # non-ASCII is escaped, as headers need
        return headers

    async def run(self, frames, rate: int) -> None:
        import websockets.exceptions

        try:
            ws = await websockets.connect(LISTEN_URL, additional_headers=self.headers(rate), open_timeout=15)
            hello = json.loads(await ws.recv())
        except websockets.exceptions.InvalidStatus as err:
            code = err.response.status_code
            raise ValueError(f"Prisma refused the connection with HTTP {code}."
                             + (" Check GNANI_API_KEY." if code in (401, 403) else "")) from None
        except (websockets.exceptions.WebSocketException, TimeoutError, OSError) as err:
            raise ValueError(f"Could not open the Prisma connection: {err}") from None
        if hello.get("type") != "connected":
            raise ValueError(f"Prisma did not accept the settings: {hello.get('message', hello)}")
        await asyncio.to_thread(self.speaker.open)  # both connections are ready before the first word

        heard, translated = asyncio.Queue(), asyncio.Queue()
        self.t0 = time.monotonic()
        tasks = [asyncio.create_task(job) for job in (
            self._send(ws, frames, rate), self._hear(ws, heard), self._translate(heard, translated), self._speak(translated))]
        try:
            await asyncio.gather(*tasks)
        except websockets.exceptions.ConnectionClosed as err:
            raise ValueError(f"The Prisma connection closed early: {err}") from None
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            await ws.close()
            await asyncio.to_thread(self.speaker.close)

    async def _send(self, ws, frames, rate: int) -> None:
        async for frame in frames:
            await ws.send(frame)
            samples = array("h", frame)
            self.levels.append((self.now(), math.sqrt(sum(s * s for s in samples) / len(samples))))
            del self.levels[:-3000]
            self.streamed_s += len(samples) / rate
        await ws.send(json.dumps({"type": "commit"}))  # close the sentence it may still be holding
        await asyncio.sleep(TAIL_S)
        await ws.close()

    def _speech_end(self, closed_at: float, seconds: float) -> float:
        """When the speaker really stopped: the last loud frame before the pause that ended the sentence."""
        if seconds >= MAX_SPEECH_S - 0.2:
            return closed_at  # cut while still talking
        floor = sorted(level for _, level in self.levels)[len(self.levels) // 10] if self.levels else 0
        limit = closed_at - self.silence_ms / 1000 + 0.15
        loud = [at for at, level in self.levels if level > max(4 * floor, 300) and at <= limit]
        return loud[-1] if loud else limit

    async def _hear(self, ws, heard: asyncio.Queue) -> None:
        async for raw in ws:
            message = json.loads(raw) if isinstance(raw, str) else {}
            if message.get("type") == "processing":
                self.closed_at = self.now()
            elif message.get("type") == "error":
                print(f"  Prisma said: {message.get('message')}")
            elif message.get("type") == "transcript" and message.get("text", "").strip():
                item = {"n": len(self.items) + 1, "heard": message["text"].strip(), "translation": "", "problem": None,
                        "speech_end_s": self._speech_end(self.closed_at or self.now(),
                                                         (message.get("audio_duration_ms") or 0) / 1000),
                        "heard_at_s": self.now()}
                self.items.append(item)
                self.emit("heard", item)
                await heard.put(item)
        await heard.put(None)

    async def _translate(self, heard: asyncio.Queue, translated: asyncio.Queue) -> None:
        while (item := await heard.get()) is not None:
            item["translation"], item["problem"] = await self.interpreter.translate(item["n"], item["heard"])
            item["translated_at_s"] = self.now()
            if item["problem"]:
                self.emit("refused", item)
            else:
                await translated.put(item)
        await translated.put(None)

    async def _speak(self, translated: asyncio.Queue) -> None:
        loop = asyncio.get_running_loop()
        while (item := await translated.get()) is not None:
            def work() -> None:
                for pcm in self.speaker.say(speakable(item["translation"])):
                    loop.call_soon_threadsafe(self._sound, item, pcm, self.now())
            await asyncio.to_thread(work)
            self.emit("spoken", item)

    def _sound(self, item: dict, pcm: bytes, at: float) -> None:
        """One piece of speech arrived. Work out when the listener hears it: after the sentence before it."""
        if "first_sound_at_s" not in item:
            item["first_sound_at_s"] = at
            start = max(at + PLAYER_LEAD_S, self.play_end)
            item["plays_at_s"] = self.play_end = start
            item["delay"] = {
                "words": item["heard_at_s"] - item["speech_end_s"],
                "translation": item["translated_at_s"] - item["heard_at_s"],
                "first_sound": at - item["translated_at_s"],
                "queue": start - at,  # waiting for the sentence before to finish, plus the player's head start
                "total": start - item["speech_end_s"],
            }
        start = max(self.play_end, at)
        self.sound.append((start, pcm))
        self.play_end = start + len(pcm) / 2 / VOICE_RATE
        self.emit("sound", pcm)


async def play_at_real_speed(pcm: bytes, rate: int):
    """Send a recording the way a microphone would: one frame at a time, at the speed it was spoken."""
    pcm += bytes(2 * rate)  # a second of quiet, so the last sentence is closed
    pcm += bytes(-len(pcm) % FRAME_BYTES)
    start, frame_s = time.monotonic(), FRAME_BYTES / 2 / rate
    for i in range(0, len(pcm), FRAME_BYTES):
        wait = start + i / FRAME_BYTES * frame_s - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)
        yield pcm[i:i + FRAME_BYTES]


# ---------------------------------------------------------------------------
# What gets saved and printed
# ---------------------------------------------------------------------------

def print_item(kind: str, item) -> None:
    if kind == "heard":
        print(f"  {item['n']}  {item['heard']}")
    elif kind == "refused":
        print(f"     NOT SPOKEN: {item['problem']}. {item['translation']}")
    elif kind == "spoken":
        d = item["delay"]
        print(f"     {item['translation']}")
        print(f"     heard {d['total']:.1f}s after the speaker stopped: words {d['words']:.1f} + translation "
              f"{d['translation']:.1f} + first sound {d['first_sound']:.1f} + queue {d['queue']:.1f}")


def summary(live: LiveTranslator) -> str:
    delays = [item["delay"]["total"] for item in live.items if "delay" in item]
    spoken = f"{len(delays)} of {len(live.items)} sentences spoken"
    return spoken + (f". Delay: median {statistics.median(delays):.1f} s, longest {max(delays):.1f} s" if delays else "")


def usage(live: LiveTranslator) -> str:
    return (f"Billable characters: {live.speaker.billable}. Prisma audio: {live.streamed_s:.1f} s. "
            f"Evon: {live.interpreter.calls} call(s), {live.interpreter.tokens} tokens")


def save(live: LiveTranslator, out: Path, settings: dict, speech: tuple[int, bytes] | None) -> None:
    """The sound, the sentences side by side, and Evon's translations for --no-llm. A microphone recording is never saved."""
    out.mkdir(parents=True, exist_ok=True)
    write_wav(out / "translation.wav", b"".join(pcm for _, pcm in live.sound), VOICE_RATE)
    if speech:  # what someone in the room would hear: the speaker, then each translation when it really came
        rate, pcm = speech
        original = array("h", pcm)
        track = array("h", (original[int(i * rate / VOICE_RATE)] for i in range(int(len(original) * VOICE_RATE / rate))))
        track.extend(array("h", bytes(2 * max(0, int((live.play_end + 0.5) * VOICE_RATE) - len(track)))))
        for at, piece in live.sound:
            for i, s in enumerate(array("h", piece), int(at * VOICE_RATE)):
                track[i] = max(-32768, min(32767, track[i] + s))
        write_wav(out / "conversation.wav", track.tobytes(), VOICE_RATE)
    speak, hear = LANGUAGES[settings["speak"]][0], LANGUAGES[settings["hear"]][0]
    rows = [f"# {speak} to {hear}", "", f"{summary(live)}.", "",
            f"| | {speak} (what Prisma heard) | {hear} (what was spoken) | Delay | Words | Translation | First sound | Queue |",
            "|---|---|---|---|---|---|---|---|"]
    for item in live.items:
        if d := item.get("delay"):
            times = " | ".join(f"{d[k]:.1f} s" for k in ("total", "words", "translation", "first_sound", "queue"))
            rows.append(f"| {item['n']} | {item['heard']} | {item['translation']} | {times} |")
        else:
            rows.append(f"| {item['n']} | {item['heard']} | **Not spoken:** {item['problem']} | | | | | |")
    (out / "sentences.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    lines = [{"heard": item["heard"], "translation": "" if item["problem"] else item["translation"]} for item in live.items]
    (out / "translations.json").write_text(json.dumps({"lines": lines}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build(args, emit) -> LiveTranslator:
    """Check every file and setting, then put the pipeline together. Nothing is sent yet."""
    settings = load_settings(args.settings)
    if not 200 <= args.silence_ms <= 2000:
        raise ValueError("--silence-ms must be between 200 and 2000.")
    embedding = load_my_voice(args.my_voice, settings["hear"]) if args.my_voice else None
    interpreter = Interpreter(settings, None if args.llm else args.replay)
    speaker = Speaker(TimbreClient().api_key, settings["hear"], settings["stock_voice"], embedding)
    return LiveTranslator(settings, interpreter, speaker, args.silence_ms, emit)


def voice_name(args, settings: dict) -> str:
    return "the speaker's cloned voice" if args.my_voice else f"the stock voice {settings['stock_voice']}"


def translate(args) -> None:
    speech = read_mono(args.audio)
    live = build(args, print_item)
    s, (rate, pcm) = live.settings, speech
    print(f"{args.audio.name}: {len(pcm) / 2 / rate:.1f} s of {LANGUAGES[s['speak']][0]}, streamed at real speed. "
          f"The listener hears {LANGUAGES[s['hear']][0]} in {voice_name(args, s)}.")
    asyncio.run(live.run(play_at_real_speed(pcm, rate), rate))
    if not live.items:
        raise ValueError(f"Prisma heard no speech in {args.audio.name}. Check that it has a voice in it, in {LANGUAGES[s['speak']][0]}.")
    save(live, args.out, s, speech)
    print(f"{summary(live)}.")
    print(f"Saved conversation.wav, translation.wav, sentences.md and translations.json to {args.out}. {usage(live)}")


# ---------------------------------------------------------------------------
# serve: the same pipeline with your microphone, in a web page
# ---------------------------------------------------------------------------

async def microphone(chunks: asyncio.Queue):
    """Frames of exactly 1,024 bytes from whatever sizes the browser sends, until it stops or the session is full."""
    buffer, start = b"", time.monotonic()
    while time.monotonic() - start < SESSION_S and (chunk := await chunks.get()) is not None:
        buffer += chunk
        while len(buffer) >= FRAME_BYTES:
            yield buffer[:FRAME_BYTES]
            buffer = buffer[FRAME_BYTES:]


def serve(args) -> None:
    from aiohttp import WSMsgType, web

    settings = build(args, None).settings  # find mistakes in the files now, not when someone presses Start
    sample = read_mono(args.audio)
    busy = asyncio.Lock()

    async def page(_request):
        return web.FileResponse(HERE / "translator.html")

    async def websocket(request):
        # Any web page can try to open a connection to this computer. Only our own page may spend your credits.
        if request.headers.get("Origin") not in (f"http://127.0.0.1:{args.port}", f"http://localhost:{args.port}"):
            raise web.HTTPForbidden(text="Open the page from this program.")
        socket = web.WebSocketResponse(max_msg_size=2**20)
        await socket.prepare(request)
        await socket.send_json({"event": "config", "data": {
            "speak": LANGUAGES[settings["speak"]][0], "hear": LANGUAGES[settings["hear"]][0],
            "speak_code": settings["speak"], "hear_code": settings["hear"],
            "voice": voice_name(args, settings), "rate": VOICE_RATE}})
        first = await socket.receive()  # {"source": "sample"} or {"source": "mic", "rate": 48000}
        if first.type != WSMsgType.TEXT:
            return socket
        start = json.loads(first.data)
        if busy.locked():
            await socket.send_json({"event": "error", "data": "The translator is already running in another tab."})
            return socket
        if start.get("source") == "mic" and start.get("rate") not in STREAM_RATES:
            await socket.send_json({"event": "error", "data": f"This microphone runs at {start.get('rate')} Hz, which Prisma can't "
                                                              "take. Set it to 48000 Hz in your computer's sound settings."})
            return socket
        async with busy:
            events, chunks = asyncio.Queue(), asyncio.Queue()

            def emit(kind, data) -> None:
                print_item(kind, data)
                events.put_nowait((kind, data if kind == "sound" else dict(data)))

            async def listen() -> None:  # microphone sound from the page, until Stop or the tab closes
                async for message in socket:
                    if message.type == WSMsgType.BINARY:
                        chunks.put_nowait(message.data)
                    elif message.type == WSMsgType.TEXT:
                        break
                chunks.put_nowait(None)

            async def send() -> None:
                while (event := await events.get()) is not None:
                    kind, data = event
                    try:
                        await (socket.send_bytes(data) if kind == "sound" else socket.send_json({"event": kind, "data": data}))
                    except ConnectionError:
                        return  # the tab was closed

            live = build(args, emit)
            rate, frames = (start["rate"], microphone(chunks)) if start["source"] == "mic" else (
                sample[0], play_at_real_speed(sample[1], sample[0]))
            print(f"Started: {start['source']}.", flush=True)
            listener, sender = asyncio.create_task(listen()), asyncio.create_task(send())
            job = asyncio.create_task(live.run(frames, rate))
            if start["source"] != "mic":  # Stop ends the sample at once; a microphone run finishes its last sentence
                listener.add_done_callback(lambda _: job.cancel())
            try:
                await job
                events.put_nowait(("done", {"summary": summary(live)}))
            except asyncio.CancelledError:
                events.put_nowait(("done", {"summary": "Stopped"}))
            except (TimbreError, ValueError, OSError) as err:
                print(f"  Error: {err}", flush=True)
                events.put_nowait(("error", {"message": str(err)}))
            events.put_nowait(None)
            await sender
            listener.cancel()
            if live.items:
                save(live, args.out, settings, None)
            print(f"{summary(live)}. {usage(live)}", flush=True)
        await socket.close()
        return socket

    app = web.Application()
    app.add_routes([web.get("/", page), web.get("/ws", websocket)])
    print(f"Open http://127.0.0.1:{args.port} in your browser. The voice is {voice_name(args, settings)}. "
          "Press Ctrl+C here to stop.", flush=True)
    web.run_app(app, host="127.0.0.1", port=args.port, access_log=None, print=None)
    print("Stopped.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make-sample", help="voice the sample speaker with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_speaker.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_speaker")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    c = sub.add_parser("clone", help="clone a voice from a recording of its owner giving consent")
    c.add_argument("--consent", type=Path, default=HERE / "consent.json")
    c.add_argument("--out", type=Path, default=HERE / "out/my_voice.json")
    t = sub.add_parser("translate", help="translate a recording as if it were being spoken now")
    s = sub.add_parser("serve", help="translate your microphone in a web page")
    for p in (t, s):
        p.add_argument("--audio", type=Path, default=HERE / "sample_speaker/speech.wav", help="16-bit WAV")
        p.add_argument("--settings", type=Path, default=HERE / "translator.json")
        p.add_argument("--my-voice", type=Path, help="speak in the cloned voice in this file, made by clone")
        p.add_argument("--silence-ms", type=int, default=600, help="how long a pause ends a sentence (default 600)")
        p.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                       help="--no-llm replays --replay instead of asking Evon (free)")
        p.add_argument("--replay", type=Path, default=HERE / "sample_translations.json")
        p.add_argument("--out", type=Path, default=HERE / "out")
    s.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_speaker", args.force)
        make_sample(args.sample, args.out)
    elif args.command == "clone":
        clone(args.consent, args.out)
    elif args.command == "translate":
        translate(args)
    else:
        serve(args)


if __name__ == "__main__":
    run(main)
