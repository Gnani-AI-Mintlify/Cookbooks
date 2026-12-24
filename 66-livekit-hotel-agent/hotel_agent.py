"""Answer hotel booking calls in Hindi or English with LiveKit Agents: Prisma hears, Evon decides, Timbre speaks.

Make the sample callers (Timbre 3 voices two made-up guests):
    python3 hotel_agent.py make-sample
Answer the sample calls from the recordings, with no LiveKit account:
    python3 hotel_agent.py call --out out
List the bookings made so far:
    python3 hotel_agent.py bookings
Run it as a LiveKit worker (the commands come from LiveKit Agents):
    python3 hotel_agent.py console | dev | start
"""

from __future__ import annotations

import argparse
import array
import asyncio
import dataclasses
import datetime as dt
import json
import logging
import os
import re
import sqlite3
import sys
import time
import unicodedata
import wave
from pathlib import Path

from livekit import rtc
from livekit.agents import (APIError, Agent, AgentServer, AgentSession, JobContext, StopResponse, cli, function_tool,
                            inference, io)
from livekit.agents.llm import LLMError
from livekit.plugins import gnani, openai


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

RATE = 16000  # phone audio needs no more, and Prisma and Timbre can share it
STT_MODEL = "prisma-v3.0"
LANGUAGES = ("hi-IN", "en-IN")
AGENT_NAME = "hotel-agent"  # the name a LiveKit dispatch rule uses to send calls here
SAYINGS = {  # the sentences in hotel.json, and the {words} Python can fill in for each
    "room": ("room", "total"),
    "or": (),
    "offer": ("check_in", "nights", "guests", "rooms"),
    "sold_out": ("check_in", "nights", "guests", "next_date"),
    "read_back": ("name", "room", "check_in", "check_out", "nights", "guests", "total"),
    "ask_again": (),
    "ask_change": (),
    "booked": ("number",),
}
REPLY_TIMEOUT = 30  # seconds to wait for the agent before giving up on a sample call


def gnani_url() -> str:
    """Gnani's address. dry_run.py points this at the pretend service on this computer."""
    return os.getenv("GNANI_BASE_URL", "").strip() or "https://api.vachana.ai"


# ---------------------------------------------------------------------------
# The hotel: rooms, prices, dates and bookings live here, in plain Python, not in the model
# ---------------------------------------------------------------------------

def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
                         "The API strips unknown tags without an error, so fix them first.")


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} is not valid JSON: {err}. Look for a missing comma or quote near there.") from None


def day_of(value: str, where: str) -> dt.date:
    try:
        return dt.date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"{where} is {value!r}. Write dates as YYYY-MM-DD, for example 2026-12-25.") from None


def load_hotel(path: Path) -> dict:
    """Read hotel.json and check everything a caller could hear, before any call is answered."""
    hotel = read_json(path)
    check_voice(hotel["voice"], path.name)
    if hotel["today"]:
        day_of(hotel["today"], f"today in {path.name}")
    for field in ("max_nights", "book_ahead_days"):
        if not isinstance(hotel[field], int) or hotel[field] < 1:
            raise ValueError(f"{field} in {path.name} must be a whole number above 0, with no quotes.")
    ids = [room["id"] for room in hotel["rooms"]]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Two rooms in {path.name} have the same id. Give each room its own.")
    for room in hotel["rooms"]:
        for field in ("sleeps", "count", "price"):
            if not isinstance(room[field], int) or room[field] < 1:
                raise ValueError(f"Room '{room['id']}': {field} must be a whole number above 0, with no quotes.")
        for code in LANGUAGES:
            if not room["name"].get(code):
                raise ValueError(f"Room '{room['id']}' has no name in {code}.")
    for season in hotel["busy_season"]:
        day_of(season["from"], "busy_season from")
        day_of(season["to"], "busy_season to")
        if not isinstance(season["add_percent"], int):
            raise ValueError("busy_season add_percent must be a whole number, with no quotes.")
    for entry in hotel["already_booked"]:
        if entry["room"] not in ids:
            raise ValueError(f"already_booked has a room '{entry['room']}' that is not in rooms.")
        day_of(entry["check_in"], "already_booked check_in")
        if not isinstance(entry["nights"], int) or not isinstance(entry["rooms"], int):
            raise ValueError("already_booked nights and rooms must be whole numbers, with no quotes.")
    check_tags(hotel["greeting"])
    for code in LANGUAGES:
        for key in ("night", "guest"):
            if not isinstance(hotel["say"][code][key], list) or len(hotel["say"][code][key]) != 2:
                raise ValueError(f"'{key}' in {code} needs two wordings: one for 1, and one with {{n}} for more.")
        for key, words in SAYINGS.items():
            text = hotel["say"][code][key]
            check_tags(text)
            try:
                text.format(**dict.fromkeys(words, "x"))
            except (KeyError, IndexError, ValueError):
                allowed = ", ".join(f"{{{w}}}" for w in words) or "none"
                raise ValueError(f"The '{key}' sentence in {code} has a {{word}} it can't use. "
                                 f"Allowed there: {allowed}.") from None
    return hotel


def today(hotel: dict) -> dt.date:
    """The sample pins a date so it always works. Set "today" to "" in hotel.json for real calls."""
    return dt.date.fromisoformat(hotel["today"]) if hotel["today"] else dt.date.today()


class Bookings:
    """Rooms, prices and bookings. SQLite, because LiveKit answers calls side by side:
    two calls that want the last room at the same moment must not both get it."""

    def __init__(self, hotel: dict, path: Path):
        self.hotel = hotel
        self.rooms = {room["id"]: room for room in hotel["rooms"]}
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        self.db.execute("CREATE TABLE IF NOT EXISTS bookings (id INTEGER PRIMARY KEY, room TEXT, check_in TEXT, "
                        "nights INTEGER, guests INTEGER, name TEXT, phone TEXT, total INTEGER, made_at TEXT)")

    def rooms_left(self, room_id: str, check_in: dt.date, nights: int) -> int:
        """Rooms of this kind free on every night of the stay."""
        taken = [(dt.date.fromisoformat(b["check_in"]), b["nights"], b["rooms"])
                 for b in self.hotel["already_booked"] if b["room"] == room_id]
        taken += [(dt.date.fromisoformat(day), n, 1) for day, n in
                  self.db.execute("SELECT check_in, nights FROM bookings WHERE room = ?", (room_id,))]
        left = []
        for i in range(nights):
            night = check_in + dt.timedelta(days=i)
            used = sum(rooms for start, n, rooms in taken if start <= night < start + dt.timedelta(days=n))
            left.append(self.rooms[room_id]["count"] - used)
        return max(0, min(left))

    def total(self, room_id: str, check_in: dt.date, nights: int) -> int:
        """The price of the whole stay, night by night, because a stay can cross into the busy season."""
        total = 0
        for i in range(nights):
            night, price = check_in + dt.timedelta(days=i), self.rooms[room_id]["price"]
            for season in self.hotel["busy_season"]:
                if dt.date.fromisoformat(season["from"]) <= night <= dt.date.fromisoformat(season["to"]):
                    price = price * (100 + season["add_percent"]) // 100
            total += price
        return total

    def options(self, check_in: dt.date, nights: int, guests: int) -> list[str]:
        return [r["id"] for r in self.hotel["rooms"]
                if r["sleeps"] >= guests and self.rooms_left(r["id"], check_in, nights)]

    def problem(self, check_in: str, nights: int, guests: int) -> str:
        """Why these details can't be used, in words Evon can act on. Empty if they are fine."""
        try:
            day = dt.date.fromisoformat(check_in)
        except ValueError:
            return "check_in must be a date like 2026-12-25. Ask the caller for the date."
        if day < today(self.hotel):
            return "That date is in the past. Ask the caller for the date again."
        if day > today(self.hotel) + dt.timedelta(days=self.hotel["book_ahead_days"]):
            return f"Bookings open only {self.hotel['book_ahead_days']} days ahead. Tell the caller."
        if not 1 <= nights <= self.hotel["max_nights"]:
            return f"A stay is 1 to {self.hotel['max_nights']} nights. Ask the caller how many nights."
        most = max(r["sleeps"] for r in self.hotel["rooms"])
        if not 1 <= guests <= most:
            return f"One booking is for 1 to {most} guests. Tell the caller, and ask how many guests."
        return ""

    def book(self, draft: dict, phone: str) -> int | None:
        """Save the booking if the room is still free. Returns its number, or None if someone else took it."""
        day = dt.date.fromisoformat(draft["check_in"])
        self.db.execute("BEGIN IMMEDIATE")  # one writer at a time, so the check and the insert belong together
        try:
            number = None
            if self.rooms_left(draft["room_id"], day, draft["nights"]):
                row = self.db.execute(
                    "INSERT INTO bookings (room, check_in, nights, guests, name, phone, total, made_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (draft["room_id"], draft["check_in"], draft["nights"], draft["guests"], draft["name"], phone,
                     draft["total"], dt.datetime.now().isoformat(timespec="seconds")))
                number = 1000 + row.lastrowid
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
        self.db.execute("COMMIT")
        return number

    def all(self) -> list[tuple]:
        return self.db.execute("SELECT id + 1000, room, check_in, nights, guests, name, phone, total "
                               "FROM bookings ORDER BY id").fetchall()


# ---------------------------------------------------------------------------
# Every sentence with a price, date or booking number: fixed wording, filled in by Python
# ---------------------------------------------------------------------------

DAYS = {"hi-IN": ("सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"),
        "en-IN": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")}
MONTHS = {"hi-IN": ("जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"),
          "en-IN": ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                    "November", "December")}


def say_date(day: dt.date, code: str) -> str:
    return f"{DAYS[code][day.weekday()]}, {day.day} {MONTHS[code][day.month - 1]}"


def say_count(words: list[str], n: int) -> str:
    return words[0] if n == 1 else words[1].format(n=n)


def say_offer(books: Bookings, code: str, check_in: dt.date, nights: int, guests: int) -> str:
    words, options = books.hotel["say"][code], books.options(check_in, nights, guests)
    facts = {"check_in": say_date(check_in, code), "nights": say_count(words["night"], nights),
             "guests": say_count(words["guest"], guests)}
    if options:
        rooms = words["or"].join(
            words["room"].format(room=books.rooms[r]["name"][code], total=f"{books.total(r, check_in, nights):,}")
            for r in options)
        return words["offer"].format(rooms=rooms, **facts)
    for i in range(1, books.hotel["book_ahead_days"]):
        later = check_in + dt.timedelta(days=i)
        if books.options(later, nights, guests):
            return words["sold_out"].format(next_date=say_date(later, code), **facts)
    raise ValueError("No room is free on any date in hotel.json. Check already_booked and count.")


def say_read_back(books: Bookings, code: str, draft: dict) -> str:
    words, check_in = books.hotel["say"][code], dt.date.fromisoformat(draft["check_in"])
    return words["read_back"].format(
        name=draft["name"], room=books.rooms[draft["room_id"]]["name"][code], total=f"{draft['total']:,}",
        check_in=say_date(check_in, code), check_out=say_date(check_in + dt.timedelta(days=draft["nights"]), code),
        nights=say_count(words["night"], draft["nights"]), guests=say_count(words["guest"], draft["guests"]))


# ---------------------------------------------------------------------------
# Was that a yes? Python decides, from these word lists. Evon has no way to make a booking
# ---------------------------------------------------------------------------

# The spelling is simplified first (see plain_words): हाँ, हां and हॉं all become हा.
YES = set("yes yeah yep yup sure ok okay confirm confirmed haan han ji book "
          "हाँ हां जी यस ओके बिल्कुल बिलकुल पक्का पक्की कन्फर्म कंफर्म बुक".split())
# "That's correct" and "ठीक है" are a yes. "Please correct it" and "ठीक कर दीजिए" ask for a change. See says_it_is_right.
RIGHT = set("correct theek thik sahi ठीक सही करेक्ट".split())
NO = set("no nope not don't dont do'nt never wait stop but change changed instead actually cancel wrong different "
         "another other later maybe think hold nahi nahin mat ruko "
         "नहीं नही मत नो रुको रुकिए रुकिये ठहरिए लेकिन मगर पर परंतु किंतु बदल बदलो बदलना बदलिए बदलकर चेंज कैंसल कैंसिल रद्द "
         "गलत दूसरा दूसरी दूसरे अलग बजाय जगह बाद शायद सोच सोचकर सोचना".split())
# Words that change nothing. A word on none of these lists (a date, a number, a room) means: ask again.
FILLER = set("please thank thanks you it's its it that that's is the this my booking room go ahead and do i would like to "
             "want for me all right fine good great perfect absolutely definitely of course hello sir madam ma'am um uh oh "
             "kar dijiye do hai "
             "कर दो दें दे दीजिए दीजिये करिए करिये कीजिए कीजिये करो करें है हैं हो सब यह ये इसे इसको मेरी मेरा बुकिंग कमरा रूम प्लीज़ प्लीज कृपया "
             "धन्यवाद शुक्रिया थैंक यू थैंक्यू मैडम सर तो बहुत अच्छा एकदम रहेगा".split())


def plain_words(text: str) -> list[str]:
    """Words without punctuation, with the spellings of Hindi nasal sounds and dots made the same."""
    text = re.sub(r"[\u0901\u0902\u093C\u200c\u200d]", "", unicodedata.normalize("NFD", text.lower().replace("’", "'")))
    return re.findall(r"[a-z']+|[\u0903-\u0963]+|[0-9\u0966-\u096F]+", text.replace("ॉ", "ा"))


def simplified(words: set[str]) -> set[str]:
    return {part for word in words for part in plain_words(word)}


YES, RIGHT, NO, FILLER = simplified(YES), simplified(RIGHT), simplified(NO), simplified(FILLER)
IS_RIGHT = simplified({"है", "हैं", "रहेगा", "hai"})  # ठीक है, सही रहेगा
BEFORE_RIGHT = simplified(set("is that's it's all absolutely perfect यह ये सब बुकिंग एकदम तो".split()))  # that's correct, सब ठीक
AFTER_RIGHT = simplified(set("thank thanks sir madam ma'am धन्यवाद शुक्रिया थैंक थैंक्यू सर मैडम".split()))


def says_it_is_right(words: list[str], i: int) -> bool:
    """Is words[i] ("correct", "ठीक") a yes, as in "that's correct"? Not in "please correct it" or "ठीक कर दीजिए"."""
    before, after = words[i - 1] if i else "", words[i + 1:]
    if after and after[0] in IS_RIGHT:
        return True
    if before and before not in YES | RIGHT | BEFORE_RIGHT | IS_RIGHT:
        return False  # please correct, to correct, इसे ठीक
    if not after or after[0] in YES | RIGHT | AFTER_RIGHT:
        return True
    return after[0] in ("please", "go") and any(w in YES or w == "ahead" for w in after)  # correct, please book it


def yes_or_no(text: str) -> str:
    """"yes" only for a plain yes. "no" if any word refuses or changes something. Everything else is "unclear"."""
    words = plain_words(text)
    if any(w in NO for w in words):
        return "no"
    if "?" in text or words[:1] == ["is"] or words[:2] in (["do", "you"], ["do", "i"], ["would", "you"]):
        return "unclear"  # a question, even when the question mark is lost
    if not all(w in YES or w in RIGHT or w in FILLER for w in words):
        return "unclear"
    if not all(says_it_is_right(words, i) for i, w in enumerate(words) if w in RIGHT):
        return "unclear"  # "please correct it": ask again
    return "yes" if any(w in YES or w in RIGHT for w in words) else "unclear"


# ---------------------------------------------------------------------------
# The LiveKit agent: Evon talks and picks a tool, the tool does the work and speaks the result
# ---------------------------------------------------------------------------

INSTRUCTIONS = (
    "You are the phone booking assistant of {name}. You are an AI and speak as a woman. "
    "Today is {today}. Next days: {days}.\nRooms: {rooms}.\n"
    "Your tools speak to the caller themselves. Never say a price, a total, a free room or a booking number yourself.\n"
    "1. Once you know the check-in date, nights and guests, call check_rooms. If one is missing, ask only for that.\n"
    "2. Once the caller has picked a room and given a name, call read_back_booking.\n"
    "3. If the caller changes anything after that, call read_back_booking again with every detail. "
    "You can't confirm bookings, so never say that one is confirmed.\n"
    "For anything else, say you can only book rooms and the hotel's front desk can help. "
    "Reply in the caller's language, Hindi in Devanagari or English, in one short sentence without lists."
)


def instructions(hotel: dict) -> str:
    day = today(hotel)
    days = ", ".join(f"{d:%a} {d}" for d in (day + dt.timedelta(days=i) for i in range(1, 8)))
    rooms = ", ".join(f"{r['id']} (sleeps {r['sleeps']})" for r in hotel["rooms"])
    return INSTRUCTIONS.format(name=hotel["name"]["en-IN"], today=f"{day:%A} {day}", days=days, rooms=rooms)


# What only Python may say: prices, and that a booking is made. Evon sometimes writes such a sentence itself.
NOT_FOR_EVON = re.compile(r"tool_call|confirmed|booked|rupee|₹|\bRs\b|पक्की|पक्का|कन्फ|कंफ|बुक हो|बुक कर दि|रुपये|रुपए", re.IGNORECASE)
YES_GRACE = 0.8  # seconds to wait after a yes, in case the caller goes on: "Yes ... but change the date"


class HotelAgent(Agent):
    def __init__(self, books: Bookings, phone: str = ""):
        super().__init__(instructions=instructions(books.hotel))
        self.books, self.phone = books, phone
        self.language = "hi-IN"
        self.draft: dict | None = None  # what was read back to the caller, waiting for a yes
        self.booked = False             # True once this caller has a booking
        self.log: list[dict] = []       # tool calls and their results, for the call report
        self.evon: list[dict] = []      # Evon's raw replies, so dry_run.py can replay them

    async def on_enter(self) -> None:
        self.session.on("user_input_transcribed", self._heard)
        # The caller must hear that this is an AI, so the greeting can't be talked over.
        self.session.say(self.books.hotel["greeting"], allow_interruptions=False)

    def _heard(self, event) -> None:
        if event.is_final:
            self.set_language(event.transcript, str(event.language or ""))

    def set_language(self, text: str, detected: str = "") -> None:
        """Follow the caller's language. One or two words ("OK", "yes") are too short to switch on."""
        if len(text.split()) < 3:
            return
        if detected not in LANGUAGES:
            detected = "hi-IN" if re.search(r"[\u0900-\u097F]", text) else "en-IN"
        self.language = detected
        if self.session.tts is not None:
            self.session.tts.update_options(language=detected)

    async def llm_node(self, chat_ctx, tools, model_settings):
        """Runs when the caller has finished a turn. Python deals with a yes; everything else goes to Evon,
        and Evon's own words are checked before they are spoken."""
        draft, words = self.draft, self.books.hotel["say"][self.language]
        answer = self._answer(chat_ctx, draft["turn"]) if draft else ""
        if answer == "yes" and draft["heard_in_full"] and not draft["refused"]:
            await asyncio.sleep(YES_GRACE)  # if the caller goes on talking, LiveKit cancels this reply here
            yield self._book(draft)
            return
        if answer == "yes":  # to a read-back that was cut short, or after a "no": the caller must hear it all first
            self._note("confirm_booking", "not booked: the caller hasn't heard it all since the last change, reading it again")
            yield self._read_back(draft, self.session.current_speech)
            return

        if draft and draft["refused"] and answer and draft.get("asked") != self._turn():
            # The caller is saying what to change. Naming the tool makes Evon pass it on instead of only talking about it.
            draft["asked"] = self._turn()  # once a turn, so a problem with the new details can still be explained
            model_settings = dataclasses.replace(
                model_settings, tool_choice={"type": "function", "function": {"name": "read_back_booking"}})
        chunks, reply = [], {"text": "", "tools": []}
        async for chunk in Agent.default.llm_node(self, self._with_draft(chat_ctx), tools, model_settings):
            delta = getattr(chunk, "delta", None)
            if delta is not None:
                reply["text"] += delta.content or ""
                reply["tools"] += [{"name": c.name, "arguments": c.arguments} for c in delta.tool_calls]
            chunks.append(chunk)
        self.evon.append(reply)  # reached only if the caller didn't talk over it

        if reply["tools"]:
            for chunk in chunks:
                if chunk.delta is not None:
                    chunk.delta.content = None  # the tool speaks; text beside it can be a stray tool_call marker
                yield chunk
        elif answer == "no" and not draft["refused"]:
            draft["refused"] = True  # this read-back can't be confirmed any more
            self._note("confirm_booking", "not booked: the caller said no or wants a change")
            yield words["ask_change"]
        elif answer and not draft["refused"]:
            self._note("confirm_booking", "not booked: no clear yes, asking again")
            yield words["ask_again"] if draft["heard_in_full"] else self._read_back(draft, self.session.current_speech)
        elif NOT_FOR_EVON.search(reply["text"]) and not self.booked:
            self._note("blocked", f"Evon tried to say: {reply['text'][:80]}")
            yield self._read_back(draft, self.session.current_speech) if draft else words["ask_change"]
        else:
            for chunk in chunks:
                yield chunk

    def _with_draft(self, chat_ctx):
        """Remind Evon of the booking so far, so it keeps the other details when the caller changes one."""
        if self.draft is None:
            return chat_ctx
        d, chat_ctx = self.draft, chat_ctx.copy()
        note = (f"\nThe booking so far: room_id {d['room_id']}, check_in {d['check_in']}, nights {d['nights']}, "
                f"guests {d['guests']}, guest_name {d['name']}. When the caller gives a new detail, call "
                "read_back_booking with that detail changed and the others the same. Don't ask for them again.")
        for i, item in enumerate(chat_ctx.items):
            if item.type == "message" and item.role in ("system", "developer"):
                chat_ctx.items[i] = item.model_copy(update={"content": [*item.content, note]})
                break
        return chat_ctx

    def _turn(self) -> str:
        """The id of the caller's latest message."""
        return next((m.id for m in reversed(self.session.history.messages()) if m.role == "user"), "")

    def _answer(self, chat_ctx, turn: str) -> str:
        """What the caller has said about the read-back: "yes", "no", "unclear", or "" for nothing yet."""
        messages = chat_ctx.messages()
        start = next((i for i, m in enumerate(messages) if m.id == turn), -1)
        latest, every = [], []
        for m in messages[start + 1:]:
            if m.role == "user":
                latest.append(m.text_content or "")
                every.append(latest[-1])
            elif m.role == "assistant":
                latest = []  # a yes must answer the last thing the agent said
        answer = yes_or_no(" ".join(latest)) if latest else ""
        # An earlier "no" still counts, until the booking is read back again.
        return "no" if answer and not self.draft["refused"] and any(yes_or_no(t) == "no" for t in every) else answer

    def _note(self, tool: str, result: str, **arguments) -> str:
        self.log.append({"tool": tool, "arguments": arguments, "result": result})
        return result

    @function_tool
    async def check_rooms(self, check_in: str, nights: int, guests: int) -> str:
        """Tell the caller which rooms are free and what the stay costs.

        Args:
            check_in: Check-in date, YYYY-MM-DD
            nights: Number of nights
            guests: Number of people
        """
        facts = {"check_in": check_in, "nights": nights, "guests": guests}
        self.booked, self.draft = False, None  # a new enquiry: a yes must never book the details read back before it
        if problem := self.books.problem(check_in, nights, guests):
            return self._note("check_rooms", problem, **facts)
        day = dt.date.fromisoformat(check_in)
        self.session.say(say_offer(self.books, self.language, day, nights, guests))
        free = self.books.options(day, nights, guests)
        self._note("check_rooms", f"free: {', '.join(free) or 'none'}", **facts)
        raise StopResponse()  # the sentence above is the reply, so Evon isn't asked for another one

    @function_tool
    async def read_back_booking(self, room_id: str, check_in: str, nights: int, guests: int, guest_name: str) -> str:
        """Read the whole booking back to the caller and ask for a yes. This does not book anything yet.

        Args:
            room_id: Room id from the list
            check_in: Check-in date, YYYY-MM-DD
            nights: Number of nights
            guests: Number of people
            guest_name: Name as the caller said it
        """
        facts = {"room_id": room_id, "check_in": check_in, "nights": nights, "guests": guests, "guest_name": guest_name}
        problem = self.books.problem(check_in, nights, guests)
        name = " ".join(TAG_RE.sub("", guest_name).split())
        if not problem and room_id not in self.books.rooms:
            problem = f"room_id must be one of {', '.join(self.books.rooms)}."
        elif not problem and not name:
            problem = "Ask the caller what name to book under."
        elif not problem and guests > self.books.rooms[room_id]["sleeps"]:
            problem = "That room is too small for this many guests. Call check_rooms and let the caller pick again."
        elif not problem and not self.books.rooms_left(room_id, dt.date.fromisoformat(check_in), nights):
            problem = "That room is not free on those dates. Call check_rooms and let the caller pick again."
        if problem:
            return self._note("read_back_booking", problem, **facts)
        details = {"room_id": room_id, "check_in": check_in, "nights": nights, "guests": guests, "name": name,
                   "total": self.books.total(room_id, dt.date.fromisoformat(check_in), nights)}
        if self.draft and self.draft["refused"] and details.items() <= self.draft.items():
            self.session.say(self.books.hotel["say"][self.language]["ask_change"])
            self._note("read_back_booking", "nothing has changed, asking again what to change", **facts)
            raise StopResponse()
        text = self._read_back(details)
        self._watch(self.session.say(text))
        self._note("read_back_booking", "read back, waiting for a yes", **facts)
        raise StopResponse()

    def _read_back(self, details: dict, speech=None) -> str:
        """The sentence with every detail of the booking. Remembers them until the caller answers."""
        self.booked = False
        self.draft = {**details, "turn": self._turn(), "heard_in_full": False, "refused": False}
        if speech is not None:
            self._watch(speech)
        return say_read_back(self.books, self.language, self.draft)

    def _watch(self, speech) -> None:
        """Note whether the caller heard the read-back to the end."""
        draft = self.draft
        speech.add_done_callback(lambda s: draft.update(heard_in_full=not s.interrupted))

    def _book(self, draft: dict) -> str:
        """Save the booking after a plain yes. Returns what to tell the caller."""
        number, self.draft = self.books.book(draft, self.phone), None
        if number is None:  # another call took the last room since the read-back
            self._note("confirm_booking", "not booked: someone else just took the last one")
            return say_offer(self.books, self.language, dt.date.fromisoformat(draft["check_in"]), draft["nights"], draft["guests"])
        self.booked = True
        self._note("confirm_booking", f"booked, number {number}")
        self.session.current_speech.allow_interruptions = False  # the caller needs to hear the number
        # Digits with spaces between them are read out one by one.
        return self.books.hotel["say"][self.language]["booked"].format(number=" ".join(str(number)))


# ---------------------------------------------------------------------------
# The session: Gnani's LiveKit plugin for hearing and speaking, Evon through LiveKit's OpenAI plugin
# ---------------------------------------------------------------------------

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


def check_settings() -> str:
    """Every key and setting a call needs. Returns the Gnani key."""
    key = TimbreClient().api_key  # the shared client checks that the key is there and looks right
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file. Copy the lines from .env.example.")
    llm_api_key()
    return key


def build_session(hotel: dict, text_only: bool = False) -> AgentSession:
    key = check_settings()
    return AgentSession(
        stt=None if text_only else gnani.STT(
            model=STT_MODEL,
            language=list(LANGUAGES),  # Prisma tells the two apart, turn by turn
            format="transcribe",       # dates and numbers come back as digits
            sample_rate=RATE,
            keyterms=hotel["listen_for"],
            topic="Phone call to a hotel to book a room",
            api_key=key,
            base_url=gnani_url(),
        ),
        llm=openai.LLM(
            model=os.environ["LLM_MODEL"],
            base_url=os.environ["LLM_BASE_URL"],
            api_key=llm_api_key(),
            temperature=0.1,
            max_completion_tokens=200,  # a tool call or one sentence; also stops a runaway reply
            parallel_tool_calls=False,  # one step at a time: never read back and confirm together
            **thinking_off(),
        ),
        tts=None if text_only else gnani.TTS(
            model=MODEL,
            voice=hotel["voice"],
            language="hi-IN",
            sample_rate=RATE,
            synthesize_method="websocket",
            api_key=key,
            base_url=gnani_url(),
        ),
        vad=None if text_only else inference.VAD(model="silero"),  # runs on this computer, comes with livekit-agents
        turn_handling={
            # LiveKit's defaults can use its cloud models. These two run locally and need no account.
            "turn_detection": "vad",
            "interruption": {"mode": "vad"},
            "endpointing": {"min_delay": 0.6, "max_delay": 3.0},
            # Off: it asks Evon before the caller has finished, which costs tokens and trips the
            # one-request-a-second limit. It would also run llm_node, which makes the booking, too early.
            "preemptive_generation": {"enabled": False},
        },
    )


# ---------------------------------------------------------------------------
# The LiveKit worker: what runs when a real call comes in (console, dev and start)
# ---------------------------------------------------------------------------

server = AgentServer()


@server.rtc_session(agent_name=AGENT_NAME)
async def answer_phone(ctx: JobContext) -> None:
    hotel = load_hotel(HERE / "hotel.json")
    phone = ""
    if not ctx.is_fake_job():  # console mode has no room and no caller to wait for
        await ctx.connect()
        caller = await ctx.wait_for_participant()
        phone = caller.attributes.get("sip.phoneNumber", "")  # LiveKit fills this in for phone calls
    session = build_session(hotel)
    await session.start(room=ctx.room, agent=HotelAgent(Bookings(hotel, HERE / "out" / "bookings.sqlite"), phone))


def run_worker(command: str) -> None:
    load_hotel(HERE / "hotel.json")
    check_settings()
    if command in ("dev", "start", "connect"):
        missing = [k for k in ("LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file. They come from your LiveKit project. "
                             "To try the agent without LiveKit, run: hotel_agent.py call")
    cli.run_app(server)


# ---------------------------------------------------------------------------
# call: the same agent and session, with recordings in place of a phone line
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> bytes:
    with wave.open(str(path)) as w:
        if (w.getsampwidth(), w.getnchannels(), w.getframerate()) != (2, 1, RATE):
            raise ValueError(f"{path.name} must be a 16-bit mono WAV at {RATE} Hz.")
        return w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def trim_end(pcm: bytes) -> bytes:
    """Drop the quiet tail, so waiting time is counted from the caller's last word."""
    samples = array.array("h", pcm)
    end = next((i for i in range(len(samples) - 1, -1, -1) if abs(samples[i]) > 400), len(samples) - 1)
    return samples[:end + 1].tobytes()


class CallerLine(io.AudioInput):
    """The caller's side of the line: 20 ms frames at the speed a phone would send them."""

    def __init__(self) -> None:
        super().__init__(label="Recorded caller")
        self.frames: asyncio.Queue[rtc.AudioFrame] = asyncio.Queue()
        self.seconds = 0.0

    async def __anext__(self) -> rtc.AudioFrame:
        return await self.frames.get()

    async def play(self, pcm: bytes) -> None:
        samples = RATE // 50
        started = time.monotonic()
        for n, i in enumerate(range(0, len(pcm), samples * 2)):
            chunk = pcm[i:i + samples * 2].ljust(samples * 2, b"\0")
            self.frames.put_nowait(rtc.AudioFrame(chunk, RATE, 1, samples))
            self.seconds += 0.02
            await asyncio.sleep(max(0, started + (n + 1) * 0.02 - time.monotonic()))


class AgentLine(io.AudioOutput):
    """The agent's side of the line: keeps the audio, and reports it as played at once so a test runs quickly."""

    def __init__(self) -> None:
        super().__init__(label="Recorder", capabilities=io.AudioOutputCapabilities(pause=False), sample_rate=RATE)
        self.pcm, self.first_at, self.length = b"", 0.0, 0.0

    async def capture_frame(self, frame: rtc.AudioFrame) -> None:
        await super().capture_frame(frame)
        if not self.length:
            self.first_at = self.first_at or time.monotonic()
            self.on_playback_started(created_at=time.time())
        self.pcm += bytes(frame.data)
        self.length += frame.duration

    def flush(self) -> None:
        super().flush()
        if self.length:
            self.on_playback_finished(playback_position=self.length, interrupted=False)
            self.length = 0.0

    def clear_buffer(self) -> None:
        self.flush()


def plain_error(error) -> str:
    """One readable line for a failure inside the session."""
    who = {"stt_error": "Prisma", "llm_error": "Evon", "tts_error": "Timbre"}.get(getattr(error, "type", ""), "The call")
    cause = getattr(error, "error", error)
    code = getattr(cause, "status_code", None)
    if code in (401, 403):
        return f"{who} returned {code}. Check GNANI_API_KEY" + (", and that it has LLM access." if who == "Evon" else ".")
    if type(cause).__name__ in ("APIConnectionError", "APITimeoutError"):
        return f"Could not reach {who}. Check your internet connection, then run it again."
    if code == 429:
        return f"{who} is busy (429) on every try. Wait a minute, then run it again."
    return f"{who} failed: {str(cause).splitlines()[0][:200]}"


async def answer_call(call: dict, turns: list[bytes], hotel: dict, books: Bookings, text_only: bool) -> dict:
    """Run one sample call from greeting to goodbye. Returns everything the report needs."""
    session, agent = build_session(hotel, text_only), HotelAgent(books, call["phone"])
    caller, line = CallerLine(), AgentLine()
    failed: asyncio.Future = asyncio.get_running_loop().create_future()
    lines, waits, recording, shown, turn = [], [], b"", 0, 0

    def show_tools() -> None:
        nonlocal shown
        for step in agent.log[shown:]:
            print(f"    tool  {step['tool']}({', '.join(map(str, step['arguments'].values()))}) -> {step['result']}")
        shown = len(agent.log)

    def on_error(event) -> None:
        if not getattr(event.error, "recoverable", False) and not failed.done():
            failed.set_result(plain_error(event.error))

    def on_item(event) -> None:
        item = event.item
        if getattr(item, "role", "") in ("user", "assistant") and item.text_content:
            who = "caller" if item.role == "user" else "agent"
            lines.append({"who": who, "turn": turn, "text": item.text_content})
            show_tools()  # the tool ran before the sentence it speaks
            print(f"  {who:<7} {item.text_content}")

    async def within_limits(work, what: str) -> None:
        """Wait for the agent, but stop as soon as a service fails or stays silent."""
        task = asyncio.ensure_future(work)
        await asyncio.wait({task, failed}, timeout=REPLY_TIMEOUT, return_when=asyncio.FIRST_COMPLETED)
        if task.done() and not failed.done():
            if isinstance(task.exception(), APIError):  # text mode raises Evon's failure here
                raise ValueError(plain_error(LLMError(timestamp=0, label="", error=task.exception(), recoverable=False)))
            return task.result()
        task.cancel()
        raise ValueError(failed.result() if failed.done() else
                         f"No answer to {what} within {REPLY_TIMEOUT} seconds. Check the recording has speech in it, then run it again.")

    async def reply_after(count: int) -> None:
        """Send silence, as a quiet phone line would, until the agent has answered and finished."""
        while len([x for x in lines if x["who"] == "agent"]) <= count:
            await caller.play(bytes(RATE // 5))  # 0.1 s
        await session.wait_for_idle()

    session.on("error", on_error)
    session.on("conversation_item_added", on_item)
    if not text_only:
        session.input.audio, session.output.audio = caller, line
    try:
        await session.start(agent=agent)
        await within_limits(session.wait_for_idle(), "the greeting")
        recording += line.pcm
        for n, pcm in enumerate(turns, start=1):
            turn = n
            line.pcm, line.first_at = b"", 0.0
            agent_lines = len([x for x in lines if x["who"] == "agent"])
            if text_only:
                agent.set_language(call["turns"][n - 1])

                async def typed() -> None:
                    await session.run(user_input=call["turns"][n - 1])

                await within_limits(typed(), f"turn {n}")
            else:
                await caller.play(pcm)
                spoke_until = time.monotonic()
                await within_limits(reply_after(agent_lines), f"turn {n}")
                waits.append(round(line.first_at - spoke_until, 2))
                recording += bytes(RATE) + pcm + bytes(int(RATE * max(0, waits[-1])) * 2) + line.pcm
    finally:
        await session.aclose()
    usage = {u.type: u for u in session.usage.model_usage}
    evon, timbre = usage.get("llm_usage"), usage.get("tts_usage")
    return {"id": call["id"], "phone": call["phone"], "language": agent.language, "lines": lines, "tools": agent.log,
            "wait_seconds": waits, "evon": agent.evon, "recording": recording,
            "prisma_seconds": round(caller.seconds, 1),
            "timbre_characters": timbre.characters_count if timbre else 0,
            "evon_requests": len(agent.evon),
            "evon_tokens": (evon.input_tokens + evon.output_tokens) if evon else 0}


def heard_by_turn(lines: list[dict]) -> list[str]:
    """What Prisma heard, one text per caller turn. A pause inside a turn can split it into two transcripts."""
    turns: dict[int, list[str]] = {}
    for line in lines:
        if line["who"] == "caller":
            turns.setdefault(line["turn"], []).append(line["text"])
    return [" ".join(parts) for parts in turns.values()]


def turn_file(folder: Path, call: dict, n: int) -> Path:
    return folder / call["id"] / f"turn_{n}.wav"


def load_calls(path: Path, only: str = "") -> list[dict]:
    calls = read_json(path)["calls"]
    for call in calls:
        check_voice(call["voice"], call["id"])
        for text in call["turns"]:
            check_tags(text)
    if only and only not in [c["id"] for c in calls]:
        raise ValueError(f"No call '{only}' in {path.name}. Choose one of: {', '.join(c['id'] for c in calls)}.")
    return [c for c in calls if only in ("", c["id"])]


def answer_calls(args) -> None:
    hotel, calls = load_hotel(args.hotel), load_calls(args.calls, args.only)
    audio: dict[str, list[bytes]] = {}
    for call in calls:
        audio[call["id"]] = [b""] * len(call["turns"])
        for n in range(1, len(call["turns"]) + 1):
            path = turn_file(args.audio, call, n)
            if args.text:
                continue
            if not path.exists():
                raise ValueError(f"{path} is missing. Run make-sample first, or pass --text.")
            audio[call["id"]][n - 1] = trim_end(read_wav(path))
    check_settings()
    for noisy in ("livekit", "asyncio"):  # failures are printed as one plain line instead
        logging.getLogger(noisy).setLevel(logging.CRITICAL)

    args.out.mkdir(parents=True, exist_ok=True)
    database = args.out / "sample_bookings.sqlite"
    database.unlink(missing_ok=True)  # every sample run starts from the rooms in hotel.json
    books, done = Bookings(hotel, database), []
    for call in calls:
        print(f"Call {call['id']} from {call['phone']}:")
        done.append(asyncio.run(answer_call(call, audio[call["id"]], hotel, books, args.text)))
        if done[-1]["wait_seconds"]:
            print("  waited  " + ", ".join(f"{s:.1f}s" for s in done[-1]["wait_seconds"]) + " for each answer")

    for result in done:
        recording = result.pop("recording")
        if recording:
            write_wav(args.out / f"{result['id']}.wav", recording)
    (args.out / "evon_turns.json").write_text(json.dumps(
        {r["id"]: {"language": r["language"], "heard": heard_by_turn(r["lines"]), "evon": r.pop("evon")} for r in done}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "calls.json").write_text(json.dumps(done, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    show_bookings(books)
    print(f"Saved the calls to {args.out}. "
          f"Billable characters: {sum(r['timbre_characters'] for r in done)}. "
          f"Prisma audio: {sum(r['prisma_seconds'] for r in done):.1f} s. "
          f"Evon: {sum(r['evon_requests'] for r in done)} call(s), {sum(r['evon_tokens'] for r in done)} tokens.")


def show_bookings(books: Bookings) -> None:
    rows = books.all()
    print(f"{len(rows)} booking(s):")
    for number, room, check_in, nights, guests, name, phone, total in rows:
        print(f"  {number}  {room:<9} {check_in}  {nights} night(s)  {guests} guest(s)  Rs {total:,}  {name}  {phone}")


def make_sample(calls_path: Path, out: Path) -> None:
    calls = load_calls(calls_path)
    client, billable = TimbreClient(), 0
    for call in calls:
        for n, text in enumerate(call["turns"], start=1):
            path = turn_file(out, call, n)
            client.synthesize(text, voice=call["voice"], language=call["language"],
                              audio_config=AudioConfig(sample_rate=RATE), output_file=path)
            billable += len(text)
            print(f"  {call['id']:<8} turn {n}  {len(read_wav(path)) / 2 / RATE:4.1f}s  {text}")
    print(f"Saved the callers to {out}. Billable characters: {billable}")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] in ("console", "dev", "start", "connect"):
        run_worker(sys.argv[1])  # LiveKit reads the rest of the command line itself
        return
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make-sample", help="voice the sample callers with Timbre 3")
    m.add_argument("--calls", type=Path, default=HERE / "sample_caller.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_caller")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    c = sub.add_parser("call", help="answer the sample calls, without a LiveKit account")
    c.add_argument("--calls", type=Path, default=HERE / "sample_caller.json", help="who calls, and what they say")
    c.add_argument("--audio", type=Path, default=HERE / "sample_caller",
                   help="folder with CALL_ID/turn_N.wav (16-bit mono, 16000 Hz)")
    c.add_argument("--hotel", type=Path, default=HERE / "hotel.json")
    c.add_argument("--only", default="", help="answer just this call id")
    c.add_argument("--text", action="store_true", help="send the caller's words as text: no Prisma, no Timbre")
    c.add_argument("--out", type=Path, default=HERE / "out")
    b = sub.add_parser("bookings", help="list the bookings made on real calls (console, dev and start)")
    b.add_argument("--db", type=Path, default=HERE / "out" / "bookings.sqlite")
    for name in ("console", "dev", "start"):
        sub.add_parser(name, help="run as a LiveKit worker", add_help=False)
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_caller", args.force)
        make_sample(args.calls, args.out)
    elif args.command == "call":
        answer_calls(args)
    else:
        if not args.db.exists():
            raise ValueError(f"No bookings yet: {args.db} does not exist. It appears after the first real call.")
        show_bookings(Bookings(load_hotel(HERE / "hotel.json"), args.db))


if __name__ == "__main__":
    run(main)
