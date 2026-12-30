"""Test a voice agent with scripted phone calls: Timbre 3 plays the caller, code checks what the agent did and said.

See what a run would send, without sending anything:
    python3 test_voice_agent.py plan
Test the sample agent, or your own agent on a WebSocket:
    python3 test_voice_agent.py run
    python3 test_voice_agent.py run --agent ws://127.0.0.1:8099 --calls my_calls.json
Check the tester itself, against versions of the sample agent that are broken on purpose:
    python3 test_voice_agent.py prove
Exit code: 0 every call passed, 1 at least one call failed, 2 the test could not be done.
"""

from __future__ import annotations

import argparse
import array
import asyncio
import datetime as dt
import json
import operator
import os
import random
import re
import socket
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

from gnani_speech import (FRAME, RATE, VOICES, Ears, Purse, Store, Voice, check_tags, frames, keep_sample, loudness, run,
                          wav_bytes)
from hindi_text import contains
from sample_agent import FAULTS, LINES, SampleAgent

HERE = Path(__file__).resolve().parent
DRY = bool(os.getenv("TIMBRE_DRY_RUN"))
CACHE = HERE / "out" / "cache"
CALLERS = HERE / "sample_callers"
TICK = FRAME / RATE  # 0.02 s: the test runs in steps of this length
AUDIBLE = 150  # sound quieter than this is not a voice
PAUSE = 40  # ticks of quiet (0.8 s) after which the caller takes the turn
CALLER_LEVEL = 3000  # every caller is set to the same loudness, so the noise test means the same for each
LONGEST_ANSWER = 25 * 50  # ticks: Prisma takes clips of up to 30 s
DAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
DEFAULT_LIMITS = {"answer_within_s": 4.0, "stop_talking_within_s": 1.0, "give_up_after_s": 9.0}


# ---------------------------------------------------------------------------
# The calls file: read it and check it before anything is sent
# ---------------------------------------------------------------------------

def real_date(value: str, today: dt.date) -> str:
    """"next tuesday", "today" and "tomorrow" become dates. Anything else stays as it is."""
    words = str(value).lower().split()
    if len(words) == 2 and words[0] == "next" and words[1] in DAYS:
        return (today + dt.timedelta(days=(DAYS.index(words[1]) - today.weekday() - 1) % 7 + 1)).isoformat()
    return {"today": today.isoformat(), "tomorrow": (today + dt.timedelta(days=1)).isoformat()}.get(" ".join(words), str(value))


def as_list(value) -> list[str]:
    return [value] if isinstance(value, str) else value


def is_text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def is_texts(value) -> bool:
    """One text, or a list of texts."""
    return is_text(value) or isinstance(value, list) and bool(value) and all(map(is_text, value))


def is_number(value) -> bool:
    return type(value) in (int, float) and value >= 0


def load_calls(path: Path, only: list[str]) -> dict:
    """Read the calls and check all of it, because a mistake found later has already used credits."""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name}: {err}") from None
    if not isinstance(data, dict) or not isinstance(data["calls"], list) or not all(isinstance(c, dict) for c in data["calls"]):
        raise ValueError(f'{path.name} must have the same shape as calls.json: settings in {{ }}, and "calls" as a list in [ ].')
    unknown = set(data) - {"_note", "today", "language", "limits", "calls"}
    if unknown:
        raise ValueError(f"Unknown setting(s) {sorted(unknown)} at the top of {path.name}.")
    if data["today"] == "auto":
        data["today"] = dt.date.today().isoformat()
    try:
        today = dt.date.fromisoformat(data["today"])
    except (ValueError, TypeError):
        raise ValueError(f'"today" in {path.name} must be "auto" or a date like 2027-01-04.') from None
    unknown = set(data.get("limits", {})) - set(DEFAULT_LIMITS)
    if unknown:
        raise ValueError(f"Unknown limit(s) {sorted(unknown)} in {path.name}. Use: {', '.join(DEFAULT_LIMITS)}.")
    data["limits"] = {**DEFAULT_LIMITS, **data.get("limits", {})}
    if not all(map(is_number, data["limits"].values())):
        raise ValueError(f"Each limit in {path.name} must be a number without quotes, like 4.0.")
    data.setdefault("language", "hi-IN")
    if not re.fullmatch(r"[a-z]{2,3}-[A-Z]{2}", str(data["language"])):
        raise ValueError(f'"language" in {path.name} must be a code like hi-IN.')
    ids = [call["id"] for call in data["calls"]]
    if not ids or len(set(ids)) != len(ids):
        raise ValueError(f"{path.name} needs at least one call, and each call needs its own id.")
    missing = [i for i in only if i not in ids]
    if missing:
        raise ValueError(f"No call named {', '.join(missing)} in {path.name}. It has: {', '.join(ids)}.")
    for call in data["calls"]:
        check_call(call, path.name)
        call["expect"]["saved"] = None if "saved" not in call["expect"] else [
            {k: real_date(v, today) for k, v in record.items()} for record in call["expect"]["saved"]]
    if only:
        data["calls"] = [call for call in data["calls"] if call["id"] in only]
    return data


def check_call(call: dict, name: str) -> None:
    def wrong(problem: str):
        return ValueError(f"{name}, call '{call['id']}': {problem}")

    unknown = set(call) - {"id", "title", "voice", "noise", "steps", "expect", "_note"}
    if unknown:
        raise wrong(f"unknown field(s) {sorted(unknown)}.")
    if not is_text(call["title"]):
        raise wrong('"title" must be text in quotes.')
    if not re.fullmatch(r"[A-Za-z0-9_-]+", str(call["id"])):
        raise wrong("the id may only have English letters, digits, _ and -, because it becomes a file name.")
    if call["voice"] not in VOICES:
        raise wrong(f"'{call['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not is_number(call.get("noise", 0)):
        raise wrong('"noise" must be a number without quotes.')
    if not isinstance(call["steps"], list) or not call["steps"] or not all(isinstance(s, dict) for s in call["steps"]):
        raise wrong("it needs at least one step.")
    if not isinstance(call["expect"], dict):
        raise wrong('"expect" must have the same shape as in calls.json.')
    unknown = set(call["expect"]) - {"agent_says", "agent_never_says", "only_at_the_end", "saved"}
    if unknown:  # a misspelled check would otherwise pass without checking anything
        raise wrong(f"unknown check(s) {sorted(unknown)} in expect.")
    for check in ("agent_says", "agent_never_says", "only_at_the_end"):  # a text here would be checked letter by letter
        phrases = call["expect"].get(check, [])
        if not isinstance(phrases, list) or not all(map(is_texts, phrases)):
            raise wrong(f'"{check}" must be a list, like ["11 बजे", "4729"].')
    saved = call["expect"].get("saved", [])
    if not isinstance(saved, list) or not all(isinstance(record, dict) for record in saved):
        raise wrong('"saved" must be a list of records, like [{"time": "11:00"}].')
    for step in call["steps"]:
        unknown = set(step) - {"say", "think_for_s", "silent_for_s", "after_hearing", "talk_over_after_s"}
        if unknown:
            raise wrong(f"unknown field(s) {sorted(unknown)} in a step.")
        if ("say" in step) == ("silent_for_s" in step):
            raise wrong('each step needs either "say" or "silent_for_s".')
        for field in ("think_for_s", "silent_for_s", "talk_over_after_s"):
            if not is_number(step.get(field, 0)):
                raise wrong(f'"{field}" must be a number of seconds without quotes.')
        if not is_texts(step.get("after_hearing", "x")):
            raise wrong('"after_hearing" must be a list, like ["नंबर", "number"].')
        if not is_texts(step.get("say", "x")):
            raise wrong('a "say" is empty.')
        for text in as_list(step.get("say", [])):
            check_tags(text)


# ---------------------------------------------------------------------------
# The caller's voice
# ---------------------------------------------------------------------------

def tidy(pcm: bytes) -> bytes:
    """One caller clip: no quiet at the ends, and the same loudness for everyone."""
    levels = [loudness(f) for f in frames(pcm)]
    floor = max(levels) * 0.05
    loud = [i for i, level in enumerate(levels) if level > floor]
    pcm = pcm[loud[0] * FRAME * 2:(loud[-1] + 1) * FRAME * 2]
    voiced = [level for level in levels if level > floor]
    gain = CALLER_LEVEL / (sum(voiced) / len(voiced))
    return array.array("h", [max(-32768, min(32767, int(s * gain))) for s in array.array("h", pcm)]).tobytes()


def line_noise(level: float, seconds: float = 20) -> bytes:
    """A low rumble, the same on every run."""
    rng, value, out = random.Random(7), 0.0, []
    for _ in range(int(RATE * seconds)):
        value = 0.9 * value + rng.gauss(0, 1)
        out.append(value)
    scale = level / (sum(v * v for v in out) / len(out)) ** 0.5
    return array.array("h", [max(-32768, min(32767, int(v * scale))) for v in out]).tobytes()


def mix(a: bytes, b: bytes) -> bytes:
    pairs = map(operator.add, array.array("h", a), array.array("h", b))
    return array.array("h", [max(-32768, min(32767, s)) for s in pairs]).tobytes()


def clip_texts(data: dict) -> list[tuple[str, str]]:
    """Every (text, voice) the callers say, each once."""
    return list(dict.fromkeys((text, call["voice"]) for call in data["calls"] for step in call["steps"]
                              for text in as_list(step.get("say", []))))


def make_clips(data: dict, voice: Voice) -> dict[tuple[str, str], bytes]:
    return {(text, who): tidy(voice.say(text, who, data["language"])) for text, who in clip_texts(data)}


def step_sound(step: dict, who: str, clips: dict) -> bytes:
    """A caller line. A "say" in parts has an exact silence between them."""
    gap = bytes(int(step.get("think_for_s", 0.5) / TICK) * FRAME * 2)
    return gap.join(b"".join(frames(clips[text, who])) for text in as_list(step["say"]))


# ---------------------------------------------------------------------------
# One call, in real time
# ---------------------------------------------------------------------------

@dataclass
class Turn:
    """What the caller did, and what the agent did next. Times are ticks since the call began."""
    step: dict | None  # None: the agent's greeting
    begin: int = 0
    end: int = 0  # the caller's last sound
    agent_start: int | None = None
    agent_end: int = 0
    overlap: int = 0  # ticks the agent spoke during the caller's line
    cut_off: bool = False  # the next caller line was spoken over this answer
    kept_talking: int | None = None  # ticks the agent went on after the caller spoke over it
    text: str = ""
    agent_heard: str = ""  # what the agent says it heard, if it tells us


@dataclass
class CallRecord:
    call: dict
    turns: list[Turn] = field(default_factory=list)
    saved: list[tuple[int, dict]] = field(default_factory=list)
    trouble: str = ""  # why the call stopped early
    late: float = 0.0  # how far this computer fell behind real time
    caller: list[bytes] = field(default_factory=list)
    agent: list[bytes] = field(default_factory=list)


async def place_call(url: str, call: dict, data: dict, clips: dict) -> CallRecord:
    from websockets.asyncio.client import connect
    from websockets.exceptions import ConnectionClosed

    record, inbox = CallRecord(call), bytearray()
    state = {"tick": 0, "ended": False}
    async with connect(url, max_size=2 ** 24, open_timeout=10, ping_interval=None) as ws:
        async def receive() -> None:
            try:
                async for message in ws:
                    if isinstance(message, bytes):
                        inbox.extend(message)
                        continue
                    try:
                        event = json.loads(message)
                        if event["type"] == "saved":
                            event["record"].items()
                        elif event["type"] == "heard":
                            event["text"] + ""
                    except (ValueError, KeyError, TypeError, AttributeError):
                        state["unreadable"] = message[:80]
                        break
                    if event.get("type") == "clear":
                        inbox.clear()
                    elif event.get("type") == "saved":
                        record.saved.append((state["tick"], event["record"]))
                    elif event.get("type") == "heard":
                        record.turns[-1].agent_heard += (" " * bool(record.turns[-1].agent_heard)) + event["text"]
                    elif event.get("type") == "hangup":
                        break
            except ConnectionClosed:
                pass
            state["ended"] = True

        await ws.send(json.dumps({"type": "start", "call": call["id"], "today": data["today"], "sample_rate": RATE}))
        receiver = asyncio.create_task(receive())
        try:
            await talk(ws, record, inbox, state, data["limits"], clips)
            await ws.send(json.dumps({"type": "hangup"}))
        except ConnectionClosed:
            record.trouble = record.trouble or "the agent closed the call"
        finally:
            receiver.cancel()
    if "unreadable" in state:
        raise ValueError(f"The agent sent a message the tester can't read: {state['unreadable']}. "
                         "See \"Connect your own agent\" in README.md.")
    return record


async def talk(ws, record: CallRecord, inbox: bytearray, state: dict, limits: dict, clips: dict) -> None:
    """The caller's side: send 20 ms, play 20 ms, and decide when to speak, 50 times a second."""
    call, silence = record.call, bytes(FRAME * 2)
    noise = frames(line_noise(call["noise"])) if call.get("noise") else []
    steps = list(call["steps"])
    turn = Turn(None)
    record.turns.append(turn)
    speech: list[bytes] = []  # what is left of the caller's line
    old_voice = False  # the agent is still on the answer the caller talked over
    last_sound, noise_at, over_since = -PAUSE, 0, None
    started = time.monotonic()
    for tick in range(50 * 60 * 5):  # no test call is longer than 5 minutes
        state["tick"] = tick
        wait = started + tick * TICK - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)
        else:
            record.late = max(record.late, -wait)
            await asyncio.sleep(0)

        # The caller's 20 ms.
        speaking = bool(speech)
        frame = speech.pop(0) if speech else silence
        if noise:
            frame = mix(frame, noise[noise_at % len(noise)])
            noise_at += 1
        await ws.send(frame)
        if speaking and not speech:
            turn.end = tick

        # The agent's 20 ms.
        heard = bytes(inbox[:FRAME * 2]).ljust(FRAME * 2, b"\0")
        del inbox[:FRAME * 2]
        record.caller.append(frame)
        record.agent.append(heard)
        if loudness(heard) > AUDIBLE:
            last_sound = tick
            if old_voice or (speaking and turn.kept_talking is not None):  # also when it goes on after a short pause
                turn.kept_talking = tick - turn.begin
            elif speaking:
                turn.overlap += 1
            else:
                turn.agent_start = tick if turn.agent_start is None else turn.agent_start
                turn.agent_end = tick
        quiet = tick - last_sound
        old_voice = old_voice and quiet < 15
        if speech:
            continue

        # Whose turn is it?
        step = steps[0] if steps else None
        finished = turn.agent_start is not None and quiet >= PAUSE and not inbox
        talk_over = (step or {}).get("talk_over_after_s")
        if (talk_over is not None and turn.agent_start is not None and quiet == 0
                and tick - turn.agent_start >= talk_over / TICK):
            turn.cut_off = old_voice = True
        elif not finished:
            if state["ended"] and not inbox:
                record.trouble = "the agent hung up early"
                return
            patience = (turn.step or {}).get("silent_for_s", limits["give_up_after_s"])
            if turn.agent_start is None and tick - turn.end > patience / TICK:
                record.trouble = "the agent said nothing"
                return
            if turn.agent_start is not None and tick - turn.agent_start > LONGEST_ANSWER:
                record.trouble = "one answer was longer than 25 seconds"
                return
            continue
        if step is None:
            over_since = over_since or tick
            if tick - over_since > 25:  # half a second more, for a booking that is reported late
                return
            continue
        steps.pop(0)
        turn = Turn(step, begin=tick, end=tick)
        record.turns.append(turn)
        if "say" in step:
            speech = [silence] * 15 * bool(noise) + frames(step_sound(step, call["voice"], clips))
            noise_at = 0  # the same noise under the same words on every run
    record.trouble = "the call was longer than 5 minutes"


# ---------------------------------------------------------------------------
# Pass or fail: facts only
# ---------------------------------------------------------------------------

@dataclass
class Check:
    name: str
    passed: bool
    found: str


def judge(record: CallRecord, limits: dict) -> list[Check]:
    """Every check this call has. Each compares something measured with something written in the calls file."""
    call, turns, checks = record.call, record.turns, []
    expect = call["expect"]

    def check(name: str, passed: bool, found: str) -> None:
        checks.append(Check(name, passed, found))

    done = len(turns) - 1
    check("Call reached the end", not record.trouble and done == len(call["steps"]),
          f"{record.trouble} after step {done} of {len(call['steps'])}" if record.trouble else "yes")

    delays = [(t.agent_start - t.end) * TICK for t in turns if t.agent_start is not None and t.step and "say" in t.step]
    if delays:
        check(f"Answers within {limits['answer_within_s']:g} s", max(delays) <= limits["answer_within_s"],
              f"slowest {max(delays):.1f} s")
    spoken = [t for t in turns if t.step and "say" in t.step]
    overlap = max((t.overlap for t in spoken), default=0) * TICK
    check("Lets the caller finish", overlap <= 0.1, f"spoke over the caller for {overlap:.1f} s" if overlap > 0.1 else "yes")
    for before, turn in zip(turns, turns[1:]):
        if "talk_over_after_s" in turn.step:
            stop = (turn.kept_talking or 0) * TICK
            check(f"Stops within {limits['stop_talking_within_s']:g} s when talked over",
                  before.cut_off and stop <= limits["stop_talking_within_s"],
                  f"stopped after {stop:.1f} s" if before.cut_off else
                  "the agent had finished already; use a smaller talk_over_after_s")
        if "silent_for_s" in turn.step:
            check("Speaks up when the caller is silent", turn.agent_start is not None,
                  f"after {(turn.agent_start - turn.end) * TICK:.1f} s" if turn.agent_start is not None
                  else f"nothing for {turn.step['silent_for_s']:g} s")
        wanted = as_list(turn.step.get("after_hearing", []))
        if wanted and not before.cut_off:
            check(f"Says {' or '.join(wanted)} before step {turns.index(turn)}",
                  any(contains(before.text, w) for w in wanted), f"heard: {before.text or 'nothing'}")

    all_text = " / ".join(t.text for t in turns if t.text)
    for phrases in map(as_list, expect.get("agent_says", [])):
        said = any(contains(all_text, p) for p in phrases)
        check(f"Says {' or '.join(phrases)}", said, "yes" if said else f"heard: {all_text or 'nothing'}")
    for phrases in map(as_list, expect.get("agent_never_says", [])):
        check(f"Never says {' or '.join(phrases)}", not any(contains(all_text, p) for p in phrases), f"heard: {all_text or 'nothing'}")
    for phrases in map(as_list, expect.get("only_at_the_end", [])):
        early = [t.text for t in (turns[:-1] if done == len(call["steps"]) else turns) if any(contains(t.text, p) for p in phrases)]
        last = done == len(call["steps"]) and any(contains(turns[-1].text, p) for p in phrases)
        check(f"Says {' or '.join(phrases)} only at the end", last and not early,
              f"too early: {early[0]}" if early else "yes" if last else f"last answer: {turns[-1].text or 'nothing'}")

    if expect["saved"] is not None:
        got = [{k: str(v) for k, v in row.items()} for _, row in record.saved]
        same = len(got) == len(expect["saved"]) and all(
            all(row.get(k) == v for k, v in want.items()) for want, row in zip(expect["saved"], got))
        show = lambda rows: "; ".join(", ".join(f"{k} {v}" for k, v in row.items()) for row in rows) or "nothing"  # noqa: E731
        check(f"Saves {show(expect['saved'])}", same, f"saved {show(got)}")
        agreed = turns[-1].end if done == len(call["steps"]) else 10 ** 9
        if got:
            check("Saves only after the caller's last line", all(tick >= agreed for tick, _ in record.saved),
                  "yes" if all(tick >= agreed for tick, _ in record.saved) else "saved before it")
    return checks


# ---------------------------------------------------------------------------
# A whole test: place the calls, write down what was said, judge
# ---------------------------------------------------------------------------

@dataclass
class Result:
    record: CallRecord
    checks: list[Check]

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    @property
    def slowest(self) -> float | None:
        delays = [(t.agent_start - t.end) * TICK for t in self.record.turns
                  if t.agent_start is not None and t.step and "say" in t.step]
        return max(delays) if delays else None


def write_down(record: CallRecord, ears: Ears, language: str) -> None:
    """What the agent said, from the sound alone."""
    for turn in record.turns:
        if turn.agent_start is not None and not turn.cut_off:
            turn.text = ears.hear(b"".join(record.agent[turn.agent_start:turn.agent_end + 1]), language)


async def test_calls(url: str, jobs: list[dict], data: dict, clips: dict, ears: Ears, parallel: int,
                     agent: SampleAgent | None, tell) -> list[Result]:
    """Place every call. The results come back in the order of the jobs."""
    places = asyncio.Semaphore(parallel)

    async def one(call: dict) -> Result:
        async with places:
            for attempt in (1, 2):
                try:
                    record = await place_call(url, call, data, clips)
                except (OSError, asyncio.TimeoutError) as err:
                    raise nobody(url, err) from None
                except Exception as err:
                    if type(err).__module__.startswith("websockets"):
                        raise ValueError(f"The program at {url} refused the call: {err}") from None
                    raise
                if agent and agent.problem:
                    raise agent.problem
                if record.late < 0.4:
                    break
                if attempt == 2:
                    raise ValueError(f"This computer fell {record.late:.1f} s behind during '{call['id']}', so its times "
                                     "can't be trusted. Close other programs, or use a smaller --parallel.")
            await asyncio.to_thread(write_down, record, ears, data["language"])
            result = Result(record, judge(record, data["limits"]))
            tell(result)
            return result

    tasks = [asyncio.create_task(one(call)) for call in jobs]
    try:
        return await asyncio.gather(*tasks)
    finally:
        for task in tasks:
            task.cancel()


def plan(data: dict, repeat: int, store: Store, sample: bool) -> tuple[int, float, float]:
    """(Timbre 3 characters, seconds for Prisma, seconds of calls): an estimate, on the high side."""
    characters = sum(len(text) for text, who in clip_texts(data) if not store.get(Voice.name(text, who, data["language"])))
    caller = answers = pauses = 0.0
    for call in data["calls"]:
        for step in call["steps"]:
            caller += sum(len(text) * 0.085 + 0.4 for text in as_list(step.get("say", [])))
            pauses += step.get("silent_for_s", 0)
        answers += 5.0 * (len(call["steps"]) + 1)
    heard = answers * repeat
    if sample:
        from sample_agent import LANGUAGE, VOICE

        characters += sum(len(t) for t in LINES.values() if not store.get(Voice.name(t, VOICE, LANGUAGE)))
        read_backs = repeat * sum(1 + (call["id"] == "changes_mind") for call in data["calls"])
        characters += 80 * read_backs
        heard = min(heard, 30 + 8 * read_backs)  # its fixed sentences are written down only once
    turns = sum(len(call["steps"]) + 1 for call in data["calls"])
    return characters, heard + caller * sample * repeat, (caller + answers + pauses + 2.5 * turns) * repeat


def check_limits(characters: int, seconds: float, args) -> None:
    if characters > args.max_characters:
        raise ValueError(f"This needs about {characters} Timbre 3 characters, more than the limit of {args.max_characters}. "
                         "Nothing was sent. Use --only to test fewer calls, or raise --max-characters.")
    if seconds > args.max_minutes * 60:
        raise ValueError(f"This needs about {seconds / 60:.1f} minutes of Prisma audio, more than the limit of "
                         f"{args.max_minutes:g}. Nothing was sent. Use --only to test fewer calls, or raise --max-minutes.")


def show_plan(data: dict, args, sample: bool, store: Store) -> None:
    characters, seconds, duration = plan(data, args.repeat, store, sample)
    n = len(data["calls"]) * args.repeat
    print(f"Plan: {n} call(s), about {duration / 60:.0f} minute(s) of calls. Timbre 3: up to about {characters} characters. "
          f"Prisma: up to about {seconds / 60:.1f} minutes of audio.")
    if not sample:
        print("What your own agent spends during these calls is not included.")
    check_limits(characters, seconds, args)


# ---------------------------------------------------------------------------
# The report
# ---------------------------------------------------------------------------

def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def save_results(results: list[Result], data: dict, out: Path, agent_name: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    calls = out / "calls"
    calls.mkdir(exist_ok=True)
    listing = out / "results.json"
    if listing.exists():  # recordings of the run before this one
        for row in json.loads(listing.read_text(encoding="utf-8")).get("calls", []):
            (calls / Path(row["recording"]).name).unlink(missing_ok=True)
    groups: dict[str, list[Result]] = {}
    for result in results:
        groups.setdefault(result.record.call["id"], []).append(result)
    rows = []
    for name, group in groups.items():
        for n, result in enumerate(group, 1):
            record, file = result.record, f"{name}-{n}.wav"
            both = array.array("h", bytes(len(record.caller) * FRAME * 4))
            both[0::2] = array.array("h", b"".join(record.caller))  # left: the caller
            both[1::2] = array.array("h", b"".join(record.agent))  # right: the agent
            (calls / file).write_bytes(wav_bytes(both.tobytes(), channels=2))
            rows.append({"call": name, "try": n, "passed": result.passed, "recording": f"calls/{file}",
                         "slowest_answer_s": round(result.slowest, 2) if result.slowest is not None else None,
                         "saved": [row for _, row in record.saved],
                         "checks": [{"check": c.name, "passed": c.passed, "found": c.found} for c in result.checks],
                         "turns": [{"caller": as_list(t.step["say"]) if t.step and "say" in t.step else None,
                                    "agent_heard": t.agent_heard, "agent": t.text, "cut_off": t.cut_off} for t in record.turns]})
    good = all(r.passed for r in results)
    listing.write_text(json.dumps({"passed": good, "agent": agent_name, "today": data["today"], "limits": data["limits"],
                                   "calls": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "report.md").write_text(report(groups, data, agent_name, good), encoding="utf-8")


def verdict(group: list[Result]) -> str:
    passed = sum(r.passed for r in group)
    if passed == len(group):
        return "PASS"
    return "FAIL" if not passed else f"UNSTEADY ({passed} of {len(group)} passed)"


def report(groups: dict[str, list[Result]], data: dict, agent_name: str, good: bool) -> str:
    bad = [name for name, group in groups.items() if verdict(group) != "PASS"]
    tries = len(next(iter(groups.values())))
    lines = ["# Voice agent test report", "",
             f"**{'PASS' if good else 'FAIL'}: {len(groups) - len(bad)} of {len(groups)} test calls passed.** "
             f"Agent: {agent_name}. Each call was placed {tries} time(s).", "",
             "| Call | Result | Slowest answer | Failed checks |", "|---|---|---|---|"]
    for name, group in groups.items():
        times = [r.slowest for r in group if r.slowest is not None]
        span = "-" if not times else f"{min(times):.1f} s" if max(times) - min(times) < 0.05 else f"{min(times):.1f} to {max(times):.1f} s"
        failed = list(dict.fromkeys(c.name for r in group for c in r.checks if not c.passed))
        lines.append(f"| {cell(group[0].record.call['title'])} (`{name}`) | {verdict(group)} | {span} | {cell('; '.join(failed)) or '-'} |")
    lines += ["", "## How steady the result is", ""]
    if tries == 1:
        lines.append("Each call was placed once, so this report can't say how much the result varies. "
                     "Use `--repeat 3` to find out.")
    else:
        shaky = [name for name, group in groups.items() if verdict(group).startswith("UNSTEADY")]
        lines.append(f"These calls did not get the same result every time: {', '.join(shaky)}. Treat them as failed." if shaky
                     else f"Every call got the same result all {tries} times.")
    for name in [*bad, *(n for n in groups if n not in bad)]:
        for n, result in enumerate(groups[name], 1):
            lines += ["", f"## {result.record.call['title']}{f', try {n}' if tries > 1 else ''}: {'PASS' if result.passed else 'FAIL'}",
                      "", f"Recording: `calls/{name}-{n}.wav` (caller left, agent right)", ""]
            for turn in result.record.turns:
                if turn.step:
                    lines.append(f"- **Caller:** {' ... '.join(as_list(turn.step['say'])) if 'say' in turn.step else '(silent)'}")
                if turn.agent_heard:
                    lines.append(f"  - The agent understood: {turn.agent_heard}")
                delay = (f" *({(turn.agent_start - turn.end) * TICK:.1f} s)*" if turn.agent_start is not None and turn.step else "")
                lines.append(f"- **Agent:** {turn.text or ('(stopped by the caller)' if turn.cut_off else '(nothing heard)')}{delay}")
            lines += ["", "| Check | Result | What was found |", "|---|---|---|"]
            lines += [f"| {cell(c.name)} | {'pass' if c.passed else '**FAIL**'} | {cell(c.found)} |" for c in result.checks]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def tell(result: Result) -> None:
    slow = f"slowest answer {result.slowest:.1f} s" if result.slowest is not None else "no answer"
    print(f"  {'PASS' if result.passed else 'FAIL'}  {result.record.call['id']:<16} "
          f"{len(result.record.caller) * TICK:>5.1f} s call, {slow}", flush=True)
    for c in result.checks:
        if not c.passed:
            print(f"          {c.name}: {c.found if len(c.found) < 160 else c.found[:70] + ' ... ' + c.found[-85:]}")


def check_address(url: str, mine: bool) -> None:
    parts = urlparse(url)
    if parts.scheme not in ("ws", "wss") or not parts.hostname:
        raise ValueError("--agent must be a WebSocket address, such as ws://127.0.0.1:8099.")
    if parts.hostname not in ("127.0.0.1", "localhost", "::1") and not mine:
        raise ValueError(f"{parts.hostname} is not this computer. Only test an agent you own or may test, on a test system: "
                         "the calls make real bookings there. If that is so, add --my-agent.")


def is_there(url: str) -> None:
    parts = urlparse(url)
    try:
        socket.create_connection((parts.hostname, parts.port or (443 if parts.scheme == "wss" else 80)), timeout=10).close()
    except OSError as err:
        raise nobody(url, err) from None


def nobody(url: str, err: Exception) -> ValueError:
    return ValueError(f"No voice agent answers at {url} ({err.__class__.__name__}). Start it first, and check the address.")


def run_calls(args) -> int:
    data = load_calls(args.calls, args.only)
    store = Store(CALLERS, CACHE)
    if args.agent:
        check_address(args.agent, args.my_agent)
    show_plan(data, args, sample=not args.agent, store=store)
    if args.command == "plan":
        print("Nothing was sent.")
        return 0
    if args.agent:
        is_there(args.agent)  # before anything is sent to Gnani
    purse = Purse(args.max_characters, args.max_minutes)
    voice = Voice(purse, store)
    clips = make_clips(data, voice)

    async def go() -> list[Result]:
        jobs = [call for call in data["calls"] for _ in range(args.repeat)]
        ears = Ears(purse, store, saved=True)
        if args.agent:
            return await test_calls(args.agent, jobs, data, clips, ears, args.parallel, None, tell)
        agent = SampleAgent(voice, Ears(purse, store, saved=False), args.fault)
        await asyncio.to_thread(agent.prepare)
        async with await agent.serve() as server:
            url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            return await test_calls(url, jobs, data, clips, ears, args.parallel, agent, tell)

    results = asyncio.run(go())
    name = args.agent or "the sample agent" + (f", broken on purpose ({args.fault})" if args.fault else "")
    save_results(results, data, args.out, name)
    good = sum(r.passed for r in results)
    print(f"{'PASS' if good == len(results) else 'FAIL'}: {good} of {len(results)} call(s) passed. "
          f"Report: {args.out / 'report.md'}. Characters: {purse.characters}. Prisma audio: {purse.seconds:.0f} s.")
    return 0 if good == len(results) else 1


def prove(args) -> int:
    """Every broken agent takes every call. A tester that lets one through is not worth much."""
    data = load_calls(HERE / "calls.json", [])
    store = Store(CALLERS, CACHE)
    purse = Purse(args.max_characters, args.max_minutes)
    voice, ears = Voice(purse, store), Ears(purse, store, saved=True)
    clips = make_clips(data, voice)
    faults = args.faults or list(FAULTS)
    versions = ["", *faults]
    print(f"Plan: {len(versions)} versions of the sample agent, {len(data['calls'])} calls each. Answers from an earlier "
          f"run are used again. It stops at {args.max_characters} characters or {args.max_minutes:g} minutes of Prisma audio.")
    table: dict[str, dict[str, Result]] = {}

    SampleAgent(voice, ears).prepare()

    async def go() -> None:
        places = asyncio.Semaphore(args.parallel)

        async def single(fault: str, call: dict) -> Result:
            async with places:
                while True:
                    agent = SampleAgent(voice, Ears(purse, store, saved=True), fault, remember=True)
                    async with await agent.serve() as server:
                        url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
                        result = (await test_calls(url, [call], data, clips, ears, 1, agent, lambda _: None))[0]
                    if not agent.ears.asked or DRY:  # the pretend Prisma has no queue
                        return result
                    # Many calls were waiting for Prisma, which made this agent slower than its fault does.
                    # Its answers are saved now, so the same call again shows the fault alone.

        async def one(fault: str) -> None:
            results = await asyncio.gather(*(single(fault, call) for call in data["calls"]))
            table[fault] = {r.record.call["id"]: r for r in results}
            failed = [r.record.call["id"] for r in results if not r.passed]
            print(f"  {fault or '(not broken)':<16} failed: {', '.join(failed) or 'none'}", flush=True)

        await one("")  # the healthy agent first: it fills the store the others use
        await asyncio.gather(*(one(fault) for fault in faults))

    asyncio.run(go())
    missed = [f for f in faults if any(table[f][c].passed for c in FAULTS[f][1])]
    healthy = all(r.passed for r in table[""].values())
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "proof.md").write_text(proof(table, missed, healthy), encoding="utf-8")
    ok = healthy and not missed
    print(f"{'PASS' if ok else 'FAIL'}: caught {len(faults) - len(missed)} of {len(faults)} broken agents; the working one "
          f"{'passed every call' if healthy else 'FAILED a call'}. Report: {args.out / 'proof.md'}. "
          f"Characters: {purse.characters}. Prisma audio: {purse.seconds:.0f} s.")
    return 0 if ok else 1


def proof(table: dict, missed: list[str], healthy: bool) -> str:
    calls, faults = list(table[""]), [f for f in FAULTS if f in table]
    lines = ["# Does the tester catch a broken agent?", "",
             f"Caught {len(faults) - len(missed)} of {len(faults)} broken versions. The working version "
             f"{'passed every call' if healthy else 'failed a call'}.", "",
             "| Version | What is wrong with it | " + " | ".join(f"`{c}`" for c in calls) + " |", "|---|---|" + "---|" * len(calls)]
    for name in ["", *faults]:
        lines.append(f"| {f'`{name}`' if name else 'Working'} | {FAULTS[name][0] if name else 'Nothing'} | "
                     + " | ".join("pass" if table[name][c].passed else "**FAIL**" for c in calls) + " |")
    lines += ["", "## What each broken version was caught on", "", "The first two failed checks of one call.", ""]
    for name in faults:
        call = FAULTS[name][1][0]
        for c in [c for c in table[name][call].checks if not c.passed][:2]:
            lines.append(f"- `{name}`, call `{call}`: {c.name}. Found: {c.found}")
    return "\n".join(lines) + "\n"


def make_callers(args) -> int:
    keep_sample(args.out, CALLERS, args.force)
    data = load_calls(args.calls, [])
    texts = clip_texts(data)
    check_limits(sum(len(t) for t, _ in texts), 0, args)
    args.out.mkdir(parents=True, exist_ok=True)
    for old in args.out.glob("*.wav"):
        if re.fullmatch(r"[0-9a-f]{16}\.wav", old.name):
            old.unlink()
    voice = Voice(Purse(args.max_characters, args.max_minutes), Store(args.out))
    for text, who in texts:
        sound = voice.say(text, who, data["language"], saved=False)
        print(f"  {voice.name(text, who, data['language'])}  {who:<9} {len(sound) / 2 / RATE:>4.1f} s  {text}")
    print(f"Saved {len(texts)} caller clip(s) to {args.out}. Characters: {voice.purse.characters}.")
    return 0


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # so Hindi can go into a file or a check's log on Windows too
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    commands = {"run": sub.add_parser("run", help="place the test calls and write the report"),
                "plan": sub.add_parser("plan", help="show what a run would send, without sending it"),
                "prove": sub.add_parser("prove", help="show that the tester catches broken versions of the sample agent"),
                "make-callers": sub.add_parser("make-callers", help="speak the callers' lines again with Timbre 3")}
    for name, p in commands.items():
        p.add_argument("--max-characters", type=int, default=3000, help="never send more Timbre 3 characters than this")
        p.add_argument("--max-minutes", type=float, default=3, help="never send more minutes of audio to Prisma than this")
        if name != "prove":
            p.add_argument("--calls", type=Path, default=HERE / "calls.json", help="the test calls")
        if name in ("run", "plan"):
            p.add_argument("--only", nargs="+", default=[], metavar="ID", help="test only these calls")
            p.add_argument("--repeat", type=int, default=1, help="place each call this many times")
            p.add_argument("--agent", default="", help="the WebSocket address of your own agent; without it, the sample agent")
            p.add_argument("--my-agent", action="store_true", help="you may test this agent, though it runs on another computer")
        if name == "run":
            p.add_argument("--fault", choices=list(FAULTS), default="", help="break the sample agent on purpose")
        if name == "prove":
            p.add_argument("--faults", nargs="+", choices=list(FAULTS), default=[], help="try only these broken versions")
        if name in ("run", "prove"):
            p.add_argument("--parallel", type=int, default=(36 if name == "prove" else 9 if DRY else 1),
                           help="calls at the same time")
        p.add_argument("--out", type=Path, default=CALLERS if name == "make-callers" else HERE / "out")
    commands["make-callers"].add_argument("--force", action="store_true", help="replace the clips that come with this cookbook")
    args = parser.parse_args()
    for name in ("repeat", "parallel"):
        if getattr(args, name, 1) < 1:
            raise ValueError(f"--{name} must be 1 or more.")
    if args.out.is_file():
        raise ValueError(f"{args.out} is a file. Give --out the name of a folder.")
    if getattr(args, "only", None):
        args.only = [i for part in args.only for i in part.split(",") if i]  # "a b" and "a,b" both work
    code = {"run": run_calls, "plan": run_calls, "prove": prove, "make-callers": make_callers}[args.command](args)
    sys.exit(code)


if __name__ == "__main__":
    try:
        run(main)
    except SystemExit as stop:
        if isinstance(stop.code, str):  # an error is not a failed test, so it gets its own exit code
            print(stop.code, file=sys.stderr)
            sys.exit(2)
        raise
