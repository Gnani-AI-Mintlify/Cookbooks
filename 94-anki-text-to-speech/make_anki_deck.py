"""Turn a word list into an Anki deck that speaks, with Gnani's Timbre 3 text to speech.

Make the sample deck (12 Hindi words with English meanings and example sentences):
    python3 make_anki_deck.py
Make your own from a spreadsheet saved as CSV:
    python3 make_anki_deck.py --words my_words.csv
The .apkg file it saves is what you import into Anki. Run it again after you edit the list and
import the new file: Anki updates the same cards, because every card keeps its hidden ID.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import os
import re
import time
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

VOICE = "Shivani"  # used when --voice is not given
RATE = 24000  # clear speech; a higher rate only makes the deck bigger to sync
AUDIO = AudioConfig(sample_rate=RATE)
BITRATE = 64  # kbit/s MP3: the Anki manual calls MP3 the most widely supported sound format
EDGE = 0.1  # seconds of quiet kept around the speech, because some phones clip the first moment of a sound
REPEAT_GAP = 0.5  # a single word never has this much silence inside it
LEVEL = 3500  # every clip gets the same loudness, so no card is much louder than the next
MAX_CELL = 300  # characters in one spoken cell

COLUMNS = ("word", "meaning", "roman", "example", "example_meaning", "say", "id")
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")
SOUND_RE = re.compile(r"\[sound:[^\]]*\]")
BREAK_RE = re.compile(r"</?(?:br|div|p|li|tr|td)(?:\s[^<>]*)?/?>", re.I)
HTML_RE = re.compile(r"</?(?:a|b|i|u|s|em|strong|span|font|small|big|sub|sup|ul|ol|table|tbody|img|ruby|rt|rb|mark|code)"
                     r"(?:\s[^<>]*)?/?>", re.I)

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
    stray = re.search(r"[<>]", TAG_RE.sub("", text))
    if stray:
        raise ValueError(f"There is a {stray[0]} that is not part of a complete tag in {text[:60]!r}. "
                         "Write tags like <slow>, and write 'less than' or 'more than' in words.")


def shown(text: str) -> str:
    """What the card shows: the text without its audio tags."""
    return " ".join(TAG_RE.sub(" ", text).split())


# ---------------------------------------------------------------------------
# The word list: read it and check every row before the first request
# ---------------------------------------------------------------------------

NOT_UTF8 = ("{} is not saved as UTF-8 text, so Hindi and other scripts can't be read. In Excel, choose File > Save As "
            "and the type 'CSV UTF-8 (Comma delimited)'.")
# What Indian scripts turn into when a program reads UTF-8 as an old Windows or Mac alphabet: पानी becomes à¤ªà¤¾à¤¨à¥€
GARBLED_RE = re.compile("à[¤-·]|‡[§•¶ß®©™´¨≠ÆØ∞±≤≥¥µ∂∑]")


def clean(cell: str) -> str:
    """Plain text from a cell. Cells copied from a web page or an old deck can hold HTML and [sound:...] marks."""
    text = HTML_RE.sub("", BREAK_RE.sub(" ", SOUND_RE.sub(" ", cell)))
    # NFC: the same Hindi letter can be stored in two ways; one form keeps card IDs and saved clips stable
    return " ".join(unicodedata.normalize("NFC", html.unescape(text)).split())


def read_table(path: Path) -> list[tuple[int, dict[str, str]]]:
    """The rows of a CSV file as (line number, {column: raw cell})."""
    if path.suffix.lower() in {".xlsx", ".xls", ".ods", ".numbers"}:
        raise ValueError(f"{path.name} is a spreadsheet file. Save it as CSV first: in Excel, File > Save As > "
                         "'CSV UTF-8 (Comma delimited)'.")
    if path.is_dir():
        raise ValueError(f"{path} is a folder. After --words, give the name of your .csv file.")
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(NOT_UTF8.format(path.name)) from None
    garbled = next((line for line in text.splitlines() if GARBLED_RE.search(line)), None)
    if garbled:
        raise ValueError(f"The letters in {path.name} are scrambled: {garbled[:30]!r}. A program opened it the wrong way and saved it "
                         "like that. Start again from the original file. In Excel, open it with Data > From Text/CSV.")
    first = next((line for line in text.splitlines() if line.strip()), "")
    delimiter = max(",;\t", key=first.count)  # Excel writes ; in some countries
    reader = csv.reader(io.StringIO(text), delimiter=delimiter, skipinitialspace=True, strict=True)
    heading: list[str] = []
    rows = []
    try:
        for cells in reader:
            if not any(c.strip() for c in cells):
                continue  # blank lines, and the empty rows spreadsheets leave at the end
            if not heading:
                heading = [c.strip().lower() for c in cells]
                while heading and not heading[-1]:
                    heading.pop()
                check_heading(path, heading)
                continue
            if any(c.strip() for c in cells[len(heading):]):
                raise ValueError(f"{path.name}, line {reader.line_num}: this row has more cells than the heading. "
                                 'If a cell has a comma in it, put double quotes around the cell: "a, b".')
            rows.append((reader.line_num, dict(zip(heading, cells))))
    except csv.Error as err:
        raise ValueError(f"{path.name}, line {reader.line_num}: a double quote is missing or in the wrong place ({err}). "
                         'Inside a quoted cell, write a double quote twice: "".') from None
    if not rows:
        raise ValueError(f"{path.name} has no words. Put the column names on the first line and one word on each line after it.")
    return rows


def check_heading(path: Path, heading: list[str]) -> None:
    unknown = [c or "(empty)" for c in heading if c not in COLUMNS]
    missing = [c for c in ("word", "meaning") if c not in heading]
    if unknown or missing or len(set(heading)) != len(heading):
        raise ValueError(f"{path.name}: the first line must be column names. Needed: word, meaning. Optional: "
                         f"{', '.join(COLUMNS[2:])}. Found: {', '.join(c or '(empty)' for c in heading)}.")


def load_words(path: Path) -> list[dict[str, str]]:
    """One dict per card, checked. "key" is what the card's hidden ID is made from: the id cell, or else the word."""
    words: list[dict[str, str]] = []
    seen: dict[str, dict] = {}
    cleaned = 0
    for line, raw in read_table(path):
        row = {c: clean(raw.get(c, "")) for c in COLUMNS}
        cleaned += any(row[c] != " ".join(unicodedata.normalize("NFC", raw.get(c, "")).split()) for c in COLUMNS)
        where = f"{path.name}, line {line}"
        for needed in ("word", "meaning"):
            if not row[needed]:
                raise ValueError(f"{where}: the {needed} is empty. Fill it in, or delete the line.")
        if set(row["word"]) <= set("? "):
            raise ValueError(NOT_UTF8.format(path.name))
        row["voice_word"], row["voice_example"] = row["say"] or row["word"], row["example"]
        for text in (row["voice_word"], row["voice_example"]):
            check_tags(text)
            if text and not any(c.isalnum() for c in shown(text)):
                raise ValueError(f"{where}: there is nothing to say in {text!r}. Write a word in that cell.")
            if len(text) > MAX_CELL:
                raise ValueError(f"{where}: a cell to be spoken has {len(text)} characters. The most is {MAX_CELL}. "
                                 "Use a shorter example.")
        check_tags(row["word"])
        row["key"], row["line"] = shown(row["id"] or row["word"]), line
        twin = seen.get(row["key"])
        if twin:
            if all(twin[c] == row[c] for c in COLUMNS):
                print(f"Note: line {line} is the same as line {twin['line']}, so it is used once.")
                continue
            raise ValueError(f"{where}: {row['key']!r} is already on line {twin['line']}. If this is another meaning of the "
                             f"word, write something different in this line's id cell, such as {row['roman'] or 'word'}-2.")
        seen[row["key"]] = row
        words.append(row)
    if cleaned:
        print(f"Note: removed web formatting or old sound marks from {cleaned} row(s).")
    return words


# ---------------------------------------------------------------------------
# Audio: one MP3 per different text, trimmed and at the same loudness
# ---------------------------------------------------------------------------

def read_wav(data: bytes) -> array:
    with wave.open(io.BytesIO(data), "rb") as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1 or w.getframerate() != RATE:
            raise ValueError(f"Timbre sent audio in an unexpected format. Expected 16-bit mono at {RATE} Hz. Run it again.")
        samples = array("h")
        samples.frombytes(w.readframes(w.getnframes()))
    return samples


def energies(samples: array) -> list[float]:
    win = RATE // 100  # 10 ms windows
    return [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]


def one_word(text: str) -> bool:
    """True for a single plain word. "कि.मी." or "रु. 25" has a real pause inside, so it must not count as one word."""
    return all(unicodedata.category(c)[0] in "LM" for c in text.rstrip(" ।.,!?"))  # letters and vowel signs only


def trim(samples: array, single: bool) -> tuple[array, bool]:
    """Cut the quiet start and end. Returns (samples, True if a single word was said twice).

    A request with one short word can come back with the word said twice, with a gap between.
    For a single word, sound after REPEAT_GAP of silence is dropped. Other texts keep their pauses.
    """
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples, False
    loud = [k for k, e in enumerate(energy) if e > max(energy) * 0.004]  # about 24 dB below the loudest moment
    end = loud[0]
    for k in loud[1:]:
        if single and k - end > REPEAT_GAP * 100:
            break
        end = k
    twice = single and max(energy[end + 1:], default=0) > max(energy) * 0.25  # speech, not a faint breath
    win, keep = RATE // 100, int(EDGE * RATE)
    return samples[max(0, loud[0] * win - keep):(end + 1) * win + keep], twice


def level(samples: array) -> array:
    """Scale to LEVEL, measured on the voiced part only, without clipping."""
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples
    voiced = [e for e in energy if e > max(energy) * 0.1]
    gain = min(LEVEL / (sum(voiced) / len(voiced)) ** 0.5, 30000 / max(abs(s) for s in samples))
    return array("h", (int(s * gain) for s in samples))


def to_mp3(samples: array) -> bytes:
    import lameenc

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(BITRATE)
    encoder.set_in_sample_rate(RATE)
    encoder.set_channels(1)
    encoder.set_quality(2)
    encoder.silence()
    return bytes(encoder.encode(samples.tobytes()) + encoder.flush())


class Clips:
    """The saved MP3s. A name holds the settings and the sound: gnani_SETTINGS_SOUND.mp3.

    The first part finds the clip again on the next run. The second changes when the sound does, so Anki never
    has two different sounds with one name. Beeps from dry_run.py start with test_, so a real run can't use them.
    """

    def __init__(self, folder: Path, voice: str, language: str, speed: float):
        self.folder, self.voice, self.language, self.speed = folder, voice, language, speed
        self.prefix = "test" if os.getenv("TIMBRE_DRY_RUN") else "gnani"
        self.client: TimbreClient | None = None
        self.made = self.characters = 0
        self.last = 0.0

    def stem(self, text: str) -> str:
        settings = [text, self.voice, self.language, self.speed, MODEL, AUDIO, BITRATE, EDGE, REPEAT_GAP, LEVEL]
        return f"{self.prefix}_{hashlib.sha256(json.dumps(settings).encode()).hexdigest()[:12]}"

    def saved(self, text: str) -> Path | None:
        return next((p for p in sorted(self.folder.glob(f"{self.stem(text)}_*.mp3")) if p.stat().st_size), None)

    def make(self, text: str) -> Path:
        """Ask Timbre for one clip and save it. An older clip of the same text goes only after the new one is safe."""
        self.client = self.client or TimbreClient()
        old = self.saved(text)
        for attempt in (1, 2):  # a word said twice is made once more before falling back to a cut
            wait = self.last + 1.05 - time.monotonic()  # Timbre takes 60 requests a minute per key
            if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
                time.sleep(wait)
            self.last = time.monotonic()
            audio = self.client.synthesize(text, voice=self.voice, language=self.language, model=MODEL,
                                           speed=self.speed, audio_config=AUDIO)
            self.characters += len(text)
            samples, twice = trim(read_wav(audio), one_word(text))
            if not twice:
                break
        mp3 = to_mp3(level(samples))
        path = self.folder / f"{self.stem(text)}_{hashlib.sha256(mp3).hexdigest()[:8]}.mp3"
        self.folder.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        part.write_bytes(mp3)
        part.replace(path)  # a stopped run never leaves half a clip under a real name
        if old and old != path:
            old.unlink()
        self.made += 1
        print(f"  {self.made:>3}  {len(samples) / RATE:>4.1f}s  {text}{'  (said twice; kept the first)' if twice else ''}")
        return path

    def tidy(self, before: list[str], used: set[str]) -> None:
        """Delete clips this deck used last time and nothing uses now. Clips of another list in the same folder stay."""
        for name in set(before) - used:
            (self.folder / name).unlink(missing_ok=True)


def read_memory(path: Path) -> dict:
    """What earlier runs remembered, per deck name: when each card changed, and which clips the deck uses."""
    if not path.exists():
        return {}
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(found, dict):
            return found
    except ValueError:
        pass
    raise ValueError(f"{path.name} in {path.parent} is damaged. Delete it and run again. The next import into Anki then "
                     "updates every card, and your review history stays.")


# ---------------------------------------------------------------------------
# The Anki deck
# ---------------------------------------------------------------------------

MODEL_ID = 1735528694  # the note type's ID. Never change it, or Anki treats every card as a different kind
FIELDS = ("Word", "WordAudio", "Meaning", "Roman", "Example", "ExampleAudio", "ExampleMeaning", "BothWays")
DETAILS = """{{#Roman}}<div class="soft">{{Roman}}</div>{{/Roman}}
{{#Example}}<div class="example">{{Example}} {{ExampleAudio}}</div>
<div class="soft">{{ExampleMeaning}}</div>{{/Example}}"""
TEMPLATES = [
    {"name": "Word to meaning",
     "qfmt": '<div class="word">{{Word}}</div>{{WordAudio}}',
     "afmt": '{{FrontSide}}<hr id="answer"><div class="meaning">{{Meaning}}</div>\n' + DETAILS},
    # This card exists only when BothWays is filled. Both templates are always there, so turning --both-ways on
    # later adds cards instead of changing the note type, which would stop Anki from updating the old ones.
    {"name": "Meaning to word",
     "qfmt": '{{#BothWays}}<div class="meaning">{{Meaning}}</div>{{/BothWays}}',
     "afmt": '{{FrontSide}}<hr id="answer"><div class="word">{{Word}}</div>{{WordAudio}}\n' + DETAILS},
]
CSS = """.card { font-family: sans-serif; font-size: 22px; text-align: center; }
.word { font-size: 44px; margin: 12px 0; }
.meaning { font-size: 28px; margin: 12px 0; }
.example { font-size: 26px; margin-top: 22px; }
.soft { opacity: .65; }"""


def fingerprint(*parts) -> str:
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()[:16]


def changed_at(old: dict, key: str, now_print: str, now: int) -> int:
    """When this item last changed. Anki updates a card only if the file's date is newer than its own.

    An unchanged item keeps its old date, so importing again doesn't undo an edit the learner made in Anki.
    """
    before = old.get(key)
    if before and before["print"] == now_print:
        return before["changed"]
    return max(now, before["changed"] + 1) if before else now


def fields_of(row: dict, clips: dict[str, Path], both_ways: bool) -> list[str]:
    """The note's fields. Anki fields are HTML, so < and & in the word list are escaped to show as typed."""
    text = {c: html.escape(shown(row[c]) if c in ("word", "example") else row[c], quote=False) for c in COLUMNS}
    sound = {t: f"[sound:{p.name}]" for t, p in clips.items()}
    return [text["word"], sound[row["voice_word"]], text["meaning"], text["roman"], text["example"],
            sound.get(row["voice_example"], ""), text["example_meaning"], "yes" if both_ways else ""]


def write_deck(path: Path, deck_name: str, words: list[dict], clips: dict[str, Path], both_ways: bool,
               old: dict, now: int) -> tuple[dict, int, int]:
    """Write the .apkg. Returns (what to remember for next time, new cards, changed cards)."""
    import genanki

    class DatedModel(genanki.Model):
        def to_json(self, timestamp, deck_id):
            return super().to_json(look["changed"], deck_id)

    class DatedNote(genanki.Note):  # genanki stamps every note with the time of the build; this keeps each note's own date
        def write_to_db(self, cursor, timestamp, deck_id, id_gen):
            super().write_to_db(cursor, self.changed, deck_id, id_gen)

    look = {"print": fingerprint(FIELDS, TEMPLATES, CSS)}
    look["changed"] = changed_at(old, "look", look["print"], now)
    memory: dict = {"look": look, "notes": {}, "clips": sorted({p.name for p in clips.values()})}
    model = DatedModel(MODEL_ID, "Gnani word with audio", fields=[{"name": f} for f in FIELDS],
                       templates=[dict(t) for t in TEMPLATES], css=CSS)
    # The deck's ID comes from its name, so the same list always goes to the same deck.
    deck = genanki.Deck((1 << 30) + int(hashlib.sha256(deck_name.encode()).hexdigest()[:8], 16) % (1 << 30), deck_name)
    before = old.get("notes", {})
    for position, row in enumerate(words, start=1):
        guid = genanki.guid_for("gnani-94", deck_name, row["key"])  # never from the meaning or the sound: those change
        fields = fields_of(row, clips, both_ways)
        note = DatedNote(model=model, fields=fields, guid=guid, due=position)
        note.changed = changed_at(before, guid, fingerprint(fields), now)
        memory["notes"][guid] = {"word": row["word"], "print": fingerprint(fields), "changed": note.changed}
        deck.add_note(note)
    package = genanki.Package(deck)
    package.media_files = [str(p) for p in sorted(set(clips.values()))]
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    package.write_to_file(str(part))
    part.replace(path)
    new = sum(g not in before for g in memory["notes"])
    changed = sum(g in before and before[g]["print"] != n["print"] for g, n in memory["notes"].items())
    return memory, new, changed


def write_preview(path: Path, title: str, words: list[dict], clips: dict[str, Path]) -> None:
    def player(text: str) -> str:
        return f'<audio controls preload="none" src="clips/{clips[text].name}"></audio>' if text else ""

    rows = []
    for row in words:
        t = {c: html.escape(shown(row[c]) if c in ("word", "example") else row[c]) for c in COLUMNS}
        rows.append(f'<tr class="row"><td class="word">{t["word"]}{player(row["voice_word"])}</td>'
                    f'<td class="meaning">{t["meaning"]}<div class="soft">{t["roman"]}</div></td>'
                    f'<td class="example">{t["example"]}<div class="soft">{t["example_meaning"]}</div>'
                    f'{player(row["voice_example"])}</td></tr>')
    page = (HERE / "preview_template.html").read_text(encoding="utf-8")
    page = page.replace("__TITLE__", html.escape(title)).replace("__ROWS__", "\n".join(rows))
    path.write_text(page, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--words", type=Path, default=HERE / "hindi_words.csv", help="your word list, as a CSV file")
    parser.add_argument("--deck", help="the deck's name in Anki (default: the file name of the word list)")
    parser.add_argument("--voice", default=VOICE, help="one of the 13 voices")
    parser.add_argument("--language", default="hi-IN", help="the language of the words, like hi-IN or ta-IN")
    parser.add_argument("--speed", type=float, default=1.0, choices=SPEEDS, help="0.8 is slower, 1.2 is faster")
    parser.add_argument("--both-ways", action="store_true", help="also make a card from the meaning back to the word")
    parser.add_argument("--redo", nargs="+", default=[], metavar="WORD", help="make the sound of these words again")
    parser.add_argument("--out", type=Path, help="where to save (default: out/ and the name of the word list)")
    args = parser.parse_args()

    if args.voice not in VOICES:
        raise ValueError(f"'{args.voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not LANGUAGE_RE.match(args.language):
        raise ValueError(f"'{args.language}' is not a language code. Write it like hi-IN or ta-IN.")
    words = load_words(args.words)
    name = args.words.stem
    deck_name = " ".join(unicodedata.normalize("NFC", args.deck if args.deck is not None else name.replace("_", " ").capitalize()).split())
    if not deck_name:
        raise ValueError("The deck name is empty. Write one after --deck, like --deck \"Hindi words\".")
    redo = [clean(w) for w in args.redo]
    unknown = [w for w in redo if not any(w in (row["key"], shown(row["word"])) for row in words)]
    if unknown:
        raise ValueError(f"--redo: {', '.join(unknown)} is not in {args.words.name}. Copy the word from the list.")
    if os.getenv("TIMBRE_DRY_RUN"):  # a deck of beeps gets its own name and IDs, so it can't replace real cards in Anki
        name, deck_name = f"{name}_test", f"{deck_name} (test)"
    out = args.out or HERE / "out" / args.words.stem
    if out.is_file():
        raise ValueError(f"--out must be a folder, but {out} is a file. Choose another name.")
    memory_path = out / f"{name}_memory.json"
    everything = read_memory(memory_path)  # before the first request, so a damaged file doesn't waste one
    old = everything.get(deck_name, {})

    clips = Clips(out / "clips", args.voice, args.language, args.speed)
    again = {t for row in words if row["key"] in redo or shown(row["word"]) in redo
             for t in (row["voice_word"], row["voice_example"]) if t}
    texts = list(dict.fromkeys(t for row in words for t in (row["voice_word"], row["voice_example"]) if t))
    todo = [t for t in texts if t in again or not clips.saved(t)]
    if todo:
        print(f"{len(words)} words. Making {len(todo)} clip(s), {sum(map(len, todo))} characters.")
    files = {t: clips.make(t) if t in todo else clips.saved(t) for t in texts}

    apkg = out / f"{name}.apkg"
    memory, new, changed = write_deck(apkg, deck_name, words, files, args.both_ways, old, int(time.time()))
    memory_path.write_text(json.dumps({**everything, deck_name: memory}, ensure_ascii=False, indent=2), encoding="utf-8")
    preview = out / ("preview_test.html" if clips.prefix == "test" else "preview.html")
    write_preview(preview, deck_name, words, files)
    in_use = {clip for path in out.glob("*_memory.json") for kept in read_memory(path).values() for clip in kept.get("clips", [])}
    clips.tidy(old.get("clips", []), in_use)

    gone = [n["word"] for g, n in old.get("notes", {}).items() if g not in memory["notes"]]
    if gone:
        print(f"Note: no longer in the list: {', '.join(gone)}. Importing never deletes cards, so delete them in Anki yourself.")
    here = Path(os.path.relpath(out)) if out.resolve().is_relative_to(Path.cwd()) else out  # a short path when it can be
    print(f"Saved {apkg.name} and {preview.name} to {here}. Deck: {deck_name}. Words: {len(words)} "
          f"({new} new, {changed} changed, {len(words) - new - changed} the same). Characters: {clips.characters}")


if __name__ == "__main__":
    run(main)
