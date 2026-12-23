"""A patient spoken-English coach: Prisma hears the learner, Evon fixes the grammar, Timbre replies and checks pronunciation by round trip.

Make the sample learner once (Timbre 3 voices a hotel trainee with planted mistakes):
    python3 coach_english.py make-sample
Run the lesson: a reply, a Hindi tip and a pronunciation check for every turn, plus a report:
    python3 coach_english.py coach --lesson lesson.json --out out
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
import wave
from array import array
from difflib import SequenceMatcher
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

RATE = 24000  # the coach's voice plays in a phone app: clear enough to copy sounds from, small to download
AUDIO = AudioConfig(sample_rate=RATE)
REC_RATE = 16000  # learner recordings: 16 kHz mono WAV, what a phone app records
REC_AUDIO = AudioConfig(sample_rate=REC_RATE)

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


def load_lesson(path: Path) -> dict:
    """Read the lesson and check every voice, template and drill before anything is sent."""
    lesson = json.loads(path.read_text(encoding="utf-8"))
    for key in ("level", "coach", "tips_language", "learner", "say", "turns"):
        if key not in lesson:
            raise ValueError(f"{path.name} needs a {key!r} field.")
    check_voice(lesson["coach"]["voice"], "coach")
    for name in ("listen", "well_said", "practise", "not_heard"):
        if not lesson["say"].get(name, "").strip():
            raise ValueError(f"{path.name} has no {name!r} sentence in \"say\".")
        check_tags(lesson["say"][name])
    ids = [t["id"] for t in lesson["turns"]]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Turn ids in {path.name} must be unique.")
    for turn in lesson["turns"]:
        check_tags(turn["question"])
        check_tags(turn.get("tip_hi", ""))
        drill = turn.get("drill")
        # Single words, not a sentence: in a sentence Prisma uses the context to hear the word that was meant.
        if not isinstance(drill, list) or not drill or any(not isinstance(w, str) or len(words(w)) != 1 for w in drill):
            raise ValueError(f"Drill {turn['id']} must be a list of single words, such as [\"fill\", \"feel\"].")
    return lesson


def drill_text(drill: list[str]) -> str:
    """Fill. Feel. Live. Leave. A full stop after each word gives a clear gap the learner copies."""
    return " ".join(f"{w.capitalize()}." for w in drill)


# ---------------------------------------------------------------------------
# Audio helpers
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> tuple[int, array]:
    with wave.open(str(path)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        return w.getframerate(), array("h", w.readframes(w.getnframes()))


def write_wav(path: Path, samples: array, rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


def seconds_of(path: Path) -> float:
    rate, samples = read_wav(path)
    return len(samples) / rate


def resample(samples: array, src: int, dst: int) -> array:
    """Linear resampling, so 16 kHz learner turns and 24 kHz coach clips join into one session file."""
    if src == dst or not samples:
        return samples
    n = int(len(samples) * dst / src)
    out = array("h", bytes(2 * n))
    for i in range(n):
        x = i * src / dst
        j = int(x)
        k = min(j + 1, len(samples) - 1)
        out[i] = int(samples[j] + (samples[k] - samples[j]) * (x - j))
    return out


# ---------------------------------------------------------------------------
# Prisma: one REST request per learner turn, and one per model reading
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
LAST_PRISMA = [0.0]  # when the last Prisma request went out


def transcribe(path: Path, language: str, key: str) -> str:
    """One clip up to 30 s, verbatim and with no context.

    No keyterms or topic: context nudges Prisma towards the expected words and would hide the learner's mistakes.
    """
    import requests

    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. Keep each turn shorter.")
    form = {"model": STT_MODEL, "language_code": language, "format": "verbatim"}
    for attempt in range(1, TRIES + 1):
        wait = LAST_PRISMA[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second per key
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_PRISMA[0] = time.monotonic()
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f, "audio/wav")}, data=form, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the clip again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return response.json().get("transcript", "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


# ---------------------------------------------------------------------------
# Round trip: score only the words Prisma can hear correctly from Timbre's own reading
# ---------------------------------------------------------------------------

PUNCT_RE = re.compile(r"[.,;:!?\"“”‘’()\[\]{}…\-–—/।]")


def tokens(text: str) -> list[str]:
    """The sentence's own words, as written, for the report and the practice clip."""
    return [t.strip("'") for t in PUNCT_RE.sub(" ", TAG_RE.sub(" ", text)).split() if t.strip("'")]


def words(text: str) -> list[str]:
    """Comparable words: lower case, no punctuation. "Check-in" and "check in" both become two words."""
    return [t.lower().replace("'", "") for t in tokens(text)]


def pair_cost(a: str, b: str) -> float:
    """0 for the same word, just under 1 for a different one (similar words pair first).

    There is no partial credit for a near spelling: "velcome" for "welcome" is exactly the slip to catch.
    """
    return 0.0 if a == b else 1.0 - 0.1 * SequenceMatcher(None, a, b).ratio()


def align(expected: list[str], heard: list[str]) -> list[tuple[str, int | None, int | None]]:
    """Word-level edit distance. Returns (op, expected index, heard index); op is ok, sub, skip or extra.

    A word written as two (checkin / check in), or two written as one, counts as a match.
    """
    n, m = len(expected), len(heard)
    cost = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        cost[i][0] = i
    for j in range(m + 1):
        cost[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost[i][j] = min(cost[i - 1][j - 1] + pair_cost(expected[i - 1], heard[j - 1]),
                             cost[i - 1][j] + 1, cost[i][j - 1] + 1)
            if j > 1 and expected[i - 1] == heard[j - 2] + heard[j - 1]:
                cost[i][j] = min(cost[i][j], cost[i - 1][j - 2])
            if i > 1 and expected[i - 2] + expected[i - 1] == heard[j - 1]:
                cost[i][j] = min(cost[i][j], cost[i - 2][j - 1])
    ops, i, j = [], n, m
    while i or j:
        if i and j > 1 and expected[i - 1] == heard[j - 2] + heard[j - 1] and cost[i][j] == cost[i - 1][j - 2]:
            ops.append(("ok", i - 1, j - 2))
            i, j = i - 1, j - 2
        elif i > 1 and j and expected[i - 2] + expected[i - 1] == heard[j - 1] and cost[i][j] == cost[i - 2][j - 1]:
            ops += [("ok", i - 1, j - 1), ("ok", i - 2, j - 1)]
            i, j = i - 2, j - 1
        elif i and j and cost[i][j] == cost[i - 1][j - 1] + pair_cost(expected[i - 1], heard[j - 1]):
            ops.append(("ok" if expected[i - 1] == heard[j - 1] else "sub", i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i and cost[i][j] == cost[i - 1][j] + 1:
            ops.append(("skip", i - 1, None))
            i -= 1
        else:
            ops.append(("extra", None, j - 1))
            j -= 1
    ops.reverse()
    return ops


def round_trip(drill: str, model_heard: str, learner_heard: str) -> dict:
    """Check the learner's repeat word by word, but only on words Prisma got right from Timbre's model reading.

    A word Prisma mishears even from a clear model reading would be blamed on the learner otherwise.
    """
    shown, expected = tokens(drill), words(drill)
    model_ops = align(expected, words(model_heard))
    checkable = {p for op, p, _ in model_ops if op == "ok"}
    heard = tokens(learner_heard)
    learner = {p: (op, q) for op, p, q in align(expected, words(learner_heard)) if p is not None}
    result = []
    for p, word in enumerate(shown):
        op, q = learner.get(p, ("skip", None))
        if p not in checkable:
            status = "not checked"
        elif op == "ok":
            status = "ok"
        elif op == "sub":
            status = "heard as"
        else:
            status = "missed"
        result.append({"word": word, "status": status, "heard": heard[q] if status == "heard as" else None})
    checked = [w for w in result if w["status"] != "not checked"]
    clear = sum(1 for w in checked if w["status"] == "ok")
    return {"words": result, "checked": len(checked), "clear": clear,
            "practise": [w["word"] for w in checked if w["status"] != "ok"]}


# ---------------------------------------------------------------------------
# Evon: the patient partner who fixes grammar without lecturing
# ---------------------------------------------------------------------------

SYSTEM = (
    "You are a patient, warm spoken-English coach for Indian adults. Learner level: {level}. "
    "You get the question the coach asked and a speech-to-text transcript of the learner's spoken answer. "
    "Ignore punctuation, capital letters and spelling in the transcript: it was spoken, not written. "
    "The transcript can contain a misheard word that makes no sense; if the question makes the meant word clear, "
    "use that word and do not list it as a mistake. "
    "Correct grammar and word choice only, and change as little as possible. Use the simplest correct form "
    "a beginner can copy (simple past for a finished action: I went, I checked). Accept normal Indian English "
    "(prepone, out of station, my cousin-brother). Reply with one JSON object with these keys:\n"
    '"corrected": the learner\'s answer in correct, natural spoken English, with every fix from "mistakes" in it.\n'
    '"mistakes": up to 3 real errors, the most useful first, each {{"said": the learner\'s words, '
    '"better": the same words corrected, "rule": one short line in English}}. An empty list if the answer was correct.\n'
    '"reply": what the coach says next, in English, 1 or 2 short spoken sentences: first say the corrected answer '
    "back to the learner (\"You went to the hotel early...\"), keeping the corrected words so the learner hears them, "
    "then add one warm comment like a friendly colleague. Do not say 'wrong' or 'mistake'. Do not ask a question. "
    "No lists, quotes or markdown.\n"
    '"missed_point": true if the answer broke today\'s grammar point, else false.'
)
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out


def has_devanagari(text: str) -> bool:
    return any(0x0900 <= ord(c) <= 0x097F for c in text)


def parse_json(text: str) -> dict:
    """Evon's JSON, even with a code fence or a lead-in line around it."""
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        match = re.search(r"\{.*\}", text, re.S)
        if not match:
            raise ValueError("no JSON object") from None
        return json.loads(match.group(0))


def check_feedback(fb: dict) -> str:
    """Empty string if Evon's answer can be spoken as is, else what is wrong with it."""
    if not isinstance(fb.get("corrected"), str) or not fb["corrected"].strip():
        return "corrected is empty"
    if not isinstance(fb.get("mistakes"), list) or not all(isinstance(m, dict) for m in fb["mistakes"]):
        return "mistakes is not a list of objects"
    # Evon sometimes lists a "mistake" whose fix is the same words; drop those before checking the rest.
    fb["mistakes"] = [m for m in fb["mistakes"] if words(str(m.get("said", ""))) != words(str(m.get("better", "")))]
    corrected = " ".join(words(fb["corrected"]))
    for m in fb["mistakes"]:
        if " ".join(words(str(m.get("better", "")))) not in corrected:
            return f"corrected must include the fix \"{m.get('better', '')}\""
    reply = fb.get("reply", "")
    if not isinstance(reply, str) or not reply.strip():
        return "reply is empty"
    if has_devanagari(reply):
        return "reply must be in English only"
    if len(reply) > 300:
        return "reply is too long to speak"
    if not isinstance(fb.get("missed_point"), bool):
        return "missed_point must be true or false"
    return ""


def clean(text: str) -> str:
    """Evon's words are spoken: drop tags and markdown so nothing odd is read out."""
    return " ".join(TAG_RE.sub("", text).replace("*", "").replace("#", "").split())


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


def ask_evon(llm, usage: dict, messages: list[dict]) -> str:
    """One Evon request, retried when it is busy."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.2,
                **thinking_off(),  # a one-sentence correction doesn't need Evon to think first
                response_format={"type": "json_object"},  # without it Evon can close the JSON early
                messages=messages,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    return response.choices[0].message.content or ""


def correct_answer(llm, usage: dict, lesson: dict, question: str, grammar: str, transcript: str) -> dict:
    """Evon's correction, checked before it is spoken. One retry that says what to fix."""
    messages = [{"role": "system", "content": SYSTEM.format(level=lesson["level"])},
                {"role": "user", "content": f"Coach asked: {question}\nLearner said: {transcript}\n"
                                            f"Today's grammar point, fix this first: {grammar}"}]
    problem = ""
    for _ in range(2):
        content = ask_evon(llm, usage, messages)
        try:
            fb = parse_json(content)
            problem = check_feedback(fb)
        except ValueError:
            problem = "the answer was not one JSON object"
        if not problem:
            return {"corrected": fb["corrected"].strip(), "mistakes": fb["mistakes"][:3],
                    "reply": clean(fb["reply"]), "missed_point": fb["missed_point"]}
        messages += [{"role": "assistant", "content": content},
                     {"role": "user", "content": f"Fix this and send the whole JSON again: {problem}."}]
    raise ValueError(f"Evon's correction could not be used ({problem}). Run it again, or pass --no-llm.")


# ---------------------------------------------------------------------------
# Timbre: render only new or changed text, so re-running a lesson doesn't pay twice
# ---------------------------------------------------------------------------

def render(client: TimbreClient, manifest: dict, path: Path, text: str, voice: str, language: str) -> int:
    key = path.name
    entry = {"text": text, "voice": voice, "language": language}
    old = manifest.get(key, {})
    if {k: old.get(k) for k in entry} == entry and path.exists():
        return 0
    check_tags(text)
    client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=path)
    manifest[key] = entry
    return len(text)


# ---------------------------------------------------------------------------
# make-sample: the learner, voiced by Timbre 3
# ---------------------------------------------------------------------------

def make_sample(sample_path: Path, out: Path) -> None:
    sample = json.loads(sample_path.read_text(encoding="utf-8"))
    check_voice(sample["voice"], "learner")
    for turn in sample["turns"].values():
        check_tags(turn["answer"])
        check_tags(turn["repeat"])
    client, billable, count = TimbreClient(), 0, 0
    lead, tail = array("h", bytes(int(0.6 * REC_RATE) * 2)), array("h", bytes(int(0.8 * REC_RATE) * 2))
    for turn_id, turn in sample["turns"].items():
        for part in ("answer", "repeat"):
            audio = client.synthesize(turn[part], voice=sample["voice"], model=MODEL, language=sample["language"],
                                      audio_config=REC_AUDIO, output_file=out / f"{turn_id}_{part}.wav")
            billable += len(turn[part])
            count += 1
            rate, samples = read_wav(out / f"{turn_id}_{part}.wav")
            # Some silence before and after, as a phone app records it when the learner taps the mic.
            write_wav(out / f"{turn_id}_{part}.wav", lead + samples + tail, rate)
            print(f"  {turn_id}  {part:<6} {seconds_of(out / f'{turn_id}_{part}.wav'):4.1f}s  {turn[part]}")
    print(f"Saved {count} learner clips to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# coach: every turn of the lesson
# ---------------------------------------------------------------------------

def report_markdown(lesson: dict, turns: list[dict]) -> str:
    name = lesson["learner"]["name"]
    lines = [f"# {name}: {lesson.get('course', 'spoken English')}", ""]
    for t in turns:
        lines += [f"## {t['id']}: {t['question']}", "", f"- You said: {t['heard'] or '(not heard)'}"]
        if t["feedback"]:
            lines.append(f"- Better: {t['feedback']['corrected']}")
            lines += [f"  - \"{m.get('said', '')}\" → \"{m.get('better', '')}\": {m.get('rule', '')}"
                      for m in t["feedback"]["mistakes"]]
        if t["tip_hi"]:
            lines.append(f"- टिप: {t['tip_hi']}")
        d = t["drill"]
        marked = " ".join(w["word"] if w["status"] in ("ok", "not checked") else f"**{w['word']}**" for w in d["words"])
        lines += [f"- Drill ({t['focus']}): {marked}", f"  - You said: {d['heard'] or '(not heard)'}",
                  f"  - Clear: {d['clear']} of {d['checked']} checked words"
                  + (f". Practise: {', '.join(d['practise'])}" if d["practise"] else ""), ""]
    return "\n".join(lines)


def coach(args) -> None:
    lesson = load_lesson(args.lesson)
    learner, coach_cfg = lesson["learner"], lesson["coach"]
    audio_dir = args.audio or args.lesson.parent / learner["recordings"]
    for turn in lesson["turns"]:
        for part in ("answer", "repeat"):
            if not (audio_dir / f"{turn['id']}_{part}.wav").exists():
                raise ValueError(f"{audio_dir / (turn['id'] + '_' + part + '.wav')} is missing. Run make-sample first.")

    llm, replay, usage = None, {}, {"calls": 0, "tokens": 0}
    if args.llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm_key = llm_api_key()
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key, max_retries=0)
    else:
        replay = json.loads(args.replay.read_text(encoding="utf-8"))
        missing = [t["id"] for t in lesson["turns"] if t["id"] not in replay]
        if missing:
            raise ValueError(f"{args.replay.name} has no saved correction for {', '.join(missing)}.")

    client = TimbreClient()
    voice, lang, tips = coach_cfg["voice"], coach_cfg["language"], lesson["tips_language"]
    name, say = learner["name"], lesson["say"]
    coach_dir = args.out / "coach"
    manifest_path = coach_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    billable, prisma_seconds, report, saved = 0, 0.0, [], {}
    session, gap = array("h"), array("h", bytes(int(0.6 * RATE) * 2))

    def add(path: Path) -> None:
        nonlocal session
        rate, samples = read_wav(path)
        session += resample(samples, rate, RATE) + gap

    def hear(path: Path) -> str:
        nonlocal prisma_seconds
        prisma_seconds += seconds_of(path)
        return transcribe(path, lang, client.api_key)

    billable += render(client, manifest, coach_dir / "listen.wav", say["listen"], voice, lang)
    print(f"Lesson for {name} ({learner['id']}), coach {voice}, {len(lesson['turns'])} turns:")
    for turn in lesson["turns"]:
        tid = turn["id"]
        answer_wav, repeat_wav = audio_dir / f"{tid}_answer.wav", audio_dir / f"{tid}_repeat.wav"
        q_wav = coach_dir / f"{tid}_question.wav"
        billable += render(client, manifest, q_wav, turn["question"], voice, lang)

        # 1. The answer: Prisma hears it, Evon corrects it, Timbre replies.
        heard = hear(answer_wav)
        if not heard:
            feedback, spoken = None, say["not_heard"].format(name=name)
        else:
            feedback = replay[tid] if llm is None else correct_answer(llm, usage, lesson, turn["question"],
                                                                      turn.get("grammar", "any"), heard)
            spoken = feedback["reply"]
            saved[tid] = feedback
        reply_wav, tip_wav = coach_dir / f"{tid}_reply.wav", coach_dir / f"{tid}_tip.wav"
        billable += render(client, manifest, reply_wav, spoken, voice, lang)
        # The Hindi tip is the teacher's approved sentence; Evon only decides whether this learner needs it.
        tip = turn.get("tip_hi", "") if feedback and feedback["missed_point"] else ""
        if tip:
            billable += render(client, manifest, tip_wav, tip, voice, tips)  # same coach, now in Hindi

        # 2. The drill: Timbre reads the words slowly; that reading goes to Prisma too, as the round-trip reference.
        drill = drill_text(turn["drill"])
        model_wav = coach_dir / f"{tid}_model.wav"
        billable += render(client, manifest, model_wav, f"<slow> {drill}", voice, lang)
        entry = manifest[model_wav.name]
        if "heard" not in entry:  # the same for every learner: transcribe each model reading once
            entry["heard"] = hear(model_wav)
        model_heard = entry["heard"]
        repeat_heard = hear(repeat_wav)
        check = round_trip(drill, model_heard, repeat_heard)
        if not repeat_heard:
            said = say["not_heard"].format(name=name)
        elif check["practise"]:
            said = say["practise"].format(name=name, words=", ".join(check["practise"]))
        elif check["checked"]:
            said = say["well_said"].format(name=name)
        else:
            said = ""  # Prisma couldn't hear any drill word from Timbre either: say nothing about pronunciation
        drill_wav = coach_dir / f"{tid}_drill.wav"
        if said:
            billable += render(client, manifest, drill_wav, said, voice, lang)

        print(f"  {tid}  coach    {seconds_of(q_wav):4.1f}s  {turn['question']}")
        print(f"       learner  {seconds_of(answer_wav):4.1f}s  {heard or '(nothing heard)'}")
        if feedback:
            print(f"       better          {feedback['corrected']}")
        print(f"       reply    {seconds_of(reply_wav):4.1f}s  {spoken}")
        if tip:
            print(f"       tip      {seconds_of(tip_wav):4.1f}s  {tip}")
        print(f"       drill    {seconds_of(model_wav):4.1f}s  {drill}  (Prisma heard: {model_heard})")
        print(f"       repeat   {seconds_of(repeat_wav):4.1f}s  {repeat_heard or '(nothing heard)'}")
        print(f"       check           {check['clear']}/{check['checked']} clear"
              + (f", practise: {', '.join(check['practise'])}" if check["practise"] else "")
              + (f", not checked: {', '.join(w['word'] for w in check['words'] if w['status'] == 'not checked')}"
                 if check["checked"] < len(check["words"]) else ""))

        for path in [q_wav, answer_wav, reply_wav] + ([tip_wav] if tip else []) + \
                    [coach_dir / "listen.wav", model_wav, repeat_wav] + ([drill_wav] if said else []):
            add(path)
        report.append({"id": tid, "question": turn["question"], "heard": heard, "feedback": feedback,
                       "reply": spoken, "tip_hi": tip, "focus": turn.get("focus", ""),
                       "drill": {"list": turn["drill"], "model_heard": model_heard, "heard": repeat_heard,
                                 **check, "coach_said": said}})

    args.out.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    result = {"centre": lesson.get("centre"), "course": lesson.get("course"), "learner": learner, "turns": report}
    (args.out / "report.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "report.md").write_text(report_markdown(lesson, report), encoding="utf-8")
    (args.out / "evon_turns.json").write_text(json.dumps(saved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_wav(args.out / "session.wav", session, RATE)
    print(f"Saved report.md, report.json, evon_turns.json and session.wav ({len(session) / RATE:.0f} s) to {args.out}. "
          f"Billable characters: {billable}. Prisma audio: {prisma_seconds:.1f} s. "
          f"Evon: {usage['calls']} call(s), {usage['tokens']} tokens.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample learner with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_learner.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_learner")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    c = sub.add_parser("coach", help="run the lesson: Prisma, Evon, Timbre, then the report")
    c.add_argument("--lesson", type=Path, default=HERE / "lesson.json")
    c.add_argument("--audio", type=Path, help="folder with TURN_answer.wav and TURN_repeat.wav "
                                              "(default: the lesson's recordings folder)")
    c.add_argument("--out", type=Path, default=HERE / "out")
    c.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm uses the corrections saved in --replay instead of asking Evon (free)")
    c.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    args = parser.parse_args()
    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_learner", args.force)
        make_sample(args.sample, args.out)
    else:
        coach(args)


if __name__ == "__main__":
    run(main)
