"""Check the rules of extract_promises.py, free and offline. Run it after you change a word list or a rule.

    python dry_run.py check_rules.py

1. Reads every line in check_phrases.json and checks that only the clear promises reach crm_import.csv.
2. Checks that private numbers are hidden, also when one is split over two turns.
3. Checks odd recordings: the same talk on both sides, one silent side, empty files.
4. Pretends that the connection or Evon fails, and checks that no earlier result and no paid job is lost.

Nothing is sent anywhere: Prisma and Evon are replaced by small pretend versions below.
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import os
import re
import sys
import tempfile
import wave
from array import array
from datetime import date
from pathlib import Path

import extract_promises as x

HERE = Path(__file__).resolve().parent
FAILED: list[str] = []


def check(name: str, ok: bool, detail="") -> bool:
    if not ok:
        FAILED.append(name)
        print(f"  FAILED  {name}  {detail}")
    return ok


# ---------------------------------------------------------------------------
# 1. What customers say
# ---------------------------------------------------------------------------

def phrases() -> None:
    lines = x.load_json(HERE / "check_phrases.json")["phrases"]
    good = 0
    for line in lines:
        called = line.get("call_date", "2026-12-14")
        talk = line["talk"] if line["talk"][0].startswith("agent: ") else ["agent: आपकी EMI बाकी है।", *line["talk"]]
        turns = [{"speaker": who, "time": "00:05", "text": text} for who, text in (t.split(": ", 1) for t in talk)]
        turns = x.hide_turns(turns)
        # The worst case: Evon calls every sentence with an amount a firm promise. The rules have to stop the wrong ones.
        said = [(i, s.strip()) for i, t in enumerate(turns, 1) if t["speaker"] == "customer" for s in re.split(r"(?<=[।.?])\s+", t["text"])]
        number, quote = next(((i, s) for i, s in said if x.find_amounts(x.fold(s))), said[0])
        answer = {"promises": [{"turn": number, "quote": quote, "amount": None, "date": None, "firm": True}]}
        record = x.read_call({"id": "check", "loan_ref": "-", "call_date": called, "called": date.fromisoformat(called), "amount_due": 50000}, turns, answer)
        rows = [] if record["needs_person"] else [f"{p['amount']} {p['date']}" for p in record["promises"]]
        wanted = [line["expect"]] if line["expect"][0].isdigit() else []
        flagged = line["expect"] not in x.FLAGS or line["expect"] in record["flags"]
        good += check(" / ".join(line["talk"]), rows == wanted and flagged, f"wanted {line['expect']}, got {rows or record['why_a_person']}")
    print(f"Phrases: {good} of {len(lines)} right")

    # Evon marks a flag, but its words are not in the call: a person must still see it.
    turns = [{"speaker": "agent", "time": "00:00", "text": "आपकी EMI बाकी है।"}, {"speaker": "customer", "time": "00:05", "text": "मैं कल पाँच हज़ार दे दूँगा।"}]
    call = {"id": "check", "loan_ref": "-", "call_date": "2026-12-14", "called": date(2026, 12, 14), "amount_due": 20000}
    marks = [{"dispute": "the amount is not right"}, {"no_contact": True}, {"someone_else": "आपकी EMI बाकी है"}, "not a list of flags", {"dispute": None}]
    for flags in marks:
        answer = {"promises": [{"turn": 2, "quote": turns[1]["text"], "amount": None, "date": None, "firm": True}], "flags": flags}
        record = x.read_call(call, [dict(t) for t in turns], answer)
        check(f"Evon's flags {flags}", record["needs_person"] is (flags != {"dispute": None}), record["why_a_person"])
    print(f"Evon's flags: checked {len(marks)}")


# ---------------------------------------------------------------------------
# 2. Private numbers
# ---------------------------------------------------------------------------

def private_numbers() -> None:
    hide = ["+91 98765 43210", "098765 43210", "98765, 43210", "98765-43210", "98 76 54 32 10", "1234 5678 9012", "1234 5678 901", "ABCDE1234F",
            "नौ आठ सात छह पाँच चार तीन दो एक शून्य", "nine eight seven six five, four three two one zero", "नौ आठ, सात डबल पाँच, चार तीन दो एक शून्य",
            "नाइन एट सेवन सिक्स फाइव फोर थ्री टू वन ज़ीरो", "डबल नाइन एट सेवन सिक्स फाइव फोर थ्री टू वन", "ट्रिपल नाइन एट सेवन सिक्स फाइव फोर थ्री टू",
            "98765 और उसके बाद 43210", "98765 okay 43210", "98765 उम्म 43210", "नाइन एट सेवन सिक्स पाँच चार तीन दो एक शून्य", "98765o4321",
            "nau aath saat chhe paanch chaar teen do ek zero"]
    keep = ["8,400 रुपये", "5000 रुपये 10 जनवरी 2027", "1,20,000", "5000 6000", "2026-12-18 को 5000", "पाँच तारीख को पाँच हज़ार"]
    for text in hide:
        check(f"hide {text}", not re.search(r"\d{3}|सात|सेवन|saat|seven", x.hide_numbers(f"मेरा नंबर {text} है।")), x.hide_numbers(text))
    for text in keep:
        check(f"keep {text}", x.hide_numbers(text) == text, x.hide_numbers(text))
    talk = [("customer", "मेरा नंबर 98765"), ("agent", "जी, 98765"), ("customer", "हाँ, 43210 है।"), ("agent", "43210, ठीक है।")]
    hidden = " ".join(t["text"] for t in x.hide_turns([{"speaker": who, "text": text} for who, text in talk]))
    check("a number split over two turns", not re.search(r"\d", hidden), hidden)
    print(f"Private numbers: {len(hide) + 1} kinds hidden, {len(keep)} amounts and dates left alone")


# ---------------------------------------------------------------------------
# 3. Odd recordings
# ---------------------------------------------------------------------------

def save_wav(path: Path, *sides: array) -> None:
    both = array("h", bytes(2 * len(sides) * len(sides[0])))
    for i, side in enumerate(sides):
        both[i::len(sides)] = side
    with wave.open(str(path), "wb") as w:
        w.setnchannels(len(sides))
        w.setsampwidth(2)
        w.setframerate(8000)
        w.writeframes(both.tobytes())


def recordings(tmp: Path) -> None:
    with wave.open(str(HERE / "sample_calls" / "ptp_03.wav")) as w:  # two people on one channel
        talk = array("h", w.readframes(w.getnframes()))
    quiet = array("h", bytes(2 * len(talk)))
    late = array("h", [0] * 1600 + [int(v * 0.3) for v in talk[:-1600]])
    for name, sides, wanted in (("same on both sides", (talk, talk), "same talk"), ("a quieter, later copy", (talk, late), "same talk"),
                                ("left side silent", (quiet, talk), "silent"), ("right side silent", (talk, quiet), "silent")):
        save_wav(tmp / "odd.wav", *sides)
        check(name, wanted in str(x.not_one_each(tmp / "odd.wav")[0]))
    for name in ("ptp_01", "ptp_02"):
        check(f"{name} has one person per side", x.not_one_each(HERE / "sample_calls" / f"{name}.wav")[0] is None)

    def side(role: str, start: float, end: float, text: str) -> dict:
        return {"role": role, "segments": [{"start_time": start, "end_time": end, "text": text}]}
    line = "तो आप शुक्रवार को पाँच हज़ार भर देंगे"
    for name, start, wanted in (("the agent's words on the customer's side", 2.2, True), ("the customer says it later", 9.0, False)):
        call = {"mixed": False}
        x.to_turns(call, [side("agent", 2.0, 5.0, line), side("customer", start, start + 3, line + "। जी।")])
        check(name, call["echo"] is wanted)

    save_wav(tmp / "no_sound.wav", array("h"))
    (tmp / "zero.wav").write_bytes(b"")
    (tmp / "fake.wav").write_bytes(b"not a recording")
    for name, wanted in (("zero", "is empty"), ("no_sound", "no sound"), ("fake", "not a WAV")):
        try:
            x.load_calls(call_list(tmp, [name]))
            message = "no error"
        except ValueError as err:
            message = str(err)
        check(f"{name}.wav gives a clear message", wanted in message, message)
    print("Odd recordings: checked 11")


# ---------------------------------------------------------------------------
# 4. Runs that fail half way
# ---------------------------------------------------------------------------

def call_list(tmp: Path, names: list[str]) -> Path:
    path = tmp / "calls.json"
    path.write_text(json.dumps({"recordings": ".", "calls": [
        {"id": n, "audio": f"{n}.wav", "language_code": "hi-IN", "call_date": "2026-12-14", "loan_ref": n, "amount_due": 9000} for n in names]}), encoding="utf-8")
    return path


class Pretend:
    """Prisma and Evon, without a network. Prisma can go offline after some requests, and Evon after some calls."""

    def __init__(self):
        self.started, self.jobs, self.requests, self.answers = [], {}, 0, 0
        self.offline_after = self.evon_stops_after = 10_000

    def prisma(self, method, url, key, files=None, **_):
        self.requests += 1
        if self.requests > self.offline_after:
            raise ValueError("Could not reach Prisma: ConnectionError. Check your internet connection.")
        job = url.split("/jobs/")[-1].split("/")[0]
        if method == "post" and not url.endswith("/start"):
            self.jobs[f"j{len(self.jobs)}"] = files[1][1][0]
            return {"job_id": f"j{len(self.jobs) - 1}"}
        if url.endswith("/start"):
            self.started.append(self.jobs[job])
            return {}
        if url.startswith("transcript/"):
            text = "मैं कल पाँच हज़ार दे दूँगा।" if "customer" in url else "आपकी EMI बाकी है।"
            return {"segments": [{"start_time": 3 * ("customer" in url), "end_time": 3 * ("customer" in url) + 2, "text": text}]}
        if url.endswith("/files"):
            return {"data": [{"status": "COMPLETED", "transcript_url": f"transcript/{self.jobs[job]}"}]}
        return {"status": "COMPLETED" if self.jobs[job] in self.started else "CREATED"}

    def ask_about(self, llm, usage, turns):
        self.answers += 1
        if self.answers > self.evon_stops_after:
            raise ValueError("Evon returned 403.")
        return {"promises": [{"turn": 2, "quote": turns[1]["text"], "amount": None, "date": None, "firm": True}]}


def run(tmp: Path, out: Path, names: list[str]) -> str:
    """One run of "extract". Returns its error message, or an empty text."""
    sys.argv = ["extract_promises.py", "extract", "--calls", str(call_list(tmp, names)), "--out", str(out), "--poll", "0"]
    with contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")):
        try:
            x.main()
        except ValueError as err:
            return str(err)
    return ""


def rows(path: Path) -> list[str]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [row["call_id"] for row in csv.DictReader(f)]


def failing_runs(tmp: Path) -> None:
    def speak(first: int, last: int) -> array:  # 5 seconds, with sound between two moments
        return array("h", [(3000 if i // 10 % 2 else -3000) if first <= i / 8000 < last else 0 for i in range(40000)])
    for name in ("one", "two"):
        save_wav(tmp / f"{name}.wav", speak(0, 2), speak(3, 5))
    asked = x.prisma, x.ask_about, x.connect_evon, dict(os.environ)
    os.environ["GNANI_API_KEY"] = "vach_dry_run_key"
    os.environ.pop("TIMBRE_DRY_RUN", None)  # these are pretend real runs: nothing can leave this computer
    fake = Pretend()
    x.prisma, x.ask_about, x.connect_evon = fake.prisma, fake.ask_about, lambda: True
    try:
        out = tmp / "resume"
        fake.offline_after = 5  # call one's two jobs are started, call two's first job is only created
        check("the connection drops while sending", "jobs.json" in run(tmp, out, ["one", "two"]))
        fake.offline_after = 10_000
        check("the next run works", run(tmp, out, ["one", "two"]) == "" and rows(out / "crm_import.csv") == ["one", "two"])
        check("no job is started and paid for twice", len(fake.started) == len(set(fake.started)) == 4, fake.started)
        check("jobs.json is gone when all is collected", not (out / "jobs.json").exists())

        for name in ("crm_import.csv", "for_a_person.csv", "transcripts/one.txt"):
            with open(out / name, "a", encoding="utf-8") as f:
                f.write("my note\n")
        noted = (out / "transcripts" / "one.txt").read_bytes()
        before = {name: (out / name).read_bytes() for name in x.RESULTS}
        for stop, what in ((0, "Evon reads no call"), (1, "Evon reads one call of two")):
            fake.answers, fake.evon_stops_after = 0, stop
            run(tmp, out, ["one", "two"])
            check(f"{what}: the earlier files stay as they were", all((out / n).read_bytes() == b for n, b in before.items()))
        check("what was read is in the folder unfinished", rows(out / "unfinished" / "crm_import.csv") == ["one"])
        fake.answers, fake.evon_stops_after = 0, 10_000
        run(tmp, out, ["one", "two"])
        check("a file with notes is kept under a new name", b"my note" in (out / "crm_import.kept-1.csv").read_bytes() and rows(out / "crm_import.csv") == ["one", "two"])

        check("a transcript with notes is kept too", (out / "transcripts" / "one.kept-1.txt").read_bytes() == noted and not (out / "transcripts" / "two.kept-1.txt").exists())

        os.environ["TIMBRE_DRY_RUN"] = "1"
        check("a free test does not run into real results", "real run" in run(tmp, out, ["one", "two"]))
        test = tmp / "test"
        run(tmp, test, ["one"])
        os.environ.pop("TIMBRE_DRY_RUN")
        sent = len(fake.started)
        run(tmp, test, ["one"])
        check("a real run never uses a test's transcript", len(fake.started) == sent + 2)
    finally:
        x.prisma, x.ask_about, x.connect_evon = asked[:3]
        os.environ.clear()
        os.environ.update(asked[3])
    print("Failing runs: checked 12")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")
    phrases()
    private_numbers()
    with tempfile.TemporaryDirectory() as tmp:
        recordings(Path(tmp))
        failing_runs(Path(tmp))
    if FAILED:
        raise ValueError(f"{len(FAILED)} check(s) failed. They are listed above.")
    print("All checks passed.")


if __name__ == "__main__":
    x.run(main)
