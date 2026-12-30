"""Hindi voice typing: speak Hindi and get typed Devanagari text, with spoken commands for punctuation and new lines.

Open the typing page in your browser (http://127.0.0.1:8788):
    python3 type_hindi_by_voice.py open

Type out a recording instead of the microphone:
    python3 type_hindi_by_voice.py type-recording --audio sample_letter.wav --out out

Make the sample recording again (Timbre 3 reads sample_letter.json aloud):
    python3 type_hindi_by_voice.py make-sample --out out/sample_letter.wav
"""

from __future__ import annotations

import argparse
import io
import json
import os
import queue
import random
import re
import threading
import time
import unicodedata
import wave
import webbrowser
from array import array
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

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
# The typing rules: which words are commands, and how text is put together
# ---------------------------------------------------------------------------

MARKS = "।,?!:;"  # what a command may type, besides the three below. Add a mark here to use it in commands.json
LONGEST = 6  # words in the longest command
SPECIAL = {"new line": "\n", "new paragraph": "\n\n", "undo": ""}
END_MARKS = "।॥.,?!:;"  # marks Prisma may add by itself at the end of a phrase
QUOTES = "\"'“”‘’"


FORMATS = {"digits": "transcribe", "words": "verbatim"}  # "numbers" in commands.json -> Prisma's format


def simple(word: str) -> str:
    """One spelling for comparing: no punctuation, no nukta dot (ड़, फ़), one nasal mark, no joiners, small letters."""
    word = unicodedata.normalize("NFD", word).replace("\u093c", "").replace("ँ", "ं")
    return "".join(c for c in word if unicodedata.category(c)[0] in "LMN").casefold()


def load_rules(path: Path) -> dict:
    """Read commands.json and check every row, so a typing mistake there is found before you speak."""
    rules = json.loads(path.read_text(encoding="utf-8"))
    if not 300 <= rules["pause_ms"] <= 3000:
        raise ValueError('"pause_ms" must be between 300 and 3000.')
    if not isinstance(rules["keep_automatic_marks"], bool):
        raise ValueError('"keep_automatic_marks" must be true or false, without quotes.')
    if rules["numbers"] not in FORMATS:
        raise ValueError('"numbers" must be "digits" (12) or "words" (बारह).')
    lookup: dict[str, str] = {}
    for row in rules["commands"]:
        if row["write"] not in SPECIAL and (len(row["write"]) != 1 or row["write"] not in MARKS):
            raise ValueError(f'"write": {row["write"]!r} is not something a command can type. '
                             f'Use one of {" ".join(MARKS)} or {", ".join(SPECIAL)}.')
        if not isinstance(row["say"], list) or not row["say"]:
            raise ValueError(f'"say" for {row["write"]!r} must be a list of phrases, like ["पूर्ण विराम"].')
        for phrase in row["say"]:
            key = "".join(map(simple, phrase.split()))
            if not key:
                raise ValueError(f'A phrase under "say" for {row["write"]!r} is empty.')
            if len(phrase.split()) > LONGEST:
                raise ValueError(f"The phrase {phrase!r} is too long. A command can have at most {LONGEST} words.")
            if lookup.get(key, row["write"]) != row["write"]:
                raise ValueError(f"The phrase {phrase!r} is used for two commands. Keep it in one of them.")
            lookup[key] = row["write"]
    rules["lookup"] = lookup
    rules["as_words"] = {"".join(map(simple, p.split())) for p in rules["write_as_words"]} - {""}
    # Prisma is told to expect the command phrases. Without this it turns a spoken "पूर्ण विराम" into a mark or
    # leaves it out, and the rules below never see it.
    phrases = [p for row in rules["commands"] for p in row["say"]] + rules["write_as_words"]
    rules["request"] = {"model": STT_MODEL, "language_code": rules["language"], "format": FORMATS[rules["numbers"]],
                        "keyterms": json.dumps([p for p in phrases if not p.isascii()], ensure_ascii=False)}
    return rules


def split_commands(heard: str, rules: dict) -> tuple[list[str], list[str]]:
    """Split one phrase into its words and the commands at its very end, in spoken order.

    Only words right before the pause can be a command. "नई लाइन बिछाई गई" keeps its words, because the phrase
    goes on. "सिर्फ़ शब्द" just before a command turns it back into ordinary words.
    """
    words, found = heard.split(), []
    while words:
        for n in range(min(LONGEST, len(words)), 0, -1):  # longest first
            key = "".join(map(simple, words[-n:]))
            if key in rules["lookup"]:
                break
        else:
            break
        before = words[:-n]
        for k in range(1, min(3, len(before)) + 1):
            if "".join(map(simple, before[-k:])) in rules["as_words"]:
                lead = before[:-k]
                if lead:  # the comma Prisma writes for the little stop before "सिर्फ़ शब्द"
                    lead[-1] = lead[-1].rstrip(END_MARKS)
                return lead + [w.strip(END_MARKS + QUOTES) for w in words[-n:]], found[::-1]
        found.append(rules["lookup"][key])
        words = before
    return words, found[::-1]


def add_words(text: str, words: str) -> str:
    return text + ("" if not text or text[-1] in " \n([\"'“‘" else " ") + words


def add_command(text: str, write: str) -> str:
    text = text.rstrip(" ")
    if write == "new paragraph" and text.endswith("\n"):  # "नई लाइन" was said first: one more makes the empty line
        return text + "\n"
    if write in SPECIAL:
        return text + SPECIAL[write]
    if text and text[-1] in END_MARKS:  # "?" after a mark that is already there replaces it
        text = text[:-1]
    return text + write


def type_phrase(before: str, heard: str, rules: dict, as_words: bool = False, paused: bool = True) -> dict:
    """Add one phrase to the text before the cursor.

    Returns the new text, the commands used, and undo=True if the phrase before this one should be taken out.
    as_words=True types everything, commands included. paused=False means the phrase was cut because it was too
    long, not because the speaker paused, so nothing at its end is a command.
    """
    words, commands = (heard.split(), []) if as_words or not paused else split_commands(heard, rules)
    spoken = " ".join(words)
    if paused and not rules["keep_automatic_marks"]:
        spoken = spoken.rstrip(END_MARKS + " ")  # a pause is not always the end of a sentence
    if not any(simple(w) for w in words):
        spoken = ""
    text, undo = add_words(before, spoken) if spoken else before, False
    for write in commands:
        if write != "undo":
            text = add_command(text, write)
        elif text != before:
            text = before  # "... पिछला हटाओ" in the same breath: only this phrase goes
        else:
            undo = True
    return {"text": text, "commands": commands, "undo": undo}


# ---------------------------------------------------------------------------
# Cut the sound into phrases at the pauses
# ---------------------------------------------------------------------------

FRAME_MS = 20
LEAD_FRAMES = 15      # 0.3 s kept before the first word, so its first sound is not lost
MIN_LOUD_FRAMES = 8   # under 0.16 s of sound is a click or a cough, not a word
MAX_PHRASE_S = 25     # Prisma REST takes up to 30 s a request
RATES = (8000, 16000, 22050, 24000, 32000, 44100, 48000, 96000)


def pcm_to_wav(pcm: bytes, rate: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


class PhraseCutter:
    """Feed it sound as it arrives; it hands back a phrase each time the speaker pauses."""

    def __init__(self, rate: int, pause_ms: int):
        if rate not in RATES:
            raise ValueError(f"The sound is at {rate} Hz. It must be one of {', '.join(map(str, RATES))}.")
        self.rate = rate
        self.frame_bytes = 2 * (rate * FRAME_MS // 1000)
        self.pause_frames = max(1, pause_ms // FRAME_MS)
        self.rest = b""
        self.levels: deque[float] = deque(maxlen=10_000 // FRAME_MS)  # the last 10 s, to learn the room's own noise
        self.limit = 150.0
        self.lead: deque[bytes] = deque(maxlen=LEAD_FRAMES)
        self.at = 0          # frames heard so far
        self._clear()

    def _clear(self) -> None:
        self.frames: list[bytes] = []
        self.frame_levels: list[float] = []
        self.loud, self.quiet = 0, 0

    def _phrase(self, frames: list[bytes], paused: bool) -> list[dict]:
        start = (self.at - len(self.frames)) * FRAME_MS / 1000
        return [{"pcm": b"".join(frames), "at_s": round(max(start, 0), 2), "paused": paused}]

    def _frame(self, frame: bytes) -> list[dict]:
        samples = array("h", frame)
        level = (sum(s * s for s in samples) / len(samples)) ** 0.5
        self.levels.append(level)
        self.at += 1
        if self.at % 10 == 0:  # speech is anything well above the quietest 5% of the last 10 s
            floor = sorted(self.levels)[len(self.levels) // 20]
            self.limit = min(max(3 * floor, 150.0), 1500.0)
        is_loud = level > self.limit
        if not self.frames:
            if not is_loud:
                self.lead.append(frame)
                return []
            self.frames, self.frame_levels = [*self.lead], [0.0] * len(self.lead)
            self.lead.clear()
        self.frames.append(frame)
        self.frame_levels.append(level)
        self.loud += is_loud
        self.quiet = 0 if is_loud else self.quiet + 1
        if self.quiet >= self.pause_frames:
            return self.finish()
        if len(self.frames) * FRAME_MS >= MAX_PHRASE_S * 1000:
            # No pause for a long time: cut at the quietest moment of the last 5 s and carry the rest over.
            tail = 5000 // FRAME_MS
            cut = len(self.frames) - tail + min(range(tail), key=self.frame_levels[-tail:].__getitem__)
            done = self._phrase(self.frames[:cut], paused=False)
            self.frames, self.frame_levels = self.frames[cut:], self.frame_levels[cut:]
            self.loud = sum(x > self.limit for x in self.frame_levels)
            return done
        return []

    def feed(self, pcm: bytes) -> list[dict]:
        data, done = self.rest + pcm, []
        whole = len(data) - len(data) % self.frame_bytes
        for i in range(0, whole, self.frame_bytes):
            done += self._frame(data[i:i + self.frame_bytes])
        self.rest = data[whole:]
        return done

    def finish(self) -> list[dict]:
        """The speaker paused or pressed Stop: hand over what has been said."""
        done = self._phrase(self.frames, paused=True) if self.loud >= MIN_LOUD_FRAMES else []
        self._clear()
        return done


def read_recording(path: Path) -> tuple[int, bytes]:
    # A recorder that streams or was cut off leaves no real length in the header, so it is worked out from the data.
    with wave.open(io.BytesIO(fix_wav_header(path.read_bytes()))) as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError(f'{path.name} must be a 16-bit mono WAV. Convert it: ffmpeg -i "{path.name}" -ac 1 -ar 16000 '
                             f'-c:a pcm_s16le "{path.stem}_mono.wav"')
        return w.getframerate(), w.readframes(w.getnframes())


# ---------------------------------------------------------------------------
# Prisma: one REST request per phrase
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
LAST_REQUEST = [0.0]


def gnani_key() -> str:
    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    return key


def transcribe(phrase: dict, rate: int, request: dict, key: str) -> str:
    """The words of one phrase, as Prisma heard them."""
    import requests

    wav = pcm_to_wav(phrase["pcm"], rate)
    for attempt in range(1, TRIES + 1):
        if not os.getenv("TIMBRE_DRY_RUN"):  # Prisma takes 60 requests a minute
            time.sleep(max(0.0, LAST_REQUEST[0] + 1.05 - time.monotonic()))
        LAST_REQUEST[0] = time.monotonic()
        try:
            response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                     files={"audio_file": ("phrase.wav", wav, "audio/wav")}, data=request, timeout=30)
            problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
        except requests.RequestException as err:  # a dropped connection: send the phrase again
            response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return (response.json().get("transcript") or "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)
    raise AssertionError("unreachable")


# ---------------------------------------------------------------------------
# type-recording: a WAV file in, a text file out
# ---------------------------------------------------------------------------

def type_recording(audio: Path, rules: dict, out: Path) -> None:
    rate, pcm = read_recording(audio)
    cutter = PhraseCutter(rate, rules["pause_ms"])
    phrases = cutter.feed(pcm) + cutter.finish()
    if not phrases:
        raise ValueError(f"No speech was found in {audio.name}. Check that it plays, and that it is loud enough.")
    key = gnani_key()
    sent = sum(len(p["pcm"]) for p in phrases) / 2 / rate
    print(f"{audio.name}: {len(pcm) / 2 / rate:.1f} s, {len(phrases)} phrases. Prisma hears, and then what is typed:")
    text, history, log = "", [], []
    for phrase in phrases:
        heard = transcribe(phrase, rate, rules["request"], key)
        result = type_phrase(text, heard, rules, paused=phrase["paused"])
        if result["undo"]:
            text = history.pop() if history else text
        elif result["text"] != text:
            history.append(text)
            text = result["text"]
        used = f"   [{' + '.join(result['commands'])}]" if result["commands"] else ""
        print(f"  {phrase['at_s']:5.1f}s  {heard}{used}")
        log.append({"at_s": phrase["at_s"], "heard": heard, "commands": result["commands"]})
    out.mkdir(parents=True, exist_ok=True)
    save_text(out / "typed.txt", text + "\n")
    (out / "heard.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n{text}\n\nSaved typed.txt and heard.json to {out}. Audio sent to Prisma: {sent:.1f} s")


# ---------------------------------------------------------------------------
# open: the typing page. The browser sends the microphone's sound here; this program talks to Prisma.
# ---------------------------------------------------------------------------

PAGE = HERE / "typing_page.html"  # plain HTML, edit it freely
MAX_POST = 20 * 1024 * 1024


class Dictation:
    """One press of Start: sound goes in, phrases come out in the order they were spoken."""

    def __init__(self, rate: int, rules: dict, key: str):
        self.rate, self.request, self.key = rate, rules["request"], key
        self.cutter = PhraseCutter(rate, rules["pause_ms"])
        self.todo: queue.Queue = queue.Queue()
        self.lock, self.ready, self.waiting = threading.Lock(), [], 0
        threading.Thread(target=self._work, daemon=True).start()

    def add(self, pcm: bytes, stop: bool) -> dict:
        with self.lock:
            phrases = self.cutter.feed(pcm) + (self.cutter.finish() if stop else [])
            self.waiting += len(phrases)
            for phrase in phrases:
                self.todo.put(phrase)
            if stop:
                self.todo.put(None)
            ready, self.ready = self.ready, []
            return {"phrases": ready, "waiting": self.waiting, "speaking": bool(self.cutter.frames)}

    def _work(self) -> None:
        while (phrase := self.todo.get()) is not None:
            item = {"heard": "", "paused": phrase["paused"]}
            try:
                item["heard"] = transcribe(phrase, self.rate, self.request, self.key)
                print(f"  heard: {item['heard']}")
            except Exception as err:  # never lose a phrase silently: the page marks the gap and shows why
                item["error"] = str(err)
                print(f"  A phrase was lost: {err}")
            with self.lock:
                self.ready.append(item)
                self.waiting -= 1


def make_handler(rules: dict, key: str, port: int):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    sessions: dict[str, Dictation] = {}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:  # keep the terminal for what was heard
            pass

        def reply(self, body: bytes, kind: str, status: int = 200) -> None:
            self.send_response(status)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def reply_json(self, data: dict, status: int = 200) -> None:
            self.reply(json.dumps(data, ensure_ascii=False).encode(), "application/json", status)

        def do_GET(self) -> None:
            if self.headers.get("Host") not in hosts:
                return self.send_error(403)
            if self.path == "/":
                return self.reply(PAGE.read_bytes(), "text/html")
            if self.path == "/commands":
                return self.reply_json({"commands": rules["commands"], "write_as_words": rules["write_as_words"]})
            return self.send_error(404)

        def do_POST(self) -> None:
            # Any web page can try to send requests to this computer. Only our own page may use your account.
            origin = urlparse(self.headers.get("Origin", ""))
            if self.headers.get("Host") not in hosts or origin.scheme != "http" or origin.netloc not in hosts:
                return self.send_error(403)
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_POST:
                return self.send_error(413)
            body, url = self.rfile.read(length), urlparse(self.path)
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                if url.path == "/start":
                    return self.reply_json(self.start(json.loads(body)))
                if url.path == "/audio" and query.get("id") in sessions:
                    return self.reply_json(sessions[query["id"]].add(body, query.get("stop") == "1"))
                if url.path == "/type":
                    ask = json.loads(body)
                    return self.reply_json(type_phrase(ask["before"], ask["heard"], rules, ask.get("as_words", False),
                                                       ask.get("paused", True)))
            except (ValueError, KeyError, OSError) as err:
                return self.reply_json({"error": str(err)}, 400)
            return self.send_error(404)

        def start(self, ask: dict) -> dict:
            sessions.clear()  # one dictation at a time
            sample = read_recording(HERE / "sample_letter.wav") if ask.get("sample") else None
            session_id = f"{random.getrandbits(64):x}"
            sessions[session_id] = Dictation(sample[0] if sample else int(ask["rate"]), rules, key)
            if sample:
                sessions[session_id].add(sample[1], stop=True)
            return {"id": session_id}

    return Handler


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # on Windows this would let two copies share one port


def open_page(rules: dict, port: int, browser: bool) -> None:
    if not 1024 <= port <= 65535:
        raise ValueError("--port must be between 1024 and 65535.")
    key = gnani_key()
    try:
        server = Server(("127.0.0.1", port), make_handler(rules, key, port))  # this computer only
    except OSError:
        raise ValueError(f"Port {port} is already in use. Close the other window running this program, "
                         f"or add --port {port + 1}.") from None
    server.daemon_threads = True
    url = f"http://127.0.0.1:{port}"
    print(f"Typing page: {url}\nKeep this window open while you type. Press Ctrl+C here to stop.")
    if browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nClosed the typing page.")
    finally:
        server.server_close()


# ---------------------------------------------------------------------------
# make-sample: Timbre 3 reads the sample letter aloud, one phrase at a time
# ---------------------------------------------------------------------------

SAMPLE_AUDIO = AudioConfig(sample_rate=16000)  # enough for speech, and a small file
SAMPLE_GAP_S = 1.2  # the pause after each phrase


def make_sample(script: Path, out: Path) -> None:
    sample = json.loads(script.read_text(encoding="utf-8"))
    if sample["voice"] not in VOICES:
        raise ValueError(f"'{sample['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    for line in sample["say"]:
        check_tags(line)
    client, rate = TimbreClient(), SAMPLE_AUDIO["sample_rate"]
    pause = array("h", bytes(2 * int(SAMPLE_GAP_S * rate)))
    track, char_count = array("h", pause), 0
    for line in sample["say"]:
        audio = client.synthesize(line, voice=sample["voice"], language=sample["language"], audio_config=SAMPLE_AUDIO)
        char_count += len(line)
        with wave.open(io.BytesIO(audio)) as w:
            clip = array("h", w.readframes(w.getnframes()))
        print(f"  {len(track) / rate:5.1f}s  {len(clip) / rate:4.1f}s  {line}")
        track.extend(clip)
        track.extend(pause)
    rng = random.Random(7)
    for i, value in enumerate(track):  # a quiet room is never perfectly silent
        track[i] = max(-32768, min(32767, value + int(rng.gauss(0, 20))))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(pcm_to_wav(track.tobytes(), rate))
    print(f"Saved {out} ({len(track) / rate:.1f} s). Characters: {char_count}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    o = sub.add_parser("open", help="open the typing page in your browser")
    o.add_argument("--port", type=int, default=8788)
    o.add_argument("--browser", action=argparse.BooleanOptionalAction, default=True)
    t = sub.add_parser("type-recording", help="type out a WAV recording")
    t.add_argument("--audio", type=Path, default=HERE / "sample_letter.wav", help="16-bit mono WAV")
    t.add_argument("--out", type=Path, default=HERE / "out")
    for p in (o, t):
        p.add_argument("--commands", type=Path, default=HERE / "commands.json", help="the spoken commands")
    m = sub.add_parser("make-sample", help="read the sample letter aloud with Timbre 3")
    m.add_argument("--script", type=Path, default=HERE / "sample_letter.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_letter.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_letter.wav", args.force)
        make_sample(args.script, args.out)
    elif args.command == "open":
        open_page(load_rules(args.commands), args.port, args.browser)
    else:
        type_recording(args.audio, load_rules(args.commands), args.out)


if __name__ == "__main__":
    run(main)
