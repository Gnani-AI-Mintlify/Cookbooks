"""A text to speech MCP server: it lets an AI app such as Claude or Cursor speak with a Gnani voice (Timbre 3).

See what an AI app asks and what the server answers, without an AI app:
    python3 speech_server.py demo
Print the settings to paste into your AI app:
    python3 speech_server.py setup
The AI app starts the server by itself, with this command:
    python3 speech_server.py serve
"""

from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
import queue
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import wave
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field  # installed together with mcp

# Default files live next to this script, so it works from any folder. An AI app starts it from a folder of its own.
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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech, and half the file size of 48 kHz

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
TAG_RE = re.compile(r"<(/?[A-Za-z](?:[^<>\n]{0,38}[^<>\s])?)>")  # not "5 < 10 and 12 > 3"

LANGUAGES = {  # code: (name, the script its letters belong to, as Unicode names it)
    "hi-IN": ("Hindi", "DEVANAGARI"),
    "en-IN": ("English", "LATIN"),
    "bn-IN": ("Bengali", "BENGALI"),
    "gu-IN": ("Gujarati", "GUJARATI"),
    "kn-IN": ("Kannada", "KANNADA"),
    "ml-IN": ("Malayalam", "MALAYALAM"),
    "mr-IN": ("Marathi", "DEVANAGARI"),
    "pa-IN": ("Punjabi", "GURMUKHI"),
    "ta-IN": ("Tamil", "TAMIL"),
    "te-IN": ("Telugu", "TELUGU"),
}
Language = Literal["hi-IN", "en-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "pa-IN", "ta-IN", "te-IN"]
MALE = {"Avinash", "Shubham", "Prakash", "Devansh", "Yashraj", "Harshad"}
MAX_REQUEST = 2048  # the most characters Timbre 3 takes in one request
MAX_RAW = 10_000  # longer text is refused before it is even cleaned
LINK_RE = re.compile(r"https?://\S+|\bwww\.\w\S*", re.I)
FILE_NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,59}")
RESERVED = {"con", "prn", "aux", "nul", *(f"{p}{n}" for p in ("com", "lpt") for n in range(1, 10))}  # Windows keeps these


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
def load_settings(path: Path) -> dict:
    settings = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(settings, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}.")
    known = {"voices", "speed", "max_characters_per_request", "daily_character_cap"}
    for key in known - settings.keys():
        raise ValueError(f"{path.name} needs a \"{key}\" setting.")
    for key in settings.keys() - known:
        raise ValueError(f"\"{key}\" in {path.name} is not a setting. Use: {', '.join(sorted(known))}.")
    if not isinstance(settings["voices"], dict) or settings["voices"].keys() != LANGUAGES.keys():
        raise ValueError(f"\"voices\" in {path.name} needs one line for each of: {', '.join(LANGUAGES)}.")
    for language, voice in settings["voices"].items():
        if voice not in VOICES:
            raise ValueError(f"'{voice}' ({language} in {path.name}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
    if isinstance(settings["speed"], bool) or settings["speed"] not in SPEEDS:
        raise ValueError(f"\"speed\" in {path.name} must be one of: {', '.join(map(str, SPEEDS))}.")
    for key, high in (("max_characters_per_request", MAX_REQUEST), ("daily_character_cap", 1_000_000)):
        value = settings[key]
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= high:
            raise ValueError(f"\"{key}\" in {path.name} must be a whole number from 1 to {high}.")
    return settings


# ---------------------------------------------------------------------------
# Checks. Each message is read by the AI, which can then correct its request, so it says what to do next.
# ---------------------------------------------------------------------------
def clean(text: str) -> str:
    """Drop what an AI writes for the eye: bold marks, headings, bullets, emoji and line breaks."""
    if "```" in text:
        raise ValueError("The text has a code block. Code can't be read aloud. Say in words what it does.")
    text = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    text = text.replace("℃", "°C").replace("℉", "°F").replace("\ufe0f", "")
    text = re.sub(r"\[([^\[\]\n]{1,300})\]\([^()\s]{1,2000}\)", r"\1", text)  # [words](link) -> words
    if LINK_RE.search(text):
        raise ValueError("The text has a web address. Leave it out, or say in words what it is.")
    text = re.sub(r"^[ ]*(?:#{1,6}|[-*•])[ ]+", "", text, flags=re.M)
    # Only marks in pairs around words go, so 2**10, 5*3 and snake_case stay as they are.
    text = re.sub(r"(?<![\w*])\*\*(?=[^\s*])([^*\n]{1,300})\*\*", r"\1", text)
    text = re.sub(r"(?<![\w*])\*(?=[^\s*])([^*\n]{1,300})\*(?!\w)", r"\1", text)
    text = re.sub(r"(?<!\w)_(?=[^\s_])([^_\n]{1,300})_(?!\w)", r"\1", text)
    # Emoji go. The joiners \u200c and \u200d stay, because they change how Indian scripts are read.
    text = "".join(c for c in text if c in "\n\u200c\u200d°^"
                   or unicodedata.category(c) not in ("So", "Sk", "Cc", "Cf", "Co", "Cn"))
    stop = "।" if re.search(r"[\u0900-\u097F]", text) else "."
    lines = [line for line in (" ".join(part.split()) for part in text.split("\n")) if line]
    # A line break can't be heard, so a line without an end mark gets one. "Dal" and "Rice" don't run together.
    return " ".join([*(line if line[-1] in ".!?।:,;>" else line + stop for line in lines[:-1]), *lines[-1:]])


def check_letters(text: str, language: str) -> None:
    """The voice reads the script it's told to expect, so the letters must match the language code."""
    name, script = LANGUAGES[language]
    letters = {c for c in TAG_RE.sub("", text) if c.isalpha() and c not in "µªº" and unicodedata.category(c) != "Lm"}
    found = {unicodedata.name(c, "?").split()[0] for c in letters}
    if not found and not any(c.isdigit() for c in text):
        raise ValueError("There are no words to say in the text.")
    others = found - {script, "LATIN"}  # English words inside a Hindi sentence are fine
    if others:
        fits = [code for code, (_, s) in LANGUAGES.items() if s in others]
        if not fits:
            raise ValueError(f"These letters can't be read aloud: {', '.join(sorted(others)).title()}. "
                             f"The languages are {', '.join(n for n, _ in LANGUAGES.values())}.")
        raise ValueError(f"The text has {', '.join(sorted(others)).title()} letters, but language is {language} ({name}). "
                         f"Set language to {' or '.join(fits)}, with one language in each request.")
    if found and script not in found:
        raise ValueError(f"The {name} text is in English letters, so the voice would say it wrongly. "
                         f"Write it in {script.title()} script and send it again.")


def check_text(text: str, language: str, settings: dict) -> str:
    limit = settings["max_characters_per_request"]
    if len(text) <= MAX_RAW:
        text = clean(text)
    if len(text) > limit:
        raise ValueError(f"The text is {len(text)} characters and one request takes up to {limit}. "
                         "Shorten it, or ask the user before you send it in parts.")
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(f"Unknown audio tag(s): {', '.join(unknown)}. "
                         f"Use only: {', '.join(f'<{t}>' for t in sorted(ALLOWED_TAGS))}.")
    check_letters(text, language)
    return text


def check_file_name(name: str) -> str:
    """Only a plain name, so a request can never write outside the speech folder."""
    name = name.strip().removesuffix(".wav").strip()
    if not FILE_NAME_RE.fullmatch(name) or name.lower() in RESERVED:
        raise ValueError(f"'{name[:60]}' can't be used as file_name. Give a short name in English letters, numbers, "
                         "- and _, with no folder, for example menu_hindi.")
    return name


@contextmanager
def one_at_a_time(path: Path, seconds: float = 10):
    """Hold a lock file. Each AI app starts its own copy of this server, and they must not read the count together."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+b") as file:
        if sys.platform == "win32":
            import msvcrt

            def lock(kind: int) -> None:
                file.seek(0)
                msvcrt.locking(file.fileno(), kind, 1)

            take, release = lambda: lock(msvcrt.LK_NBLCK), lambda: lock(msvcrt.LK_UNLCK)
        else:
            import fcntl

            take, release = lambda: fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB), lambda: fcntl.flock(file, fcntl.LOCK_UN)
        end = time.monotonic() + seconds
        while True:
            try:
                take()
                break
            except OSError:
                if time.monotonic() > end:
                    raise ValueError("Another copy of this server is busy. Try again in a minute.") from None
                time.sleep(0.02)
        try:
            yield
        finally:
            release()


class DailyCap:
    """Counts characters per day in a file, so every AI app that starts this server shares one limit."""

    def __init__(self, path: Path, cap: int):
        self.path, self.cap, self.lock = path, cap, path.with_suffix(".lock")

    def used(self) -> int:
        with one_at_a_time(self.lock):
            return self._read()

    def _read(self) -> int:
        if not self.path.exists():
            return 0
        try:
            saved = json.loads(self.path.read_text(encoding="utf-8"))
            return int(saved["characters"]) if saved["day"] == str(dt.date.today()) else 0
        except (ValueError, KeyError, TypeError):
            raise ValueError(f"Today's character count can't be read. The user can delete {self.path} "
                             "to start today's count again from 0.") from None

    def take(self, characters: int) -> int:
        """Count the characters before the request is sent, and return how many are left today."""
        with one_at_a_time(self.lock):
            used = self._read()
            if used + characters > self.cap:
                raise ValueError(f"This needs {characters} characters and {max(0, self.cap - used)} of today's {self.cap} are left. "
                                 "Don't try again today. Tell the user: the limit is daily_character_cap in voice_settings.json.")
            new = self.path.with_suffix(".tmp")
            new.write_text(json.dumps({"day": str(dt.date.today()), "characters": used + characters}) + "\n", encoding="utf-8")
            os.replace(new, self.path)
        return self.cap - used - characters


# ---------------------------------------------------------------------------
# The speaker of this computer
# ---------------------------------------------------------------------------
class Player:
    """Plays clips one after another in the background, so the AI app doesn't wait for the voice to finish."""

    def __init__(self, silent: bool = False) -> None:
        self.silent = silent  # a free test takes every step except the sound
        self.clips: queue.Queue[tuple[int, bytes]] = queue.Queue()
        self.round = 0  # goes up at every stop, so clips from before the stop are skipped
        self.stopped = threading.Event()
        threading.Thread(target=self._run, daemon=True).start()

    @staticmethod
    def command() -> list[str] | None:
        """The program that plays a WAV on a Mac or Linux. Windows has one built into Python."""
        names = ["afplay"] if sys.platform == "darwin" else ["pw-play", "paplay", "aplay"]
        return next(([found] for n in names if (found := shutil.which(n))), None)

    def check(self) -> None:
        if not self.silent and sys.platform != "win32" and not self.command():
            raise ValueError("This computer has no program to play sound. Use save_speech instead.")

    def play(self, audio: bytes, number: int) -> bool:
        """number is the round when the user asked. If they said stop while the clip was being made, it isn't played."""
        self.clips.put((number, audio))
        return number == self.round

    def stop(self) -> None:
        self.round += 1
        self.stopped.set()

    def wait(self) -> None:
        self.clips.join()

    def _run(self) -> None:
        while True:
            number, audio = self.clips.get()
            try:
                self.stopped.clear()
                if number == self.round and not self.silent:
                    self._play(audio)
            except Exception as err:  # one clip that can't be played must not end the voice for good
                print(f"Could not play the sound: {err}", file=sys.stderr)
            finally:
                self.clips.task_done()

    def _play(self, audio: bytes) -> None:
        with tempfile.TemporaryDirectory() as folder:  # spoken text is not kept
            path = Path(folder) / "speech.wav"
            path.write_bytes(audio)
            if sys.platform == "win32":
                import winsound

                winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
                self.stopped.wait(wav_seconds(audio) + 0.3)
                winsound.PlaySound(None, 0)  # stops it and lets go of the file
                return
            # The server's own input and output carry messages to the AI app, so the player must not touch them.
            process = subprocess.Popen([*self.command(), str(path)], stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            while process.poll() is None and not self.stopped.wait(0.1):
                pass
            process.terminate()
            process.wait()


def wav_seconds(data: bytes) -> float:
    with wave.open(io.BytesIO(data)) as w:
        return w.getnframes() / w.getframerate()


# ---------------------------------------------------------------------------
# The tools
# ---------------------------------------------------------------------------
class Speech:
    """What the tools do, without anything about MCP."""

    def __init__(self, settings: dict, out: Path, player: Player | None):
        self.settings, self.out, self.player = settings, out, player
        test = "_test" if os.getenv("TIMBRE_DRY_RUN") else ""  # a free test doesn't use up the real limit
        self.cap = DailyCap(out / f"used_today{test}.json", settings["daily_character_cap"])

    def make(self, text: str, language: str, voice: str | None, save_as: str | None, number: int = 0) -> str:
        """Speak the text, or save it if there is a name. number: see Player.play()."""
        voice = voice or self.settings["voices"][language]
        if voice not in VOICES:
            raise ValueError(f"'{voice}' is not a voice here. Choose one of: {', '.join(VOICES)}. "
                             "Or leave voice out to use the user's own choice.")
        text = check_text(text, language, self.settings)
        name = check_file_name(save_as) if save_as is not None else None
        if name is None:
            if not self.player:
                raise ValueError("Sound is switched off here. Use save_speech instead.")
            self.player.check()
        client = TimbreClient()  # stops here if there's no key, before anything is counted
        left = self.cap.take(len(text))
        audio = client.synthesize(text, voice=voice, language=language, speed=self.settings["speed"], audio_config=AUDIO)
        facts = (f"{wav_seconds(audio):.1f} s, {LANGUAGES[language][0]}, voice {voice}. "
                 f"{len(text)} characters used, {left} left today.")
        if name is not None:
            return f"Saved {self.save(name, audio)}: {facts}"
        if self.player.play(audio, number):
            return f"Playing on the user's computer now: {facts}"
        return f"Not played, because the voice was stopped while it was being made: {facts}"

    def save(self, name: str, audio: bytes) -> Path:
        """Never replace a file: menu.wav, then menu_2.wav."""
        folder = self.out / "speech"
        folder.mkdir(parents=True, exist_ok=True)
        path, number = folder / f"{name}.wav", 2
        while True:
            try:
                with open(path, "xb") as file:  # x: fails if the file exists, even if another copy made it just now
                    file.write(audio)
                return path
            except FileExistsError:
                path, number = folder / f"{name}_{number}.wav", number + 1

    def voices(self) -> str:
        lines = ["Language: the voice used when none is given"]
        lines += [f"  {code} {name}: {self.settings['voices'][code]}" for code, (name, _) in LANGUAGES.items()]
        lines += ["Any voice can speak any language.",
                  "Female voices: " + ", ".join(v for v in VOICES if v not in MALE),
                  "Male voices: " + ", ".join(v for v in VOICES if v in MALE),
                  "Audio tags: " + ", ".join(f"<{t}>" for t in sorted(ALLOWED_TAGS)),
                  f"One request: up to {self.settings['max_characters_per_request']} characters. "
                  f"Left today: {max(0, self.cap.cap - self.cap.used())} of {self.cap.cap}."]
        return "\n".join(lines)


# What the AI is told about each thing it fills in
Text = Annotated[str, Field(description="The exact words to say, as plain sentences. No markdown, links or emoji. Write each "
                                        "language in its own script: Hindi as नमस्ते, not namaste.")]
Lang = Annotated[Language, Field(description="The language the text is written in.")]
Voice = Annotated[str | None, Field(description="Leave out unless the user asks for a certain voice. See list_voices.")]
FileName = Annotated[str, Field(description="A short name in English letters, with no folder, like menu_hindi.")]


def build_server(speech: Speech):
    """The MCP side: names, descriptions and types. The AI reads these to decide which tool to use, and how."""
    import anyio
    from mcp.server.mcpserver import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
    from mcp.types import ToolAnnotations

    server = MCPServer(
        "gnani-voice",
        instructions="Speaks text with Gnani's Indian voices. Each request costs the user money, so speak only when the "
                     "user asks to hear or save something, and keep it short.",
        log_level="WARNING",
    )
    adds = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=True)

    turn = anyio.Lock()  # one clip at a time. A request the app cancels while it waits here is never sent.

    async def answer(work, *args) -> str:
        """A problem goes back to the AI as a tool error, in words it can act on. The server keeps running."""
        try:
            return await anyio.to_thread.run_sync(work, *args)
        except (ValueError, TimbreError) as err:
            raise ToolError(str(err)) from None
        except OSError as err:
            raise ToolError(f"The computer could not read or save a file: {err.strerror or err}.") from None

    async def make(*args) -> str:
        async with turn:
            return await answer(speech.make, *args)

    @server.tool(annotations=adds, structured_output=False)
    async def speak_aloud(text: Text, language: Lang, voice: Voice = None) -> str:
        """Say something out loud on the user's computer, now. Nothing is saved."""
        return await make(text, language, voice, None, speech.player.round if speech.player else 0)

    @server.tool(annotations=adds, structured_output=False)
    async def save_speech(text: Text, language: Lang, file_name: FileName, voice: Voice = None) -> str:
        """Make a WAV audio file of the text on the user's computer. The answer says where it is. Nothing is played."""
        return await make(text, language, voice, file_name)

    @server.tool(annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False), structured_output=False)
    async def list_voices() -> str:
        """List the languages, voices and audio tags, and how many characters are left today. Free."""
        return await answer(speech.voices)

    @server.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=True,
                                             open_world_hint=False), structured_output=False)
    async def stop_speaking() -> str:
        """Stop the voice that is playing, and anything waiting to play. Free."""
        if speech.player:
            speech.player.stop()
        return "Stopped."

    return server


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def serve(speech: Speech) -> None:
    if sys.stdin.isatty():
        print("This command is for your AI app, which starts it by itself. Press Ctrl+C to leave, "
              "then run the setup command to connect your app.", file=sys.stderr)
    try:
        build_server(speech).run("stdio")
    finally:
        if speech.player:
            speech.player.stop()
            speech.player.wait()  # so the temporary file is deleted


def load_requests(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    requests = data.get("requests") if isinstance(data, dict) else None
    if not isinstance(requests, list) or not requests:
        raise ValueError(f"{path.name} needs a \"requests\" list with at least one request.")
    for number, request in enumerate(requests, 1):
        if not isinstance(request, dict) or not isinstance(request.get("tool"), str) or not isinstance(request.get("arguments"), dict):
            raise ValueError(f"Request {number} in {path.name} needs a \"tool\" name in quotes and \"arguments\" inside {{ }}.")
    return requests


async def demo(speech: Speech, requests: list[dict]) -> list[dict]:
    """Play the part of the AI app: same messages, same answers, but inside this program."""
    from mcp import Client

    log = []
    async with Client(build_server(speech)) as app:
        tools = [tool.name for tool in (await app.list_tools()).tools]
        print(f"The AI app sees {len(tools)} tools: {', '.join(tools)}\n")
        for request in requests:
            result = await app.call_tool(request["tool"], request["arguments"])
            text = "\n".join(part.text for part in result.content if part.type == "text")
            asked = ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" for k, v in request["arguments"].items())
            print(f"AI asks:  {request['tool']}({asked})")
            print(f"{'Refused: ' if result.is_error else 'Answer:  '} " + text.replace("\n", "\n          ") + "\n", flush=True)
            log.append({**request, "refused": bool(result.is_error), "answer": text})
    return log


def print_setup(settings: Path, out: Path, pretend: bool) -> None:
    import mcp  # noqa: F401  # stops here, not inside the AI app, if the add-ons are missing

    script = [str(HERE / "dry_run.py")] if pretend else []
    args = [*script, str(HERE / "speech_server.py"), "serve"]
    if settings.resolve() != HERE / "voice_settings.json":
        args += ["--settings", str(settings.resolve())]
    if out.resolve() != HERE / "out":
        args += ["--out", str(out.resolve())]
    quote = (lambda s: "'" + s.replace("'", "''") + "'") if sys.platform == "win32" else shlex.quote
    print("CLAUDE DESKTOP or CURSOR: put this in the app's settings file\n")
    print(json.dumps({"mcpServers": {"gnani-voice": {"command": sys.executable, "args": args}}}, indent=2, ensure_ascii=False))
    print("\nCLAUDE CODE: run this one command in a terminal\n")
    print("claude mcp add --scope user --transport stdio gnani-voice -- " + " ".join(map(quote, [sys.executable, *args])))
    print("\nVS CODE: run MCP: Add Server, choose Command (stdio), and paste this as the command\n")
    print(" ".join(f'"{part}"' for part in [sys.executable, *args]))
    if pretend:
        print("\nThis is the free test version: the voice is only a beep, and nothing is sent to Gnani.")
        return
    load_key()
    try:
        TimbreClient()
        print("\nYour Gnani key was found in .env. It isn't shown here, and you don't paste it into the app.")
    except TimbreError as err:
        print(f"\nNot ready yet: {err}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    commands = {
        "demo": sub.add_parser("demo", help="send the sample requests to the server, like an AI app would"),
        "setup": sub.add_parser("setup", help="print the settings to paste into your AI app"),
        "serve": sub.add_parser("serve", help="run the server (your AI app does this)"),
    }
    for command in commands.values():
        command.add_argument("--settings", type=Path, default=HERE / "voice_settings.json", help="voices and limits")
        command.add_argument("--out", type=Path, default=HERE / "out", help="where audio files and today's count are kept")
    for name in ("demo", "serve"):
        commands[name].add_argument("--no-play", action="store_true", help="never use the speaker")
    commands["demo"].add_argument("--requests", type=Path, default=HERE / "sample_requests.json", help="what to ask")
    commands["setup"].add_argument("--pretend", action="store_true", help="connect a free test version that only beeps")
    args = parser.parse_args()

    settings = load_settings(args.settings)
    if args.command == "setup":
        print_setup(args.settings, args.out, args.pretend)
        return
    load_key()
    requests = load_requests(args.requests) if args.command == "demo" else []
    player = None if args.no_play else Player(silent=bool(os.getenv("TIMBRE_DRY_RUN")))
    speech = Speech(settings, args.out.resolve(), player)
    if args.command == "serve":
        serve(speech)
        return
    import asyncio

    if not os.getenv("TIMBRE_DRY_RUN"):
        TimbreClient()  # no key: stop now with one clear line
    log = asyncio.run(demo(speech, requests))
    if speech.player:
        speech.player.wait()
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "demo_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(log)} requests, {sum(e['refused'] for e in log)} refused. The audio is in {args.out / 'speech'}.")


if __name__ == "__main__":
    run(main)
