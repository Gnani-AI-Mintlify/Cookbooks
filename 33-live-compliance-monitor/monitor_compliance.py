"""Real-time compliance monitor: check a live call for required disclosures and banned phrases, and alert a supervisor.

Make the sample call once (Timbre 3 voices the agent and customer on a noisy 8 kHz line):
    python3 monitor_compliance.py make-call --call call.json --out sample_call.wav

Monitor it as if the call were happening now (opens the supervisor page at http://127.0.0.1:8770):
    python3 monitor_compliance.py monitor --audio sample_call.wav --rules rules.json --out out
"""

from __future__ import annotations

import argparse
import asyncio
import io
import json
import os
import random
import re
import threading
import time
import unicodedata
import wave
import webbrowser
from array import array
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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


def load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}.")
    return data


# ---------------------------------------------------------------------------
# make-call: render a two-channel phone call with Timbre 3 (agent left, customer right)
# ---------------------------------------------------------------------------

PHONE = AudioConfig(sample_rate=8000)  # narrowband telephony, the same rate the call is streamed at
TURN_GAP_S = 0.5  # silence between turns


def make_call(call_path: Path, out: Path, noise_db: float) -> None:
    call = load_json(call_path)
    speakers = call["speakers"]
    if len(speakers) != 2:
        raise ValueError("call.json needs exactly two speakers: the agent first (left channel), then the customer (right).")
    for line in call["lines"]:
        check_tags(line["text"])
        if line["speaker"] not in speakers:
            raise ValueError(f"Line speaker {line['speaker']!r} is not in 'speakers'.")
    for key, who in speakers.items():
        check_voice(who["voice"], f"speaker {key}")  # before the first paid request, not halfway through

    client = TimbreClient()
    language = call["language"]  # Timbre and Prisma both get this one language code
    rate = PHONE["sample_rate"]
    tracks = {name: array("h") for name in speakers}
    position, billable = int(0.5 * rate), 0
    for line in call["lines"]:
        who = speakers[line["speaker"]]
        audio = client.synthesize(line["text"], voice=who["voice"], model=MODEL, language=language,
                                  audio_config=PHONE)
        billable += len(line["text"])
        with wave.open(io.BytesIO(audio)) as w:
            if w.getframerate() != rate or w.getsampwidth() != 2:
                raise ValueError(f"Expected {rate} Hz 16-bit audio, got {w.getframerate()} Hz.")
            clip = array("h", w.readframes(w.getnframes()))
        for name, track in tracks.items():  # both channels advance together; only the speaker's has sound
            track.extend(array("h", bytes(2 * (position - len(track)))))
            track.extend(clip if name == line["speaker"] else array("h", bytes(2 * len(clip))))
        print(f"  {position / rate:5.1f}s  {who['label']:<9} {len(clip) / rate:4.1f}s  {line['text'][:48]}")
        position += len(clip) + int(TURN_GAP_S * rate)

    # A noisy line: steady hiss on both channels, so the monitor has something real to cope with.
    rng, sigma = random.Random(7), 32768 * 10 ** (noise_db / 20)
    left, right = (tracks[name] for name in speakers)
    end = position + int(1.0 * rate)
    stereo = array("h")
    for i in range(end):
        for track in (left, right):
            sample = (track[i] if i < len(track) else 0) + int(rng.gauss(0, sigma))
            stereo.append(max(-32768, min(32767, sample)))
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(stereo.tobytes())
    labels = [who["label"] for who in speakers.values()]
    print(f"Saved {out} ({end / rate:.1f} s, {rate // 1000} kHz stereo: left {labels[0]}, right {labels[1]}). "
          f"Billable characters: {billable}")


# ---------------------------------------------------------------------------
# Rules: required disclosures (with a deadline) and banned phrases
# ---------------------------------------------------------------------------

ID_RE = re.compile(r"^[a-z0-9_-]{1,32}$")  # the id is part of the alert sound's web address
MAX_GAP = 2  # words allowed between the words of a phrase ("मैं रोहित बोल रहा" matches "मैं बोल रहा")
# Danda, quotes and other punctuation. Not \W: Hindi vowel signs are not "word" characters to re.
PUNCT_RE = re.compile(r"[।॥,.?!:;\"'“”‘’()\[\]{}…/|–—-]")


def words(text: str) -> list[str]:
    """Lower-case words, with spelling variants Prisma switches between made equal."""
    text = unicodedata.normalize("NFD", text).lower()  # NFD splits फ़ into फ + dot, so the dot can go
    text = text.replace("़", "").replace("ँ", "ं")  # फ़ = फ, ँ = ं
    return PUNCT_RE.sub(" ", text).split()


def find_phrase(phrases: list[list[str]], heard: list[str]) -> int | None:
    """Index of the first phrase whose words appear in order in heard, or None.

    Each phrase word matches a heard word that starts with it, so "रिकॉर्ड" also matches
    "रिकॉर्डिंग" and "रिकॉर्डेड". Up to MAX_GAP extra words may sit between two phrase words.
    """
    for p, phrase in enumerate(phrases):
        for start, word in enumerate(heard):
            if not word.startswith(phrase[0]):
                continue
            pos, ok = start, True
            for want in phrase[1:]:
                nxt = next((j for j in range(pos + 1, min(pos + 2 + MAX_GAP, len(heard)))
                            if heard[j].startswith(want)), None)
                if nxt is None:
                    ok = False
                    break
                pos = nxt
            if ok:
                return p
    return None


def load_rules(path: Path) -> dict:
    doc = load_json(path)
    check_voice(doc["alert_voice"], "alert_voice in rules.json")
    rules = doc["rules"]
    if not isinstance(rules, list) or not rules:
        raise ValueError("rules.json needs at least one rule in 'rules'.")
    seen = set()
    for r in rules:
        rid = r["id"]
        if not isinstance(rid, str) or not ID_RE.match(rid):
            raise ValueError(f"Rule id {rid!r} must be 1 to 32 small English letters, digits, - or _ (like recording_notice).")
        if rid in seen:
            raise ValueError(f"Two rules have the id {rid!r}. Give each rule its own id.")
        seen.add(rid)
        if r["type"] not in ("required", "banned"):
            raise ValueError(f"Rule {rid!r}: 'type' must be \"required\" or \"banned\", not {r['type']!r}.")
        if not str(r["name"]).strip():
            raise ValueError(f"Rule {rid!r} has an empty 'name'.")
        phrases = r["phrases"]
        if not isinstance(phrases, list) or not phrases or not all(isinstance(p, str) and words(p) for p in phrases):
            raise ValueError(f"Rule {rid!r}: 'phrases' must be a list of one or more words or phrases in quotes.")
        r["_phrases"] = [words(p) for p in phrases]
        if not str(r["alert"]).strip():
            raise ValueError(f"Rule {rid!r} has an empty 'alert'.")
        check_tags(r["alert"])
        by_s = r.get("by_s")
        if r["type"] == "banned" and by_s is not None:
            raise ValueError(f"Rule {rid!r}: a banned phrase has no deadline, so remove 'by_s'.")
        if by_s is not None and (isinstance(by_s, bool) or not isinstance(by_s, (int, float)) or not 1 <= by_s <= 900):
            raise ValueError(f"Rule {rid!r}: 'by_s' must be a number of seconds from 1 to 900, or left out for 'by the end of the call'.")
    return doc


def clock(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{seconds % 60:04.1f}"


class Monitor:
    """Rule checks for one call, plus the ordered list of events the supervisor page replays."""

    def __init__(self, rules: list[dict], agent: str) -> None:
        self.rules, self.agent = rules, agent
        self.state = {r["id"]: {"status": "waiting" if r["type"] == "required" else "clear", "at_s": None, "heard": None}
                      for r in rules}
        self.captions: list[dict] = []
        self.alerts: list[dict] = []
        self.events: list[tuple[str, object]] = []
        self.changed = threading.Condition()
        for r in rules:
            self.emit("rule", self.rule_view(r))

    def emit(self, kind: str, data) -> None:
        with self.changed:
            self.events.append((kind, data))
            self.changed.notify_all()

    def rule_view(self, r: dict) -> dict:
        st = self.state[r["id"]]
        due = ("never" if r["type"] == "banned" else
               f"by {int(r['by_s']) // 60:02d}:{int(r['by_s']) % 60:02d}" if r.get("by_s") is not None
               else "by the end of the call")
        return {"id": r["id"], "name": r["name"], "type": r["type"], "status": st["status"], "due": due,
                "at": clock(st["at_s"]) if st["at_s"] is not None else ""}

    def caption(self, item: dict) -> None:
        """A new caption. Only the agent's side is checked against the rules."""
        hits = []
        if item["speaker"] == self.agent:
            heard = words(item["text"])
            for r in self.rules:
                p = find_phrase(r["_phrases"], heard)
                if p is not None:
                    hits.append((r, r["phrases"][p]))
        item["flags"] = [r["id"] for r, _ in hits if r["type"] == "banned"]
        self.captions.append(item)
        self.emit("caption", {**item, "clock": clock(item["call_time_s"])})
        print(f"  {clock(item['call_time_s'])}  {item['speaker']:<9} +{item['delay_s']:.1f}s  {item['text']}")
        now = item["call_time_s"] + item["delay_s"]
        for r, phrase in hits:
            st = self.state[r["id"]]
            if r["type"] == "required":
                if st["status"] not in ("waiting", "missed"):
                    continue  # already said once; once is enough
                st["status"] = "kept" if st["status"] == "waiting" else "late"
                st["at_s"], st["heard"] = item["call_time_s"], item["text"]
                self.emit("rule", self.rule_view(r))
                print(f"  {clock(item['call_time_s'])}  {st['status'].upper():<9} {r['name']}")
            else:
                if st["status"] == "clear":
                    st["status"], st["at_s"], st["heard"] = "broken", item["call_time_s"], item["text"]
                    self.emit("rule", self.rule_view(r))
                self.alert(r, "banned", now, said_at_s=item["call_time_s"], heard=item["text"], phrase=phrase)

    def deadline(self, r: dict, now: float) -> None:
        """A required disclosure's time is up (or the call ended) and it hasn't been said."""
        st = self.state[r["id"]]
        if st["status"] != "waiting":
            return
        st["status"] = "missed"
        self.emit("rule", self.rule_view(r))
        self.alert(r, "missed", now)

    def alert(self, r: dict, kind: str, now: float, said_at_s: float | None = None,
              heard: str | None = None, phrase: str | None = None) -> None:
        a = {"rule": r["id"], "name": r["name"], "kind": kind, "alerted_at_s": round(now, 2),
             "said_at_s": said_at_s, "due_s": r.get("by_s"), "heard": heard, "phrase": phrase,
             "message": r["alert"]}
        self.alerts.append(a)
        self.emit("alert", {**a, "clock": clock(now)})
        detail = f'heard "{phrase}"' if kind == "banned" else (
            f"due {self.rule_view(r)['due']}")
        print(f"  {clock(now)}  {'ALERT':<9} {kind}: {r['name']} ({detail})")

    def set_status(self, text: str) -> None:
        self.emit("status", text)


# ---------------------------------------------------------------------------
# Spoken alerts: Timbre 3 voices each rule's alert once, then the clips are reused
# ---------------------------------------------------------------------------

ALERT_AUDIO = AudioConfig(sample_rate=24000)  # played in a browser at the supervisor's desk: clear and small


def prepare_alert_audio(doc: dict, folder: Path) -> tuple[int, int, int]:
    """Render each rule's alert with Timbre 3, skipping clips already made with the same text and voice."""
    folder.mkdir(parents=True, exist_ok=True)
    manifest_path = folder / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    client, rendered, reused, billable = None, 0, 0, 0
    for r in doc["rules"]:
        want = {"text": r["alert"], "voice": doc["alert_voice"], "language": doc.get("alert_language", "hi-IN"),
                "dry_run": bool(os.getenv("TIMBRE_DRY_RUN"))}  # a pretend beep is never reused on a real run
        wav = folder / f"{r['id']}.wav"
        if manifest.get(r["id"]) == want and wav.exists():
            reused += 1
            continue
        client = client or TimbreClient()
        audio = client.synthesize(r["alert"], voice=want["voice"], language=want["language"], model=MODEL,
                                  audio_config=ALERT_AUDIO, output_file=wav)
        with wave.open(io.BytesIO(audio)) as w:
            if w.getnframes() == 0:
                raise ValueError(f"The spoken alert for {r['id']!r} came back empty. Run it again.")
        manifest[r["id"]] = want
        billable += len(r["alert"])
        rendered += 1
        # Saved after every clip, so a run stopped halfway doesn't pay for the same clips again.
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return rendered, reused, billable


# ---------------------------------------------------------------------------
# monitor: one Prisma realtime session per channel, rules checked on every agent caption
# ---------------------------------------------------------------------------

STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_SAMPLES = 512  # Prisma wants 1,024-byte frames: 512 samples of 16-bit mono PCM
STREAM_RATES = (8000, 16000, 44100, 48000)
TAIL_S = 4.0  # after the audio ends, how long to wait for the last captions
GRACE_S = 2.0  # a sentence finished just before a deadline needs about 1 s to come back as text


def gnani_key() -> str:
    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    return key


MAX_CALL_S = 15 * 60 - 5  # one Prisma session lasts up to 15 minutes; 5 s are kept for the end of the last sentence


def read_channels(path: Path, labels: list[str]) -> tuple[int, dict[str, bytes]]:
    """Split a call recording into one mono PCM stream per side. Too long a call is refused before anything is sent."""
    # A recorder that streams or was cut off leaves no real length in the header, so it is worked out from the data.
    with wave.open(io.BytesIO(fix_wav_header(path.read_bytes()))) as w:
        rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        seconds, data = w.getnframes() / rate, w.readframes(w.getnframes())
    if seconds > MAX_CALL_S:
        raise ValueError(f"{path.name} is {seconds / 60:.1f} minutes long, and one Prisma session lasts up to 15. Cut it "
                         f'into parts first: ffmpeg -i "{path.name}" -f segment -segment_time 840 -c copy "{path.stem}_%d.wav". '
                         "Then run each part with its own --out folder.")
    if width != 2 or rate not in STREAM_RATES:
        raise ValueError(f"{path.name} must be 16-bit PCM at one of {STREAM_RATES} Hz "
                         f"(it is {8 * width}-bit, {rate} Hz).")
    if channels > len(labels):
        raise ValueError(f"{path.name} has {channels} channels; name each one with --speakers.")
    samples = array("h", data)
    return rate, {labels[c]: samples[c::channels].tobytes() for c in range(channels)}


def stream_headers(rate: int, context: dict, silence_ms: int) -> dict:
    headers = {
        "x-api-key-id": gnani_key(),
        "model": STT_MODEL,
        "language_code": context.get("language", "hi-IN"),
        "format": "transcribe",          # numbers come back as digits, which the report quotes as heard
        "x-sample-rate": str(rate),
        "x-vad-threshold": "0.7",        # the telephony preset: ignore line hiss
        "x-min-speech-ms": "200",
        "x-min-silence-ms": str(silence_ms),  # the biggest lever on alert delay
        "x-idle-timeout-sec": "120",     # one side can stay quiet while the other talks
    }
    if context.get("keyterms"):
        headers["keyterms"] = json.dumps(context["keyterms"])  # JSON with non-ASCII escaped, as the docs ask
    if context.get("topic"):
        if not context["topic"].isascii():
            raise ValueError("'topic' is sent as a connection header, so write it in English letters.")
        headers["topic"] = context["topic"]
    return headers


def loud_frames(audio: bytes, frame_bytes: int) -> list[bool]:
    """Mark each frame as speech or not: well above this side's own background hiss."""
    levels = []
    for i in range(0, len(audio), frame_bytes):
        frame = array("h", audio[i:i + frame_bytes])
        levels.append((sum(s * s for s in frame) / max(1, len(frame))) ** 0.5)
    floor = sorted(levels)[len(levels) // 10] if levels else 0  # the quietest tenth is line noise
    return [level > max(4 * floor, 300) for level in levels]


def speech_end_before(loud: list[bool], at_s: float, frame_s: float) -> float:
    """Call time (s) when the last loud frame at or before at_s ended."""
    i = min(int(at_s / frame_s), len(loud) - 1)
    while i >= 0 and not loud[i]:
        i -= 1
    return (i + 1) * frame_s if i >= 0 else max(at_s, 0.0)


async def stream_side(label: str, pcm: bytes, rate: int, headers: dict, ready: asyncio.Future,
                      start: asyncio.Future, mon: Monitor, silence_ms: int) -> float:
    """Stream one side of the call at real-time pace and check each transcript as it arrives."""
    import websockets.exceptions

    try:
        ws = await websockets.connect(STT_STREAM_URL, additional_headers=headers, open_timeout=15,
                                      max_size=2**20)
    except websockets.exceptions.InvalidStatus as err:
        code = err.response.status_code
        hint = " Check GNANI_API_KEY." if code in (401, 403) else ""
        raise ValueError(f"Prisma refused the {label} stream with HTTP {code}.{hint}") from None
    except (websockets.exceptions.WebSocketException, TimeoutError) as err:
        raise ValueError(f"Could not open the {label} stream: {err}") from None

    try:
        hello = json.loads(await ws.recv())
        if hello.get("type") != "connected":
            raise ValueError(f"Prisma did not accept the {label} stream: {hello.get('message', hello)}")
        ready.set_result(True)
        t0 = await start  # both sides wait here, so they share one call clock
        frame_s = FRAME_SAMPLES / rate
        frame_bytes = 2 * FRAME_SAMPLES
        audio = pcm + bytes(2 * rate)  # one second of silence, so the last sentence is closed
        audio += bytes(-len(audio) % frame_bytes)
        loop = asyncio.get_running_loop()

        async def send() -> None:
            for i in range(0, len(audio), frame_bytes):
                delay = t0 + (i // frame_bytes) * frame_s - loop.time()
                if delay > 0:  # real-time cadence, scheduled from the start so it never drifts
                    await asyncio.sleep(delay)
                await ws.send(audio[i:i + frame_bytes])
            await ws.send(json.dumps({"type": "commit"}))
            await asyncio.sleep(TAIL_S)
            await ws.close()

        loud = loud_frames(audio, frame_bytes)

        async def receive() -> None:
            async for raw in ws:
                if isinstance(raw, bytes):
                    continue
                msg = json.loads(raw)
                kind, heard = msg.get("type"), loop.time() - t0  # heard: position in the call, in seconds
                if kind == "transcript" and msg.get("text", "").strip():
                    # The segment can only close after silence_ms of quiet, so the speaker stopped
                    # at the last loud frame before that: alert delay is measured from there.
                    stopped = speech_end_before(loud, heard - silence_ms / 1000, frame_s)
                    mon.caption({
                        "speaker": label,
                        "call_time_s": round(stopped, 2),
                        "text": msg["text"].strip(),
                        "delay_s": round(heard - stopped, 2),
                        "prisma_latency_ms": msg.get("latency"),
                    })
                elif kind == "error":
                    print(f"  ({label} stream) Prisma: {msg.get('message')}")

        await asyncio.gather(send(), receive())
    except websockets.exceptions.ConnectionClosed as err:
        raise ValueError(f"Prisma closed the {label} stream: {err}") from None
    finally:
        await ws.close()
    return len(audio) / 2 / rate


async def watch_deadline(r: dict, t0: float, mon: Monitor) -> None:
    loop = asyncio.get_running_loop()
    await asyncio.sleep(max(0.0, t0 + r["by_s"] + GRACE_S - loop.time()))
    mon.deadline(r, loop.time() - t0)


async def monitor_call(sides: dict[str, bytes], rate: int, headers: dict, mon: Monitor,
                       silence_ms: int) -> list[float]:
    loop = asyncio.get_running_loop()
    start = loop.create_future()
    readies = [loop.create_future() for _ in sides]
    tasks = [asyncio.create_task(stream_side(label, pcm, rate, headers, ready, start, mon, silence_ms))
             for (label, pcm), ready in zip(sides.items(), readies)]
    # Open every session first, then start one call clock for all of them, so the sides stay in step.
    while not all(r.done() for r in readies) and not any(t.done() for t in tasks):
        await asyncio.sleep(0.05)
    t0 = loop.time() + 0.2
    start.set_result(t0)
    timers = [asyncio.create_task(watch_deadline(r, t0, mon))
              for r in mon.rules if r["type"] == "required" and r.get("by_s") is not None]
    try:
        seconds = await asyncio.gather(*tasks)
    finally:
        for t in timers:
            t.cancel()
    end = loop.time() - t0
    for r in mon.rules:  # deadlines after the call ended, and "by the end of the call" rules
        if r["type"] == "required":
            mon.deadline(r, end)
    return seconds


PAGE = HERE / "supervisor.html"  # the supervisor's page: plain HTML, edit it freely


def serve(mon: Monitor, labels: list[str], alert_dir: Path | None, port: int) -> ThreadingHTTPServer:
    rule_ids = {r["id"] for r in mon.rules}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:  # keep the terminal for captions and alerts
            pass

        def send_body(self, body: bytes, kind: str) -> None:
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path == "/":
                self.send_body(PAGE.read_bytes(), "text/html; charset=utf-8")
                return
            m = re.fullmatch(r"/alert/([a-z0-9_-]+)\.wav", self.path)
            if m and alert_dir is not None and m.group(1) in rule_ids:
                self.send_body((alert_dir / f"{m.group(1)}.wav").read_bytes(), "audio/wav")
                return
            if self.path != "/events":
                self.send_error(404)
                return
            # Server-Sent Events: one long response the page reads line by line. The page
            # replays everything it missed, so opening it late is fine.
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            sent = 0
            try:
                self.wfile.write(f"event: setup\ndata: {json.dumps({'sound': alert_dir is not None})}\n\n".encode())
                while True:
                    with mon.changed:
                        if sent == len(mon.events):
                            mon.changed.wait(timeout=10)
                        new = mon.events[sent:]
                    for kind, data in new:
                        if kind == "caption":
                            data = {**data, "side": labels.index(data["speaker"])}
                        self.wfile.write(f"event: {kind}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode())
                    sent += len(new)
                    self.wfile.write(b": keep-alive\n\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                return  # the page was closed

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)  # this machine only
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


RESULT_WORDS = {"kept": "Kept", "late": "Said late", "missed": "Missed", "waiting": "Not checked",
                "clear": "Not said", "broken": "Said"}


def keep_earlier(out: Path, names: list[str]) -> None:
    """Results already in this folder were paid for, and you may have edited them. Move them to a folder of their own."""
    old = [out / n for n in names if (out / n).exists()]
    if not old:
        return
    when, n = datetime.fromtimestamp(max(p.stat().st_mtime for p in old)), 1
    kept = out / f"earlier_{when:%Y%m%d-%H%M%S}"
    while kept.exists():
        n += 1
        kept = out / f"earlier_{when:%Y%m%d-%H%M%S}_{n}"
    kept.mkdir()
    for path in old:
        path.replace(kept / path.name)
    print(f"Note: the earlier {', '.join(p.name for p in old)} moved to {kept}.")


def write_outputs(mon: Monitor, out: Path, source: Path, cut_short: bool = False) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    # A call that was cut short gets its own file names, so it never replaces the report of a whole call.
    whole = ["compliance_report.md", "alerts.jsonl", "captions.jsonl"]
    cut = ["compliance_report_cut_short.md", "alerts_cut_short.jsonl", "captions_cut_short.jsonl"]
    keep_earlier(out, cut if cut_short else whole + cut)
    report, alerts, captions = (out / name for name in (cut if cut_short else whole))
    caps = sorted(mon.captions, key=lambda c: c["call_time_s"])
    captions.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in caps), encoding="utf-8")
    alerts.write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in mon.alerts), encoding="utf-8")

    def cell(text: str | None) -> str:
        return (text or "").replace("|", "/")

    required = [r for r in mon.rules if r["type"] == "required"]
    banned = [r for r in mon.rules if r["type"] == "banned"]
    kept = sum(mon.state[r["id"]]["status"] == "kept" for r in required)
    said = sum(mon.state[r["id"]]["status"] == "broken" for r in banned)
    lines = [f"# Compliance report: {source.name}", ""]
    if cut_short:
        lines += ["**Not a full report. The connection stopped before the end of the call, so only the part in the "
                  "transcript below was checked.**", ""]
    lines += [f"Required disclosures made in time: **{kept} of {len(required)}**. "
              f"Banned phrases heard: **{said} of {len(banned)}**. Alerts sent: **{len(mon.alerts)}**.", "",
              "| Rule | Kind | Result | When | What the agent said |", "|---|---|---|---|---|"]
    for r in mon.rules:
        st, view = mon.state[r["id"]], mon.rule_view(r)
        kind = f"Required {view['due']}" if r["type"] == "required" else "Banned"
        result = "Not said so far" if cut_short and st["status"] == "clear" else RESULT_WORDS[st["status"]]
        lines.append(f"| {cell(r['name'])} | {kind} | **{result}** | {view['at']} | {cell(st['heard'])} |")
    lines += ["", "## Alerts sent to the supervisor", ""]
    if mon.alerts:
        lines += ["| Time | Alert | Why |", "|---|---|---|"]
        for a in mon.alerts:
            why = f"Heard \"{a['phrase']}\": {a['heard']}" if a["kind"] == "banned" else "Not said in time"
            lines.append(f"| {clock(a['alerted_at_s'])} | {cell(a['message'])} | {cell(why)} |")
    else:
        lines.append("None.")
    lines += ["", "## Transcript", "", "| Time | Speaker | Caption | Flag |", "|---|---|---|---|"]
    for c in caps:
        flag = ", ".join(f"**{f}**" for f in c["flags"])
        lines.append(f"| {clock(c['call_time_s'])} | {c['speaker']} | {cell(c['text'])} | {flag} |")
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return [report, alerts, captions]


def monitor(audio: Path, context_path: Path | None, rules_path: Path, labels: list[str], out: Path,
            silence_ms: int, spoken: bool, browser: bool, port: int) -> None:
    import websockets  # noqa: F401  (fail here, before anything starts, if it is not installed)

    # Everything is checked before the first paid request.
    context = load_json(context_path) if context_path else {}
    doc = load_rules(rules_path)
    if not labels:
        labels = [s["label"] for s in context.get("speakers", {}).values()] or ["Agent", "Customer"]
    rate, sides = read_channels(audio, labels)
    headers = stream_headers(rate, context, silence_ms)
    labels = list(sides)
    mon = Monitor(doc["rules"], agent=labels[0])  # the first channel (left) is the agent

    alert_dir, billable = None, 0
    if spoken:
        alert_dir = out / "alert_audio"
        rendered, reused, billable = prepare_alert_audio(doc, alert_dir)
        print(f"Spoken alerts: {rendered} made, {reused} reused ({doc['alert_voice']}). Billable characters: {billable}")

    server = None
    if browser:
        server = serve(mon, labels, alert_dir, port)
        url = f"http://127.0.0.1:{port}"
        print(f"Supervisor page: {url}")
        webbrowser.open(url)

    print(f"Streaming {len(sides)} side(s) of {audio.name} at {rate} Hz to {STT_MODEL}, in real time. "
          f"Checking {labels[0]} against {len(doc['rules'])} rules:")
    mon.set_status("Call in progress")
    try:
        seconds = asyncio.run(monitor_call(sides, rate, headers, mon, silence_ms))
    except BaseException:  # Prisma hung up, the internet dropped or Ctrl+C: keep what was already paid for
        if mon.captions or mon.alerts:
            report, _, captions = write_outputs(mon, out, audio, cut_short=True)
            print(f"The call was cut short. Saved the {len(mon.captions)} captions and {len(mon.alerts)} alert(s) so far to "
                  f"{report} and {captions.name}.")
        raise
    mon.set_status("Call ended")

    report, alerts, captions = write_outputs(mon, out, audio)
    counts = {}
    for st in mon.state.values():
        counts[st["status"]] = counts.get(st["status"], 0) + 1
    summary = ", ".join(f"{n} {RESULT_WORDS[s].lower()}" for s, n in counts.items())
    print(f"Saved {report}, {alerts.name} and {captions.name}: {len(mon.captions)} captions, {len(mon.alerts)} alert(s). "
          f"Rules: {summary}. Audio streamed to Prisma: {' + '.join(f'{s:.1f}' for s in seconds)} = {sum(seconds):.1f} s. "
          f"Billable characters: {billable}")
    if server is not None and not os.getenv("TIMBRE_DRY_RUN"):
        print("The supervisor page stays open until you press Ctrl+C.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nClosed the supervisor page.")
        server.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-call", help="render the sample call with Timbre 3")
    m.add_argument("--call", type=Path, default=HERE / "call.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_call.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    m.add_argument("--noise-db", type=float, default=-38.0, help="line hiss level in dBFS (louder is closer to 0)")
    c = sub.add_parser("monitor", help="stream a call to Prisma, check the rules and alert the supervisor")
    c.add_argument("--audio", type=Path, default=HERE / "sample_call.wav",
                   help="16-bit WAV, one side per channel (agent on the left)")
    c.add_argument("--rules", type=Path, default=HERE / "rules.json",
                   help="JSON with the required disclosures, banned phrases and alert texts")
    c.add_argument("--context", type=Path, default=HERE / "call.json",
                   help="JSON with optional language, keyterms, topic and speakers")
    c.add_argument("--speakers", default="", help="channel names, agent first, e.g. 'Agent,Customer'")
    c.add_argument("--silence-ms", type=int, default=500,
                   help="quiet time that ends a caption (lower is faster, but splits sentences)")
    c.add_argument("--spoken-alerts", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-spoken-alerts skips Timbre 3 and shows alerts on screen only")
    c.add_argument("--browser", action=argparse.BooleanOptionalAction, default=True)
    c.add_argument("--port", type=int, default=8770)
    c.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()

    if args.mode == "make-call":
        keep_sample(args.out, HERE / "sample_call.wav", args.force)
        make_call(args.call, args.out, args.noise_db)
    else:
        if not 100 <= args.silence_ms <= 2000:
            raise ValueError("--silence-ms must be between 100 and 2000.")
        labels = [s.strip() for s in args.speakers.split(",") if s.strip()]
        monitor(args.audio, args.context, args.rules, labels, args.out, args.silence_ms,
                args.spoken_alerts, args.browser, args.port)


if __name__ == "__main__":
    run(main)
