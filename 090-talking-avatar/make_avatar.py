"""Make a talking avatar: a drawn character that speaks a script in a Timbre 3 voice, as a web page and a video.

Run it on the sample script:
    python3 make_avatar.py --script script.txt --out out/avatar
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech, and half the size of 48 kHz inside the web page
FPS = 25  # ffmpeg reads a list of still images at 25 a second, so every mouth change falls exactly on a frame
LEAD, GAP, TAIL = 0.6, 0.35, 1.0  # seconds of quiet before the first sentence, between sentences and at the end
EDGE = 0.04  # seconds kept on each side of a sentence, so soft first and last sounds are not cut
QUIET = 0.004  # sound energy below this share of the sentence's loudest moment (about 24 dB down) is silence
SHORT_QUIET = 0.12  # a "k" or "t" also makes a short gap; only a longer one closes the mouth
PAUSE = 0.18  # a silence this long is a real pause between two words
LAST = 0.6  # the last sound before a pause fades out early, so its shape gets this share of its usual time
SOFT = 0.06  # below this share of the loudest moment, a wide-open mouth is drawn half open
MAX_SENTENCE, MAX_SCRIPT = 300, 3000  # characters; a longer script makes a very large page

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
SENTENCE_END = re.compile(r"(?<=[.!?।॥])\s+|\n+")
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")
COLOUR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
MOUTHS = ("closed", "small", "open", "wide", "round", "pucker")
LAYERS = ("body", "eyes_open", "eyes_closed", *(f"mouth_{m}" for m in MOUTHS))


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


# ---------------------------------------------------------------------------
# Reading the script and the drawings: check everything before the first request
# ---------------------------------------------------------------------------

def load_script(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8-sig").strip()
    if not text:
        raise ValueError(f"{path.name} is empty. Write what the character should say in it.")
    check_tags(text)
    if len(text) > MAX_SCRIPT:
        raise ValueError(f"{path.name} has {len(text)} characters. The most is {MAX_SCRIPT}, about four and a half "
                         "minutes. Split it into two scripts.")
    sentences = [s.strip() for s in SENTENCE_END.split(text) if s.strip()]
    for sentence in sentences:
        if not any(unit["shape"] for unit in units_of(sentence)):
            raise ValueError(f"{path.name} has a sentence with no words in it: {sentence!r}. "
                             "Put each tag just before the words it belongs to.")
        if len(sentence) > MAX_SENTENCE:
            raise ValueError(f"{path.name} has a sentence of {len(sentence)} characters. Split it into shorter "
                             f"sentences (up to {MAX_SENTENCE}).")
    return sentences


def load_character(folder: Path) -> tuple[dict[str, Path], tuple[int, int]]:
    """The nine drawings, all the same size, so they can be laid on top of each other."""
    files = {name: folder / f"{name}.png" for name in LAYERS}
    missing = [p.name for p in files.values() if not p.is_file()]
    if missing:
        raise ValueError(f"The character folder {folder.name} has no {', '.join(missing)}. It needs these nine "
                         f"drawings: {', '.join(p.name for p in files.values())}.")
    size = None
    for path in files.values():
        head = path.read_bytes()[:24]
        if head[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"{path.name} is not a PNG picture. Export it again as PNG.")
        this = struct.unpack(">II", head[16:24])
        size = size or this
        if this != size:
            raise ValueError(f"{path.name} is {this[0]} x {this[1]} but body.png is {size[0]} x {size[1]}. "
                             "All nine drawings must be the same size.")
    return files, size


# ---------------------------------------------------------------------------
# From spelling to mouth shapes. Hindi is written almost as it sounds, so the letters say which shape comes next.
# ---------------------------------------------------------------------------

VOWELS = {**dict.fromkeys("अऋृ", "small"), **dict.fromkeys("आाऑॉऒॊ", "open"),
          **dict.fromkeys("इिईीएेऎॆऐैऍॅ", "wide"), **dict.fromkeys("ओोऔौ", "round"), **dict.fromkeys("उुऊू", "pucker")}
SHORT_VOWELS = "अऋृइिउु"
LIPS = "पफबभम"  # the lips touch for these, the easiest moment for a viewer to notice
VIRAMA, NUKTA = "्", "़"
LATIN = {**dict.fromkeys("a", "open"), **dict.fromkeys("eiy", "wide"), "o": "round", **dict.fromkeys("uw", "pucker"),
         **dict.fromkeys("bmp", "closed")}
DIGITS = dict(zip("0123456789", "शून्य एक दो तीन चार पाँच छह सात आठ नौ".split()))


def to_devanagari(char: str) -> str:
    """Bengali, Tamil, Telugu and the other Indian scripts sit in Unicode in the same order as Devanagari."""
    code = ord(char)
    return chr(0x900 + (code - 0x900) % 0x80) if 0x980 <= code <= 0xD7F else char


def word_units(word: str) -> list[dict]:
    """One word as a list of {"shape", "weight"}: how the mouth looks, and for how long compared with the rest."""
    sounds: list[list] = []  # [kind, letter]: "C" a consonant, "V" a written vowel, "a" the unwritten short a
    units = []
    for char in map(to_devanagari, "".join(DIGITS.get(c, c) for c in word.lower())):
        if "क" <= char <= "ह" or "क़" <= char <= "य़":
            sounds += [["C", char], ["a", "अ"]]
        elif char == NUKTA and len(sounds) > 1:
            sounds[-2][1] = "f" if sounds[-2][1] == "फ" else sounds[-2][1]  # फ़ is said with the lips apart
        elif char == VIRAMA and sounds and sounds[-1][0] == "a":
            sounds.pop()
        elif char in VOWELS:
            if sounds and sounds[-1][0] == "a" and not "अ" <= char <= "औ":  # a vowel sign replaces the short a
                sounds.pop()
            sounds.append(["V", char])
        elif char in LATIN or "a" <= char <= "z":
            sounds.append(["L", char])
    # Hindi drops the short a at the end of a word, and in the middle between two spoken vowels (समझना: samajhna).
    kinds = [s[0] for s in sounds]
    if kinds.count("a") + kinds.count("V") > 1 and kinds[-1] == "a":
        sounds.pop()
    for i in range(len(sounds) - 3, 1, -1):
        around = [s[0] for s in sounds[i - 2:i + 3]]
        if around[0] in "aV" and around[1:4] == ["C", "a", "C"] and around[4:] and around[4] in "aV":
            del sounds[i]
    for i, (kind, char) in enumerate(sounds):
        if kind == "L":
            units.append({"shape": LATIN.get(char, "small"), "weight": 1.0})
        elif kind == "C" and char in LIPS:
            units.append({"shape": "closed", "weight": 0.8})
        elif kind == "C":  # other consonants happen inside the mouth: the lips are already in the next vowel's shape
            after = sounds[i + 1] if i + 1 < len(sounds) else None
            units.append({"shape": VOWELS.get(after[1], "small") if after else "small", "weight": 0.8})
        else:
            units.append({"shape": VOWELS[char], "weight": 0.6 if char in SHORT_VOWELS else 1.2})
    return units


def units_of(sentence: str) -> list[dict]:
    """The mouth shapes of a sentence in order. "word" numbers the words; "stop" marks a likely pause after a word."""
    units: list[dict] = []
    number = 0
    for token in re.findall(r"<[^<>\n]+>|[^\s<>]+", sentence):
        shapes = [] if token.startswith("<") else word_units(token)
        if shapes:
            units += [{**u, "word": number, "stop": False} for u in shapes]
            number += 1
        if units and (token == "<pauses>" or token.rstrip("\"'”’)")[-1:] in ",;:-–—"):
            units[-1]["stop"] = True
    return units


# ---------------------------------------------------------------------------
# From sound to timing: where the voice is, where it pauses, and where the lips must be shut
# ---------------------------------------------------------------------------

def read_samples(data: bytes) -> tuple[array, int]:
    with wave.open(io.BytesIO(data)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError("Timbre sent audio in an unexpected format. Expected 16-bit mono WAV.")
        rate, frames = w.getframerate(), w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames[:len(frames) - len(frames) % 2])
    return samples, rate


def loudness(samples: array, rate: int) -> list[float]:
    """Energy of every 10 ms, as a share of the loudest 10 ms."""
    win = rate // 100
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples), win)]
    peak = max(energy, default=0) or 1
    return [e / peak for e in energy]


def stretches(levels: list[float], shortest: float) -> list[tuple[float, float]]:
    """(start, end) of every stretch of speech. Silences shorter than `shortest` seconds don't split it."""
    found: list[list[int]] = []
    for i, level in enumerate(levels):
        if level > QUIET:
            if found and i - found[-1][1] < shortest * 100:
                found[-1][1] = i + 1
            else:
                found.append([i, i + 1])
    return [(a / 100, b / 100) for a, b in found if b - a >= 3]  # a click shorter than 30 ms is not speech


def split_units(units: list[dict], speech: list[tuple[float, float]]) -> list[list[dict]]:
    """Share the words out between the stretches of speech.

    Timbre returns audio without word timings, so this is an estimate: at each pause, pick the end of the
    word that should have been reached by then. A comma nearby wins, because voices pause at commas.
    """
    groups = []
    for n, (start, end) in enumerate(speech[:-1]):
        ends = [i + 1 for i in range(len(units) - 1) if units[i]["word"] != units[i + 1]["word"]]
        if not ends:
            break
        total = sum(u["weight"] for u in units)
        share = (end - start) / sum(b - a for a, b in speech[n:])

        def miss(cut: int) -> float:
            reached = sum(u["weight"] for u in units[:cut]) / total
            return abs(reached - share) - (0.15 if units[cut - 1]["stop"] else 0)

        cut = min(ends, key=miss)
        groups.append(units[:cut])
        units = units[cut:]
    return [*groups, units]


def time_units(units: list[dict], levels: list[float]) -> list[dict]:
    """Give every mouth shape of one sentence a start and an end, in seconds from the start of its audio."""
    speech = stretches(levels, PAUSE) or [(0.0, len(levels) / 100)]
    groups = split_units(units, speech)
    speech = [*speech[:len(groups) - 1], (speech[len(groups) - 1][0], speech[-1][1])]  # fewer words than pauses
    timed = []
    for group, (start, end) in zip(groups, speech):
        last = max(i for i, u in enumerate(group) if u["shape"] != "closed" or i == 0)
        group = [{**u, "weight": u["weight"] * LAST} if i >= last else u for i, u in enumerate(group)]
        scale = (end - start) / sum(u["weight"] for u in group)
        cursor, placed = start, []
        for unit in group:
            placed.append({"shape": unit["shape"], "start": cursor, "end": cursor + unit["weight"] * scale})
            cursor = placed[-1]["end"]
        # प, ब and म shut the lips, which makes a dip in the sound. Move each one onto the quietest moment nearby.
        for before, lips, after in zip(placed, placed[1:], placed[2:]):
            if lips["shape"] != "closed":
                continue
            half = (lips["end"] - lips["start"]) / 2
            low, high = (before["start"] + before["end"]) / 2 + half, (after["start"] + after["end"]) / 2 - half
            spots = range(round(low * 100), round(high * 100) + 1)
            if spots:
                middle = min(spots, key=lambda i: sum(levels[max(0, i - 2):i + 3])) / 100
                lips["start"], lips["end"] = middle - half, middle + half
                before["end"], after["start"] = lips["start"], lips["end"]
        timed += placed
    return timed


def mouth_frames(timed: list[dict], levels: list[float], count: int) -> list[str]:
    """The mouth shape of every video frame of one sentence: the spelling picks it, the loudness can override it."""
    speech = stretches(levels, SHORT_QUIET)
    frames = []
    for f in range(count):
        t = (f + 0.5) / FPS
        if not any(a <= t < b for a, b in speech):
            frames.append("closed")
            continue
        shape = next((u["shape"] for u in timed if t < u["end"]), "small")
        here = levels[int(f * 100 / FPS):int((f + 1) * 100 / FPS)]
        if shape in ("open", "round") and max(here, default=0) < SOFT:
            shape = "small"
        frames.append(shape)
    for f in range(1, count - 1):  # one frame of an open shape is a flicker, but lips can meet that briefly
        if frames[f] != "closed" and frames[f - 1] != frames[f] != frames[f + 1]:
            frames[f] = frames[f + 1] if frames[f + 1] != "closed" else frames[f - 1]
    return frames


def blink_frames(count: int) -> list[str]:
    """Open eyes, with a short blink every 2.6 to 4.4 seconds. The same every run, so a re-run gives the same video."""
    eyes, nxt, step = ["open"] * count, int(1.8 * FPS), 0
    while nxt < count - 4:
        eyes[nxt:nxt + 4] = ["closed"] * 4
        nxt += int((3.4, 2.6, 4.4, 3.0)[step % 4] * FPS)
        step += 1
    return eyes


# ---------------------------------------------------------------------------
# Voice and layout: one Timbre request per sentence, joined with short gaps
# ---------------------------------------------------------------------------

def voice_sentences(client: TimbreClient, sentences: list[str], voice: str, language: str, speed: float,
                    folder: Path) -> tuple[list[tuple[array, int]], int]:
    """Voice every sentence. Only new or changed ones are sent. Returns the clips and the characters sent."""
    manifest_path = folder / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    clips, char_count = [], 0
    try:
        for n, sentence in enumerate(sentences, start=1):
            entry = {"text": sentence, "voice": voice, "language": language, "speed": speed, "audio": AUDIO}
            key = json.dumps(entry, ensure_ascii=False, sort_keys=True).encode("utf-8")
            path = folder / f"{hashlib.sha256(key).hexdigest()[:12]}.wav"  # named by content, so moving a sentence is free
            old = manifest.get(path.name)
            # dry_run.py saves beeps. A real run must never keep them
            if not old or not path.exists() or (old.get("test_run") and not os.getenv("TIMBRE_DRY_RUN")):
                client.synthesize(sentence, voice=voice, language=language, speed=speed, audio_config=AUDIO,
                                  output_file=path)
                manifest[path.name] = {**entry, "test_run": True} if os.getenv("TIMBRE_DRY_RUN") else entry
                char_count += len(sentence)
            try:
                samples, rate = read_samples(path.read_bytes())
            except (wave.Error, EOFError):
                raise ValueError(f"The saved sound file {path.name} is damaged. Delete the clips folder in "
                                 f"{folder.parent} and run again.") from None
            clips.append((samples, rate))
            print(f"  {n:>2}  {len(samples) / rate:>4.1f}s  {TAG_RE.sub('', sentence).strip()}")
    finally:  # keep what was voiced, so a re-run after an error doesn't repeat work
        folder.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return clips, char_count


def animate(sentences: list[str], clips: list[tuple[array, int]]) -> dict:
    """Join the clips into one track and work out the mouth, eyes and loudness of every video frame."""
    rate = clips[0][1]
    per_frame = rate // FPS
    joined = array("h", bytes(2 * per_frame * round(LEAD * FPS)))
    mouth, levels_out = ["closed"] * round(LEAD * FPS), [0.0] * round(LEAD * FPS)
    lines = []
    for n, (sentence, (samples, _)) in enumerate(zip(sentences, clips)):
        speech = stretches(loudness(samples, rate), PAUSE)
        if speech:  # cut the silence Timbre leaves around a sentence
            samples = samples[int(max(0, speech[0][0] - EDGE) * rate):int((speech[-1][1] + EDGE) * rate)]
        samples = samples + array("h", bytes(2 * (-len(samples) % per_frame)))  # whole frames, so nothing drifts
        levels, count = loudness(samples, rate), len(samples) // per_frame
        shapes = mouth_frames(time_units(units_of(sentence), levels), levels, count)
        lines.append({"text": " ".join(TAG_RE.sub(" ", sentence).split()), "start": len(mouth) / FPS,
                      "end": (len(mouth) + count) / FPS})
        joined += samples
        mouth += shapes
        levels_out += [round(max(levels[f * 100 // FPS:(f + 1) * 100 // FPS]) ** 0.5, 3) for f in range(count)]
        quiet = round((TAIL if n == len(clips) - 1 else GAP) * FPS)
        joined += array("h", bytes(2 * per_frame * quiet))
        mouth += ["closed"] * quiet
        levels_out += [0.0] * quiet
    return {"samples": joined, "rate": rate, "mouth": mouth, "eyes": blink_frames(len(mouth)),
            "levels": levels_out, "sentences": lines}


# ---------------------------------------------------------------------------
# The web page and the video
# ---------------------------------------------------------------------------

def data_uri(path: Path, kind: str) -> str:
    return f"data:{kind};base64," + base64.b64encode(path.read_bytes()).decode()


def write_page(path: Path, show: dict, files: dict[str, Path], size: tuple[int, int], wav: Path, language: str,
               colour: str) -> None:
    """One file with the drawings, the voice and the timings inside, so it can be sent to anyone as it is."""
    data = {"fps": FPS, "language": language, "background": colour, "size": size, "mouth": show["mouth"], "eyes": show["eyes"],
            "levels": show["levels"], "sentences": show["sentences"],
            "images": {name: data_uri(p, "image/png") for name, p in files.items()},
            "audio": data_uri(wav, "audio/wav")}
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")  # a script could contain "</script>"
    page = (HERE / "avatar_template.html").read_text(encoding="utf-8")
    path.write_text(page.replace("/*AVATAR_DATA*/null", text), encoding="utf-8")


def write_image_list(path: Path, track: list[str], prefix: str, files: dict[str, Path]) -> None:
    """ffmpeg's list format: which drawing to show, and for how long."""
    lines, start = ["ffconcat version 1.0"], 0
    for f in range(1, len(track) + 1):
        if f == len(track) or track[f] != track[start]:
            name = files[prefix + track[start]].resolve().as_posix().replace("'", "'\\''")
            lines += [f"file '{name}'", f"duration {(f - start) / FPS:.2f}"]
            start = f
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_video(out: Path, show: dict, files: dict[str, Path], size: tuple[int, int], colour: str) -> None:
    """Background, body, mouth and eyes on top of each other, plus the voice. H.264 needs an even width and height."""
    write_image_list(out / "mouth.txt", show["mouth"], "mouth_", files)
    write_image_list(out / "eyes.txt", show["eyes"], "eyes_", files)
    seconds = len(show["mouth"]) / FPS
    made = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y",
         "-f", "lavfi", "-i", f"color=c=0x{colour[1:]}:s={size[0] // 2 * 2}x{size[1] // 2 * 2}:r={FPS}:d={seconds}",
         "-i", str(files["body"].resolve()),
         "-f", "concat", "-safe", "0", "-i", "mouth.txt", "-f", "concat", "-safe", "0", "-i", "eyes.txt",
         "-i", "voice.wav",
         "-filter_complex", "[0][1]overlay[a];[a][2]overlay[b];[b][3]overlay,format=yuv420p[v]",
         "-map", "[v]", "-map", "4:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-t", str(seconds), "-movflags", "+faststart", "avatar.mp4"],
        cwd=out, capture_output=True, text=True, errors="replace")
    if made.returncode:
        reason = (made.stderr.strip().splitlines() or ["no reason given"])[-1]
        raise ValueError(f"ffmpeg could not make avatar.mp4: {reason}. The web page and the voice are saved. "
                         "Add --no-video to skip the video.")
    for name in ("mouth.txt", "eyes.txt"):
        (out / name).unlink()


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi into a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--script", type=Path, default=HERE / "script.txt", help="what the character says")
    parser.add_argument("--voice", default="Riyaa", help="one of the 13 voices")
    parser.add_argument("--language", default="hi-IN", help="the language of the script, like hi-IN")
    parser.add_argument("--speed", type=float, choices=SPEEDS, default=1.0)
    parser.add_argument("--character", type=Path, default=HERE / "character", help="the folder with the nine drawings")
    parser.add_argument("--background", default="#ffd9a0", help='a colour like "#ffd9a0"')
    parser.add_argument("--out", type=Path, default=HERE / "out/avatar")
    parser.add_argument("--video", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-video makes only the web page and the voice")
    args = parser.parse_args()

    if args.voice not in VOICES:
        raise ValueError(f"'{args.voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not LANGUAGE_RE.match(args.language):
        raise ValueError(f"'{args.language}' is not a language code. Write it like hi-IN or en-IN.")
    if not COLOUR_RE.match(args.background):
        raise ValueError(f"'{args.background}' is not a colour. Write it in quotes like \"#ffd9a0\" "
                         "(a # and six characters, 0 to 9 or a to f).")
    sentences = load_script(args.script)
    files, size = load_character(args.character)
    client = TimbreClient()

    clips, char_count = voice_sentences(client, sentences, args.voice, args.language, args.speed, args.out / "clips")
    show = animate(sentences, clips)
    voice = args.out / "voice.wav"
    with wave.open(str(voice), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(show["rate"])
        w.writeframes(show["samples"].tobytes())
    write_page(args.out / "avatar.html", show, files, size, voice, args.language, args.background)
    (args.out / "timings.json").write_text(json.dumps(
        {k: show[k] for k in ("sentences", "mouth", "eyes")} | {"fps": FPS}, ensure_ascii=False), encoding="utf-8")
    made = "avatar.html"
    if args.video and shutil.which("ffmpeg"):
        write_video(args.out, show, files, size, args.background)
        made += ", avatar.mp4"
    elif args.video:
        print("Note: ffmpeg is not installed, so there is no video. The web page works without it.", file=sys.stderr)
    if "avatar.mp4" not in made and (args.out / "avatar.mp4").exists():
        print("Note: avatar.mp4 in this folder is from an earlier run. It does not match the new web page.", file=sys.stderr)
    try:
        shown = os.path.relpath(args.out)  # short and readable when the folder is under this one
    except ValueError:  # on another drive (Windows)
        shown = str(args.out)
    print(f"Saved {made} and voice.wav to {shown if not shown.startswith('..') else args.out}. "
          f"Length: {len(show['mouth']) / FPS:.1f}s. Characters: {char_count}")


if __name__ == "__main__":
    run(main)
