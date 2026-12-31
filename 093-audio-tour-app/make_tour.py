"""Make an audio tour app: a phone web page with numbered stops, voiced once with Timbre 3 in one or more languages.

Voice the tour and make the page:
    python3 make_tour.py make --tour tour.json --out out/tour
Look at it on this computer (add --phone to open it on a phone on the same Wi-Fi):
    python3 make_tour.py serve
After you put it online, make a printable QR code sign for every stop:
    python3 make_tour.py signs --url https://example.com/tour/
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import html
import http.server
import io
import json
import os
import re
import socket
import sys
import wave
from array import array
from pathlib import Path
from urllib.parse import urlsplit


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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech; Timbre's WAV is only kept on this computer
SPEED = None  # the normal pace; 0.8 is slower and 1.2 is faster (Timbre 3 has no speeds in between)
MP3_KBPS = 64  # about half a megabyte a minute, which suits a visitor on mobile data
MAX_CHARS = 800  # a longer stop is sent in parts, cut at sentence ends (Timbre takes up to 2,048 characters)
MAX_STOP = 6000  # characters, about seven minutes of standing in front of one thing
GAP = 0.4  # seconds of silence between two parts of a long stop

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
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")
SENTENCE_END = re.compile(r"(?<=[.!?।॥])\s+|\n+")
AUDIO_FILE = re.compile(r"^\d+_[a-z]{2}-[A-Z]{2}_[0-9a-f]{12}\.mp3$")  # the names this program gives its MP3 files


# ---------------------------------------------------------------------------
# Reading tour.json: check everything before the first request
# ---------------------------------------------------------------------------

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
                         "Write tags like <pauses>, and write 'less than' or 'more than' in words.")


def plain(text: str) -> str:
    """The words a visitor reads: no audio tags, no double spaces. Line breaks stay."""
    return "\n".join(" ".join(line.split()) for line in TAG_RE.sub(" ", text).splitlines() if line.strip())


def no_repeats(pairs: list[tuple]) -> dict:
    """Python keeps only the last of two equal names, so a copied block that was not renamed would vanish silently."""
    names = [name for name, _ in pairs]
    again = next((name for name in names if names.count(name) > 1), None)
    if again is not None:
        raise ValueError(f'"{again}" is there twice in the block that starts with "{pairs[0][0]}": {str(pairs[0][1])[:40]}. Rename or delete one.')
    return dict(pairs)


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=no_repeats)
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not plain UTF-8 text. Save it again as UTF-8.") from None
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name}, line {err.lineno}: {err.msg}. Look for a comma, quote or bracket that is missing or "
                         "extra there or on the line above, or a line break inside a text.") from None


def load_tour(path: Path) -> dict:
    tour = read_json(path)
    if not isinstance(tour, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}, like the sample.")
    languages = tour["languages"]
    if not isinstance(languages, list) or not languages or len(set(map(str, languages))) != len(languages):
        raise ValueError(f'"languages" in {path.name} must be a list with each language once, like ["hi-IN", "en-IN"].')
    for name in ("title", "voices", "about"):
        if not isinstance(tour[name] if name != "about" else tour.get(name, {}), dict):
            raise ValueError(f'"{name}" in {path.name} must have one line per language, like "hi-IN": "...".')
    for lang in languages:
        if not isinstance(lang, str) or not LANGUAGE_RE.match(lang):
            raise ValueError(f'{lang!r} in "languages" is not a language code. Write it like "hi-IN" or "en-IN".')
        if lang not in tour["voices"]:
            raise ValueError(f'"voices" in {path.name} has no voice for {lang}. Add a line like "{lang}": "Kalpana".')
        if tour["voices"][lang] not in VOICES:
            raise ValueError(f"'{tour['voices'][lang]}' (voices, {lang}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
        if not isinstance(tour["title"].get(lang), str) or not tour["title"][lang].strip():
            raise ValueError(f'"title" in {path.name} has no title in {lang}.')
    if not isinstance(tour["stops"], list) or not tour["stops"]:
        raise ValueError(f"{path.name} has no stops. Add at least one.")
    seen = set()
    for stop in tour["stops"]:
        check_stop(stop, languages, seen)
    return tour


def check_stop(stop: dict, languages: list[str], seen: set[int]) -> None:
    if not isinstance(stop, dict):
        raise ValueError(f"A stop is written as {str(stop)[:40]!r}. Put each stop in {{ }}, like the sample.")
    number = stop["number"]
    if isinstance(number, bool) or not isinstance(number, int) or number < 1:
        raise ValueError(f"A stop has the number {number!r}. Use a whole number from 1 up, without quotes.")
    if number in seen:
        raise ValueError(f"Two stops have the number {number}. Give every stop its own number.")
    seen.add(number)
    unknown = [key for key in stop if key != "number" and key not in languages]
    if unknown:
        raise ValueError(f"Stop {number} has {unknown[0]!r}, which is not in \"languages\" ({', '.join(languages)}). "
                         "Fix the spelling or add the language.")
    if not any(lang in stop for lang in languages):
        raise ValueError(f"Stop {number} has no text in any language.")
    for lang in (x for x in languages if x in stop):
        words = stop[lang]
        for field in ("title", "text"):
            value = words.get(field) if isinstance(words, dict) else None
            if not isinstance(value, str) or not re.search(r"\w", plain(value)):
                raise ValueError(f'Stop {number} ({lang}) has no "{field}". To leave a language out, delete its whole block.')
        check_tags(words["text"])
        if len(words["text"]) > MAX_STOP:
            raise ValueError(f"Stop {number} ({lang}) has {len(words['text'])} characters. The most is {MAX_STOP}, about "
                             "seven minutes. Split it into two stops.")


def split_text(text: str, limit: int = MAX_CHARS) -> list[str]:
    """A long stop in parts of up to `limit` characters, cut at sentence ends. A giant sentence is cut at a space."""
    parts = [""]
    for sentence in (s.strip() for s in SENTENCE_END.split(text)):
        while len(sentence) > limit:
            cut = max(sentence.rfind(", ", 0, limit) + 1, 0) or sentence.rfind(" ", 0, limit)
            cut = cut if cut > 0 else limit
            opened = sentence.rfind("<", 0, cut)
            if opened > sentence.rfind(">", 0, cut):  # never cut <clears throat> in half
                cut = opened or limit
            parts, sentence = [*parts, sentence[:cut].strip(), ""], sentence[cut:].strip()
        if len(parts[-1]) + 1 + len(sentence) > limit:
            parts.append("")
        parts[-1] = f"{parts[-1]} {sentence}".strip()
    # A part with only a tag or a full stop in it has nothing to say, and Timbre would send back empty audio.
    return [p for p in parts if re.search(r"\w", plain(p))]


def stops_mark(tour: dict) -> str:
    """Fingerprint of what is printed on the signs: numbers and titles."""
    shown = [[tour["title"]], *[[s["number"], {x: s[x]["title"] for x in tour["languages"] if x in s}]
                                for s in sorted(tour["stops"], key=lambda s: s["number"])]]
    return hashlib.sha256(json.dumps(shown, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


# ---------------------------------------------------------------------------
# make: one Timbre request per part, then one MP3 per stop and language
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> array | None:
    """The samples of a saved clip, or None if it is missing or damaged, so it is voiced again."""
    try:
        with wave.open(io.BytesIO(path.read_bytes())) as w:
            if (w.getsampwidth(), w.getnchannels(), w.getframerate()) != (2, 1, AUDIO["sample_rate"]):
                return None
            samples = array("h", w.readframes(w.getnframes()))
    except (OSError, EOFError, wave.Error, ValueError):
        return None
    return samples or None


class ClipStore:
    """Every voiced part, saved in clips/ under a name made from its text, voice, language and audio settings.

    A name made from the content means that moving or adding a stop never sends the others again.
    """

    def __init__(self, folder: Path, client: TimbreClient):
        self.folder, self.client, self.sent = folder, client, 0
        self.test = bool(os.getenv("TIMBRE_DRY_RUN"))
        self.used_beep = False
        self.beeps: set[str] = set()  # made in this run

    def get(self, text: str, voice: str, language: str) -> array:
        entry = {"text": text, "voice": voice, "language": language, "model": MODEL, "audio": AUDIO}
        if SPEED is not None:  # everything that changes the sound must be in the name, or an old clip is used again
            entry["speed"] = SPEED
        key = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()[:16]
        real, beep = self.folder / f"{key}.wav", self.folder / f"{key}_test.wav"
        samples = read_wav(real)
        if samples is None and self.test:  # dry_run.py saves beeps under their own name, so a real run never uses one
            self.used_beep = True
            if key in self.beeps:  # beeps of an earlier test are made again, so the count is what a real run would send
                samples = read_wav(beep)
            self.beeps.add(key)
        if samples is None:
            path = beep if self.test else real
            self.client.synthesize(text, voice=voice, language=language, speed=SPEED, audio_config=AUDIO,
                                   output_file=path)
            self.sent += len(text)
            samples = read_wav(path)
            if samples is None:
                path.unlink(missing_ok=True)
                raise ValueError("Timbre sent audio in an unexpected format. Expected 16-bit mono WAV. Run it again.")
        return samples


def to_mp3(samples: array) -> bytes:
    import lameenc

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(MP3_KBPS)
    encoder.set_in_sample_rate(AUDIO["sample_rate"])
    encoder.set_channels(1)
    encoder.set_quality(2)
    encoder.silence()
    return bytes(encoder.encode(samples.tobytes()) + encoder.flush())


def cmd_make(args) -> None:
    tour = load_tour(args.tour)
    template = (HERE / "tour_template.html").read_text(encoding="utf-8")
    store = ClipStore(args.out / "clips", TimbreClient())
    rate, site = AUDIO["sample_rate"], args.out / "site"
    pages, files, total = [], {}, 0.0
    for stop in tour["stops"]:
        page = {"number": stop["number"]}
        for lang in (x for x in tour["languages"] if x in stop):
            before, joined = store.sent, array("h")
            for part in split_text(stop[lang]["text"]):
                if joined:
                    joined.extend(array("h", bytes(2 * int(GAP * rate))))
                joined.extend(store.get(part, tour["voices"][lang], lang))
            mp3, seconds = to_mp3(joined), len(joined) / rate
            name = f"{stop['number']}_{lang}_{hashlib.sha256(mp3).hexdigest()[:12]}.mp3"
            files[name] = mp3
            page[lang] = {"title": plain(stop[lang]["title"]), "text": plain(stop[lang]["text"]),
                          "audio": f"audio/{name}", "seconds": round(seconds, 1), "bytes": len(mp3)}
            total += seconds
            state = "voiced now" if store.sent > before else "already saved"
            print(f"  {stop['number']:>3}  {lang}  {seconds:>6.1f}s  {state:<13}  {page[lang]['title']}")
        pages.append(page)

    # The site is written only after every stop is voiced, so a run that stops halfway leaves the old tour working.
    data = {"title": tour["title"], "about": tour.get("about", {}), "languages": tour["languages"], "stops": pages,
            "test": store.used_beep}
    data["version"] = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:12]
    write_site(site, template, data, files)
    drop_old_signs(args.out / "signs.html", tour)
    size = sum(map(len, files.values())) / 1e6
    print(f"Saved a tour of {len(pages)} stop(s) in {len(tour['languages'])} language(s) to {shown(site)} "
          f"({total:.0f} s of audio, {size:.1f} MB). Characters: {store.sent}")


def write_site(site: Path, template: str, data: dict, files: dict[str, bytes]) -> None:
    (site / "audio").mkdir(parents=True, exist_ok=True)
    for name, mp3 in files.items():
        (site / "audio" / name).write_bytes(mp3)
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")  # no text can close the script tag early
    title = html.escape(str(data["title"][data["languages"][0]]))
    page = template.replace(">Audio tour<", f">{title}<", 1).replace("/*TOUR_DATA*/null", text)
    (site / "index.html").write_text(page, encoding="utf-8", newline="\n")
    (site / "sw.js").write_bytes((HERE / "sw.js").read_bytes())
    for old in (site / "audio").iterdir():  # sound of stops that were changed or removed
        if AUDIO_FILE.match(old.name) and old.name not in files:
            old.unlink()


def shown(path: Path) -> str:
    """A short path when it is under the current folder."""
    try:
        short = os.path.relpath(path)
    except ValueError:  # on another drive (Windows)
        return str(path)
    return str(path) if short.startswith("..") else short


# ---------------------------------------------------------------------------
# signs: a printable page with one QR code per stop
# ---------------------------------------------------------------------------

def drop_old_signs(path: Path, tour: dict) -> None:
    if path.exists() and f"<!-- stops:{stops_mark(tour)} -->" not in path.read_text(encoding="utf-8"):
        path.unlink()
        print("Note: a stop's number or title changed, so the old signs.html was removed. Run signs again.")


def clean_url(url: str) -> str:
    """The address of the tour page, ending in /, so that #3 can be added for stop 3."""
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https") or not parts.netloc or " " in url.strip():
        raise ValueError(f"'{url}' is not a web address. Copy the whole address of your tour, starting with https://.")
    host, path = (parts.hostname or "").lower(), re.sub(r"index\.html$", "", parts.path)
    # A sign with a wrong address is only noticed after printing, so stop at the addresses that can't be the tour.
    if host in ("github.com", "www.github.com"):
        raise ValueError("That is the page of your files on GitHub. Use the address of the tour, which looks like "
                         "https://your-name.github.io/my-tour/ (on GitHub, see Settings > Pages).")
    if host in ("localhost", "127.0.0.1"):
        raise ValueError("Only this computer can open that address. Put the tour online first, then use its web address.")
    if parts.query or re.search(r"\.(html?|php)$", path, re.IGNORECASE):
        raise ValueError(f"'{url}' is not the address of the tour's folder. Use the address that ends in / and has no ? in it.")
    return f"{parts.scheme}://{parts.netloc}{path if path.endswith('/') else path + '/'}"


def cmd_signs(args) -> None:
    import qrcode
    from qrcode.image.svg import SvgPathImage

    tour, url = load_tour(args.tour), clean_url(args.url)
    if url.startswith("http://"):
        print("Note: this address starts with http://, so phones can't save the tour for offline use. "
              "Use an https:// address for real visitors.")
    signs = []
    for stop in tour["stops"]:
        link = f"{url}#{stop['number']}"
        qr = qrcode.make(link, image_factory=SvgPathImage, error_correction=qrcode.constants.ERROR_CORRECT_M, border=4)
        titles = "".join(f'<p class="title" lang="{x}">{html.escape(plain(stop[x]["title"]))}</p>'
                         for x in tour["languages"] if x in stop)
        signs.append(f'<section class="sign"><p class="number">{stop["number"]}</p>{titles}'
                     f'{qr.to_string(encoding="unicode")}<p class="link">{html.escape(link)}</p></section>')
        print(f"  {stop['number']:>3}  {link}")
    page = (HERE / "signs_template.html").read_text(encoding="utf-8")
    page = page.replace("<!-- SIGNS -->", f"<!-- stops:{stops_mark(tour)} -->\n" + "\n".join(signs))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "signs.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"Saved {len(signs)} sign(s) to {shown(args.out / 'signs.html')}. Open it in a browser and print it.")


# ---------------------------------------------------------------------------
# serve: look at the tour before it is online
# ---------------------------------------------------------------------------

class SiteHandler(http.server.SimpleHTTPRequestHandler):
    """Sends the files of the site folder. iPhones ask for sound in pieces ("Range"), which Python's own handler ignores."""

    # Written out because Windows can have other types in its registry, and a browser refuses sw.js as plain text.
    extensions_map = {".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mp3": "audio/mpeg",
                      "": "application/octet-stream"}

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()

    def log_message(self, *_) -> None:
        pass

    def list_directory(self, path):
        self.send_error(404)

    def do_GET(self) -> None:
        wanted = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        path = Path(self.translate_path(self.path))
        if not wanted or not any(wanted.groups()) or not path.is_file():
            return super().do_GET()
        data = path.read_bytes()
        first, last = wanted.groups()
        start = int(first) if first else max(0, len(data) - int(last))
        end = min(int(last), len(data) - 1) if first and last else len(data) - 1
        if start > end:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{len(data)}")
            self.send_header("Content-Length", "0")
            return self.end_headers()
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {start}-{end}/{len(data)}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        self.wfile.write(data[start:end + 1])


class SiteServer(http.server.ThreadingHTTPServer):
    # On Windows, reusing an address lets two programs share one port without an error, and one of them gets no visitors.
    allow_reuse_address = os.name != "nt"

    def handle_error(self, request, client_address) -> None:  # a phone that stops loading a clip is not a problem
        if not isinstance(sys.exc_info()[1], ConnectionError):
            super().handle_error(request, client_address)


def wifi_address() -> str:
    """This computer's address on the Wi-Fi. Nothing is sent: connecting a UDP socket only picks the network card."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))
            return s.getsockname()[0]
        except OSError:
            raise ValueError("This computer is not on a network, so a phone can't reach it. Join the Wi-Fi first.") from None


def cmd_serve(args) -> None:
    site = args.out / "site"
    if not (site / "index.html").is_file():
        raise ValueError(f"There is no tour in {shown(args.out)} yet. Run make first.")
    if not 1 <= args.port <= 65535:
        raise ValueError(f"--port {args.port} is not possible. Use a number from 1024 to 65535.")
    address = f"http://{wifi_address()}:{args.port}" if args.phone else ""
    handler = functools.partial(SiteHandler, directory=str(site))
    try:
        server = SiteServer(("0.0.0.0" if args.phone else "127.0.0.1", args.port), handler)
    except OSError:
        raise ValueError(f"Port {args.port} is in use by another program, or by this one in another window. "
                         f"Close that, or add --port {args.port + 1}.") from None
    print(f"On this computer: http://localhost:{args.port}", flush=True)
    if address:
        print(f"On a phone on the same Wi-Fi: {address}", flush=True)
    print("Press Ctrl + C to stop.", flush=True)
    with server:
        server.serve_forever()


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi into a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("make", help="voice the tour with Timbre 3 and make the web page")
    make.add_argument("--tour", type=Path, default=HERE / "tour.json", help="the file with your stops")
    make.add_argument("--out", type=Path, default=HERE / "out/tour")
    serve = sub.add_parser("serve", help="open the finished tour on this computer or on a phone on the same Wi-Fi")
    serve.add_argument("--out", type=Path, default=HERE / "out/tour")
    serve.add_argument("--phone", action="store_true", help="let phones on the same Wi-Fi open it")
    serve.add_argument("--port", type=int, default=8093)
    signs = sub.add_parser("signs", help="make a printable QR code sign for every stop")
    signs.add_argument("--url", required=True, help="the address where you put the tour online")
    signs.add_argument("--tour", type=Path, default=HERE / "tour.json")
    signs.add_argument("--out", type=Path, default=HERE / "out/tour")
    args = parser.parse_args()
    {"make": cmd_make, "serve": cmd_serve, "signs": cmd_signs}[args.command](args)


if __name__ == "__main__":
    run(main)
