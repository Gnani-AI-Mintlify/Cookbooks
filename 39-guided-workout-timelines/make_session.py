"""Voice a guided workout or meditation session with Timbre 3, with every cue, countdown and breath starting on its exact second.

Run it on the sample session:
    python3 make_session.py --session session.json --out out/session
"""

from __future__ import annotations

import argparse
import hashlib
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
TIME_RE = re.compile(r"^(\d+):([0-5]\d(?:\.\d+)?)$")

# ---------------------------------------------------------------------------
# Settings. The voice, language and default speed are in session.json, not here.
# ---------------------------------------------------------------------------

# The one audio setting to change: 24 kHz is clear speech, and small enough for a phone app to ship
# many sessions. Use 16000 for smaller files. Clips are cached per rate, so a change voices them again.
# The output is always 16-bit mono WAV: read_samples() and write_wav() expect it.
RATE = 24000
AUDIO = AudioConfig(sample_rate=RATE)

# Timing
SECONDS_PER_CHAR = 0.08  # Hindi speech, about; used to catch a cue that can't fit before anything is paid
PAUSE_SECONDS = 0.5  # what one <pauses> adds to that estimate
ESTIMATE_SLACK = 0.5  # stop before paying only if the estimate runs this many seconds past the gap
SPEED_MARGIN = 1.03  # a faster take must be 3% faster than the exact ratio, since takes vary in length
GUARD = 0.2  # seconds of quiet a cue leaves before the next one starts
EDGE = 0.03  # seconds of quiet kept before and after the speech, so no sound is clipped

# Cutting and loudness
QUIET = 0.004  # a 10 ms window below this share of the clip's peak energy is quiet (about 24 dB below)
SHORT_WORDS = 2  # untagged lines of up to this many words get the REPEAT_GAP cut (see trim)
REPEAT_GAP = 0.8  # in those short lines, speech after this much silence is dropped
LEVEL = 3500  # every cue is set to the same loudness, so a countdown is as clear as a long instruction
VOICED = 0.1  # windows above this share of the peak energy count as speech when measuring loudness
PEAK = 30000  # no sample goes above this after levelling (16-bit audio tops out at 32767)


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
# Reading the session: every cue becomes one or more timed lines
# ---------------------------------------------------------------------------

def to_seconds(value, where: str) -> float:
    """'1:05' or '0:12.5' -> seconds."""
    match = TIME_RE.match(value.strip()) if isinstance(value, str) else None
    if not match:
        raise ValueError(f'{where}: "at" must be a time in minutes and seconds, like "1:05" or "0:12.5", '
                         f"not {value!r}.")
    return int(match[1]) * 60 + float(match[2])


def clock(seconds: float) -> str:
    """75.0 -> '1:15', 75.5 -> '1:15.5'."""
    m, s = divmod(round(seconds, 1), 60)
    return f"{int(m)}:{int(s):02d}" + (f".{round(s % 1 * 10)}" if s % 1 else "")


def spoken_seconds(text: str) -> float:
    """A rough length of the speech, from the characters (tags take no time, except <pauses>)."""
    words = TAG_RE.sub("", text)
    return len(" ".join(words.split())) * SECONDS_PER_CHAR + text.count("<pauses>") * PAUSE_SECONDS


def whole_number(value, low: int, high: int, what: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{what} must be a whole number from {low} to {high}, without quotes.")
    return value


def expand(cue: dict, n: int, at: float, say: dict) -> list[dict]:
    """One cue from the file -> the lines it speaks, each with its own start time."""
    kinds = [k for k in ("say", "countdown", "breathe") if k in cue]
    if len(kinds) != 1:
        raise ValueError(f'Cue {n} (at {clock(at)}) needs exactly one of "say", "countdown" or "breathe".')
    kind = kinds[0]
    if kind == "say":
        text = cue["say"]
        if not isinstance(text, str) or not TAG_RE.sub("", text).strip():
            raise ValueError(f'Cue {n} (at {clock(at)}) has no words to say.')
        return [{"at": at, "kind": "say", "text": text.strip()}]
    if kind == "countdown":
        numbers = say["numbers"]
        count = whole_number(cue["countdown"], 1, len(numbers), f'Cue {n} (at {clock(at)}): "countdown"')
        every = cue.get("every", 1)
        if isinstance(every, bool) or not isinstance(every, (int, float)) or not 0.5 <= every <= 5:
            raise ValueError(f'Cue {n} (at {clock(at)}): "every" must be a number of seconds from 0.5 to 5.')
        return [{"at": at + i * every, "kind": "countdown", "text": numbers[count - 1 - i]} for i in range(count)]
    b = cue["breathe"]
    where = f'Cue {n} (at {clock(at)}): "breathe"'
    breath_in = whole_number(b["in"], 1, 20, f'{where} "in"')
    hold = whole_number(b.get("hold", 0), 0, 20, f'{where} "hold"')
    breath_out = whole_number(b["out"], 1, 20, f'{where} "out"')
    rounds = whole_number(b.get("rounds", 1), 1, 20, f'{where} "rounds"')
    lines, t = [], at
    for _ in range(rounds):
        lines.append({"at": t, "kind": "breathe", "text": say["breathe_in"]})
        if hold:
            lines.append({"at": t + breath_in, "kind": "breathe", "text": say["hold"]})
        lines.append({"at": t + breath_in + hold, "kind": "breathe", "text": say["breathe_out"]})
        t += breath_in + hold + breath_out
    lines[-1]["block_end"] = t  # the breathing needs the whole last "out", not just the words
    return lines


def load_session(path: Path) -> dict:
    """Read session.json, expand it into timed lines and check everything before the first paid request."""
    session = json.loads(path.read_text(encoding="utf-8-sig"))  # -sig: Notepad can add a BOM
    check_voice(session["voice"], "voice")
    if not isinstance(session["language"], str) or not re.match(r"^[a-z]{2}-[A-Z]{2}$", session["language"]):
        raise ValueError(f'"language" in {path.name} must be a language code like "hi-IN".')
    length = to_seconds(session["length"], f'"length" in {path.name}')
    speed = session.get("speed")
    if speed is not None and (isinstance(speed, bool) or not isinstance(speed, (int, float))
                              or speed not in SPEEDS):
        raise ValueError(f'"speed" in {path.name} must be 0.8, 1.0 or 1.2, without quotes, '
                         "or left out for normal speed.")
    say = session["say"]
    if not isinstance(say["numbers"], list) or not say["numbers"] or \
            not all(isinstance(x, str) and x.strip() for x in say["numbers"]):
        raise ValueError(f'"numbers" in "say" must be a list of number words, starting from one, like ["एक", "दो"].')
    for key in ("breathe_in", "hold", "breathe_out"):
        if not isinstance(say[key], str) or not TAG_RE.sub("", say[key]).strip():
            raise ValueError(f'"{key}" in "say" can\'t be empty.')
    cues = session["cues"]
    if not isinstance(cues, list) or not cues:
        raise ValueError(f"{path.name} has no cues.")

    lines, previous = [], None
    for n, cue in enumerate(cues, start=1):
        at = to_seconds(cue["at"], f"Cue {n}")
        if previous is not None and at <= previous:
            raise ValueError(f"Cue {n} at {clock(at)} is not after the cue above it at {clock(previous)}. "
                             "List the cues in time order, each at a different time.")
        new = expand(cue, n, at, say)
        last = new[-1].get("block_end", new[-1]["at"])
        if lines and lines[-1].get("block_end", 0) > at:
            raise ValueError(f"The breathing before cue {n} runs to {clock(lines[-1]['block_end'])}, "
                             f"past cue {n} at {clock(at)}. Use fewer rounds or move cue {n} later.")
        if lines and lines[-1]["kind"] == "countdown" and lines[-1]["at"] >= at:
            raise ValueError(f"The countdown before cue {n} runs to {clock(lines[-1]['at'])}, "
                             f"past cue {n} at {clock(at)}. Move cue {n} later.")
        if (last > length) if "block_end" in new[-1] else (last >= length):
            raise ValueError(f"Cue {n} at {clock(at)} runs to {clock(last)}, past the end of the session "
                             f'("length": "{session["length"]}"). Make "length" longer.')
        lines += new
        previous = at

    for i, line in enumerate(lines):
        check_tags(line["text"])
        # Always > 0: the order, countdown, breathing and length checks above rule out two lines at once.
        line["slot"] = (lines[i + 1]["at"] if i + 1 < len(lines) else length) - line["at"]
        need = spoken_seconds(line["text"]) / SPEEDS[-1]
        if need > line["slot"] + ESTIMATE_SLACK:
            raise ValueError(f"The line at {clock(line['at'])} ({TAG_RE.sub('', line['text']).strip()[:40]!r}) "
                             f"needs about {need:.1f} s even at the fastest speed, but the next line starts "
                             f"{line['slot']:.1f} s later. Shorten the words or move the next cue later.")
    session["lines"], session["length_s"] = lines, length
    return session


# ---------------------------------------------------------------------------
# Audio: cut each clip to its speech, so the speech (not the clip) starts on time
# ---------------------------------------------------------------------------

def read_samples(path: Path) -> array:
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1 or w.getframerate() != RATE:
            raise ValueError(f"{path.name} is not 16-bit mono {RATE} Hz. Delete {path.parent} and run again.")
        frames = w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames[:len(frames) - len(frames) % 2])
    return samples


def write_wav(path: Path, samples: array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples.tobytes())


def energies(samples: array) -> list[float]:
    win = RATE // 100  # 10 ms windows
    return [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]


def trim(samples: array, short: bool) -> array:
    """Keep just the speech, with EDGE of quiet on each side.

    Timbre puts some silence before the first word, so a clip placed at 0:16 would be heard a
    little after 0:16. Cutting it makes the first sound land on the second. A one- or two-word
    request (a countdown number, "रोकिए") can also come back with the words said twice, about
    1.5 s apart, so for those (short=True) speech after REPEAT_GAP of silence is dropped. Other
    lines keep everything: an <exhales> or <sigh> leaves a real gap before the words.
    "Quiet" is relative to the clip's own loudest moment.
    """
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples
    floor = max(energy) * QUIET
    loud = [k for k, e in enumerate(energy) if e > floor]
    end = loud[-1]
    if short:
        end = loud[0]
        for k in loud[1:]:
            if k - end > REPEAT_GAP * 100:
                break
            end = k
    win, keep = RATE // 100, int(EDGE * RATE)
    return samples[max(0, loud[0] * win - keep):min(len(samples), (end + 1) * win + keep)]


def level(samples: array) -> array:
    """Scale to LEVEL, measured on the voiced part only, without clipping."""
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples
    voiced = [e for e in energy if e > max(energy) * VOICED]
    gain = LEVEL / (sum(voiced) / len(voiced)) ** 0.5
    gain = min(gain, PEAK / (max(abs(s) for s in samples) or 1))
    return array("h", (max(-32767, min(32767, int(s * gain))) for s in samples))


# ---------------------------------------------------------------------------
# Timbre: one request per different phrase, reused wherever it is said again
# ---------------------------------------------------------------------------

def voice_phrase(client: TimbreClient | None, manifest: dict, clips: Path, text: str, session: dict,
                 speed: float | None) -> tuple[Path, int, TimbreClient | None]:
    """The clip for this text at this speed. Returns (file, billable characters, client)."""
    entry = {"text": text, "voice": session["voice"], "language": session["language"], "speed": speed,
             "rate": RATE}  # a new RATE, voice, language or speed is a new clip
    name = hashlib.sha1(json.dumps(entry, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:10] + ".wav"
    path = clips / name
    if manifest.get(name) == entry and path.exists():
        return path, 0, client  # voiced on an earlier run: free
    client = client or TimbreClient()
    client.synthesize(text, voice=session["voice"], model=MODEL, language=session["language"], speed=speed,
                      audio_config=AUDIO, output_file=path)
    manifest[name] = entry
    return path, len(text), client


def fit_phrases(session: dict, out: Path) -> tuple[dict, int]:
    """Voice every different phrase once; if it is too long for its shortest gap, voice it once more, faster."""
    clips, base = out / "clips", session.get("speed")
    manifest_path = clips / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    slots: dict[str, float] = {}
    for line in session["lines"]:
        slots[line["text"]] = min(slots.get(line["text"], 1e9), line["slot"])
    phrases, billable, client = {}, 0, None
    try:
        for text, slot in slots.items():
            # A tag like <exhales> is a sound with a gap after it, so a tagged line is never cut short.
            short = len(text.split()) <= SHORT_WORDS and not TAG_RE.search(text)
            path, chars, client = voice_phrase(client, manifest, clips, text, session, base)
            billable += chars
            samples, speed = level(trim(read_samples(path), short)), base
            room = slot - GUARD
            if len(samples) / RATE > room and (base or 1.0) < SPEEDS[-1]:
                need = (base or 1.0) * len(samples) / RATE / room * SPEED_MARGIN
                faster = next((s for s in SPEEDS if s >= need), SPEEDS[-1])
                new_path, chars, client = voice_phrase(client, manifest, clips, text, session, faster)
                billable += chars  # the faster take is billed too
                new = level(trim(read_samples(new_path), short))
                # Every take varies a little, so a slightly faster one isn't always shorter: keep the shorter.
                if len(new) < len(samples):
                    path, samples, speed = new_path, new, faster
            phrases[text] = {"samples": samples, "speed": speed or 1.0, "file": f"clips/{path.name}"}
    finally:  # keep what was voiced, so a re-run after an error doesn't pay again
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return phrases, billable


# ---------------------------------------------------------------------------
# The timeline: silence for the whole session, each line placed at its sample
# ---------------------------------------------------------------------------

def vtt_time(seconds: float) -> str:
    m, s = divmod(seconds, 60)
    return f"{int(m // 60):02d}:{int(m % 60):02d}:{s:06.3f}"


def build(session: dict, phrases: dict, out: Path) -> list[dict]:
    lines = session["lines"]
    ends = [line["at"] + len(phrases[line["text"]]["samples"]) / RATE - EDGE for line in lines]
    total = max(session["length_s"], max(ends) + EDGE)
    track = array("i", bytes(4 * int(total * RATE + 1)))  # 32-bit while mixing, so an overlap can't wrap round
    sheet = []
    for i, line in enumerate(lines):
        clip = phrases[line["text"]]
        start = round(line["at"] * RATE) - int(EDGE * RATE)  # the EDGE of quiet goes just before the second
        samples = clip["samples"][max(0, -start):]
        start = max(0, start)
        for j, s in enumerate(samples):
            track[start + j] += s
        over = ends[i] - (line["at"] + line["slot"])
        sheet.append({"n": i + 1, "at": round(line["at"], 2), "time": clock(line["at"]), "kind": line["kind"],
                      "text": " ".join(TAG_RE.sub("", line["text"]).split()), "spoken": line["text"],
                      "speech_ends": round(ends[i], 2), "next_at": round(line["at"] + line["slot"], 2),
                      "speed": clip["speed"], "clip": clip["file"], "overruns_by": round(max(0.0, over), 2)})
    mixed = array("h", (max(-32767, min(32767, s)) for s in track))
    write_wav(out / "session.wav", mixed)

    cue_file = {"title": session.get("title", ""), "voice": session["voice"], "language": session["language"],
                "length": round(total, 2), "audio": "session.wav",
                "note": "Times are seconds from the start of session.wav. Each line's speech starts at 'at'.",
                "cues": sheet}
    (out / "cues.json").write_text(json.dumps(cue_file, ensure_ascii=False, indent=2), encoding="utf-8")
    vtt = ["WEBVTT", ""]
    for c in sheet:  # on-screen text for a video player, shown until the next line starts
        vtt += [f"{vtt_time(c['at'])} --> {vtt_time(max(c['next_at'], c['speech_ends']))}", c["text"], ""]
    (out / "cues.vtt").write_text("\n".join(vtt), encoding="utf-8")
    return sheet


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--session", type=Path, default=HERE / "session.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/session")
    args = parser.parse_args()

    session = load_session(args.session)
    phrases, billable = fit_phrases(session, args.out)
    sheet = build(session, phrases, args.out)
    for c in sheet:
        flag = f"  runs {c['overruns_by']:.1f}s into the next line" if c["overruns_by"] else ""
        speed = f"x{c['speed']:<4}" if c["speed"] != 1.0 else "     "
        print(f"  {c['time']:>6}  {c['kind']:<9} {c['speech_ends'] - c['at']:>4.1f}s {speed} {c['text'][:44]}{flag}")
    try:
        shown = os.path.relpath(args.out)  # short and readable when the folder is under this one
    except ValueError:  # on another drive (Windows)
        shown = str(args.out)
    if shown.startswith(".."):
        shown = str(args.out)
    overruns = sum(1 for c in sheet if c["overruns_by"])
    length = clock(json.loads((args.out / "cues.json").read_text(encoding="utf-8"))["length"])
    print(f"Saved session.wav ({length}), cues.json and cues.vtt to {shown}. {len(sheet)} lines from "
          f"{len(phrases)} different phrases, {overruns} overrun(s). Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
