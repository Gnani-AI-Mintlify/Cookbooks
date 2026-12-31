"""Make an interactive audio story: one web page that plays a scene, asks the listener to choose, and carries on.

Check the story for dead ends, missing scenes and loops. Nothing is sent, and no key is needed:
    python3 make_story.py check --story story.txt
Voice every scene once with Timbre 3 and make the page:
    python3 make_story.py make --story story.txt --out out/story
"""

from __future__ import annotations

import argparse
import base64
import difflib
import hashlib
import html
import io
import json
import os
import re
import sys
import unicodedata
import wave
from array import array
from collections import deque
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

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished run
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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech; the WAV files are only kept on this computer
MP3_KBPS = 64  # about half a megabyte a minute, so a whole story fits in one page
MAX_LINE = 1000  # characters in one line, about 80 seconds (Timbre takes up to 2,048)
MAX_CHOICES = 4  # a listener has to remember them all, and words.json has the numbers up to four
LINE_GAP, CHOICE_GAP = 0.35, 0.5  # seconds of silence between two spoken lines, and between two choices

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
ARROW_RE = re.compile(r"\s*(?:[-–—=]+>|→)\s*")
INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"))  # joiners that make two equal names differ
KEYWORDS = ("TITLE", "LANGUAGE", "ABOUT", "SCENE", "CHOICE", "GO", "ENDING")


# ---------------------------------------------------------------------------
# Reading story.txt: every problem is collected, so a writer sees them all at once
# ---------------------------------------------------------------------------

def name_key(name: str) -> str:
    """Two spellings of a name that look the same are the same name: capitals, spaces and joiners don't count."""
    return " ".join(unicodedata.normalize("NFC", name).translate(INVISIBLE).casefold().split())


def plain(text: str) -> str:
    """The words a listener reads on the page: no audio tags, no double spaces."""
    return " ".join(TAG_RE.sub(" ", text).split())


def text_problem(text: str) -> str:
    """What is wrong with a text that will be spoken, or an empty string."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        return f"Unknown audio tag(s) {unknown}. Timbre drops unknown tags without telling you, so fix them first."
    if re.search(r"[<>]", TAG_RE.sub("", text)):
        return "There is a stray < or >. Write tags like <sigh>, with nothing missing."
    for words in re.findall(r"[\[(]([^\])]+)[\])]", text):  # (laughs) or [giggle] would be read aloud
        tag = next((t for t in (words.lower(), words.lower() + "s", words.lower()[:-1]) if t in ALLOWED_TAGS), "")
        if tag:
            return f'"{words}" is in the wrong brackets, so it would be read aloud. Write <{tag}>.'
    if not re.search(r"\w", plain(text)):
        return "There are no words to say here."
    if len(text) > MAX_LINE:
        return f"This line has {len(text)} characters. The most is {MAX_LINE}. Split it into two lines."
    return ""


class Story:
    """story.txt as Python data. scenes is a dict in file order; the first scene is where the story starts."""

    def __init__(self, path: Path):
        self.path = path
        self.title = self.about = ""
        self.language = ""
        self.voices: dict[str, str] = {}
        self.names: dict[str, str] = {}
        self.scenes: dict[str, dict] = {}
        self.problems: list[tuple[int, str]] = []

    def problem(self, line: int, message: str) -> None:
        self.problems.append((line, message))

    def near(self, wrong: str, known: dict) -> str:
        close = difflib.get_close_matches(name_key(wrong), list(known), n=1)
        return f' Did you mean "{known[close[0]]}"?' if close else ""


def read_text(path: Path) -> str:
    if path.is_dir():
        raise ValueError(f"{path} is a folder. Give the name of the story file, like my_story.txt.")
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} isn't saved as UTF-8 text. Save it again and choose UTF-8.") from None


def read_story(path: Path) -> Story:
    story, scene, unknown = Story(path), None, set()
    for number, raw in enumerate(read_text(path).splitlines(), 1):
        line = " ".join(unicodedata.normalize("NFC", raw).split())
        if not line or line.startswith("#"):
            continue
        word, colon, text = (part.strip() for part in line.partition(":"))
        kind = word.upper()
        if not colon:
            story.problem(number, f'"{line[:40]}" has no name in front. Start it with a speaker, like NARRATOR: ...')
        elif not text:
            story.problem(number, f"There is nothing after {word}:")
        elif kind.startswith("VOICE "):
            add_voice(story, number, word[6:].strip(), text)
        elif kind == "VOICE":
            story.problem(number, "Write the speaker before the colon, like VOICE NARRATOR: Vasudha")
        elif kind in ("TITLE", "LANGUAGE", "ABOUT"):
            if getattr(story, kind.lower()):
                story.problem(number, f"There is already a {kind}: line above. Keep one.")
            setattr(story, kind.lower(), text)
        elif kind == "SCENE":
            key = name_key(text)
            if key in story.scenes:
                story.problem(number, f'There is already a scene called "{text}", on line {story.scenes[key]["line"]}.')
            scene = {"name": text, "line": number, "lines": [], "choices": [], "go": None, "ending": None, "broken": False}
            story.scenes.setdefault(key, scene)
        elif kind in KEYWORDS or name_key(word) in story.voices:
            if scene is None:
                story.problem(number, f"{word}: comes before the first SCENE: line.")
            elif kind in KEYWORDS:
                add_way_on(story, scene, number, kind, text)
            else:
                add_line(story, scene, number, name_key(word), text)
        else:
            if scene:
                scene["broken"] = True
            if len(word.split()) > 3:  # a sentence with a colon in it, such as "The clock showed 5:30"
                story.problem(number, f'"{word[:40]}..." has no speaker in front. Start the line with one, like NARRATOR: ...')
            elif name_key(word) not in unknown:  # one message for each name, not for each of its lines
                story.problem(number, f'"{word[:40]}" has no voice. Add a line VOICE {word[:40]}: with one of the 13 voices '
                                      f"near the top, above the first scene.{story.near(word, story.names)}")
            unknown.add(name_key(word))
    check_settings(story)
    check_scenes(story)
    if story.problems:
        listed = "\n".join(f"  line {n}: {message}" if n else f"  {message}" for n, message in sorted(story.problems))
        raise ValueError(f"{path.name} has {len(story.problems)} problem(s). Nothing was sent.\n{listed}")
    return story


def add_voice(story: Story, number: int, speaker: str, voice: str) -> None:
    if speaker.upper() in KEYWORDS:
        story.problem(number, f"A speaker can't be called {speaker}, because that word has its own meaning here.")
    if voice not in VOICES:
        story.problem(number, f'"{voice}" is not a voice this cookbook uses. Choose one of: {", ".join(VOICES)}.')
    if name_key(speaker) in story.voices:
        story.problem(number, f"{speaker} already has a voice. Keep one VOICE line for each speaker.")
    story.voices[name_key(speaker)] = voice
    story.names[name_key(speaker)] = speaker


def add_line(story: Story, scene: dict, number: int, speaker: str, text: str) -> None:
    if scene["choices"] or scene["go"] or scene["ending"]:
        story.problem(number, "This line comes after CHOICE, GO or ENDING. Move it above them.")
    if wrong := text_problem(text):
        story.problem(number, wrong)
    scene["lines"].append((speaker, text))


def add_way_on(story: Story, scene: dict, number: int, kind: str, text: str) -> None:
    if kind == "CHOICE":
        parts = ARROW_RE.split(text)
        if len(parts) != 2 or not all(parts):
            story.problem(number, "Write a choice like this: CHOICE: To cross the bridge -> bridge")
            scene["broken"] = True
            return
        label = parts[0].rstrip(" ,.;:!?।")  # "press one" follows it in the same sentence
        if wrong := text_problem(label):
            story.problem(number, wrong)
        if name_key(label) in (name_key(c["label"]) for c in scene["choices"]):
            story.problem(number, f'"{label}" is already a choice in this scene.')
        scene["choices"].append({"label": label, "to": parts[1], "line": number})
        return
    if scene[kind.lower()]:
        story.problem(number, f"This scene already has {kind}. Keep one.")
    if kind == "ENDING" and (wrong := text_problem(text)):
        story.problem(number, wrong)
    scene[kind.lower()] = {"to": text, "line": number} if kind == "GO" else text


def check_settings(story: Story) -> None:
    if not story.title:
        story.problem(0, "There is no TITLE: line.")
    if not story.language:
        story.problem(0, "There is no LANGUAGE: line. Write LANGUAGE: hi-IN or LANGUAGE: en-IN.")
    if "narrator" not in story.voices:
        story.problem(0, "There is no VOICE NARRATOR: line. The narrator reads the choices.")
    if not story.scenes:
        story.problem(0, "There are no scenes. Add a SCENE: line.")


# ---------------------------------------------------------------------------
# The shape of the story: dead ends, missing scenes, lost scenes and loops with no way out
# ---------------------------------------------------------------------------

def ways_on(scene: dict) -> list[dict]:
    return [*scene["choices"], *([scene["go"]] if scene["go"] else [])]


def reach(start: list[str], links: dict[str, list[str]]) -> set[str]:
    seen, waiting = set(start), deque(start)
    while waiting:
        for to in links.get(waiting.popleft(), []):
            if to not in seen:
                seen.add(to)
                waiting.append(to)
    return seen


def check_scenes(story: Story) -> None:
    scenes, names = story.scenes, {key: s["name"] for key, s in story.scenes.items()}
    links: dict[str, list[str]] = {}
    back: dict[str, list[str]] = {}
    stops = []  # scenes where the story ends, on purpose or by mistake
    for key, scene in scenes.items():
        name, line = scene["name"], scene["line"]
        kinds = [bool(scene["choices"]), bool(scene["go"]), bool(scene["ending"])]
        broken = scene["broken"]  # a line in it could not be read, so counting what is there would mislead
        if not scene["lines"] and not broken:
            story.problem(line, f'Scene "{name}" has nothing to say. Add a line such as NARRATOR: ...')
        if not any(kinds) and not broken:
            story.problem(line, f'Scene "{name}" leads nowhere. End it with CHOICE: lines, GO: or ENDING:')
        if sum(kinds) > 1:
            story.problem(line, f'Scene "{name}" mixes CHOICE, GO and ENDING. Keep one kind.')
        if len(scene["choices"]) == 1 and not broken:
            story.problem(line, f'Scene "{name}" has only one choice. Add another, or write GO: {scene["choices"][0]["to"]}')
        if len(scene["choices"]) > MAX_CHOICES:
            story.problem(line, f'Scene "{name}" has {len(scene["choices"])} choices. The most is {MAX_CHOICES}, '
                                "because a listener has to remember them.")
        missing = [way for way in ways_on(scene) if name_key(way["to"]) not in scenes]
        for way in missing:
            story.problem(way["line"], f'There is no scene called "{way["to"]}".{story.near(way["to"], names)}')
        links[key] = [name_key(way["to"]) for way in ways_on(scene) if way not in missing]
        for to in links[key]:
            back.setdefault(to, []).append(key)
        if missing or broken or scene["ending"] or not any(kinds):
            stops.append(key)
    if not scenes:
        return
    if not any(scene["ending"] for scene in scenes.values()):
        story.problem(0, "The story has no ending. Add ENDING: to at least one scene.")
    reached, finishing = reach([next(iter(scenes))], links), reach(stops, back)
    unread = any(scene["broken"] for scene in scenes.values())  # its paths are unknown, so "nobody can reach" could be wrong
    for key in (k for k in scenes if k not in reached and not unread):
        story.problem(scenes[key]["line"], f'Nobody can reach scene "{names[key]}". No path from the first scene leads to it.')
    trapped = [key for key in scenes if key in reached and key not in finishing]
    if trapped:
        listed = ", ".join(f'"{names[key]}"' for key in trapped)
        story.problem(scenes[trapped[0]]["line"], f"This is a loop with no way out: {listed}. Every path from here leads "
                                                  "back here. Let one choice lead to an ending.")


def shortest_routes(story: Story) -> dict[str, list[int]]:
    """For every scene, the numbers a listener presses to get there soonest."""
    first = next(iter(story.scenes))
    routes, waiting = {first: []}, deque([first])
    while waiting:
        key = waiting.popleft()
        scene = story.scenes[key]
        for number, way in enumerate(ways_on(scene), 1):
            to = name_key(way["to"])
            if to not in routes:
                routes[to] = routes[key] + ([number] if scene["choices"] else [])
                waiting.append(to)
    return routes


def load_words(story: Story) -> dict:
    """The ready-made sentences and button names in the story's language."""
    try:
        words = json.loads(read_text(HERE / "words.json"))
    except json.JSONDecodeError as error:
        raise ValueError(f"words.json is broken near line {error.lineno}: {error.msg}. Look for a missing comma or quote.") from None
    story.language = next((code for code in words if code.lower() == story.language.lower()), story.language)
    if story.language not in words:
        raise ValueError(f'"{story.language}" is not in words.json. Use one of: {", ".join(words)}. '
                         "To add a language, copy a block in words.json and translate it.")
    check_words(words[story.language], words["en-IN"], story.language)
    return words[story.language]


def check_words(mine: dict, english: dict, language: str) -> None:
    """A translated block must have every text of the English one, with the same {placeholders}. Checked before anything is sent."""
    for part, texts in english.items():
        for name, text in texts.items():
            translated = mine.get(part, {}).get(name)
            if not translated or type(translated) is not type(text) or len(translated) < (len(text) if name == "numbers" else 1):
                raise ValueError(f'words.json: "{name}" is missing or incomplete under "{part}" in the {language} block.')
            for placeholder in re.findall(r"\{\w+\}", text) if isinstance(text, str) else []:
                if placeholder not in translated:
                    raise ValueError(f'words.json: "{name}" in the {language} block must contain {placeholder}.')


def cmd_check(args) -> None:
    story = read_story(args.story)
    load_words(story)
    routes = shortest_routes(story)
    endings = [key for key, scene in story.scenes.items() if scene["ending"]]
    print(f"No problems found. {story.title}: {len(story.scenes)} scenes, {len(endings)} ending(s).")
    print("Shortest way to each ending (the numbers to press):")
    for key in endings:
        print(f"  {' '.join(map(str, routes[key])):<10} {story.scenes[key]['ending']}")


# ---------------------------------------------------------------------------
# make: one Timbre request per spoken line, then one page with all the sound inside
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> array | None:
    """The samples of a saved clip, or None if it is missing or damaged, so it is voiced again."""
    try:
        with wave.open(io.BytesIO(path.read_bytes())) as w:
            if (w.getsampwidth(), w.getnchannels(), w.getframerate()) != (2, 1, AUDIO["sample_rate"]):
                return None
            samples = array("h", w.readframes(w.getnframes()))
    except (OSError, EOFError, wave.Error, ValueError):
        return None
    return samples or None


class ClipStore:
    """Every spoken line, saved in clips/ under a name made from its text, voice, language and audio settings.

    A name made from the content means that moving a scene never sends its lines again.
    """

    def __init__(self, folder: Path, client: TimbreClient, language: str):
        self.folder, self.client, self.language, self.sent = folder, client, language, 0
        self.test = bool(os.getenv("TIMBRE_DRY_RUN"))
        self.used_beep = False

    def get(self, text: str, voice: str) -> array:
        entry = {"text": text, "voice": voice, "language": self.language, "model": MODEL, "audio": AUDIO}
        key = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()[:16]
        real, beep = self.folder / f"{key}.wav", self.folder / f"{key}_test.wav"
        samples = read_wav(real)
        if samples is None and self.test:  # beeps have their own names, so a real run never uses one
            samples = read_wav(beep)
            self.used_beep = True
        if samples is None:
            path = beep if self.test else real
            self.client.synthesize(text, voice=voice, language=self.language, audio_config=AUDIO, output_file=path)
            self.sent += len(text)
            samples = read_wav(path)
            if samples is None:
                path.unlink(missing_ok=True)
                raise ValueError("Timbre sent audio in an unexpected format. Expected 16-bit mono WAV. Run it again.")
        return samples

    def join(self, lines: list[tuple[str, str]], gap: float) -> array:
        """Several (voice, text) lines as one recording, with a short silence between them."""
        joined = array("h")
        for voice, text in lines:
            if joined:
                joined.extend(array("h", bytes(2 * int(gap * AUDIO["sample_rate"]))))
            joined.extend(self.get(text, voice))
        return joined


def to_mp3(samples: array) -> str:
    """The recording as MP3, written as text (base64) so it can sit inside the page."""
    import lameenc

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(MP3_KBPS)
    encoder.set_in_sample_rate(AUDIO["sample_rate"])
    encoder.set_channels(1)
    encoder.set_quality(2)
    encoder.silence()
    return base64.b64encode(encoder.encode(samples.tobytes()) + encoder.flush()).decode()


def spoken_choices(labels: list[str], words: dict, voice: str) -> list[tuple[str, str]]:
    """"To cross the bridge, press one." The action comes before the number, so nobody has to remember a number."""
    return [(voice, words["choice"].replace("{number}", words["numbers"][i]).replace("{choice}", label))
            for i, label in enumerate(labels)]


def cmd_make(args) -> None:
    story = read_story(args.story)
    words = load_words(story)
    template = (HERE / "player_template.html").read_text(encoding="utf-8")
    store = ClipStore(args.out / "clips", TimbreClient(), story.language)
    try:
        store.folder.mkdir(parents=True, exist_ok=True)  # before the first request, so a wrong --out costs nothing
    except (FileExistsError, NotADirectoryError):
        raise ValueError(f"--out must be a folder, but {args.out} is a file, or is inside one. Nothing was sent.") from None
    narrator, rate = story.voices["narrator"], AUDIO["sample_rate"]
    scenes, total = {}, 0.0
    for key, scene in story.scenes.items():
        before = store.sent
        lines = [(story.voices[who], text) for who, text in scene["lines"]]
        if scene["ending"]:
            lines.append((narrator, words["spoken"]["ending"].replace("{ending}", scene["ending"].rstrip(" .।"))))
        sound = store.join(lines, LINE_GAP)
        ask = store.join(spoken_choices([c["label"] for c in scene["choices"]], words["spoken"], narrator), CHOICE_GAP)
        scenes[key] = {
            "words": [{"who": story.names[who] if who != "narrator" else "", "text": plain(text)} for who, text in scene["lines"]],
            "sound": to_mp3(sound), "ask": to_mp3(ask) if ask else "",
            "choices": [{"label": plain(c["label"]), "to": name_key(c["to"])} for c in scene["choices"]],
            "go": name_key(scene["go"]["to"]) if scene["go"] else "", "ending": plain(scene["ending"] or ""),
        }
        seconds = (len(sound) + len(ask)) / rate
        total += seconds
        way = "ending" if scene["ending"] else "goes on" if scene["go"] else f"{len(scene['choices'])} choices"
        print(f"  {scene['name']:<14}  {way:<9}  {seconds:>5.1f}s  {'voiced now' if store.sent > before else 'already saved'}")
    menu = spoken_choices([words["page"]["restart"], words["page"]["last_choice"]], words["spoken"], narrator)
    data = {"title": plain(story.title), "about": plain(story.about), "language": story.language, "words": words["page"],
            "first": next(iter(scenes)), "scenes": scenes, "help": to_mp3(store.get(words["spoken"]["help"], narrator)),
            "menu": to_mp3(store.join(menu, CHOICE_GAP)), "test": store.used_beep}

    # Written last, so a run that stops halfway leaves the old story working.
    page = args.out / ("test.html" if store.used_beep else "index.html")
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")  # no text can close the script tag early
    filled = template.replace("PAGE_LANGUAGE", story.language, 1).replace("PAGE_TITLE", html.escape(data["title"]), 1)
    page.write_text(filled.replace("/*STORY_DATA*/null", text), encoding="utf-8", newline="\n")
    if not store.used_beep:  # the test page and its beeps have done their job
        for old in [args.out / "test.html", *store.folder.glob("*_test.wav")]:
            old.unlink(missing_ok=True)
    print(f"Saved {len(scenes)} scenes to {shown(page)} ({total:.0f} s of audio, {page.stat().st_size / 1e6:.1f} MB). "
          f"Characters: {store.sent}")


def shown(path: Path) -> str:
    """A short path when it is under the current folder."""
    try:
        short = os.path.relpath(path)
    except ValueError:  # on another drive (Windows)
        return str(path)
    return str(path) if short.startswith("..") else short


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi into a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="look for dead ends, missing scenes and loops; sends nothing")
    check.add_argument("--story", type=Path, default=HERE / "story.txt", help="the file with your story")
    make = sub.add_parser("make", help="voice the story with Timbre 3 and make the web page")
    make.add_argument("--story", type=Path, default=HERE / "story.txt", help="the file with your story")
    make.add_argument("--out", type=Path, default=HERE / "out/story")
    args = parser.parse_args()
    {"check": cmd_check, "make": cmd_make}[args.command](args)


if __name__ == "__main__":
    run(main)
