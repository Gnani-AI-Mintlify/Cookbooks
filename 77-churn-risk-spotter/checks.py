"""Free checks of the parts that protect customers and your money. No credits, no network. Run them with the free tester:

    python dry_run.py checks.py

They cover: hiding numbers, resuming a run that stopped, one bad recording in a batch, files with the same name,
the same sound on both sides, broken WAV files, clipped or very short quotes, and customers Evon misses.
"""

from __future__ import annotations

import contextlib
import io
import json
import math
import sys
import tempfile
import wave
from array import array
from pathlib import Path

import requests

import spot_churn_risk as s

FAKE_POST, FAKE_GET = requests.post, requests.get  # the pretend Prisma from dry_run.py
SAVED = FAKE_POST.__globals__["SAVED"]  # what the pretend Prisma "hears", by call id
FAILED: list[str] = []
COUNT = [0]


def check(name: str, got, want) -> None:
    COUNT[0] += 1
    if got != want:
        FAILED.append(name)
        print(f"  FAILED  {name}\n          got  {got!r}\n          want {want!r}")


def turns(*lines: str) -> list[dict]:
    """"A: ..." is the agent and "C: ..." the customer, 4 seconds apart."""
    return [{"start": 4.0 * n, "speaker": "agent" if line[0] == "A" else "customer", "text": line[3:]} for n, line in enumerate(lines)]


def hidden(*lines: str) -> list[str]:
    return [t["text"] for t in s.hide_numbers(turns(*lines))]


def check_numbers() -> None:
    phones = ["98765 43210", "98765। 43210", "98765, 43210", "98765. 43210", "(98765) 43210", "+91 98765-43210", "98765    43210",
              "98 76 54 32 10", "9 8 7 6 5 4 3 2 1 0", "९८७६५। ४३२१०", "98765 फिर 43210", "98765 और 43210", "98,765,43,210",
              "नौ आठ सात छह पाँच। चार तीन दो एक शून्य", "नौ, आठ, सात, छः, पांच, 43210", "डबल नौ आठ सात छह पाँच चार",
              "अट्ठानवे छिहत्तर चौवन बत्तीस दस", "नाइन एट सेवन सिक्स फाइव फोर", "nine eight seven six five, four three two one oh",
              "Ninety-eight seventy-six fifty-four thirty-two ten", "double nine eight seven six five", "1234 5678", "123। 456"]
    for number in phones:
        check(f"hide {number}", hidden(f"C: मेरा नंबर {number} है")[0].count(s.HIDDEN), 1)
        check(f"hide all of {number}", hidden(f"C: number: {number}. Thanks"), ["number: [number]. Thanks"])
    prices = ["₹299 वाला प्लान", "500 रुपये", "₹299, ₹399 या ₹499", "तीन सौ निन्यानवे रुपये", "I pay 399 rupees, they ask 299",
              "three hundred and ninety-nine rupees", "299 और 399 वाला प्लान", "₹1,20,000 का फ़ोन", "Rs. 299, Rs. 399, Rs. 499",
              "दो दिन से, एक बार भी नहीं", "one thousand two hundred ninety-nine rupees", "100000 रुपये", "2 GB, 28 दिन, 299 रुपये"]
    for price in prices:
        check(f"keep {price}", hidden(f"C: {price}"), [price])
    check("number, then a price", hidden("C: 98765, 43210, 500 रुपये का रिचार्ज"), ["[number], 500 रुपये का रिचार्ज"])
    check("split by the agent", hidden("C: मेरा नंबर 98765", "A: जी, आगे?", "C: 43210 है"), ["मेरा नंबर [number]", "जी, आगे?", "[number] है"])
    check("read back by the agent", hidden("C: 98765", "A: 98765, आगे?", "C: 43210", "A: नौ आठ सात छह पाँच, चार तीन दो एक शून्य। ठीक है?"),
          ["[number]", "[number], आगे?", "[number]", "[number]। ठीक है?"])
    check("one digit a turn", hidden("C: नौ", "A: जी", "C: आठ सात", "A: जी", "C: छह पाँच चार"), ["[number]", "जी", "[number]", "जी", "[number]"])
    sides = [{"role": role, "pieces": [(0, 0)], "segments": [{"start_time": at, "text": text} for at, text in said]} for role, said in
             (("agent", [(0, "नंबर?"), (8, "जी।")]), ("customer", [(4, "98765।"), (12, "432"), (14, "10")]))]
    check("split over segments and turns", [t["text"] for t in s.to_turns({}, sides)], ["नंबर?", "[number]।", "जी।", "[number]"])
    check("other words in between", hidden("C: 98765, लिख लीजिए, 43210"), ["[number], लिख लीजिए, [number]"])
    check("two prices with words in between", hidden("C: पहले 299 का था, अब 399 का है"), ["पहले 299 का था, अब 399 का है"])
    check("email", hidden("C: a.b@example.co.in और c @ y.com"), ["[email] और [email]"])


def judged(level: str, quote: str, *lines: str, moving: str = "own_number_out") -> tuple:
    r = s.judge({"id": "x"}, turns(*lines), {"moving": moving, "level": level, "quote": quote}, "channels")
    return r["level"], r["at"], r["quote"]


def check_quotes() -> None:
    yes = ("A: क्या आप राहुल जी बोल रहे हैं?", "C: हाँ।", "A: क्या आप पोर्ट कराना चाहते हैं?", "C: हाँ।")
    check("the right yes", judged("leaving", "हाँ", *yes), ("leaving", "00:12", "हाँ।"))
    check("two yeses that fit", judged("leaving", "हाँ", *yes[2:], *yes[2:])[0], s.BY_HAND)
    check("a yes to something else", judged("leaving", "हाँ", *yes[:2])[0], s.BY_HAND)
    check("clipped not", judged("leaving", "मैं पोर्ट", "A: जी?", "C: मैं पोर्ट नहीं करूँगा")[::2], (s.BY_HAND, "मैं पोर्ट नहीं करूँगा"))
    check("clipped not, English", judged("leaving", "port out my number", "A: Yes?", "C: I don't want to port out my number.")[0], s.BY_HAND)
    check("whole sentence", judged("leaving", "नंबर पोर्ट", "A: जी?", "C: नेटवर्क नहीं आता, मेरा नंबर पोर्ट कर दीजिए। जल्दी।"),
          ("leaving", "00:04", "नेटवर्क नहीं आता, मेरा नंबर पोर्ट कर दीजिए।"))
    r = s.judge({"id": "x"}, turns("A: जी?", "C: मुझे पोर्ट कराना है।", "A: क्यों?", "C: मुझे पोर्ट कराना है।"),
                {"moving": "own_number_out", "level": "leaving", "quote": "मुझे पोर्ट कराना है"}, "channels")
    check("said twice", (r["level"], r["at"], r["also_at"]), ("leaving", "00:04", "00:12"))
    check("agent's words", judged("leaving", "want to port out", "A: Do you want to port out?", "C: What is that?")[0], s.BY_HAND)
    check("airport is not port", judged("leaving", "एयरपोर्ट पर", "A: जी?", "C: एयरपोर्ट पर फ़ोन नहीं चलता।")[0], s.BY_HAND)


def check_missed() -> None:
    def no_sign(line: str, moving: str = "nobody") -> str:
        return judged("no_sign", "", "A: क्या आप पोर्ट कराना चाहते हैं?", f"C: {line}", moving=moving)[0]

    for line in ("मेरा भाई पोर्ट कर रहा है और मैं भी उसके साथ जा रहा हूँ", "मेरा भाई पोर्ट कर रहा है, मैं भी करूँगा", "मैं पोर्ट कर दूँगा।",
                 "I want to switch to another company", "मेरा नंबर बंद कर दीजिए", "போர்ட் பண்ணணும்", "Give me the UPC code"):
        check(f"a person hears: {line}", no_sign(line, "someone_else"), s.BY_HAND)
    for line in ("मेरी बहन अपना नंबर पोर्ट करा रही है", "एयरपोर्ट पर नेटवर्क नहीं आता", "बिल ठीक कर दीजिए", "இல்ல, நான் எங்கேயும் போகல"):
        check(f"still no sign: {line}", no_sign(line, "someone_else"), "no_sign")


# --- whole runs, with the pretend Prisma ---

def tone(seconds: float, pitch: int = 200, loud: int = 6000) -> array:
    return array("h", (int(loud * math.sin(6.283 * pitch * i / 8000)) for i in range(int(seconds * 8000))))


def quiet(seconds: float) -> array:
    return array("h", bytes(2 * int(seconds * 8000)))


def record(path: Path, *sides: array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    longest = max(len(side) for side in sides)
    sides = [side + array("h", bytes(2 * (longest - len(side)))) for side in sides]
    mixed = array("h", bytes(2 * longest * len(sides)))
    for n, side in enumerate(sides):
        mixed[n::len(sides)] = side
    with wave.open(str(path), "wb") as w:
        w.setnchannels(len(sides))
        w.setsampwidth(2)
        w.setframerate(8000)
        w.writeframes(mixed.tobytes())


class Reply:
    def __init__(self, status_code: int, payload: dict | None = None):
        self.status_code, self.payload, self.text = status_code, payload, "refused"

    def json(self) -> dict:
        return self.payload


class Prisma:
    """The pretend service, with a connection that can drop (before or after a request arrives) and files it refuses."""

    def __init__(self, drop_at: int = 0, late: bool = False, refuse: str = "", refuse_start: str = ""):
        self.drop_at, self.late, self.refuse, self.refuse_start, self.requests = drop_at, late, refuse, refuse_start, 0
        self.started: set[str] = set()
        self.names: dict[str, list[str]] = {}

    def call(self, fake, url, **kwargs):
        self.requests += 1
        dropped = self.drop_at and self.requests >= self.drop_at
        if dropped and not (self.late and self.requests == self.drop_at):
            raise requests.ConnectionError("dropped")
        names = [part[0] for kind, part in kwargs.get("files") or [] if kind == "files"]
        job = url.split("/jobs/")[-1].split("/")[0]
        starting = url.endswith("/start")
        gone = "/jobs/" in url and job not in self.names  # Prisma doesn't know this job
        if gone or self.refuse and any(self.refuse in name for name in names) or starting and (
                self.refuse_start in ("all", *(name.split(".")[1] for name in self.names[job])) or job in self.started):
            return Reply(404 if gone else 400)
        if url.endswith(job) and job not in self.started:
            return Reply(200, {"status": "CREATED"})
        reply = fake(url, **kwargs)
        if names:
            self.names[reply.json()["job_id"]] = names
        elif starting:
            self.started.add(job)
        if dropped:
            raise requests.ConnectionError("the answer got lost")
        return reply

    @property
    def paid(self) -> list[str]:
        return sorted(name.partition(".")[2] for job in self.started for name in self.names[job])


ASKED: list[str] = []  # everything Evon was sent


def pretend_evon(llm, usage, messages) -> str:
    ASKED.append(json.dumps(messages, ensure_ascii=False))
    usage["calls"] += 1
    return '{"moving": "nobody", "level": "no_sign", "quote": ""}'


def go(folder: Path, prisma: Prisma, *options: str) -> tuple[str, dict]:
    """One run of the program. Returns its error ("" when it finished) and the results by call id."""
    requests.post = lambda url, **kwargs: prisma.call(FAKE_POST, url, **kwargs)
    requests.get = lambda url, **kwargs: prisma.call(FAKE_GET, url, **kwargs)
    s.time.sleep = lambda seconds: None
    s.connect, s.ask_evon = lambda: None, pretend_evon
    s.os.environ["LLM_MODEL"] = "pretend"
    sys.argv = ["spot", "spot", "--calls", str(folder / "calls.json"), "--out", str(folder / "out"), "--poll", "0", *options]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            s.main()
        except (ValueError, KeyError) as err:
            return str(err) or "blank error", {}
    return "", {r["call"]: r for r in json.loads((folder / "out/results.json").read_text(encoding="utf-8"))["results"]}


def batch(folder: Path, **calls: str) -> None:
    """calls.json for these ids and recordings."""
    listed = [{"id": name, "audio": audio, "language_code": "hi-IN"} for name, audio in calls.items()]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "calls.json").write_text(json.dumps({"company": "Sarvani Mobile", "keyterms": [], "recordings": ".", "calls": listed}),
                                       encoding="utf-8")


def three_calls(folder: Path) -> None:
    for name, pitch in (("one", 200), ("two", 300)):
        record(folder / f"{name}.wav", tone(1, pitch), quiet(1.5) + tone(1, pitch) + quiet(1.5) + tone(1, pitch))
        SAVED[name] = {"turns": turns("A: नंबर बताइए।", "C: 98765।", "A: जी।", "C: 43210 है, प्लान 500 रुपये का है")}
    record(folder / "mono.wav", tone(1) + quiet(1) + tone(1, 400))
    SAVED["mono"] = {"turns": turns("A: जी, बताइए।", "C: बिल ठीक कर दीजिए")}
    batch(folder, one="one.wav", two="two.wav", mono="mono.wav")


def check_runs(folder: Path) -> None:
    three_calls(folder / "full")
    whole = Prisma()
    error, results = go(folder / "full", whole)
    everything = ["mono.wav", "one.agent.wav", "one.customer.wav", "two.agent.wav", "two.customer.wav"]
    check("a full run", (error, len(results), whole.paid), ("", 3, everything))
    kept = "".join(p.read_text(encoding="utf-8-sig") for p in (folder / "full/out").iterdir()) + "".join(ASKED)
    check("no phone number in any file or sent to Evon", [n for n in ("98765", "43210") if n in kept], [])
    check("the price is still there", "500 रुपये" in kept and s.HIDDEN in kept, True)
    again = Prisma()
    asked = len(ASKED)
    go(folder / "full", again)
    check("a second run sends nothing", (again.paid, len(ASKED) - asked), ([], 0))
    go(folder / "full", again, "--again")
    check("--again sends everything", again.paid, everything)

    for late in (False, True):  # the request never arrives, or its answer is lost
        for n in range(1, whole.requests + 1):
            place = folder / f"drop{n}{late}"
            three_calls(place)
            flaky, steady = Prisma(drop_at=n, late=late), Prisma()
            first, _ = go(place, flaky)
            steady.names, steady.started = flaky.names, set(flaky.started)
            second, results = go(place, steady)
            # The last request's answer can be lost after a call is saved, and then nothing is left to do.
            check(f"connection lost at request {n}{' (answer lost)' if late else ''}",
                  ("run the same command again" in first, second, len(results), steady.paid), (True, "", 3, everything))

    place = folder / "gone"
    three_calls(place)
    go(place, Prisma(drop_at=whole.requests - 2))
    new = Prisma()  # it knows none of the jobs the first run started
    error, results = go(place, new)
    check("Prisma no longer has the job", (error, len(results), bool(new.paid)), ("", 3, True))

    place = folder / "start"
    three_calls(place)
    error, results = go(place, Prisma(refuse_start="mono"))
    check("one job can't be started", (error, results["mono"]["level"], results["one"]["level"]), ("", s.BY_HAND, "no_sign"))

    place = folder / "refused"
    three_calls(place)
    refusing = Prisma(refuse="two.customer")
    error, results = go(place, refusing)
    check("one refused recording", (error, results["one"]["level"], results["two"]["level"], results["mono"]["level"]),
          ("", "no_sign", s.BY_HAND, "no_sign"))
    check("the others are not paid twice", refusing.paid, ["mono.wav", "one.agent.wav", "one.customer.wav", "two.agent.wav"])
    fixed = Prisma()
    error, results = go(place, fixed)
    check("the refused call is sent again", (error, fixed.paid, results["two"]["level"]),
          ("", ["two.agent.wav", "two.customer.wav"], "no_sign"))


def words(folder: Path) -> dict:
    saved = json.loads((folder / "out/transcripts.json").read_text(encoding="utf-8"))
    return {name: " ".join(t["text"] for t in entry["turns"]) for name, entry in saved.items()}


def check_files(folder: Path) -> None:
    place = folder / "names"
    record(place / "mon/call.wav", tone(1, 200))
    record(place / "tue/call.wav", tone(1, 300))
    record(place / "a.wav", tone(1), quiet(1.5) + tone(1))
    record(place / "b.wav", tone(1, 500), quiet(1.5) + tone(1, 500))
    batch(place, mon="mon/call.wav", tue="tue/call.wav", call_a="a.wav", call_A="b.wav")
    for name in ("mon", "tue", "call_a", "call_A"):
        SAVED[name] = {"turns": turns(f"A: agent {name}", f"C: customer {name}")}
    sent = Prisma()
    go(place, sent)
    names = [name for job in sent.names.values() for name in job]
    check("no two files sent share a name, even on Windows", len({name.casefold() for name in names}), len(names))
    check("same file name, or ids that differ by capitals", {k: set(v.split()) - {"agent", "customer"} for k, v in words(place).items()},
          {name: {name} for name in ("mon", "tue", "call_a", "call_A")})

    place = folder / "same"
    both, softer = tone(1) + quiet(1) + tone(1, 400), array("h", (int(x * 0.4) for x in tone(1) + quiet(1) + tone(1, 400)))
    record(place / "same.wav", both, both)
    record(place / "softer.wav", both, softer)
    record(place / "real.wav", tone(1), quiet(1.5) + tone(1))
    record(place / "oneside.wav", tone(2), quiet(2))
    record(place / "silent.wav", quiet(2), quiet(2))
    record(place / "empty.wav", quiet(0))
    batch(place, same="same.wav", softer="softer.wav", real="real.wav", oneside="oneside.wav", silent="silent.wav", empty="empty.wav")
    for name in ("same", "softer", "real", "oneside"):
        SAVED[name] = {"turns": turns("A: क्या आप पोर्ट कराना चाहते हैं?", "C: मेरा बिल बताइए")}
    sent = Prisma()
    error, results = go(place, sent)
    check("matching sides are treated as mono", (error, [r["who_spoke"] for r in results.values()][:3]), ("", ["voices", "voices", "channels"]))
    check("matching sides are sent once", [n for n in sent.paid if n.startswith("s")], ["same.wav", "softer.wav"])
    check("silent recordings go to a person", [results[n]["level"] for n in ("oneside", "silent", "empty")], [s.BY_HAND] * 3)

    for name, data in (("zero.wav", b""), ("fake.wav", b"ID3 not a wav file"), ("cut.wav", b"RIFF")):
        (place / name).write_bytes(data)
        batch(place, good="same.wav", bad=name)
        nothing = Prisma()
        error, _ = go(place, nothing)
        check(f"{name} is named, and nothing is sent", (name in error and "()" not in error, nothing.requests), (True, 0))


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    check_numbers()
    check_quotes()
    check_missed()
    with tempfile.TemporaryDirectory() as folder:
        check_runs(Path(folder))
        check_files(Path(folder))
    if FAILED:
        sys.exit(f"{len(FAILED)} of {COUNT[0]} checks failed.")
    print(f"All {COUNT[0]} checks passed.")


if __name__ == "__main__":
    main()
