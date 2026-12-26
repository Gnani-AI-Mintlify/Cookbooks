"""Turn a live train-status feed into chimed Hindi, English and regional station announcements, with a play schedule.

Usage:
    python3 make_announcements.py --feed train_status.json --station station.json --out out/announcements

Add --translations translations.json to reuse saved translations and skip the LLM.
Re-run it on every new feed: phrases already rendered come from the cache and cost nothing.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import re
import struct
import unicodedata
import wave
from datetime import datetime, timedelta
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

AUDIO = AudioConfig(sample_rate=24000)  # 24 kHz WAV is plenty for a PA system and joins cleanly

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


LANGUAGE_NAMES = {
    "hi-IN": "Hindi", "en-IN": "Indian English", "ta-IN": "Tamil", "te-IN": "Telugu",
    "kn-IN": "Kannada", "ml-IN": "Malayalam", "mr-IN": "Marathi", "bn-IN": "Bengali",
    "gu-IN": "Gujarati", "pa-IN": "Punjabi",
}
SOURCE_LANGUAGE = "en-IN"  # templates are written in English; every other language comes from Evon
BODY_SPEED = 1.0  # 0.8, 1.0 or 1.2; try 0.8 if the platform is noisy
GAP_AFTER_CHIME, GAP_BETWEEN_LANGUAGES, GAP_BETWEEN_ANNOUNCEMENTS = 0.4, 0.8, 5.0  # seconds

PROMPT = (
    "Translate the railway announcement into {language}, in the {language} script. "
    "You write Indian Railways station announcements. Rewrite the announcement in {language}, "
    "using the standard wording Indian Railways uses for {language} announcements. "
    "Keep every part of it, starting with the words for 'train number'. "
    "Copy every number exactly as written, in the digits 0-9, with the train number spaced out digit by digit. "
    "Train and station names are names: write them in the {language} script as they sound, never translate their meaning. "
    "Do not add a greeting or anything else. Reply with the announcement only."
)
# One value in a line: a time (15:25), or a number such as 12628, 5 or platform 3A.
VALUE_RE = re.compile(r"(?<!\d)\d{1,2}[:.]\d{2}(?!\d)|\d+(?:[A-Z](?![A-Za-z]))?")


def join_digits(text: str) -> str:
    """Spaced digits are joined, so "1 2 6 2 8" and "12628" count as the same train number."""
    return re.sub(r"(?<=\d) +(?=\d)", "", text)


# How A, B, C and D are written in the scripts of LANGUAGE_NAMES, for platforms such as 7A ("7ए", "7 ಎ").
LETTERS = {"A": "ए ಎ ஏ ఎ ఏ എ এ એ ਏ", "B": "बी ಬಿ பி బి ബി বি બી ਬੀ", "C": "सी ಸಿ சி సి സി সি સી ਸੀ", "D": "डी ಡಿ டி డి ഡി ডি ડી ਡੀ"}


def join_letters(text: str, train: dict) -> str:
    """This train's platforms with a letter, always written as 7A: "7ए", "7 A" and "7-A" are the same platform."""
    for value in map(str, train.values()):
        if match := re.fullmatch(r"(\d+)[ -]?([A-Za-z])", value.strip()):
            number, letter = match[1], match[2].upper()
            ways = "|".join([letter, letter.lower(), *LETTERS.get(letter, "").split()])
            text = re.sub(rf"(?<!\d){number}[\s\u200c-]*(?:{ways})(?![^\W\d_]|[\u0900-\u0DFF])", number + letter, text)
    return text


def numbers(text: str) -> list[str]:
    """Every number in a line, sorted, so word order can change between languages but values cannot."""
    return sorted(value.replace(".", ":") for value in VALUE_RE.findall(join_digits(text)))


def plain(text: str) -> str:
    """Text for comparing words: without the Hindi dot (फ़ = फ) and the invisible joiners in Kannada and other scripts."""
    text = unicodedata.normalize("NFD", text).replace("\u093c", "").replace("\u200c", "").replace("\u200d", "")
    return unicodedata.normalize("NFC", text).lower()


def beside(text: str, value: str, words: list[str]) -> bool:
    """True if one of these words stands beside this number. "#" marks where the number goes: "# के बजाय", "platform #".

    Only the same part of the sentence counts: up to the next number, comma or full stop.
    """
    text = plain(join_digits(text))
    found = list(VALUE_RE.finditer(text.upper()))  # upper() finds the A in "3a"; it changes no Indian script
    for i, match in enumerate(found):
        if match.group().replace(".", ":") != value:
            continue
        before = re.split(r"[,;|।.!?]", text[found[i - 1].end() if i else 0:match.start()])[-1]
        after = re.split(r"[,;|।.!?]", text[match.end():found[i + 1].start() if i + 1 < len(found) else None])[0]
        for word in map(plain, words):
            if word.strip("# ") in (after if word.startswith("#") else before):
                return True
    return False


def swapped(text: str, template: str, train: dict, words: dict[str, list[str]]) -> bool:
    """True if two values may have changed places, such as the new platform and the old one.

    Word order differs between languages, so the order proves nothing. The words beside each number do:
    station.json lists them per language in "number_words". When they can't settle it, the answer is True.
    """
    fields = {name: join_letters(str(value).strip(), train) for name, value in train.items() if "{" + name + "}" in template}
    fields = {name: value for name, value in fields.items() if re.fullmatch(r"\d+[A-Z]?|\d{1,2}:\d{2}", value)}

    def shape(value: str) -> str:  # a time, a train number and a platform don't look alike
        return "time" if ":" in value else "long" if len(value) > 3 else "short"

    def fits(name: str, value: str) -> bool:
        if beside(text, value, words.get(f"old_{name}", [])):  # "platform 3 नहीं" is the old platform, not the new one
            return False
        return beside(text, value, words.get(name, []))

    for (a, value_a), (b, value_b) in itertools.combinations(fields.items(), 2):
        if value_a == value_b:
            continue
        right = fits(a, value_a) + fits(b, value_b)
        wrong = fits(a, value_b) + fits(b, value_a)
        if wrong > right or (wrong == right and shape(value_a) == shape(value_b)):
            return True
    return False


def in_script_of(text: str, language: str) -> bool:
    """False for a reply left in English. A name or two in English letters is fine."""
    script = "DEVANAGARI" if language in ("hi-IN", "mr-IN") else {"pa-IN": "GURMUKHI"}.get(language, LANGUAGE_NAMES[language].upper())
    letters = [unicodedata.name(c, "") for c in text if c.isalpha()]
    return language == "en-IN" or 2 * sum(name.startswith(script) for name in letters) > len(letters)


def wrong_event(text: str, event: str, words: dict[str, list[str]]) -> str:
    """Why a line may tell passengers the wrong thing, such as "arriving" for a cancelled train, or "".

    station.json lists the words for each event per language in "event_words". A language without a list is not checked."""
    said = {name for name, some in words.items() if any(plain(word) in plain(text) for word in some)}
    if "cancelled" in said and event != "cancelled":
        return "says the train is cancelled"
    if words.get(event) and event not in said and (said or event == "cancelled"):
        return f"does not say \"{event}\""
    return ""


def problem(text: str, body: str, template: str, train: dict, words: dict[str, list[str]],
            event_words: dict[str, list[str]] | None = None) -> str:
    """Why a translation must not be announced, or ""."""
    text, body = join_letters(text, train), join_letters(body, train)
    if numbers(text) != numbers(body):
        return "numbers changed in translation"
    if swapped(text, template, train, words):
        return "can't tell which number is which"
    if any(tag not in ALLOWED_TAGS for tag in TAG_RE.findall(text)):
        return "unknown audio tag in translation"
    if why := wrong_event(text, train.get("event", ""), event_words or {}):
        return why
    openings = [word.strip("# ") for word in words.get("train_no", [])]
    if openings and template.lower().startswith(OPENING) and not plain(join_digits(text)).startswith(
            tuple(plain(f"{opening} {train['train_no']}") for opening in openings)):
        return f"does not start with \"{openings[0]}\" and the train number"
    return ""


OPENING = "train number {train_no}"  # how the English templates start, so every translation starts the same way


def without_heading(text: str) -> str:
    """Evon sometimes puts a title first, such as "रेलवे की घोषणा हिंदी में:". It would be read out, so it is removed."""
    text = text.strip().strip("*\"“”").strip()
    while heading := re.match(r"[^\d\n:]{1,80}(?::[*\s]*|\n\s*)(?=\S)", text):
        text = text[heading.end():]
    return text


def tidy(text: str, train_no: str, words: str | None) -> str:
    """Fix the two slips Evon makes most in announcements, without asking it again.

    It sometimes writes "12628", which Timbre reads as a quantity, so the spaces go back in.
    It often drops the words "train number", or uses others ("प्रशिक्षण संख्या" means the number of a training course);
    the station's own phrase goes in front.
    """
    text = re.sub(r"(?<!\d)" + r" *".join(train_no) + r"(?!\d)", " ".join(train_no), text)
    if words:  # "train number 1 2 6 2 8, ..." with the rest in Kannada
        text = re.sub(r"^train (?:number|no\.?)(?= )", lambda found: words, text, flags=re.I)
    if words:  # up to two words before the number are "train number" in some form; longer openings are left for the check
        text = re.sub(rf"^(?:[^\s\d,.:।]+ ){{0,{len(words.split())}}}(?={' '.join(train_no)}(?!\d))", lambda found: f"{words} ", text)
    return text


def body_text(template: str, train: dict) -> str:
    """Fill an English template. The train number is spaced out so it is read digit by digit."""
    fields = dict(train)
    fields["train_no"] = " ".join(str(train["train_no"]))
    return template.format(**fields)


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


def translate(llm, text: str, language: str, note: str = "") -> tuple[str, int]:
    response = llm.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        temperature=0.2,
        **thinking_off(),  # Evon thinks by default; a two-sentence rewrite does not need it
        messages=[
            {"role": "system", "content": PROMPT.format(language=LANGUAGE_NAMES[language]) + note},
            {"role": "user", "content": f"Translate into {LANGUAGE_NAMES[language]}:\n{text}"},
        ],
    )
    tokens = response.usage.total_tokens if response.usage else 0
    return response.choices[0].message.content.strip(), tokens


class PhraseCache:
    """Render each (voice, language, speed, text) once and keep the WAV. Repeats and re-runs are free."""

    def __init__(self, folder: Path, tts: TimbreClient):
        self.folder, self.tts = folder, tts
        self.index_path = folder / "index.json"
        self.index = json.loads(self.index_path.read_text(encoding="utf-8")) if self.index_path.exists() else {}
        self.billable = self.rendered = self.reused = 0

    def get(self, text: str, voice: str, language: str, speed: float | None = None) -> Path:
        key = hashlib.sha1(json.dumps([MODEL, voice, language, speed, text], ensure_ascii=False).encode()).hexdigest()[:16]
        path = self.folder / f"{key}.wav"
        if path.exists():
            self.reused += 1
            return path
        self.tts.synthesize(text, voice=voice, model=MODEL, language=language, speed=speed,
                            audio_config=AUDIO, output_file=path)
        self.billable += len(text)
        self.rendered += 1
        self.index[key] = {"voice": voice, "language": language, "speed": speed, "text": text}
        self.index_path.write_text(json.dumps(self.index, ensure_ascii=False, indent=2), encoding="utf-8")
        return path


def chime(rate: int, seconds: float = 1.8) -> bytes:
    """A soft three-note chime (16-bit mono PCM) so passengers look up before the words start."""
    frames = []
    notes = [(659.3, 0.0), (523.3, 0.45), (784.0, 0.9)]  # E5, C5, G5
    for i in range(int(rate * seconds)):
        t = i / rate
        sample = 0.0
        for freq, start in notes:
            if t >= start:
                age = t - start
                sample += math.exp(-3.5 * age) * (math.sin(2 * math.pi * freq * age) + 0.3 * math.sin(4 * math.pi * freq * age))
        frames.append(struct.pack("<h", int(max(-1.0, min(1.0, sample * 0.35)) * 32767)))
    return b"".join(frames)


def silence(rate: int, seconds: float) -> bytes:
    return b"\x00\x00" * int(rate * seconds)


def read_pcm(path: Path, rate: int) -> bytes:
    with wave.open(str(path), "rb") as w:
        if w.getframerate() != rate or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError(f"{path.name} is not {rate} Hz 16-bit mono; delete the phrase cache and re-run.")
        return w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes, rate: int) -> float:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return len(pcm) / 2 / rate


def at(clock: str, as_of: datetime) -> datetime:
    """'15:25' on the feed's date; a time far in the past is taken as tomorrow, and 23:55 read at 00:05 as last night."""
    hour, minute = map(int, clock.split(":"))
    moment = as_of.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if moment > as_of + timedelta(hours=23):  # less than an hour ago, before midnight: the train is still due
        return moment - timedelta(days=1)
    return moment + timedelta(days=1) if moment < as_of - timedelta(hours=12) else moment


def plan_times(train: dict, rule: dict, as_of: datetime, horizon: datetime) -> list[datetime]:
    """When to play one announcement, from the station's rule for its event."""
    end = min(at(train["expected"], as_of), horizon) if train.get("expected") else horizon
    times = {max(as_of, at(train["expected"], as_of) - timedelta(minutes=m)) for m in rule.get("before_expected", [])}
    if "repeat_every" in rule:
        t = as_of
        while t <= end:
            times.add(t)
            t += timedelta(minutes=rule["repeat_every"])
    plays = sorted(t for t in times if as_of <= t <= horizon)
    return plays[: rule.get("max_plays", len(plays))]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--feed", type=Path, default=HERE / "train_status.json")
    parser.add_argument("--station", type=Path, default=HERE / "station.json")
    parser.add_argument("--translations", type=Path, help="reuse saved translations, skip the LLM")
    parser.add_argument("--out", type=Path, default=HERE / "out/announcements")
    args = parser.parse_args()

    feed = json.loads(args.feed.read_text(encoding="utf-8"))
    station = json.loads(args.station.read_text(encoding="utf-8"))
    order, voices = station["order"], station["voices"]
    words = station.get("train_number_words", {})
    number_words = {language: {**station.get("number_words", {}).get(language, {}),
                               **({"train_no": [f"{words[language]} #"]} if words.get(language) else {})}
                    for language in order}  # the words that show which number is which
    as_of = datetime.fromisoformat(feed["as_of"])
    horizon = as_of + timedelta(minutes=station.get("horizon_minutes", 60))

    # 1. Build the English body for each train and check every line before any paid request.
    jobs = []
    for train in feed["trains"]:
        event = train["event"]
        if event not in station["templates"] or event not in station["schedule"]:
            raise ValueError(f"Train {train['train_no']}: no template or schedule rule for event '{event}' in station.json.")
        jobs.append((train, body_text(station["templates"][event], train)))
    for language in order:
        if language not in voices or language not in station["intro"]:
            raise ValueError(f"station.json needs a voice and an intro for {language}.")
        if language not in LANGUAGE_NAMES:
            raise ValueError(f"'{language}' in station.json is not a language this cookbook uses. "
                             f"Choose from: {', '.join(LANGUAGE_NAMES)}.")
        if voices[language] not in VOICES:  # every voice now, so a typing mistake never stops a half-paid run
            raise ValueError(f"'{voices[language]}' ({language}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
        check_tags(station["intro"][language])
    if BODY_SPEED not in SPEEDS:
        raise ValueError(f"BODY_SPEED {BODY_SPEED} is not supported. Use {', '.join(map(str, SPEEDS))}.")
    for _, body in jobs:
        check_tags(body)

    # 2. Evon writes the Hindi and regional versions; translations are cached between runs.
    cache_path = args.out / "translations.json"
    needs_llm = [lang for lang in order if lang != SOURCE_LANGUAGE]
    llm, evon_tokens, evon_calls = None, 0, 0
    if args.translations:
        translations = json.loads(args.translations.read_text(encoding="utf-8"))
    else:
        translations = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
        missing_text = any(body not in translations.get(lang, {}) for lang in needs_llm for _, body in jobs)
        if missing_text:
            TimbreClient()  # if GNANI_API_KEY is missing, say so first: every step needs it
            llm_key = llm_api_key()
            missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if llm_key else ["LLM_API_KEY"])
            if missing:
                raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --translations to reuse saved translations.")
            import logging

            from openai import OpenAI  # any OpenAI-compatible endpoint serving Evon

            logging.getLogger("httpx").setLevel(logging.WARNING)  # keep request URLs out of the output
            llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    event_words = station.get("event_words", {})
    # 3. Voice each announcement from cached phrases: chime, then each language in station order.
    rate = AUDIO["sample_rate"]
    cache = PhraseCache(args.out / "phrase_cache", TimbreClient())
    ding = chime(rate)
    rendered = []
    for train, body in jobs:
        parts, notes = [ding, silence(rate, GAP_AFTER_CHIME)], []
        template = station["templates"][train["event"]]
        for language in order:
            if language == SOURCE_LANGUAGE:
                text = body
            else:
                starts_with_number = template.lower().startswith(OPENING)

                def tidied(line: str) -> str:
                    line = without_heading(line) if starts_with_number else line
                    return tidy(line, str(train["train_no"]), words.get(language) if starts_with_number else None)

                text = translations.get(language, {}).get(body)
                text = text and tidied(text)  # one saved by an earlier run can still have a heading
                if text is None and llm is not None:
                    text, used = translate(llm, body, language)
                    evon_calls, evon_tokens = evon_calls + 1, evon_tokens + used
                    text = tidied(text)
                    if not in_script_of(text, language) or problem(text, body, template, train, number_words[language], event_words.get(language)):
                        text, used = translate(llm, body, language, " Write the whole announcement in the "  # ask once more
                                               f"{LANGUAGE_NAMES[language]} script, not in English.")
                        evon_calls, evon_tokens = evon_calls + 1, evon_tokens + used
                    text = tidied(text)
                    translations.setdefault(language, {})[body] = text
                    cache_path.parent.mkdir(parents=True, exist_ok=True)  # saved now, so a failed run never pays twice
                    cache_path.write_text(json.dumps(translations, ensure_ascii=False, indent=2), encoding="utf-8")
                if text is None:
                    notes.append(f"{language} skipped: no translation")
                    continue
                if not in_script_of(text, language):
                    notes.append(f"{language} skipped: not translated, needs review")
                    continue
                if why := problem(text, body, template, train, number_words[language], event_words.get(language)):  # never announce a doubtful line
                    notes.append(f"{language} skipped: {why}, needs review")
                    continue
            intro = cache.get(station["intro"][language], voices[language], language)
            spoken = cache.get(text, voices[language], language, speed=BODY_SPEED)
            parts += [read_pcm(intro, rate), silence(rate, 0.2), read_pcm(spoken, rate),
                      silence(rate, GAP_BETWEEN_LANGUAGES)]
        name = f"{train['train_no']}_{train['event']}.wav"
        seconds = write_wav(args.out / name, b"".join(parts[:-1]), rate)
        rendered.append({"train": train, "file": name, "seconds": round(seconds, 1), "notes": notes})
        print(f"  {train['train_no']} {train['event']:<16} {seconds:5.1f} s  {'; '.join(notes) or 'ok'}")

    # 4. Schedule: each event's rule gives play times; one PA channel, so overlaps queue by priority.
    slots = []
    for item in rendered:
        rule = station["schedule"][item["train"]["event"]]
        for t in plan_times(item["train"], rule, as_of, horizon):
            slots.append((t, rule.get("priority", 9), item))
    slots.sort(key=lambda s: (s[0], s[1]))
    schedule, free_at = [], as_of
    for wanted, _, item in slots:
        start = max(wanted, free_at)
        free_at = start + timedelta(seconds=item["seconds"] + GAP_BETWEEN_ANNOUNCEMENTS)
        schedule.append({"play_at": start.isoformat(timespec="seconds"), "train_no": item["train"]["train_no"],
                         "event": item["train"]["event"], "file": item["file"], "seconds": item["seconds"]})
    review = [{"train_no": r["train"]["train_no"], "event": r["train"]["event"], "notes": r["notes"]}
              for r in rendered if r["notes"]]
    (args.out / "schedule.json").write_text(json.dumps(
        {"station": station["name"], "as_of": feed["as_of"], "plays": schedule, "needs_review": review},
        ensure_ascii=False, indent=2), encoding="utf-8")
    for slot in schedule:
        print(f"  {slot['play_at'][11:19]}  {slot['file']}")

    print(f"Saved {len(rendered)} announcements and a {len(schedule)}-play schedule to {args.out}. "
          f"Phrases: {cache.rendered} rendered, {cache.reused} from cache. "
          f"Evon: {evon_calls} calls, {evon_tokens} tokens. Billable characters: {cache.billable}")


if __name__ == "__main__":
    run(main)
