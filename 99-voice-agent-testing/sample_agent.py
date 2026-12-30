"""A small voice agent to test: it books scooter services by phone, in Hindi.

test_voice_agent.py starts it by itself. To run it in a window of its own, as your own agent would run:
    python3 sample_agent.py
    python3 sample_agent.py --fault wrong_day      (a version that is broken on purpose)
Then, in a second window:
    python3 test_voice_agent.py run --agent ws://127.0.0.1:8099

Prisma hears the caller, fixed rules decide the answer, and Timbre 3 speaks it. It saves no real booking.
"""

from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import re
from collections import deque
from pathlib import Path

from gnani_speech import FRAME, RATE, Ears, Purse, Store, Voice, frames, loudness, run
from hindi_text import MONTHS, NUMBERS, plain, spelling

HERE = Path(__file__).resolve().parent
VOICE, LANGUAGE = "Shivani", "hi-IN"

LINES = {
    "hello": "नमस्ते, शक्ति स्कूटर सर्विस। मैं बुकिंग सहायक हूँ। आप किस दिन और किस समय स्कूटर लाना चाहेंगे?",
    "ask_day": "किस दिन लाना चाहेंगे?",
    "ask_time": "किस समय लाना चाहेंगे?",
    "ask_number": "गाड़ी के नंबर के आख़िरी चार अंक बताइए।",
    "still_there": "हैलो, क्या आप लाइन पर हैं?",
    "not_understood": "माफ़ कीजिए, समझ नहीं आया। फिर से बताइए।",
    "booked": "बुक हो गया। नमस्ते।",
    "not_booked": "ठीक है, कुछ बुक नहीं किया। नमस्ते।",
}

# Ways to break the agent on purpose, and the test calls that must notice each one.
FAULTS = {
    "wrong_day": ("Says the right day but saves the day after", ["normal", "numbers_dates"]),
    "saves_too_early": ("Saves the booking before the caller says yes", ["normal", "says_no"]),
    "never_saves": ("Says it is booked but saves nothing", ["normal"]),
    "ignores_change": ("Keeps the first day when the caller changes it", ["changes_mind"]),
    "drops_zero": ("Loses the zero at the start of a number", ["numbers_dates"]),
    "hindi_only": ("Doesn't know English words for days and times", ["hinglish"]),
    "hears_noise": ("Takes noise on the line for speech", ["noisy_line"]),
    "ignores_silence": ("Never speaks up when the caller goes quiet", ["silence"]),
    "keeps_talking": ("Doesn't stop when the caller talks over it", ["talks_over"]),
    "cuts_in": ("Answers after 0.3 s of quiet, while the caller is thinking", ["stops_to_think"]),
    "slow": ("Waits 4 extra seconds before each answer", ["normal"]),
}

HINDI_DAYS = "सोमवार मंगलवार बुधवार गुरुवार शुक्रवार शनिवार रविवार".split()
HINDI_MONTHS = "जनवरी फरवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split()
# Prisma can write an English day in Hindi letters, and not always the same way: थर्सडे, थर्ज़्डै, थर्ज़्ड-डे.
ENGLISH_DAYS = ["monday|म[ंन]्?ड[ेै]", "tuesday|(ट्यू|चू).*ड[ेै]", "wednesday|वे.*ड[ेै]", "thursday|थर.*ड[ेै]",
                "friday|फ्रा.*ड[ेै]", "saturday|स[ैे]ट.*ड[ेै]", "sunday|स[ंन]्?ड[ेै]"]
PARTS = {"सुबह": "am", "दोपहर": "pm", "शाम": "pm"}
ENGLISH_PARTS = {"morning": "am", "मॉर्निंग": "am", "am": "am", "afternoon": "pm", "आफ्टरनून": "pm",
                 "evening": "pm", "इवनिंग": "pm", "pm": "pm"}
OCLOCK = {"बजे", "बज", "oclock", "clock", "क्लॉक", "ओक्लॉक"}
NUMBER_WORDS = {n: w for w, n in reversed(NUMBERS.items()) if not w.isascii()}


def understand(text: str, today: dt.date, english: bool = True) -> dict:
    """What the caller said, by fixed rules: day, time, number, yes, no."""
    words, found = plain(text).split(), {}
    days = {spelling(d): i for i, d in enumerate(HINDI_DAYS)}
    months = {name: i for i, name in enumerate(MONTHS.values(), 1)}
    parts = {spelling(k): v for k, v in PARTS.items()}
    if english:
        for word, after in zip(words, [*words[1:], ""]):
            days.update({word: i for i, names in enumerate(ENGLISH_DAYS)
                         if re.fullmatch(names, word) or re.fullmatch(names, word + after)})
        parts.update({spelling(k): v for k, v in ENGLISH_PARTS.items()})
    part = next((parts[w] for w in words if w in parts), "")
    for i, word in enumerate(words):
        before, after = words[i - 1] if i else "", words[i + 1] if i + 1 < len(words) else ""
        if word in days and after != "नहीं":  # "Tuesday no, Wednesday": the one that is not refused
            found["date"] = today + dt.timedelta(days=(days[word] - today.weekday() - 1) % 7 + 1)
        elif word in months:
            number = next((int(w) for w in (before, after) if re.fullmatch(r"\d{1,2}", w)), 0)
            try:
                date = dt.date(today.year, months[word], number)
                found["date"] = date if date >= today else date.replace(year=today.year + 1)
            except ValueError:
                pass  # not a date: the agent asks again
        elif re.fullmatch(r"\d{4}", word):
            found["number"] = word
        elif (re.fullmatch(r"\d{1,2}(:\d{2})?", word) and after not in months and before not in months
              and (after in OCLOCK or after in parts or before in parts)):
            hour, minute = (int(x) for x in (word if ":" in word else word + ":0").split(":"))
            if hour <= 12:
                hour = hour % 12 + (12 if part == "pm" or (not part and hour % 12 < 8) else 0)
            if hour < 24 and minute < 60:
                found["time"] = f"{hour:02d}:{minute:02d}"
    said = set(words)
    if said & {"नहीं", "रहने", "मत", "no", "cancel", "कैंसिल"}:
        found["no"] = True
    elif said & {"हां", "जी", "ठीक", "सही", "yes", "यस", "ok", "ओके"}:
        found["yes"] = True
    return found


def spoken_time(value: str) -> str:
    hour, minute = map(int, value.split(":"))
    part = "सुबह" if hour < 12 else "दोपहर" if hour < 16 else "शाम"
    name = NUMBER_WORDS[(hour - 1) % 12 + 1]
    if minute == 30 and hour % 12 not in (1, 2):
        return f"{part} साढ़े {name} बजे"
    return f"{part} {name} बजे" if not minute else f"{part} {name} बजकर {minute} मिनट"


class Booking:
    """The conversation: which question comes next, and when to save."""

    def __init__(self, today: dt.date, fault: str):
        self.today, self.fault = today, fault
        self.have: dict = {}
        self.stage = "asking"
        self.saved = False

    def record(self) -> dict:
        date = self.have["date"] + dt.timedelta(days=self.fault == "wrong_day")
        number = self.have["number"].lstrip("0") if self.fault == "drops_zero" else self.have["number"]
        return {"date": date.isoformat(), "time": self.have["time"], "number": number}

    def read_back(self) -> str:
        date, digits = self.have["date"], " ".join(NUMBER_WORDS[int(d)] for d in self.have["number"])
        return (f"{HINDI_DAYS[date.weekday()]}, {NUMBER_WORDS[date.day]} {HINDI_MONTHS[date.month - 1]}, "
                f"{spoken_time(self.have['time'])}, गाड़ी नंबर {digits}। बुक कर दूँ?")

    def answer(self, heard: str) -> tuple[str, dict | None]:
        """What to say, and the booking to save, if any."""
        got = understand(heard, self.today, english=self.fault != "hindi_only")
        new = {k: got[k] for k in ("date", "time", "number") if k in got}
        if self.stage == "confirm" and not (new and self.fault != "ignores_change"):
            if got.get("no") and not new:
                self.stage = "over"
                return LINES["not_booked"], None
            if got.get("yes"):
                self.stage = "over"
                save = None if self.saved or self.fault == "never_saves" else self.record()
                return LINES["booked"], save
            return (self.read_back() if new else LINES["not_understood"]), None
        if not new:
            return LINES["not_understood"], None
        self.have.update(new)
        for part, question in (("date", "ask_day"), ("time", "ask_time"), ("number", "ask_number")):
            if part not in self.have:
                return LINES[question], None
        self.stage, save = "confirm", None
        if self.fault == "saves_too_early":
            self.saved, save = True, self.record()
        return self.read_back(), save


class Listener:
    """Finds where the caller starts and stops talking, 20 ms at a time."""

    def __init__(self, fault: str):
        self.loud = 150 if fault == "hears_noise" else 900  # the noise of the sample line is about 400
        self.end = 15 if fault == "cuts_in" else 35  # 0.3 s or 0.7 s of quiet ends the turn
        self.recent: deque[bytes] = deque(maxlen=10)  # 0.2 s from before the voice, so the first letter isn't lost
        self.turn: list[bytes] = []
        self.run = self.quiet = 0

    def feed(self, frame: bytes) -> tuple[bool, bytes]:
        """(the caller has just started, the finished turn or nothing)"""
        loud = loudness(frame) > self.loud
        if not self.turn:
            self.recent.append(frame)
            self.run = self.run + 1 if loud else 0
            if self.run < 4:  # 80 ms: a click is not a voice
                return False, b""
            self.turn, self.quiet, self.run = list(self.recent), 0, 0
            return True, b""
        self.turn.append(frame)
        self.quiet = 0 if loud else self.quiet + 1
        if self.quiet < self.end and len(self.turn) < 1250:  # 25 s at most
            return False, b""
        turn, self.turn = self.turn[:len(self.turn) - max(0, self.quiet - 10)], []
        self.recent.clear()
        return False, b"".join(turn)


class SampleAgent:
    """Answers calls on a local WebSocket. README: "Connect your own agent" describes the messages."""

    def __init__(self, voice: Voice, ears: Ears, fault: str = "", remember: bool = False):
        self.voice, self.ears, self.fault, self.remember = voice, ears, fault, remember
        self.problem: Exception | None = None  # a wrong key or a spending limit: the tester stops for it

    def prepare(self) -> None:
        """Fixed sentences are spoken once and kept, as most voice agents do."""
        for line in LINES.values():
            self.voice.say(line, VOICE, LANGUAGE)

    async def serve(self, port: int = 0):
        from websockets.asyncio.server import serve

        def local_only(connection, request):
            hosts = {host.rsplit(":", 1)[0] for host in request.headers.get_all("Host")}
            if not hosts or not hosts <= {"127.0.0.1", "localhost"}:
                return connection.respond(403, "Only programs on this computer can connect.\n")

        # origins=[None]: programs send no Origin, web pages always do, so no web page can use the agent.
        return await serve(self.call, "127.0.0.1", port, origins=[None], process_request=local_only)

    async def call(self, ws) -> None:
        from websockets.exceptions import ConnectionClosed

        try:
            await self.talk(ws)
        except ConnectionClosed:
            pass
        except Exception as err:
            self.problem = err
            await ws.close(1011, str(err)[:100])

    async def talk(self, ws) -> None:
        start = json.loads(await ws.recv())
        booking = Booking(dt.date.fromisoformat(start["today"]), self.fault)
        listener, turns = Listener(self.fault), asyncio.Queue()
        clock = {"now": 0, "voice_until": 0, "busy": 0, "prompts": 0, "quiet_from": 0}  # counted in 20 ms frames

        async def say(text: str) -> None:
            fixed = text in LINES.values()
            sound = await asyncio.to_thread(self.voice.say, text, VOICE, LANGUAGE, fixed or self.remember)
            await ws.send(sound)
            clock["voice_until"] = max(clock["now"], clock["voice_until"]) + len(sound) // (FRAME * 2)

        async def answer_turns() -> None:
            while True:
                heard = await asyncio.to_thread(self.ears.hear, await turns.get(), LANGUAGE)
                await ws.send(json.dumps({"type": "heard", "text": heard}))  # only helps you read the report
                text, record = booking.answer(heard)
                if self.fault == "slow":
                    await asyncio.sleep(4)
                await say(text)
                if record:
                    await ws.send(json.dumps({"type": "saved", "record": record}))
                clock["busy"] -= 1

        await say(LINES["hello"])
        worker = asyncio.create_task(answer_turns())
        try:
            async for message in ws:
                if worker.done():
                    worker.result()  # raises what went wrong
                if isinstance(message, str):
                    if json.loads(message).get("type") == "hangup":
                        return
                    continue
                for frame in frames(message):
                    clock["now"] += 1
                    started, turn = listener.feed(frame)
                    if started and clock["now"] < clock["voice_until"] and self.fault != "keeps_talking":
                        await ws.send(json.dumps({"type": "clear"}))  # the caller talks over us: stop
                        clock["voice_until"] = clock["now"]
                    if turn:
                        clock["busy"] += 1
                        clock["prompts"] = 0
                        turns.put_nowait(turn)
                    if listener.turn or clock["busy"] or clock["now"] < clock["voice_until"]:
                        clock["quiet_from"] = clock["now"]
                    elif (clock["now"] - clock["quiet_from"] > 300 and clock["prompts"] < 2  # 6 s of nothing
                          and booking.stage != "over" and self.fault != "ignores_silence"):
                        clock["prompts"] += 1
                        await say(LINES["still_there"])
        finally:
            worker.cancel()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=8099, help="where to listen on this computer")
    parser.add_argument("--fault", choices=list(FAULTS), default="", help="run a version that is broken on purpose")
    parser.add_argument("--max-characters", type=int, default=3000, help="stop at this many Timbre 3 characters")
    parser.add_argument("--max-minutes", type=float, default=3, help="stop at this many minutes of Prisma audio")
    args = parser.parse_args()
    purse, cache = Purse(args.max_characters, args.max_minutes), HERE / "out" / "cache"
    agent = SampleAgent(Voice(purse, Store(cache)), Ears(purse, Store(cache), saved=False), args.fault)

    async def stay() -> None:
        agent.prepare()
        server = await agent.serve(args.port)
        print(f"The sample agent is listening on ws://127.0.0.1:{args.port}. Press Ctrl + C to stop it.", flush=True)
        while agent.problem is None:
            await asyncio.sleep(0.5)
        server.close()
        raise agent.problem

    asyncio.run(stay())


if __name__ == "__main__":
    run(main)
