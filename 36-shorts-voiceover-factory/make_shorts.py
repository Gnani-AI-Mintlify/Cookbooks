"""Turn a batch of short-video scripts into voiceovers of exactly 30 or 60 seconds with Timbre 3, plus captions and a vertical video with the captions burned in by ffmpeg.

Run it on the sample scripts:
    python3 make_shorts.py --scripts scripts.json --out out/shorts
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import shutil
import subprocess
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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech; ffmpeg turns it into 48 kHz AAC for the video
LEAD = 0.3        # seconds of silence before the first sentence, so the first word isn't cut by the app
GAP = 0.25        # the shortest pause between two sentences
MAX_GAP = 0.8     # spare time is spread between sentences, up to this long; the rest goes at the end
TAIL = 0.5        # the shortest silence after the last sentence
EDGE = 0.04       # seconds kept on each side of a sentence's speech, so no sound is clipped
MAX_SENTENCE = 400  # characters; a sentence in a 60-second video is far shorter
SECONDS_PER_CHAR = 0.07  # Timbre 3 speaks Hindi at about 15 characters a second; used only to catch far-too-long scripts early
VIDEO_SIZE, FPS = (1080, 1920), 30  # vertical 9:16, what Shorts, Reels and Moj expect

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
SENTENCE_END = re.compile(r"(?<=[.!?।॥])\s+")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,39}$")
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")
COLOUR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
PUNCT = ".,!?;:।॥\"'“”‘’()[]-–—…"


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
# Reading scripts.json: check everything before the first paid request
# ---------------------------------------------------------------------------

def sentences_of(text: str) -> list[str]:
    return [s.strip() for s in SENTENCE_END.split(text.strip()) if s.strip()]


def caption_words(sentence: str) -> list[str]:
    """The words shown on screen: the sentence without its audio tags."""
    return TAG_RE.sub(" ", sentence).split()


def default_font() -> str:
    """A font that has Hindi letters and comes with the computer."""
    import sys

    if sys.platform.startswith("win"):
        return "Nirmala UI"
    if sys.platform == "darwin":
        return "Kohinoor Devanagari"
    return "Noto Sans Devanagari"


def load_scripts(path: Path, only: list[str] | None) -> dict:
    batch = json.loads(path.read_text(encoding="utf-8"))
    check_voice(batch["voice"], f"voice in {path.name}")
    if not isinstance(batch["language"], str) or not LANGUAGE_RE.match(batch["language"]):
        raise ValueError(f'"language" in {path.name} is not a language code. Write it like "hi-IN" or "en-IN".')
    speed = batch.get("speed", 1.0)
    if isinstance(speed, bool) or not isinstance(speed, (int, float)) or speed not in SPEEDS:
        raise ValueError(f'"speed" in {path.name} must be 0.8, 1.0 or 1.2, without quotes.')
    batch["speed"] = float(speed)
    words = batch.get("caption_words", 4)
    if isinstance(words, bool) or not isinstance(words, int) or not 1 <= words <= 8:
        raise ValueError(f'"caption_words" in {path.name} must be a whole number from 1 to 8, like 4.')
    batch["caption_words"] = words
    colour = batch.get("background", "#14213d")
    if not isinstance(colour, str) or not COLOUR_RE.match(colour):
        raise ValueError(f'"background" in {path.name} must be a colour like "#14213d" (a # and six letters or digits).')
    batch["background"] = colour
    batch["caption_font"] = batch.get("caption_font") or default_font()

    videos = batch["videos"]
    if not isinstance(videos, list) or not videos:
        raise ValueError(f'"videos" in {path.name} must be a list with at least one video.')
    ids = []
    for video in videos:
        vid = video["id"]
        if not isinstance(vid, str) or not ID_RE.match(vid):
            raise ValueError(f"The id {vid!r} can't be used as a file name. Use small letters, digits and "
                             "hyphens, like \"upi-fraud\".")
        if vid in ids:
            raise ValueError(f"Two videos have the id {vid!r}. Give every video a different id.")
        ids.append(vid)
        length = video["length"]
        if isinstance(length, bool) or not isinstance(length, int) or not 10 <= length <= 180:
            raise ValueError(f'"length" of {vid} must be a whole number of seconds from 10 to 180, like 30 or 60.')
        script = video["script"]
        if not isinstance(script, str) or not script.strip():
            raise ValueError(f"{vid} has no script.")
        check_tags(script)
        for sentence in sentences_of(script):
            if not caption_words(sentence):
                raise ValueError(f"{vid} has a sentence with only a tag in it: {sentence!r}. "
                                 "Put each tag just before the words it belongs to.")
            if len(sentence) > MAX_SENTENCE:
                raise ValueError(f"{vid} has a sentence of {len(sentence)} characters. Split it into shorter "
                                 f"sentences (up to {MAX_SENTENCE}).")
        # A rough guard so a script that can never fit isn't paid for. The real check is measured later.
        spoken = len(TAG_RE.sub("", script)) * SECONDS_PER_CHAR / SPEEDS[-1]
        if spoken > length * 1.25:
            fits = int(length / SECONDS_PER_CHAR)
            raise ValueError(f"{vid} is about {len(script)} characters, which takes about {spoken:.0f} s to say even "
                             f"at the fastest speed. A {length}-second video holds about {fits} characters at "
                             "normal speed. "
                             f"Shorten it, or set \"length\" to a longer slot.")

    unknown = [x for x in only or [] if x not in ids]
    if unknown:
        raise ValueError(f"--videos {', '.join(unknown)} is not in {path.name}. Choose from: {', '.join(ids)}.")
    batch["render"] = [v for v in videos if not only or v["id"] in only]
    return batch


# ---------------------------------------------------------------------------
# Audio: measure the speech in each sentence, then lay the sentences out to fill the slot exactly
# ---------------------------------------------------------------------------

def read_samples(data: bytes) -> tuple[array, int]:
    with wave.open(io.BytesIO(data)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError("Timbre sent audio in an unexpected format. Expected 16-bit mono WAV.")
        rate, frames = w.getframerate(), w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames[:len(frames) - len(frames) % 2])
    return samples, rate


def speech_bounds(samples: array, rate: int) -> tuple[int, int]:
    """First and last sample of speech, with EDGE seconds kept on each side.

    "Quiet" is relative to the clip's own loudest 10 ms, so soft breath at the ends counts as quiet
    and the silence Timbre leaves around a sentence doesn't eat into the slot.
    """
    win = max(1, rate // 100)
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples), win)]
    floor = max(energy, default=0) * 0.004  # about 24 dB below the peak
    loud = [k for k, e in enumerate(energy) if e > floor]
    if not loud:
        return 0, len(samples)
    keep = int(EDGE * rate)
    return max(0, loud[0] * win - keep), min(len(samples), (loud[-1] + 1) * win + keep)


def silence(seconds: float, rate: int) -> array:
    return array("h", bytes(2 * max(0, round(seconds * rate))))


def write_wav(path: Path, samples: array, rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


def voice_sentences(client: TimbreClient, manifest: dict, folder: Path, video: dict, batch: dict,
                    speed: float) -> tuple[list[tuple[str, array]], int, int]:
    """Voice every sentence of one script at one speed. Returns (sentence, trimmed speech), rate, billable."""
    parts, rate, billable = [], None, 0
    for n, sentence in enumerate(sentences_of(video["script"]), start=1):
        path = folder / "sentences" / f"{n:02d}_x{speed}.wav"  # each speed has its own clip, so both are kept for a re-run
        entry = {"text": sentence, "voice": batch["voice"], "language": batch["language"], "speed": speed}
        key = f"{video['id']}/{path.name}"
        if manifest.get(key) != entry or not path.exists():  # only new or changed text is paid for
            client.synthesize(sentence, voice=batch["voice"], model=MODEL, language=batch["language"],
                              speed=speed, audio_config=AUDIO, output_file=path)
            manifest[key] = entry
            billable += len(sentence)
        samples, clip_rate = read_samples(path.read_bytes())
        if rate is None:
            rate = clip_rate
        elif clip_rate != rate:
            raise ValueError(f"{path} is {clip_rate} Hz but the others are {rate} Hz. Delete {folder} and run again.")
        first, last = speech_bounds(samples, rate)
        parts.append((sentence, samples[first:last]))
    return parts, rate, billable


def spare_time(parts: list[tuple[str, array]], rate: int, length: int) -> float:
    """Seconds left in the slot after the speech and the shortest pauses. Below 0 means it doesn't fit."""
    speech = sum(len(s) for _, s in parts) / rate
    return length - speech - LEAD - TAIL - GAP * (len(parts) - 1)


def lay_out(parts: list[tuple[str, array]], rate: int, length: int) -> tuple[array, list[dict], float]:
    """Join the sentences into exactly `length` seconds. Returns the audio, sentence times and the quiet end."""
    spare = spare_time(parts, rate, length)
    gaps = len(parts) - 1
    extra = min(MAX_GAP - GAP, spare / gaps) if gaps else 0.0
    joined, times = silence(LEAD, rate), []
    for i, (sentence, speech) in enumerate(parts):
        if i:
            joined += silence(GAP + extra, rate)
        start = len(joined) / rate
        joined += speech
        # Captions follow the speech, not the EDGE of quiet kept around it.
        times.append({"text": sentence, "start": start + EDGE, "end": len(joined) / rate - EDGE})
    total = round(length * rate)  # the exact slot, to the sample
    tail = (total - len(joined)) / rate
    joined += silence(tail, rate)
    return joined[:total], times, tail


# ---------------------------------------------------------------------------
# Captions: a few words at a time, timed inside each sentence's measured speech
# ---------------------------------------------------------------------------

def caption_chunks(times: list[dict], per_caption: int) -> list[dict]:
    """Split each sentence into captions of up to `per_caption` words.

    Timbre returns audio without word timings, so each caption's share of the sentence is
    estimated from its letters: a longer word takes longer to say.
    """
    chunks = []
    for t in times:
        words = caption_words(t["text"])
        # Even groups, so a sentence of 9 words at 4 a caption becomes 3+3+3, not 4+4 and a lone last word.
        count = -(-len(words) // per_caption)
        cuts = [round(i * len(words) / count) for i in range(count + 1)]
        groups = [words[a:b] for a, b in zip(cuts, cuts[1:])]
        weights = [sum(len(w.strip(PUNCT)) + 2 for w in g) for g in groups]
        cursor, span = t["start"], t["end"] - t["start"]
        for group, weight in zip(groups, weights):
            end = cursor + span * weight / sum(weights)
            chunks.append({"text": " ".join(group), "start": cursor, "end": end})
            cursor = end
    for a, b in zip(chunks, chunks[1:]):  # hold a caption through a short pause instead of flashing off
        if b["start"] - a["end"] <= MAX_GAP + EDGE * 2:
            a["end"] = b["start"]
    return chunks


def timestamp(seconds: float, srt: bool) -> str:
    cs = round(seconds * 100)
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h:02d}:{m:02d}:{s:02d},{cs * 10:03d}" if srt else f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_srt(path: Path, chunks: list[dict]) -> None:
    lines = []
    for n, c in enumerate(chunks, start=1):
        lines += [str(n), f"{timestamp(c['start'], True)} --> {timestamp(c['end'], True)}", c["text"], ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def write_ass(path: Path, chunks: list[dict], font: str) -> None:
    """The burned-in captions. ASS lets the size and position be set in real pixels of the 1080x1920 frame."""
    w, h = VIDEO_SIZE
    head = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Alignment, "
        "MarginL, MarginR, MarginV, BorderStyle, Outline, Shadow",
        # White bold text with a black outline, centred in the lower third, clear of the app's buttons.
        f"Style: Caption,{font},84,&H00FFFFFF,&H00000000,&H80000000,-1,2,90,90,560,1,6,0", "",
        "[Events]", "Format: Layer, Start, End, Style, Text",
    ]
    events = [f"Dialogue: 0,{timestamp(c['start'], False)},{timestamp(c['end'], False)},Caption,"
              + c["text"].replace("{", "(").replace("}", ")") for c in chunks]
    path.write_text("\n".join(head + events) + "\n", encoding="utf-8")


def can_burn_captions() -> bool:
    """True if this ffmpeg has the "ass" filter. Homebrew's plain ffmpeg on a Mac doesn't; its ffmpeg-full does."""
    listed = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, errors="replace")
    return any(line.split()[1:2] == ["ass"] for line in listed.stdout.splitlines())


def make_video(folder: Path, video_id: str, length: int, colour: str) -> float:
    """A plain coloured 1080x1920 video, the voiceover, and the captions burned in. Returns its length."""
    out = f"{video_id}.mp4"
    # Run inside the video's folder so the captions file needs no path: ffmpeg's filter syntax treats
    # the drive colon and backslashes of a Windows path as special characters.
    made = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y",
         "-f", "lavfi", "-i", f"color=c=0x{colour[1:]}:s={VIDEO_SIZE[0]}x{VIDEO_SIZE[1]}:r={FPS}:d={length}",
         "-i", "voiceover.wav", "-vf", "ass=captions.ass",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-t", str(length), "-movflags", "+faststart", out],
        cwd=folder, capture_output=True, text=True, errors="replace")
    if made.returncode:
        reason = (made.stderr.strip().splitlines() or ["no reason given"])[-1]
        raise ValueError(f"ffmpeg could not make {out}: {reason}. The voiceover and captions are saved in {folder}. "
                         "Add --no-video to skip the videos.")
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                           cwd=folder, check=True, capture_output=True, text=True)
    return float(probe.stdout.strip() or 0)


# ---------------------------------------------------------------------------
# One video: voice, fit, caption, render
# ---------------------------------------------------------------------------

def make_short(video: dict, batch: dict, client: TimbreClient, manifest: dict, out: Path,
               with_video: bool) -> tuple[dict, int]:
    folder, length = out / video["id"], video["length"]
    speed = batch["speed"]
    parts, rate, billable = voice_sentences(client, manifest, folder, video, batch, speed)
    spare = spare_time(parts, rate, length)
    for _ in range(2):  # from 0.8, 1.0 may not be enough, so allow a second step to 1.2
        if spare >= 0 or speed >= SPEEDS[-1]:
            break
        # Over the slot: voice it again at the next speed that should fit (with 2% to spare).
        speech = sum(len(s) for _, s in parts) / rate
        need = speed * speech / max(0.1, speech + spare) * 1.02
        speed = next((s for s in SPEEDS if s >= need), SPEEDS[-1])
        parts, rate, more = voice_sentences(client, manifest, folder, video, batch, speed)
        billable += more
        spare = spare_time(parts, rate, length)
    speech = sum(len(s) for _, s in parts) / rate
    row = {"id": video["id"], "length": length, "speed": speed, "speech_seconds": round(speech, 2),
           "status": "", "voiceover": "", "captions": "", "video": ""}
    if spare < 0:
        chars = len(TAG_RE.sub("", video["script"]))
        cut = int(-spare / speech * chars) + 1
        row["status"] = f"too long by {-spare:.1f} s at speed {speed}: cut about {cut} characters"
        return row, billable

    audio, times, tail = lay_out(parts, rate, length)
    write_wav(folder / "voiceover.wav", audio, rate)
    chunks = caption_chunks(times, batch["caption_words"])
    write_srt(folder / "captions.srt", chunks)
    write_ass(folder / "captions.ass", chunks, batch["caption_font"])
    status = "fits"
    if tail >= 3:  # a long silent end looks like a mistake on Shorts; say how much more script would fill it
        per_second = len(TAG_RE.sub("", video["script"])) / speech
        status = f"fits, {tail:.1f} s quiet at the end: add about {int((tail - 1) * per_second)} characters"
    row.update(voiceover=f"{video['id']}/voiceover.wav", captions=f"{video['id']}/captions.srt", status=status)
    row["audio_seconds"] = round(len(audio) / rate, 3)
    if with_video:
        row["video_seconds"] = round(make_video(folder, video["id"], length, batch["background"]), 2)
        row["video"] = f"{video['id']}/{video['id']}.mp4"
    return row, billable


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--scripts", type=Path, default=HERE / "scripts.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/shorts")
    parser.add_argument("--videos", help="only these video ids, comma-separated, like upi-fraud (default: all)")
    parser.add_argument("--video", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-video makes only the voiceovers and captions, without ffmpeg")
    args = parser.parse_args()

    only = [x.strip() for x in args.videos.split(",") if x.strip()] if args.videos else None
    batch = load_scripts(args.scripts, only)
    if args.video and not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        raise ValueError("ffmpeg is not installed, so the videos can't be made. Install it (Windows: winget install "
                         "Gyan.FFmpeg; Mac: brew install ffmpeg-full, then brew link --overwrite --force ffmpeg-full), "
                         "open a new terminal and run again. "
                         "Or add --no-video to make only the voiceovers and captions.")
    if args.video and not can_burn_captions():  # checked before anything is paid for
        raise ValueError("your ffmpeg can't put captions into a video: it was built without that part (libass). "
                         "On a Mac, run brew install ffmpeg-full, then brew link --overwrite --force ffmpeg-full. "
                         "On Windows, run winget install Gyan.FFmpeg. Open a new terminal and run again. "
                         "Or add --no-video to make only the voiceovers and captions.")

    client = TimbreClient()
    out = args.out
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    rows, billable = [], 0
    try:
        for video in batch["render"]:
            row, chars = make_short(video, batch, client, manifest, out, args.video)
            rows.append(row)
            billable += chars
            shown = row.get("video") or row.get("voiceover") or "-"
            print(f"  {row['id']:<16} {row['length']:>3}s  speed {row['speed']:<4}  speech {row['speech_seconds']:>5.1f}s"
                  f"  {row['status']:<28} {shown}")
    finally:  # keep what was voiced, so a re-run after an error doesn't pay again
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    fields = ["id", "length", "speed", "speech_seconds", "audio_seconds", "video_seconds", "status",
              "voiceover", "captions", "video"]
    with open(out / "summary.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: r.get(k, "") for k in fields} for r in rows)
    made = sum(1 for r in rows if r["voiceover"])
    try:
        shown = os.path.relpath(out)  # short and readable when the folder is under this one
    except ValueError:  # on another drive (Windows)
        shown = str(out)
    if shown.startswith(".."):
        shown = str(out)
    kind = "video(s)" if args.video else "voiceover(s)"
    print(f"Saved {made} of {len(rows)} {kind} and summary.csv to {shown}. Billable characters: {billable}")
    if made < len(rows):
        raise ValueError("Some scripts are too long for their slot, even spoken faster. "
                         "See the line(s) above for how much to cut, then run again (finished videos are not paid for twice).")


if __name__ == "__main__":
    run(main)
