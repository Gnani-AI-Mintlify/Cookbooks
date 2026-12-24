"""Keep a versioned pronunciation lexicon per language, approve each entry by ear, and voice every line through it.

Three steps, each a subcommand:
    python3 brand_lexicon.py audition --languages hi-IN ta-IN --out out/audition
        Renders each pending entry twice (as written, and with the lexicon spelling) and writes
        an audition page. Evon suggests a spelling for any entry that has none yet.
    python3 brand_lexicon.py apply --decisions decisions_hi-IN.json
        Applies the reviewer's choices from the audition page and bumps the lexicon version.
    python3 brand_lexicon.py render --script script.json --out out/render
        Voices every line through the approved entries only and writes a manifest that
        records the lexicon version and the entries each line used.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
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

AUDITION_AUDIO = AudioConfig(sample_rate=24000)  # small files for a review page
RENDER_AUDIO = AudioConfig(sample_rate=48000)    # production audio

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
    "hi-IN": ("Hindi", "Devanagari"), "mr-IN": ("Marathi", "Devanagari"), "ta-IN": ("Tamil", "Tamil"),
    "te-IN": ("Telugu", "Telugu"), "kn-IN": ("Kannada", "Kannada"), "ml-IN": ("Malayalam", "Malayalam"),
    "bn-IN": ("Bengali", "Bengali"), "gu-IN": ("Gujarati", "Gujarati"), "pa-IN": ("Punjabi", "Gurmukhi"),
}
LATIN = re.compile(r"[A-Za-z]")
# A Latin-script word with a capital letter (Kredilo, RBI, iPhone) is probably a brand or acronym.
BRANDLIKE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z0-9]*[A-Z][A-Za-z0-9]*(?![A-Za-z0-9])")


# --- The lexicon: one JSON file per language, kept in git so every change is reviewed ---

def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


def lexicon_path(folder: Path, language: str) -> Path:
    return folder / f"{language}.json"


def load_lexicon(folder: Path, language: str) -> dict:
    path = lexicon_path(folder, language)
    if not path.exists():
        have = sorted(p.stem for p in Path(folder).glob("*.json"))
        raise ValueError(f"No lexicon for language {language!r}: {path} is missing. "
                         f"Lexicons in {Path(folder).name}: {', '.join(have) or 'none'}. "
                         "Check the language codes in your script file, or add a lexicon file for this language.")
    lexicon = json.loads(path.read_text(encoding="utf-8"))
    if lexicon.get("language") != language:
        raise ValueError(f"{path.name} says language {lexicon.get('language')!r}, expected {language!r}.")
    terms = [e["term"] for e in lexicon["entries"]]
    duplicates = sorted({t for t in terms if terms.count(t) > 1})
    if duplicates:
        raise ValueError(f"{path.name} lists {', '.join(duplicates)} more than once. Keep one entry per term.")
    for entry in lexicon["entries"]:
        if entry["status"] not in {"approved", "pending", "rejected"}:
            raise ValueError(f"{path.name}: {entry['term']} has status {entry['status']!r}; "
                             "use approved, pending or rejected.")
        check_tags(entry.get("say", ""))
    return lexicon


def save_lexicon(folder: Path, lexicon: dict) -> None:
    path = lexicon_path(folder, lexicon["language"])
    path.write_text(json.dumps(lexicon, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def term_pattern(term: str) -> re.Pattern:
    """Match a whole term, so EMI never matches inside PREMIUM. Suffixes like KYC-ஐ still match."""
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])")


def apply_lexicon(text: str, lexicon: dict) -> tuple[str, list[str], list[str], list[str]]:
    """Swap approved terms for their spoken spelling, longest term first (Kredilo Flex before Kredilo).

    Pending and rejected terms stay as written: the line is still voiced, but never with a spelling
    nobody approved. Returns (spoken text, approved terms used, unapproved terms, words not in the lexicon).
    """
    spoken, held = text, []
    used, unapproved = [], []
    for entry in sorted(lexicon["entries"], key=lambda e: len(e["term"]), reverse=True):
        pattern = term_pattern(entry["term"])
        if not pattern.search(spoken):
            continue
        if entry["status"] == "approved":
            spoken = pattern.sub(entry["say"], spoken)
            used.append(entry["term"])
        else:  # park it so a shorter approved term (Kredilo inside Kredilo Flex) can't rewrite half of it
            held.append(entry["term"])
            spoken = pattern.sub(f"\0{len(held) - 1}\0", spoken)
            unapproved.append(f"{entry['term']} {entry['status']}")
    unreviewed = sorted(set(BRANDLIKE.findall(TAG_RE.sub("", spoken))))
    spoken = re.sub(r"\0(\d+)\0", lambda m: held[int(m.group(1))], spoken)
    return spoken, used, unapproved, unreviewed


# --- Evon: suggest a spelling for a new term. A person still approves it by ear. ---

SUGGEST_PROMPT = (
    "You write pronunciation respellings for a {language} text-to-speech voice. "
    "Given a brand name or acronym written in English letters, write how it should be spoken, "
    "in {script} script only. Spell acronyms letter by letter, with a space between letters, "
    "unless the note says it is said as a word. Follow the pronunciation note exactly. "
    "Reply with the respelling only: no English letters, no quotes, no explanation."
)


def make_llm():
    key = llm_api_key()
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if key else ["LLM_API_KEY"])
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-suggest and write the spellings yourself.")
    import logging

    from openai import OpenAI  # any OpenAI-compatible endpoint serving Evon

    logging.getLogger("httpx").setLevel(logging.WARNING)  # never log request URLs or headers
    return OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=key)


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


def suggest(llm, entry: dict, language: str, usage: dict) -> str:
    name, script = LANGUAGE_NAMES[language]
    for _ in range(2):  # one retry if the reply still has English letters or runs on
        response = llm.chat.completions.create(
            model=os.environ["LLM_MODEL"],
            temperature=0.2,
            **thinking_off(),  # Evon thinks by default; a one-word respelling does not need it
            messages=[
                {"role": "system", "content": SUGGEST_PROMPT.format(language=name, script=script)},
                {"role": "user", "content": f"Term: {entry['term']}\nNote: {entry.get('note') or 'none'}"},
            ],
        )
        usage["calls"] += 1
        usage["tokens"] += response.usage.total_tokens if response.usage else 0
        reply = response.choices[0].message.content.strip().strip("\"'").splitlines()[0].strip()
        if reply and not LATIN.search(reply) and not TAG_RE.search(reply) and len(reply) <= 4 * len(entry["term"]) + 10:
            return reply
    return ""


# --- audition: render each pending entry two ways and build a page to judge them by ear ---

def slug(term: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", term.lower()).strip("_") or "term"


def clip_names(entries: list[dict]) -> dict[str, str]:
    """A file name for each term. "Flexipay" and "Flexipay+" would share one, so the second gets a short code too."""
    names = {}
    for entry in entries:
        name = slug(entry["term"])
        if name in names.values():
            name += "_" + hashlib.sha1(entry["term"].encode()).hexdigest()[:6]
        names[entry["term"]] = name
    return names


def audition(args) -> None:
    llm, usage = None, {"calls": 0, "tokens": 0}
    tts = TimbreClient()
    billable = 0
    template = (HERE / "audition_template.html").read_text(encoding="utf-8")
    lexicons = {language: load_lexicon(args.lexicon, language) for language in args.languages}
    for language, lexicon in lexicons.items():  # check every language before the first paid request
        check_voice(args.voice or lexicon["audition_voice"], f"audition voice for {language}")
        if "{term}" not in lexicon["carrier"]:
            raise ValueError(f"The carrier sentence in {language}.json needs a {{term}} placeholder.")
        check_tags(lexicon["carrier"])
        for entry in lexicon["entries"]:
            check_tags(entry.get("say") or "")
    for language, lexicon in lexicons.items():
        voice = args.voice or lexicon["audition_voice"]
        clip_name = clip_names(lexicon["entries"])
        entries = [e for e in lexicon["entries"]
                   if (args.terms and e["term"] in args.terms) or (not args.terms and e["status"] == "pending")]
        out = args.out / language
        # rendered.json remembers what each clip says, so a re-run (after a 429, or once a spelling
        # changes) only pays for clips that are new or different. It also keeps Evon's suggestions.
        cache_path = out / "rendered.json"
        cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
        cache.setdefault("clips", {}), cache.setdefault("suggestions", {})
        items = []
        for entry in entries:
            suggested = False
            if not entry.get("say") and cache["suggestions"].get(entry["term"]):
                entry["say"], suggested = cache["suggestions"][entry["term"]], True
            elif not entry.get("say") and not args.no_suggest:
                llm = llm or make_llm()
                entry["say"] = suggest(llm, entry, language, usage)
                suggested = bool(entry["say"])
                if suggested:
                    cache["suggestions"][entry["term"]] = entry["say"]
            if not entry.get("say"):
                print(f"  {language} {entry['term']:<14} skipped: no spelling yet (add 'say' or let Evon suggest)")
                continue
            clips = {}
            for kind, word in (("written", entry["term"]), ("lexicon", entry["say"])):
                text = lexicon["carrier"].replace("{term}", word)
                check_tags(text)
                path = out / f"{clip_name[entry['term']]}_{kind}.wav"
                if cache["clips"].get(path.name) != f"{voice}|{text}" or not path.exists():
                    tts.synthesize(text, voice=voice, model=MODEL, language=language,
                                   audio_config=AUDITION_AUDIO, output_file=path)
                    billable += len(text)
                    cache["clips"][path.name] = f"{voice}|{text}"
                    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
                clips[kind] = path.name
            items.append({"term": entry["term"], "say": entry["say"], "note": entry.get("note", ""),
                          "status": entry["status"], "suggested_by_evon": suggested, **clips})
            source = "Evon suggestion" if suggested else "from lexicon"
            print(f"  {language} {entry['term']:<14} {entry['say']:<18} {source}")
        page = {"language": language, "lexicon_version": lexicon["version"], "voice": voice,
                "carrier": lexicon["carrier"], "items": items}
        out.mkdir(parents=True, exist_ok=True)
        (out / "audition.json").write_text(json.dumps(page, ensure_ascii=False, indent=2), encoding="utf-8")
        data = json.dumps(page, ensure_ascii=False).replace("</", "<\\/")
        (out / "index.html").write_text(template.replace("__AUDITION_DATA__", data), encoding="utf-8")
    evon = f" Evon: {usage['calls']} calls, {usage['tokens']} tokens." if usage["calls"] else ""
    print(f"Saved audition pages to {args.out}/LANG/index.html. Billable characters: {billable}.{evon}")


# --- apply: write the reviewer's decisions into the lexicon as a new version ---

def apply(args) -> None:
    decisions = json.loads(args.decisions.read_text(encoding="utf-8"))
    language, reviewer = decisions["language"], decisions.get("reviewer", "").strip()
    if not reviewer:
        raise ValueError("The decisions file has no reviewer name. Fill in your name on the audition page.")
    lexicon = load_lexicon(args.lexicon, language)
    if decisions["lexicon_version"] != lexicon["version"]:
        raise ValueError(f"These decisions were made on version {decisions['lexicon_version']} of {language}.json, "
                         f"but it is now version {lexicon['version']}. Run the audition again.")
    by_term = {e["term"]: e for e in lexicon["entries"]}
    today = datetime.date.today().isoformat()
    changes = []
    for d in decisions["decisions"]:
        entry = by_term.get(d["term"])
        if entry is None:
            raise ValueError(f"{d['term']!r} is not in {language}.json.")
        heard, say = d["heard"].strip(), d["say"].strip()
        check_tags(say)
        if d["decision"] == "approve" and say == heard:
            entry.update(say=say, status="approved", approved_by=reviewer, approved_on=today)
            change = f"approved {d['term']} as {say}"
        elif d["decision"] == "approve":  # edited on the page: nobody has heard the new spelling yet
            entry.update(say=say, status="pending")
            entry.pop("approved_by", None), entry.pop("approved_on", None)
            change = f"respelled {d['term']} as {say}, needs another audition"
        elif d["decision"] == "reject":
            entry.update(say=say if say != heard else entry.get("say", heard), status="rejected")
            entry.pop("approved_by", None), entry.pop("approved_on", None)
            change = f"rejected {d['term']} ({heard})"
        else:
            continue  # undecided: leave the entry as it was
        if d.get("comment"):
            entry["review_comment"] = d["comment"].strip()
        changes.append(change)
        print(f"  {language} {change}")
    if not changes:
        print(f"No decisions to apply. {language}.json stays at version {lexicon['version']}.")
        return
    lexicon["version"] += 1
    lexicon["changelog"].append({"version": lexicon["version"], "date": today, "by": reviewer, "changes": changes})
    save_lexicon(args.lexicon, lexicon)
    print(f"Saved {lexicon_path(args.lexicon, language)} as version {lexicon['version']}. "
          "Commit it so the change is reviewed like code.")


# --- render: voice every line through the approved entries only ---

def render(args) -> None:
    lines = json.loads(args.script.read_text(encoding="utf-8"))["lines"]
    lexicons = {lang: load_lexicon(args.lexicon, lang) for lang in sorted({line["language"] for line in lines})}
    plans, seen = [], set()
    for line in lines:  # check everything before the first paid request
        check_tags(line["text"])
        check_voice(line["voice"], line["key"])
        name = (line["language"], line["key"].lower())  # the file name; Windows and Mac ignore capitals
        if name in seen:
            raise ValueError(f"{args.script.name} uses the key '{line['key']}' twice for {line['language']}, so one clip "
                             "would replace the other. Give every line its own key.")
        seen.add(name)
        spoken, used, pending, unreviewed = apply_lexicon(line["text"], lexicons[line["language"]])
        check_tags(spoken)
        plans.append((line, spoken, used, pending, unreviewed))
    flagged = [p for p in plans if p[3] or p[4]]
    if args.strict and flagged:
        names = sorted({t.split()[0] for p in flagged for t in p[3] + p[4]})
        raise ValueError(f"{len(flagged)} line(s) use terms with no approved pronunciation: {', '.join(names)}. "
                         "Audition and approve them, or run without --strict.")

    tts = TimbreClient()
    manifest, billable = [], 0
    for line, spoken, used, pending, unreviewed in plans:
        path = args.out / line["language"] / f"{line['key']}.wav"
        tts.synthesize(spoken, voice=line["voice"], model=MODEL, language=line["language"],
                       audio_config=RENDER_AUDIO, output_file=path)
        billable += len(spoken)
        status = "ok" if not (pending or unreviewed) else "check: " + ", ".join(
            pending + [f"{t} not in lexicon" for t in unreviewed])
        manifest.append({"key": line["key"], "language": line["language"], "voice": line["voice"],
                         "file": str(path.relative_to(args.out)),
                         "lexicon_version": lexicons[line["language"]]["version"],
                         "entries_used": used, "unapproved": pending, "not_in_lexicon": unreviewed,
                         "text": line["text"], "spoken_text": spoken})
        print(f"  {line['language']} {line['key']:<12} v{lexicons[line['language']]['version']}  "
              f"{len(used)} applied  {status}")
    args.out.mkdir(parents=True, exist_ok=True)
    versions = {lang: lex["version"] for lang, lex in lexicons.items()}
    manifest = {"model": MODEL, "lexicon_versions": versions, "lines": manifest}
    (args.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(plans)} lines and manifest.json to {args.out}, {len(flagged)} to check. "
          f"Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--lexicon", type=Path, default=HERE / "lexicon", help="folder of LANG.json files (hi-IN.json, ...)")
    sub = parser.add_subparsers(dest="command", required=True)

    a = sub.add_parser("audition", help="render pending entries two ways and build a review page")
    a.add_argument("--languages", nargs="+", default=["hi-IN", "ta-IN"])
    a.add_argument("--terms", nargs="+", help="audition these terms, even if already approved")
    a.add_argument("--voice", help="override the lexicon's audition voice")
    a.add_argument("--no-suggest", action="store_true", help="skip Evon; entries with no spelling are skipped")
    a.add_argument("--out", type=Path, default=HERE / "out/audition")

    p = sub.add_parser("apply", help="write decisions from the audition page into the lexicon")
    p.add_argument("--decisions", type=Path, required=True)

    r = sub.add_parser("render", help="voice a script through the approved lexicon")
    r.add_argument("--script", type=Path, default=HERE / "script.json")
    r.add_argument("--strict", action="store_true", help="stop if any line uses a term with no approved pronunciation")
    r.add_argument("--out", type=Path, default=HERE / "out/render")
    args = parser.parse_args()

    for language in getattr(args, "languages", []):
        if language not in LANGUAGE_NAMES:
            raise ValueError(f"Unknown language {language!r}. Use one of: {', '.join(LANGUAGE_NAMES)}.")
    {"audition": audition, "apply": apply, "render": render}[args.command](args)


if __name__ == "__main__":
    run(main)
