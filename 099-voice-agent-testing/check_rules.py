"""Checks of the tester's own rules: words, dates, pass or fail, limits, clean-up. No network, no key, about 10 seconds.

    python3 check_rules.py
"""

from __future__ import annotations

import asyncio
import copy
import datetime as dt
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace

import test_voice_agent as t
from gnani_speech import FRAME, Purse, Store, Voice
from hindi_text import contains, plain
from sample_agent import FAULTS, SampleAgent, understand

MONDAY = dt.date(2027, 1, 4)
LIMITS = t.DEFAULT_LIMITS


def stops(action, words: str) -> None:
    try:
        action()
    except ValueError as err:
        assert words in str(err), f"wrong message: {err}"
    else:
        raise AssertionError(f"nothing stopped it: {words}")


def check_words() -> None:
    for text, same in {
        "११ बजे।": "11 बजे", "11:00 बजे": "11 बजे", "ग्यारह बजे॥": "11 बजे", "साढ़े तीन बजे": "3:30 बजे", "3.30 बजे": "3:30 बजे",
        "पौने एक बजे": "12:45 बजे", "चार, सात, दो, नौ।": "4729", "47 29": "4729", "शून्य नौ आठ पाँच": "0985",
        "two five eight one.": "2581", "5 जनवरी, 11 बजे": "5 january 11 बजे", "पाँच January": "5 january",
        "four o’clock": "4 oclock", "four o clock": "4 oclock", "café": "cafe", "cafe\u0301": "cafe",
        "क\u094d\u200dया": "क\u094dया", "\u0958लम": "क\u093cलम", "twenty-seven January": "27 january",
    }.items():
        assert plain(text) == plain(same), f"{text!r} became {plain(text)!r}, not {plain(same)!r}"
    assert contains("गाड़ी नंबर 4729, बुक कर दूँ?", "चार सात दो नौ")
    assert not contains("गाड़ी नंबर 14729", "4729") and not contains("111 बजे", "11 बजे")
    assert not contains("0985", "985")


def check_dates() -> None:
    assert t.real_date("next tuesday", MONDAY) == "2027-01-05"
    assert t.real_date("next monday", MONDAY) == "2027-01-11"
    assert t.real_date("tomorrow", MONDAY) == "2027-01-05" and t.real_date("11:00", MONDAY) == "11:00"
    for said, want in {"27 January को दोपहर 3:30 बजे": ("2027-01-27", "15:30"), "मंगलवार नहीं, बुधवार 5 बजे": ("2027-01-06", "17:00"),
                       "Thursday को evening में four o clock": ("2027-01-07", "16:00"),
                       "थर्ज़्डै को इवनिंग में four o clock का स्लॉट": ("2027-01-07", "16:00"),
                       "थर्ज़्ड-डे को इवनिंग में 4:00 clock का स्लॉट": ("2027-01-07", "16:00"),
                       "ट्यूज़डे मॉर्निंग 10 बजे": ("2027-01-05", "10:00"), "संडे 11 बजे": ("2027-01-10", "11:00")}.items():
        got = understand(said, MONDAY)
        assert (got["date"].isoformat(), got["time"]) == want, (said, got)
    assert "date" not in understand("31 फरवरी", MONDAY)


def good_call() -> t.CallRecord:
    """A finished call that passes everything, as if it had just been placed."""
    call = {"id": "x", "title": "x", "voice": "Avinash", "steps": [{"say": "a", "after_hearing": ["किस दिन"]}, {"say": "हाँ"}],
            "expect": {"agent_says": ["11 बजे"], "agent_never_says": ["माफ़ कीजिए"], "only_at_the_end": [["बुक हो गया", "book हो गया"]],
                       "saved": [{"time": "11:00"}]}}
    turns = [t.Turn(None, agent_start=10, agent_end=60, text="किस दिन?"),
             t.Turn(call["steps"][0], begin=100, end=200, agent_start=250, agent_end=300, text="ग्यारह बजे?"),
             t.Turn(call["steps"][1], begin=400, end=450, agent_start=500, agent_end=520, text="Book हो गया।")]
    return t.CallRecord(call, turns, saved=[(505, {"time": "11:00", "extra": 1})])


def check_judging() -> None:
    assert all(c.passed for c in t.judge(good_call(), LIMITS)), [c for c in t.judge(good_call(), LIMITS) if not c.passed]

    def broken(change, *names: str) -> None:
        """The change must fail these checks and no others."""
        record = good_call()
        change(record)
        failed = [c.name for c in t.judge(record, LIMITS) if not c.passed]
        assert len(failed) == len(names) and all(any(n in f for f in failed) for n in names), (names, failed)

    broken(lambda r: setattr(r.turns[1], "agent_start", 401), "Answers within")
    broken(lambda r: setattr(r.turns[1], "overlap", 10), "Lets the caller finish")
    broken(lambda r: setattr(r.turns[0], "text", "नमस्ते"), "before step 1")
    broken(lambda r: setattr(r.turns[1], "text", "दस बजे?"), "Says 11 बजे")
    broken(lambda r: setattr(r.turns[1], "text", "11 बजे बुक हो गया"), "only at the end")
    broken(lambda r: setattr(r.turns[1], "text", "11 बजे, माफ़ कीजिए"), "Never says")
    broken(lambda r: r.saved.clear(), "Saves time 11:00")
    broken(lambda r: r.saved.append((506, {"time": "11:00"})), "Saves time 11:00")
    broken(lambda r: r.saved.__setitem__(0, (505, {"time": "12:00"})), "Saves time 11:00")
    broken(lambda r: r.saved.__setitem__(0, (449, {"time": "11:00"})), "only after the caller's last line")
    broken(lambda r: setattr(r, "trouble", "the agent hung up early"), "Call reached the end")
    record = good_call()  # a caller who talks over the agent
    record.call["steps"][0].update(talk_over_after_s=1)
    record.turns[0].cut_off, record.turns[1].kept_talking = True, 20
    assert all(c.passed for c in t.judge(record, LIMITS))
    record.turns[1].kept_talking = 80  # ticks: 1.6 s
    assert [c.name for c in t.judge(record, LIMITS) if not c.passed] == ["Stops within 1 s when talked over"]


def check_files() -> None:
    data = json.loads((t.HERE / "calls.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "my.json"

        def tried(change) -> None:
            mine = copy.deepcopy(data)
            change(mine)
            file.write_text(json.dumps(mine), encoding="utf-8")
            t.load_calls(file, [])

        tried(lambda d: None)
        stops(lambda: tried(lambda d: d["calls"][0].update(voice="Chetna")), "not a voice")
        stops(lambda: tried(lambda d: d["calls"][0]["expect"].update(agent_say=["x"])), "unknown check")
        stops(lambda: tried(lambda d: d["calls"][0]["steps"][0].update(talk_over=1)), "unknown field")
        stops(lambda: tried(lambda d: d["calls"][0]["steps"][0].update(silent_for_s=5)), "each step needs either")
        stops(lambda: tried(lambda d: d["calls"][0]["steps"][0].update(say="<" + "wisper> हाँ")), "Unknown audio tag")
        stops(lambda: tried(lambda d: d["calls"][1].update(id="normal")), "its own id")
        stops(lambda: tried(lambda d: d["limits"].update(anser_within_s=1)), "Unknown limit")
        stops(lambda: t.load_calls(t.HERE / "calls.json", ["nomral"]), "No call named")
        # A value of the wrong kind would check nothing, or stop the test in the middle.
        for check in ("agent_says", "agent_never_says", "only_at_the_end"):
            stops(lambda check=check: tried(lambda d: d["calls"][0]["expect"].update({check: "4729"})), "must be a list")
        stops(lambda: tried(lambda d: d["calls"][0]["expect"].update(saved={"time": "11:00"})), "must be a list of records")
        stops(lambda: tried(lambda d: d["calls"][0].update(nosie=400)), "unknown field")
        stops(lambda: tried(lambda d: d["calls"][0].update(noise="400")), "must be a number")
        stops(lambda: tried(lambda d: d["calls"][0]["steps"][0].update(think_for_s="0.5")), "must be a number")
        stops(lambda: tried(lambda d: d["limits"].update(answer_within_s="4")), "must be a number")
        stops(lambda: tried(lambda d: d.update(limit={})), "Unknown setting")
        stops(lambda: tried(lambda d: d.update(calls={})), "same shape")

        # A second run removes the recordings of the first, and nothing else.
        record = good_call()
        record.caller = record.agent = [bytes(FRAME * 2)] * 5
        out, settings = Path(folder) / "out", {"today": "2027-01-04", "limits": LIMITS}
        results = [t.Result(record, t.judge(record, LIMITS))]
        t.save_results(results * 3, settings, out, "x")
        (out / "calls" / "mine.wav").write_bytes(b"x")
        t.save_results(results, settings, out, "x")
        assert sorted(p.name for p in (out / "calls").iterdir()) == ["mine.wav", "x-1.wav"]

        # A repeat with mixed results is not a pass.
        bad = t.Result(record, [t.Check("Answers within 1 s", False, "slowest 2.0 s")])
        t.save_results([*results, bad], settings, out, "x")
        text = (out / "report.md").read_text(encoding="utf-8")
        assert "UNSTEADY (1 of 2 passed)" in text and "**FAIL: 0 of 1" in text


def check_spending() -> None:
    purse = Purse(10, 1)
    purse.spend(characters=10, seconds=60)
    stops(lambda: purse.spend(characters=1), "limit of 10 Timbre 3 characters")
    stops(lambda: purse.spend(seconds=1), "limit of 1 minutes of Prisma audio")
    args = SimpleNamespace(max_characters=100, max_minutes=1)
    stops(lambda: t.check_limits(101, 0, args), "Nothing was sent")
    stops(lambda: t.check_limits(0, 61, args), "Nothing was sent")
    names = {Voice.name(*key) for key in (("a", "Avinash", "hi-IN"), ("a", "Shivani", "hi-IN"), ("a", "Avinash", "en-IN"), ("b", "Avinash", "hi-IN"))}
    assert len(names) == 4, "a changed text, voice or language must not reuse a clip"


def check_addresses() -> None:
    t.check_address("ws://127.0.0.1:8099", False)
    stops(lambda: t.check_address("http://127.0.0.1:8099", False), "must be a WebSocket address")
    stops(lambda: t.check_address("wss://agent.example.com", False), "is not this computer")
    t.check_address("wss://agent.example.com", True)

    async def outsiders() -> None:
        from websockets.asyncio.client import connect
        from websockets.exceptions import InvalidStatus

        server = await SampleAgent(None, None).serve()
        port = server.sockets[0].getsockname()[1]
        for extra in ({"origin": "https://example.com"}, {"additional_headers": {"Host": "example.com"}}):
            try:
                async with connect(f"ws://127.0.0.1:{port}", **extra):
                    raise AssertionError(f"the sample agent let in {extra}")
            except InvalidStatus as err:
                assert err.response.status_code == 403
        server.close()

    async def babbler() -> None:
        from websockets.asyncio.server import serve

        async def call(ws) -> None:
            await ws.send('{"type": "saved"}')  # no record
            await ws.wait_closed()

        async with serve(call, "127.0.0.1", 0) as server:
            await t.place_call(f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}", good_call().call,
                               {"today": "2027-01-04", "limits": LIMITS}, {})

    asyncio.run(outsiders())
    stops(lambda: asyncio.run(babbler()), "can't read")


def main() -> None:
    calls = {call["id"] for call in json.loads((t.HERE / "calls.json").read_text(encoding="utf-8"))["calls"]}
    assert all(set(expected) <= calls for _, expected in FAULTS.values())
    checks = [check_words, check_dates, check_judging, check_files, check_spending, check_addresses]
    for check in checks:
        check()
        print(f"  ok  {check.__name__[6:]}")
    print(f"All {len(checks)} groups of checks passed.")


if __name__ == "__main__":
    main()
