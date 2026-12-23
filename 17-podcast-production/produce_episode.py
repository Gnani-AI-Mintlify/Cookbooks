"""Turn a scripted two-host podcast into a publishable episode: MP3 at -16 LUFS with ID3 chapters, show notes and an RSS item.

Usage:
    python3 produce_episode.py --script episode_07.txt --show show.json --out out/episode_07
Add --notes notes.json to reuse saved show notes and skip the LLM.
"""

from __future__ import annotations

import argparse
import array
import hashlib
import io
import json
import math
import os
import re
import wave
from datetime import datetime, timezone
from email.utils import format_datetime
from itertools import accumulate
from pathlib import Path
from xml.sax.saxutils import escape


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

RATE = 44100  # the usual podcast sample rate
AUDIO = AudioConfig(sample_rate=RATE)
TARGET_LUFS = -16.0  # what Apple Podcasts asks for; Spotify and YouTube turn louder files down anyway
PEAK_CEILING_DB = -1.0  # keep peaks below -1 dBFS so the MP3 encoder doesn't clip them
MP3_KBPS = 96  # plenty for mono speech
# Gaps are added locally as silence, which costs nothing. A <pauses> tag would be billed.
GAP_MS = {"line": 400, "chapter": 900, "chime": 350}
LANGUAGE_NAMES = {"hi-IN": "Hindi", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada", "ml-IN": "Malayalam",
                  "bn-IN": "Bengali", "mr-IN": "Marathi", "gu-IN": "Gujarati", "pa-IN": "Punjabi", "en-IN": "English"}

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


# ---------- reading the script ----------

LINE_RE = re.compile(r"^([A-Z][A-Z0-9_]*):\s*(.+)$")


def parse_script(path: Path) -> tuple[dict, list[dict]]:
    """Read TITLE:, EPISODE:, CHAPTER: markers and HOST: lines."""
    meta, items = {"title": path.stem, "episode": None}, []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = LINE_RE.match(line)
        if not match:
            raise ValueError(f"Cannot read line (host names must be in CAPITALS, like MEERA:): {line[:60]!r}")
        head, rest = match.group(1), match.group(2).strip()
        if head == "TITLE":
            meta["title"] = rest
        elif head == "EPISODE":
            meta["episode"] = int(rest)
        elif head == "CHAPTER":
            items.append({"kind": "chapter", "title": rest})
        else:
            items.append({"kind": "line", "speaker": head, "text": rest})
    return meta, items


# ---------- show notes with Evon ----------

NOTES_PROMPT = (
    "You write show notes for a podcast in {language}. Read the episode script and reply with JSON only, "
    'no code fence, in this shape: {{"summary": "<one short sentence, at most 15 words>", '
    '"description": "<two or three sentences for the episode page and the RSS feed>"}}. '
    "Write in {language}. Use only facts that are in the script."
)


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


def write_notes(llm, meta: dict, items: list[dict], language: str, usage: dict) -> dict:
    """Ask Evon for a one-line summary and a short description. Retries once if the reply isn't JSON."""
    script = "\n".join(
        f"[{item['title']}]" if item["kind"] == "chapter" else f"{item['speaker']}: {TAG_RE.sub('', item['text']).strip()}"
        for item in items
    )
    for _ in range(2):
        response = llm.chat.completions.create(
            model=os.environ["LLM_MODEL"],
            temperature=0.3,
            **thinking_off(),  # Evon thinks by default; a short summary does not need it
            messages=[
                {"role": "system", "content": NOTES_PROMPT.format(language=LANGUAGE_NAMES.get(language, language))},
                {"role": "user", "content": f"Episode: {meta['title']}\n\n{script}"},
            ],
        )
        if response.usage:
            usage["calls"] += 1
            usage["tokens"] += response.usage.total_tokens
        reply = response.choices[0].message.content or ""
        start, end = reply.find("{"), reply.rfind("}")
        try:
            notes = json.loads(reply[start:end + 1])
            if notes.get("summary") and notes.get("description"):
                return {"summary": notes["summary"].strip(), "description": notes["description"].strip()}
        except ValueError:
            pass
    raise ValueError("Evon did not return show notes as JSON twice. Run again, or write notes.json yourself and pass --notes.")


# ---------- audio helpers ----------

def to_floats(data: bytes) -> list[float]:
    """Timbre WAV bytes to samples between -1 and 1."""
    with wave.open(io.BytesIO(data)) as w:
        if w.getframerate() != RATE or w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"Expected 16-bit mono {RATE} Hz audio from the API, got something else.")
        frames = w.readframes(w.getnframes())
    pcm = array.array("h")
    pcm.frombytes(frames[:len(frames) - len(frames) % 2])
    return [s / 32768 for s in pcm]


def to_pcm16(samples: list[float]) -> bytes:
    return array.array("h", (max(-32768, min(32767, round(s * 32767))) for s in samples)).tobytes()


def make_chime(seconds: float = 1.6) -> list[float]:
    """A soft three-note chime, made locally. Swap in your own jingle here if you have one."""
    n = int(RATE * seconds)
    out = [0.0] * n
    for freq, start in ((523.25, 0.0), (659.25, 0.16), (783.99, 0.32)):  # C, E, G
        first = int(start * RATE)
        for i in range(n - first):
            t = i / RATE
            envelope = min(1.0, t / 0.01) * math.exp(-3.2 * t)
            out[first + i] += 0.18 * envelope * (math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(4 * math.pi * freq * t))
    return out


# ---------- loudness (ITU-R BS.1770, the standard behind LUFS) ----------

def k_weighting(rate: int) -> list[tuple[tuple[float, float, float], tuple[float, float]]]:
    """The two K-weighting filters (a high shelf, then a high-pass) for any sample rate, as libebur128 builds them."""
    k = math.tan(math.pi * 1681.974450955533 / rate)
    vh, q = 10 ** (3.999843853973347 / 20), 0.7071752369554196
    vb = vh ** 0.4996667741545416
    a0 = 1 + k / q + k * k
    shelf = (((vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0),
             (2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0))
    k, q = math.tan(math.pi * 38.13547087602444 / rate), 0.5003270373238773
    a0 = 1 + k / q + k * k
    high_pass = ((1.0, -2.0, 1.0), (2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0))
    return [shelf, high_pass]


def biquad(x: list[float], b: tuple[float, float, float], a: tuple[float, float]) -> list[float]:
    b0, b1, b2 = b
    a1, a2 = a
    y, x1, x2, y1, y2 = [0.0] * len(x), 0.0, 0.0, 0.0, 0.0
    for i, xi in enumerate(x):
        yi = b0 * xi + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, xi, y1, yi
        y[i] = yi
    return y


def integrated_lufs(x: list[float]) -> float:
    """Gated loudness over the whole episode: 400 ms blocks, -70 LUFS absolute gate, -10 LU relative gate."""
    for b, a in k_weighting(RATE):
        x = biquad(x, b, a)
    squares = list(accumulate((s * s for s in x), initial=0.0))
    block, step = int(0.4 * RATE), int(0.1 * RATE)
    powers = [(squares[i + block] - squares[i]) / block for i in range(0, len(x) - block + 1, step)]

    def lufs(power: float) -> float:
        return -0.691 + 10 * math.log10(power) if power > 0 else -math.inf

    gated = [p for p in powers if lufs(p) > -70]
    if not gated:
        raise ValueError("The episode is silent, so its loudness can't be measured.")
    relative = lufs(sum(gated) / len(gated)) - 10
    gated = [p for p in gated if lufs(p) > relative]
    return lufs(sum(gated) / len(gated))


def normalise(x: list[float], target: float) -> tuple[list[float], float, float, int]:
    """Gain to the target loudness, with a soft limiter only on peaks that would pass the ceiling.

    Limiting lowers loudness a little, so the gain is corrected and re-applied (at most 3 passes).
    """
    before = after = integrated_lufs(x)
    ceiling = 10 ** (PEAK_CEILING_DB / 20)
    knee = ceiling * 0.7
    gain_db, out, limited = target - before, x, 0
    for _ in range(3):
        gain = 10 ** (gain_db / 20)
        out, limited = [s * gain for s in x], 0
        if max(map(abs, out)) > ceiling:
            for i, s in enumerate(out):
                if abs(s) > knee:
                    out[i] = math.copysign(knee + (ceiling - knee) * math.tanh((abs(s) - knee) / (ceiling - knee)), s)
                    limited += 1
        after = integrated_lufs(out)
        if abs(after - target) <= 0.2:
            break
        gain_db += target - after
    return out, before, after, limited


# ---------- publishing files ----------

def clock(seconds: float) -> str:
    m, s = divmod(int(round(seconds)), 60)
    return f"{m // 60}:{m % 60:02d}:{s:02d}" if m >= 60 else f"{m:02d}:{s:02d}"


def write_mp3(path: Path, samples: list[float], meta: dict, show: dict, notes: dict, chapters: list[dict]) -> None:
    import lameenc
    from mutagen.id3 import CHAP, COMM, CTOC, ID3, TALB, TDRC, TIT2, TLAN, TPE1, TRCK, CTOCFlags

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(MP3_KBPS)
    encoder.set_in_sample_rate(RATE)
    encoder.set_channels(1)
    encoder.set_quality(2)  # 2 is high quality; 7 is fastest
    path.write_bytes(encoder.encode(to_pcm16(samples)) + encoder.flush())

    tags = ID3()
    tags.add(TIT2(encoding=3, text=meta["title"]))
    tags.add(TPE1(encoding=3, text=show["author"]))
    tags.add(TALB(encoding=3, text=show["show"]))
    if meta["episode"] is not None:
        tags.add(TRCK(encoding=3, text=str(meta["episode"])))
    tags.add(TDRC(encoding=3, text=datetime.now(timezone.utc).strftime("%Y-%m-%d")))
    tags.add(TLAN(encoding=3, text=show["language"].split("-")[0]))
    tags.add(COMM(encoding=3, lang="eng", desc="", text=notes["description"]))
    # ID3 chapter frames (CHAP) plus a table of contents (CTOC): Apple Podcasts, Pocket Casts,
    # Overcast and most desktop players show these as chapters.
    ids = [f"ch{i}" for i in range(len(chapters))]
    tags.add(CTOC(element_id="toc", flags=CTOCFlags.TOP_LEVEL | CTOCFlags.ORDERED,
                  child_element_ids=ids, sub_frames=[TIT2(encoding=3, text="Chapters")]))
    for chapter_id, chapter in zip(ids, chapters):
        tags.add(CHAP(element_id=chapter_id, start_time=int(chapter["start"] * 1000), end_time=int(chapter["end"] * 1000),
                      sub_frames=[TIT2(encoding=3, text=chapter["title"])]))
    tags.save(path, v2_version=3)  # ID3 v2.3 is what most podcast apps read


def element(name: str, text: str) -> str:
    return f"  <{name}>{escape(text)}</{name}>"


def rss_item(meta: dict, show: dict, notes: dict, mp3: Path, chapters_file: Path, seconds: float) -> str:
    feed = show["feed"]
    guid = f"{show['slug']}-{meta['episode'] if meta['episode'] is not None else mp3.stem}"
    lines = [
        element("title", meta["title"]),
        element("description", notes["description"]),
        element("itunes:subtitle", notes["summary"]),
        f'  <enclosure url="{escape(feed["audio_base_url"] + mp3.name)}" length="{mp3.stat().st_size}" type="audio/mpeg"/>',
        f'  <guid isPermaLink="false">{escape(guid)}</guid>',
        element("pubDate", format_datetime(datetime.now(timezone.utc))),
        element("itunes:duration", str(round(seconds))),
    ]
    if meta["episode"] is not None:
        lines.append(element("itunes:episode", str(meta["episode"])))
    lines += [
        element("itunes:explicit", "false"),
        f'  <podcast:chapters url="{escape(feed["chapters_base_url"] + chapters_file.name)}" type="application/json+chapters"/>',
    ]
    wrapper = "item"
    return "\n".join([f"<{wrapper}>", *lines, f"</{wrapper}>"]) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--script", type=Path, default=HERE / "episode_07.txt")
    parser.add_argument("--show", type=Path, default=HERE / "show.json")
    parser.add_argument("--notes", type=Path, help="reuse saved show notes, skip the LLM")
    parser.add_argument("--lufs", type=float, default=TARGET_LUFS, help="loudness target (default -16)")
    parser.add_argument("--out", type=Path, default=HERE / "out/episode_07")
    args = parser.parse_args()

    show = json.loads(args.show.read_text(encoding="utf-8"))
    missing = [f for f in ("show", "slug", "author", "language", "hosts", "intro", "outro", "intro_chapter", "outro_chapter", "feed")
               if f not in show]
    missing += [f"feed > {f}" for f in ("audio_base_url", "chapters_base_url") if f not in show.get("feed", {})]
    if missing:  # checked now: some are only used at the end, after every line is paid for
        raise ValueError(f"{args.show.name} is missing: {', '.join(missing)}.")
    for host, voice in show["hosts"].items():
        if voice not in VOICES:
            raise ValueError(f"'{voice}' ({host} in {args.show.name}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
    meta, items = parse_script(args.script)
    intro = [{"kind": "line", "cached": True, **line} for line in show["intro"]]
    outro = [{"kind": "line", "cached": True, **line} for line in show["outro"]]
    # The intro and outro are the same every week, so each gets a chapter of its own and its audio is reused.
    # The first chapter starts at 0:00, before the chime, because podcast apps expect that.
    sequence = ([{"kind": "chapter", "title": show["intro_chapter"]}, {"kind": "chime"}, *intro, *items,
                 {"kind": "chapter", "title": show["outro_chapter"]}, *outro, {"kind": "chime"}])
    for item in sequence:
        if item["kind"] == "line":
            if item["speaker"] not in show["hosts"]:
                raise ValueError(f"{item['speaker']} is not in {args.show.name}. Host names in the script and show file must match exactly, in CAPITALS.")
            check_tags(item["text"])

    # 1. Show notes first: if the LLM fails, no Timbre characters have been spent yet.
    args.out.mkdir(parents=True, exist_ok=True)
    usage = {"calls": 0, "tokens": 0}
    notes_path = args.out / "notes.json"
    if args.notes:
        notes = json.loads(args.notes.read_text(encoding="utf-8"))
    elif notes_path.exists():
        notes = json.loads(notes_path.read_text(encoding="utf-8"))
    else:
        TimbreClient()  # if GNANI_API_KEY is missing, say so first: every step needs it
        llm_key = llm_api_key()
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if llm_key else ["LLM_API_KEY"])
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --notes to reuse saved show notes.")
        from openai import OpenAI  # any OpenAI-compatible endpoint serving Evon

        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)
        notes = write_notes(llm, meta, items, show["language"], usage)
    notes_path.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  notes   {notes['summary'][:70]}")

    # 2. Voice every line and lay out the episode with chapter times.
    client = TimbreClient()
    cache_dir = args.out.parent / "show_clips"  # intro and outro audio, shared by every episode
    samples: list[float] = []
    chapters: list[dict] = []
    billable, previous, any_line = 0, None, False

    def gap(ms: int) -> None:
        samples.extend([0.0] * int(RATE * ms / 1000))

    for item in sequence:
        if item["kind"] == "chime":
            if not any_line:  # opening chime, then a beat before the first voice
                samples.extend(make_chime())
                gap(GAP_MS["chime"])
            else:  # closing chime after the last line
                gap(GAP_MS["chime"])
                samples.extend(make_chime())
            previous = "chime"
            continue
        if item["kind"] == "chapter":
            if previous == "line":
                gap(GAP_MS["chapter"])
            chapters.append({"title": item["title"], "start": round(len(samples) / RATE, 2)})
            print(f"  {len(samples) / RATE:>6.1f}s -- {item['title']}")
            previous = "chapter"
            continue
        if previous == "line":
            gap(GAP_MS["line"])
        voice, text = show["hosts"][item["speaker"]], item["text"]
        cached = None
        if item.get("cached"):
            key = f"{MODEL}|{voice}|{show['language']}|{RATE}|{text}|{bool(os.getenv('TIMBRE_DRY_RUN'))}"
            cached = cache_dir / f"{hashlib.sha1(key.encode()).hexdigest()[:16]}.wav"
        if cached and cached.exists():
            audio, note = cached.read_bytes(), "reused, 0 characters"
        else:
            audio = client.synthesize(text, voice=voice, model=MODEL, language=show["language"],
                                      audio_config=AUDIO, output_file=cached)
            billable += len(text)
            note = f"{len(text)} characters"
        clip = to_floats(audio)
        print(f"  {len(samples) / RATE:>6.1f}s {item['speaker']:<7} {len(clip) / RATE:>4.1f}s  {text[:40]}  ({note})")
        samples.extend(clip)
        previous, any_line = "line", True

    total = len(samples) / RATE
    for i, chapter in enumerate(chapters):
        chapter["end"] = chapters[i + 1]["start"] if i + 1 < len(chapters) else round(total, 2)

    # 3. Loudness, then the files a podcast host needs.
    print(f"  Measuring loudness of {total:.0f} s of audio...")
    samples, before, after, limited = normalise(samples, args.lufs)
    stem = args.script.stem
    with wave.open(str(args.out / f"{stem}.wav"), "wb") as w:  # the mastered WAV, for your archive or editor
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(to_pcm16(samples))
    mp3 = args.out / f"{stem}.mp3"
    write_mp3(mp3, samples, meta, show, notes, chapters)

    chapters_file = args.out / f"{stem}.chapters.json"  # Podcasting 2.0 chapters, linked from the RSS item
    chapters_json = {"version": "1.2.0", "chapters": [{"startTime": c["start"], "title": c["title"]} for c in chapters]}
    chapters_file.write_text(json.dumps(chapters_json, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.out / "show_notes.md").write_text(
        f"# {meta['title']}\n\n{notes['description']}\n\n## Chapters\n\n"
        + "".join(f"- {clock(c['start'])} {c['title']}\n" for c in chapters),
        encoding="utf-8",
    )
    (args.out / "rss_item.xml").write_text(rss_item(meta, show, notes, mp3, chapters_file, total), encoding="utf-8")

    print(f"  Loudness {before:.1f} -> {after:.1f} LUFS (target {args.lufs:g}), "
          f"{limited} samples softened at the {PEAK_CEILING_DB:g} dBFS ceiling")
    if usage["calls"]:
        print(f"  Evon: {usage['calls']} call(s), {usage['tokens']} tokens")
    print(f"Saved {mp3.name} ({clock(total)}, {len(chapters)} chapters), {chapters_file.name}, show_notes.md "
          f"and rss_item.xml to {args.out}. Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
