"""Reading fluency checks for a class: Timbre reads the model passage, Prisma hears each child, an alignment scores words correct per minute.

Make sample readings once (Timbre 3 voices three children with planted mistakes):
    python3 reading_fluency.py make-sample --class-file class.json --script sample_script.json

Assess the class: model reading, one transcript per child, the report and a practice clip each:
    python3 reading_fluency.py assess --class-file class.json --out out
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import random
import re
import time
import unicodedata
import wave
from array import array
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

AUDIO = AudioConfig(sample_rate=24000)  # the model reading and practice clips play in a classroom app
REC_RATE = 16000  # children's recordings: 16 kHz mono WAV, what a phone or tablet app records
REC_AUDIO = AudioConfig(sample_rate=REC_RATE)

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


def load_class(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("language", "teacher_voice", "target_wcpm", "passage", "students"):
        if key not in data:
            raise ValueError(f"{path.name} needs a {key!r} field.")
    if data["teacher_voice"] not in VOICES:
        raise ValueError(f"'{data['teacher_voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if TAG_RE.search(data["passage"]["text"]):
        raise ValueError("Keep audio tags out of the passage text: it is also the answer key the children are scored against.")
    ids = [s["id"] for s in data["students"]]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Student ids in {path.name} must be unique.")
    return data


# ---------------------------------------------------------------------------
# Audio helpers: read and write 16 kHz recordings, find where the reading starts and ends
# ---------------------------------------------------------------------------

def read_recording(path: Path) -> array:
    try:
        w = wave.open(str(path))
    except (wave.Error, EOFError):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it first: "
                         f"ffmpeg -i in.m4a -ac 1 -ar {REC_RATE} out.wav") from None
    with w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        if w.getframerate() != REC_RATE:
            raise ValueError(f"{path.name} is {w.getframerate()} Hz; record or convert it to {REC_RATE} Hz "
                             f"(ffmpeg -i in.m4a -ac 1 -ar {REC_RATE} out.wav).")
        return array("h", w.readframes(w.getnframes()))


def wav_bytes(samples: array) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(REC_RATE)
        w.writeframes(samples.tobytes())
    return buf.getvalue()


def frame_levels(samples: array, frame_ms: int = 20) -> list[float]:
    """Loudness (RMS) of each 20 ms frame."""
    n = REC_RATE * frame_ms // 1000
    levels = []
    for i in range(0, len(samples) - n + 1, n):
        frame = samples[i:i + n]
        levels.append((sum(s * s for s in frame) / n) ** 0.5)
    return levels


def reading_span(samples: array) -> tuple[float, float]:
    """Start and end of the reading in seconds, so silence before and after doesn't lower the score.

    Pauses inside the reading are kept: hesitation is part of fluency.
    """
    levels = frame_levels(samples)
    if not levels:
        return 0.0, 0.0
    floor = sorted(levels)[len(levels) // 10]  # the quietest tenth is room noise
    peak = max(levels)
    threshold = min(max(floor * 4, peak * 0.05), peak * 0.5)  # a steady signal still counts as reading
    loud = [i for i, level in enumerate(levels) if level > threshold]
    if not loud:
        return 0.0, 0.0
    return loud[0] * 0.02, (loud[-1] + 1) * 0.02


def split_for_prisma(samples: array, max_s: float = 28.0) -> list[array]:
    """Prisma REST takes up to 30 s per request: cut long readings at the quietest moment before 28 s."""
    pieces, limit = [], int(max_s * REC_RATE)
    while len(samples) > limit:
        levels = frame_levels(samples[:limit])
        search = levels[len(levels) // 2:]  # cut somewhere in the second half of the window
        cut_frame = len(levels) // 2 + min(range(len(search)), key=search.__getitem__)
        cut = (cut_frame + 1) * REC_RATE // 50
        pieces.append(samples[:cut])
        samples = samples[cut:]
    pieces.append(samples)
    return pieces


# ---------------------------------------------------------------------------
# Prisma: one transcript per child, with no passage context
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def transcribe(audio: bytes, language: str, previous_text: str = "") -> str:
    """Send one clip under 30 s. No keyterms or topic: context would nudge Prisma towards the passage and hide mistakes."""
    import requests

    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    data = {"model": STT_MODEL, "language_code": language, "format": "verbatim"}
    if previous_text:
        data["previous_text"] = previous_text  # only the child's own earlier words, when a reading is split
    for attempt in range(1, 4):
        response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                 files={"audio_file": ("reading.wav", audio, "audio/wav")}, data=data, timeout=(5, 60))  # 5 seconds to connect
        if response.status_code == 200:
            return response.json().get("transcript", "").strip()
        if response.status_code != 429 and response.status_code < 500:
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}")
        time.sleep(2 * attempt)  # rate limit or a temporary server error: wait and send it again
    raise ValueError(f"Prisma returned {response.status_code} on 3 tries. Try again in a minute.")


# ---------------------------------------------------------------------------
# Scoring: align what the child said with the passage, word by word
# ---------------------------------------------------------------------------

PUNCT_RE = re.compile(r"[।॥,.;:!?\"'“”‘’()\[\]{}…\-–—]")


def words(text: str) -> list[str]:
    """Passage or transcript to comparable words: no punctuation, nukta and chandrabindu folded.

    Folding keeps spelling choices (ज़/ज, हँस/हंस) from counting as reading mistakes.
    """
    text = unicodedata.normalize("NFC", TAG_RE.sub(" ", text))
    text = unicodedata.normalize("NFD", text).replace("़", "")  # nukta
    text = unicodedata.normalize("NFC", text).replace("ँ", "ं")  # chandrabindu -> anusvara
    return PUNCT_RE.sub(" ", text).casefold().split()  # casefold: "The" and "the" are the same word


def display_words(text: str) -> list[str]:
    """The passage's own spelling, one entry per word from words(), for the report and practice clips."""
    return PUNCT_RE.sub(" ", unicodedata.normalize("NFC", text)).split()


def spelling_key(word: str) -> str:
    """One key for the ways a word is spelled: गये/गए, पन्द्रह/पंद्रह, क्यूंकि/क्योंकि, चिठ्ठी/चिट्ठी, colour/color."""
    word = re.sub("[ः\u200c\u200d]", "", word)
    word = re.sub(r"[ङञणनम]्(?=[क-ह])", "ं", word)
    for old, new in (("ये", "ए"), ("यी", "ई"), ("क्यू", "क्यो"), ("ृ", "्रि"), ("ठ्ठ", "ट्ठ"), ("छ्छ", "च्छ"), ("ध्ध", "द्ध"), ("थ्थ", "त्थ")):
        word = word.replace(old, new)
    word = re.sub(r"(?<=[a-z]{3})our(?=s?$|ed$|ing$|ful$|ite)", "or", word)  # colour, not four
    return re.sub(r"(?<=[a-z]{3})is(?=(?:e[sd]?|ing)$)", "iz", word)  # realise, not wise


def same_but_vowel_length(a: str, b: str) -> bool:
    """पकौड़े / पकोड़े, ज़रूरत / ज़रुरत: only the long and short vowel signs differ."""
    short = str.maketrans("ीूैौॉईऊऐऔ", "िुेोाइउएओ")
    return spelling_key(a).translate(short) == spelling_key(b).translate(short)


def close_enough(a: str, b: str) -> bool:
    """Same word, spelled differently by the transcript (पकौड़े / पकोड़े).

    A long or short vowel sign is a spelling slip in a long word, but another word in a short one (पिता / पीता).
    The nasal dot is left out just as easily (बच्चों / बच्चो), but in a short word it matters (कहां / कहा)."""
    bare_a, bare_b, shorter = a.replace("ं", ""), b.replace("ं", ""), min(len(a), len(b))
    return (spelling_key(a) == spelling_key(b) or shorter >= 4 and spelling_key(bare_a) == spelling_key(bare_b)
            or shorter >= 5 and same_but_vowel_length(bare_a, bare_b))


def sounds_near(a: str, b: str) -> bool:
    """Another word that looks almost the same (बजाकर / बताकर): a misread, but the teacher should listen to it."""
    return same_but_vowel_length(a, b) or min(len(a), len(b)) >= 4 and SequenceMatcher(None, a, b).ratio() >= 0.8


def pair_cost(a: str, b: str) -> float:
    """0 for the same word, 0.4 for a spelling variant, just under 1 for a misread (similar words pair first)."""
    if a == b:
        return 0.0
    if close_enough(a, b):
        return 0.4
    return 1.0 - 0.1 * SequenceMatcher(None, a, b).ratio()


def align(passage: list[str], heard: list[str]) -> list[tuple[str, int | None, int | None]]:
    """Word-level edit distance. Returns (op, passage index, heard index); op is ok, close, sub, skip or extra.

    A word written as two (बजाकर / बजा कर), or two written as one, counts as read correctly.
    """
    n, m = len(passage), len(heard)
    cost = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        cost[i][0] = i
    for j in range(m + 1):
        cost[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            match = pair_cost(passage[i - 1], heard[j - 1])
            cost[i][j] = min(cost[i - 1][j - 1] + match, cost[i - 1][j] + 1, cost[i][j - 1] + 1)
            if j > 1 and passage[i - 1] == heard[j - 2] + heard[j - 1]:
                cost[i][j] = min(cost[i][j], cost[i - 1][j - 2])
            if i > 1 and passage[i - 2] + passage[i - 1] == heard[j - 1]:
                cost[i][j] = min(cost[i][j], cost[i - 2][j - 1])
    ops, i, j = [], n, m
    while i or j:
        if i and j > 1 and passage[i - 1] == heard[j - 2] + heard[j - 1] and cost[i][j] == cost[i - 1][j - 2]:
            ops.append(("ok", i - 1, j - 2))
            i, j = i - 1, j - 2
            continue
        if i > 1 and j and passage[i - 2] + passage[i - 1] == heard[j - 1] and cost[i][j] == cost[i - 2][j - 1]:
            ops += [("ok", i - 1, j - 1), ("ok", i - 2, j - 1)]
            i, j = i - 2, j - 1
            continue
        if i and j:
            match = pair_cost(passage[i - 1], heard[j - 1])
            if cost[i][j] == cost[i - 1][j - 1] + match:
                ops.append(("ok" if match == 0 else "close" if match == 0.4 else "sub", i - 1, j - 1))
                i, j = i - 1, j - 1
                continue
        if i and cost[i][j] == cost[i - 1][j] + 1:
            ops.append(("skip", i - 1, None))
            i -= 1
        else:
            ops.append(("extra", None, j - 1))
            j -= 1
    ops.reverse()
    # Words after the last one the child read were not reached (a timed probe stopped them); they are not skips.
    last_read = max((k for k, op in enumerate(ops) if op[0] in ("ok", "close", "sub")), default=-1)
    return [("unread", p, h) if k > last_read and op == "skip" else (op, p, h) for k, (op, p, h) in enumerate(ops)]


def score(passage_words: list[str], heard: list[str], ops: list, seconds: float, target: float) -> dict:
    count = {op: sum(1 for o in ops if o[0] == op) for op in ("ok", "close", "sub", "skip", "extra", "unread")}
    correct = count["ok"] + count["close"]
    attempted = len(passage_words) - count["unread"]
    wcpm = round(correct / (seconds / 60)) if seconds > 0 else 0
    missed = []  # misread words first (the child saw them and got them wrong), then skipped ones
    for wanted in ("sub", "skip"):
        for op, p, _ in ops:
            if op == wanted and passage_words[p] not in missed:
                missed.append(passage_words[p])
    band = "on track" if wcpm >= target else "nearly there" if wcpm >= 0.75 * target else "needs support"
    return {
        "words_in_passage": len(passage_words), "words_attempted": attempted, "correct": correct,
        "skipped": count["skip"], "substituted": count["sub"], "extra": count["extra"],
        "not_reached": count["unread"], "spelling_variants": count["close"],
        "reading_seconds": round(seconds, 1), "wcpm": wcpm,
        "accuracy_pct": round(100 * correct / attempted) if attempted else 0, "band": band,
        "missed_words": missed,
        # check: the two words are nearly the same, so it may be the transcript's mistake and not the child's
        "substitutions": [{"expected": passage_words[p], "heard": heard[q],
                           "check": sounds_near(words(passage_words[p])[0], words(heard[q])[0])}
                          for op, p, q in ops if op == "sub"],
        "skipped_words": [passage_words[p] for op, p, _ in ops if op == "skip"],
    }


# ---------------------------------------------------------------------------
# Timbre: the model reading and one practice clip per child
# ---------------------------------------------------------------------------

def model_reading_text(passage: dict) -> str:
    return f"{passage['title']}। <pauses> <slow> {passage['text']}"


PRACTICE_LINES = {  # what the teacher's voice says in each child's practice clip
    "hi-IN": {"praise": "<excited> शाबाश {name}! तुमने पूरी कहानी सही पढ़ी।",
              "retry": "{name}, ये शब्द मेरे साथ फिर से पढ़ो। <slow> {words}। <pauses> बहुत अच्छे!"},
    "en-IN": {"praise": "<excited> Well done, {name}! You read the whole story correctly.",
              "retry": "{name}, let's read these words again together. <slow> {words}. <pauses> Very good!"},
}


def practice_text(name: str, missed: list[str], language: str, custom: dict | None = None,
                  unread: list[str] | None = None) -> str:
    """Praise if the whole story was read without a mistake. Otherwise words to practise, read slowly: the longer
    missed words, or the short ones (से, में) if only those were missed, or the next words if the child stopped early.

    The sentences come from "practice_lines" in class.json if set, otherwise PRACTICE_LINES for the language.
    """
    lines = custom or PRACTICE_LINES.get(language)
    if not lines:
        raise ValueError(f"No practice sentences for {language}. Add \"practice_lines\" to class.json "
                         "(see the README), or run with --no-audio.")
    missed = [w for w in missed if len(w) > 3] or missed or unread
    if not missed:
        return lines["praise"].format(name=name)
    return lines["retry"].format(name=name, words=", ".join(missed[:6]))


def render_if_changed(client: TimbreClient, manifest: dict, key: str, text: str, path: Path,
                      voice: str, language: str) -> int:
    """Render only new or changed text, so re-running a report doesn't pay twice."""
    entry = {"text": text, "voice": voice, "language": language}  # a new voice needs a new clip too
    if manifest.get(key) == entry and path.exists():
        return 0
    client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=path)
    manifest[key] = entry
    return len(text)


# ---------------------------------------------------------------------------
# Report: CSV for the register, HTML for the teacher, JSON for an app
# ---------------------------------------------------------------------------

def marked_passage(passage_words: list[str], heard: list[str], ops: list) -> list[dict]:
    """The passage word by word, each with what happened to it, for the HTML report to colour."""
    return [{"word": passage_words[p] if p is not None else heard[q], "op": op,
             "heard": heard[q] if op == "sub" else None,
             "check": op == "sub" and sounds_near(words(passage_words[p])[0], words(heard[q])[0])} for op, p, q in ops]


def near_misses(result: dict) -> str:
    """'बजाकर > बताकर': misreads so close that the teacher should listen before trusting them."""
    return ", ".join(f"{s['expected']} > {s['heard']}" for s in result["substitutions"] if s["check"])


def write_report(cls: dict, rows: list[dict], out: Path) -> None:
    fields = ["student_id", "name", "wcpm", "accuracy_pct", "band", "correct", "words_attempted", "skipped",
              "substituted", "extra", "not_reached", "reading_seconds", "missed_words", "listen_again"]
    with open(out / "report.csv", "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Hindi
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "missed_words": " ".join(row["missed_words"]), "listen_again": near_misses(row)})
    results = {k: cls.get(k) for k in ("school", "class", "target_wcpm")} | {"passage": cls["passage"], "students": rows}
    data = json.dumps(results, ensure_ascii=False, indent=2)
    (out / "results.json").write_text(data + "\n", encoding="utf-8")
    # The page draws itself from the same data, so the report and results.json never disagree.
    template = (HERE / "report_template.html").read_text(encoding="utf-8")
    safe = data.replace("</", "<\\/")  # nothing in a name or transcript can close the script block
    (out / "report.html").write_text(template.replace("/*RESULTS*/null", safe), encoding="utf-8")


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def make_sample(cls_path: Path, script_path: Path, noise_db: float, only: list[str], out_dir: Path | None) -> None:
    cls = load_class(cls_path)
    readings = json.loads(script_path.read_text(encoding="utf-8"))["readings"]
    for item in readings.values():
        check_tags(item["text"])
        if item["voice"] not in VOICES:
            raise ValueError(f"'{item['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
        if item["speed"] not in SPEEDS:
            raise ValueError(f"Speed {item['speed']} is not supported. Use {', '.join(map(str, SPEEDS))}.")
    client, billable = TimbreClient(), 0
    rng, sigma = random.Random(50), 32768 * 10 ** (noise_db / 20)
    students = [s for s in cls["students"] if not only or s["id"] in only]
    for student in students:
        item = readings[student["id"]]
        audio = client.synthesize(item["text"], voice=item["voice"], model=MODEL, language=cls["language"],
                                  speed=item["speed"], audio_config=REC_AUDIO)
        billable += len(item["text"])
        with wave.open(io.BytesIO(audio)) as w:
            clip = array("h", w.readframes(w.getnframes()))
        # A second of classroom quiet before the child starts and after they stop, plus light background noise.
        clip = array("h", bytes(REC_RATE * 2)) + clip + array("h", bytes(int(0.8 * REC_RATE) * 2))
        noisy = array("h", (max(-32768, min(32767, s + int(rng.gauss(0, sigma)))) for s in clip))
        path = Path(student["recording"])
        path = out_dir / path.name if out_dir else path if path.is_absolute() else cls_path.parent / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(wav_bytes(noisy))
        print(f"  {student['id']}  {student['name']:<8} {len(noisy) / REC_RATE:5.1f}s  {item['planted']}")
    print(f"Saved {len(students)} sample readings. Billable characters: {billable}")


def assess(cls_path: Path, out: Path, speak: bool, reuse: bool) -> None:
    cls = load_class(cls_path)
    passage_words = words(cls["passage"]["text"])  # compared with the transcript
    shown = display_words(cls["passage"]["text"])  # the same words as printed in the book
    if len(shown) != len(passage_words):
        raise ValueError("Could not split the passage into words consistently; remove unusual symbols from it.")
    language, target = cls["language"], cls["target_wcpm"]
    model_text = model_reading_text(cls["passage"])
    practice = {}  # filled after scoring; tags checked before any Timbre request
    if speak:  # check the practice sentences exist now, before any paid Prisma request
        practice_text("", [], language, cls.get("practice_lines"))
    recordings = {}
    for student in cls["students"]:  # every file is opened before the first paid request
        rec_path = Path(student["recording"])
        rec_path = rec_path if rec_path.is_absolute() else cls_path.parent / rec_path
        read_recording(rec_path)
        recordings[student["id"]] = rec_path
    out.mkdir(parents=True, exist_ok=True)
    cache_path = out / "transcripts.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if reuse and cache_path.exists() else {}

    if speak or any(student["id"] not in cache for student in cls["students"]):
        TimbreClient()  # a missing or mistyped key is reported here, before anything is sent
    print(f"Passage '{cls['passage']['title']}': {len(passage_words)} words. Listening with {STT_MODEL}:")
    rows, prisma_seconds = [], 0.0
    for student in cls["students"]:
        rec_path = recordings[student["id"]]
        samples = read_recording(rec_path)
        start, end = reading_span(samples)
        if student["id"] in cache:
            transcript = cache[student["id"]]
        else:
            texts = []
            for piece in split_for_prisma(samples):
                texts.append(transcribe(wav_bytes(piece), language, previous_text=" ".join(texts)[-1500:]))
                prisma_seconds += len(piece) / REC_RATE
            transcript = cache[student["id"]] = " ".join(t for t in texts if t)
        heard, heard_shown = words(transcript), display_words(TAG_RE.sub(" ", transcript))
        if len(heard_shown) != len(heard):
            heard_shown = heard  # an unusual symbol split differently: show the folded spelling instead
        ops = align(passage_words, heard)
        result = score(shown, heard_shown, ops, end - start, target)
        if speak:
            practice[student["id"]] = practice_text(student["name"], result["missed_words"], language,
                                                    cls.get("practice_lines"),
                                                    [shown[p] for op, p, _ in ops if op == "unread"])
        rows.append({"student_id": student["id"], "name": student["name"], **result, "transcript": transcript,
                     "words": marked_passage(shown, heard_shown, ops),
                     "recording_rel": os.path.relpath(rec_path, out), "practice_rel": f"practice/{student['id']}.wav"})
        print(f"  {student['id']}  {student['name']:<8} {result['reading_seconds']:5.1f}s  WCPM {result['wcpm']:>3}  "
              f"correct {result['correct']}/{result['words_attempted']}  skipped {result['skipped']}  "
              f"misread {result['substituted']}  extra {result['extra']}  {result['band']}")
        print(f"      heard: {transcript}")
        if near_misses(result):
            print(f"      listen again, nearly the same word: {near_misses(result)}")
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    billable = 0
    if speak:
        for text in [model_text, *practice.values()]:
            check_tags(text)
        client = TimbreClient(timeout=(5, 60))
        manifest_path = out / "audio_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
        billable += render_if_changed(client, manifest, "model_reading", model_text, out / "model_reading.wav",
                                      cls["teacher_voice"], language)
        for sid, text in practice.items():
            billable += render_if_changed(client, manifest, sid, text, out / "practice" / f"{sid}.wav",
                                          cls["teacher_voice"], language)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Model reading and {len(practice)} practice clips in {out} ({cls['teacher_voice']}).")
    write_report(cls, rows, out)
    print(f"Saved report.html, report.csv and results.json to {out}. "
          f"Prisma audio: {prisma_seconds:.1f} s. Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sample = sub.add_parser("make-sample", help="voice sample children's readings with Timbre 3")
    sample.add_argument("--class-file", type=Path, default=HERE / "class.json")
    sample.add_argument("--script", type=Path, default=HERE / "sample_script.json")
    sample.add_argument("--noise-db", type=float, default=-48, help="background noise level (dBFS)")
    sample.add_argument("--students", nargs="*", default=[], help="only these student ids (default: all)")
    sample.add_argument("--out-dir", type=Path, help="save here instead of the paths in the class file")
    check = sub.add_parser("assess", help="score every child's recording and write the report")
    check.add_argument("--class-file", type=Path, default=HERE / "class.json")
    check.add_argument("--out", type=Path, default=HERE / "out")
    check.add_argument("--no-audio", action="store_true", help="skip the model reading and practice clips")
    check.add_argument("--reuse-transcripts", action="store_true",
                       help="score again from out/transcripts.json without sending audio to Prisma")
    args = parser.parse_args()
    if args.command == "make-sample":
        make_sample(args.class_file, args.script, args.noise_db, args.students, args.out_dir)
    else:
        assess(args.class_file, args.out, speak=not args.no_audio, reuse=args.reuse_transcripts)


if __name__ == "__main__":
    run(main)
