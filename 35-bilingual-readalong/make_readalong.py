"""Voice a children's storybook page by page in two languages with Timbre 3, plus highlight timings for a read-along app.

Run it on the sample story:
    python3 make_readalong.py --story story.json --out out/book
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech, and small enough for a phone app to ship a whole book
LEAD, GAP, TAIL = 0.4, 0.5, 0.8  # seconds of silence before the first sentence, between sentences, after the last
EDGE = 0.04  # seconds kept on each side of a sentence's speech, so no sound is clipped
MAX_SENTENCE = 400  # characters; a children's book sentence is far shorter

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

# How long a tag takes, in the same units as a word's letters (see word_times). Sounds and pauses take
# time but have no word to highlight; voice and pace tags change how the next words sound, not how long.
TAG_WEIGHT = {"giggle": 6, "laugh": 8, "sigh": 6, "exhales": 6, "sniffles": 6, "yawns": 8, "coughs": 6, "clears throat": 8,
              "pauses": 6, "whispers": 0, "shouting": 0, "excited": 0, "slow": 0}
WORD_EXTRA = 2  # every word costs a little time on top of its letters (the start and end of the word)
COMMA_PAUSE = 4  # a comma, semicolon or colon after a word is a short breath
MIN_PAUSE = 0.1  # seconds of silence inside a sentence that count as a real pause
MAX_SHIFT = 0.6  # seconds a comma or tag may move to sit on the real pause nearest to it
PUNCT = ".,!?;:।॥\"'“”‘’()[]-–—…"
SENTENCE_END = re.compile(r"(?<=[.!?।॥])\s+")
TOKEN_RE = re.compile(r"<[^<>\n]+>|[^\s<>]+")
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")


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


# ---------------------------------------------------------------------------
# Reading the story: pages, sentences and words
# ---------------------------------------------------------------------------

def sentences_of(text: str) -> list[str]:
    return [s.strip() for s in SENTENCE_END.split(text.strip()) if s.strip()]


def display_words(sentence: str) -> list[str]:
    """The words a child sees on the page: everything except the audio tags."""
    return [t for t in TOKEN_RE.findall(sentence) if not t.startswith("<")]


def load_story(path: Path, only_languages: list[str] | None, only_pages: list[str] | None) -> dict:
    """Read story.json and check everything before the first paid request."""
    story = json.loads(path.read_text(encoding="utf-8"))
    languages = story["languages"]
    if not isinstance(languages, list) or not languages:
        raise ValueError(f'"languages" in {path.name} must be a list, like ["hi-IN", "en-IN"].')
    if len(set(languages)) != len(languages):
        raise ValueError(f'"languages" in {path.name} lists the same language twice.')
    for lang in languages:
        if not isinstance(lang, str) or not LANGUAGE_RE.match(lang):
            raise ValueError(f'{lang!r} in "languages" is not a language code. Write it like "hi-IN" or "en-IN".')
        if lang not in story["voices"]:
            raise ValueError(f'"voices" in {path.name} has no voice for {lang}. Add a line like "{lang}": "Shivani".')
        check_voice(story["voices"][lang], f"voices, {lang}")
        if lang not in story["title"]:
            raise ValueError(f'"title" in {path.name} has no title in {lang}.')
    speed = story.get("speed")
    if speed is not None and (isinstance(speed, bool) or not isinstance(speed, (int, float))
                              or speed not in SPEEDS):
        raise ValueError(f'"speed" in {path.name} must be 0.8, 1.0 or 1.2, without quotes, '
                         "or left out for normal speed.")

    pages = story["pages"]
    if not pages:
        raise ValueError(f"{path.name} has no pages.")
    ids = [p["id"] for p in pages]
    for page_id in ids:
        if ids.count(page_id) > 1:
            raise ValueError(f"Two pages have the id {page_id!r}. Give every page a different id.")
    for page in pages:
        for lang in languages:
            text = page.get(lang)
            if not isinstance(text, str) or not text.strip():
                raise ValueError(f"Page {page['id']} has no {lang} text. Every page needs text in every language "
                                 f"listed in \"languages\".")
            check_tags(text)
            for sentence in sentences_of(text):
                if not display_words(sentence):
                    raise ValueError(f"Page {page['id']} ({lang}) has a sentence with only a tag in it: "
                                     f"{sentence!r}. Put each tag just before the words it belongs to.")
                if len(sentence) > MAX_SENTENCE:
                    raise ValueError(f"Page {page['id']} ({lang}) has a sentence of {len(sentence)} characters. "
                                     f"Split it into shorter sentences (up to {MAX_SENTENCE}).")

    for name, chosen, allowed in (("--languages", only_languages, languages), ("--pages", only_pages, ids)):
        unknown = [x for x in chosen or [] if x not in allowed]
        if unknown:
            raise ValueError(f"{name} {', '.join(unknown)} is not in {path.name}. Choose from: {', '.join(allowed)}.")
    story["render_languages"] = [lang for lang in languages if not only_languages or lang in only_languages]
    story["render_pages"] = [p for p in pages if not only_pages or p["id"] in only_pages]
    return story


# ---------------------------------------------------------------------------
# Audio: measure where the speech is, then join sentences into one page
# ---------------------------------------------------------------------------

def read_samples(data: bytes) -> tuple[array, int]:
    with wave.open(io.BytesIO(data)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError("Timbre sent audio in an unexpected format. Expected 16-bit mono WAV.")
        rate, frames = w.getframerate(), w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames[:len(frames) - len(frames) % 2])
    return samples, rate


def quiet_windows(samples: array, rate: int) -> list[bool]:
    """One True or False per 10 ms: is it quiet? "Quiet" is relative to the clip's own loudest moment."""
    win = max(1, rate // 100)
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples), win)]
    floor = max(energy, default=0) * 0.004  # about 24 dB below the peak, so soft breath counts as quiet
    return [e <= floor for e in energy]


def speech_bounds(samples: array, rate: int) -> tuple[int, int]:
    """First and last sample of speech, with EDGE seconds of quiet kept on each side."""
    loud = [k for k, q in enumerate(quiet_windows(samples, rate)) if not q]
    if not loud:
        return 0, len(samples)
    win, keep = max(1, rate // 100), int(EDGE * rate)
    return max(0, loud[0] * win - keep), min(len(samples), (loud[-1] + 1) * win + keep)


def pauses_in(samples: array, rate: int) -> list[tuple[float, float]]:
    """Silences of MIN_PAUSE or more inside a sentence, in seconds from its start."""
    quiet, found, run = quiet_windows(samples, rate), [], 0
    for k, q in enumerate(quiet + [False]):
        if q:
            run += 1
            continue
        if run >= MIN_PAUSE * 100 and k - run > 0 and k < len(quiet):  # not the quiet at either edge
            found.append(((k - run) / 100, k / 100))
        run = 0
    return found


def word_times(sentence: str, start: float, end: float, pauses: list[tuple[float, float]]) -> list[dict]:
    """Share the sentence's measured time between its words.

    Timbre returns audio without word timings, so this is an estimate. First, by length: longer
    words get more time, a comma adds a short pause, and a sound tag such as <giggle> takes time
    with no word to highlight. Then each comma or tag is moved onto the real silence nearest to it
    (from pauses_in), and the words are shared out again between those fixed points.
    """
    pieces: list[tuple[str | None, float]] = []  # (word, weight); None is time with no word
    for token in TOKEN_RE.findall(sentence):
        if token.startswith("<"):
            pieces.append((None, TAG_WEIGHT.get(token.strip("<>"), 0)))
            continue
        pieces.append((token, len(token.strip(PUNCT)) + WORD_EXTRA))
        if token.rstrip("\"'”’)").endswith((",", ";", ":")):
            pieces.append((None, COMMA_PAUSE))

    total, cursor, guess = sum(w for _, w in pieces) or 1, start, []
    for _, weight in pieces:
        guess.append((cursor + (end - start) * weight / total / 2))  # the middle of each piece
        cursor += (end - start) * weight / total

    anchors, used = {}, -1  # piece number -> the real silence it sits on, kept in order
    for i, (word, weight) in enumerate(pieces):
        if word is not None or not weight:
            continue
        # The longest silence nearby wins: a "k" or "p" also makes a short gap, but a comma's pause is longer.
        near = [(-round(b - a, 2), abs((a + b) / 2 - guess[i]), j) for j, (a, b) in enumerate(pauses)
                if j > used and abs((a + b) / 2 - guess[i]) <= MAX_SHIFT]
        if near:
            used = min(near)[2]
            anchors[i] = pauses[used]

    words, seg_start, first = [], start, 0
    for stop in [*sorted(anchors), len(pieces)]:
        seg_end = anchors[stop][0] if stop in anchors else end
        chunk = pieces[first:stop]
        cursor, weights = seg_start, sum(w for _, w in chunk) or 1
        for word, weight in chunk:
            length = (seg_end - seg_start) * weight / weights
            if word is not None:
                words.append({"text": word, "start": round(cursor, 2), "end": round(cursor + length, 2)})
            cursor += length
        if stop in anchors:
            seg_start = anchors[stop][1]
        first = stop + 1
    return words


def silence(seconds: float, rate: int) -> array:
    return array("h", bytes(2 * int(seconds * rate)))


def write_wav(path: Path, samples: array, rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


# ---------------------------------------------------------------------------
# Timbre: one request per sentence, so every sentence's start and end is measured
# ---------------------------------------------------------------------------

def voice_sentence(client: TimbreClient, manifest: dict, path: Path, text: str, voice: str,
                   language: str, speed: float | None) -> int:
    """Voice one sentence into one clip. Returns billable characters: 0 if this text was already voiced."""
    entry = {"text": text, "voice": voice, "language": language, "speed": speed}
    key = f"{path.parent.name}/{path.name}"
    old = manifest.get(key, {})
    if {k: old.get(k) for k in entry} == entry and path.exists():
        return 0
    for name, other in manifest.items():  # the same sentence on another page: reuse it, don't pay again
        if name != key and {k: other.get(k) for k in entry} == entry and (path.parent.parent / name).exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((path.parent.parent / name).read_bytes())
            manifest[key] = entry
            return 0
    client.synthesize(text, voice=voice, model=MODEL, language=language, speed=speed,
                      audio_config=AUDIO, output_file=path)
    manifest[key] = entry
    return len(text)


def make_page(page: dict, number: int, language: str, story: dict, client: TimbreClient, manifest: dict,
              out: Path) -> tuple[dict, int]:
    """Voice a page's sentences, join them into one WAV, and work out the highlight timings."""
    billable, joined, rate, sentences = 0, array("h"), None, []
    for n, sentence in enumerate(sentences_of(page[language]), start=1):
        path = out / "sentences" / language / f"{page['id']}_{n}.wav"
        billable += voice_sentence(client, manifest, path, sentence, story["voices"][language], language,
                                   story.get("speed"))
        samples, clip_rate = read_samples(path.read_bytes())
        if rate is None:
            rate = clip_rate
            joined += silence(LEAD, rate)
        elif clip_rate != rate:
            raise ValueError(f"{path.name} is {clip_rate} Hz but the page is {rate} Hz. Delete {out / 'sentences'} "
                             "and run again.")
        else:
            joined += silence(GAP, rate)
        first, last = speech_bounds(samples, rate)
        start = len(joined) / rate
        joined += samples[first:last]
        end = len(joined) / rate
        # The highlight follows the speech, not the EDGE of quiet kept around it.
        spoken_start, spoken_end = min(start + EDGE, end), max(start, end - EDGE)
        pauses = [(start + a, start + b) for a, b in pauses_in(samples[first:last], rate)]
        sentences.append({"text": TAG_RE.sub("", sentence).strip().replace("  ", " "),
                          "start": round(spoken_start, 2), "end": round(spoken_end, 2),
                          "words": word_times(sentence, spoken_start, spoken_end, pauses)})
    joined += silence(TAIL, rate)
    audio = f"{language}/page_{number:02d}.wav"
    write_wav(out / audio, joined, rate)
    result = {"audio": audio, "seconds": round(len(joined) / rate, 2),
              "text": " ".join(s["text"] for s in sentences), "sentences": sentences}
    return result, billable


def write_page_html(path: Path, template: Path, book: dict) -> None:
    """The preview page: the data goes into the template's script, so it opens straight from the folder."""
    data = json.dumps(book, ensure_ascii=False).replace("</", "<\\/")  # never close the script tag early
    html = template.read_text(encoding="utf-8")
    if "/*READALONG_DATA*/null" not in html:
        raise ValueError(f"{template.name} has no /*READALONG_DATA*/null line, so the story can't be put in it.")
    path.write_text(html.replace("/*READALONG_DATA*/null", data), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--story", type=Path, default=HERE / "story.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/book")
    parser.add_argument("--languages", help="only these languages, comma-separated, like hi-IN (default: all)")
    parser.add_argument("--pages", help="only these page ids, comma-separated, like p1,p2 (default: all)")
    parser.add_argument("--template", type=Path, default=HERE / "readalong_template.html")
    args = parser.parse_args()

    split = lambda value: [x.strip() for x in value.split(",") if x.strip()] if value else None  # noqa: E731
    story = load_story(args.story, split(args.languages), split(args.pages))
    if not args.template.exists():
        raise FileNotFoundError(2, "No such file", str(args.template))

    client = TimbreClient()
    out = args.out
    manifest_path = out / "sentences" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    languages = story["render_languages"]
    book = {"title": {lang: story["title"][lang] for lang in languages},
            "languages": languages,
            "labels": {lang: story.get("labels", {}).get(lang, lang) for lang in languages},
            "voices": {lang: story["voices"][lang] for lang in languages},
            "speed": story.get("speed"),
            "note": "Times are seconds from the start of each page's audio. Sentence times are measured "
                    "from the audio; word times are estimated inside each sentence.",
            "pages": []}
    billable, total = 0, 0.0
    try:
        for page in story["render_pages"]:
            number = story["pages"].index(page) + 1
            entry = {"id": page["id"], "page": number}
            for lang in languages:
                result, chars = make_page(page, number, lang, story, client, manifest, out)
                entry[lang] = result
                billable += chars
                total += result["seconds"]
                n_words = sum(len(s["words"]) for s in result["sentences"])
                print(f"  {page['id']:<4} {lang:<6} {len(result['sentences'])} sentence(s) {n_words:>3} words "
                      f"{result['seconds']:>5.1f}s  {result['text'][:44]}")
            book["pages"].append(entry)
    finally:  # keep what was voiced, so a re-run after an error doesn't pay again
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    (out / "timings.json").write_text(json.dumps(book, ensure_ascii=False, indent=2), encoding="utf-8")
    write_page_html(out / "readalong.html", args.template, book)
    try:
        shown = os.path.relpath(out)  # short and readable when the folder is under this one
    except ValueError:  # on another drive (Windows)
        shown = str(out)
    if shown.startswith(".."):
        shown = str(out)
    print(f"Saved {len(book['pages'])} page(s) in {len(languages)} language(s), timings.json and readalong.html "
          f"to {shown} ({total:.0f} s of audio). Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
