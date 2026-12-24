"""Clone a consented brand voice once and voice a campaign in that voice across Indian languages, with a usage log.

Usage:
    python3 brand_voice_campaign.py --consent consent.json --campaign campaign.json --out out/brand_voice

Add --translations translations.json to reuse saved translations and skip the LLM.
"""

from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import difflib
import hashlib
import io
import json
import math
import os
import re
import struct
import time
import unicodedata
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

AUDIO = AudioConfig(sample_rate=44100)  # 44.1 kHz WAV, the highest rate voice cloning accepts
CLONE_MODEL = "vachana-vc-v1"  # the voice cloning model; it takes a speaker_embedding instead of a voice name
EMBED_URL = "https://api.vachana.ai/api/v1/tts/voice-clone/embeddings"
STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
VOICE_MATCH_MIN = 0.70  # cosine similarity to the reference; clones scored 0.84 to 0.87, another voice 0.17
WORDS_MATCH_MIN = 0.80  # how closely Prisma's transcript of a clip matches the text it was given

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


SCRIPTS = {"hi-IN": "DEVANAGARI", "mr-IN": "DEVANAGARI", "bn-IN": "BENGALI", "ta-IN": "TAMIL", "te-IN": "TELUGU",
           "kn-IN": "KANNADA", "ml-IN": "MALAYALAM", "gu-IN": "GUJARATI", "pa-IN": "GURMUKHI", "en-IN": "LATIN"}

LANGUAGE_NAMES = {
    "hi-IN": "Hindi", "en-IN": "Indian English", "ta-IN": "Tamil", "te-IN": "Telugu",
    "kn-IN": "Kannada", "ml-IN": "Malayalam", "mr-IN": "Marathi", "bn-IN": "Bengali",
    "gu-IN": "Gujarati", "pa-IN": "Punjabi",
}

PROMPT = (
    "You adapt radio ad copy for an Indian spice brand called {brand}. Rewrite the line in {language} "
    "as a native speaker would say it in a warm, friendly ad. Keep the meaning, the offer and every number. "
    "Write numbers as words. Use only {language} script: no Hindi words in Devanagari, no English letters. "
    "Copy any audio tag such as <pauses> exactly as written, in English. "
    "Reply with the line only."
)


def post(send, what: str):
    """Send a request, retrying 429 and 5xx answers like the Timbre client does."""
    import sys

    import requests

    for attempt in range(1, TRIES + 1):
        try:
            response = send()
        except requests.RequestException as err:
            raise TimbreError(f"Could not reach the API for {what}: {err}") from None
        if response.status_code == 200:
            return response
        if response.status_code != 429 and response.status_code < 500:
            raise TimbreError(f"{what} returned {response.status_code}: {response.text[:200].strip()}")
        if attempt == TRIES:
            raise TimbreError(f"{what} returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        wait = 2 ** (attempt + 1)  # 4, 8, 16 s: some accounts allow one active request at a time
        print(f"  Retrying ({attempt} of {TRIES - 1}): {what} returned {response.status_code}. "
              f"Sending the same request again in {wait}s.", file=sys.stderr)
        time.sleep(wait)


def seconds(path: Path) -> float:
    with wave.open(io.BytesIO(fix_wav_header(path.read_bytes()))) as w:  # some recorders leave a wrong length in the header
        return w.getnframes() / w.getframerate()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check_consent(consent: dict, campaign: dict, today: dt.date) -> dict[str, str]:
    """Return {language: reason} for every campaign language the consent does not cover."""
    if consent["brand"] != campaign["brand"]:
        raise ValueError(f"Consent {consent['consent_id']} is for {consent['brand']}, not {campaign['brand']}.")
    if today > dt.date.fromisoformat(consent["expires_on"]):
        raise ValueError(f"Consent {consent['consent_id']} expired on {consent['expires_on']}. Renew it before rendering.")
    return {lang: "not covered by consent" for lang in campaign["languages"]
            if lang not in consent["allowed_languages"]}


def transcribe(key: str, path: Path, language: str, topic: str) -> str:
    """Prisma speech-to-text, verbatim, so numbers stay as spoken words."""
    def send():
        import requests

        with open(path, "rb") as f:
            return requests.post(STT_URL, headers={"X-API-Key-ID": key}, files={"audio_file": (path.name, f)},
                                 data={"model": STT_MODEL, "language_code": language, "format": "verbatim",
                                       "topic": topic}, timeout=60)
    return post(send, "Prisma").json().get("transcript", "")


def verify_statement(key: str, reference: Path, consent: dict) -> str:
    """The reference recording must contain the spoken consent statement."""
    if os.getenv("TIMBRE_DRY_RUN"):
        return "(dry run: statement check skipped, the fake API returns a fixed transcript)"
    transcript = transcribe(key, reference, consent["statement_language"], f"Consent to use a voice for {consent['brand']} ads")
    missing = [p for p in consent["statement_must_include"] if p not in transcript]
    if missing:
        raise ValueError(f"The reference recording does not contain the consent statement (missing {missing}). "
                         f"Prisma heard: {transcript[:120]!r}")
    return transcript


def embed(key: str, path: Path) -> dict:
    """Voice Clone Embeddings: audio in, a speaker_embedding out."""
    def send():
        import requests

        with open(path, "rb") as f:
            return requests.post(EMBED_URL, headers={"X-API-Key-ID": key}, files={"audio_file": (path.name, f)}, timeout=60)
    return post(send, "Voice Clone Embeddings").json()["data"]["voice_clone_embedding"]


def vector(embedding: dict) -> list[float]:
    """Decode an embedding to floats. The bytes are float32 (bfloat16 precision) or raw bfloat16."""
    raw = base64.b64decode(embedding["embedding"])
    size = math.prod(embedding["shape"])
    if len(raw) == size * 4:
        return list(struct.unpack(f"<{size}f", raw))
    return [struct.unpack("<f", b"\x00\x00" + raw[i:i + 2])[0] for i in range(0, len(raw), 2)]


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a) * sum(y * y for y in b)) or 1.0)


def words_match(text: str, heard: str) -> float:
    """0 to 1: how much of the line Prisma heard, ignoring tags, punctuation and spacing."""
    def norm(s: str) -> str:
        s = TAG_RE.sub("", unicodedata.normalize("NFC", s))
        return "".join(ch for ch in s if unicodedata.category(ch)[0] in "LM")
    return difflib.SequenceMatcher(None, norm(text), norm(heard)).ratio()


def synthesize_cloned(key: str, text: str, embedding: dict, path: Path) -> None:
    """Voice Cloned TTS: same endpoint as Timbre 3, with a speaker_embedding instead of a voice."""
    import requests

    body = {"text": text, "model": CLONE_MODEL, "speaker_embedding": embedding, "audio_config": AUDIO}
    for attempt in range(1, TRIES + 1):
        response = post(lambda: requests.post(API_URL, headers={"X-API-Key-ID": key, "Content-Type": "application/json"},
                                              json=body, timeout=60), "Voice Cloned TTS")
        if len(response.content) > 44:
            break
        if attempt == TRIES:
            raise TimbreError(f"The API sent back empty audio on all {TRIES} tries for: {text[:40]!r}.")
        time.sleep(2 * attempt)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(fix_wav_header(response.content))


def wrong_script(text: str, language: str) -> list[str]:
    """Letters that are not in the language's script, e.g. Devanagari left inside a Tamil line."""
    script = SCRIPTS.get(language)
    text = TAG_RE.sub("", text)
    return sorted({ch for ch in text if unicodedata.category(ch)[0] == "L"
                   and script and not unicodedata.name(ch, "").startswith(script)})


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


def translate(llm, text: str, language: str, brand: str, brand_name: str | None) -> tuple[str, int]:
    system = PROMPT.format(language=LANGUAGE_NAMES[language], brand=brand)
    if brand_name:  # the brand team's approved spelling, so the name never drifts between lines
        system += f" Write the brand name exactly as: {brand_name}."
    tags = [f"<{tag}>" for tag in TAG_RE.findall(text)]
    if tags:  # naming the line's tags stops the model dropping or translating one
        system += f" This line has these tags, in this order: {', '.join(tags)}. Every one must appear in your reply."
    response = llm.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        temperature=0.2,
        **thinking_off(),  # Evon thinks by default; a one-line adaptation does not need it
        messages=[{"role": "system", "content": system}, {"role": "user", "content": text}],
    )
    tokens = response.usage.total_tokens if response.usage else 0
    return response.choices[0].message.content.strip(), tokens


def translation_state(text: str | None, record: dict | None, source: str, brand_name: str | None, checked: bool) -> str:
    """Does a saved translation still belong to the source line? "ok", "translate" (Evon can redo it) or "check" (a person must)."""
    if text is None:
        return "translate"
    by_evon = bool(record) and text == record.get("evon")
    if not record or checked:
        return "ok"
    if record["source"] == source:
        return "translate" if by_evon and record.get("brand_name") != brand_name else "ok"
    if text != record["used"]:
        return "ok"  # you changed the translation too
    return "translate" if by_evon else "check"


def first_sources(rows: list[dict], source_language: str) -> dict[tuple[str, str], dict]:
    """For a folder made before translation_sources.json existed: the last translation of each line in the usage log,
    and the source line it was first voiced with."""
    runs, found = [{}], {}
    for row in rows:
        if (row["language"], row["key"]) in runs[-1]:  # the log starts this line again, so this is the next run
            runs.append({})
        runs[-1][row["language"], row["key"]] = row["text"]
    for run in runs:
        for (lang, key), text in run.items():
            source = run.get((source_language, key))
            if text and source and lang != source_language and found.get((lang, key), {}).get("used") != text:
                found[lang, key] = {"source": source, "used": text}
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--consent", type=Path, default=HERE / "consent.json")
    parser.add_argument("--campaign", type=Path, default=HERE / "campaign.json")
    parser.add_argument("--translations", type=Path, help="reuse saved translations, skip the LLM")
    parser.add_argument("--checked", action="store_true",
                        help="you have checked that the translations still fit the source lines you changed")
    parser.add_argument("--out", type=Path, default=HERE / "out/brand_voice")
    args = parser.parse_args()

    consent = json.loads(args.consent.read_text(encoding="utf-8"))
    campaign = json.loads(args.campaign.read_text(encoding="utf-8"))
    reference = args.consent.parent / consent["reference_file"]
    for line in campaign["lines"]:
        check_tags(line["text"])

    # 1. Consent first: brand, expiry and languages, before anything is sent.
    blocked = check_consent(consent, campaign, dt.date.today())
    languages = [lang for lang in campaign["languages"] if lang not in blocked]
    length = seconds(reference)
    if not 5 <= length <= 30:
        raise ValueError(f"The reference recording is {length:.1f} s. Voice cloning needs 5 to 30 s of clean speech.")

    tts = TimbreClient()  # checks GNANI_API_KEY
    key = tts.api_key
    statement = verify_statement(key, reference, consent)
    found = statement if statement.startswith("(dry run") else f"statement found in {reference.name}"
    print(f"Consent {consent['consent_id']}: {found} ({length:.1f} s)")
    for lang, reason in blocked.items():
        print(f"  {lang} blocked: {reason}")

    # 2. Clone once. The embedding is cached and reused while the reference file is unchanged.
    args.out.mkdir(parents=True, exist_ok=True)
    ref_sha = sha256(reference.read_bytes())
    voice_path = args.out / "brand_voice.json"
    saved = json.loads(voice_path.read_text(encoding="utf-8")) if voice_path.exists() else {}
    if saved.get("reference_sha256") == ref_sha:
        embedding = saved["speaker_embedding"]
        print(f"Brand voice: reusing {voice_path.name}")
    else:
        embedding = embed(key, reference)
        voice_path.write_text(json.dumps({"consent_id": consent["consent_id"], "reference_sha256": ref_sha,
                                          "speaker_embedding": embedding}, indent=2), encoding="utf-8")
        print(f"Brand voice: new embedding {embedding['shape']} saved to {voice_path.name}")
    ref_vector = vector(embedding)
    embedding_sha = sha256(embedding["embedding"].encode())

    # Clips already rendered and passed with this exact text and voice: not paid for twice.
    log_path = args.out / "usage_log.jsonl"
    done, logged = {}, []
    if log_path.exists():
        logged = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
        for row in logged:
            if row["status"] in ("ok", "ok, reused"):
                done[(row["language"], row["key"])] = row
            elif row["file"]:  # a later clip was made and rejected, and it replaced the good one
                done.pop((row["language"], row["key"]), None)

    # 3. Adapt the copy into each language with Evon (cached), or load saved translations.
    # translation_sources.json remembers which source line each translation belongs to, so an old offer can't stay live.
    cache_path, sources_path = args.out / "translations.json", args.out / "translation_sources.json"
    records = json.loads(sources_path.read_text(encoding="utf-8")) if sources_path.exists() else {}
    brand_names = campaign.get("brand_names", {})
    tokens, llm = 0, None
    if args.translations:
        translations = json.loads(args.translations.read_text(encoding="utf-8"))
    else:
        translations = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    states, old_sources = {}, first_sources(logged, campaign["source_language"])
    for lang in languages:
        for line in campaign["lines"]:
            text, record = translations.get(lang, {}).get(line["key"]), records.get(lang, {}).get(line["key"])
            if text is not None and not record and (lang, line["key"]) in old_sources:
                record = records.setdefault(lang, {})[line["key"]] = old_sources[lang, line["key"]]
            state = translation_state(text, record, line["text"], brand_names.get(lang), args.checked)
            states[lang, line["key"]] = "check" if args.translations and state == "translate" and text is not None else state
    sources_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    if not args.translations:
        todo = [lang for lang in languages if lang != campaign["source_language"]
                and any(states[lang, line["key"]] == "translate" for line in campaign["lines"])]
        if todo:
            llm_key = llm_api_key()
            missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
            if missing:
                raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --translations to reuse saved translations.")
            import logging

            from openai import OpenAI

            logging.getLogger("httpx").setLevel(logging.WARNING)  # keep request URLs out of the output
            llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    # 4. Render every line in the cloned voice, then check it: words with Prisma, voice with a fresh embedding.
    report, billable = [], 0
    prisma_seconds = 0.0 if os.getenv("TIMBRE_DRY_RUN") else length  # the statement check sent the reference
    topic = f"{campaign['brand']} radio ad"
    with open(log_path, "a", encoding="utf-8") as log:
        for lang in campaign["languages"]:
            for line in campaign["lines"]:
                source, status, text, file = line["text"], "ok", "", ""
                voice_score = words_score = None
                if lang in blocked:
                    status = blocked[lang]
                elif lang == campaign["source_language"]:
                    text = source
                else:
                    text, state = translations.get(lang, {}).get(line["key"]), states[lang, line["key"]]
                    record = records.setdefault(lang, {}).setdefault(line["key"], {})
                    if state == "translate" and llm is not None:
                        brand_name = brand_names.get(lang)
                        for _ in range(2):  # one retry if the reply mixes scripts or loses a tag
                            text, used = translate(llm, source, lang, campaign["brand"], brand_name)
                            tokens += used
                            if not wrong_script(text, lang) and TAG_RE.findall(text) == TAG_RE.findall(source):
                                break
                        translations.setdefault(lang, {})[line["key"]] = text
                        cache_path.write_text(json.dumps(translations, ensure_ascii=False, indent=2), encoding="utf-8")
                        record.update(evon=text, brand_name=brand_name)
                    if text is not None and state != "check":
                        record.update(source=source, used=text)
                        sources_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
                    if text is None:
                        status, text = "missing translation", ""
                    elif state == "check":
                        status = "source line changed, check the translation, needs review"
                    elif wrong_script(text, lang):
                        status = f"wrong script {''.join(wrong_script(text, lang))}, needs review"
                    elif TAG_RE.findall(text) != TAG_RE.findall(source):
                        status = "tags changed in translation, needs review"
                    else:
                        check_tags(text)
                path = args.out / lang / f"{line['key']}.wav"
                old = done.get((lang, line["key"]))
                if status == "ok" and old and old["text"] == text and old["embedding_sha256"] == embedding_sha \
                        and path.exists() and old.get("file_sha256", "") in ("", sha256(path.read_bytes())):
                    status, file = "ok, reused", old["file"]
                    voice_score, words_score = old["voice_match"], old["words_match"]
                    print(f"  {lang} {line['key']:<8} unchanged, reusing {file}")
                elif status == "ok":
                    synthesize_cloned(key, text, embedding, path)
                    billable += len(text)
                    clip = seconds(path)
                    heard = transcribe(key, path, lang, topic)
                    prisma_seconds += clip
                    words_score = round(words_match(text, heard), 2)
                    voice_score = round(cosine(ref_vector, vector(embed(key, path))), 2)
                    if clip < 0.3:
                        status = "no audio"
                    elif voice_score < VOICE_MATCH_MIN:
                        status = "voice drifted, needs review"
                    elif words_score < WORDS_MATCH_MIN:
                        status = "words differ, needs review"
                    file = str(path.relative_to(args.out))
                    print(f"  {lang} {line['key']:<8} {clip:4.1f}s  voice {voice_score:.2f}  words {words_score:.2f}  {status}")
                    print(f"           heard: {heard}")
                else:
                    print(f"  {lang} {line['key']:<8} skipped: {status}")
                row = {"time": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                       "campaign": campaign["campaign"], "consent_id": consent["consent_id"],
                       "reference_sha256": ref_sha, "embedding_sha256": embedding_sha, "model": CLONE_MODEL,
                       "language": lang, "key": line["key"], "text": text, "file": file,
                       "file_sha256": sha256(path.read_bytes()) if file else "",
                       "voice_match": voice_score, "words_match": words_score, "status": status}
                log.write(json.dumps(row, ensure_ascii=False) + "\n")  # append-only: one line per render or refusal
                report.append(row)

    with open(args.out / "report.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["language", "key", "status", "voice_match", "words_match", "file", "text"],
                                extrasaction="ignore")
        writer.writeheader()
        writer.writerows(report)
    ready = sum(r["status"].startswith("ok") for r in report)
    print(f"Saved {ready} clips, {len(report) - ready} skipped or flagged, log in {log_path}")
    print(f"Billable characters: {billable}. Prisma audio: {prisma_seconds:.1f} s. Evon tokens: {tokens}")


if __name__ == "__main__":
    run(main)
