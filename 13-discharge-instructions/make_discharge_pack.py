"""Turn a clinician's discharge notes into slow, repeated audio and a printed sheet with a QR code, in the patient's language.

Usage:
    python3 make_discharge_pack.py draft   --notes discharge.json --out out/discharge
    python3 make_discharge_pack.py approve --draft out/discharge/draft.json --by "Dr. A. Sharma"
    python3 make_discharge_pack.py render  --draft out/discharge/draft.json --out out/discharge

draft translates with Evon, approve records who checked the exact text, and render
refuses to voice or print anything that has not been approved or was edited afterwards.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import logging
import os
import re
import secrets
import wave
from datetime import datetime, timezone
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
logging.getLogger("httpx").setLevel(logging.WARNING)  # never log request URLs or headers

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

AUDIO = AudioConfig(sample_rate=24000)  # speech only, small files for a phone link
SPEED = 1.0  # 0.8, 1.0 or 1.2; medicines and warnings are also slowed with <slow>
GAP_MS = {"line": 700, "section": 1400}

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


LANGUAGE_NAMES = {
    "hi-IN": "Hindi", "en-IN": "Indian English", "ta-IN": "Tamil", "te-IN": "Telugu",
    "kn-IN": "Kannada", "ml-IN": "Malayalam", "mr-IN": "Marathi", "bn-IN": "Bengali",
    "gu-IN": "Gujarati", "pa-IN": "Punjabi",
}
TIMES = ("morning", "afternoon", "night")
TIME_WORDS = {"morning": "in the morning", "afternoon": "in the afternoon", "night": "at night"}

# Fixed English text around the clinician's notes. Spoken lines are read out; labels only go on the sheet.
SPOKEN = {
    "intro": "These are your discharge instructions. Please listen carefully. Each medicine is said twice.",
    "medicines_header": "Your medicines.",
    "care_header": "Looking after yourself at home.",
    "warning_header": "Come back to the hospital at once if you have any of these.",
    "follow_up_header": "Your next visit.",
}
LABELS = {
    "again": "Once more:",
    "title": "Discharge instructions",
    "medicine": "Medicine",
    "morning": "Morning",
    "afternoon": "Afternoon",
    "night": "Night",
    "days": "Days",
    "scan": "Scan this code with your phone to hear these instructions again.",
}

PROMPT = (
    "You translate hospital discharge instructions for a patient who will hear them read aloud and "
    "read them on a printed sheet. Translate into simple, warm, everyday {language}, as a nurse would "
    "say it to an elderly patient. Do not add, drop or change any medical fact. Write medicine names "
    "the way they sound, in {language} script. Write every number with the digits 0-9, exactly as in "
    "the English. Reply with one JSON object that has exactly the same keys, and nothing else."
)


def digits(text: str) -> list[str]:
    return sorted(re.findall(r"\d+", text))


def medicine_sentence(med: dict) -> str:
    """Build the English line from the structured fields, so the doctor's numbers stay exact."""
    bad = [t for t in med["times"] if t not in TIMES]
    if bad or not med["times"]:
        raise ValueError(f"{med['name']}: times must be some of {', '.join(TIMES)}, got {med['times']}.")
    when = " and ".join(TIME_WORDS[t] for t in med["times"])
    return f"{med['name']}. Take {med['dose']} {when}, {med['food']}, for {med['days']} days."


def build_lines(notes: dict) -> list[dict]:
    """Every piece of text the patient will hear or read, in order, in English."""
    lines = [{"id": "intro", "kind": "intro", "en": SPOKEN["intro"]},
             {"id": "medicines_header", "kind": "header", "en": SPOKEN["medicines_header"]}]
    for n, med in enumerate(notes["medicines"], start=1):
        lines.append({"id": f"medicine_{n}", "kind": "medicine", "en": medicine_sentence(med)})
    lines.append({"id": "care_header", "kind": "header", "en": SPOKEN["care_header"]})
    for n, text in enumerate(notes["care"], start=1):
        lines.append({"id": f"care_{n}", "kind": "care", "en": text})
    lines.append({"id": "warning_header", "kind": "header", "en": SPOKEN["warning_header"]})
    for n, text in enumerate(notes["warning_signs"], start=1):
        lines.append({"id": f"warning_{n}", "kind": "warning", "en": text})
    lines.append({"id": "follow_up_header", "kind": "header", "en": SPOKEN["follow_up_header"]})
    lines.append({"id": "follow_up", "kind": "follow_up", "en": notes["follow_up"]})
    lines += [{"id": f"label_{k}", "kind": "label", "en": v} for k, v in LABELS.items()]
    return lines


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


def ask_evon(llm, source: dict[str, str], language: str, usage: dict) -> dict[str, str]:
    system = PROMPT.format(language=LANGUAGE_NAMES[language])
    nums = sorted({d for text in source.values() for d in digits(text)})
    if nums:  # naming the numbers stops the model writing them as words or in another script
        system += f" These numbers must appear as digits: {', '.join(nums)}."
    response = llm.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        temperature=0.2,
        **thinking_off(),  # Evon thinks by default; translation does not need it
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": json.dumps(source, ensure_ascii=False, indent=1)}],
    )
    usage["calls"] += 1
    if response.usage:
        usage["tokens"] += response.usage.total_tokens
    reply = response.choices[0].message.content or ""
    match = re.search(r"\{.*\}", reply, re.S)
    try:
        data = json.loads(match.group(0)) if match else {}
    except json.JSONDecodeError:
        data = {}
    return {k: str(v).strip() for k, v in data.items() if k in source and str(v).strip()}


def problems(line: dict) -> str:
    """Why a translated line can't be approved yet, or '' if it is fine."""
    if not line.get("text", "").strip():
        return "missing translation"
    if TAG_RE.search(line["text"]):
        return "has an audio tag; the script adds tags itself"
    if digits(line["text"]) != digits(line["en"]):
        return f"numbers differ from the English ({' '.join(digits(line['en'])) or 'none'})"
    return ""


def approval_hash(draft: dict) -> str:
    """Fingerprint of the whole draft and who approved it, and when. Any edit changes it."""
    payload = {key: value for key, value in draft.items() if key != "approval"}
    payload["lines"] = [{k: v for k, v in line.items() if k != "check"} for line in draft["lines"]]
    payload["approved"] = [draft["approval"]["by"], draft["approval"]["at"]]
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def check_folder(out: Path, patient_ref: str) -> None:
    """Stop before one patient's files are mixed with another's."""
    for name in ("draft.json", "manifest.json"):
        path = out / name
        if path.exists() and json.loads(path.read_text(encoding="utf-8")).get("patient_ref") != patient_ref:
            raise ValueError(f"{out} already holds another patient's files. Give this patient their own folder, "
                             "for example --out out/patient_2.")


# ---------- draft ----------

def cmd_draft(args) -> None:
    notes = json.loads(args.notes.read_text(encoding="utf-8"))
    language = notes["language"]
    if language not in LANGUAGE_NAMES:
        raise ValueError(f"Language {language} is not in LANGUAGE_NAMES at the top of the script.")
    check_folder(args.out, notes["patient_ref"])
    old = args.out / "draft.json"
    if old.exists() and json.loads(old.read_text(encoding="utf-8")).get("approval"):
        raise ValueError(f"{old} has been approved, so it is the record of what was approved and is not replaced. "
                         "Save the new draft in another folder, for example --out out/version_2.")
    lines = build_lines(notes)

    llm_key = llm_api_key()
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if llm_key else ["GNANI_API_KEY"])
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file to translate with Evon.")
    from openai import OpenAI  # Evon speaks the OpenAI chat API

    llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)
    usage = {"calls": 0, "tokens": 0}
    translated = ask_evon(llm, {line["id"]: line["en"] for line in lines}, language, usage)
    for line in lines:
        line["text"] = translated.get(line["id"], "")
    retry = [line for line in lines if problems(line)]
    if retry:  # one more try for lines with missing or changed numbers, one line at a time
        for line in retry:
            again = ask_evon(llm, {line["id"]: line["en"]}, language, usage)
            line["text"] = again.get(line["id"], line["text"])

    for line in lines:
        issue = problems(line)
        line["check"] = issue or "ok"
        print(f"  {line['id']:<18} {'ok' if not issue else 'CHECK: ' + issue:<10}  {line['text'][:50]}")

    draft = {"patient_ref": notes["patient_ref"], "language": language, "voice": notes["voice"],
             "notes": notes, "lines": lines, "approval": None}
    path = args.out / "draft.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(draft, ensure_ascii=False, indent=2), encoding="utf-8")
    flagged = sum(line["check"] != "ok" for line in lines)
    print(f"Saved {path} with {len(lines)} lines, {flagged} to fix. "
          f"Evon: {usage['calls']} call(s), {usage['tokens']} tokens. Next: a clinician reads it and runs approve.")


# ---------- approve ----------

def cmd_approve(args) -> None:
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    for line in draft["lines"]:
        issue = problems(line)
        line["check"] = issue or "ok"
        print(f"  {line['id']:<18} {line['en'][:38]:<38}  {line['text'][:46]}")
        if issue:
            raise ValueError(f"{line['id']}: {issue}. Fix its text in {args.draft} and approve again.")
    if not args.by.strip():
        raise ValueError("Give the approving clinician's name with --by.")
    draft["approval"] = {"by": args.by.strip(), "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    draft["approval"]["sha256"] = approval_hash(draft)
    args.draft.write_text(json.dumps(draft, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Approved by {draft['approval']['by']}. Fingerprint {draft['approval']['sha256'][:12]}. "
          f"Any later edit to {args.draft.name} needs a new approval.")


# ---------- render ----------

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


def to_speech(line: dict, again: str) -> str:
    """Medicines are read slowly and twice; warnings and the next visit are read slowly."""
    text = line["text"]
    if line["kind"] == "medicine":
        return f"<slow> {text} <pauses> {again} {text}"
    if line["kind"] in {"warning", "follow_up"}:
        return f"<slow> {text}"
    return text


def qr_svg(url: str) -> str:
    import qrcode
    from qrcode.image.svg import SvgPathImage

    image = qrcode.make(url, image_factory=SvgPathImage, box_size=8, border=2)
    return image.to_string(encoding="unicode")


def el(name: str, body: str, cls: str = "") -> str:
    """One HTML element. Built from parts so the sample-tag check never mistakes HTML for audio tags."""
    return f"<{name}{f' class={cls!r}' if cls else ''}>{body}</{name}>"


def write_sheet(path: Path, template: Path, draft: dict, url: str) -> None:
    """A one-page printable sheet: medicine grid, care, warnings, next visit, QR to the audio."""
    from string import Template

    t = {line["id"]: html.escape(line["text"]) for line in draft["lines"]}
    rows = []
    for n, med in enumerate(draft["notes"]["medicines"], start=1):
        cells = [el("td", el("b", html.escape(med["name"])))]
        cells += [el("td", "&#9679;" if time in med["times"] else "", "tick") for time in TIMES]
        cells.append(el("td", str(med["days"]), "tick"))
        rows.append(el("tr", "".join(cells)) + el("tr", f"<td colspan='5'>{t[f'medicine_{n}']}</td>", "say"))
    bullets = lambda kind: "".join(el("li", t[line["id"]]) for line in draft["lines"] if line["kind"] == kind)
    approval = draft["approval"]
    fields = {key[len("label_"):]: value for key, value in t.items() if key.startswith("label_")}
    fields.update({key: t[key] for key in ("medicines_header", "care_header", "warning_header",
                                           "follow_up_header", "follow_up")})
    fields.update(lang=draft["language"].split("-")[0], patient_ref=html.escape(draft["patient_ref"]),
                  qr=qr_svg(url), rows="\n  ".join(rows), care=bullets("care"), warnings=bullets("warning"),
                  footer=f"Approved by {html.escape(approval['by'])} on {approval['at'][:10]}. "
                         f"Text fingerprint {approval['sha256'][:12]}.")
    path.write_text(Template(template.read_text(encoding="utf-8")).substitute(fields), encoding="utf-8")


def cmd_render(args) -> None:
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    approval = draft.get("approval")
    if not approval or not all(approval.get(k) for k in ("by", "at", "sha256")):
        raise ValueError(f"{args.draft.name} has not been approved. A clinician must run: approve --by \"Name\"")
    if approval["sha256"] != approval_hash(draft):
        raise ValueError(f"{args.draft.name} was edited after {approval['by']} approved it. Approve it again before rendering.")
    check_folder(args.out, draft["patient_ref"])

    again = next(line["text"] for line in draft["lines"] if line["id"] == "label_again")
    spoken = [line for line in draft["lines"] if line["kind"] != "label"]
    speech = [to_speech(line, again) for line in spoken]
    for text in speech:  # check every line before the first paid request
        check_tags(text)

    client = TimbreClient()
    params, frames_all, tracks, billable = None, [], [], 0
    for n, (line, text) in enumerate(zip(spoken, speech), start=1):
        audio = client.synthesize(text, voice=draft["voice"], model=MODEL, language=draft["language"],
                                  speed=args.speed, audio_config=AUDIO)
        billable += len(text)
        p, frames = read_wav(audio)
        params = params or p
        path = args.out / "audio" / f"{n:02d}_{line['id']}.wav"
        write_wav(path, params, frames)
        if frames_all:
            frames_all.append(silence(params, GAP_MS["section" if line["kind"] == "header" else "line"]))
        frames_all.append(frames)
        tracks.append({"id": line["id"], "file": str(path.relative_to(args.out)),
                       "seconds": round(seconds(params, frames), 1), "text": line["text"]})
        print(f"  {line['id']:<18} {tracks[-1]['seconds']:>5.1f}s  {line['text'][:44]}")

    new = {args.out / track["file"] for track in tracks}
    for old in (args.out / "audio").glob("[0-9][0-9]_*.wav"):  # tracks of an earlier version, once the new ones are all made
        if old not in new:
            old.unlink()
    joined = b"".join(frames_all)
    write_wav(args.out / "discharge_audio.wav", params, joined)
    token = secrets.token_urlsafe(9)  # the QR link carries no name or record number
    url = args.audio_url or f"https://hospital.example/discharge/{token}"
    write_sheet(args.out / "discharge_sheet.html", args.template, draft, url)
    manifest = {"patient_ref": draft["patient_ref"], "language": draft["language"], "voice": draft["voice"],
                "speed": args.speed, "approved_by": approval["by"], "approved_at": approval["at"],
                "fingerprint": approval["sha256"], "qr_url": url,
                "total_seconds": round(seconds(params, joined), 1), "tracks": tracks}
    (args.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    if not args.audio_url:
        print(f"  QR points at {url}. Host discharge_audio there, or pass --audio-url.")
    print(f"Saved {len(tracks)} tracks, discharge_audio.wav ({manifest['total_seconds']} s), "
          f"discharge_sheet.html and manifest.json to {args.out}. Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("draft", help="translate the notes with Evon into draft.json")
    p.add_argument("--notes", type=Path, default=HERE / "discharge.json")
    p.add_argument("--out", type=Path, default=HERE / "out/discharge")
    p = sub.add_parser("approve", help="record the clinician who checked the translated text")
    p.add_argument("--draft", type=Path, default=HERE / "out/discharge/draft.json")
    p.add_argument("--by", required=True, help="name of the approving clinician")
    p = sub.add_parser("render", help="voice the approved text and print the sheet")
    p.add_argument("--draft", type=Path, default=HERE / "out/discharge/draft.json")
    p.add_argument("--out", type=Path, default=HERE / "out/discharge")
    p.add_argument("--speed", type=float, default=SPEED, help="0.8, 1.0 or 1.2")
    p.add_argument("--template", type=Path, default=HERE / "sheet_template.html")
    p.add_argument("--audio-url", help="where you will host discharge_audio; the QR code links here")
    args = parser.parse_args()
    if args.command == "render" and args.speed not in SPEEDS:
        raise ValueError("--speed must be 0.8, 1.0 or 1.2.")
    {"draft": cmd_draft, "approve": cmd_approve, "render": cmd_render}[args.command](args)


if __name__ == "__main__":
    run(main)
