"""Turn a news article or blog post (Markdown) into listen-to-article audio with chapter markers.

Usage:
    python3 article_to_audio.py --article sample_article.md --voice "Shivani" --language hi-IN --out out/article
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import wave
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

MAX_CHARS = 800
AUDIO = AudioConfig(sample_rate=24000)  # speech-only audio for a web player
# Gaps are added locally as silence, which costs nothing. A <pauses> tag would be billed.
GAP_MS = {"after_title": 1200, "before_heading": 1000, "after_heading": 500, "paragraph": 600}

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
SILENCE_TAGS = {"pauses"}
TAG_RE = re.compile(r"<([^<>\n]+)>")


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


def read_wav(data: bytes):
    with wave.open(io.BytesIO(data)) as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    if not frames and len(data) > 44:  # some streamed WAVs carry a zero data size
        frames = data[44:]
    return params, frames


def silence(params, ms: int) -> bytes:
    return b"\x00" * int(params.framerate * ms / 1000) * params.sampwidth * params.nchannels


def seconds(params, frames: bytes) -> float:
    return len(frames) / (params.framerate * params.sampwidth * params.nchannels)


def write_wav(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames)


SENTENCE_END = re.compile(r"(?<=[.!?।])\s+")


def split_long(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Split at sentence ends and carry the active tag into the next chunk."""
    if len(text) <= max_chars:
        return [text]
    chunks, current = [], ""
    for sentence in SENTENCE_END.split(text):
        if current and len(current) + len(sentence) + 1 > max_chars:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    carried, active = [], None
    for chunk in chunks:
        first = TAG_RE.match(chunk.lstrip())
        if active and not (first and first.group(1) not in SILENCE_TAGS):
            chunk = f"<{active}> {chunk}"
        carried.append(chunk)
        delivery = [t for t in TAG_RE.findall(chunk) if t not in SILENCE_TAGS]
        if delivery:
            active = delivery[-1]
    return carried


def clean_inline(text: str) -> str:
    """Strip Markdown that should not be read aloud, keep link text."""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)  # images
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)  # links
    text = re.sub(r"`([^`]*)`", r"\1", text)  # inline code
    text = re.sub(r"(\*\*|__|\*|_)(.+?)\1", r"\2", text)  # bold and italics
    return re.sub(r"\s+", " ", text).strip()


def table_cells(line: str) -> list[str]:
    return [clean_inline(c.replace("\\|", "|")) for c in re.split(r"(?<!\\)\|", re.sub(r"^\||(?<!\\)\|$", "", line))]


def read_table(lines: list[str]) -> list[str]:
    """A Markdown table as sentences, one per row, each cell after its column's name: 'City: Pune, Trains: 12.'"""
    heads, rows = table_cells(lines[0]), [table_cells(line) for line in lines[2:]]
    said = [", ".join(f"{h}: {c}" if h else c for h, c in zip(heads + [""] * len(row), row) if c) for row in rows]
    return [row + ("" if row[-1] in ".।?!" else ".") for row in said if row]


TABLE_RULE_RE = re.compile(r"\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?")  # the |---|---| line under a table's first row


def parse_article(path: Path) -> list[dict]:
    """Return blocks: title (#), heading (##, ###) and paragraph. A table becomes a sentence per row. Code blocks are skipped."""
    blocks, buffer, in_code = [], [], False

    def flush() -> None:
        if buffer:
            text = clean_inline(" ".join(buffer))
            if text:
                blocks.append({"kind": "paragraph", "text": text})
            buffer.clear()

    lines = [raw.strip() for raw in path.read_text(encoding="utf-8").splitlines()]
    table_end = 0
    for n, line in enumerate(lines):
        if n < table_end:
            continue
        if line.startswith("```"):
            in_code = not in_code
            flush()
            continue
        if in_code:
            continue
        if "|" in line and n + 1 < len(lines) and "|" in lines[n + 1] and TABLE_RULE_RE.fullmatch(lines[n + 1]):
            flush()
            table_end = next((i for i in range(n + 2, len(lines)) if "|" not in lines[i]), len(lines))
            blocks += [{"kind": "paragraph", "text": row} for row in read_table(lines[n:table_end])]
            continue
        if not line:
            flush()
        elif match := re.match(r"^(#{1,3})\s+(.+)$", line):
            flush()
            kind = "title" if len(match.group(1)) == 1 else "heading"
            blocks.append({"kind": kind, "text": clean_inline(match.group(2))})
        elif line.startswith(("- ", "* ")):
            flush()
            blocks.append({"kind": "paragraph", "text": clean_inline(line[2:])})
        else:
            buffer.append(line)
    flush()
    return blocks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--article", type=Path, default=HERE / "sample_article.md")
    parser.add_argument("--voice", default="Shivani")
    parser.add_argument("--language", default="hi-IN")
    parser.add_argument("--out", type=Path, default=HERE / "out/article")
    args = parser.parse_args()

    blocks = parse_article(args.article)
    for block in blocks:
        check_tags(block["text"])

    client = TimbreClient()
    params, frames, chapters, billable, cursor = None, [], [], 0, 0.0

    previous = None
    for block in blocks:
        if previous is not None and params is not None:
            if previous == "title":
                ms = GAP_MS["after_title"]
            elif block["kind"] == "heading":
                ms = GAP_MS["before_heading"]
            elif previous == "heading":
                ms = GAP_MS["after_heading"]
            else:
                ms = GAP_MS["paragraph"]
            frames.append(silence(params, ms))
            cursor += ms / 1000
        if block["kind"] == "heading":
            chapters.append({"title": block["text"], "start": round(cursor, 2)})

        # Titles and headings are read a little slower so listeners can follow the structure.
        text = f"<slow> {block['text']}" if block["kind"] != "paragraph" else block["text"]
        for chunk in split_long(text):
            audio = client.synthesize(chunk, voice=args.voice, model=MODEL,
                                      language=args.language, audio_config=AUDIO)
            billable += len(chunk)
            p, f = read_wav(audio)
            params = params or p
            frames.append(f)
            cursor += seconds(params, f)
        previous = block["kind"]
        print(f"  {block['kind']:<9} {block['text'][:55]}")

    if params is None:
        raise SystemExit("The article has no readable text.")
    write_wav(args.out / "article.wav", params, b"".join(frames))
    meta = {"source": args.article.name, "voice": args.voice, "language": args.language,
            "seconds": round(cursor, 1), "chapters": chapters}
    (args.out / "chapters.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved article.wav ({cursor / 60:.1f} min) and chapters.json. Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
