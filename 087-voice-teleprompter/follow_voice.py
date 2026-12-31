"""Voice activated teleprompter: Prisma realtime hears the speaker, and the page moves to the word they have reached.

Read your own script in the browser, with your microphone (opens http://127.0.0.1:8765):
    python3 follow_voice.py serve --script script.txt

Follow a recording in the terminal, as if it were being spoken now:
    python3 follow_voice.py follow --audio sample_take.wav --out out

Make the sample recording again (Timbre 3 plays the presenter):
    python3 follow_voice.py make-sample --out out/sample_take.wav
"""

from __future__ import annotations

import argparse
import asyncio
import difflib
import functools
import io
import json
import os
import random
import re
import time
import unicodedata
import wave
import webbrowser
from array import array
from collections import Counter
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


# ---------------------------------------------------------------------------
# Words: put the script and what Prisma heard into one comparable form
# ---------------------------------------------------------------------------
# The same word can be written two ways: laptop or लैपटॉप, ज़रूर or जरूर, पंद्रह or 15. Each word becomes a
# "sound key" (its consonants, in English letters) and each number becomes digits, on both sides.

CONSONANTS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळऴऱऩ",
                      "k k g g n C C j j n t t d d n t t d d n p f b b m y r l v S S s h l l r n".split()))
LATIN = [("sch", "sk"), ("tch", "C"), ("tion", "Sn"), ("ph", "f"), ("sh", "S"), ("ch", "C"), ("ck", "k"), ("qu", "kv"),
         ("x", "ks"), ("w", "v"), ("z", "j"), ("q", "k")]
UNITS = """शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस
पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चौवालीस
पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ
छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी
छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे""".split()
ENGLISH_UNITS = "zero one two three four five six seven eight nine ten eleven twelve".split()
SCALES = {"सौ": 100, "हज़ार": 1000, "लाख": 100_000, "करोड़": 10_000_000, "hundred": 100, "thousand": 1000, "lakh": 100_000,
          "crore": 10_000_000}
WORD_RE = re.compile(r"\d+(?:st|nd|rd|th)\b|\d[\d,]*(?:\.\d+)?|%|[^\W\d_]+(?:[\u0900-\u0dff\u200c\u200d'’]+[^\W\d_]*)*")


def plain(word: str) -> str:
    """Lower case, with the spelling choices Hindi writers differ on removed: nukta dots, and ँ or ं."""
    word = unicodedata.normalize("NFD", word.lower())
    return "".join("ं" if c == "ँ" else c for c in word if c not in "़\u200c\u200d'’")


NUMBERS = {plain(w): n for n, w in enumerate(UNITS)} | {w: n for n, w in enumerate(ENGLISH_UNITS)}
NUMBERS |= {plain(w): n for w, n in {"पांच": 5, "छः": 6, "छे": 6, "पन्द्रह": 15, "अठ्ठाईस": 28, "नवासी": 89}.items()}
BIG = {plain(w): n for w, n in SCALES.items()}
# Prisma may write चौथी as 4th. पहले is left out, because it usually means "before".
ORDINALS = {plain(stem + end): f"{n}th" for n, stems in enumerate(
    ("पहल", "दूसर", "तीसर", "चौथ", "पाँचव पांचव", "छठ छठव", "सातव", "आठव", "नौव", "दसव"), 1) for stem in stems.split()
    for end in ("ा", "ी", "े", "ाँ", "ीं", "ें") if stem + end != "पहले"}


def spelled(word: str) -> str:
    """One word as the matcher compares it: 1,500 -> 1500, 2nd and दूसरी -> 2th, % -> percent."""
    word = "percent" if word == "%" else plain(word).replace(",", "")
    return ORDINALS.get(word) or re.sub(r"^(\d+)(st|nd|rd)$", r"\1th", word)


@functools.lru_cache(maxsize=None)
def sound_key(word: str) -> str:
    """laptop and लैपटॉप -> lptp. Vowels are left out, because the two scripts disagree on them most."""
    out = ""
    if word.isascii():
        for old, new in LATIN:
            word = word.replace(old, new)
        word = re.sub(r"c(?=[eiy])", "s", word).replace("c", "k")
        word = re.sub(r"g(?=[eiy])", "j", word)
        word = re.sub(r"(?<=[kgtdbjC])h", "", word)
        out = re.sub(r"(?<!^)y|[aeiou]", "", word)
    else:
        for i, char in enumerate(word):
            code = ord(char)
            if 0x0900 <= code < 0x0D80:  # Unicode lays the Indian scripts out alike, so Tamil க lands on क
                char = chr(0x0900 + code % 0x80)
            if char == "ं" and i + 1 < len(word):
                out += "n"
            elif char in CONSONANTS and not (char == "य" and i):
                out += CONSONANTS[char]
    return re.sub(r"(.)\1+", r"\1", out)


class Word:
    """One word, or one number written over several words (दो हज़ार छब्बीस)."""

    def __init__(self, text: str, start: int, end: int):
        self.text, self.start, self.end = text, start, end  # start and end count characters in the line
        self.key = text if text[0].isdigit() else sound_key(text)


def to_words(text: str) -> list[Word]:
    """Split text into words. Numbers become digits, whether they were written as digits or in words."""
    text = re.sub(r"\[[^\]]*\]", lambda note: " " * len(note[0]), text)  # [notes] are not spoken
    text = "".join(" " if c in "।॥" else str(unicodedata.digit(c)) if c.isdigit() else c for c in text)  # १५ -> 15
    found = list(WORD_RE.finditer(text))
    raw = [spelled(m[0]) for m in found]
    out, i = [], 0
    while i < len(raw):
        total, part, j, last = 0, None, i, None  # last: what kind of number word came before
        while j < len(raw):
            if raw[j] in NUMBERS and last in (None, "big"):
                part, last = NUMBERS[raw[j]], "unit"
            elif raw[j] in BIG and (last or raw[j] == plain("सौ")):  # सौ alone is 100, but a loose हज़ार is only a word
                scale = BIG[raw[j]]
                if scale == 100:
                    part = (part or 1) * 100
                else:
                    total, part = total + (part or 1) * scale, 0
                last = "big"
            else:
                break
            # "एक सौ पचास": the 50 is added to the 100, not put in its place
            if last == "unit" and j > i and BIG.get(raw[j - 1]) == 100:
                part += hundreds
            hundreds = part if last == "big" else 0
            j += 1
        if j > i:
            out.append(Word(str(total + (part or 0)), found[i].start(), found[j - 1].end()))
            i = j
        else:
            out.append(Word(raw[i], found[i].start(), found[i].end()))
            i += 1
    return out


@functools.lru_cache(maxsize=200_000)
def same(a: str, a_key: str, b: str, b_key: str) -> float:
    """How alike two words are: 1 for the same word, 0 for different ones."""
    if a == b:
        return 1.0
    if a[0].isdigit() or b[0].isdigit():
        return 0.0  # 10 is not 15, however close they look
    if a_key == b_key and len(a_key) >= 2:
        return 1.0 if a.isascii() != b.isascii() else 0.8
    spelling = difflib.SequenceMatcher(None, a, b).ratio()
    if min(len(a), len(b)) >= 4 and spelling >= 0.75:
        return spelling
    if min(len(a_key), len(b_key)) >= 4 and difflib.SequenceMatcher(None, a_key, b_key).ratio() >= 0.75:
        return 0.7
    return 0.0


# ---------------------------------------------------------------------------
# The script: spoken lines, and [notes] that are shown but never waited for
# ---------------------------------------------------------------------------

class Script:
    def __init__(self, text: str, name: str = "the script"):
        self.rows: list[dict] = []    # what the page shows, notes included
        self.words: list[Word] = []   # every spoken word, in order
        self.line_of: list[int] = []  # the spoken line (from 0) of each word
        self.starts: list[int] = []   # the first word of each spoken line
        self.lines: list[str] = []
        for row in (r.strip() for r in text.replace("\ufeff", "").splitlines()):
            words = to_words(row)
            if words:
                self.rows.append({"text": row, "line": len(self.lines), "words": [[w.start, w.end] for w in words]})
                self.starts.append(len(self.words))
                self.line_of += [len(self.lines)] * len(words)
                self.words += words
                self.lines.append(row)
            elif row:
                self.rows.append({"text": row.strip("[]").strip(), "line": None})
        if not self.words:
            raise ValueError(f"{name} has no words to speak. Write one sentence or two on each line.")
        if len(self.words) > MAX_WORDS:
            raise ValueError(f"{name} has {len(self.words)} words, and the limit is {MAX_WORDS}. Split it into parts.")
        # A word that comes up once in the script says exactly where the speaker is. है or a repeated word says little.
        seen = Counter(w.key for w in self.words)
        self.weight = [{1: 1.0, 2: 0.7}.get(seen[w.key], 0.4) * (0.5 if len(w.key) < 2 and not w.key.isdigit() else 1)
                       for w in self.words]

    def english_words(self) -> list[str]:
        """The English words in the script. Prisma is told to expect them, because they are the hardest to hear."""
        spoken = re.sub(r"\[[^\]]*\]", " ", " ".join(self.lines))
        found = {w.lower(): w for w in re.findall(r"[A-Za-z][A-Za-z'-]{2,}", spoken)}
        return list(found.values())[:200]


# ---------------------------------------------------------------------------
# The matcher: where in the script is the speaker now?
# ---------------------------------------------------------------------------

MAX_WORDS = 5000   # about 35 minutes of speech
RECENT = 14        # unplaced words that are kept, so two short pieces can be placed together
MISS = 0.3         # what one extra, missing or different word costs
NEAR = 3           # up to this many script words missed still counts as reading on
SOON = 15          # a jump of this size is a skipped phrase or a restarted sentence
CLOSE_JUMP, FAR_JUMP = 1.6, 2.4  # the score a jump needs; one matching rare word scores 1
MARGIN = 0.5       # a far jump must beat every other place by this much, or the marker waits for more words


class Matcher:
    """Follows one speaker. Give heard() each piece of text; it moves `position`, or leaves it where it is."""

    def __init__(self, script: Script, position: int = 0):
        self.script = script
        self.go_to(position)

    def go_to(self, position: int) -> None:
        """Put the marker on a word by hand. position counts words from 0; the script's length means finished."""
        self.position = max(0, min(position, len(self.script.words)))
        self.recent: list[Word] = []  # heard, but not placed in the script yet

    @property
    def line(self) -> int:
        return self.script.line_of[min(self.position, len(self.script.words) - 1)]

    def heard(self, text: str) -> dict:
        new = to_words(text)
        before = self.position
        place = self.find(new) if new else None
        if place is None:
            self.recent = (self.recent + new)[-RECENT:]
            return {"kind": "off" if new else "nothing", "from": before, "to": before, "score": 0.0, "earlier": 0}
        self.position = place["to"]
        self.recent = (self.recent + new)[place["used"]:][-RECENT:]
        kind = "back" if self.position < before else "skip" if place["start"] - before > NEAR else "read"
        return {"kind": kind, "from": before, "to": self.position, "score": round(place["score"], 2),
                "earlier": place["earlier"]}  # how many words that had seemed off script belong to this move

    def find(self, new: list[Word]) -> dict | None:
        """The best place for the recent words, or None when nothing fits well enough."""
        heard = self.recent + new
        places = self.places(heard, len(self.recent))
        for place in places:
            jump = place["start"] - self.position
            if -NEAR <= jump <= NEAR and place["to"] > self.position:
                # Reading on needs little proof, but half of what was just said has to be in the script.
                enough = place["matched"] >= len(new) / 2
                need, handicap = 1.2 if not enough else 0.15 if jump == 0 else 0.7, 0.0
            elif -SOON <= jump <= SOON:
                need, handicap = CLOSE_JUMP, 0.3
            else:
                need, handicap = FAR_JUMP, 0.6
            place["fits"], place["rank"] = place["score"] >= need, place["score"] - handicap
        best = max((p for p in places if p["fits"]), key=lambda p: (p["rank"], -abs(p["start"] - self.position)), default=None)
        if best is None:
            return None
        # "चीज़ है" fits several lines. If another place fits clearly better, or a jump has a close rival, wait for more.
        rival = max((p["rank"] for p in places if abs(p["to"] - best["to"]) > NEAR), default=0.0)
        moved = not -SOON <= best["start"] - self.position <= SOON
        return None if rival > best["rank"] - (MARGIN if moved else -MARGIN) else best

    def places(self, heard: list[Word], old: int) -> list[dict]:
        """Local alignment (Smith-Waterman) of the heard words with the whole script.

        Each result ends on a matching word, and that word must be one that was just heard. The best
        result for each end point is kept."""
        words, weight = self.script.words, self.script.weight
        blank = (0.0, -1, 0, 0)  # score, first matching script word, words matched, first matching heard word
        above, found = [blank] * (len(words) + 1), {}
        for h, spoken in enumerate(heard):
            row = [blank]
            for s, written in enumerate(words):
                alike = same(spoken.text, spoken.key, written.text, written.key)
                score, start, matched, begin = above[s]
                if alike:
                    cell = (score + alike * weight[s], start if start >= 0 else s, matched + 1, begin if start >= 0 else h)
                    if h >= old and (s not in found or cell[0] > found[s]["score"]):
                        found[s] = {"score": cell[0], "start": cell[1], "matched": cell[2], "to": s + 1, "used": h + 1,
                                    "earlier": max(0, old - cell[3])}
                else:
                    cell = (score - MISS, start, matched, begin)
                for other in (above[s + 1], row[s]):  # a word that is not in the script, or one that was left out
                    if other[0] - MISS > cell[0]:
                        cell = (other[0] - MISS, *other[1:])
                row.append(cell if cell[0] > 0 else blank)
            above = row
        return list(found.values())


# ---------------------------------------------------------------------------
# Prisma realtime: short pieces, so the page never falls far behind
# ---------------------------------------------------------------------------

STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_SAMPLES = 512  # Prisma wants 1,024-byte frames: 512 samples of 16-bit mono PCM
FRAME_BYTES = 2 * FRAME_SAMPLES
STREAM_RATES = (8000, 16000, 44100, 48000)
SESSION_S = 14 * 60  # Prisma ends a connection at 15 minutes
GRACE_S = 0.6        # how long a cut waits for a gap between words
TAIL_S = 2.5         # after the last sound, how long to wait for the last words
PAUSED_S = 1.5       # quiet for this long means the speaker has paused


def gnani_key() -> str:
    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    return key


def loudness(frame: bytes) -> float:
    samples = array("h", frame)
    return (sum(s * s for s in samples) / max(1, len(samples))) ** 0.5


class Listener:
    """Streams sound to Prisma, moves the matcher with what comes back, and reports every change through emit()."""

    def __init__(self, script: Script, language: str, piece_s: float, emit, position: int = 0):
        self.script, self.language, self.piece_s, self.emit = script, language, piece_s, emit
        self.matcher = Matcher(script, position)
        self.log: list[dict] = []
        self.sent_s = 0.0

    def headers(self, rate: int) -> dict:
        headers = {
            "x-api-key-id": gnani_key(),
            "model": STT_MODEL,
            "language_code": self.language,
            "format": "transcribe",
            "x-sample-rate": str(rate),
            "x-min-silence-ms": "300",     # a breath between phrases closes a piece on its own
            "x-min-segment-ms": "250",     # a mouse click is not a word
            "x-idle-timeout-sec": "900",   # a presenter may stop for minutes to fix the lights
        }
        if english := self.script.english_words():
            headers["keyterms"] = json.dumps(english)
        return headers

    async def run(self, frames, rate: int) -> None:
        """frames yields 1,024-byte pieces of sound at the speed they are spoken."""
        import websockets
        import websockets.exceptions

        try:
            ws = await websockets.connect(STT_STREAM_URL, additional_headers=self.headers(rate), open_timeout=15)
        except websockets.exceptions.InvalidStatus as err:
            code = err.response.status_code
            hint = " Check GNANI_API_KEY." if code in (401, 403) else ""
            raise ValueError(f"Prisma refused the connection with HTTP {code}.{hint}") from None
        except (websockets.exceptions.WebSocketException, TimeoutError, OSError) as err:
            raise ValueError(f"Could not open the Prisma connection: {err}") from None
        receiver = None
        try:
            hello = json.loads(await ws.recv())
            if hello.get("type") != "connected":
                raise ValueError(f"Prisma did not accept the settings: {hello.get('message', hello)}")
            receiver = asyncio.create_task(self.receive(ws))
            self.emit("state", {"state": "listening"})
            await self.send(ws, frames, rate)
            await asyncio.sleep(TAIL_S)
            await ws.close()
            await receiver
        except websockets.exceptions.ConnectionClosed as err:
            raise ValueError(f"The Prisma connection closed early: {err}") from None
        finally:
            if receiver:
                receiver.cancel()
            await ws.close()

    async def send(self, ws, frames, rate: int) -> None:
        """Send the sound. While someone is speaking, close the open piece about every piece_s seconds.

        Prisma sends text only when a piece closes, and a presenter can talk for 10 seconds without a pause.
        A cut waits up to GRACE_S for a quiet frame, so it usually falls between two words."""
        frame_s = FRAME_SAMPLES / rate
        floor, open_s, quiet_s, paused = 200.0, 0.0, 0.0, False
        async for frame in frames:
            await ws.send(frame)
            self.sent_s += frame_s
            level = loudness(frame)
            floor = min(max(level, 20.0), floor * 1.002)  # follows the room: down at once, up slowly
            if level > max(4 * floor, 250):
                quiet_s, open_s = 0.0, open_s + frame_s
                if paused:
                    paused = False
                    self.emit("state", {"state": "listening"})
            else:
                quiet_s += frame_s
                open_s += frame_s if open_s else 0.0
                if quiet_s >= 0.35:  # just over x-min-silence-ms in headers(). Change the two together
                    open_s = 0.0  # Prisma has closed this piece by itself
                if quiet_s >= PAUSED_S and not paused:
                    paused = True
                    self.emit("state", {"state": "paused"})
            if open_s >= self.piece_s and (quiet_s > 0 or open_s >= self.piece_s + GRACE_S):
                await ws.send(json.dumps({"type": "commit"}))
                open_s = 0.0
        await ws.send(json.dumps({"type": "commit"}))

    async def receive(self, ws) -> None:
        async for raw in ws:
            message = json.loads(raw)
            if message.get("type") == "error":
                raise ValueError(f"Prisma said: {message.get('message')}")
            text = message.get("text", "").strip() if message.get("type") == "transcript" else ""
            if text:
                self.place(text, message.get("latency"))

    def place(self, text: str, latency=None) -> None:
        move = self.matcher.heard(text)
        if move["kind"] == "nothing":
            return
        item = {"at_s": round(self.sent_s, 2), "heard": text, **move, "line": self.matcher.line + 1,
                "prisma_ms": latency}
        self.log.append(item)
        self.emit("move", item)


def read_mono(path: Path) -> tuple[int, bytes]:
    """A recording as one mono PCM stream (stereo is mixed down)."""
    try:
        with wave.open(str(path)) as w:
            rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
            data = w.readframes(w.getnframes())
    except EOFError:
        raise ValueError(f"{path.name} is empty or cut off. Save it again as a 16-bit WAV.") from None
    if width != 2 or rate not in STREAM_RATES:
        raise ValueError(f"{path.name} must be a 16-bit WAV at one of {STREAM_RATES} Hz (it is {8 * width}-bit, {rate} Hz).")
    samples = array("h", data)
    if channels > 1:
        samples = array("h", (sum(samples[i:i + channels]) // channels for i in range(0, len(samples), channels)))
    if len(samples) / rate > SESSION_S:
        raise ValueError(f"{path.name} is longer than 14 minutes. Split it into parts.")
    return rate, samples.tobytes()


async def play_at_real_speed(pcm: bytes, rate: int, fast: bool = False):
    """A recording, frame by frame, at the speed it was spoken. One second of quiet follows it."""
    pcm += bytes(2 * rate)
    pcm += bytes(-len(pcm) % FRAME_BYTES)
    start = time.monotonic()
    for i in range(0, len(pcm), FRAME_BYTES):
        wait = start + i / 2 / rate - time.monotonic()  # scheduled from the start, so it never drifts
        await asyncio.sleep(0 if fast else max(0, wait))
        yield pcm[i:i + FRAME_BYTES]


# ---------------------------------------------------------------------------
# What gets printed and saved
# ---------------------------------------------------------------------------

KINDS = {"read": "reading", "skip": "jumped ahead", "back": "went back", "off": "not in script, waiting"}


def clock(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{seconds % 60:04.1f}"


def print_event(kind: str, data: dict) -> None:
    if kind == "move":
        print(f"  {clock(data['at_s'])}  line {data['line']:<3} {KINDS[data['kind']]:<23} {data['heard']}", flush=True)
    elif data["state"] == "paused":
        print("           (quiet, waiting)", flush=True)


def write_report(script: Script, log: list[dict], out: Path, first: int = 0) -> tuple[Path, Path]:
    """follow.json (every piece Prisma heard) and read_through.md (what was skipped, repeated or added)."""
    out.mkdir(parents=True, exist_ok=True)
    read, back, added = set(), [], []
    for item in log:
        if item["kind"] == "off":
            added.append((clock(item["at_s"]), item["heard"]))
            continue
        while item["earlier"] > 0 and added:  # those words were the start of a jump, not an aside
            words = len(to_words(added[-1][1]))
            if words > item["earlier"]:
                break
            item = {**item, "earlier": item["earlier"] - words}
            added.pop()
        # Words passed over in a jump were not read, so count only the words that were matched up to.
        start = item["from"] if item["kind"] == "read" else script.starts[script.line_of[item["to"] - 1]]
        read |= {script.line_of[w] for w in range(start, item["to"])}
        if item["kind"] == "back":
            back.append(f"- {clock(item['at_s'])} line {script.line_of[item['to'] - 1] + 1}")
    last = max((script.line_of[i["to"] - 1] for i in log if i["to"]), default=-1)
    skipped = [f"- line {n + 1}: {script.lines[n]}" for n in range(script.line_of[min(first, len(script.words) - 1)], last)
               if n not in read]
    parts = ["# Read-through", ""]
    for title, rows in (("Lines skipped", skipped), ("Went back", back), ("Said, but not in the script", [f"- {at} {text}" for at, text in added])):
        parts += [f"## {title}", "", *(rows or ["- none"]), ""]
    report, raw = out / "read_through.md", out / "follow.json"
    report.write_text("\n".join(parts), encoding="utf-8")
    raw.write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report, raw


def check_against(times: list[dict], script: Script, log: list[dict]) -> tuple[int, list[str]]:
    """Compare a run with the known sample: was the marker on the right line at the end of each part?"""
    right, rows = 0, []
    for i, part in enumerate(times):
        until = times[i + 1]["start_s"] + 0.8 if i + 1 < len(times) else float("inf")  # the last words need a moment
        line = arrived = None
        for item in log:
            if item["at_s"] < until and item["to"]:
                line = script.line_of[item["to"] - 1] + 1  # the line of the last word that was matched
                if item["at_s"] >= part["start_s"] and line == part["line"] and arrived is None:
                    arrived = item["at_s"] - part["start_s"]
        right += line == part["line"]
        where = f"line {line}" if line else "not started"
        rows.append(f"  {'ok ' if line == part['line'] else 'NO '} {where:<8} "
                    + (f"{arrived:4.1f} s  " if arrived is not None else "        ") + part["what"])
    return right, rows


def load_script(path: Path) -> Script:
    return Script(path.read_text(encoding="utf-8"), path.name)


def follow(args) -> None:
    script = load_script(args.script)
    rate, pcm = read_mono(args.audio)
    times_file = args.audio.with_name(args.audio.stem + "_times.json")
    print(f"Script: {len(script.lines)} lines, {len(script.words)} words. Playing {args.audio.name} "
          f"({len(pcm) / 2 / rate:.1f} s) to {STT_MODEL} at the speed it was spoken:")
    listener = Listener(script, args.language, args.piece_s, print_event)
    asyncio.run(listener.run(play_at_real_speed(pcm, rate, fast=bool(os.getenv("TIMBRE_DRY_RUN"))), rate))
    if not listener.log:
        raise ValueError(f"Prisma heard no speech in {args.audio.name}. Play the file to check it, and check --language.")
    report, raw = write_report(script, listener.log, args.out)
    if times_file.exists():
        times = json.loads(times_file.read_text(encoding="utf-8"))
        right, rows = check_against(times, script, listener.log)
        print("Where the marker was after each part of the recording, and how soon that line was matched:")
        print("\n".join(rows))
        print(f"Right line: {right} of {len(times)} parts.")
    print(f"Saved {report} and {raw}. Prisma audio: {listener.sent_s:.1f} s.")


# ---------------------------------------------------------------------------
# make-sample: Timbre 3 plays the presenter, so no real person's voice is needed
# ---------------------------------------------------------------------------

STUDIO = AudioConfig(sample_rate=16000)  # what a microphone recording is sent to Prisma at


def make_sample(take_path: Path, script_path: Path, out: Path) -> None:
    take, script = json.loads(take_path.read_text(encoding="utf-8")), load_script(script_path)
    parts, voice, language, rate = take["parts"], take["voice"], take["language"], STUDIO["sample_rate"]
    if voice not in VOICES:
        raise ValueError(f"'{voice}' in {take_path.name} is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    for part in parts:
        check_tags(part["text"])
        part["what"]  # a missing field stops the program here, before anything is sent
        if not 1 <= part["line"] <= len(script.lines):
            raise ValueError(f"Line {part['line']} in {take_path.name} is not in {script_path.name}, "
                             f"which has {len(script.lines)} spoken lines.")
    client, track, times, characters = TimbreClient(), array("h", bytes(2 * rate)), [], 0
    for part in parts:
        audio = client.synthesize(part["text"], voice=voice, language=language, audio_config=STUDIO)
        characters += len(part["text"])
        with wave.open(io.BytesIO(audio)) as w:
            clip = array("h", w.readframes(w.getnframes()))
        start = len(track) / rate
        track.extend(clip)
        times.append({"start_s": round(start, 2), "end_s": round(len(track) / rate, 2), "line": part["line"],
                      "what": part["what"]})
        track.extend(array("h", bytes(2 * int(part.get("gap_s", take.get("gap_s", 0.6)) * rate))))
        print(f"  {clock(start)}  {len(clip) / rate:4.1f}s  {part['what']}")
    rng = random.Random(87)  # a little room noise, because a real room is never perfectly silent
    track = array("h", (max(-32768, min(32767, s + int(rng.gauss(0, 50)))) for s in track))
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(track.tobytes())
    out.with_name(out.stem + "_times.json").write_text(json.dumps(times, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {out} ({len(track) / rate:.1f} s, voice {voice}). Characters: {characters}")


# ---------------------------------------------------------------------------
# serve: the teleprompter page, with your microphone or the sample
# ---------------------------------------------------------------------------

async def microphone(chunks: asyncio.Queue):
    """Frames of exactly 1,024 bytes from whatever sizes the browser sends, until it stops or 14 minutes pass."""
    buffer, start = b"", time.monotonic()
    while time.monotonic() - start < SESSION_S and (chunk := await chunks.get()) is not None:
        buffer += chunk
        while len(buffer) >= FRAME_BYTES:
            yield buffer[:FRAME_BYTES]
            buffer = buffer[FRAME_BYTES:]


async def run_session(socket, args, start: dict) -> None:
    """One press of Start: the page's sound goes in, and the marker's moves go back to the page."""
    from aiohttp import WSMsgType

    script, events, chunks = load_script(args.script), asyncio.Queue(), asyncio.Queue()
    first = int(start.get("position", 0))

    def emit(kind: str, data: dict) -> None:
        print_event(kind, data)
        events.put_nowait({"event": kind, **data})

    listener = Listener(script, args.language, args.piece_s, emit, first)

    async def from_page() -> None:  # sound, a click on a line, or Stop
        async for message in socket:
            if message.type == WSMsgType.BINARY:
                chunks.put_nowait(message.data)
            elif message.type == WSMsgType.TEXT:
                command = json.loads(message.data)
                if "go_to" not in command:
                    break
                listener.matcher.go_to(int(command["go_to"]))
        chunks.put_nowait(None)

    async def to_page() -> None:
        while (event := await events.get()) is not None:
            try:
                await socket.send_json(event)
            except ConnectionError:
                return  # the tab was closed

    if start["source"] == "mic":
        rate, frames = start["rate"], microphone(chunks)
    else:
        rate, pcm = read_mono(args.audio)
        frames = play_at_real_speed(pcm, rate)
    print(f"Started: {'microphone' if start['source'] == 'mic' else args.audio.name}.", flush=True)
    reader, writer = asyncio.create_task(from_page()), asyncio.create_task(to_page())
    job = asyncio.create_task(listener.run(frames, rate))
    if start["source"] != "mic":
        reader.add_done_callback(lambda _: job.cancel())  # Stop ends the sample at once
    try:
        await job
        events.put_nowait({"event": "done", "message": "Stopped. Press Start to go on from the marked line."})
    except asyncio.CancelledError:
        events.put_nowait({"event": "done", "message": "Stopped. Press Start to go on from the marked line."})
    except (ValueError, OSError) as err:
        print(f"  Error: {err}", flush=True)
        events.put_nowait({"event": "error", "message": str(err)})
    events.put_nowait(None)
    await writer
    reader.cancel()
    if listener.log:
        report, _ = write_report(script, listener.log, args.out, first)
        print(f"Saved {report}. Prisma audio: {listener.sent_s:.1f} s.", flush=True)


def serve(args) -> None:
    from aiohttp import WSMsgType, web

    script = load_script(args.script)  # find mistakes in the files now, not when someone presses Start
    if args.audio.exists():
        read_mono(args.audio)
    busy = asyncio.Lock()

    async def page(_request):
        return web.FileResponse(HERE / "teleprompter.html")

    async def sample(_request):
        return web.FileResponse(args.audio) if args.audio.exists() else web.HTTPNotFound()

    async def websocket(request):
        # Any web page can try to open a connection to this computer. Only our own page may use your account.
        if request.headers.get("Origin") not in (f"http://127.0.0.1:{args.port}", f"http://localhost:{args.port}"):
            raise web.HTTPForbidden(text="Open the page from this program.")
        socket = web.WebSocketResponse(max_msg_size=2**20)
        await socket.prepare(request)
        now = load_script(args.script)  # read again, so an edited script needs only a page refresh
        await socket.send_json({"event": "script", "name": args.script.name, "rows": now.rows, "sample": args.audio.exists()})
        first = await socket.receive()  # {"source": "sample"} or {"source": "mic", "rate": 48000}
        if first.type != WSMsgType.TEXT:
            return socket
        start = json.loads(first.data)
        if busy.locked():
            await socket.send_json({"event": "error", "message": "The teleprompter is already running in another tab."})
        elif start.get("source") == "mic" and start.get("rate") not in STREAM_RATES:
            await socket.send_json({"event": "error", "message": f"This microphone runs at {start.get('rate')} Hz, which "
                                    "Prisma can't take. Set it to 48000 Hz in your computer's sound settings."})
        else:
            async with busy:
                await run_session(socket, args, start)
        await socket.close()
        return socket

    app = web.Application()
    app.add_routes([web.get("/", page), web.get("/sample.wav", sample), web.get("/ws", websocket)])
    url = f"http://127.0.0.1:{args.port}"
    print(f"Script: {len(script.lines)} lines, {len(script.words)} words. Open {url} in your browser. "
          "Press Ctrl+C here to stop.", flush=True)
    if args.browser:
        webbrowser.open(url)
    web.run_app(app, host="127.0.0.1", port=args.port, access_log=None, print=None)
    print("Stopped.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("serve", help="open the teleprompter page")
    f = sub.add_parser("follow", help="follow a recording in the terminal")
    for p in (s, f):
        p.add_argument("--audio", type=Path, default=HERE / "sample_take.wav", help="16-bit WAV of someone reading the script")
        p.add_argument("--language", default="hi-IN", help="the language the speaker reads in")
        p.add_argument("--piece-s", type=float, default=1.5, help="send words back at least this often, in seconds")
        p.add_argument("--out", type=Path, default=HERE / "out")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--browser", action=argparse.BooleanOptionalAction, default=True)
    m = sub.add_parser("make-sample", help="voice the sample presenter with Timbre 3")
    m.add_argument("--take", type=Path, default=HERE / "sample_take.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_take.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    for p in (s, f, m):
        p.add_argument("--script", type=Path, default=HERE / "script.txt", help="your script, one or two sentences a line")
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_take.wav", args.force)
        make_sample(args.take, args.script, args.out)
        return
    if not 0.8 <= args.piece_s <= 5:
        raise ValueError("--piece-s must be between 0.8 and 5.")
    gnani_key()
    follow(args) if args.command == "follow" else serve(args)


if __name__ == "__main__":
    run(main)
