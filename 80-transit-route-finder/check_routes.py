"""Check the route finder and the rider phrases for free.

    python dry_run.py check_routes.py

No sound, no network and no key. It checks three things:
1. Routes: a second, separate route finder reads the timetable files itself and plays the day minute by minute.
   Both must arrive at the same time, and every ride must be a real row in stop_times.txt.
2. Answers worked out by hand from the timetable: no route, same stop, holidays, night buses, the last departure.
3. Phrases: what riders say in Hindi, Kannada, Tamil and English (rider_phrases.txt), and answers to the bot's questions.
Run it again after you change the word lists in find_route.py. A failed check says what went wrong.
"""

import csv
import datetime as dt
import functools
import itertools
import json
import os
import random
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import find_route as bot  # noqa: E402

for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")

CITY_FILES = HERE / "sample_city"
LINES = bot.load_lines(HERE / "spoken_lines.json")
CITY = bot.City(bot.Feed(CITY_FILES), CITY_FILES / "city_names.json")
MONDAY = dt.date(2026, 12, 28)
passed = 0


def check(ok: bool, what: str) -> None:
    global passed
    if not ok:
        sys.exit(f"Error: a check failed: {what}")
    passed += 1


# ---------------------------------------------------------------------------
# 1. A second route finder, written another way. It shares no code with find_route.py.
# ---------------------------------------------------------------------------
def rows(name: str) -> list[dict]:
    with open(CITY_FILES / f"{name}.txt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def minutes(value: str) -> int:
    return int(value[:-6]) * 60 + int(value[-5:-3])


PLACES = {p["id"]: p["stops"] for p in json.loads((CITY_FILES / "city_names.json").read_text(encoding="utf-8"))["places"]}
TIMES: dict[str, list] = {}
for row in rows("stop_times"):
    TIMES.setdefault(row["trip_id"], []).append((row["stop_id"], minutes(row["arrival_time"]), minutes(row["departure_time"])))
GAPS: dict[str, list] = {}
for row in rows("frequencies"):
    GAPS.setdefault(row["trip_id"], []).append((minutes(row["start_time"]), minutes(row["end_time"]), int(row["headway_secs"]) // 60))
TRIPS = [(row["trip_id"], row["service_id"]) for row in rows("trips")]
CHANGE = {(row["from_stop_id"], row["to_stop_id"]): int(row["min_transfer_time"]) // 60 for row in rows("transfers")}
HOLIDAYS = {(row["service_id"], row["date"]): row["exception_type"] for row in rows("calendar_dates")}
CALENDAR = {row["service_id"]: row for row in rows("calendar")}


def runs_on(service: str, day: dt.date) -> bool:
    stamp = day.strftime("%Y%m%d")
    if (service, stamp) in HOLIDAYS:
        return HOLIDAYS[service, stamp] == "1"
    row = CALENDAR[service]
    return row[day.strftime("%A").lower()] == "1" and row["start_date"] <= stamp <= row["end_date"]


@functools.cache
def one_day(day: dt.date) -> tuple[list, dict, list]:
    """Every vehicle of a day: its stops, which ones leave in each minute, and the "every N minutes" ones."""
    vehicles, waits, leaving = [], [], {}
    for back in (0, 1):
        for trip, service in TRIPS:
            if not runs_on(service, day - dt.timedelta(days=back)):
                continue
            if trip in GAPS:
                first = TIMES[trip][0][2]
                waits += [([(s, a - first, d - first) for s, a, d in TIMES[trip]], b - 1440 * back, e - 1440 * back, gap)
                          for b, e, gap in GAPS[trip]]
            else:
                vehicles.append([(s, a - 1440 * back, d - 1440 * back) for s, a, d in TIMES[trip]])
    for n, calls in enumerate(vehicles):
        for k, (_, _, leaves) in enumerate(calls):
            leaving.setdefault(leaves, []).append((n, k))
    return vehicles, leaving, waits


def play_the_day(origin: str, goal: str, day: dt.date, start: int) -> int | None:
    """Minute by minute: who can stand at which stop, and who sits in which vehicle. Returns the arrival minute."""
    vehicles, leaving, waits = one_day(day)
    goals = set(PLACES[goal])
    here = {stop: start for stop in PLACES[origin]}  # stop -> first minute the rider can board there
    for stop in list(here):
        for (a, b), walk in CHANGE.items():
            if a == stop and b not in here:
                here[b] = start + walk
    coming: dict[int, set] = {}  # minute -> stops where the rider steps out
    aboard = [False] * len(vehicles)
    out: list[int] = [here[s] for s in here if s in goals]
    for now in range(start, 30 * 60):  # nothing in the sample runs after 02:05 the next night
        for stop in coming.pop(now, ()):  # step out, then change
            if stop in goals:
                out.append(now)
            for other in {stop} | {o for p in PLACES.values() if stop in p for o in p} | {b for a, b in CHANGE if a == stop}:
                ready = now + CHANGE.get((stop, other), 3)
                here[other] = min(here.get(other, 10**9), ready)
                if other in goals:
                    out.append(ready)
        if out and min(out) <= now:
            return min(out)
        for n, k in leaving.get(now, ()):
            if not aboard[n] and here.get(vehicles[n][k][0], 10**9) <= now:
                aboard[n] = True
                for later, arrives, _ in vehicles[n][k + 1:]:
                    coming.setdefault(arrives, set()).add(later)
        for calls, begin, end, gap in waits:  # no exact times: the rider may wait one full gap
            if not begin <= now <= end + calls[-1][2]:
                continue
            for k, (stop, _, leaves) in enumerate(calls):
                if max(here.get(stop, 10**9), begin + leaves) == now and now + gap <= end + leaves:
                    for later, arrives, _ in calls[k + 1:]:
                        coming.setdefault(now + gap + arrives - leaves, set()).add(later)
    return None


REAL_ROWS = {trip: {(s, a, d) for s, a, d in calls} for trip, calls in TIMES.items()}


def compare(origin: str, goal: str, day: dt.date, start: int) -> None:
    legs = bot.find_trip(CITY, origin, goal, day, start * 60)
    expected, what = play_the_day(origin, goal, day, start), f"{origin} to {goal}, {day} {start // 60:02d}:{start % 60:02d}"
    got = legs[-1]["arrive"] // 60 if legs else None
    check(got == expected, f"{what}: find_route.py arrives at minute {got}, the second finder at {expected}")
    if not legs:
        return
    check(legs[0]["leave"] >= start * 60, f"{what}: leaves before the rider asked")
    check(CITY.place_of[legs[0]["from"]] == origin and CITY.place_of[legs[-1]["to"]] == goal, f"{what}: wrong ends")
    check(all(a["arrive"] <= b["leave"] for a, b in zip(legs, legs[1:])), f"{what}: a leg starts before the last one ends")
    for leg in legs:
        if leg["kind"] == "ride" and not leg["every"]:
            for back in (0, 1440):
                calls = REAL_ROWS[leg["trip"]]
                left = any(s == leg["from"] and d == leg["leave"] // 60 + back for s, _, d in calls)
                came = any(s == leg["to"] and a == leg["arrive"] // 60 + back for s, a, _ in calls)
                if left and came:
                    break
            check(left and came, f"{what}: {leg['trip']} has no such row in stop_times.txt")


pick = random.Random(80)  # the same "random" questions every time
names = sorted(PLACES)
for _ in range(400):
    a, b = pick.sample(names, 2)
    compare(a, b, pick.choice([MONDAY, dt.date(2026, 12, 25), dt.date(2026, 12, 27), dt.date(2027, 1, 26), dt.date(2026, 12, 1)]),
            pick.choice([pick.randrange(0, 1440), pick.randrange(1230, 1440), pick.randrange(0, 60)]))
routes_checked = passed

# ---------------------------------------------------------------------------
# 2. Answers worked out by hand from the timetable files
# ---------------------------------------------------------------------------
def ask(origin: str, goal: str, at: str, kind: str = "now") -> dict:
    now = bot.a_moment(at)
    when = {"kind": kind, "day": now.date(), "seconds": bot.seconds_of(now), "named": False}
    return bot.look_up(CITY, origin, goal, when, now)


def ride_times(found: dict) -> list[str]:
    return [f"{leg['route']} {bot.clock(leg['leave'])}-{bot.clock(leg['arrive'])}" for leg in found.get("legs", []) if leg["kind"] == "ride"]


HAND = [
    # from, to, India time, next/first/last, the result, the rides
    ("hill_gate", "airport", "2026-12-28 08:00", "now", "trip", ["BLUE 08:00-08:22"]),  # leaves this very minute
    ("hill_gate", "airport", "2026-12-28 08:01", "now", "trip", ["BLUE 08:30-08:52"]),  # just missed it
    ("airport", "hill_gate", "2026-12-28 08:00", "now", "trip", ["BLUE 08:05-08:27"]),  # the other direction
    ("university_gate", "tech_park", "2026-12-28 07:45", "now", "trip", ["B12 08:20-08:37"]),
    ("university_gate", "tech_park", "2026-12-25 07:45", "now", "not_that_day", ["B12 07:00-07:17"]),  # holiday Friday, then Monday
    ("university_gate", "tech_park", "2027-01-26 07:45", "now", "not_that_day", ["B12 07:00-07:17"]),  # holiday Tuesday
    ("hill_gate", "old_fort", "2026-12-25 09:10", "now", "trip", ["B7 10:00-10:20"]),  # Sunday bus on a holiday
    ("hill_gate", "old_fort", "2026-12-28 09:10", "now", "not_that_day", ["B7 09:00-09:20"]),
    ("zoo", "stadium", "2026-12-28 09:00", "now", "no_route", []),
    ("zoo", "dam", "2026-12-28 18:01", "now", "no_more", ["B30 08:00-08:15"]),  # one minute after the last bus
    ("zoo", "dam", "2026-12-28 12:00", "last", "last", ["B30 18:00-18:15"]),
    ("zoo", "dam", "2026-12-28 18:30", "last", "last_gone", []),
    ("dam", "zoo", "2026-12-28 09:00", "now", "no_route", []),  # that bus only runs one way
    ("railway_station", "airport", "2026-12-28 23:30", "now", "trip", ["N1 00:20-00:55"]),  # written as 24:20 in the file
    ("railway_station", "airport", "2026-12-29 00:10", "now", "trip", ["N1 00:20-00:55"]),  # same bus, after midnight
    ("railway_station", "airport", "2026-12-29 00:10", "last", "last", ["N1 01:30-02:05"]),  # still last night's service
    ("hill_gate", "airport", "2026-12-28 12:00", "last", "last", ["BLUE 22:30-22:52"]),
    ("hill_gate", "airport", "2026-12-28 04:00", "first", "first", ["BLUE 05:30-05:52"]),
    ("hill_gate", "airport", "2026-12-28 09:00", "first", "first", ["BLUE 05:30-05:52"]),  # today's has gone: tomorrow's
    ("hill_gate", "airport", "2027-12-01 09:00", "now", "expired", []),
    ("hill_gate", "airport", "2026-11-30 09:00", "now", "not_started", []),
    ("hill_gate", "airport", "2027-11-30 23:00", "now", "no_more_at_all", []),  # the timetable's last night
]
for origin, goal, at, kind, result, rides in HAND:
    found = ask(origin, goal, at, kind)
    check((found["result"], ride_times(found)) == (result, rides),
          f"{origin} to {goal} at {at} ({kind}): expected {result} {rides}, got {found['result']} {ride_times(found)}")
check(ask("hill_gate", "airport", "2026-12-28 09:00", "first")["day"] == dt.date(2026, 12, 29), "a first trip that has gone moves to tomorrow")
for origin, goal, at, kind, *_ in HAND:  # every answer can be said in every language, with no bracket left over
    now = bot.a_moment(at)
    when = {"kind": kind, "day": now.date(), "seconds": bot.seconds_of(now), "named": False}
    for code in bot.LANGUAGES:
        line = bot.answer_words(CITY, LINES["languages"][code], code, origin, goal, when, bot.look_up(CITY, origin, goal, when, now), now)
        check(line and "{" not in line and not any(c.isdigit() for c in line), f"the {code} answer still has a bracket or a digit: {line}")


# ---------------------------------------------------------------------------
# 3. What riders say
# ---------------------------------------------------------------------------
NOW = dt.datetime(2026, 12, 28, 7, 0)


def expected_time(word: str) -> dict:
    day = NOW.date()
    if word.startswith("+"):
        return {"kind": "at", "day": day, "seconds": bot.seconds_of(NOW) + int(word[1:]) * 60}
    if word.startswith("tomorrow "):
        day, word = day + dt.timedelta(days=1), word.removeprefix("tomorrow ")
    if word.startswith("sunday "):
        day, word = dt.date(2027, 1, 3), word.removeprefix("sunday ")
    if word in ("now", "first", "last"):
        return {"kind": word, "day": day}
    hours, mins = map(int, word.split(":"))
    return {"kind": "at", "day": day, "seconds": hours * 3600 + mins * 60}


def talk_in(code: str, at: dt.datetime = NOW, city: bot.City = CITY) -> bot.Talk:
    return bot.Talk(city, LINES["languages"][code], code, at)


CODES = {"hi": "hi-IN", "kn": "kn-IN", "ta": "ta-IN", "en": "en-IN", "hinglish": "hi-IN"}
DELHI_FILES = HERE / "delhi_metro"
DELHI = bot.City(bot.Feed(DELHI_FILES), DELHI_FILES / "city_names.json")
phrases = [(city, p) for city, file in ((CITY, "rider_phrases.txt"), (DELHI, "delhi_phrases.txt"))
           for p in (HERE / file).read_text(encoding="utf-8").splitlines() if p and not p.startswith("#")]
understood = 0
for city, phrase in phrases:
    lang, text, origin, goal, when = phrase.split("|")
    talk = talk_in(CODES[lang], NOW, city)
    talk.reply(text, dict)  # no help from Evon: the fixed rules alone must never get it wrong
    clear = True
    for side, wanted in (("from", origin), ("to", goal)):
        got = talk.places[side]
        if wanted in ("?", "ambiguous"):
            check(got is None or not talk.sure, f"'{text}': took {got} as {side} without asking")
        else:
            check(got in (None, wanted) or not talk.sure, f"'{text}': took {got} as {side}, not {wanted}")
            clear &= got == wanted
    got = talk.when or {}
    if when == "ask":
        check("ask" in got or not talk.when, f"'{text}': took the time {got} without asking")
    else:
        right = all(got.get(k) == v for k, v in expected_time(when).items())
        check(right or "ask" in got or not got or not talk.sure, f"'{text}': took the time {got}, not {when}")
        clear &= right
    understood += clear and talk.sure


def conversation(code: str, at: str, *turns: tuple) -> bot.Talk:
    """Each turn is (what the rider says, the question or the outcome expected, Evon's note if any)."""
    talk = talk_in(code, bot.a_moment(at))
    for text, wanted, *noted in turns:
        said = talk.reply(text, lambda: noted[0] if noted else {})
        state = talk.outcome or talk.asked.get("kind", "")
        check(state == wanted, f"'{text}' ({code}): expected {wanted}, got {state}. The bot said: {said}")
    return talk


def ends_with(talk: bot.Talk, origin: str, goal: str, rides: list[str]) -> None:
    check((talk.places["from"], talk.places["to"]) == (origin, goal), f"expected {origin} to {goal}, got {talk.places}")
    check(ride_times(talk.found) == rides, f"{origin} to {goal}: expected {rides}, got {ride_times(talk.found)}")


AT8 = "2026-12-28 08:00"
# Two stops fit: ask, and accept the part that tells them apart. A no, or a riddle, is never a choice.
ends_with(conversation("hi-IN", AT8, ("गांधी से एयरपोर्ट", "choose"), ("नगर वाला", "trip")), "gandhi_nagar", "airport", ["BLUE 08:03-08:22"])
ends_with(conversation("kn-IN", AT8, ("ಗಾಂಧಿಯಿಂದ ಏರ್‌ಪೋರ್ಟ್‌ಗೆ", "choose"), ("ಗಾಂಧಿ ನಗರ", "trip")), "gandhi_nagar", "airport", ["BLUE 08:03-08:22"])
ends_with(conversation("ta-IN", AT8, ("காந்தியிலிருந்து ஏர்போர்ட்டுக்கு", "choose"), ("காந்தி நகர்", "trip")), "gandhi_nagar", "airport", ["BLUE 08:03-08:22"])
ends_with(conversation("en-IN", AT8, ("University to Airport", "choose"), ("University", "trip")), "university", "airport", ["BLUE 08:10-08:22"])
conversation("hi-IN", AT8, ("गांधी से एयरपोर्ट", "choose"), ("पता नहीं", "choose"), ("कोई भी", "choose"), ("कुछ भी", "sent to staff"))
conversation("en-IN", AT8, ("Gandhi to Airport", "choose"), ("not Gandhi Nagar", "choose"))
ends_with(conversation("en-IN", AT8, ("Hillgate to Airport", "trip", {"from": "Hillgate", "to": "Airport"})), "hill_gate", "airport", ["BLUE 08:00-08:22"])
conversation("ta-IN", AT8, ("நேரு ஸ்டேடியத்துக்கு ஹில் கேட்டிலிருந்து", "confirm", {"from": "ஹில் கேட்", "to": "நேரு ஸ்டேடியம்"}))
# A stop that is only close to a known name is offered, never taken.
talk = conversation("en-IN", AT8, ("Lakeyew to the airport", "did_you_mean", {"from": "Lakeyew", "to": "airport"}), ("yes", "trip"))
check(talk.places["from"] == "lake_view", "a misheard name is taken after a yes")
conversation("en-IN", AT8, ("Lakeyew to the airport", "did_you_mean", {"from": "Lakeyew", "to": "airport"}), ("no", "need"))
conversation("hi-IN", AT8, ("राजीव चौक से एयरपोर्ट", "need", {"from": "राजीव चौक", "to": "एयरपोर्ट"}))
conversation("en-IN", AT8, ("Nehru Stadium to Airport", "confirm", {"from": "Nehru Stadium", "to": "Airport"}))
# Evon and the fixed rules disagree, Evon invents words, or the rider says "not": read it back first.
conversation("en-IN", AT8, ("Lake View to Stadium", "confirm", {"from": "Stadium", "to": "Lake View"}), ("yes", "trip"))
conversation("en-IN", AT8, ("Lake View to Stadium", "trip", {"from": "Hill Gate", "to": "Zoo"}))  # words nobody said are ignored
conversation("hi-IN", AT8, ("मुझे स्टेडियम जाना है", "need", {"from": "", "to": "स्टेडियम"}), ("लेक व्यू से", "trip"))
conversation("en-IN", AT8, ("not from Lake View, Hill Gate to Airport", "confirm"), ("yes", "trip"))
conversation("en-IN", AT8, ("Lake View to Stadium", "confirm", {"from": "Stadium", "to": "Lake View"}), ("maybe", "confirm"), ("Hill Gate to Airport", "trip"))
# Times: morning or evening, a time that has gone, an arrival time, no time.
ends_with(conversation("en-IN", "2026-12-28 07:00", ("Hill Gate to Airport at 8", "period"), ("in the evening", "trip")), "hill_gate", "airport", ["BLUE 20:00-20:22"])
ends_with(conversation("hi-IN", "2026-12-28 07:00", ("हिल गेट से एयरपोर्ट 8 बजे", "period"), ("सुबह", "trip")), "hill_gate", "airport", ["BLUE 08:00-08:22"])
ends_with(conversation("ta-IN", "2026-12-28 07:00", ("ஹில் கேட்டிலிருந்து ஏர்போர்ட்டுக்கு 8 மணிக்கு", "period"), ("காலை", "trip")), "hill_gate", "airport", ["BLUE 08:00-08:22"])
ends_with(conversation("kn-IN", "2026-12-28 07:00", ("ಹಿಲ್ ಗೇಟ್‌ನಿಂದ ಏರ್‌ಪೋರ್ಟ್‌ಗೆ 8 ಗಂಟೆಗೆ", "period"), ("ಗೊತ್ತಿಲ್ಲ", "period"), ("ರಾತ್ರಿ", "trip")), "hill_gate", "airport", ["BLUE 20:00-20:22"])
talk = conversation("en-IN", "2026-12-28 10:00", ("Hill Gate to Airport at 8 am", "passed"), ("yes", "trip"))
check(talk.found["day"] == dt.date(2026, 12, 29), "a time that has gone moves to tomorrow only after a yes")
conversation("en-IN", "2026-12-28 10:00", ("Hill Gate to Airport at 8 am", "passed"), ("no", "time"), ("now", "trip"))
conversation("hi-IN", "2026-12-28 07:00", ("मुझे नौ बजे तक एयरपोर्ट पहुँचना है लेक व्यू से", "time"), ("सुबह आठ बजे", "trip"))
conversation("hi-IN", AT8, ("कल हिल गेट से एयरपोर्ट जाना है", "time"), ("सुबह नौ बजे", "trip"))
conversation("en-IN", AT8, ("Stadium to Stadium", "need"), ("Airport", "trip"))
conversation("hi-IN", AT8, ("आज मौसम कैसा है", ""), ("अरे", ""), ("हम्म", "sent to staff"))
conversation("en-IN", "2027-12-01 08:00", ("Hill Gate to Airport", "expired"))

# Every time of day, said and then read back, in every language.
for code in bot.LANGUAGES:
    for minute in range(1440):
        said = bot.time_words(minute * 60, code)
        heard = bot.read_when(bot.plain(said).split(), dt.datetime(2026, 12, 27, 5, 0), MONDAY)
        check(heard.get("seconds") == minute * 60, f"{said} was read as {heard}")

# Long numbers are hidden before Evon and before saving. Times and bus numbers stay.
for text in ("my number is 9876543210", "नंबर नौ आठ सात छह पाँच", "pin 4 5 1 2", "my pin is 4512", "ஒன்பது எட்டு ஏழு ஆறு", "ಒಂಬತ್ತು ಎಂಟು ಏಳು ಆರು", "98765 43210"):
    check("[number]" in bot.hide_numbers(text), f"'{text}' must be hidden")
for text in ("at 10 45 pm", "bus 335 se", "8:30 बजे", "सात बजकर दस मिनट", "எட்டு மணி இருபது நிமிடம்"):
    check(bot.hide_numbers(text) == text, f"'{text}' must stay as it is")


# ---------------------------------------------------------------------------
# 4. GTFS traps and broken files, on small changed copies of the timetable
# ---------------------------------------------------------------------------
def changed(folder: Path, **files: str) -> Path:
    """A copy of the sample city with some files replaced. An empty text removes the file."""
    new = Path(tempfile.mkdtemp(dir=folder))
    for file in CITY_FILES.glob("*.txt"):
        (new / file.name).write_bytes(file.read_bytes())
    for name, text in files.items():
        (new / f"{name}.txt").write_text(text, encoding="utf-8") if text else (new / f"{name}.txt").unlink()
    return new


def text_of(name: str) -> str:
    return (CITY_FILES / f"{name}.txt").read_text(encoding="utf-8")


def fails(source: Path, words: str) -> None:
    try:
        bot.City(bot.Feed(source), CITY_FILES / "city_names.json")
    except ValueError as err:
        check(words in str(err), f"expected an error with '{words}', got: {err}")
    else:
        check(False, f"no error for: {words}")


with tempfile.TemporaryDirectory() as temp:
    temp = Path(temp)
    fails(changed(temp, agency=text_of("agency").replace("Asia/Kolkata", "Asia/Dubai")), "time zone")
    fails(changed(temp, stop_times=""), "no stop_times.txt")
    fails(changed(temp, calendar="", calendar_dates=""), "no calendar.txt")
    fails(changed(temp, stop_times=text_of("stop_times").replace("05:30:00", "5.30", 1)), "5.30")
    fails(changed(temp, stop_times=text_of("stop_times").replace("05:33:00,05:33:00", "04:33:00,04:33:00", 1)), "back in time")
    fails(changed(temp, stops=text_of("stops") + "NEW,New Stop,0.0,0.0,0,\n",
                  stop_times=text_of("stop_times") + "B30_01,08:20:00,08:20:00,NEW,3\n"), "New Stop")
    # A stop with no time is never given a time, and a stop where nobody may get on is never offered.
    blank = bot.City(bot.Feed(changed(temp, stop_times=text_of("stop_times").replace("08:03:00,08:03:00", ",", 1))), CITY_FILES / "city_names.json")
    trip = bot.find_trip(blank, "gandhi_nagar", "airport", MONDAY, 8 * 3600)
    check(bool(blank.feed.warnings) and trip[0]["leave"] == 8 * 3600 + 33 * 60, "a blank time must not be guessed")
    no_entry = "\n".join(row + (",pickup_type" if n == 0 else ",1" if "08:03:00,GN" in row else ",0")
                         for n, row in enumerate(text_of("stop_times").splitlines()))
    shut = bot.City(bot.Feed(changed(temp, stop_times=no_entry)), CITY_FILES / "city_names.json")
    check(bot.find_trip(shut, "gandhi_nagar", "airport", MONDAY, 8 * 3600)[0]["leave"] == 8 * 3600 + 33 * 60, "pickup_type 1 means no boarding")
    # exact_times 1: the green line leaves at exact times, so a time is given.
    exact = bot.City(bot.Feed(changed(temp, frequencies=text_of("frequencies").replace(",0\n", ",1\n"))), CITY_FILES / "city_names.json")
    trip = bot.find_trip(exact, "lake_view", "stadium", MONDAY, 8 * 3600 + 60)
    check((trip[0]["leave"], trip[0]["every"]) == (8 * 3600 + 600, 0), "exact_times 1 gives an exact time")
    # A change that transfers.txt forbids is not offered, and a longer change time is respected.
    rule = text_of("transfers").replace("NC1,NC2,2,240", "NC1,NC2,3,").replace("NC2,NC1,2,240", "NC2,NC1,2,1800")
    slow = bot.City(bot.Feed(changed(temp, transfers=rule)), CITY_FILES / "city_names.json")
    check(bot.find_trip(slow, "hill_gate", "stadium", MONDAY, 8 * 3600) is None, "transfer_type 3 forbids the change")
    check(bot.find_trip(slow, "lake_view", "airport", MONDAY, 8 * 3600 + 120)[-1]["arrive"] == 9 * 3600 + 22 * 60, "a 30 minute change")
    # Only calendar_dates.txt, a hidden mark at the start of a file, and a zip with a folder inside.
    dates = "service_id,date,exception_type\nDAILY,20261228,1\n"
    only = bot.Feed(changed(temp, calendar="", calendar_dates="\ufeff" + dates, feed_info=""))
    check((only.first_day, only.last_day) == (MONDAY, MONDAY), "calendar_dates.txt alone gives the days")
    with zipfile.ZipFile(temp / "feed.zip", "w") as z:
        for file in CITY_FILES.glob("*.txt"):
            z.write(file, f"city/{file.name}")
    zipped = bot.City(bot.Feed(temp / "feed.zip"), CITY_FILES / "city_names.json")
    check(len(zipped.places) == len(CITY.places), "a zip reads like a folder")

    # The commands, run as a reader runs them.
    def command(*args: str, zone: str = "", script: str = "find_route.py") -> subprocess.CompletedProcess:
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", **({"TZ": zone} if zone else {})}
        return subprocess.run([sys.executable, str(HERE / script), *args], capture_output=True, text=True, encoding="utf-8", env=env, cwd=temp)

    small = temp / "small"
    done = command("extract", str(temp / "feed.zip"), "--routes", "BLUE", "--out", str(small))
    check(done.returncode == 0 and "BLUE" in (small / "trips.txt").read_text(encoding="utf-8"), f"extract: {done.stderr}")
    check(len((small / "trips.txt").read_text(encoding="utf-8").splitlines()) == 71, "extract keeps every trip of the line")
    feed = bot.Feed(small)
    check(len(feed.stops) == 7 and set(feed.routes) == {"BLUE"}, "extract keeps only the line's own stops")
    for args, words in ((("extract", str(temp / "feed.zip"), "--routes", "RED", "--out", str(temp / "x")), "BLUE (Hill Gate - Airport)"),
                        (("extract", str(temp / "feed.zip"), "--routes", "BLUE", "--out", str(small)), "already has files"),
                        (("route", "Gandhi", "Airport", "--timetable", str(CITY_FILES)), "Gandhi Nagar, Gandhi Bazaar"), (("route", "Pune", "Saket"), "No stop called"),
                        (("route", "Saket", "AIIMS", "--at", "8 am"), "not a time like"),
                        (("check", "--timetable", str(temp / "nothing")), "No timetable at"),
                        (("check", "--timetable", str(CITY_FILES / "city_names.json")), "not a zip file"),
                        (("check", "--names", str(small / "city_names.json"), "--timetable", str(small)), "timetable_date")):
        done = command(*args)
        check(done.returncode == 1 and words in done.stderr and "Traceback" not in done.stderr, f"{args}: {done.stderr or done.stdout}")

# ---------------------------------------------------------------------------
# 5. The Delhi extract: rough times, and trains the operator really runs
# ---------------------------------------------------------------------------
# The last departures DMRC's own journey planner gave for Monday 28 December 2026 (read on 25 December 2026).
# The bot must send riders to the platform before these, although the unofficial timetable is a few minutes late.
DMRC_LAST = [("samaypur_badli", "millennium_city_centre", "23:00"), ("millennium_city_centre", "samaypur_badli", "23:00"),
             ("rajiv_chowk", "millennium_city_centre", "23:33"), ("rajiv_chowk", "samaypur_badli", "23:49"),
             ("hauz_khas", "samaypur_badli", "23:30"), ("kashmere_gate", "millennium_city_centre", "23:24"),
             ("new_delhi", "igi_airport", "23:40"), ("igi_airport", "new_delhi", "23:21")]
for origin, goal, real in DMRC_LAST:
    start, _ = bot.last_trip(DELHI, origin, goal, MONDAY)
    check(start // 60 <= minutes(real + ":00"), f"{origin} to {goal}: the bot says be there by {bot.clock(start)}, but the last train goes at {real}")

DELHI_ROWS = {name: list(csv.DictReader(open(DELHI_FILES / f"{name}.txt", encoding="utf-8", newline="")))
              for name in ("stop_times", "frequencies", "trips")}


def in_seconds(value: str) -> int:
    hour, minute, second = map(int, value.split(":"))
    return hour * 3600 + minute * 60 + second


def trains(service: str) -> list[list]:
    """Every train of a day as the timetable means it: one every few minutes from the start of each window."""
    calls: dict[str, list] = {}
    for row in DELHI_ROWS["stop_times"]:
        calls.setdefault(row["trip_id"], []).append((row["stop_id"].split(":")[0], in_seconds(row["departure_time"])))
    gaps: dict[str, list] = {}
    for row in DELHI_ROWS["frequencies"]:
        gaps.setdefault(row["trip_id"], []).append(range(in_seconds(row["start_time"]), in_seconds(row["end_time"]), int(row["headway_secs"])))
    out = []
    for trip in (t["trip_id"] for t in DELHI_ROWS["trips"] if t["service_id"] == service):
        first = calls[trip][0][1]
        starts = [at for window in gaps[trip] for at in window] if trip in gaps else [first]
        out += [[(stop, at + time - first) for stop, time in calls[trip]] for at in starts]
    return out


def really_there(day_trains: list, origin: str, goal: str, start: int) -> int:
    """The arrival if the rider takes the first train that comes, changing at New Delhi in ten minutes if needed."""
    def ride(a: str, b: str, at: int) -> int:
        return min((t[b] for t in day_trains if a in t and b in t and at <= t[a] < t[b]), default=10**9)
    direct = ride(origin, goal, start)
    return min(direct, ride("new_delhi", goal, ride(origin, "new_delhi", start) + 600)) if direct == 10**9 else direct


TRAINS = [dict(train) for train in trains("MF")]
for _ in range(60):
    a, b = pick.sample(sorted(DELHI.places), 2)
    start = pick.randrange(6 * 3600, 22 * 3600)
    legs, real = bot.find_trip(DELHI, a, b, MONDAY, start, (0,)), really_there(TRAINS, a, b, start)
    if legs:
        check(real <= legs[-1]["arrive"] <= real + 35 * 60, f"{a} to {b} at {bot.clock(start)}: promised {bot.clock(legs[-1]['arrive'])}, trains get there at {bot.clock(real)}")
    else:
        check(start > 21.5 * 3600, f"{a} to {b} at {bot.clock(start)}: no trip found")
for (origin, goal, at, kind), result, words in (
        (("rajiv_chowk", "saket", "2026-12-28 23:35", "now"), "too_close", "may have gone"),
        (("rajiv_chowk", "saket", "2026-12-28 23:35", "last"), "too_close", "may have gone"),
        (("rajiv_chowk", "saket", "2026-12-28 21:00", "last"), "last", "Be at Rajiv Chowk by eleven twenty five at night."),
        (("hauz_khas", "igi_airport", "2026-12-28 08:00", "now"), "trip", "Get off at New Delhi."),
        (("saket", "hauz_khas", "2026-12-27 12:00", "now"), "trip", "about every four minutes"),
        (("saket", "hauz_khas", "2027-12-08 12:00", "now"), "expired", "Please ask Delhi Metro.")):
    now = bot.a_moment(at)
    when = {"kind": kind, "day": now.date(), "seconds": bot.seconds_of(now), "named": False}
    found = bot.look_up(DELHI, origin, goal, when, now)
    line = bot.answer_words(DELHI, LINES["languages"]["en-IN"], "en-IN", origin, goal, when, found, now)
    check(found["result"] == result and words in line, f"Delhi, {origin} to {goal} at {at}: {found['result']}: {line}")
    check(result in ("too_close", "expired") or ("unofficial" in line and "about" in line), f"must say unofficial and about: {line}")
for code, text, wanted in (("en-IN", "Badli to Saket", {"samaypur_badli", "haiderpur_badli_mor"}), ("hi-IN", "साकेत से द्वारका", {"dwarka_sector_21", "yashobhoomi_dwarka_sector_25"}),
                           ("hi-IN", "साकेत से एयरपोर्ट", {"igi_airport"})):
    talk = bot.Talk(DELHI, LINES["languages"][code], code, bot.a_moment("2026-12-28 09:00"))
    talk.reply(text, dict)
    check(not talk.outcome and set(talk.asked.get("options", [talk.asked.get("place")])) == wanted, f"'{text}': must ask, got {talk.asked}")

# What Prisma wrote in a real run. Both stops need a question, and the rider says each of them only once.
for code, turns, wanted in (
        ("hi-IN", ("हौस खास से airport कैसे जाऊँ?", "हाँ जी"), ("hauz_khas", "igi_airport")),
        ("en-IN", ("from Badli to the airport at 9 am", "Samaypur Badli", "yes"), ("samaypur_badli", "igi_airport")),
        ("en-IN", ("from Badli to Dwarka at 9 am", "Samaypur Badli", "Dwarka Sector 21"), ("samaypur_badli", "dwarka_sector_21")),
        ("hi-IN", ("मुझे बादली से HUDA सिटी सेंटर जाना है 9 बजे।", "समयपुर बादली", "सुबह"), ("samaypur_badli", "millennium_city_centre")),
        ("kn-IN", ("ರಾಜೀವ್ ಚೌಕ್ನಿಂದ ಕುತುಬ್ ಮಿನಾರ್ಗೆ ಕೊನೆಯ ಮೆಟ್ರೋ ಎಷ್ಟು ಗಂಟೆಗೆ?",), ("rajiv_chowk", "qutab_minar")),
        ("ta-IN", ("உத்யோக் பவனிலிருந்து சாந்தினி சவுக்ககுக்கு எப்படி போகணும்.", "ஆமாம்"), ("udyog_bhawan", "chandni_chowk"))):
    talk = bot.Talk(DELHI, LINES["languages"][code], code, bot.a_moment("2026-12-28 08:02"))
    evon = {"from": "உத்யோக் பவன்", "to": "சாந்தினி சவுக்ககு"} if code == "ta-IN" else {}
    said = [talk.reply(turn, lambda: evon) for turn in turns]
    check(talk.outcome in ("trip", "last") and tuple(talk.places.values()) == wanted, f"{turns}: {talk.outcome or 'not finished'}: {said}")

# ---------------------------------------------------------------------------
# 6. Nothing a rider said is forgotten, whatever the bot asks back
# ---------------------------------------------------------------------------
# side -> (what the rider says, the full name when asked, the right stop). "" = the rider leaves it out at first.
MEMORY = {
    "en-IN": {
        "from": [("from Saket", "Saket", "saket"), ("from Badli", "Samaypur Badli", "samaypur_badli"), ("", "Saket", "saket")],
        "to": [("to Hauz Khas", "Hauz Khas", "hauz_khas"), ("to Dwarka", "Dwarka Sector 21", "dwarka_sector_21"),
               ("to the airport", "Airport Terminal 3", "igi_airport"), ("", "Hauz Khas", "hauz_khas")],
        "when": [("", 0, "now"), ("at 9 am", 0, 9), ("at 9", 0, 21), ("tomorrow at 9 am", 1, 9), ("tomorrow at 9", 1, 21), ("last metro", 0, "last"),
                 ("tomorrow first metro", 1, "first")],
        "yes": "yes", "night": "at night",
        "change": {"from": ("not from there, from Green Park", "green_park"), "to": ("no, to AIIMS", "aiims"), "when": ("no, at 11 am", 11)}},
    "hi-IN": {
        "from": [("साकेत से", "साकेत", "saket"), ("बादली से", "समयपुर बादली", "samaypur_badli"), ("", "साकेत", "saket")],
        "to": [("हौज़ ख़ास तक", "हौज़ ख़ास", "hauz_khas"), ("द्वारका तक", "द्वारका सेक्टर 21", "dwarka_sector_21"),
               ("एयरपोर्ट तक", "एयरपोर्ट टर्मिनल 3", "igi_airport"), ("", "हौज़ ख़ास", "hauz_khas")],
        "when": [("", 0, "now"), ("सुबह 9 बजे", 0, 9), ("9 बजे", 0, 21), ("कल सुबह 9 बजे", 1, 9), ("कल 9 बजे", 1, 21), ("आखिरी मेट्रो", 0, "last"),
                 ("कल पहली मेट्रो", 1, "first")],
        "yes": "हाँ", "night": "रात",
        "change": {"from": ("नहीं, ग्रीन पार्क से", "green_park"), "to": ("नहीं, एम्स तक", "aiims"), "when": ("नहीं, सुबह 11 बजे", 11)}},
    "kn-IN": {
        "from": [("ಸಾಕೇತ್‌ನಿಂದ", "ಸಾಕೇತ್", "saket"), ("ಬಾದ್ಲಿಯಿಂದ", "ಸಮಯ್‌ಪುರ್ ಬಾದ್ಲಿ", "samaypur_badli"), ("", "ಸಾಕೇತ್", "saket")],
        "to": [("ಹೌಜ್ ಖಾಸ್‌ಗೆ", "ಹೌಜ್ ಖಾಸ್", "hauz_khas"), ("ದ್ವಾರಕಾಗೆ", "ದ್ವಾರಕಾ ಸೆಕ್ಟರ್ 21", "dwarka_sector_21"),
               ("ಏರ್‌ಪೋರ್ಟ್‌ಗೆ", "ಏರ್‌ಪೋರ್ಟ್ ಟರ್ಮಿನಲ್ 3", "igi_airport"), ("", "ಹೌಜ್ ಖಾಸ್", "hauz_khas")],
        "when": [("", 0, "now"), ("ಬೆಳಿಗ್ಗೆ 9 ಗಂಟೆಗೆ", 0, 9), ("9 ಗಂಟೆಗೆ", 0, 21), ("ಕೊನೆಯ ಮೆಟ್ರೋ", 0, "last")],
        "yes": "ಹೌದು", "night": "ರಾತ್ರಿ", "change": {"from": ("ಇಲ್ಲ, ಗ್ರೀನ್ ಪಾರ್ಕ್‌ನಿಂದ", "green_park"), "to": ("ಇಲ್ಲ, ಏಮ್ಸ್‌ಗೆ", "aiims"), "when": ("ಇಲ್ಲ, ಬೆಳಿಗ್ಗೆ 11 ಗಂಟೆಗೆ", 11)}},
    "ta-IN": {
        "from": [("சாகேத்திலிருந்து", "சாகேத்", "saket"), ("பாத்லியிலிருந்து", "சமய்பூர் பாத்லி", "samaypur_badli"), ("", "சாகேத்", "saket")],
        "to": [("ஹௌஸ் காஸுக்கு", "ஹௌஸ் காஸ்", "hauz_khas"), ("துவாரகாவுக்கு", "துவாரகா செக்டர் 21", "dwarka_sector_21"),
               ("ஏர்போர்ட்டுக்கு", "ஏர்போர்ட் டெர்மினல் 3", "igi_airport"), ("", "ஹௌஸ் காஸ்", "hauz_khas")],
        "when": [("", 0, "now"), ("காலை 9 மணிக்கு", 0, 9), ("9 மணிக்கு", 0, 21), ("கடைசி மெட்ரோ", 0, "last")],
        "yes": "ஆமாம்", "night": "இரவு", "change": {"from": ("இல்லை, க்ரீன் பார்க்கிலிருந்து", "green_park"), "to": ("இல்லை, எய்ம்ஸுக்கு", "aiims"), "when": ("இல்லை, காலை 11 மணிக்கு", 11)}},
}


def expected_when(day: int, clock) -> dict:
    when = {"kind": clock if isinstance(clock, str) else "at", "day": MONDAY + dt.timedelta(days=day)}
    return when if isinstance(clock, str) else {**when, "seconds": clock * 3600}


def play(code: str, parts: list[str], full: dict, places: dict, when: dict, change: str = "") -> tuple:
    """A rider who says everything once, then only answers what is asked. change: a part to change at the first question."""
    words, asked = MEMORY[code], []
    talk = bot.Talk(DELHI, LINES["languages"][code], code, bot.a_moment("2026-12-28 08:02"))
    line = talk.reply(" ".join(p for p in parts if p), dict)
    places, when, trail = dict(places), dict(when), [line]
    for _ in range(9):
        if talk.outcome:
            break
        q, kind = talk.asked, talk.asked["kind"]
        side = q.get("side", "when" if kind in ("time", "period", "passed") else kind)
        if change:
            answer, new = words["change"][change]
            if change == "when":
                when.update(kind="at", seconds=new * 3600)
            else:
                places[change] = new
            full, change = {**full, change: answer}, ""
        else:
            asked.append((kind, side))
            answer = full[side] if side in full else words["night"] if kind == "period" else words["yes"]
            if kind == "did_you_mean" and places[side] == q["place"]:
                answer = words["yes"]
        trail += [answer, line := talk.reply(answer, dict)]
    kept = tuple(talk.places.values()) == (places["from"], places["to"]) and all((talk.when or {}).get(k) == v for k, v in when.items())
    return bool(talk.outcome) and talk.outcome != "sent to staff", kept, len(asked) == len(set(asked)), trail


remembered = 0
for code, words in MEMORY.items():
    for start, goal, time_said in itertools.product(words["from"], words["to"], words["when"]):
        truth, full = {"from": start[2], "to": goal[2]}, {"from": start[1], "to": goal[1]}
        for order in itertools.permutations((start[0], goal[0], time_said[0])):
            if not (start[0] or goal[0]):
                continue  # nothing about a trip was said yet
            for change in ["", *(c for c in words["change"] if order == (start[0], goal[0], time_said[0]))]:
                done, kept, once, trail = play(code, order, full, truth, expected_when(*time_said[1:]), change)
                if change and len(trail) == 2:
                    continue
                remembered += 1
                check(done and kept and once, f"{code} change={change or '-'}: finished={done} kept={kept} asked once={once}: {trail}")

# ---------------------------------------------------------------------------
# 7. Days and times: 60 conversations, then the hours when no train can be promised
# ---------------------------------------------------------------------------
def answer_from(answers: dict, asked: dict) -> str:
    key = {"need": asked.get("side"), "choose": asked.get("side"), "time": "when", "period": "period", "day": "day"}.get(asked.get("kind"), "yes")
    return answers.get(key, "")


talks = json.loads((HERE / "delhi_talks.json").read_text(encoding="utf-8"))["talks"]
for item in talks:
    code, want = CODES[item["language"]], item["expect"]
    talk = bot.Talk(DELHI, LINES["languages"][code], code, bot.a_moment(item["now"]))
    trail = [item["first"], talk.reply(bot.hide_numbers(item["first"]), dict)]
    while not talk.outcome and len(trail) < 14 and (answer := answer_from(item["answers"], talk.asked)):
        trail += [answer, talk.reply(bot.hide_numbers(answer), dict)]
    when = talk.when or {}
    check(bool(talk.outcome) and talk.places == {"from": want["from"], "to": want["to"]} and when["kind"] == want["kind"]
          and str(when["day"]) == want["day"] and ("time" not in want or bot.clock(when["seconds"]) == want["time"]), f"{item['id']}: {when}: {trail}")


def say(code: str, now: str, *turns: str) -> tuple:
    talk = bot.Talk(DELHI, LINES["languages"][code], code, bot.a_moment(now))
    line = ""
    for turn in turns:
        check(not talk.outcome, f"ended too early, before {turn!r}: {line}")
        line = talk.reply(bot.hide_numbers(turn), dict)
    return talk, line


EARLY, DAY_TIME = "2026-12-29 00:50", "2026-12-28 08:02"
for code, now, turns, outcome, words in (
        # No train at that time, and no first train is ever promised
        ("en-IN", EARLY, ("Rajiv Chowk to Saket",), "not_running", "My timetable shows no train at that time."),
        ("en-IN", "2026-12-28 20:00", ("Saket to AIIMS at 12 tonight",), "not_running", "reliable first-train time"),
        ("en-IN", "2026-12-28 23:58", ("Rajiv Chowk to Saket",), "not_running", "Please ask Delhi Metro."),
        ("en-IN", "2026-12-29 00:03", ("Qutab Minar to MG Road",), "too_close", "may have gone"),
        ("en-IN", "2026-12-29 00:03", ("last metro from Qutab Minar to MG Road",), "too_close", "may have gone"),
        ("en-IN", "2026-12-29 04:50", ("New Delhi to Terminal 3",), "first_unsure", "I don't have a reliable first-train time."),
        ("en-IN", "2026-12-29 04:50", ("Terminal 3 to Saket",), "not_running", "Please ask Delhi Metro."),
        ("en-IN", DAY_TIME, ("first metro from Saket to AIIMS",), "first_unsure", "I don't have a reliable first-train time."),
        ("hi-IN", EARLY, ("राजीव चौक से साकेत",), "not_running", "दिल्ली मेट्रो से पूछिए"),
        ("kn-IN", EARLY, ("ರಾಜೀವ್ ಚೌಕ್‌ನಿಂದ ಸಾಕೇತ್‌ಗೆ",), "not_running", "ದೆಹಲಿ ಮೆಟ್ರೋವನ್ನು ಕೇಳಿ"),
        ("ta-IN", EARLY, ("ராஜீவ் சௌக்கிலிருந்து சாகேத்துக்கு",), "not_running", "டெல்லி மெட்ரோவிடம் கேளுங்கள்"),
        # The day is kept when the time is asked for, and is always spoken
        ("en-IN", DAY_TIME, ("I want to reach AIIMS from Saket by 9 pm tomorrow", "8 pm"), "trip", "Leaving tomorrow:"),
        ("en-IN", DAY_TIME, ("I want to reach AIIMS from Saket by 9 pm on Sunday", "8 pm"), "trip", "Leaving on Sunday:"),
        ("hi-IN", DAY_TIME, ("मुझे कल रात 9 बजे तक साकेत से एम्स पहुँचना है", "रात 8 बजे"), "trip", "कल:"),
        ("en-IN", DAY_TIME, ("How do I get from Saket to AIIMS tomorrow at 9 pm",), "trip", "Leaving tomorrow:"),
        ("en-IN", DAY_TIME, ("Saket to AIIMS day after tomorrow at 9 pm",), "trip", "Leaving on Wednesday:"),
        ("en-IN", DAY_TIME, ("Saket to AIIMS tomorrow", "9 pm"), "trip", "Leaving tomorrow:"),
        ("hi-IN", DAY_TIME, ("मंगल को सुबह दस बजे साकेत से एम्स",), "trip", "कल:"),
        ("en-IN", DAY_TIME, ("Saket to AIIMS next day at 9 pm", "tomorrow"), "trip", "Leaving tomorrow:"),
        ("en-IN", DAY_TIME, ("no, tomorrow at 9 pm from Saket to AIIMS", "on Wednesday", "yes, on Wednesday"), "trip", "nine fifteen"),
        # "The first one" picks a stop, and a "no" to the trip keeps the time
        ("en-IN", DAY_TIME, ("last metro from Badli to Saket", "the first one"), "last", "Be at Samaypur Badli"),
        ("en-IN", DAY_TIME, ("last metro from Badli to Saket", "second one please"), "last", "Be at Haiderpur Badli Mor"),
        ("hi-IN", DAY_TIME, ("बादली से साकेत आखिरी मेट्रो", "पहला वाला"), "last", "समयपुर बादली"),
        ("hi-IN", DAY_TIME, ("बादली से साकेत आखिरी मेट्रो", "दूसरी वाली"), "last", "हैदरपुर बादली मोड़"),
        ("ta-IN", DAY_TIME, ("பாத்லியிலிருந்து சாகேத்துக்கு கடைசி மெட்ரோ", "முதல்"), "last", "சமய்பூர் பாத்லி"),
        ("kn-IN", DAY_TIME, ("ಬಾದ್ಲಿಯಿಂದ ಸಾಕೇತ್‌ಗೆ ಕೊನೆಯ ಮೆಟ್ರೋ", "ಮೊದಲನೆಯದು"), "last", "ಸಮಯ್‌ಪುರ್ ಬಾದ್ಲಿ"),
        ("en-IN", DAY_TIME, ("last metro, not Badli, from Saket to AIIMS", "no", "from Saket", "to Green Park", "yes"), "last", "the last trip today"),
        # A place the timetable doesn't have
        ("en-IN", DAY_TIME, ("Rajiv Chowk to Terminal 1",), "not_here", "Airport Terminal one isn't in my timetable."),
        ("hi-IN", DAY_TIME, ("साकेत से टर्मिनल 1 जाना है",), "not_here", "एयरपोर्ट टर्मिनल एक"),
        ("en-IN", DAY_TIME, ("Saket to AIIMS at 2130",), "trip", "nine fifty at night"),
        ("en-IN", DAY_TIME, ("Saket to AIIMS at noon",), "trip", "twelve fifteen in the afternoon")):
    talk, line = say(code, now, *turns)
    check(talk.outcome == outcome and words in line, f"{turns} at {now}: {talk.outcome}: {line}")
# A word about time that isn't understood: ask, and never answer for now
for code, text in (("en-IN", "Saket to AIIMS tomorrow at midnight"), ("en-IN", "Saket to AIIMS next day"), ("en-IN", "Saket to AIIMS this weekend"),
                   ("en-IN", "Saket to AIIMS sundey"), ("en-IN", "Saket to AIIMS raviwar"), ("ta-IN", "சாகேத்திலிருந்து எய்ம்ஸுக்கு ஞாயிறன்று"),
                   ("hi-IN", "साकेत से एम्स अगले हफ्ते"), ("hi-IN", "साकेत से एम्स 31 तारीख को रात 9 बजे"), ("en-IN", "Saket to AIIMS 2130")):
    talk, line = say(code, DAY_TIME, text)
    check(talk.asked.get("kind") in ("time", "day"), f"{text!r} must lead to a question about the time: {line}")
# Across a whole night, a ride is only promised if a train of that hour takes the rider there soon
for origin, goal in (("rajiv_chowk", "saket"), ("saket", "igi_airport"), ("igi_airport", "saket"), ("qutab_minar", "mg_road"), ("new_delhi", "igi_airport")):
    for minute in range(22 * 60, 31 * 60, 7):
        now = dt.datetime(2026, 12, 28) + dt.timedelta(minutes=minute)
        when = {"kind": "now", "day": now.date(), "seconds": bot.seconds_of(now)}
        found = bot.look_up(DELHI, origin, goal, when, now)
        late = found["legs"][-1]["arrive"] - when["seconds"] if found["result"] == "trip" else 0
        check(found["result"] in ("trip", "too_close", "not_running", "first_unsure") and late < 150 * 60, f"{origin} to {goal} at {now}: {found['result']}, {late // 60} minutes")
with tempfile.TemporaryDirectory() as folder:  # a missing file must not turn "every four minutes" into one train a day
    broken = Path(folder)
    for file in DELHI_FILES.iterdir():
        if file.name != "frequencies.txt":
            (broken / file.name).write_bytes(file.read_bytes())
    try:
        bot.City(bot.Feed(broken), broken / "city_names.json")
        check(False, "a missing frequencies.txt must stop the program")
    except ValueError as err:
        check("frequencies.txt is missing" in str(err), f"unclear error: {err}")

def locked() -> None:
    raise PermissionError(13, "Permission denied", "asha_hindi.wav")


real_main, bot.main = bot.main, locked
try:
    bot.name_locked_file()
    check(False, "a locked file must stop the program")
except ValueError as err:
    check("asha_hindi.wav" in str(err) and "another program" in str(err), f"unclear error: {err}")
bot.main = real_main

# India time, whatever the computer's own time zone is.
utc = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
check(abs((bot.india_now() - utc) - dt.timedelta(hours=5, minutes=30)) < dt.timedelta(seconds=5), "the clock is India's")

print(f"All {passed} checks passed. Two route finders agree on 400 questions. "
      f"The fixed rules alone understood {understood} of {len(phrases)} rider phrases and guessed none. "
      f"In {remembered} conversations with questions, nothing the rider said was forgotten.")
