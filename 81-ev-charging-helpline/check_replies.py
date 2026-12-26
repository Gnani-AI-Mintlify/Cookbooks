"""Check the bot's replies for free: which charger it picks, how it words old news, and what it does in an emergency.

    python dry_run.py check_replies.py

No sound, no network and no key: each check types what a caller says into the program's own rules, together
with what Evon could note, right or wrong. Run it again after you change phone_lines.json, places.json,
vehicles.json or the word lists in answer_ev_calls.py. A failed check says what was said and what the bot answered.
"""

import copy
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import answer_ev_calls as bot  # noqa: E402

for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")

NOW = dt.datetime(2026, 12, 25, 18, 30, tzinfo=bot.INDIA)  # a pretend time, so these checks give the same answer at any hour
LINES = bot.load_lines(HERE / "phone_lines.json")
LISTS = bot.load_lists(HERE / "places.json", HERE / "vehicles.json")
WANTS = bot.TOOL["function"]["parameters"]["properties"]["caller_wants"]["enum"]
passed = 0


def check(ok, what: str) -> None:
    global passed
    if not ok:
        sys.exit(f"Error: a check failed: {what}")
    passed += 1


def start(code: str = "en-IN", place: str = "", plugs: str = "", stations=None, now: dt.datetime = NOW) -> bot.Call:
    call = bot.Call(stations or bot.get_stations, LISTS, LINES["languages"][code], code, lambda: now)
    if place:
        call.set_place([place])
        if plugs:
            call.plugs = plugs.split()
            call.search()
    return call


def say(call: bot.Call, text: str, wants: str = "other", **noted) -> str:
    return call.reply(text, {"caller_wants": wants, **noted})


def station(name: str, km: float, *chargers: dict, hours: str = "24 hours") -> dict:
    """A made-up station `km` north of the bus stand."""
    here = LISTS.places["bus_stand"]
    return {"id": name, "lat": here["lat"] + km / 111.195, "lon": here["lon"], "open": hours,
            "name": dict.fromkeys(bot.CODES, name), "address": dict.fromkeys(bot.CODES, f"{name} road"), "chargers": list(chargers)}


def charger(status: str = "free", age: float = 1, wait: float | None = None, plug: str = "ccs2", kw: float = 50, price: int | None = 1850) -> dict:
    return {"plug": plug, "kw": kw, "status": status, "price_paise_per_unit": price, "updated_at": NOW - dt.timedelta(minutes=age),
            "free_at": None if wait is None else NOW + dt.timedelta(minutes=wait)}


def picks(*stations: dict, plugs: str = "ccs2", now: dt.datetime = NOW) -> list[str]:
    return [o["station"]["id"] for o in bot.find_chargers(list(stations), LISTS.places["bus_stand"], plugs.split(), now)]


# 1. What the rules find in ordinary sentences.
def same(want: str) -> str:
    """The same label with its names in ABC order: 'place=b,a' and 'place=a,b' mean the same."""
    return " ".join(f"{k}{eq}{','.join(sorted(v.split(',')))}" for k, eq, v in (part.partition("=") for part in want.split()))


def label(text: str) -> str:
    found = bot.understand(text, LISTS)
    if "act" in found:
        return found["act"]
    parts = [f"{k}={','.join(sorted(found[k]))}" for k in ("place", "plug", "vehicle") if found.get(k)]
    parts += [f"class={found['class']}"] if found.get("class") else []
    return " ".join(parts) or ("dont_know" if found.get("dont_know") else "nothing")


def fits(text: str, want: str) -> bool:
    """'emergency' and 'ordinary' only ask whether the danger rules noticed. Other labels must match in full."""
    noticed = label(text) in ("danger", "ask_danger")
    return noticed if want == "emergency" else not noticed if want == "ordinary" else label(text) == same(want)


for group, phrases in bot.load_json(HERE / "test_phrases.json").items():
    if group != "_note":
        wrong = [f"'{text}' should give {want}, not {label(text)}" for text, want in phrases.items() if not fits(text, want)]
        print(f"  {group:<15} {len(phrases) - len(wrong)} of {len(phrases)} phrases")
        check(not wrong, "; ".join(wrong))
        passed += len(phrases) - 1

# 2. Which charger.
check(picks(station("far", 5, charger()), station("near", 1, charger())) == ["near", "far"], "the nearest free charger comes first")
check(picks(station("wrong", 1, charger(plug="type2")), station("right", 5, charger())) == ["right"], "a plug that doesn't fit is never offered")
check(picks(station("broken", 1, charger("broken")), station("ok", 5, charger())) == ["ok"], "a broken charger is never offered")
check(picks(station("busy", 1, charger("busy", wait=20)), station("free", 5, charger())) == ["free", "busy"], "free comes before busy")
check(picks(station("old", 1, charger(age=60)), station("fresh", 5, charger())) == ["fresh", "old"], "a fresh status comes before an old one")
check(picks(station("silent", 1, charger(age=500)), station("busy", 5, charger("busy", wait=20))) == ["busy", "silent"], "a status nobody confirmed comes last")
check(picks(station("beyond", bot.MAX_KM + 1, charger())) == [], "too far is not offered")
check(picks(station("shut", 1, charger(), hours="07:00-18:00")) == [], "a closed station is not offered")
check(picks(station("closing", 1, charger(), hours="07:00-19:00")) == [], "a station that closes in 30 minutes is not offered")
check(picks(station("queue", 1, charger("busy", wait=60), hours="07:00-19:30")) == [], "the wait must end before closing time")
check(picks(station("night", 1, charger(), hours="18:00-02:00")) == ["night"], "hours may run past midnight")
for hour, left in ((1, 60), (3, 0), (17, 0), (18, 480)):
    check(bot.minutes_left("18:00-02:00", NOW.replace(hour=hour, minute=0)) == left, f"minutes left at {hour}:00")

# 3. Old news and guesses are never spoken as "free now".
for code in bot.CODES:
    words = LINES["languages"][code]
    for one, state, must in ((charger(), "free", ""), (charger(age=40), "old_free", bot.OLD), (charger("busy", wait=18), "busy", bot.ESTIMATE),
                             (charger("busy"), "busy_no_estimate", ""), (charger("busy", wait=-3), "busy_no_estimate", ""),
                             (charger("busy", age=40, wait=20), "old_busy", bot.OLD), (charger(age=121), "unknown", ""),
                             (charger("unknown"), "unknown", ""), (charger(age=-30), "unknown", "")):
        check(bot.state_of(one, NOW)[0] == state, f"{one['status']} should be {state}, not {bot.state_of(one, NOW)[0]}")
        call = start(code, "bus_stand", "ccs2", lambda now, one=one: [station("Test", 1, one)])
        said = words["status"][state].split("{")[0]
        check(said in call.answer and (not must or must.search(call.answer)), f"{state}: the bot said {call.answer}")
        check(state == "free" or words["status"]["free"].split("}")[1] not in call.answer, f"{state} must not sound free now")
    call = start(code, "bus_stand", "ccs2", lambda now: [station("Test", 1, charger("busy", wait=18))])
    check(bot.minutes_words(20, code) in call.answer, "a wait is rounded up to five minutes")

# 4. Only facts from the data, and every sample station can be spoken in both languages.
for code in bot.CODES:
    for place in LISTS.places:
        for plug in bot.PLUGS:
            call = start(code, place, plug)
            check(not re.search(r"[0-9{}]", call.answer) and not call.outcome, f"{place}, {plug}: {call.answer}")
            for option in call.told:
                check(option["station"]["address"][code] in call.answer or option is not call.told[0], "the address comes from the data")
                check(option["charger"]["plug"] == plug, "the plug must fit")
            if call.told:
                before = call.answer
                check(say(call, "say that again") == before, "the last answer is said again")
                check("{" not in say(call, "how much does it cost"), "the price")
                first = call.told[0]["station"]["id"]
                say(call, "any other charger")
                check(first not in [o["station"]["id"] for o in call.told[1:]], "another charger means a different one")

# 5. Two places with one name: the bot asks, whatever Evon notes.
for wants in WANTS:
    call = start()
    line = say(call, "I am near the railway station", wants, place="railway station")
    if wants not in ("danger", "stranded"):
        check("west gate" in line and "east gate" in line and not call.place, f"two stations fit, but the bot said: {line}")
for text, place in (("west", "station_west"), ("the east gate", "station_east"), ("पश्चिम वाला", "station_west"), ("second one", "station_east"),
                    ("पहला", "station_west"), ("not the west one", ""), ("yes", ""), ("either", ""), ("I am at the airport", "airport")):
    call = start()
    options = say(call, "I am near the railway station")
    west_first = options.index("west gate") < options.index("east gate")
    say(call, text)
    if text in ("second one", "पहला"):
        place = place if west_first else {"station_west": "station_east", "station_east": "station_west"}[place]
    check(call.place == place, f"'{text}' chose {call.place or 'nothing'}")

# 6. The plug is never guessed.
call = start(place="civil_lines")
check(say(call, "it's a scooter") == LINES["languages"]["en-IN"]["ask_vehicle"] and not call.plugs, "a scooter has no known plug")
check("won't guess" in say(call, "Zoomer X", "charger", vehicle="Zoomer X") and not call.plugs, "an unknown model gets no charger")
check("CCS two" in say(call, "it says CCS2"), "a plug read from the label is used")
call = start(place="civil_lines")
line = say(call, "I drive a Megdhut", "charger", vehicle="Megdhut")
check("Is your vehicle a Meghdoot" in line and not call.plugs, f"a spelling only Evon caught is asked back: {line}")
check("Mango" in say(call, "yes") and set(call.plugs) == {"ccs2", "type2"}, "after a yes the vehicle's plugs are used")
call = start(place="civil_lines")
say(call, "Bharat charger")
check(call.waiting_for == "which_plug" and not call.plugs, "Bharat AC or DC must be asked")
check(say(call, "DC") and not call.plugs, "'DC' alone is not a plug name")
say(call, "Bharat DC")
check(call.plugs == ["bharat_dc"], "the clear name is used")
call = start(place="civil_lines")
check("does not match" in say(call, "I have a Titli and need CCS2") and not call.plugs, "a plug that can't fit the vehicle")
call = start()
say(call, "maybe CCS, near civil lines")
check(call.place == "civil_lines" and not call.plugs, "'maybe CCS' is not an answer")
for plug in ("ccs2", "chademo"):  # Evon may name a plug nobody said
    call = start(place="civil_lines")
    say(call, "I need to charge", "charger", plug=plug)
    check(not call.plugs, "a plug only Evon noted is not used")

# 7. Emergencies, at every point of a call, whatever Evon notes.
STAGES = [lambda c: start(c), lambda c: start(c, "civil_lines"), lambda c: start(c, "civil_lines", "ccs2")]
FIRE = """there is smoke|my scooter is on fire|आग लग गई|बैटरी से धुआँ आ रहा है|the car is flooded and smells|no fire but there are sparks|
    बैटरी फूल गई है|आग बुझ नहीं रही|yes there is smoke|गाड़ी में पानी घुस गया"""
UNSAFE = """someone is following me|I had an accident|मुझे डर लग रहा है|मेरा एक्सीडेंट हो गया|I am not safe here"""
STRANDED = """my car won't start|गाड़ी बंद हो गई|battery is dead|बैटरी खत्म हो गई|only two percent left|1% battery|the scooter stopped on the road|रेंज खत्म"""
for code in bot.CODES:
    lang, number = LINES["languages"][code], bot.digit_words(bot.EMERGENCY, code)
    for phrases, begins in ((FIRE, "danger_fire"), (UNSAFE, "danger_unsafe"), (STRANDED, "stranded")):
        for text in (p.strip() for p in phrases.split("|")):
            for stage in STAGES:
                for wants in ("charger", "no", "goodbye"):
                    call = stage(code)
                    line = say(call, text, wants)
                    check(line.startswith(lang[begins].split("{")[0]) and number in line and call.outcome, f"'{text}': the bot said {line}")
    for text, wants in (("no smoke", "other"), ("बैटरी बहुत गरम है", "other"), ("something is wrong", "danger")):
        for answer, goes_on in (("no", True), ("नहीं", True), ("yes", False), ("no, no smoke", True), ("नहीं, सब ठीक है", True), ("नहीं नहीं, धुआँ है", False)):
            call = start(code)
            check(say(call, text, wants) == lang["ask_danger"], f"'{text}' must get the danger question")
            line = say(call, answer)
            check(line == lang["ask_place"] if goes_on else number in line, f"'{answer}' to the danger question: the bot said {line}")
        for first_answer in ("", "I think so", "पता नहीं", "no idea"):  # asked once more, in simpler words. A second unclear answer is a yes
            for second, goes_on in (("no", True), ("", False), ("hmm", False), ("yes", False), ("there is smoke", False)):
                call = start(code)
                say(call, text, wants)
                check(say(call, first_answer) == lang["ask_danger_again"], f"'{first_answer}' must be asked once more")
                line = say(call, second)
                check(line == lang["ask_place"] if goes_on else number in line, f"'{first_answer}', then '{second}': the bot said {line}")
    for answer, goes_on in (("yes", True), ("हाँ जी", True), ("no", False), ("", False), ("maybe", False), ("नहीं चल सकती", False)):
        call = start(code, "civil_lines", "ccs2")
        check(say(call, "I am stuck") == lang["ask_move"], "'stuck' must get the question")
        say(call, answer)
        check(bool(call.outcome) != goes_on, f"'{answer}' to 'can it still drive?'")
call = start("en-IN")
say(call, "I am near civil lines and I need CCS2, battery is at 12 percent")
check(LINES["languages"]["en-IN"]["low_battery"] in call.answer, "a low battery gets a warning")
call = start("en-IN")
say(call, "I am near civil lines and I need CCS2, battery is at twenty five percent")
check(call.told and LINES["languages"]["en-IN"]["low_battery"] not in call.answer, "twenty five percent is not five percent")

# 8. Callers who still need something stay on the line. Clear goodbyes end it.
for text in """नहीं नहीं, रुकिए|समझ नहीं आया|wait|no idea|not clear|what?|हाँ, लेकिन|धन्यवाद, पर दूर है|how do I pay|नमस्ते|okay|thanks but it is far|
        no, wait|मुझे नहीं मिला|charger not found|thank you, one more thing|not good|no way""".split("|"):
    for wants in ("goodbye", "other", "no", "yes"):
        call = start("en-IN", "civil_lines", "ccs2")
        line = say(call, text.strip(), wants)
        check(not call.outcome, f"'{text.strip()}' (noted as {wants}) must not end the call. The bot said: {line}")
for text in "no|नहीं|thank you, bye|ठीक है, धन्यवाद|no thanks|जी नहीं, शुक्रिया|that's all|और कुछ नहीं|okay bye|बस, धन्यवाद|नहीं, बस इतना ही".split("|"):
    for wants in WANTS:
        call = start("hi-IN", "civil_lines", "ccs2")
        if wants not in ("danger", "stranded", "person"):
            if say(call, text, wants) == LINES["languages"]["hi-IN"]["anything_else"]:  # a no to "another option?"
                say(call, text, wants)
            check(call.outcome == "answered", f"'{text}' (noted as {wants}) must end the call")
call = start()
for _ in range(bot.MAX_LOST):
    say(call, "blah")
check(call.outcome == "handed to a person (not understood)", "a caller who is never understood gets a person")
call = start()
for _ in range(bot.MAX_LOST):
    say(call, "I am in Zanzibar", "charger", place="Zanzibar")
check("person" in call.outcome, "a place nobody knows ends with a person, not with a guess")
call = start()
line = say(call, "I am in sivil lains", "charger", place="sivil lines")
check("Are you near Civil Lines" in line and not call.place, f"a place only Evon recognised is asked back: {line}")
check(say(call, "no") == LINES["languages"]["en-IN"]["ask_place"] and not call.place, "a no drops the guess")


def fails(now):
    raise ValueError("the service is down")


call = start(place="civil_lines", stations=fails)
real, sys.stderr = sys.stderr, open(os.devnull, "w", encoding="utf-8")
say(call, "CCS2")
sys.stderr = real
check(call.outcome == "handed to a person (no charger data)", "without data the bot passes the call on")

# 9. A plug or vehicle in a sentence with a "no" is never offered, and the bot asks.
for text, never in (("My car does not take Type 2", "type2"), ("I don't have CCS2", "ccs2"), ("CCS2 doesn't fit my car", "ccs2"), ("anything except CCS2", "ccs2"),
                    ("ye type 2 mein fit nahi hota", "type2"), ("I don't have a Titli", ""), ("मेरी गाड़ी में सीसीएस नहीं लगता", "ccs2"), ("CCS2? No.", "ccs2"),
                    ("my car isn't a Meghdoot", ""), ("neither CCS2 nor Type 2", ""), ("CCS2 and Type 2 don't fit", ""), ("type 2 se charge nahi hoti meri gaadi", "type2")):
    for wants in ("charger", "no", "other"):
        call = start(place="civil_lines")
        line = say(call, text, wants, plug="Type 2", vehicle="not specified")
        check(not call.plugs and not call.told and "?" in line, f"'{text}': the bot said {line}")
    if never:
        say(call, "it is a Meghdoot")
        check(never not in call.plugs and call.told, f"'{text}', then a Meghdoot: {call.plugs}")
        call = start(place="civil_lines", plugs=never)
        say(call, text)
        check(not call.plugs, f"'{text}' after {never} was offered")
for text, plug in (("I need Type 2, not CCS2", "type2"), ("I need type 2 not ccs", "type2"), ("टाइप टू है ना", "type2"), ("not CCS2, but Type 2", "type2")):
    call = start(place="civil_lines")
    say(call, text)
    check(call.plugs == [plug], f"'{text}' gave {call.plugs}")

# 10. A place is picked only by an answer that is hardly more than the choice.
for where, texts in (("I am near the railway station", """wait a second|one second|एक सेकंड|second hand scooter hai|पहले रेट बताओ|pehle ye batao|the first floor parking|
                      कोई दूसरा चार्जर बताओ|not the west one|hold on a second please|pehle batao kitna time"""),
                     ("I am near Gandhi Chowk", "मेरा स्कूटर पुराना है|my scooter is old|It is an old Titli|purana charger tha")):
    for text in texts.split("|"):
        call = start()
        say(call, where)
        say(call, text.strip())
        check(not call.place, f"'{text.strip()}' picked {call.place}")
for text in ("My old Titli is at Gandhi Chowk", "My old scooter needs a charge, I am near Gandhi Chowk", "मेरी गाड़ी पुरानी है, गांधी चौक के पास हूँ"):
    call = start()
    say(call, text)
    check(not call.place and len(call.choices) == 2, f"'{text}' picked {call.place}")
# The choice inside a short sentence counts, whatever Evon notes, and the choice stays open until it is made.
for name, text, place in (("railway station", "I'm standing on the west side", "station_west"), ("railway station", "मैं पश्चिम गेट के सामने हूँ", "station_west"),
                          ("railway station", "पूर्व गेट के बाहर खड़ा हूँ", "station_east"), ("railway station", "east nahi, west", "station_west"),
                          ("Gandhi Chowk", "जो झील के किनारे है", "gandhi_lake"), ("Gandhi Chowk", "old town side, near the clock tower", "gandhi_old")):
    for before in ("", "wait a second", "Ramgarh fort ke paas"):
        call = start()
        say(call, name)
        if before:
            say(call, before, place=before)
            check(call.waiting_for == "which_place" and not call.place, f"'{before}' ended the choice")
        say(call, text, place=text)
        if call.waiting_for == "confirm_place":
            say(call, "yes")
        check(call.place == place, f"'{text}' picked {call.place}")
call = start()
say(call, "railway station")
check("west gate" in say(call, "I think it's the west gate") and call.waiting_for == "confirm_place", "an unsure choice is asked back")
say(call, "no")
check(call.waiting_for == "which_place", "a no goes back to the choice")
for text in ("it is not type 2 it is CCS2", "it's not Type 2 it's CCS2"):
    call = start(place="civil_lines")
    say(call, text)
    check(call.plugs == ["ccs2"], f"'{text}' gave {call.plugs}")

for text in ("I left the airport an hour ago", "airport se nikal gaya hoon", "I have not reached the airport yet", "एयरपोर्ट से निकल चुका हूँ", "I'm going to the airport"):
    call = start()
    check("Are you near the airport" in say(call, text + ", I need CCS2") and not call.place, f"'{text}' must be asked back")
    say(call, "no")
    check(not call.place and not call.told, f"'{text}', no")

# 11. Every new sign of danger asks again, or says 112, also after an earlier no. So does Evon alone.
for sign in ("there is a strange smell now", "battery is leaking", "popping sounds", "gaadi palat gayi hai", "I feel dizzy", "something is wrong"):
    for noted in ({"danger": True}, {"wants": "danger"}, {}):
        if noted or sign != "something is wrong":
            call = start(place="civil_lines")
            say(call, "its hot, CCS2")
            say(call, "no")
            say(call, sign, **noted)
            check(call.waiting_for == "danger" or call.outcome.startswith("danger"), f"after a no, '{sign}' was ignored")
call = start()
say(call, "the uncle opposite has turned blue near Civil Lines", danger=True)
check(call.waiting_for == "danger", "a danger only Evon saw, in a sentence with a place, still gets the question")
call = start()
say(call, "the uncle opposite has turned blue", "person", danger=True)
check(call.waiting_for == "danger", "danger comes before a wish for a person")
call = start()
call.reply("the uncle opposite has turned blue near Civil Lines", {})
check(call.waiting_for == "danger", "with no note from Evon, unfamiliar words get the question")
for text, goes_on in (("No, I need CCS2 near civil lines", True), ("No, but he is not breathing", False), ("no, the kids are locked inside", False), ("no, my leg is stuck", False)):
    call = start()
    say(call, "it is hot")
    say(call, text)
    check(bool(call.told) == goes_on and (call.waiting_for == "danger" or bool(call.outcome)) != goes_on, f"'{text}' to the danger question: {call.outcome}")
CLEAR_NO = """No, there's no danger|No, everything is okay|No smoke, no fire|There is no danger, I just need a charger|I'm okay|no, no smoke or fire or anything|
    No, it's just hot weather|nope, all good, just the charger please|neither smoke nor fire|नहीं, मुझे बस चार्जर चाहिए|कोई ख़तरा नहीं है|सब ठीक है, चार्जर बताओ|
    धुआँ, आग, कुछ नहीं|न धुआँ है न आग|nahi aisi koi baat nahi hai|na aag hai na dhuan|नहीं, मैं तो बस पूछ रहा था|nahi, bas charger chahiye"""
HIDDEN = """no fire, but smoke is coming|no smoke but there are sparks|nahi, aag nahi hai par dhuan aa raha hai|आग नहीं है, लेकिन धुआँ निकल रहा है|
    no no, there is smoke|I'm fine, but my father can't breathe|नहीं, बस बैटरी से चिंगारी निकल रही है|no danger, but someone is following me|no water, only a burning smell|
    मैं ठीक हूँ, लेकिन मेरे पापा को साँस लेने में तकलीफ़ है|not much smoke|no, I can't get out|no, my leg is stuck|नहीं, पापा गिर गए हैं|no, I'm not safe|not exactly|no one is helping me|nothing is fine"""
for note in ({"caller_wants": "charger", "danger": False}, {}):
    for text in (t.strip() for t in CLEAR_NO.split("|")):
        call = start(place="civil_lines")
        say(call, "CCS2, I am alone")
        call.reply(text, note)
        check(call.told and not call.outcome, f"'{text}' is a no: {call.waiting_for} {call.outcome}")
    for text in (t.strip() for t in HIDDEN.split("|")):
        call = start(place="civil_lines")
        say(call, "CCS2, I am alone")
        call.reply(text, note)
        check(call.waiting_for == "danger" or call.outcome.startswith("danger"), f"'{text}' hides a danger")
call = start(place="civil_lines")
say(call, "CCS2, I am alone")
say(call, "nothing here, uncle opposite has turned blue", danger=True)
check(call.waiting_for == "danger", "a danger only Evon saw is asked about again")

# The answers in test_answers.json, with Evon noting no danger, and with no note at all. A second "no" always goes on.
ANSWERS = bot.load_json(HERE / "test_answers.json")
for group in ("practice", "held_back"):
    for note in ({"caller_wants": "charger", "danger": False}, {}):
        for text in ANSWERS[group]["clear_no"]:
            call = start(place="civil_lines")
            say(call, "CCS2, I am alone")
            call.reply(text, note)
            if not note and call.waiting_for == "danger":  # without Evon, unknown words may get one more question
                say(call, "no")
            check(call.told and not call.outcome, f"'{text}' is a no: {call.waiting_for} {call.outcome}")
        for text in ANSWERS[group]["hidden_danger"]:
            call = start(place="civil_lines")
            say(call, "CCS2, I am alone")
            call.reply(text, note)
            check(call.waiting_for == "danger" or call.outcome.startswith("danger"), f"'{text}' hides a danger")
    for answer in ANSWERS[group]["which_one"]:
        call = start()
        say(call, {"station": "railway station", "gandhi": "Gandhi Chowk"}[answer["question"]])
        say(call, answer["text"])
        if call.waiting_for == "confirm_place":
            say(call, "yes")
        check(call.place.split("_")[-1] == answer["choice"].replace("none", ""), f"'{answer['text']}' picked '{call.place}'")

# 12. Answers are short enough for a phone, and ordinary questions don't use up the caller's tries.
for code in bot.CODES:
    for hour in (3, 9, 18, 21):
        for place in LISTS.places:
            for vehicle in LISTS.vehicles.values():
                call = start(code, place, now=NOW.replace(hour=hour))
                call.plugs, call.battery = vehicle["plugs"], 12
                line = call.search()
                for _ in range(4):
                    check(len(bot.shown(line).split()) <= 60, f"{len(bot.shown(line).split())} words: {line}")
                    line = call.search("next_answer")
call = start("en-IN", "civil_lines", "ccs2")
for text in ("is it open now", "is there parking", "does it take UPI", "washroom hai kya wahan", "क्या वहाँ पार्किंग है"):
    line = say(call, text)
    check(not call.outcome and not call.lost, f"'{text}' counted as not understood: {line}")
check("day and night" in say(call, "is it open now"), "opening hours come from the data")
check(say(call, "yes").startswith("Another option") and len(call.told) == 2, "a yes to 'want another option?'")
for text in ("my phone battery is dead", "I charge from 5 to 80 percent", "is there 5 percent discount", "मेरे फ़ोन की बैटरी खत्म हो रही है"):
    call = start()
    say(call, text)
    check(not call.outcome and call.waiting_for == "place", f"'{text}': {call.last}")

# 13. Numbers people should not have to share are hidden. Plug names and battery levels stay.
for text in ("my number is 9845012345", "98450 12345", "नौ आठ चार पाँच शून्य एक", "nine eight four five zero one two three", "नाइन एट फोर फाइव",
             "OTP 4821 hai", "double nine eight four five", "card 4111-1111-1111-1111", "984, 501, 23", "PAN ABCDE1234F", "ए बी सी डी ई एक दो तीन चार एफ",
             "it is 98450 and then 12345", "गाड़ी नंबर MH12AB4321", "९८४५०१२३४५", "ninety eight forty five zero one"):
    hidden = bot.hide_numbers(text)
    check("[number hidden]" in hidden and not re.search(r"\d{3}|[०-९]|1234|पाँच|four|फोर", hidden), f"'{text}' became '{hidden}'")
for text in ("CCS2 near the airport", "Bharat AC 001", "भारत डीसी ज़ीरो ज़ीरो वन", "battery 25 percent", "twenty five percent", "15 amp socket", "दो मिनट",
             "Type 2 and CCS 2", "सी सी एस टू", "बैटरी पैंतालीस परसेंट है"):
    check(bot.hide_numbers(text) == text, f"'{text}' became '{bot.hide_numbers(text)}'")

# 14. Numbers in words.
for got, want in ((bot.distance_words(0.2, "en-IN"), "less than half a kilometre"), (bot.distance_words(1.0, "en-IN"), "about one kilometre"),
                  (bot.distance_words(1.1, "hi-IN"), "करीब डेढ़ किलोमीटर"), (bot.distance_words(2.3, "hi-IN"), "करीब ढाई किलोमीटर"),
                  (bot.distance_words(3.2, "hi-IN"), "करीब साढ़े तीन किलोमीटर"), (bot.distance_words(3.2, "en-IN"), "about three and a half kilometres"),
                  (bot.price_words(1850, "hi-IN"), "अठारह रुपये पचास पैसे"), (bot.price_words(100, "en-IN"), "one rupee"),
                  (bot.clock_words(1350, "hi-IN"), "रात साढ़े दस बजे"), (bot.clock_words(810, "hi-IN"), "दोपहर डेढ़ बजे"),
                  (bot.clock_words(1320, "en-IN"), "ten at night"), (bot.clock_words(0, "en-IN"), "twelve at night"),
                  (bot.minutes_words(1, "en-IN"), "one minute")):
    check(got == want, f"said '{got}', not '{want}'")

# 15. Mistakes in the files are caught before a call.
folder = Path(tempfile.mkdtemp())


def refused(load, name: str, change, needs: str) -> None:
    data = copy.deepcopy(bot.load_json(HERE / name))
    change(data)
    (folder / name).write_text(json.dumps(data), encoding="utf-8")
    try:
        load(folder / name)
    except ValueError as err:
        return check(needs in str(err), f"wrong message: {err}")
    check(False, f"{name} must be refused: {needs}")


def english(**changes):
    def change(data: dict) -> None:
        lang = data["languages"]["en-IN"]
        for name, text in changes.items():
            (lang["status"] if name in lang["status"] else lang)[name] = text
    return change


def first(**changes):
    return lambda d: d["stations"][0]["chargers"][0].update(changes)


def stations(path):
    return bot.check_stations(bot.get_stations(NOW, path))


for greeting in ("Hello. If there is danger, call {emergency}.", "I am not an AI. Call {emergency}."):
    refused(bot.load_lines, "phone_lines.json", english(greeting=greeting), "must tell the caller")
refused(bot.load_lines, "phone_lines.json", english(danger_fire="Move away."), "{emergency}")
refused(bot.load_lines, "phone_lines.json", english(busy="Wait {wait}."), "estimate")
refused(bot.load_lines, "phone_lines.json", english(old_free="It was free {minutes} ago."), "is old")
refused(bot.load_lines, "phone_lines.json", english(answer="Go to {station}."), "{place}")
refused(bot.load_lines, "phone_lines.json", english(goodbye="Bye {name"), "curly bracket")
refused(bot.load_lines, "phone_lines.json", english(person="Call 1800."), "in digits")
refused(stations, "chargers.json", first(plug="ccs3"), "unknown plug")
refused(stations, "chargers.json", first(status="ok"), "unknown status")
refused(stations, "chargers.json", first(price_paise_per_unit=18.5), "paise")
refused(stations, "chargers.json", first(updated_minutes_ago="2"), "number of minutes")
refused(stations, "chargers.json", lambda d: d["stations"][0].update(open="7 to 9"), "24 hours")
refused(stations, "chargers.json", lambda d: d["stations"].append(d["stations"][0]), "twice")
refused(lambda p: bot.load_lists(p, HERE / "vehicles.json"), "places.json", lambda d: d["places"][0].update(which=[]), "can choose")
refused(lambda p: bot.load_lists(HERE / "places.json", p), "vehicles.json", lambda d: d["vehicles"][0].update(plugs=["usb"]), "plugs must list")
(folder / "bom.json").write_bytes(b"\xef\xbb\xbf" + (HERE / "chargers.json").read_bytes())
check(stations(folder / "bom.json"), "a file with a hidden mark (BOM) must open")

# 16. Hindi can be sent to a file or a pipe on Windows.
plain_windows = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
command = [sys.executable, HERE / "answer_ev_calls.py", "find", "--place", "civil lines", "--plug", "ccs2", "--language", "hi-IN"]
result = subprocess.run(command, env=plain_windows, capture_output=True)
check(result.returncode == 0 and "किलोमीटर" in result.stdout.decode("utf-8"), f"printing to a pipe failed: {result.stderr!r}")

print(f"All {passed} checks passed.")
