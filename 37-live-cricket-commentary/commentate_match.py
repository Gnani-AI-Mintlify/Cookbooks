"""Turn a ball-by-ball cricket feed into spoken Hindi commentary, with Evon for the big moments and Timbre 3 for the voice.

Run the sample (the last two overs of a T20 final):
    python3 commentate_match.py

Your own match:
    python3 commentate_match.py --match my_match.json --balls my_balls.json --out out/my_match

Add --no-llm to skip Evon: the lines saved in sample_evon_lines.json are replayed, and
any other big moment gets the fixed line from match.json.

The voices, player names and fixed lines are in match.json. To read another feed format
(a CSV, your scoring app's webhook), change load_balls().
"""

from __future__ import annotations

import argparse
import json
import os
import re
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

RATE = 24000  # Hz, for every clip and commentary.wav: clear on a phone speaker, small enough to stream (16000 is smaller)
AUDIO = AudioConfig(sample_rate=RATE)

# Cricket rules the score follows. T20 and one-day matches share them; change them for other formats.
BALLS_PER_OVER = 6
MAX_WICKETS = 10  # the innings ends at this many wickets
MAX_RUNS = 7  # most runs one delivery can be worth in the feed (a no-ball hit for six)

# Gaps in commentary.wav, in seconds.
CLIP_GAP = 0.5  # between a ball's line and the scorer's update
BALL_GAP = 1.0  # between one ball and the next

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


# ---------------------------------------------------------------------------
# Numbers are said by fixed rules, never by Evon, so the score is always exact.
# ---------------------------------------------------------------------------
NUMBERS = {
    "hi-IN": {
        "words": [
            "शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ",
            "दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस",
            "बीस", "इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस",
            "तीस", "इकतीस", "बत्तीस", "तैंतीस", "चौंतीस", "पैंतीस", "छत्तीस", "सैंतीस", "अड़तीस", "उनतालीस",
            "चालीस", "इकतालीस", "बयालीस", "तैंतालीस", "चवालीस", "पैंतालीस", "छियालीस", "सैंतालीस", "अड़तालीस", "उनचास",
            "पचास", "इक्यावन", "बावन", "तिरपन", "चौवन", "पचपन", "छप्पन", "सत्तावन", "अट्ठावन", "उनसठ",
            "साठ", "इकसठ", "बासठ", "तिरसठ", "चौंसठ", "पैंसठ", "छियासठ", "सड़सठ", "अड़सठ", "उनहत्तर",
            "सत्तर", "इकहत्तर", "बहत्तर", "तिहत्तर", "चौहत्तर", "पचहत्तर", "छिहत्तर", "सतहत्तर", "अठहत्तर", "उनासी",
            "अस्सी", "इक्यासी", "बयासी", "तिरासी", "चौरासी", "पचासी", "छियासी", "सत्तासी", "अट्ठासी", "नवासी",
            "नब्बे", "इक्यानवे", "बानवे", "तिरानवे", "चौरानवे", "पचानवे", "छियानवे", "सत्तानवे", "अट्ठानवे", "निन्यानवे",
        ],
        "hundred": "सौ",
    },
}


def say_number(n: int, language: str) -> str:
    """159 -> 'एक सौ उनसठ'. Languages without a word table keep digits, which Timbre reads itself."""
    nums = NUMBERS.get(language)
    if nums is None or not 0 <= n <= 999:
        return str(n)
    words = nums["words"]
    hundreds, rest = divmod(n, 100)
    parts = [words[hundreds], nums["hundred"]] if hundreds else []
    if rest or not parts:
        parts.append(words[rest])
    return " ".join(parts)


# ---------------------------------------------------------------------------
# The match file and the ball feed, checked before anything is paid for
# ---------------------------------------------------------------------------
KINDS = ("dot", "runs", "wide", "no_ball", "four", "six", "wicket", "win")
EXTRAS = ("wide", "no_ball")
SAY_LISTS = KINDS
SAY_LINES = ("score", "chase", "ball", "balls", "won", "lost", "tie")
FACT_KEYS = ("four", "six", "wicket", "win", "out_words")
SAMPLE_FIELDS = {"batter": "X", "bowler": "X", "fielder": "X", "how": "X", "runs": "X", "batting_team": "X",
                 "bowling_team": "X", "wickets": "X", "need": "X", "balls": "X", "wickets_left": "X", "margin": "X"}


def load_match(path: Path) -> dict:
    match = json.loads(path.read_text(encoding="utf-8"))
    for key in ("language", "voices", "batting_team", "bowling_team", "overs", "target", "start",
                "ball_gap_seconds", "max_line_chars", "evon_for", "evon_tags", "facts", "players", "say"):
        if key not in match:
            raise ValueError(f"{path.name} needs a '{key}' field.")
    for key in FACT_KEYS:
        words = match["facts"].get(key)
        if not isinstance(words, list) or not words or not all(isinstance(w, str) and w.strip() for w in words):
            raise ValueError(f"\"facts\" in {path.name} needs a \"{key}\" list of words, like [\"...\"].")
    for role in ("commentator", "scorer"):
        if role not in match["voices"]:
            raise ValueError(f"{path.name} needs a voice for the {role} in \"voices\".")
        check_voice(match["voices"][role], role)
    start = match["start"]
    for key in ("runs", "wickets", "balls"):
        if not isinstance(start.get(key), int) or start[key] < 0:
            raise ValueError(f"\"start\" > \"{key}\" in {path.name} must be a whole number, 0 or more.")
    if (start["wickets"] >= MAX_WICKETS or start["balls"] >= match["overs"] * BALLS_PER_OVER
            or start["runs"] >= match["target"]):
        raise ValueError(f"\"start\" in {path.name} is already the end of the match. Check runs, wickets and balls.")
    unknown = [k for k in match["evon_for"] if k not in KINDS]
    if unknown:
        raise ValueError(f"\"evon_for\" in {path.name} has {unknown}. Use any of: {', '.join(KINDS)}.")
    bad = [t for t in match["evon_tags"] if t not in ALLOWED_TAGS]
    if bad or not match["evon_tags"]:
        raise ValueError(f"\"evon_tags\" in {path.name} must list tags from: {', '.join(sorted(ALLOWED_TAGS))}.")
    say = match["say"]
    for kind in SAY_LISTS:
        if not isinstance(say.get(kind), list) or not say[kind] or not all(isinstance(s, str) and s.strip() for s in say[kind]):
            raise ValueError(f"{path.name} needs at least one \"{kind}\" line in \"say\", as a list: [\"...\"].")
    for key in SAY_LINES:
        if not isinstance(say.get(key), str) or not say[key].strip():
            raise ValueError(f"{path.name} has no '{key}' line in \"say\".")
    if not isinstance(say.get("how_out"), dict) or not say["how_out"]:
        raise ValueError(f"{path.name} needs \"how_out\" in \"say\", like {{\"caught\": \"...\", \"bowled\": \"...\"}}.")
    # Fill every line with dummy values now, so a misspelled {name} stops the run before it is paid for.
    for text in [*sum((say[k] for k in SAY_LISTS), []), *(say[k] for k in SAY_LINES), *say["how_out"].values()]:
        text.format(**SAMPLE_FIELDS)
        check_tags(text)
    for name, spoken in match["players"].items():
        if not isinstance(spoken, str) or not spoken.strip():
            raise ValueError(f"Player '{name}' in {path.name} needs a spoken name, like \"{name}\": \"...\".")
    return match


def load_balls(path: Path, match: dict) -> list[dict]:
    """The feed as a list of {id, bowler, batter, runs, extra?, out?}. Change the first line for another format."""
    balls = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(balls, list) or not balls:
        raise ValueError(f"{path.name} must be a list of deliveries: [{{\"id\": \"19.1\", ...}}, ...].")
    seen = set()
    for ball in balls:
        bid = str(ball["id"])
        if bid in seen:
            raise ValueError(f"Ball ids in {path.name} must be unique: {bid} is used twice.")
        seen.add(bid)
        for role in ("bowler", "batter"):
            if ball[role] not in match["players"]:
                raise ValueError(f"Ball {bid}: '{ball[role]}' is not in \"players\" in the match file. Add them with their spoken name.")
        runs = ball["runs"]
        if isinstance(runs, bool) or not isinstance(runs, int) or not 0 <= runs <= MAX_RUNS:
            raise ValueError(f"Ball {bid}: \"runs\" must be a whole number from 0 to {MAX_RUNS}.")
        if ball.get("extra") not in (None, *EXTRAS):
            raise ValueError(f"Ball {bid}: \"extra\" must be \"wide\" or \"no_ball\", or left out.")
        if ball.get("extra") and runs < 1:
            raise ValueError(f"Ball {bid}: a {ball['extra']} is worth at least 1 run. Put the total in \"runs\".")
        if "out" in ball:
            how = ball["out"]["how"]
            if how not in match["say"]["how_out"]:
                raise ValueError(f"Ball {bid}: out \"{how}\" has no line in \"how_out\". Use one of: "
                                 f"{', '.join(match['say']['how_out'])}.")
            fielder = ball["out"].get("fielder")
            if "{fielder}" in match["say"]["how_out"][how] and fielder not in match["players"]:
                raise ValueError(f"Ball {bid}: out \"{how}\" needs a \"fielder\" who is in \"players\".")
    return balls


class Score:
    """The chase, ball by ball. Every number the listener hears comes from here."""

    def __init__(self, match: dict):
        self.target, self.total_balls = match["target"], match["overs"] * BALLS_PER_OVER
        self.runs, self.wickets, self.balls = match["start"]["runs"], match["start"]["wickets"], match["start"]["balls"]

    @property
    def need(self) -> int:
        return self.target - self.runs

    @property
    def left(self) -> int:
        return self.total_balls - self.balls

    def add(self, ball: dict) -> None:
        self.runs += ball["runs"]
        if ball.get("extra") not in EXTRAS:
            self.balls += 1
        if "out" in ball:
            self.wickets += 1

    def result(self) -> str | None:
        if self.need <= 0:
            return "won"
        if self.wickets >= MAX_WICKETS or self.left <= 0:
            return "tie" if self.need == 1 else "lost"
        return None


def check_feed(balls: list[dict], match: dict, path: Path) -> None:
    """Play the whole feed through the score first, so a feed that runs past the result stops here, for free."""
    score = Score(match)
    for i, ball in enumerate(balls):
        score.add(ball)
        if score.result() and i < len(balls) - 1:
            raise ValueError(f"{path.name} has deliveries after the match ended at ball {ball['id']}. Remove them.")


def kind_of(ball: dict, won: bool) -> str:
    if won:
        return "win"
    if "out" in ball:
        return "wicket"
    if ball.get("extra"):
        return ball["extra"]
    return {0: "dot", 4: "four", 6: "six"}.get(ball["runs"], "runs")


# ---------------------------------------------------------------------------
# Evon: one short, tagged line for each big moment
# ---------------------------------------------------------------------------
LANGUAGE_NAMES = {"hi-IN": "Hindi", "mr-IN": "Marathi", "bn-IN": "Bengali", "ta-IN": "Tamil", "te-IN": "Telugu",
                  "kn-IN": "Kannada", "ml-IN": "Malayalam", "gu-IN": "Gujarati", "pa-IN": "Punjabi", "en-IN": "Indian English"}
SYSTEM = (
    "You are a lively {language} TV cricket commentator calling {match} live for a sports app. "
    "You get one delivery as JSON and the lines already said. Write ONE short spoken line about this delivery.\n"
    "Rules:\n"
    "- {language} only, in its own script. Write player and team names exactly as given.\n"
    "- One or two short sentences, at most {max_words} words in all (the app allows {max_chars} characters).\n"
    "- Start with exactly one audio tag from this list: {tags}. You may add <pauses> once inside the line.\n"
    "- Never say a number, a score or a count of runs or balls. A scorer reads the score straight after you.\n"
    "- Keep every fact from the JSON: who batted, who bowled, who took the catch, whether it was out, "
    "whether it was a four or a six, whether the match is won. You may describe the shot and the crowd in general words. "
    "Don't say who is ahead or how close the match is; the scorer does that.\n"
    "- Unless match_won is true, never say that anyone has won or lost.\n"
    "- If batter_out is false, nobody is out: never use the words for out, wicket or catch.\n"
    "- Mention the batter by name. Don't repeat words or phrases from the previous lines.\n"
    "- No English letters, quotes, emoji or markdown.\n"
    'Reply with one JSON object: {{"line": "..."}}'
)
EVON_TRIES = 2  # requests per Evon call when it is busy; a live match can't wait for more
CHECK_TRIES = 2  # lines Evon may write per ball before a failed check means the fixed line is spoken
EVON_TIMEOUT = 8.0  # seconds; a slower answer would arrive after the next ball
EVON_GAP = 1.1  # seconds between Evon requests: Evon allows about 1 request per second per key
CHARS_PER_WORD = 9  # Evon is asked for words, not characters: max_line_chars // 9 words
LAST_EVON = [0.0]  # when the last Evon call went out
LATIN_RE = re.compile(r"[A-Za-z]")
DIGIT_RE = re.compile(r"\d")  # 0-9 and the digits of every Indian script
# Counts that are not in the 0 to 99 table, and short spellings that number_key() leaves alone.
OTHER_COUNTS = {"hi-IN": "छः छे छ डेढ़ ढाई दर्जन सैकड़ा शतक अर्धशतक पचासा".split()}
# 'एक' also means 'a' ('एक शानदार शॉट'), so it is only a count right before something the scorer counts.
ONE_RE = {"hi-IN": re.compile(r"(?<![\u0900-\u097F])एक\s+(?:(?:ही\s+)?(?:रन|गेंद|बॉल|विकेट|ओवर)|और\s+रन)")}


class EvonSkipped(Exception):
    """Evon was busy, slow or unusable for this ball; the fixed line is spoken instead."""


def parse_json(text: str) -> dict:
    """Evon's JSON, even with a code fence or a lead-in line around it."""
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        found = re.search(r"\{.*\}", text, re.S)
        if not found:
            raise ValueError("the answer was not one JSON object") from None
        return json.loads(found.group(0))


def number_key(word: str) -> str:
    """One key for the spellings of a Hindi number: पाँच/पांच, पंद्रह/पन्द्रह, बाईस/बाइस, सत्ताईस/सताईस."""
    word = unicodedata.normalize("NFD", word).replace("\u093c", "")  # the dot in ढ़
    word = re.sub(r"न्(?=[क-ह])", "ं", word).replace("ँ", "ं")
    if len(word) < 4:  # too short to loosen: 'नो बॉल' must not count as नौ
        return word
    word = re.sub(r"([क-ह])्(?=\1)|ट्(?=ठ)|ठ्(?=ठ)", "", word).replace("ं", "")
    return word.translate(str.maketrans("ीूैौई", "िुेोइ"))


def number_words(language: str) -> set[str]:
    """Keys of the number words Evon must not say. 'एक' is checked apart, by ONE_RE."""
    nums = NUMBERS.get(language)
    words = [*nums["words"][2:], nums["hundred"], *OTHER_COUNTS.get(language, [])] if nums else []
    return {number_key(w) for w in words}


def says(text: str, words: list[str], whole: bool = False) -> list[str]:
    """Which of these words the text has, at the start of a word: 'जीत' is in 'जीतने' but not in 'अजीत'."""
    end = r"(?![\w\u0900-\u0DFF])" if whole else ""
    return [w for w in words if re.search(rf"(?<![\w\u0900-\u0DFF]){re.escape(w)}{end}", text)]


# "Won hearts", "didn't give up" and "close to a win" don't say who won the match.
NOT_A_RESULT_RE = {"hi-IN": re.compile(r"(?:दिल|दिलों|भरोसा|महफ़िल|महफिल)(?: को| भी)? जीत\S*|हार (?:नहीं|न|ना) मान\S*"
                                       r"|जीत (?:की|के) (?:ओर|तरफ़|तरफ|क़रीब|करीब|नज़दीक|नजदीक|उम्मीद|उम्मीदें|राह)")}


def check_line(line, ball_info: dict, match: dict, previous: list[str]) -> str:
    """Empty string if Evon's line can be spoken as is, else what is wrong with it."""
    if not isinstance(line, str) or not line.strip():
        return "line is empty"
    line = line.strip()
    if len(line) > match["max_line_chars"]:
        return (f"line is {len(line)} characters, over the {match['max_line_chars']} allowed: "
                f"say it in one sentence of at most {match['max_line_chars'] // CHARS_PER_WORD} words")
    tags = TAG_RE.findall(line)
    if not tags:
        return f"start the line with one tag from {match['evon_tags']}"
    bad = [t for t in tags if t not in match["evon_tags"]]
    if bad:
        return f"use only these tags: {match['evon_tags']} (not {bad})"
    plain = TAG_RE.sub(" ", line)
    if LATIN_RE.search(plain):
        return "use no English letters"
    if DIGIT_RE.search(plain):
        return "say no numbers"
    counts = number_words(match["language"])
    numbers = sorted({w for w in re.findall(r"[\wऀ-ॿ]+", plain) if number_key(w) in counts})
    one = ONE_RE[match["language"]].search(plain) if match["language"] in ONE_RE else None
    if one:
        numbers.append(one.group())
    if numbers:
        return f"say no numbers (you said {', '.join(numbers)})"
    if ball_info["batter"] not in plain and ball_info["batter"].split()[0] not in plain:
        return f"mention the batter {ball_info['batter']}"
    # The facts a listener must never hear wrong: out or not out, four or six, won or not.
    facts, must = match["facts"], ball_info["must_say"]
    for name in sorted([*match["players"].values(), match["batting_team"], match["bowling_team"]], key=len, reverse=True):
        for part in (name, name.split()[0]):  # a player called जीतेंद्र or a team called विजेता is not a result
            plain = re.sub(rf"(?<![\w\u0900-\u0DFF]){re.escape(part)}(?![\w\u0900-\u0DFF])", " ", plain)
    if match["language"] in NOT_A_RESULT_RE:
        plain = NOT_A_RESULT_RE[match["language"]].sub(" ", plain)
    if "win" not in must:
        wrong = says(plain, facts["win"]) + says(plain, facts.get("result_words", []), whole=True)
        if wrong:
            return f"this ball does not win the match, so say nothing about winning or losing (you said {', '.join(wrong)})"
    for kind, other in (("four", "six"), ("six", "four")):
        if kind in must and says(plain, facts[other]):
            return f"this ball is a {kind}, so don't say {', '.join(says(plain, facts[other]))}"
    if not ball_info["batter_out"]:
        wrong = [w for w in facts["out_words"] if w in plain]
        if wrong:
            return f"nobody is out on this ball, so don't say {', '.join(wrong)}"
    for kind in must:
        if not (says(plain, facts[kind]) if kind == "win" else any(w in plain for w in facts[kind])):  # also in रनआउट
            return f"say that it is a {kind}, using one of: {', '.join(facts[kind])}"
    if line in previous:
        return "say something new"
    return ""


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
    """One Evon request. Busy or slow means skip this ball, because the next one is coming."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + EVON_GAP - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.7,  # commentary should not sound the same every time
                **thinking_off(),  # thinking first would add seconds to every big moment
                response_format={"type": "json_object"},  # without it Evon can close the JSON early
                messages=messages,
                timeout=EVON_TIMEOUT,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise EvonSkipped(f"Evon busy: {err.__class__.__name__}") from None
            time.sleep(1)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    return response.choices[0].message.content or ""


def evon_line(llm, usage: dict, match: dict, ball_info: dict, previous: list[str]) -> str:
    """Evon's line for one big moment, checked, with one retry that says what to fix."""
    system = SYSTEM.format(language=LANGUAGE_NAMES.get(match["language"], match["language"]),
                           match=match.get("match", "a cricket match"), max_chars=match["max_line_chars"],
                           max_words=match["max_line_chars"] // CHARS_PER_WORD,
                           tags=", ".join(f"<{t}>" for t in match["evon_tags"]))
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": json.dumps({"delivery": ball_info, "previous_lines": previous},
                                                       ensure_ascii=False)}]
    problem = ""
    for _ in range(CHECK_TRIES):
        content = ask_evon(llm, usage, messages)
        try:
            line = parse_json(content).get("line")
            problem = check_line(line, ball_info, match, previous)
        except (ValueError, AttributeError):
            problem = "the answer was not one JSON object"
        if not problem:
            return " ".join(line.split())
        messages += [{"role": "assistant", "content": content},
                     {"role": "user", "content": f"Fix this and send the JSON again: {problem}."}]
    raise EvonSkipped(f"Evon's line failed a check: {problem}")


# ---------------------------------------------------------------------------
# The commentator: one delivery in, one or more spoken clips out
# ---------------------------------------------------------------------------
def seconds_of(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


class Commentator:
    """Call on_ball() for each delivery as it arrives. It returns the clips to play, in order."""

    def __init__(self, match: dict, out: Path, llm=None, replay: dict | None = None):
        self.match, self.say, self.lang = match, match["say"], match["language"]
        self.out, self.llm, self.replay = out, llm, replay or {}
        self.tts = TimbreClient()
        self.score = Score(match)
        self.usage = {"calls": 0, "tokens": 0}
        self.billable, self.turn, self.previous = 0, 0, []
        self.used = {k: 0 for k in KINDS}
        self.evon_lines: dict[str, str] = {}

    def speak(self, name: str, text: str, role: str) -> dict:
        check_tags(text)
        path = self.out / "clips" / f"{name}.wav"
        self.tts.synthesize(text, voice=self.match["voices"][role], model=MODEL, language=self.lang,
                            audio_config=AUDIO, output_file=path)
        self.billable += len(text)
        return {"file": f"clips/{path.name}", "role": role, "text": text, "seconds": round(seconds_of(path), 1)}

    def fields(self, ball: dict | None = None) -> dict:
        s, players = self.score, self.match["players"]
        balls_word = self.say["ball"] if s.left == 1 else self.say["balls"]
        f = {"batting_team": self.match["batting_team"], "bowling_team": self.match["bowling_team"],
             "runs": say_number(s.runs, self.lang), "wickets": say_number(s.wickets, self.lang),
             "need": say_number(max(s.need, 0), self.lang), "balls": f"{say_number(s.left, self.lang)} {balls_word}",
             "wickets_left": say_number(MAX_WICKETS - s.wickets, self.lang), "margin": say_number(max(s.need - 1, 0), self.lang)}
        if ball:
            fielder = ball.get("out", {}).get("fielder")
            f.update(batter=players[ball["batter"]], bowler=players[ball["bowler"]],
                     fielder=players.get(fielder, ""), runs=say_number(ball["runs"], self.lang))
            if "out" in ball:
                f["how"] = self.say["how_out"][ball["out"]["how"]].format(**f)
        return f

    def fixed(self, kind: str, ball: dict) -> str:
        lines = self.say[kind]
        text = lines[self.used[kind] % len(lines)]
        self.used[kind] += 1
        return text.format(**self.fields(ball))

    def score_text(self) -> str:
        f = self.fields()
        result = self.score.result()
        if result:
            return f"{self.say['score'].format(**f)} {self.say[result].format(**f)}"
        return f"{self.say['score'].format(**f)} {self.say['chase'].format(**f)}"

    def opening(self) -> list[dict]:
        f = self.fields()
        return [self.speak("00_start", self.say["chase"].format(**f), "scorer")]

    def evon_info(self, ball: dict, kind: str, before: tuple[int, int], result: str | None) -> dict:
        """What Evon is told about one delivery: spoken names, what happened, and the facts the line must state."""
        players, s = self.match["players"], self.score
        info = {"ball": str(ball["id"]), "bowler": players[ball["bowler"]], "batter": players[ball["batter"]],
                "what_happened": kind, "runs_off_this_ball": ball["runs"],
                "before": f"needed {before[0]} from {before[1]} balls",
                "after": f"needs {max(s.need, 0)} from {s.left} balls, {s.wickets} wickets down",
                "batter_out": "out" in ball, "match_won": result == "won"}
        shot = {4: "four", 6: "six"}.get(ball["runs"]) if not ball.get("extra") else None
        must = [kind] if kind in ("four", "six", "wicket") else []
        if kind == "win":
            must = ["win"] + ([shot] if shot else [])  # a winning four must say both
        info["must_say"] = must
        if "out" in ball:
            info["out"] = {"how": ball["out"]["how"], "fielder": players.get(ball["out"].get("fielder"), "")}
        return info

    def line_for(self, ball: dict, kind: str, before: tuple[int, int], result: str | None) -> tuple[str, str, str]:
        """The commentator's line, where it came from (evon, saved or fixed), and a note if Evon was skipped."""
        bid = str(ball["id"])
        if kind not in self.match["evon_for"]:
            return self.fixed(kind, ball), "fixed", ""
        if bid in self.replay:  # a saved line must fit this ball: ids such as 19.4 come up in every match
            problem = check_line(self.replay[bid], self.evon_info(ball, kind, before, result), self.match, [])
            if problem:
                return self.fixed(kind, ball), "fixed", f"the saved line doesn't fit this ball: {problem}"
            return self.replay[bid], "saved", ""
        if self.llm is None:
            return self.fixed(kind, ball), "fixed", ""
        try:
            text = evon_line(self.llm, self.usage, self.match, self.evon_info(ball, kind, before, result),
                             self.previous[-3:])
        except EvonSkipped as skipped:
            return self.fixed(kind, ball), "fixed", str(skipped)
        self.evon_lines[bid] = text
        return text, "evon", ""

    def on_ball(self, ball: dict) -> dict:
        started = time.monotonic()
        before = (self.score.need, self.score.left)
        self.score.add(ball)
        result = self.score.result()
        kind = kind_of(ball, result == "won")
        bid = str(ball["id"])
        self.turn += 1
        name = f"{self.turn:02d}_{bid}"

        text, source, note = self.line_for(ball, kind, before, result)
        self.previous.append(text)
        clips = [self.speak(name, text, "commentator")]

        # The scorer reads the score after a wicket, at the end of each over, and at the result.
        over_done = ball.get("extra") not in EXTRAS and self.score.balls % BALLS_PER_OVER == 0
        if result or "out" in ball or over_done:
            clips.append(self.speak(f"{name}_score", self.score_text(), "scorer"))
        latency = time.monotonic() - started
        return {"id": bid, "kind": kind, "source": source, "note": note, "clips": clips,
                "latency_seconds": round(latency, 1), "result": result}


# ---------------------------------------------------------------------------
# Output: every clip, one joined file and a log for the app
# ---------------------------------------------------------------------------
def join_clips(out: Path, entries: list[dict], gap: float, ball_gap: float) -> float:
    """All clips in order in one WAV, with a short gap between clips and a longer one between balls."""
    pcm = bytearray()
    for i, entry in enumerate(entries):
        for j, clip in enumerate(entry["clips"]):
            with wave.open(str(out / clip["file"]), "rb") as w:
                if w.getframerate() != RATE or w.getnchannels() != 1 or w.getsampwidth() != 2:
                    raise ValueError(f"{clip['file']} is not {RATE} Hz 16-bit mono. Delete {out} and run again.")
                pcm += w.readframes(w.getnframes())
            last = i == len(entries) - 1 and j == len(entry["clips"]) - 1
            if not last:
                pcm += bytes(int(RATE * (gap if j < len(entry["clips"]) - 1 else ball_gap)) * 2)
    with wave.open(str(out / "commentary.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(bytes(pcm))
    return len(pcm) / 2 / RATE


def connect_evon():
    """An OpenAI-style client for Evon (or the model in LLM_BASE_URL), set up from .env."""
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
    import logging

    from openai import OpenAI
    logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
    # max_retries=0: ask_evon() decides how often to retry, because the next ball won't wait.
    return OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_api_key(), max_retries=0)


def load_replay(path: Path | None) -> dict:
    """Evon's saved lines for --no-llm, keyed by ball id. No file means fixed lines only."""
    if path is None or not path.exists():
        return {}
    replay = json.loads(path.read_text(encoding="utf-8"))
    for text in replay.values():
        check_tags(text)
    return replay


def print_entry(entry: dict) -> None:
    """One line per clip: ball id, where the line came from, clip length, delivery-to-audio time, text."""
    for k, clip in enumerate(entry["clips"]):
        if k == 0:
            print(f"  {entry['id']:<7} {entry['source']:<6} {clip['seconds']:4.1f}s  "
                  f"{entry['latency_seconds']:4.1f}s  {clip['text']}")
        else:
            print(f"  {'':<7} {'scorer':<6} {clip['seconds']:4.1f}s         {clip['text']}")
    if entry["note"]:
        print(f"  {'':<7} note: {entry['note']}, so the fixed line was used")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--match", type=Path, default=HERE / "match.json", help="teams, voices, players and fixed lines")
    parser.add_argument("--balls", type=Path, default=HERE / "balls.json", help="the ball-by-ball feed")
    parser.add_argument("--out", type=Path, default=HERE / "out", help="where to save the clips and the log")
    parser.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-llm replays --replay (and fixed lines) instead of asking Evon (free)")
    parser.add_argument("--replay", type=Path, help="saved Evon lines for --no-llm, such as out/evon_lines.json "
                        "(default: the sample's lines for the sample match, none for your own)")
    args = parser.parse_args()
    own = args.match.resolve() != HERE / "match.json" or args.balls.resolve() != HERE / "balls.json"
    if args.replay is None and not own:  # the sample's lines name the sample's players
        args.replay = HERE / "sample_evon_lines.json"

    match = load_match(args.match)
    balls = load_balls(args.balls, match)
    check_feed(balls, match, args.balls)

    llm, replay = (connect_evon(), {}) if args.llm else (None, load_replay(args.replay))

    voices = match["voices"]
    caster = Commentator(match, args.out, llm, replay)
    s = caster.score
    print(f"{match.get('match', 'Match')}: target {match['target']}, {s.runs}/{s.wickets} with {s.left} balls left. "
          f"Commentator {voices['commentator']}, scorer {voices['scorer']}.")
    opening = caster.opening()
    entries = [{"id": "start", "kind": "start", "source": "scorer", "note": "", "clips": opening,
                "latency_seconds": None, "result": None}]
    print(f"  {'start':<7} {'scorer':<6} {opening[0]['seconds']:4.1f}s         {opening[0]['text']}")
    for ball in balls:
        entry = caster.on_ball(ball)
        entries.append(entry)
        print_entry(entry)

    gap = match["ball_gap_seconds"]
    timed = [e for e in entries if e["latency_seconds"] is not None]
    slowest = max(timed, key=lambda e: e["latency_seconds"])
    late = [e["id"] for e in timed if e["latency_seconds"] + sum(c["seconds"] for c in e["clips"]) > gap]
    args.out.mkdir(parents=True, exist_ok=True)
    total = join_clips(args.out, entries, gap=CLIP_GAP, ball_gap=BALL_GAP)
    log = {"match": match.get("match"), "language": match["language"], "voices": voices,
           "result": entries[-1]["result"], "ball_gap_seconds": gap, "too_slow": late, "balls": entries}
    (args.out / "commentary.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "evon_lines.json").write_text(json.dumps(caster.evon_lines, ensure_ascii=False, indent=2) + "\n",
                                              encoding="utf-8")
    print(f"Slowest ball: {slowest['id']}, {slowest['latency_seconds']:.1f} s from delivery to audio. "
          + (f"Too slow for a {gap} s gap: {', '.join(late)}." if late else
             f"Every ball was ready and spoken within the {gap} s gap."))
    print(f"Saved commentary.wav ({total:.0f} s), commentary.json, evon_lines.json and "
          f"{sum(len(e['clips']) for e in entries)} clips to {args.out}. Billable characters: {caster.billable}. "
          f"Evon: {caster.usage['calls']} call(s), {caster.usage['tokens']} tokens.")


if __name__ == "__main__":
    run(main)
