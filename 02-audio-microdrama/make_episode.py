"""Turn a microdrama episode script into a finished episode, line stems and a cue sheet.

Usage:
    python3 make_episode.py --script episode_03.txt --cast cast.json --out out/episode_03
"""

from __future__ import annotations

import argparse
import csv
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

AUDIO = AudioConfig(sample_rate=44100)
GAP_MS = {"line": 450, "section": 1500, "before_cliffhanger": 1200, "tail": 2500}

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


SECTIONS = {"RECAP", "SCENE", "CLIFFHANGER"}
LINE_RE = re.compile(r"^([A-Z][A-Z0-9_]*):\s*(.+)$")


def parse_script(path: Path) -> tuple[str, list[dict]]:
    """Read TITLE:, section markers (RECAP, SCENE: note, CLIFFHANGER) and SPEAKER: lines."""
    title, section, note, lines = "Untitled", "SCENE", "", []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        head, _, rest = line.partition(":")
        if head == "TITLE":
            title = rest.strip()
        elif head in SECTIONS:
            section, note = head, rest.strip()
            lines.append({"kind": "section", "section": section, "note": note})
        elif match := LINE_RE.match(line):
            lines.append(
                {"kind": "line", "section": section, "note": note,
                 "speaker": match.group(1), "text": match.group(2)}
            )
        else:
            raise ValueError(f"Cannot read line (speaker names must be in CAPITALS, like ARJUN:): {line[:60]!r}")
    return title, lines


def remove_old_stems(out: Path, cast: dict, new: set[str]) -> None:
    """Delete line clips left by a longer or older script, so stems/ matches cues.csv.

    Only names this program gives its own clips are touched: those listed in the last cues.csv, or a number and a cast name."""
    ours = set()
    if (out / "cues.csv").exists():
        with open(out / "cues.csv", newline="", encoding="utf-8-sig", errors="replace") as f:
            ours = {row.get("stem") for row in csv.DictReader(f)}
    for path in (out / "stems").glob("*.wav"):
        number, _, speaker = path.stem.partition("_")
        made_here = path.name in ours or (re.fullmatch(r"\d{3,}", number) and speaker in cast["voices"])
        if made_here and path.name not in new:
            path.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--script", type=Path, default=HERE / "episode_03.txt")
    parser.add_argument("--cast", type=Path, default=HERE / "cast.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/episode_03")
    args = parser.parse_args()

    cast = json.loads(args.cast.read_text(encoding="utf-8"))
    title, items = parse_script(args.script)
    for speaker, voice in cast["voices"].items():
        if voice not in VOICES:  # otherwise a typo only shows up at that speaker's first line, after earlier lines are billed
            raise ValueError(f"'{voice}' ({speaker} in {args.cast.name}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
    for item in items:
        if item["kind"] == "line":
            if item["speaker"] not in cast["voices"]:
                raise ValueError(f"{item['speaker']} is not in {args.cast.name}. Speaker names in the script and cast file must match exactly, in CAPITALS.")
            check_tags(item["text"])

    client = TimbreClient()
    params, timeline, cues, billable = None, [], [], 0
    cursor = 0.0  # seconds from the start of the episode

    def add_silence(ms: int) -> None:
        nonlocal cursor
        if params:
            timeline.append(silence(params, ms))
            cursor += ms / 1000

    for i, item in enumerate(items):
        if item["kind"] == "section":
            if timeline:
                gap = "before_cliffhanger" if item["section"] == "CLIFFHANGER" else "section"
                add_silence(GAP_MS[gap])
            continue
        audio = client.synthesize(
            item["text"],
            voice=cast["voices"][item["speaker"]],
            model=MODEL,
            language=cast["language"],
            audio_config=AUDIO,
        )
        billable += len(item["text"])
        p, frames = read_wav(audio)
        if params is None:
            params = p
        elif timeline and items[i - 1]["kind"] == "line":
            add_silence(GAP_MS["line"])

        stem = args.out / "stems" / f"{len(cues) + 1:03d}_{item['speaker']}.wav"
        write_wav(stem, params, frames)  # separate stems let an editor add music and SFX
        length = seconds(params, frames)
        cues.append({
            "cue": len(cues) + 1, "section": item["section"], "scene_note": item["note"],
            "speaker": item["speaker"], "start": round(cursor, 2),
            "end": round(cursor + length, 2), "stem": stem.name, "text": item["text"],
        })
        timeline.append(frames)
        cursor += length
        print(f"  {cues[-1]['start']:>6.1f}s {item['speaker']:<9} {item['text'][:45]}")

    if params is None:
        raise SystemExit("The script has no lines.")
    add_silence(GAP_MS["tail"])  # hold the silence after the cliffhanger
    write_wav(args.out / "episode.wav", params, b"".join(timeline))

    remove_old_stems(args.out, cast, {cue["stem"] for cue in cues})
    with open(args.out / "cues.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(cues[0]))
        writer.writeheader()
        writer.writerows(cues)

    minutes = cursor / 60
    target = cast.get("target_minutes")
    print(f"\n{title}: {minutes:.1f} min, {len(cues)} lines, {billable} billable characters")
    if target and not target[0] <= minutes <= target[1]:
        print(f"Note: outside the target length of {target[0]} to {target[1]} minutes.")


if __name__ == "__main__":
    run(main)
