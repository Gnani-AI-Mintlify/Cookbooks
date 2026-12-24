"""Book, move and cancel clinic appointments by phone, in the caller's language, with Evon function calling.

Make the sample callers (Timbre 3 voices four made-up patients calling the clinic):
    python3 book_appointments.py make-sample --calls sample_calls.json
Answer the calls: Prisma hears each turn, Evon calls the calendar tools, Timbre speaks the reply:
    python3 book_appointments.py answer --calls sample_calls.json --calendar calendar.json --out out
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import time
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

RATE = 24000  # a phone line needs no more; callers and replies share it so a call joins into one file
AUDIO = AudioConfig(sample_rate=RATE)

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


DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
SAYINGS = ("booked", "rescheduled", "cancelled", "handoff")


def load_clinic(path: Path) -> dict:
    """Read the clinic file and check every voice, template and doctor before anything is sent."""
    clinic = json.loads(path.read_text(encoding="utf-8"))
    for code, lang in clinic["languages"].items():
        if lang["voice"] not in VOICES:
            raise ValueError(f"'{lang['voice']}' ({code}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
        if len(lang["weekdays"]) != 7 or len(lang["months"]) != 12:
            raise ValueError(f"{code}: weekdays needs 7 names (Monday first) and months needs 12.")
        missing = [s for s in SAYINGS if not lang["say"].get(s, "").strip()]
        if missing:  # a caller must never get silence because one template is missing
            raise ValueError(f"{code} has no {', '.join(missing)} template in \"say\".")
        for text in lang["say"].values():
            check_tags(text)
        for doc_id, doc in clinic["doctors"].items():
            if not doc["spoken"].get(code):
                raise ValueError(f"Doctor {doc_id} has no spoken name in {code}.")
    if clinic["fallback_language"] not in clinic["languages"]:
        raise ValueError("fallback_language must be one of the clinic's languages.")
    for doc_id, doc in clinic["doctors"].items():
        bad = [d for d in doc["hours"] if d not in DAYS]
        if bad:
            raise ValueError(f"Doctor {doc_id}: unknown day(s) {bad} in hours; use {', '.join(DAYS)}.")
    try:
        clinic_now(clinic)
    except ValueError:
        raise ValueError('In the clinic file, "today" must be "auto" or a date like 2026-11-24, '
                         'and "utc_offset" must look like +05:30.') from None
    return clinic


def clinic_now(clinic: dict) -> dt.datetime:
    """The date and time at the clinic, even if this computer's clock is set to another time zone.

    A date written in "today" is a pretend day for testing: it always starts at midnight, so no time has passed yet."""
    now = dt.datetime.now(dt.datetime.strptime(clinic.get("utc_offset", "+05:30"), "%z").tzinfo).replace(tzinfo=None)
    if clinic["today"] in ("auto", now.date().isoformat()):
        return now
    return dt.datetime.combine(dt.date.fromisoformat(clinic["today"]), dt.time())


# ---------------------------------------------------------------------------
# The calendar: every rule lives here, in plain Python, not in the model
# ---------------------------------------------------------------------------

def minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def hhmm(total: int) -> str:
    return f"{total // 60:02d}:{total % 60:02d}"


class Calendar:
    """The clinic's appointments. Evon can only change them through these methods, and each one checks the rules."""

    def __init__(self, data: dict, clinic: dict, phone: str, now=None):
        self.data, self.clinic, self.phone = data, clinic, phone
        self.now = now or (lambda: clinic_now(clinic))  # asked every time, because a call takes minutes
        self.today = self.now().date()
        self.changes: list[dict] = []

    # --- helpers --------------------------------------------------------------

    def _date(self, value: str) -> dt.date | str:
        try:
            day = dt.date.fromisoformat(str(value))
        except ValueError:
            return "bad_date: use YYYY-MM-DD"
        if day < self.today:
            return "date_in_past"
        if day > self.today + dt.timedelta(days=self.clinic["book_ahead_days"]):
            return f"too_far_ahead: bookings open {self.clinic['book_ahead_days']} days ahead"
        return day

    def _doctor(self, doctor_id: str) -> dict | str:
        doc = self.clinic["doctors"].get(str(doctor_id))
        return doc if doc else f"unknown_doctor: use one of {', '.join(self.clinic['doctors'])}"

    def _slots(self, doctor_id: str, day: dt.date) -> list[str]:
        """Every slot the doctor works that day, booked or not."""
        doc = self.clinic["doctors"][doctor_id]
        hours = doc["hours"].get(DAYS[day.weekday()])
        if not hours or day.isoformat() in doc["away"]:
            return []
        step = self.clinic["slot_minutes"]
        return [hhmm(t) for t in range(minutes(hours[0]), minutes(hours[1]), step)]

    def _taken(self, doctor_id: str, day: dt.date, ignore: str = "") -> set[str]:
        return {a["time"] for a in self.data["appointments"]
                if a["doctor"] == doctor_id and a["date"] == day.isoformat() and a["id"] != ignore}

    def _free(self, doctor_id: str, day: dt.date, ignore: str = "") -> list[str]:
        taken = self._taken(doctor_id, day, ignore)
        return [s for s in self._slots(doctor_id, day) if s not in taken and not self._passed(day, s)]

    def _passed(self, day: dt.date, time_: str) -> bool:
        return dt.datetime.combine(day, dt.time.fromisoformat(time_)) < self.now()

    def _nearest(self, doctor_id: str, day: dt.date, time_: str, ignore: str = "") -> list[str]:
        """The two free slots closest to the time asked for: how a receptionist resolves a clash."""
        free = self._free(doctor_id, day, ignore)
        return sorted(free, key=lambda s: (abs(minutes(s) - minutes(time_)), s))[:2] if free else []

    def _next_days(self, doctor_id: str, after: dt.date, ignore: str = "") -> list[str]:
        days, day = [], after
        while len(days) < 2 and day < self.today + dt.timedelta(days=self.clinic["book_ahead_days"]):
            day += dt.timedelta(days=1)
            if self._free(doctor_id, day, ignore):
                days.append(day.isoformat())
        return days

    def _check_slot(self, doctor_id: str, date: str, time_: str, ignore: str = "") -> dict:
        """Empty dict if the slot can be booked, else the problem plus the alternatives to offer."""
        doc, day = self._doctor(doctor_id), self._date(date)
        if isinstance(doc, str):
            return {"ok": False, "problem": doc}
        if isinstance(day, str):
            return {"ok": False, "problem": day}
        if not self._slots(doctor_id, day):
            why = "doctor_away" if day.isoformat() in doc["away"] else "doctor_not_working_that_day"
            return {"ok": False, "problem": why, "next_days_with_free_slots": self._next_days(doctor_id, day, ignore)}
        if not re.fullmatch(r"\d{2}:\d{2}", str(time_)) or str(time_) not in self._slots(doctor_id, day):
            return {"ok": False, "problem": "not_a_slot: the doctor sees patients at these times",
                    "free_slots": self._free(doctor_id, day, ignore)}
        if self._passed(day, time_):
            return {"ok": False, "problem": "time_already_passed", "free_slots": self._free(doctor_id, day, ignore),
                    "next_days_with_free_slots": self._next_days(doctor_id, day, ignore)}
        if time_ in self._taken(doctor_id, day, ignore):
            return {"ok": False, "problem": "slot_taken", "nearest_free": self._nearest(doctor_id, day, time_, ignore)}
        return {}

    def _mine(self, appointment_id: str) -> dict | None:
        for a in self.data["appointments"]:
            if a["id"] == appointment_id and a["phone"] == self.phone:  # callers only touch their own bookings
                return a
        return None

    def _log(self, action: str, appt: dict, before: str = "") -> None:
        self.changes.append({"action": action, "appointment": appt["id"], "patient": appt["patient"],
                             "phone": appt["phone"], "doctor": appt["doctor"], "from": before,
                             "to": "" if action == "cancelled" else f"{appt['date']} {appt['time']}"})

    # --- the tools Evon can call ----------------------------------------------

    def find_slots(self, doctor_id: str, date: str, around: str = "") -> dict:
        doc, day = self._doctor(doctor_id), self._date(date)
        if isinstance(doc, str) or isinstance(day, str):
            return {"ok": False, "problem": doc if isinstance(doc, str) else day}
        free = self._free(doctor_id, day)
        if not free:
            slots = self._slots(doctor_id, day)
            why = ("doctor_away" if day.isoformat() in doc["away"] else "doctor_not_working_that_day" if not slots else
                   "no_times_left_today" if all(self._passed(day, s) for s in slots) else "fully_booked")
            return {"ok": False, "problem": why, "next_days_with_free_slots": self._next_days(doctor_id, day)}
        # Two times to offer, closest to what the caller asked for: nobody remembers five times read out on a call.
        near = minutes(around) if re.fullmatch(r"\d{1,2}:\d{2}", str(around)) else minutes(free[0])
        offer = sorted(free, key=lambda s: (abs(minutes(s) - near), s))[:2]
        return {"ok": True, "doctor_id": doctor_id, "date": date, "weekday": DAYS[day.weekday()],
                "free_slots": free, "offer_these": sorted(offer)}

    def my_appointments(self) -> dict:
        mine = [a for a in self.data["appointments"] if a["phone"] == self.phone
                and dt.date.fromisoformat(a["date"]) >= self.today]
        return {"ok": True, "appointments": [
            {"appointment_id": a["id"], "doctor_id": a["doctor"], "date": a["date"],
             "weekday": DAYS[dt.date.fromisoformat(a["date"]).weekday()], "time": a["time"], "patient": a["patient"]}
            for a in mine]}

    def book(self, doctor_id: str, date: str, time: str, patient_name: str) -> dict:
        problem = self._check_slot(doctor_id, date, time)
        if problem:
            return problem
        same_day = [a for a in self.data["appointments"] if a["phone"] == self.phone
                    and a["doctor"] == doctor_id and a["date"] == date]
        if same_day:  # one booking per patient, doctor and day: a second call shouldn't double it
            return {"ok": False, "problem": "already_booked_that_day", "appointment_id": same_day[0]["id"],
                    "time": same_day[0]["time"]}
        if not str(patient_name).strip():
            return {"ok": False, "problem": "need_patient_name"}
        appt = {"id": f"A-{self.data['next_id']}", "doctor": doctor_id, "date": date, "time": time,
                "patient": str(patient_name).strip(), "phone": self.phone}
        self.data["next_id"] += 1
        self.data["appointments"].append(appt)
        self._log("booked", appt)
        return {"ok": True, "appointment_id": appt["id"], "doctor_id": doctor_id, "date": date, "time": time}

    def reschedule(self, appointment_id: str, date: str, time: str) -> dict:
        appt = self._mine(appointment_id)
        if not appt:
            return {"ok": False, "problem": "no_such_appointment_for_this_caller"}
        problem = self._check_slot(appt["doctor"], date, time, ignore=appt["id"])
        if problem:
            return problem
        before = f"{appt['date']} {appt['time']}"
        appt["date"], appt["time"] = date, time
        self._log("rescheduled", appt, before)
        return {"ok": True, "appointment_id": appt["id"], "date": date, "time": time}

    def cancel(self, appointment_id: str) -> dict:
        appt = self._mine(appointment_id)
        if not appt:
            return {"ok": False, "problem": "no_such_appointment_for_this_caller"}
        self.data["appointments"].remove(appt)
        self._log("cancelled", appt, f"{appt['date']} {appt['time']}")
        return {"ok": True, "appointment_id": appt["id"]}

    def hand_to_staff(self, reason: str) -> dict:
        return {"ok": True, "note": "A staff member will take over the call."}


WRITES = {"book": "booked", "reschedule": "rescheduled", "cancel": "cancelled"}


def tool_specs(clinic: dict) -> list[dict]:
    """The functions Evon may call, in the OpenAI tools format. The descriptions are the instructions."""
    doctors = list(clinic["doctors"])
    date = {"type": "string", "description": "YYYY-MM-DD"}
    time_ = {"type": "string", "description": "HH:MM, 24-hour, one of the doctor's slots"}

    def fn(name: str, description: str, properties: dict | None = None) -> dict:
        properties = properties or {}
        return {"type": "function", "function": {"name": name, "description": description, "parameters": {
            "type": "object", "properties": properties, "required": list(properties)}}}

    return [
        fn("find_slots", "List a doctor's free slots on one date, and the two to offer (offer_these). "
           "Call it before offering any time.",
           {"doctor_id": {"type": "string", "enum": doctors}, "date": date,
            "around": {"type": "string", "description": "HH:MM the caller asked for, or empty"}}),
        fn("my_appointments", "List the caller's upcoming appointments (found by their phone number)."),
        fn("book", "Book a new appointment for the caller. Only call it once the caller has named an exact free time.",
           {"doctor_id": {"type": "string", "enum": doctors}, "date": date, "time": time_,
            "patient_name": {"type": "string", "description": "the patient's name as the caller said it, in their script"}}),
        fn("reschedule", "Move one of the caller's appointments. Only call it once the caller has named an exact free time.",
           {"appointment_id": {"type": "string"}, "date": date, "time": time_}),
        fn("cancel", "Cancel one of the caller's appointments, once it is clear which one.",
           {"appointment_id": {"type": "string"}}),
        fn("hand_to_staff", "Pass the call to a person: medical questions, emergencies, bills, reports, "
           "complaints, or anything the other tools can't do.", {"reason": {"type": "string"}}),
    ]


def call_tool(calendar: Calendar, name: str, arguments: str | dict) -> dict:
    """Run one tool call. Bad names or arguments come back to Evon as a problem, never as a crash."""
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else dict(arguments)
    except ValueError:
        return {"ok": False, "problem": "arguments_not_json"}
    method = getattr(calendar, name, None) if name in {"find_slots", "my_appointments", "book", "reschedule",
                                                       "cancel", "hand_to_staff"} else None
    if method is None:
        return {"ok": False, "problem": f"no_tool_named_{name}"}
    try:
        return method(**args)
    except TypeError as err:
        return {"ok": False, "problem": f"bad_arguments: {err}"}


# ---------------------------------------------------------------------------
# What the clinic says: Evon's words while talking, approved templates once something changes
# ---------------------------------------------------------------------------

def spoken_date(day: str, lang: dict) -> str:
    d = dt.date.fromisoformat(day)
    return f"{lang['weekdays'][d.weekday()]}, {d.day} {lang['months'][d.month - 1]}"


def spoken_time(value: str, lang: dict) -> tuple[str, str]:
    """(daypart, 12-hour time): 17:30 becomes ("शाम", "5:30"), which Timbre reads as people say it."""
    h, m = map(int, value.split(":"))
    part = "morning" if h < 12 else "afternoon" if h < 16 else "evening"
    return lang["dayparts"][part], f"{(h - 1) % 12 + 1}:{m:02d}"


def confirmation(kind: str, appt: dict, clinic: dict, code: str) -> str:
    """The sentence a patient hears after a change. Every detail comes from the calendar, not from Evon."""
    lang = clinic["languages"][code]
    daypart, time_ = spoken_time(appt["time"], lang)
    return lang["say"][kind].format(patient=appt["patient"], doctor=clinic["doctors"][appt["doctor"]]["spoken"][code],
                                    date=spoken_date(appt["date"], lang), daypart=daypart, time=time_)


# Unicode blocks of the scripts the clinic answers in, to check Evon replied in the caller's language.
SCRIPTS = {"hi-IN": (0x0900, 0x097F), "bn-IN": (0x0980, 0x09FF), "ta-IN": (0x0B80, 0x0BFF),
           "te-IN": (0x0C00, 0x0C7F), "kn-IN": (0x0C80, 0x0CFF), "ml-IN": (0x0D00, 0x0D7F)}


def in_script(text: str, code: str) -> bool:
    """True if most letters are in the language's own script (English words inside are fine)."""
    lo, hi = SCRIPTS.get(code, (0, 0x10FFFF))
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(lo <= ord(c) <= hi for c in letters) >= 0.6 * len(letters)


def pick_language(detected: str, transcript: str, clinic: dict) -> str:
    """Prisma's language code first, then the script the words came back in, then the fallback."""
    spoken = detected.split(",")[0].strip()
    if spoken in clinic["languages"]:
        return spoken
    for code in clinic["languages"]:
        if in_script(transcript, code):
            return code
    return clinic["fallback_language"]


# ---------------------------------------------------------------------------
# Prisma: one REST request per caller turn, with the language detected for you
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def read_wav(path: Path) -> tuple[int, bytes]:
    try:
        w = wave.open(str(path))
    except (wave.Error, EOFError):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it first: "
                         "ffmpeg -i in.m4a -ac 1 -ar 24000 out.wav") from None
    with w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        return w.getframerate(), w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes, rate: int = RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def seconds_of(path: Path) -> float:
    rate, pcm = read_wav(path)
    return len(pcm) / 2 / rate


def check_recording(path: Path) -> None:
    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. Split the turn at a pause.")


def transcribe(path: Path, clinic: dict, key: str) -> tuple[str, str]:
    """One turn, up to 30 s. indic-auto tells us which language the caller spoke."""
    import requests

    form = {
        "model": STT_MODEL,
        "language_code": "indic-auto",  # the caller could speak any of the clinic's languages
        "format": "transcribe",
        "topic": clinic["topic"],
        "keyterms": json.dumps(clinic["keyterms"], ensure_ascii=False),  # doctor names, in each script
    }
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=form, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the turn again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            reply = response.json()
            return reply.get("transcript", "").strip(), reply.get("detected_language_code") or ""
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


# ---------------------------------------------------------------------------
# Evon: talk to the caller, and call the calendar tools when something needs checking or changing
# ---------------------------------------------------------------------------

SYSTEM = (
    "You are the phone receptionist of {clinic}. You speak as a woman (in Hindi, use feminine verb forms). "
    "Today is {today}. The next days are:\n{days}\n"
    "Doctors:\n{doctors}\n"
    "You can only find free slots, book, move and cancel appointments, using the tools. "
    "Never say a time is free unless find_slots or a tool result said so. "
    "Book or move only when the caller has named one exact time that a tool showed is free; "
    "otherwise offer only the two times in offer_these and ask which one. If a tool reports a problem, explain it "
    "simply and offer the alternatives it gave. "
    "For medical questions, emergencies or anything else, call hand_to_staff. Never give medical advice. "
    "Reply to the caller in {language} only, in {language} script, in one or two short spoken sentences. "
    "Never say you will check or ask the caller to wait: use the tools in the same turn, then say what you found. "
    "The tools already know the caller's phone number, so never ask for it. "
    "To move or cancel, call my_appointments first. A caller who asks to cancel has already agreed: call cancel. "
    "Move only to a time the caller has agreed to. "
    "Never say something is booked, moved or cancelled unless the tool result said ok. "
    "Say times the way people say them on the phone (5:30 in the evening), not as 17:30. No lists, no markdown."
)
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out


def system_prompt(clinic: dict, code: str) -> str:
    """Evon's instructions. The caller's phone number stays here: the tools use it, and Evon doesn't need it."""
    today = clinic_now(clinic).date()
    days = "\n".join(f"- {(today + dt.timedelta(days=i)).isoformat()} {(today + dt.timedelta(days=i)).strftime('%A')}"
                     + (" (today)" if i == 0 else " (tomorrow)" if i == 1 else "") for i in range(8))
    doctors = "\n".join(
        f"- {doc_id}: {d['name']}, {d['speciality']}. Hours: "
        + ", ".join(f"{day} {h[0]}-{h[1]}" for day, h in d["hours"].items())
        + (f". Away on {', '.join(d['away'])}" if d["away"] else "")
        for doc_id, d in clinic["doctors"].items())
    return SYSTEM.format(clinic=clinic["clinic"], today=f"{today.isoformat()} {today.strftime('%A')}",
                         days=days, doctors=doctors, language=clinic["languages"][code]["name"])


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


def ask_evon(llm, usage: dict, messages: list[dict], tools: list[dict]):
    """One Evon request, retried when it is busy. Returns the assistant message."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.1,
                **thinking_off(),  # Evon thinks by default; a receptionist's turn doesn't need it
                messages=messages,
                tools=tools,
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
    return response.choices[0].message


# "Cancelled", "booked" or "moved" said as done, in the languages this was tested in. Add yours if you add a language.
DONE_RE = re.compile(
    r"(?:रद्द|कैंसल|कैंसिल|बुक|पक्क|बदल|शिफ्ट)[^।?]{0,25}(?:गया|गई|गयी|दिया|दी है|चुक)|"
    r"(?:বাতিল|বুক|পরিবর্তন|বদল)[^।?]{0,25}(?:হয়েছে|হয়েছে|গেছে|দিয়েছি|দিয়েছি|করেছি)|"
    r"(?:ரத்து|பதிவு|புக்|மாற்ற)[^.?]{0,25}(?:பட்டது|பட்டுள்ளது|விட்டது|விட்டேன்|ஆகிவிட்டது)|"
    r"\b(?:been|is|are|now|have|i've|successfully) (?:now |successfully )?(?:cancell?ed|booked|confirmed|moved|rescheduled|changed)", re.I)


def evon_turn(llm, usage: dict, messages: list[dict], tools: list[dict], calendar: Calendar,
              code: str, clinic: dict) -> tuple[list[dict], str]:
    """Let Evon call tools until it has something to say. Returns (tool calls made, Evon's reply)."""
    made, nudged = [], False
    for _ in range(5):  # a turn rarely needs more than two tool rounds; stop a loop early
        message = ask_evon(llm, usage, messages, tools)
        messages.append(message.model_dump(exclude_none=True))
        if not message.tool_calls:
            reply = TAG_RE.sub("", message.content or "").strip()  # Evon's words are spoken: drop stray markup
            if reply and not in_script(reply, code):
                # Evon can answer in English even when asked in Hindi. Ask once more, in the right script.
                name = clinic["languages"][code]["name"]
                messages.append({"role": "user", "content": f"(Say that again in {name}, in {name} script.)"})
                continue
            handed_over = any(call["name"] == "hand_to_staff" for call in made)
            claimed = bool(DONE_RE.search(reply))  # "it is cancelled", when no tool has changed anything
            if reply and not handed_over and not calendar.changes and ("?" not in reply or claimed):
                # "Please wait, I'm checking" and nothing more: the caller would be left hanging.
                if nudged:
                    return made, "" if claimed else reply  # never tell a caller it is done when it isn't: a person takes over
                nudged = True
                messages.append({"role": "user", "content":
                                 "(Nothing has been booked, moved or cancelled yet, and you asked nothing. Use the tools now to do "
                                 "what the caller asked, or ask the one question you need answered.)" if made else
                                 "(The caller hasn't heard that yet. If you said you would check or do something, use the tools "
                                 "now. If you need something from the caller, ask for it. If you only gave information or "
                                 "thanks, say it again.)"})
                continue
            return made, reply
        for call in message.tool_calls:
            result = call_tool(calendar, call.function.name, call.function.arguments)
            made.append({"name": call.function.name, "arguments": json.loads(call.function.arguments or "{}"),
                         "result": result})
            messages.append({"role": "tool", "tool_call_id": call.id,
                             "content": json.dumps(result, ensure_ascii=False)})
    return made, ""  # no answer after five rounds: hand the call to a person


def replay_turn(record: dict, calendar: Calendar) -> tuple[list[dict], str]:
    """--no-llm: run the tool calls a live run made (sample_evon_turns.json) against the calendar, for free."""
    made = [dict(c, result=call_tool(calendar, c["name"], c["arguments"])) for c in record["tool_calls"]]
    return made, record["reply"]


# ---------------------------------------------------------------------------
# make-sample: four callers, voiced by Timbre 3
# ---------------------------------------------------------------------------

def turn_file(audio_dir: Path, call: dict, n: int) -> Path:
    return audio_dir / call["id"] / f"turn_{n}.wav"


def make_sample(calls_path: Path, out: Path) -> None:
    calls = json.loads(calls_path.read_text(encoding="utf-8"))["calls"]
    for call in calls:
        if call["voice"] not in VOICES:
            raise ValueError(f"'{call['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
        for text in call["turns"]:
            check_tags(text)
    client, billable = TimbreClient(), 0
    for call in calls:
        for n, text in enumerate(call["turns"], start=1):
            path = turn_file(out, call, n)
            client.synthesize(text, voice=call["voice"], model=MODEL, language=call["language"],
                              audio_config=AUDIO, output_file=path)
            billable += len(text)
            print(f"  {call['id']:<20} turn {n}  {seconds_of(path):4.1f}s  {text}")
    print(f"Saved {sum(len(c['turns']) for c in calls)} caller turns to {out}. "
          f"Billable characters: {billable}")


# ---------------------------------------------------------------------------
# answer: every call, turn by turn
# ---------------------------------------------------------------------------

CHANGE_COLUMNS = ["saved_at", "call", "action", "appointment", "patient", "phone", "doctor", "from", "to"]


def save_json(path: Path, value) -> None:
    """Write a new file, then swap it in, so stopping halfway can't leave a broken calendar."""
    new = path.with_name(path.name + ".new")
    new.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    new.replace(path)


def changes_file(out: Path) -> Path:
    """The list of changes only grows: every run adds rows. A file with other columns is left alone."""
    n, path = 1, out / "changes.csv"
    while path.exists():
        with path.open("r+", newline="", encoding="utf-8-sig", errors="replace") as f:  # r+ also finds out if Excel has it open
            if next(csv.reader(f), CHANGE_COLUMNS) == CHANGE_COLUMNS:
                break
        n += 1
        path = out / f"changes_{n}.csv"
    return path


def add_changes(path: Path, call_id: str, changes: list[dict]) -> None:
    new = not path.exists() or not path.stat().st_size
    with path.open("a", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Indian scripts
        writer = csv.DictWriter(f, fieldnames=CHANGE_COLUMNS)
        if new:
            writer.writeheader()
        for change in changes:
            writer.writerow({"saved_at": dt.datetime.now().isoformat(timespec="seconds"), "call": call_id, **change})


def keep_last_calendar(source: Path, target: Path) -> None:
    """This run starts from another calendar, so the one an earlier run saved gets a new name instead of being replaced."""
    if not target.exists() or target.resolve() == source.resolve() or target.read_bytes() == source.read_bytes():
        return
    kept, n = target.with_name(f"calendar_{dt.datetime.now():%Y%m%d-%H%M%S}.json"), 1
    while kept.exists():
        n += 1
        kept = target.with_name(f"calendar_{dt.datetime.now():%Y%m%d-%H%M%S}_{n}.json")
    kept.write_bytes(target.read_bytes())
    print(f"Note: this run starts from {source.name}. The calendar saved by the last run is kept as {kept.name}. "
          f"To carry on from it instead, use --calendar with that file.")


def answer(args) -> None:
    clinic = load_clinic(args.clinic)
    calls = json.loads(args.calls.read_text(encoding="utf-8"))["calls"]
    for call in calls:
        for n in range(1, len(call["turns"]) + 1):
            if not turn_file(args.audio, call, n).exists():
                raise ValueError(f"{turn_file(args.audio, call, n)} is missing. Run make-sample first.")
            check_recording(turn_file(args.audio, call, n))  # every file is opened before the first paid request
    data = json.loads(args.calendar.read_text(encoding="utf-8"))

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

    client = TimbreClient()
    tools = tool_specs(clinic)
    args.out.mkdir(parents=True, exist_ok=True)
    changes_path = changes_file(args.out)
    keep_last_calendar(args.calendar, args.out / "calendar.json")
    if clinic["today"] != "auto":
        print(f"Note: today is set to {clinic['today']} in {args.clinic.name}. For a real clinic, set it to \"auto\".")
    log, change_count, evon_turns = [], 0, {}
    billable, prisma_seconds, everything = 0, 0.0, b""
    gap = bytes(int(0.5 * RATE) * 2)
    for call in calls:
        calendar, saved = Calendar(data, clinic, call["phone"]), 0
        print(f"Call {call['id']} from {call['phone']}:")
        messages, code, conversation, status = [], "", b"", "open"
        for n in range(1, len(call["turns"]) + 1):
            audio = turn_file(args.audio, call, n)
            transcript, detected = transcribe(audio, clinic, client.api_key)
            prisma_seconds += seconds_of(audio)
            if not code:  # the language of the first turn is the language of the call
                code = pick_language(detected, transcript, clinic)
                messages = [{"role": "system", "content": system_prompt(clinic, code)}]
            messages.append({"role": "user", "content": transcript})
            if llm is not None:
                made, reply = evon_turn(llm, usage, messages, tools, calendar, code, clinic)
            else:
                record = replay[call["id"]][n - 1]
                code = record["language"]  # the dry run's fake Prisma always hears Hindi
                made, reply = replay_turn(record, calendar)
            evon_turns.setdefault(call["id"], []).append(
                {"language": code, "tool_calls": [{"name": c["name"], "arguments": c["arguments"]} for c in made],
                 "reply": reply})

            # Saved before the caller hears a word: a confirmation is only spoken for a change that is on disk.
            if len(calendar.changes) > saved:
                add_changes(changes_path, call["id"], calendar.changes[saved:])
                save_json(args.out / "calendar.json", data)
                change_count += len(calendar.changes) - saved
                saved = len(calendar.changes)

            # What the caller hears: a fixed template once the calendar changed, so dates and times can't drift.
            writes = [c for c in made if c["name"] in WRITES and c["result"].get("ok")]
            if any(c["name"] == "hand_to_staff" for c in made) or not reply and not writes:
                spoken, status = clinic["languages"][code]["say"]["handoff"], "handed to staff"
            elif writes:
                last = writes[-1]
                change = calendar.changes[-1]
                appt = next((a for a in data["appointments"] if a["id"] == change["appointment"]), None)
                if appt is None:  # cancelled: rebuild the details from the change log
                    day, time_ = change["from"].split()
                    appt = {"patient": change["patient"], "doctor": change["doctor"], "date": day, "time": time_}
                spoken, status = confirmation(WRITES[last["name"]], appt, clinic, code), WRITES[last["name"]]
            else:
                spoken = reply
            check_tags(spoken)
            reply_path = args.out / "calls" / call["id"] / f"reply_{n}.wav"
            client.synthesize(spoken, voice=clinic["languages"][code]["voice"], model=MODEL, language=code,
                              audio_config=AUDIO, output_file=reply_path)
            billable += len(spoken)

            print(f"  caller  {detected or '?':<6} {transcript}")
            for c in made:
                result = c["result"]
                outcome = "ok" if result.get("ok") else result.get("problem", "?")
                extra = result.get("free_slots") or result.get("nearest_free") or result.get("next_days_with_free_slots") or ""
                shown = ", ".join(str(v) for v in c["arguments"].values() if v != "")
                print(f"    tool  {c['name']}({shown}) -> {outcome} {extra}".rstrip())
            print(f"  clinic  {code:<6} {seconds_of(reply_path):4.1f}s  {' '.join(TAG_RE.sub('', spoken).split())}")
            log.append({"call": call["id"], "phone": call["phone"], "turn": n, "language": code, "detected": detected,
                        "transcript": transcript, "tool_calls": made, "evon_reply": reply, "spoken": spoken,
                        "reply_file": str(reply_path.relative_to(args.out)), "status": status})
            save_json(args.out / "calls.json", log)  # after every turn, so a stopped run keeps what happened
            save_json(args.out / "evon_turns.json", evon_turns)
            rate, pcm = read_wav(audio)
            if rate == RATE:  # caller, then the clinic's reply: one file to hear the whole call
                conversation += pcm + gap + read_wav(reply_path)[1] + gap
        if status == "open":  # the call ended with nothing booked, moved, cancelled or passed on
            status = log[-1]["status"] = "left open: staff should call back"
        write_wav(args.out / "calls" / call["id"] / "conversation.wav", conversation)
        everything += conversation + gap * 2
        print(f"  -> {status}")

    save_json(args.out / "calendar.json", data)
    save_json(args.out / "calls.json", log)
    if not changes_path.exists():
        add_changes(changes_path, "", [])  # no changes yet: just the headings
    write_wav(args.out / "conversation.wav", everything)
    print(f"Saved calendar.json, {changes_path.name}, calls.json and conversation.wav to {args.out}. "
          f"{change_count} change(s) to the calendar. Billable characters: {billable}. "
          f"Audio sent to Prisma: {prisma_seconds:.1f} s. Evon: {usage['calls']} calls, {usage['tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample callers with Timbre 3")
    m.add_argument("--calls", type=Path, default=HERE / "sample_calls.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_calls")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    a = sub.add_parser("answer", help="answer every call: Prisma, Evon with tools, Timbre")
    a.add_argument("--calls", type=Path, default=HERE / "sample_calls.json", help="who called, from which number")
    a.add_argument("--audio", type=Path, default=HERE / "sample_calls",
                   help="folder with CALL_ID/turn_N.wav for every call (16-bit mono, up to 30 s each)")
    a.add_argument("--clinic", type=Path, default=HERE / "clinic.json")
    a.add_argument("--calendar", type=Path, default=HERE / "calendar.json",
                   help="the calendar to start from; the updated one is written to --out")
    a.add_argument("--out", type=Path, default=HERE / "out")
    a.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays the tool calls saved in --replay instead of asking Evon (free)")
    a.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_calls", args.force)
        make_sample(args.calls, args.out)
    else:
        answer(args)


if __name__ == "__main__":
    run(main)
