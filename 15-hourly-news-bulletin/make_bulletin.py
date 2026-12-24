"""Turn a news wire JSON feed into an hourly Hindi radio bulletin that fits its slot to the frame.

Usage:
    python3 make_bulletin.py --feed wire_feed.json --time 18:00 --out out/bulletin
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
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

AUDIO = AudioConfig(sample_rate=48000)  # broadcast playout runs at 48 kHz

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


# --- Timing plan -------------------------------------------------------------------------------
SECONDS_PER_CHAR = 0.08          # plans a little long (live Hindi ran 0.075); the fill step uses the spare
CHARS_PER_WORD = 5.5             # Hindi news copy, spaces included
OPEN_SECONDS, CLOSE_SECONDS = 18, 7
MIN_GAP, MAX_GAP = 0.4, 1.2      # silence between pieces, flexed to fill the slot
SAFETY = 0.06                    # plan 6% short so the read lands under the slot, not over
MAX_RETAKES = 3                  # faster re-renders before a story is dropped
SHAPES = {                       # seconds a story of each kind takes on air
    True: {"lead": 8, "voicer": 24},   # anchor lead-in, then the reporter's piece
    False: {"lead": 15},               # copy story: the anchor reads it alone
}

HOURS = ["बारह", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ", "दस", "ग्यारह"]


def spoken_time(hour: int) -> str:
    """18 -> 'शाम के छह बजे', the way a Hindi presenter says the hour."""
    part = "रात" if hour < 4 else "सुबह" if hour < 12 else "दोपहर" if hour < 16 else "शाम" if hour < 20 else "रात"
    return f"{part} के {HOURS[hour % 12]} बजे"


def plan_running_order(feed: dict) -> tuple[list[dict], list[dict]]:
    """Pick stories by wire priority until the slot is full; give each a character target."""
    budget = feed["slot_seconds"] * (1 - SAFETY) - OPEN_SECONDS - CLOSE_SECONDS
    items = sorted(feed["items"], key=lambda i: i["priority"])  # stable: feed order breaks ties
    chosen, held, used = [], [], 0.0
    for item in items:
        shape = SHAPES[bool(item.get("voicer"))]
        cost = sum(shape.values()) + MIN_GAP * len(shape)
        if used + cost <= budget:
            chosen.append({**item, "shape": dict(shape)})
            used += cost
        else:
            held.append(item)
    if not chosen:
        raise ValueError(f"No story fits a {feed['slot_seconds']} s slot. Raise slot_seconds.")
    stretch = budget / used  # share the spare seconds across the stories we kept
    for story in chosen:
        story["targets"] = {part: round(sec * stretch / SECONDS_PER_CHAR) for part, sec in story["shape"].items()}
    return chosen, held


# --- Evon: rewrite wire copy for the ear ---------------------------------------------------------
PROMPT = (
    "You write the hourly Hindi news bulletin for an Indian FM station. Rewrite the English wire story "
    "below as spoken Hindi for radio: short sentences, everyday Hindustani words, numbers as digits, "
    "the most important fact first. Use only facts in the wire story; never add a name, number or quote. "
    "Do not read out the wire dateline or date line; name the place naturally inside a sentence. "
    "Hit the character counts closely, because the bulletin must fit its slot. "
    "Keep every number's meaning exactly as the wire states it. "
    "Do not use angle brackets, emoji or a sign-off. Reply with JSON only, with these keys:\n"
    '"place": the dateline city written in Hindi;\n'
    '"headline": one line for the top-of-bulletin headlines, at most 70 characters;\n'
    '"lead": what the anchor reads, about {lead_words} words ({lead} characters){voicer_rule}'
)
VOICER_RULE = (
    ' (the top line only);\n'
    '"voicer": what the reporter in {city} reads next, about {voicer_words} words ({voicer} characters). It must not repeat '
    'any sentence or phrase from the lead; it adds the detail the lead left out.'
)
COPY_RULE = ' (the whole story; the anchor reads it alone);\n"voicer": "".'


def wire_key(story: dict) -> str:
    """Cache key: changes when the wire copy or the length target changes."""
    raw = json.dumps([story["body"], story["targets"], bool(story.get("voicer"))], ensure_ascii=False)
    return f"{story['id']}:{hashlib.sha256(raw.encode()).hexdigest()[:10]}"


def wire_copy(story: dict) -> str:
    """Saved with each script. Changes when the wire copy changes, but not when only the length target does."""
    raw = json.dumps([story["body"], bool(story.get("voicer"))], ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:10]


def last_saved(story: dict, scripts: dict) -> tuple[str, dict]:
    """The newest saved script for this wire copy, whatever its length target was, and its key. An editor's correction
    is in the newest one, so an older script never comes back in its place."""
    saved = [(key, s) for key, s in scripts.items() if key == wire_key(story)
             or key.startswith(f"{story['id']}:") and s.get("wire") == wire_copy(story)]
    return saved[-1] if saved else ("", {})


def fits_as_fill(story: dict, scripts: dict) -> dict | None:
    """The newest saved script of a fill story, with any correction made to it, if it still fits the spare time."""
    script, want = last_saved(story, scripts)[1], sum(story["targets"].values())
    same_shape = script and bool(script["voicer"]) == bool(story["voicer"])
    return script if same_shape and 0.8 * want <= len(script["lead"]) + len(script["voicer"]) <= 1.2 * want else None


def reuse_scripts(stories: list[dict], scripts: dict) -> dict[str, dict]:
    """A new story in the feed changes the length target of every other story. Their saved scripts are kept when all
    the stories together still come within 5% of the target, so Evon isn't paid to write them again."""
    def size(script: dict) -> int:
        return len(script["lead"]) + len(script["voicer"])

    def off(story: dict) -> int:
        return abs(size(reuse[story["id"]]) - sum(story["targets"].values()))

    reuse, exact = {}, 0
    for story in stories:
        want = sum(story["targets"].values())
        key, script = last_saved(story, scripts)
        if key == wire_key(story):
            exact += size(script) - want
        elif script and 0.8 * want <= size(script) <= 1.2 * want:  # the same rule as a new script (see write_story)
            reuse[story["id"]] = script
    room = 0.05 * sum(sum(s["targets"].values()) for s in stories)
    while reuse:
        ours = [s for s in stories if s["id"] in reuse]
        if abs(exact + sum(size(reuse[s["id"]]) - sum(s["targets"].values()) for s in ours)) <= room:
            break
        del reuse[max(ours, key=off)["id"]]  # the one furthest from its target is written again
    return reuse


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


def write_story(llm, story: dict, usage: dict) -> dict:
    """Ask Evon for headline, lead and voicer. Checks shape and length, retries once."""
    targets = story["targets"]
    words = {f"{part}_words": round(chars / CHARS_PER_WORD) for part, chars in targets.items()}  # LLMs count words better
    rule = VOICER_RULE.format(city=story["dateline"], **targets, **words) if story.get("voicer") else COPY_RULE
    system = PROMPT.format(lead=targets["lead"], lead_words=words["lead_words"], voicer_rule=rule)
    want = sum(targets.values())
    note, problem, best = "", "", None
    for _ in range(2):
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.3,
                **thinking_off(),  # Evon thinks by default; rewriting one story does not need it
                response_format={"type": "json_object"},  # without it Evon sometimes ends the JSON early
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": story["body"] + note}],
            )
        except Exception as err:  # openai errors: print one Error: line, not a traceback
            if type(err).__module__.startswith("openai"):
                raise ValueError(f"Evon request for {story['id']} failed: {err}") from None
            raise
        usage["calls"] += 1
        usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
        reply = response.choices[0].message.content or ""
        match = re.search(r"\{.*\}", reply, re.S)
        try:
            script = json.loads(match.group(0)) if match else {}
        except json.JSONDecodeError:
            script = {}
        script = {k: str(script.get(k, "")).strip() for k in ("place", "headline", "lead", "voicer")}
        got = len(script["lead"]) + len(script["voicer"])
        if not script["place"] or not script["headline"] or not script["lead"] or (story.get("voicer") and not script["voicer"]):
            problem = "reply was missing a part"
        elif script["voicer"] and script["lead"][:25] in script["voicer"]:
            problem = "the voicer repeated the lead"
        elif "<" in "".join(script.values()) or ">" in "".join(script.values()):
            problem = "reply contained angle brackets"  # a made-up tag would be read out or dropped
        elif not 0.8 * want <= got <= 1.2 * want:
            problem = f"reply was {got} characters, wanted about {want}"
            # Length is a soft rule: the fit step absorbs it, so keep the closer of the two replies.
            if best is None or abs(got - want) < abs(len(best["lead"]) + len(best["voicer"]) - want):
                best = script
        else:
            return script
        note = f"\n\n(Your last reply was rejected: {problem}. Follow the rules exactly.)"
    if best is not None:
        return best
    raise ValueError(f"Evon could not write {story['id']}: {problem}. Edit it in scripts.json by hand.")


# --- Audio helpers --------------------------------------------------------------------------------
def read_wav(data: bytes):
    with wave.open(io.BytesIO(data)) as w:
        return w.getparams(), w.readframes(w.getnframes())


def frame_bytes(params) -> int:
    return params.sampwidth * params.nchannels


def seconds_of(params, frames: bytes) -> float:
    return len(frames) / frame_bytes(params) / params.framerate


def write_wav(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--feed", type=Path, default=HERE / "wire_feed.json")
    parser.add_argument("--time", help="bulletin hour as HH:00 (default: the next top of the hour)")
    parser.add_argument("--scripts", type=Path, help="reuse saved Evon scripts from this file, skip the LLM")
    parser.add_argument("--out", type=Path, default=HERE / "out/bulletin")
    args = parser.parse_args()

    hour = int(args.time.split(":")[0]) if args.time else (dt.datetime.now() + dt.timedelta(hours=1)).hour
    stamp = f"{hour:02d}00"
    for old in (f"bulletin_{stamp}.wav", f"cue_sheet_{stamp}.csv", f"running_order_{stamp}.json"):
        (args.out / old).unlink(missing_ok=True)  # never leave yesterday's bulletin for this hour on air
    feed = json.loads(args.feed.read_text(encoding="utf-8"))  # after the delete, so a broken feed can't keep the old one
    station, slot = feed["station"], float(feed["slot_seconds"])
    stories, held = plan_running_order(feed)
    reporters, voicers = feed["reporters"], 0

    # 1. Scripts: from the cache, a saved file (--scripts), or Evon.
    cache_path = args.out / "scripts.json"
    source = args.scripts or cache_path
    scripts = json.loads(source.read_text(encoding="utf-8")) if source.exists() else {}
    usage = {"calls": 0, "tokens": 0}
    llm = None

    def script_for(story: dict, required: bool = True) -> dict | None:
        nonlocal llm
        key = wire_key(story)
        if key in scripts and (args.scripts or last_saved(story, scripts)[0] == key):
            return scripts[key]
        if args.scripts:
            if required:
                raise ValueError(f"{story['id']} is not in {args.scripts}. Run without --scripts to write it.")
            return None
        if llm is None:
            TimbreClient()  # if GNANI_API_KEY is missing, say so first: every step needs it
            llm_key = llm_api_key()
            missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if llm_key else ["LLM_API_KEY"])
            if missing:
                raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --scripts to reuse saved scripts.")
            import logging

            from openai import OpenAI  # any OpenAI-compatible endpoint serving Evon

            logging.getLogger("httpx").setLevel(logging.WARNING)  # keep request URLs out of the log
            llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key,
                     max_retries=6)  # backs off and retries 429 "one request at a time" and 5xx
        new = {**write_story(llm, story, usage), "wire": wire_copy(story)}
        scripts.pop(key, None)  # so the new script goes to the end of the file: the last one is the one in use
        scripts[key] = new
        args.out.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(scripts, ensure_ascii=False, indent=2), encoding="utf-8")
        return scripts[key]

    def story_pieces(story: dict) -> list[dict]:
        """Anchor lead, plus the reporter's voicer with a sign-off. Tags checked before any request."""
        nonlocal voicers
        script, place = story["script"], story["script"]["place"]
        lead = script["lead"] + (f" {place} से ये रिपोर्ट।" if story.get("voicer") else "")  # the hand-over
        pieces = [{"story": story["id"], "role": "anchor", "voice": feed["anchor"], "text": lead}]
        if story.get("voicer"):
            reporter = reporters[voicers % len(reporters)]
            voicers += 1
            pieces.append({"story": story["id"], "role": "reporter", "voice": reporter,
                           "text": f"{script['voicer']} {station}, {place}।"})  # the sign-off
        for piece in pieces:
            check_tags(piece["text"])
        return pieces

    reuse = reuse_scripts(stories, scripts)
    for story in stories:
        story["script"] = reuse.get(story["id"]) or script_for(story)

    # 2. Build the pieces in running order: headlines, stories, close.
    top = stories[:3]
    pieces = [{"story": "open", "role": "anchor", "voice": feed["anchor"], "text":
               f"नमस्कार, {spoken_time(hour)} हैं, आप सुन रहे हैं {station}। <pauses> मुख्य समाचार। "
               + " ".join(s["script"]["headline"].rstrip("।.") + "।" for s in top)}]
    for story in stories:
        pieces += story_pieces(story)
    close = {"story": "close", "role": "anchor", "voice": feed["anchor"], "text":
             f"ये थे अब तक के समाचार। अगला बुलेटिन {spoken_time((hour + 1) % 24)}। सुनते रहिए {station}।"}
    check_tags(pieces[0]["text"])
    check_tags(close["text"])
    pieces.append(close)

    # 3. Render every piece once at normal speed.
    client = TimbreClient()
    billable, retakes, params = 0, 0, None

    def render(piece: dict, speed: float | None = None) -> None:
        """Render one piece, or reuse it from out/audio if the same text was voiced in an earlier hour."""
        nonlocal billable, params
        raw = json.dumps([piece["text"], piece["voice"], feed["language"], speed or 1.0, MODEL, AUDIO], ensure_ascii=False)
        cached = args.out / "audio" / f"{hashlib.sha256(raw.encode()).hexdigest()[:16]}.wav"
        if cached.exists():
            audio, piece["cached"] = cached.read_bytes(), True
        else:
            audio = client.synthesize(piece["text"], voice=piece["voice"], model=MODEL, language=feed["language"],
                                      speed=speed, audio_config=AUDIO, output_file=cached)
            billable += len(piece["text"])
            piece["cached"] = False
        p, frames = read_wav(audio)
        params = params or p
        piece.update(frames=frames, seconds=seconds_of(p, frames), speed=speed or 1.0)

    def render_all(new: list[dict], fill: bool = False) -> None:
        for piece in new:
            render(piece)
            print(f"  {'+' if fill else pieces.index(piece) + 1:>2} {piece['story']:<22} {piece['voice']:<8} "
                  f"{piece['seconds']:>5.1f}s{' (reused)' if piece['cached'] else ''}  {piece['text'][:34]}")

    def spoken() -> float:
        return sum(p["seconds"] for p in pieces) + MIN_GAP * (len(pieces) - 1)

    render_all(pieces)

    # 4. Under: fill the spare time with the next held story, written to fit what is left.
    while held:
        spare = slot * (1 - SAFETY / 2) - spoken() - MIN_GAP * 2
        story = held[0]
        shape = SHAPES[bool(story.get("voicer"))] if spare >= sum(SHAPES[True].values()) + 4 else {"lead": min(15, spare)}
        if shape["lead"] < 6:  # not enough room for a story worth hearing
            break
        story = {**story, "voicer": "voicer" in shape, "shape": shape,
                 "targets": {part: round(sec / SECONDS_PER_CHAR) for part, sec in shape.items()}}
        story["script"] = (None if args.scripts else fits_as_fill(story, scripts)) or script_for(story, required=False)
        if story["script"] is None:  # --scripts file has no fill story: keep the pad
            break
        held.pop(0)
        stories.append(story)
        new = story_pieces(story)
        pieces[-1:-1] = new  # just before the close
        render_all(new, fill=True)
        print(f"     filled {spare:.1f}s with {story['id']}")

    # 5. Over: speed up the longest pieces, then drop the lowest-priority story.
    while spoken() > slot:
        over = spoken() - slot
        candidates = [p for p in pieces if p["story"] not in ("open", "close") and p["speed"] < SPEEDS[-1]]
        if retakes < MAX_RETAKES and candidates:
            piece = max(candidates, key=lambda p: p["seconds"])
            render(piece, SPEEDS[-1])
            retakes += 1
            print(f"     retake {piece['story']:<15} speed {piece['speed']:<4} -> {piece['seconds']:.1f}s")
        else:
            droppable = stories[3:]  # the top three are already in the headlines
            if not droppable:
                raise ValueError(f"The bulletin is {over:.1f} s over even at max speed. Raise slot_seconds or cut the wire copy.")
            drop = max(reversed(droppable), key=lambda s: s["priority"])  # lowest priority, latest in the feed
            stories.remove(drop)
            held.insert(0, drop)
            pieces = [p for p in pieces if p["story"] != drop["id"]]
            print(f"     dropped {drop['id']} to fit the slot")

    # 6. Back-time: spare time goes into the gaps first, then into a pad before the close,
    # so the close always ends exactly on the slot.
    rate, fb = params.framerate, frame_bytes(params)
    target_frames = round(slot * rate)
    speech_frames = sum(len(p["frames"]) // fb for p in pieces)
    gaps = len(pieces) - 2  # every join except the one before the close
    gap = min(MAX_GAP, max(MIN_GAP, (slot - speech_frames / rate - MIN_GAP) / gaps))
    gap_frames = round(gap * rate)
    pad_frames = target_frames - speech_frames - gap_frames * gaps

    cue, chunks, at = [], [], 0
    for n, piece in enumerate(pieces):
        if n == len(pieces) - 1:
            cue.append({"start": round(at / rate, 2), "end": round((at + pad_frames) / rate, 2), "story": "back-time pad",
                        "role": "music bed", "voice": "", "speed": "", "text": ""})
            chunks.append(b"\x00" * pad_frames * fb)
            at += pad_frames
        elif n:
            chunks.append(b"\x00" * gap_frames * fb)
            at += gap_frames
        length = len(piece["frames"]) // fb
        cue.append({"start": round(at / rate, 2), "end": round((at + length) / rate, 2), "story": piece["story"],
                    "role": piece["role"], "voice": piece["voice"], "speed": piece["speed"], "text": piece["text"]})
        chunks.append(piece["frames"])
        at += length
    assert at == target_frames

    args.out.mkdir(parents=True, exist_ok=True)
    write_wav(args.out / f"bulletin_{stamp}.wav", params, b"".join(chunks))
    with open(args.out / f"cue_sheet_{stamp}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(cue[0]))
        writer.writeheader()
        writer.writerows(cue)
    pad = pad_frames / rate
    status = "fits" if pad <= 8 else f"short: {pad:.0f} s of pad, add a story or a promo"
    (args.out / f"running_order_{stamp}.json").write_text(json.dumps({
        "station": station, "hour": f"{hour:02d}:00", "slot_seconds": slot, "seconds": at / rate,
        "gap_seconds": round(gap_frames / rate, 2), "back_time_pad_seconds": round(pad, 2), "status": status,
        "stories": [s["id"] for s in stories], "held_for_next_hour": [s["id"] for s in held],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"  {len(stories)} stories on air, held: {', '.join(s['id'] for s in held) or 'none'}")
    print(f"  {at / rate:.2f}s / {slot:.0f}s  gaps {gap_frames / rate:.2f}s  back-time pad {pad:.2f}s  {status}")
    print(f"Saved bulletin_{stamp}.wav and its cue sheet to {args.out}. Billable characters: {billable}"
          f" (retakes: {retakes}). Evon: {usage['calls']} calls, {usage['tokens']} tokens")


if __name__ == "__main__":
    run(main)
