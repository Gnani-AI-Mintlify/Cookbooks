"""Render every line a quiz app's host needs, plus a manifest the app can read.

Usage:
    python3 make_quiz_host.py --questions questions.json --out out/quiz_host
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

AUDIO = AudioConfig(sample_rate=24000)  # small files for a mobile app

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


def seconds_of(wav_bytes: bytes) -> float:
    with wave.open(io.BytesIO(wav_bytes)) as w:
        return w.getnframes() / w.getframerate()


# Host lines. Several variants per moment so players don't hear the same line twice in a row.
HOST_LINES = {
    "hi-IN": {
        "welcome": ["<laugh> नमस्ते दोस्तों! क्विज़ टाइम में आपका स्वागत है। <pauses> तो चलिए, शुरू करते हैं!"],
        "question": "सवाल नंबर {n}। <pauses> {question}",
        "lock": [
            "<slow> आपने जवाब लॉक कर दिया है। <pauses> देखते हैं...",
            "<slow> क्या ये सही जवाब है? <pauses> चलिए पता करते हैं।",
        ],
        "correct": ["<laugh> बिल्कुल सही जवाब!", "<giggle> वाह! एकदम सही!", "<excited> सही जवाब! शानदार!"],
        "wrong": ["<sigh> ओह, ये सही जवाब नहीं है।", "<whispers> इस बार नहीं। कोई बात नहीं, अगला सवाल आपका है।"],
        "reveal": "सही जवाब है, {letter}. {answer}। {fact}",
        "final_high": "<excited> क्या बात है! आपने {total} में से ज़्यादातर सवाल सही किए। आप तो चैंपियन हैं!",
        "final_low": "<giggle> अच्छा खेले! अगली बार और भी बेहतर होगा। फिर मिलते हैं!",
    },
    "en-IN": {
        "welcome": ["<laugh> Hello and welcome to Quiz Time! <pauses> Let's get started."],
        "question": "Question number {n}. <pauses> {question}",
        "lock": [
            "<slow> You've locked your answer. <pauses> Let's see...",
            "<slow> Is that the right answer? <pauses> Let's find out.",
        ],
        "correct": ["<laugh> That's absolutely right!", "<giggle> Spot on!", "<excited> Correct! Brilliant!"],
        "wrong": ["<sigh> Oh, that's not the one.", "<whispers> Not this time. No worries, the next one is yours."],
        "reveal": "The right answer is {letter}. {answer}. {fact}",
        "final_high": "<excited> What a game! You got most of the {total} questions right. Champion!",
        "final_low": "<giggle> Well played! You'll get even more next time. See you soon!",
    },
}
LETTERS = "ABCDEF"  # up to six options per question


def build_script(quiz: dict) -> dict[str, str]:
    """Return {clip_id: text} for every clip the app needs."""
    lines = HOST_LINES[quiz["language"]]
    clips: dict[str, str] = {}
    for kind in ("welcome", "lock", "correct", "wrong"):
        for i, text in enumerate(lines[kind]):
            clips[f"{kind}_{i}"] = text
    total = len(quiz["questions"])
    clips["final_high"] = lines["final_high"].format(total=total)
    clips["final_low"] = lines["final_low"]
    for n, q in enumerate(quiz["questions"], start=1):
        options = " <pauses> ".join(f"{LETTERS[i]}. {opt}" for i, opt in enumerate(q["options"]))
        clips[f"{q['id']}_question"] = lines["question"].format(n=n, question=q["question"]) + " <pauses> " + options
        clips[f"{q['id']}_reveal"] = lines["reveal"].format(
            letter=LETTERS[q["answer"]], answer=q["options"][q["answer"]], fact=q.get("fact", "")
        ).strip()
    return clips


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--questions", type=Path, default=HERE / "questions.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/quiz_host")
    args = parser.parse_args()

    quiz = json.loads(args.questions.read_text(encoding="utf-8"))
    if quiz["language"] not in HOST_LINES:
        raise ValueError(f"Add host lines for {quiz['language']} to HOST_LINES first.")
    seen = set()
    for q in quiz["questions"]:
        if q["id"] in seen:
            raise ValueError(f"Two questions have the id {q['id']!r}. Give every question a different id.")
        seen.add(q["id"])
        if not 2 <= len(q["options"]) <= len(LETTERS):
            raise ValueError(f"Question {q['id']} has {len(q['options'])} options; use 2 to {len(LETTERS)}.")
        if not isinstance(q["answer"], int) or isinstance(q["answer"], bool):
            raise ValueError(f"Question {q['id']}: \"answer\" must be a number without quotes, like \"answer\": 1.")
        if not 0 <= q["answer"] < len(q["options"]):
            raise ValueError(f"Question {q['id']}: \"answer\" must be the 0-based position of the right option.")
    clips = build_script(quiz)
    for text in clips.values():
        check_tags(text)

    client = TimbreClient()
    manifest = {"voice": quiz["voice"], "language": quiz["language"], "clips": {}}
    billable = 0
    for clip_id, text in clips.items():
        path = args.out / "clips" / f"{clip_id}.wav"
        audio = client.synthesize(
            text, voice=quiz["voice"], model=MODEL, language=quiz["language"],
            audio_config=AUDIO, output_file=path,
        )
        billable += len(text)
        manifest["clips"][clip_id] = {"file": f"clips/{path.name}", "seconds": round(seconds_of(audio), 2)}
        print(f"  {clip_id:<16} {manifest['clips'][clip_id]['seconds']:>5.1f}s")

    # The app picks a random variant per moment, e.g. any key starting with "correct_".
    (args.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(clips)} clips and manifest.json to {args.out}. Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
