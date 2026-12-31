"""Media monitoring: find mentions of the names you watch in recorded radio, TV and podcast programmes.

Uses Prisma (speech-to-text) to write down what is said. Ordinary code finds the names. With --tone, Evon (Gnani's AI
writing model) also labels each mention as positive, neutral or critical.

See how many minutes are new, without sending anything:
    python3 monitor_media.py count
Find the mentions in the practice programmes:
    python3 monitor_media.py monitor
Find them in your own:
    python3 monitor_media.py monitor --programmes my_programmes --names my_names.txt --out out/mine
Make the practice programmes again (Timbre 3 voices; they come with this cookbook):
    python3 monitor_media.py make-sample --out out/sample_programmes
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import unicodedata
import wave
from pathlib import Path

import numpy as np

# Default files live next to this script, so it works from any folder.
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
load_key()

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


def is_test_run() -> bool:
    return bool(os.getenv("TIMBRE_DRY_RUN"))


def shown(path: Path) -> Path:
    """The path as seen from the folder you are in, so messages stay readable."""
    return path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path


def clock(seconds: float) -> str:
    h, rest = divmod(int(seconds), 3600)
    return f"{h}:{rest // 60:02d}:{rest % 60:02d}" if h else f"{rest // 60:02d}:{rest % 60:02d}"


# ---------------------------------------------------------------------------
# Finding a name in text. No AI here: spelling first, then a comparison of how the words sound
# ---------------------------------------------------------------------------

SOUND_LIMIT = 0.20  # how different a word may sound and still be reported "to check": 0 is the same, 1 is nothing alike
SAME_SOUND = 0.05  # up to this it counts as the same name in another spelling, such as Zorvika and ज़ोर्विका
MIN_CONSONANTS = 3  # shorter names ("Tara", "Jio") sound like too many ordinary words, so they need the right spelling

WORD_RE = re.compile(r"[^\W_]+(?:[\u0900-\u0963\u0971-\u0dff\u0300-\u036f'’]+[^\W_]*)*")
INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff\u00ad"))
DEVANAGARI_DIGITS = {0x0966 + n: str(n) for n in range(10)}

# Endings that can be written as part of a name: "Zorvika's", "ज़ोर्विकाने", "चाय तरंगवाले"
HINDI_JOINED = ("वालों", "वाला", "वाले", "वाली", "का", "की", "के", "को", "ने", "से", "में", "पर", "तक", "जी")
LATIN_JOINED = ("'s", "s'", "s", "wala", "wale", "wali", "walon")


def plain(word: str) -> str:
    """One way to write each word: no capitals, accents, nukta dots, invisible joiners or curly apostrophes."""
    word = unicodedata.normalize("NFD", word.translate(INVISIBLE).translate(DEVANAGARI_DIGITS)).casefold().replace("’", "'")
    word = re.sub(r"[\u0300-\u036f\u093c]", "", word).replace("ँ", "ं")
    return unicodedata.normalize("NFC", word)


def words_of(text: str) -> list[tuple[str, int, int]]:
    """(plain word, start, end) for every word. start and end are positions in the text as Prisma wrote it."""
    # Invisible marks become apostrophes only for the search, so they don't split a word and positions stay the same.
    clean = "".join("'" if ord(c) in INVISIBLE else c for c in text)
    found = []
    for m in WORD_RE.finditer(clean):
        word = plain(text[m.start():m.end()]).strip("'")
        if word:
            found.append((word, m.start(), m.end()))
    return found


def without_ending(word: str) -> list[str]:
    """The word itself, and what is left when an ending is taken off."""
    forms = [word]
    if re.search(r"[\u0900-\u097f]", word):
        forms += [word[:-len(e)] for e in HINDI_JOINED if word.endswith(e) and len(word) - len(e) >= 4]
        # झूला -> झूले, झूलों; तितली -> तितलियों; तरंग -> तरंगें, तरंगों
        for ending, stems in (("ियों", ("ी", "ि")), ("ियां", ("ी", "ि")), ("ाओं", ("ा",)), ("ों", ("", "ा")), ("ें", ("",)), ("े", ("ा",))):
            if word.endswith(ending) and len(word) - len(ending) >= 2:
                forms += [word[:-len(ending)] + stem for stem in stems]
    else:
        forms += [word[:-len(e)] for e in LATIN_JOINED if word.endswith(e) and len(word) - len(e) >= 3]
    return forms


# Letters that sound alike share one sign, so Zorvika and ज़ोर्विका can be compared.
HINDI_SOUNDS = {**dict.fromkeys("कख", "k"), **dict.fromkeys("गघ", "g"), **dict.fromkeys("चछ", "c"), **dict.fromkeys("जझ", "j"),
                **dict.fromkeys("टठतथ", "t"), **dict.fromkeys("डढदध", "d"), **dict.fromkeys("ङञणन", "n"), "प": "p", "फ": "f",
                **dict.fromkeys("बभ", "b"), "म": "m", "य": "y", "र": "r", "ल": "l", "ळ": "l", "व": "v", **dict.fromkeys("शषस", "s"), "ह": "h"}
HINDI_VOWELS = {**dict.fromkeys("अआा", "a"), **dict.fromkeys("इईएऍिीेॅ", "i"), **dict.fromkeys("ऐै", "ay"), **dict.fromkeys("उऊओऔऑुूोौॉ", "u"), "ऋ": "ri", "ृ": "ri"}
LATIN_SOUNDS = [("tion", "san"), ("sch", "s"), ("tch", "c"), ("chh", "c"), ("ch", "c"), ("sh", "s"), ("ph", "f"), ("th", "t"), ("dh", "d"),
                ("kh", "k"), ("gh", "g"), ("bh", "b"), ("jh", "j"), ("ck", "k"), ("qu", "kv"), ("ce", "si"), ("ci", "si"), ("cy", "si"),
                ("ee", "i"), ("ea", "i"), ("oo", "u"), ("ou", "u"), ("au", "u"), ("aw", "u"), ("ai", "ay"), ("ay", "ay"), ("ei", "i"),
                ("x", "ks"), ("c", "k"), ("q", "k"), ("w", "v"), ("z", "j"), ("e", "i"), ("o", "u")]
VOWELS = "aiu"
CLOSE_PAIRS = {frozenset(p) for p in ("pb", "pf", "bv", "vf", "td", "kg", "cj", "cs", "js", "mn", "rd", "rl", "vu", "yi")}


def sound(word: str) -> str:
    """A rough spelling of how a word sounds: k g c j t d n p f b m y r l v s h, and only three vowels, a i u."""
    parts = re.findall(r"[\u0900-\u097f]+|[^\u0900-\u097f]+", word)
    if len(parts) > 1:  # Prisma can write half a name in each script: "Chai तरंग"
        return re.sub(r"(.)\1+", r"\1", re.sub(r"n(?=[pbm])", "m", "".join(map(sound, parts))))
    out = ""
    if re.search(r"[\u0900-\u097f]", word):
        for n, letter in enumerate(word):
            following = word[n + 1:n + 2]
            if letter in HINDI_SOUNDS:
                out += HINDI_SOUNDS[letter]
                if following and following != "्" and following not in HINDI_VOWELS:
                    out += "a"  # the "a" that Hindi says but doesn't write; not at the end of a word
            elif letter in "अआइईउऊऋएऐऍऑओऔ" or letter in HINDI_VOWELS:
                out += HINDI_VOWELS[letter]
            elif letter == "ं":
                out += "n"
            elif letter == "ः":
                out += "h"
            elif letter.isdigit():
                out += letter
    else:
        word = word.replace("'", "")
        while word:
            old, new = next(((o, s) for o, s in LATIN_SOUNDS if word.startswith(o)), (word[0], word[0]))
            out += new
            word = word[len(old):]
        if len(out) > 1 and out.endswith("y") and not out.endswith("ay"):
            out = out[:-1] + "i"
    out = re.sub(r"n(?=[pbm])", "m", out)
    return re.sub(r"(.)\1+", r"\1", out)


def digits(word: str) -> str:
    return "".join(c for c in word if c.isdigit())


def weight(s: str) -> float:
    """How much it matters if this sound is missing or extra."""
    return 0.2 if s == "a" else 0.35 if s in "hy" else 0.5 if s in VOWELS else 1.0


def swap(a: str, b: str) -> float:
    """How much it matters if one sound is heard as the other."""
    if a == b:
        return 0.0
    if a in VOWELS and b in VOWELS:
        return 0.4
    if frozenset((a, b)) in CLOSE_PAIRS:
        return 0.5
    return min(1.2, weight(a) + weight(b))


def difference(a: str, b: str) -> float:
    """0 when two sounds are the same, 1 when they have nothing in common."""
    row = [0.0]
    for y in b:
        row.append(row[-1] + weight(y))
    for x in a:
        new = [row[0] + weight(x)]
        for n, y in enumerate(b):
            new.append(min(row[n] + swap(x, y), row[n + 1] + weight(x), new[-1] + weight(y)))
        row = new
    return row[-1] / max(1.0, sum(map(weight, a)), sum(map(weight, b)))


def read_names(path: Path) -> list[dict]:
    """names.txt: one name per line, then other spellings after commas. "not:" and "exact:" lines are explained in the file."""
    names: list[dict] = []
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} isn't saved as UTF-8 text. Save it again and choose UTF-8.") from None
    for row, line in enumerate(lines, 1):
        line = re.sub(r"^\d+[.)]\s+", "", line.strip().replace('"', ""))  # a numbered list or quotes around a name are fine
        if not line or line.startswith("#"):
            continue
        kind, colon, rest = line.partition(":")
        kind = kind.strip().casefold() if colon else ""
        check_name_line(f"{path.name}, line {row}", line, kind)
        if kind == "not":
            if not names:
                raise ValueError(f"{path.name}, line {row}: a not: line belongs under the name it is about. Put the name first.")
            names[-1]["not"] += [[w for w, _, _ in words_of(p)] for p in rest.split(",") if words_of(p)]
            continue
        spellings = [s.strip() for s in (rest if kind == "exact" else line).split(",") if s.strip()]
        if not spellings or not all(words_of(s) for s in spellings):
            raise ValueError(f"{path.name}, line {row}: no name found in {line[:50]!r}.")
        if any(n["name"].casefold() == spellings[0].casefold() for n in names):
            raise ValueError(f"{path.name}, line {row}: {spellings[0]!r} is in the list twice. Put all its spellings on one line.")
        names.append({"name": spellings[0], "exact": kind == "exact", "spellings": [[w for w, _, _ in words_of(s)] for s in spellings], "not": []})
    if not names:
        raise ValueError(f"{path.name} has no names in it. Write one name per line.")
    for n, name in enumerate(names):
        name["joined"] = ["".join(s) for s in name["spellings"]]
        name["sounds"] = [] if name["exact"] else [
            s for s in dict.fromkeys(sound(j) for j in name["joined"]) if s.isascii() and sum(c not in VOWELS for c in s) >= MIN_CONSONANTS]
        for other in names[:n]:  # both would count the same words
            if set(name["joined"]) & set(other["joined"]) or set(name["sounds"]) & set(other["sounds"]):
                raise ValueError(f"{path.name}: {other['name']!r} and {name['name']!r} share a spelling or sound the same, so each mention "
                                 "would count twice. Put them on one line, or remove the shared spelling. For two different names "
                                 "that sound alike, put exact: in front of both.")
    return names


def check_name_line(where: str, line: str, kind: str) -> None:
    """Stop at a line that would silently become one odd name, such as "Zorvika; ज़ोर्विका"."""
    hindi = [bool(re.search(r"[\u0900-\u097f]", part)) for part in re.split(r"\s[-–—/]\s", line)]
    if re.search(r"[;|]", line) or len(set(hindi)) > 1:
        raise ValueError(f"{where}: put commas between the spellings of a name, like Zorvika, ज़ोर्विका")
    if ":" in line and kind not in ("not", "exact"):
        raise ValueError(f"{where}: only not: and exact: can stand before a colon. Between spellings, use a comma.")
    if re.match(r"(not|exact)\s", line) and not kind:
        raise ValueError(f"{where}: write a colon after {line.split()[0]}, like {line.split()[0]}: Tara")


def closest(name: dict, words: list[str]) -> float | None:
    """0 if these words are one of the name's spellings, a bigger number if they only sound like it, None if they don't."""
    joined = ["".join(words[:-1]) + last for last in without_ending(words[-1])]
    if any(j in name["joined"] for j in joined):  # "ChaiTarang" and "Chai Tarang" are the same
        return 0.0
    # Numbers have to be the same: "Channel 12" is not "Channel 125".
    best = min((difference(sound(j), s) for j in joined for s in name["sounds"] if digits(j) == digits(s)), default=1.0)
    return max(best, 0.001) if best <= SOUND_LIMIT else None  # above 0, because only a listed spelling is a "spelling" match


def find_names(words: list[str], names: list[dict]) -> list[dict]:
    """Every mention in a list of plain words: which name, which words (first, last + 1), and how sure the match is."""
    found = []
    for name in names:
        longest = max(len(s) for s in name["spellings"]) + 1  # Prisma may write one name as two words
        blocked = {n for phrase in name["not"] for at in range(len(words)) if words[at:at + len(phrase)] == phrase
                   for n in range(at, at + len(phrase))}
        options = []
        for first in range(len(words)):
            for last in range(first + 1, min(len(words), first + longest) + 1):
                if blocked.isdisjoint(range(first, last)) and (gap := closest(name, words[first:last])) is not None:
                    options.append((gap > SAME_SOUND, -(last - first) if gap == 0 else 0, gap, last - first, first, last))
        taken: set[int] = set()
        for _, _, gap, _, first, last in sorted(options):  # the best match first; the full name before the surname in it
            if taken.isdisjoint(range(first, last)):
                taken.update(range(first, last))
                match = "spelling" if gap == 0 else "same sound" if gap <= SAME_SOUND else "check"
                found.append({"name": name["name"], "first": first, "last": last, "match": match, "difference": round(gap, 3)})
    return sorted(found, key=lambda m: (m["first"], m["name"]))


# ---------------------------------------------------------------------------
# Reading a programme, and cutting it into short pieces at its quietest moments
# ---------------------------------------------------------------------------

SOUND_FILES = {".wav", ".mp3", ".m4a", ".aac", ".ogg", ".opus", ".flac", ".wma", ".mp4", ".mkv", ".mov", ".webm", ".ts", ".mpg", ".avi"}
HOP_S = 0.02  # loudness is measured every 20 ms
SHORTEST_S, LONGEST_S = 6, 14  # length of a piece. Shorter pieces give closer times but more requests
PAUSE_DB = 20  # a moment this much quieter than the talk around it is a real pause
OVERLAP_S = 1.5  # with no pause to cut at (music under the talk), pieces overlap so a name is never cut in half
SILENT_DB = -55  # a piece that never gets louder than this has nothing in it, so it isn't sent


class Programme:
    """One recording. The file is only ever read."""

    def __init__(self, path: Path, label: str, folder: Path):
        self.path, self.label, self.wav = path, label, path
        if not self.open():  # not a 16-bit WAV: let ffmpeg turn it into one
            if not shutil.which("ffmpeg"):
                raise ValueError(f"{label} is not a 16-bit WAV file, so this program needs ffmpeg (free) to read it. "
                                 "Install it from https://ffmpeg.org/download.html, or save the file as a 16-bit WAV.")
            self.wav = folder / f"{hashlib.sha256(label.encode()).hexdigest()[:16]}.wav"
            done = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(path), "-map", "0:a:0", "-ac", "1",
                                   "-ar", "16000", "-c:a", "pcm_s16le", str(self.wav)], capture_output=True)
            if done.returncode or not self.open():
                raise ValueError(f"ffmpeg could not read the sound in {label}. Check that the file plays.")
        self.seconds = self.frames / self.rate

    def open(self) -> bool:
        try:
            with wave.open(str(self.wav)) as w:
                self.rate, self.channels = w.getframerate(), w.getnchannels()
                # A recorder that was cut off can leave a wrong length in the header, so trust the size of the file.
                self.frames = min(w.getnframes(), self.wav.stat().st_size // (w.getsampwidth() * self.channels))
                return w.getsampwidth() == 2
        except (wave.Error, EOFError):
            return False

    def read(self, start: float, end: float) -> np.ndarray:
        """The sound from start to end (seconds), as one channel."""
        first, last = max(0, round(start * self.rate)), min(self.frames, round(end * self.rate))
        with wave.open(str(self.wav)) as w:
            w.setpos(first)
            data = np.frombuffer(w.readframes(max(0, last - first)), dtype="<i2")
        return data[:len(data) - len(data) % self.channels].reshape(-1, self.channels).mean(axis=1).round().astype("<i2")

    def loudness(self) -> np.ndarray:
        """Loudness in dB (0 is the loudest possible) for every 20 ms, a minute at a time so long files don't fill the memory."""
        hop, levels = round(self.rate * HOP_S), []
        for start in range(0, self.frames, hop * 3000):
            sound = self.read(start / self.rate, (start + hop * 3000) / self.rate).astype(np.float64) / 32768
            sound = sound[:len(sound) - len(sound) % hop].reshape(-1, hop)
            levels.append(10 * np.log10((sound ** 2).mean(axis=1) + 1e-10))
        return np.concatenate(levels) if levels else np.zeros(0)

    def split(self) -> list[dict]:
        """Pieces of 6 to 14 seconds, each cut at the quietest moment. at/upto: where the piece begins and ends, in seconds."""
        db = self.loudness()
        smooth = np.convolve(np.pad(db, 5, mode="edge"), np.ones(11) / 11, mode="valid") if len(db) else db
        pieces, start, overlap = [], 0, 0
        shortest, longest = round(SHORTEST_S / HOP_S), round(LONGEST_S / HOP_S)
        while start < len(db):
            if len(db) - start <= longest:
                end, pause = len(db), True
            else:
                window = smooth[start + shortest:start + longest]
                end = start + shortest + int(np.argmin(window))
                pause = smooth[end] <= np.percentile(db[start:start + longest], 90) - PAUSE_DB
            begin = max(0, start - overlap)
            if db[begin:end].max() > SILENT_DB:
                pieces.append({"at": begin * HOP_S, "upto": end * HOP_S, "overlap": (start - begin) * HOP_S, "db": db[begin:end]})
            start, overlap = end, 0 if pause else round(OVERLAP_S / HOP_S)
        return pieces


def wav_bytes(sound: np.ndarray, rate: int) -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(sound.astype("<i2").tobytes())
    return buffer.getvalue()


def open_programmes(folder: Path, temp: Path) -> list[Programme]:
    """Every recording in the folder and the folders inside it."""
    if folder.is_file():
        raise ValueError(f"{shown(folder)} is a file. Put it in a folder, and pass that folder with --programmes.")
    if not folder.is_dir():
        raise ValueError(f"There is no folder {shown(folder)}. Make it and put your recordings in it, or pass --programmes.")
    files = [p for p in sorted(folder.rglob("*")) if p.is_file() and not p.name.startswith(".")
             and not (p.parent.name == "clips" and (p.parent.parent / "heard.json").exists())]  # clips from an earlier report
    skipped = [p.name for p in files if p.suffix.lower() not in SOUND_FILES]
    if skipped:
        print(f"  Not a recording, left out: {', '.join(skipped[:5])}{' ...' if len(skipped) > 5 else ''}")
    programmes = [Programme(p, p.relative_to(folder).as_posix(), temp) for p in files if p.suffix.lower() in SOUND_FILES]
    if not programmes:
        raise ValueError(f"No recordings in {shown(folder)}. Put WAV files in it (or MP3, M4A, MP4 and others if you have ffmpeg).")
    return programmes


# ---------------------------------------------------------------------------
# Prisma: one REST request per piece. Every answer is saved, so nothing is sent twice
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
STT_FORMAT = "codemix"  # English words stay in English letters inside a Hindi sentence
LAST_PRISMA = [0.0]
SECONDS_APART = 1.1  # Prisma and Evon each allow about 1 request per second per key
RETRY_WAIT_S = 3  # after a busy answer: 3 seconds, then 6, then 9


def transcribe(name: str, audio: bytes, language: str, key: str) -> str:
    """The words in one piece."""
    import requests

    form = {"model": STT_MODEL, "language_code": language, "format": STT_FORMAT}
    for attempt in range(1, TRIES + 1):
        wait = LAST_PRISMA[0] + SECONDS_APART - time.monotonic()
        if wait > 0 and not is_test_run():
            time.sleep(wait)
        LAST_PRISMA[0] = time.monotonic()
        try:
            response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                     files={"audio_file": (name, audio, "audio/wav")}, data=form, timeout=60)
            problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
        except requests.RequestException as err:  # a dropped connection: send the piece again
            response, problem = None, f"Could not reach Prisma ({err.__class__.__name__})"
        if not problem:
            return " ".join((response.json().get("transcript") or "").split())
        if response is not None and response.status_code != 429 and response.status_code < 500:
            if "no speech" in response.text.lower():  # only music or noise
                return ""
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem} on all {TRIES} tries. Try again in a minute. What was done so far is saved.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {RETRY_WAIT_S * attempt}s.")
        time.sleep(RETRY_WAIT_S * attempt)


class Heard:
    """What Prisma heard in each piece, saved in heard.json under a fingerprint of the sound and the settings."""

    def __init__(self, out: Path, language: str):
        self.path, self.language = out / "heard.json", language
        self.saved = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}
        real = [k for k in self.saved if not k.startswith("test-")]
        if is_test_run() and real:
            raise ValueError(f"{shown(out)} holds the result of a real run. Give the test its own folder, for example --out out/test.")

    def key(self, sound: np.ndarray, rate: int) -> str:
        """The same sound with the same settings has the same key, whatever the file is called. Pretend answers never match."""
        settings = f"{STT_MODEL}|{STT_FORMAT}|{self.language}|{rate}|".encode()
        return ("test-" if is_test_run() else "") + hashlib.sha256(settings + sound.tobytes()).hexdigest()[:32]

    def add(self, key: str, text: str) -> None:
        self.saved[key] = text
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fresh = self.path.with_suffix(".tmp")  # written whole, then swapped in, so stopping halfway can't damage it
        fresh.write_text(json.dumps(self.saved, ensure_ascii=False, indent=1), encoding="utf-8")
        for attempt in range(5):
            try:
                fresh.replace(self.path)
                return
            except PermissionError:  # OneDrive or a virus scanner is reading the file: try again in a moment
                if attempt == 4:
                    raise
                time.sleep(0.3)


def plan(args, temp: Path) -> tuple[list[Programme], Heard, float]:
    """Open every programme, cut it into pieces, and add up what Prisma has not heard yet. Sends nothing."""
    programmes, heard, new, seen = open_programmes(args.programmes, temp), Heard(args.out, args.language), 0.0, set()
    for programme in programmes:
        programme.pieces, programme.new = programme.split(), 0.0
        for piece in programme.pieces:
            piece["key"] = heard.key(programme.read(piece["at"], piece["upto"]), programme.rate)
            if piece["key"] not in heard.saved and piece["key"] not in seen:
                seen.add(piece["key"])
                programme.new += piece["upto"] - piece["at"]
        new += programme.new
        state = f"{programme.new:.0f} s to send" if programme.new else "nothing new"
        print(f"  {programme.label:<32} {clock(programme.seconds):>8}  {state}")
    total = sum(p.seconds for p in programmes)
    print(f"{len(programmes)} programme(s), {total / 60:.1f} minutes. New audio to send to Prisma: {new / 60:.1f} minutes.")
    return programmes, heard, new


# ---------------------------------------------------------------------------
# From words to mentions: when it was said, the words around it, and a clip
# ---------------------------------------------------------------------------

WORDS_AROUND = 12
CLIP_BEFORE_S, CLIP_AFTER_S = 4, 5


def time_in_piece(piece: dict, share: float) -> float:
    """Prisma gives no word times, so guess: after this share of the letters, the same share of the talking is over."""
    level = piece["db"]
    talking = level > max(SILENT_DB, np.percentile(level, 95) - PAUSE_DB)
    spots = np.flatnonzero(talking)
    return piece["at"] + (float(spots[min(len(spots) - 1, int(share * len(spots)))]) * HOP_S if len(spots) else 0.0)


def mentions_in(programme: Programme, heard: Heard, names: list[dict]) -> list[dict]:
    """Every mention in one programme. Names are searched in the whole text, so one that is split over two pieces is found."""
    text, words = "", []
    for n, piece in enumerate(programme.pieces):
        said = heard.saved[piece["key"]]
        for word, start, end in words_of(said):
            words.append({"word": word, "start": len(text) + start, "end": len(text) + end, "piece": n,
                          "time": time_in_piece(piece, start / max(1, len(said)))})
        text += said + " "
    found: list[dict] = []
    for m in find_names([w["word"] for w in words], names):
        first, last = words[m["first"]], words[m["last"] - 1]
        twin = next((f for f in found if f["name"] == m["name"] and f["piece"] == first["piece"] - 1
                     and programme.pieces[first["piece"]]["overlap"] and first["time"] - f["seconds"] < OVERLAP_S
                     and first["time"] < programme.pieces[f["piece"]]["upto"]), None)
        if twin:  # the same moment, heard in two overlapping pieces
            continue
        before, after = words[max(0, m["first"] - WORDS_AROUND)], words[min(len(words), m["last"] + WORDS_AROUND) - 1]
        found.append({**m, "programme": programme.label, "seconds": first["time"], "piece": first["piece"],
                      "before": text[before["start"]:first["start"]].strip(), "said": text[first["start"]:last["end"]],
                      "after": text[last["end"]:after["end"]].strip(),
                      "excerpt": excerpt(text, first["start"], last["end"]), "tone": "", "quote": ""})
    programme.text = text.strip()
    return found


# ---------------------------------------------------------------------------
# Optional, with --tone: Evon labels each mention, and has to quote the words it relied on
# ---------------------------------------------------------------------------

LAST_EVON = [0.0]
TONES = {"positive": "positive", "critical": "critical", "negative": "critical", "neutral": "neutral"}  # Evon sometimes says "negative"
AT_ONCE = 5  # mentions in one request
ASK_TONE = """You label what a radio, TV or podcast excerpt says about one name. For each item give:
tone: "positive" if the speaker praises the name or reports something good about it, "critical" if the speaker complains about it or criticises it, "neutral" for plain facts or if unsure. Judge only what is said about that name, not about others.
quote: the shortest run of words that shows it, copied letter by letter from the excerpt.
Answer with JSON: {"items":[{"id":1,"tone":"...","quote":"..."}]}"""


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


def check_evon_settings() -> None:
    """Stop before anything is sent if --tone can't work."""
    if is_test_run():
        raise ValueError("A test run can't use --tone, because Evon is not pretended. Leave out --tone.")
    if not os.getenv("LLM_BASE_URL") or not os.getenv("LLM_MODEL"):
        raise ValueError("Set LLM_BASE_URL and LLM_MODEL in your .env file, as in .env.example, or leave out --tone.")
    llm_api_key()


def ask_evon(question: str, usage: dict) -> str:
    """One Evon request, retried when it is busy."""
    import openai

    llm = openai.OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_api_key(), max_retries=0)
    for attempt in range(1, TRIES + 1):
        time.sleep(max(0.0, LAST_EVON[0] + SECONDS_APART - time.monotonic()))
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(model=os.environ["LLM_MODEL"], temperature=0, **thinking_off(),
                                                   response_format={"type": "json_object"},
                                                   messages=[{"role": "system", "content": ASK_TONE}, {"role": "user", "content": question}])
            usage["calls"] += 1
            usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
            return response.choices[0].message.content or ""
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {TRIES} tries. Try again in a minute. "
                                 "What was done so far is saved.") from None
            time.sleep(RETRY_WAIT_S * attempt)
        except openai.APIStatusError as err:
            hint = " Check that your key is right and has LLM access." if err.status_code in (401, 403) else ""
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    raise AssertionError("not reached")


def excerpt(text: str, start: int, end: int) -> str:
    """The sentence with the mention, and the one after it."""
    stops = [0] + [m.end() for m in re.finditer(r"[.!?।](?=\s)", text)] + [len(text)]
    first = max(s for s in stops if s <= start)
    later = [s for s in stops if s >= end]
    said = text[max(first, start - 250):min(later[min(1, len(later) - 1)], end + 250)]  # speech without full stops: a limit
    return " ".join(said.split())


def read_tones(answer: str, asked: list[dict]) -> list[dict]:
    """Evon's labels. One is only used if its quote is really in the excerpt; otherwise the mention stays "not labelled"."""
    try:
        items = {int(i["id"]): i for i in json.loads(answer)["items"]}
    except (ValueError, KeyError, TypeError):
        items = {}
    tones = []
    for n, m in enumerate(asked, 1):
        tone = TONES.get(str(items.get(n, {}).get("tone", "")).strip().lower())
        quote = str(items.get(n, {}).get("quote") or "")
        want, have = ([w for w, _, _ in words_of(x)] for x in (quote, m["excerpt"]))
        real = bool(want) and any(have[at:at + len(want)] == want for at in range(len(have) - len(want) + 1))
        tones.append({"tone": tone, "quote": quote} if tone and real else {"tone": "not labelled", "quote": ""})
    return tones


def label_tones(mentions: list[dict], heard: Heard) -> dict:
    """Add tone and quote to every mention. Labels are saved next to the transcripts, so none is asked for twice."""
    usage = {"calls": 0, "tokens": 0}
    for m in mentions:
        about = f"{os.environ['LLM_MODEL']}|{ASK_TONE}|{m['name']}|{m['excerpt']}"
        m["tone_key"] = "tone-" + hashlib.sha256(about.encode()).hexdigest()[:32]
    todo = list({m["tone_key"]: m for m in mentions if m["tone_key"] not in heard.saved}.values())
    for at in range(0, len(todo), AT_ONCE):
        some = todo[at:at + AT_ONCE]
        question = "\n".join(f"{n}. name: {m['name']}\n   excerpt: {m['excerpt']}" for n, m in enumerate(some, 1))
        for m, tone in zip(some, read_tones(ask_evon(question, usage), some)):
            heard.add(m["tone_key"], tone)
    for m in mentions:
        m.update(heard.saved[m["tone_key"]])
    return usage


# ---------------------------------------------------------------------------
# The report
# ---------------------------------------------------------------------------

def file_name(text: str) -> str:
    return re.sub(r"[^\w\u0900-\u097f-]+", "_", text).strip("_")[:60] or "programme"


def write_report(args, programmes: list[Programme], mentions: list[dict], names: list[dict]) -> None:
    """report.html, mentions.csv, the clips and the transcripts. Files this program made earlier and no longer needs are removed."""
    made_path = args.out / "made.json"
    old = json.loads(made_path.read_text(encoding="utf-8")) if made_path.exists() else []
    made: list[str] = []

    def new_file(folder: str, stem: str, suffix: str) -> Path:
        name, n = f"{folder}/{stem}{suffix}", 1
        while name.casefold() in (m.casefold() for m in made):
            n += 1
            name = f"{folder}/{stem}-{n}{suffix}"
        made.append(name)
        (args.out / folder).mkdir(parents=True, exist_ok=True)
        return args.out / name

    by_label = {p.label: p for p in programmes}
    for m in mentions:
        programme = by_label[m["programme"]]
        clip = programme.read(max(0, m["seconds"] - CLIP_BEFORE_S), m["seconds"] + CLIP_AFTER_S)
        path = new_file("clips", f"{file_name(m['programme'])}_{clock(m['seconds']).replace(':', '-')}_{file_name(m['name'])}", ".wav")
        path.write_bytes(wav_bytes(clip, programme.rate))
        m["clip"] = made[-1]
    for programme in programmes:
        lines = [f"[{clock(p['at'])}] {args.heard.saved[p['key']] or '(no words heard)'}" for p in programme.pieces]
        new_file("transcripts", file_name(programme.label), ".txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for name in old:  # only files this program wrote, never anything else you keep in the folder
        if name not in made and re.fullmatch(r"(clips|transcripts)/[^/\\]+", name):
            (args.out / name).unlink(missing_ok=True)
    made_path.write_text(json.dumps(made, ensure_ascii=False, indent=1), encoding="utf-8")

    def cell(value: str) -> str:
        return "'" + value if value[:1] in ("=", "+", "-", "@") else value  # Excel must not run it as a formula

    with open(args.out / "mentions.csv", "w", encoding="utf-8-sig", newline="") as f:  # utf-8-sig: Excel shows Hindi correctly
        table = csv.writer(f)
        table.writerow(["name", "programme", "time", "seconds", "match", "words before", "words heard", "words after", "clip", "tone", "quote"])
        for m in mentions:
            table.writerow([cell(m["name"]), cell(m["programme"]), clock(m["seconds"]), f"{m['seconds']:.1f}", m["match"],
                            cell(m["before"]), cell(m["said"]), cell(m["after"]), m["clip"], m["tone"], cell(m["quote"])])
    data = {"test": is_test_run(), "names": [n["name"] for n in names],
            "programmes": [{"label": p.label, "length": clock(p.seconds), "words": len(p.text.split())} for p in programmes],
            "mentions": [{**{k: m[k] for k in ("name", "programme", "match", "before", "said", "after", "clip", "tone", "quote")}, "time": clock(m["seconds"])}
                         for m in mentions]}
    page = (HERE / "report_template.html").read_text(encoding="utf-8")
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")  # so nothing in a transcript can act as HTML
    (args.out / "report.html").write_text(page.replace("/*DATA*/", text), encoding="utf-8")


# ---------------------------------------------------------------------------
# The commands
# ---------------------------------------------------------------------------

def monitor(args) -> None:
    names = read_names(args.names)
    if blocked := next((p for p in (args.out, *args.out.parents) if p.is_file()), None):
        raise ValueError(f"--out must be a folder, but {shown(blocked)} is a file. Nothing was sent.")
    if not re.fullmatch(r"indic-auto|[a-z]{2,3}-[A-Z]{2}", args.language):
        raise ValueError(f"--language {args.language}: write a code such as hi-IN or en-IN, or leave it out.")
    if args.command == "monitor" and args.tone:
        check_evon_settings()
    print(f"Watching for {len(names)} name(s): {', '.join(n['name'] for n in names)}")
    with tempfile.TemporaryDirectory() as temp:
        programmes, heard, new = plan(args, Path(temp))
        if args.command == "count":
            print("Nothing was sent.")
            return
        if new / 60 > args.max_minutes:
            raise ValueError(f"{new / 60:.1f} minutes is more than the limit of {args.max_minutes:g}, so nothing was sent. "
                             f"To send it all, add --max-minutes {int(new / 60) + 1}.")
        args.heard, mentions, sent = heard, [], 0
        key = TimbreClient().api_key if new or args.tone else ""  # checks that the key looks right before anything is sent
        for programme in programmes:
            if programme.new:
                print(f"  Listening to {programme.label} ...", flush=True)
            for piece in programme.pieces:
                if piece["key"] not in heard.saved:
                    audio = wav_bytes(programme.read(piece["at"], piece["upto"]), programme.rate)
                    heard.add(piece["key"], transcribe(f"{piece['key']}.wav", audio, args.language, key))
                    sent += 1
            mentions += mentions_in(programme, heard, names)
        usage = label_tones(mentions, heard) if args.tone else {}
        args.out.mkdir(parents=True, exist_ok=True)
        write_report(args, programmes, mentions, names)
    print()
    for m in mentions:
        print(f"  {m['programme']:<32} {clock(m['seconds']):>8}  {m['name']:<18} {m['match']:<11} {m['said']}{'  [' + m['tone'] + ']' if m['tone'] else ''}")
    silent = [n["name"] for n in names if not any(m["name"] == n["name"] for m in mentions)]
    if silent:
        print(f"  Not found: {', '.join(silent)}")
    unsure = sum(m["match"] == "check" for m in mentions)
    print(f"{len(mentions)} mention(s), {unsure} to check by ear. Report: {shown(args.out / 'report.html')}. "
          f"Prisma audio: {new:.1f} s in {sent} request(s)." + (f" Evon: {usage['calls']} request(s), {usage['tokens']} tokens." if usage else ""))


SAMPLE_RATE = 24000


def music(kind: str, seconds: float) -> np.ndarray:
    """A made-up tune, so the practice radio programme has a jingle and music under the talk."""
    t = np.arange(round(seconds * SAMPLE_RATE)) / SAMPLE_RATE
    notes = (262, 330, 392, 523) if kind == "jingle" else (131, 165, 196, 165)
    step = 0.25 if kind == "jingle" else 1.0
    out = np.zeros(len(t))
    for n in range(int(seconds / step) + 1):
        since = t - n * step
        on = (since >= 0) & (since < step * 2)
        out[on] += np.sin(2 * np.pi * notes[n % 4] * since[on]) * np.exp(-2 * since[on] / step) * np.minimum(1, since[on] / 0.01)
    return out * (5000 if kind == "jingle" else 900)


def make_sample(args) -> None:
    keep_sample(args.out, HERE / "sample_programmes", args.force)
    script = json.loads(args.script.read_text(encoding="utf-8"))
    for programme in script["programmes"]:
        for line in programme["lines"]:
            check_tags(line["text"])
            if script["voices"].get(line["who"]) not in VOICES:
                raise ValueError(f"{line['who']!r} needs a voice under \"voices\" in {args.script.name}. Choose one of: {', '.join(VOICES)}.")
    client, times, chars = TimbreClient(), {}, 0
    args.out.mkdir(parents=True, exist_ok=True)
    for programme in script["programmes"]:
        parts = [music("jingle", 2.0)] if programme.get("music") else [np.zeros(round(0.3 * SAMPLE_RATE))]
        times[programme["file"]] = []
        for line in programme["lines"]:
            data = client.synthesize(line["text"], voice=script["voices"][line["who"]], language=programme["language"],
                                     audio_config=AudioConfig(sample_rate=SAMPLE_RATE))
            with wave.open(io.BytesIO(data)) as w:
                voice = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
            start = sum(map(len, parts)) / SAMPLE_RATE
            times[programme["file"]].append({"from": round(start, 2), "to": round(start + len(voice) / SAMPLE_RATE, 2), "text": line["text"]})
            parts += [voice, np.zeros(round(line.get("gap", 0.4) * SAMPLE_RATE))]
            chars += len(line["text"])
        whole = np.concatenate(parts)
        if programme.get("music"):
            whole += music("bed", len(whole) / SAMPLE_RATE)[:len(whole)]
        path = args.out / programme["file"]
        path.write_bytes(wav_bytes(np.clip(whole, -32768, 32767), SAMPLE_RATE))
        print(f"  {programme['file']:<32} {len(whole) / SAMPLE_RATE:>5.1f}s")
    args.out.with_name(f"{args.out.name}_times.json").write_text(json.dumps(times, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Saved {len(times)} programmes to {shown(args.out)}. Characters: {chars}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("count", help="add up the minutes that are new; sends nothing")
    f = sub.add_parser("monitor", help="find the mentions and write the report")
    for p in (c, f):
        p.add_argument("--programmes", type=Path, default=HERE / "sample_programmes", help="folder with your recordings")
        p.add_argument("--names", type=Path, default=HERE / "names.txt", help="the names to watch for")
        p.add_argument("--out", type=Path, default=HERE / "out", help="folder for the report")
        p.add_argument("--language", default="indic-auto", help="language spoken, such as hi-IN or en-IN; indic-auto works it out")
        p.add_argument("--max-minutes", type=float, default=60, help="stop before sending more new audio than this")
    f.add_argument("--tone", action="store_true", help="also ask Evon if each mention is positive, neutral or critical")
    m = sub.add_parser("make-sample", help="voice the practice programmes with Timbre 3")
    m.add_argument("--script", type=Path, default=HERE / "sample_script.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_programmes")
    m.add_argument("--force", action="store_true", help="replace the practice programmes that come with this cookbook")
    args = parser.parse_args()
    make_sample(args) if args.command == "make-sample" else monitor(args)


if __name__ == "__main__":
    run(main)
