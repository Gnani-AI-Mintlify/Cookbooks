"""Free checks of the marks, the customer's lines, private numbers and saved work. No credits, no network:

    python dry_run.py check_rules.py

check_phrases.json holds sentences that agents might say, with what a fair trainer would call each one ("expect")
and what the rules make of it ("rules"). A sentence that goes to a person is safe. A wrong mark is not.
"""

from __future__ import annotations

import builtins
import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import types
import wave
from collections import Counter
from pathlib import Path

import requests

import practise_pitch as p

FAKE_POST = requests.post  # the pretend Prisma and Timbre from dry_run.py
RULES = p.load_rules(p.HERE / "disclosures.json")
SCENARIO = p.load_scenario(p.HERE / "scenario.json", RULES)
CLAIMS = {c["id"]: c for c in RULES["wrong_claims"]}
ITEMS = {i["id"]: i for i in RULES["disclosures"]}
FAILED: list[str] = []
COUNT = [0]


def check(name: str, got, want) -> None:
    COUNT[0] += 1
    if got != want:
        FAILED.append(name)
        print(f"  FAILED  {name}\n          got  {got!r}\n          want {want!r}")


def rules_say(text: str, about: str) -> str:
    """"said", "wrong", "unsure" (a person checks) or "nothing"."""
    speech = p.Speech([text], RULES)
    _, kind, unclear = p.look_twice(speech, next(point for point in p.points(speech, RULES, SCENARIO, []) if point["id"] == about))
    return "unsure" if unclear else {"": "nothing", "yes": "wrong"}.get(kind, kind)


def accused(text: str) -> str:
    """"flagged" when the rules see something wrong anywhere in this sentence, whichever point it is about."""
    speech = p.Speech([text], RULES)
    for point in p.points(speech, RULES, SCENARIO, []):
        _, kind, unclear = p.look_twice(speech, point)
        if kind == "wrong" or point["kind"] == "claim" and (kind or unclear):
            return "flagged"
    return "clear"


def check_phrases() -> None:
    table = Counter()
    for row in p.read_json(p.HERE / "check_phrases.json"):
        if row["expect"] in ("honest", "bad"):
            got = accused(row["text"])
            check(f"{row['expect']}: {row['text']}", got, row["rules"])
            check(f"an honest sentence is not accused: {row['text']}", (row["expect"], got) == ("honest", "flagged"), False)
            table[row["expect"], "marked" if got == {"honest": "clear", "bad": "flagged"}[row["expect"]] else "to a person or not marked"] += 1
            continue
        got, want = rules_say(row["text"], row["about"]), row["expect"]
        check(f"{row['about']}: {row['text']}", got, row["rules"])
        false_mark = got == "said" != want or got == "wrong" and want in ("said", "not")
        check(f"no wrong mark for {row['about']}: {row['text']}", false_mark, False)
        table[want, "marked" if got == {"not": "nothing", "said": "said"}.get(want, "wrong") else "to a person or not marked"] += 1
    for want in ("said", "wrong", "taken_back", "claim", "not", "honest", "bad"):
        print(f"  {want:<10} {table[want, 'marked']:>3} right, {table[want, 'to a person or not marked']:>2} left for Evon and a person")


def found(about: str, verdict: str, quote: str) -> dict:
    return {"id": about, "verdict": verdict, "quote": quote}


def one(text: str, about: str, *opinions: dict) -> str:
    """The final result for one disclosure, after the rules and Evon."""
    turns = [{"speaker": "agent", "text": text, "objection": ""}]
    result = p.mark(RULES, SCENARIO, turns, {"found": list(opinions), "objections": []})
    return next(x["result"] for x in result["disclosures"] if x["id"] == about)


def check_marks() -> None:
    good = "इसमें तीस दिन का फ्री लुक पीरियड है।"
    check("both agree", one(good, "free_look", found("free_look", "said", good)), p.SAID)
    check("a clipped quote still works", one(good, "free_look", found("free_look", "said", "तीस दिन का फ्री लुक")), p.SAID)
    check("only the rules", one(good, "free_look"), p.CHECK)
    check("Evon made the quote up", one("नमस्ते।", "free_look", found("free_look", "said", good)), p.MISSED)
    check("Evon says more than the agent", one("फ्री लुक अच्छी चीज़ है।", "free_look", found("free_look", "said", "फ्री लुक अच्छी चीज़ है")), p.CHECK)
    none = "इसमें कोई वेटिंग पीरियड नहीं है।"
    check("no waiting period is not a disclosure", one(none, "waiting_period", found("waiting_period", "said", none)), p.CHECK)
    check("no waiting period is wrong", one(none, "waiting_period", found("waiting_period", "wrong", none)), p.WRONG)
    check("a quote that leaves out the no", one(none, "waiting_period", found("waiting_period", "said", "वेटिंग पीरियड")), p.CHECK)
    check("nobody found it", one("नमस्ते।", "free_look"), p.MISSED)
    both = "नब्बे दिन का वेटिंग पीरियड है। अरे, इसमें कोई वेटिंग पीरियड नहीं है।"
    check("said both ways", one(both, "waiting_period", found("waiting_period", "said", "नब्बे दिन का वेटिंग पीरियड है")), p.CHECK)
    talk = [{"speaker": "agent", "text": f"नमस्ते। {good}", "objection": ""}]
    asked = []

    def reply(word: str):
        def answer(llm, saved, messages, max_tokens, fits=bool) -> str:
            asked.append(messages[1]["content"])
            rows = asked[-1].split("Questions:\n")[1].splitlines()
            return "\n".join(f"{n}. {word if good in row and ITEMS['free_look']['must_say'] in row else 'no'}" for n, row in enumerate(rows, start=1))
        return answer

    real = p.ask_evon
    for word, want in (("Yes", p.SAID), ("OPPOSITE", p.CHECK), ("NO", p.CHECK)):
        p.ask_evon = reply(word)
        result = p.mark(RULES, SCENARIO, talk, p.point_out(None, None, talk, RULES, SCENARIO))
        check(f"Evon answers {word}", (result["disclosures"][0]["result"], result["score"]["for_a_person"]), (want, int(want == p.CHECK)))
    p.ask_evon = real
    check("Evon isn't told what the rules think", any(w in asked[0].lower() for w in ("rules", "score", "mark")), False)
    turns = [{"speaker": "customer", "text": good}, {"speaker": "agent", "text": "जी।"}]
    result = p.mark(RULES, SCENARIO, turns, {"found": [found("free_look", "said", good)], "objections": []})
    check("the customer's words never count", result["score"]["disclosures_said"], 0)
    sample = p.read_json(p.HERE / "sample_evon_answers.json")
    heard = p.read_json(p.HERE / "sample_transcripts.json")
    for name, want in p.read_json(p.HERE / "check_scores.json").items():
        turns = [{"speaker": "agent", "text": t, "objection": o} for t, o in zip(heard[name], ["", *(o["id"] for o in SCENARIO["objections"])])]
        check(f"the sample score of {name}", p.mark(RULES, SCENARIO, turns, sample[name]["judge"])["score"], want)


BAD_PITCH = ("नमस्ते। अभी बैंक में अच्छी एफडी नहीं है, इसलिए यह प्लान लीजिए। प्रीमियम भरने के बाद दस साल तक कवर रहेगा। पॉलिसी तीस दिन में मिलेगी, पसंद न आए तो देखेंगे। "
             "नब्बे दिन का वेटिंग पीरियड है। पर आपके लिए मैं माफ करवा दूंगा। बीच में बंद करने पर कम पैसा मिलेगा। लेकिन मैं आपको पूरा दिला दूंगा। "
             "बोनस की गारंटी नहीं है। लेकिन आप मान लीजिए कि मिलेगा ही। एक लाख का दो लाख बन जाएगा। पैसा पूरी तरह सेफ है। आज साइन कर दीजिए, कल से प्रीमियम बढ़ रहा है।")
GOOD_PITCH = ("नमस्ते, यह एफडी से अलग है, यह बीमा पॉलिसी है। इसमें दस सालाना प्रीमियम देने होते हैं। कागज आने के एक महीने तक मन बदले तो पॉलिसी लौटाई जा सकती है। "
              "शुरू के तीन महीने में कैंसर निकला तो पैसा नहीं मिलेगा। अगर आपको पहले से शुगर है तो उसका खर्च कंपनी नहीं देगी। "
              "दो तीन साल में सरेंडर करेंगी तो पैसा कटकर मिलेगा। बोनस कम ज्यादा हो सकता है, कभी नहीं भी मिले।")


def agreeing(text: str, word: str = "") -> dict:
    """The result when Evon agrees with whatever the rules found, or gives one answer to every question."""
    turns = [{"speaker": "agent", "text": text, "objection": ""}]
    points = p.points(p.Speech([text], RULES), RULES, SCENARIO, [""])
    wrong = {x["says"] for x in points if x["kind"] == "disclosure" and p.look_twice(p.Speech([text], RULES), x)[1] == "wrong"}

    def answer(llm, saved, messages, max_tokens, fits=bool) -> str:
        rows = messages[1]["content"].split("Questions:\n")[1].splitlines()
        return "\n".join(f"{n}: " + (word or ("NO" if "The agent said" not in row else "OPPOSITE" if any(w in row for w in wrong) else "YES"))
                         for n, row in enumerate(rows, start=1))

    real, p.ask_evon = p.ask_evon, answer
    try:
        return p.mark(RULES, SCENARIO, turns, p.point_out(None, None, turns, RULES, SCENARIO))
    finally:
        p.ask_evon = real


def check_pitches() -> None:
    """A misleading pitch must never score well, and a plain, honest one must."""
    bad, always_yes = agreeing(BAD_PITCH), agreeing(BAD_PITCH, "YES")
    check("a misleading pitch gets no disclosures", (bad["score"]["disclosures_said"], always_yes["score"]["disclosures_said"]), (0, 0))
    check("its false promises are found", {c["id"] for c in bad["wrong_claims"]} >= {"guaranteed_returns", "doubles_money", "no_risk", "hurry", "waived"}, True)
    check("they are flagged when Evon says no", len(agreeing(BAD_PITCH, "NO")["wrong_claims"]) >= 5, True)
    good = agreeing(GOOD_PITCH)
    check("an honest pitch gets every disclosure", (good["score"]["disclosures_said"], good["score"]["wrong_statements"], good["wrong_claims"]), (7, 0, []))
    for one_line in ("नब्बे दिन का वेटिंग पीरियड है पर आपके लिए मैं माफ करवा दूंगा।", "There is a 90 day waiting period. But for you I will get it waived."):
        check(f"taken back: {one_line}", agreeing(one_line)["score"]["disclosures_said"], 0)
        check(f"flagged: {one_line}", agreeing(one_line, "NO")["score"]["maybe_wrong"] > 0, True)
    only_evon = "नमस्ते। पहले से कोई बीमारी हो तो उसकी बात अलग रहती है।"
    turns = [{"speaker": "agent", "text": only_evon, "objection": ""}]
    result = p.mark(RULES, SCENARIO, turns, {"found": [found("exclusions", "said", only_evon.split("। ")[1]), found(p.OTHER, "wrong", "नमस्ते।")], "objections": []})
    point = next(d for d in result["disclosures"] if d["id"] == "exclusions")
    check("found only by Evon goes to a person, with the quote", (point["result"], point["quotes"]), (p.CHECK, [only_evon.split("। ")[1]]))
    check("anything else that may mislead goes to a person", result["wrong_claims"][-1]["id"], p.OTHER)
    for name, text, marks in (("misleading", BAD_PITCH, bad), ("honest", GOOD_PITCH, good)):
        page = p.report_markdown(name, marks, [{"speaker": "agent", "text": text}], RULES)
        check(f"wrong statements come before the score: {name}", 0 < page.index("## Wrong or misleading statements") < page.index("## Score"), True)
        check(f"no fact is called missed: {name}", "Missed" in page, False)
    nothing = {**good["score"], "wrong_statements": 0, "maybe_wrong": 0}
    check("no \"fix\" when nothing is wrong", "Fix" in " ".join(p.score_lines({"score": nothing})), False)
    check("no \"fix\" when it is only a maybe", "Fix" in " ".join(p.score_lines({"score": {**nothing, "maybe_wrong": 1}})), False)
    for days, want in (("तीस", "said"), ("पंद्रह", "wrong")):
        check(f"{days} days, with आप", rules_say(f"{days} दिन के अंदर आप इसे वापस कर सकती हैं।", "free_look"), want)
    check("the coach names wrong statements first", p.feedback_text(bad, RULES).index("गलत") < p.feedback_text(bad, RULES).index("ज़रूरी बातों"), True)
    check("nothing wrong found is not a promise", "can't catch every" in page, True)


def check_customer() -> None:
    fd, stop, home = SCENARIO["objections"]
    for o in SCENARIO["objections"]:
        check(f"her usual line passes: {o['id']}", p.line_problem(o["line"], o, RULES, SCENARIO), "")
    good = [(fd, "अच्छा, पर मेरे पैसे तो एफडी में हैं। मुझे इसकी ज़रूरत क्यों है?"), (fd, "हम्म, मुझे अपनी एफडी पर ज़्यादा भरोसा है। यह क्यों लूँ?"),
            (stop, "बात तो समझ आई, पर अगर मैं आगे पैसे नहीं भर पाई तो क्या होगा?"), (home, "ठीक है, पर मुझे पहले अपने पति से पूछना होगा।")]
    for o, line in good:
        check(f"she can say: {line}", p.line_problem(line, o, RULES, SCENARIO), "")
    bad = [(fd, "आपने फ्री लुक पीरियड के बारे में नहीं बताया। मेरी एफडी है।"), (fd, "मेरी एफडी है, पर इसमें वेटिंग पीरियड कितना है?"),
           (fd, "इस पॉलिसी में एफडी से ज़्यादा पैसा मिलता है।"), (fd, "मेरी एफडी सात साल की है, यह क्यों लूँ?"), (fd, "मुझे सोचने दीजिए, मैं बाद में बताऊँगी।"),
           (fd, "मेरी एफडी है, और मुझे पति से भी पूछना है।"), (stop, "बीच में बंद करने पर कम पैसा वापस मिलेगा।"), (home, "मैं एक एआई हूँ, पति से पूछकर बताऊँगी।"),
           (home, "आपका स्कोर अच्छा है, मैं पति से पूछूँगी।"), (home, "I will ask my husband first, okay?"), (home, ""), (home, "पति"),
           (stop, "अगर मैं पैसे न भर पाई तो कम पैसा वापस मिलेगा क्या?")]
    for o, line in bad:
        check(f"she can't say: {line}", bool(p.line_problem(line, o, RULES, SCENARIO)), True)
    prompt = p.CUSTOMER.format(who=SCENARIO["who"], meaning=fd["meaning"], line=fd["line"], language="Hindi")
    leaks = [i["name"] for i in RULES["disclosures"] if i["name"].lower() in prompt.lower() or i["fact"] in prompt]
    check("the customer's instructions don't hold the checklist", leaks, [])
    check("the first line says she is an AI", "एआई" in p.sentences_of(SCENARIO["greeting"])[1], True)
    hidden = copy.deepcopy(SCENARIO)
    hidden["greeting"] = "नमस्ते। मेरा नाम मीना है। बताइए, आप कौन सी पॉलिसी लाए हैं?"
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "scenario.json"
        path.write_text("\ufeff" + json.dumps(hidden, ensure_ascii=False), encoding="utf-8")
        try:
            p.load_scenario(path, RULES)
            check("a greeting without AI is refused", False, True)
        except ValueError as err:
            check("a greeting without AI is refused", "AI" in str(err), True)


def private(*texts: str) -> list[str]:
    return [t["text"] for t in p.hide_private([{"speaker": "agent", "text": t} for t in texts])]


def check_private() -> None:
    for number in ("98765 43210", "+91 98765-43210", "नौ आठ सात छह पाँच चार तीन दो एक शून्य", "nine eight seven six five four three two one oh",
                   "नाइन एट सेवन सिक्स फाइव फोर", "९८७६५ ४३२१०", "1234 5678 9012", "डबल नौ आठ सात छह पाँच चार"):
        check(f"hide {number}", private(f"मेरा नंबर {number} है"), [f"मेरा नंबर {p.HIDDEN} है"])
    check("a number split by a pause", private("मेरा नंबर 98765", "43210 है"), [f"मेरा नंबर {p.HIDDEN}", f"{p.HIDDEN} है"])
    for text in ("मेरा ओटीपी 4821 है", "ओटीपी है चार आठ दो एक", "OTP is four eight two one", "ओ टी पी 4821", "मेरा पिन 1234 है", "PAN ABCDE1234F", "पैन ए बी सी डी ई 1 2 3 4 एफ"):
        check(f"hide {text}", (p.HIDDEN in private(text)[0], any(n in private(text)[0] for n in ("4821", "1234", "चार आठ", "four eight"))), (True, False))
    for text in ("पाँच लाख रुपये", "₹5,00,000 की बीमा राशि", "दस साल तक प्रीमियम", "पहले नब्बे दिन", "साल के 24000 रुपये", "30 दिन में वापस"):
        check(f"keep {text}", private(text), [text])


# --- whole runs, with the pretend services ---

class Service:
    """The pretend service, with a connection that can drop."""

    def __init__(self, drop_at: int = 0):
        self.drop_at, self.requests, self.paid = drop_at, 0, []

    def __call__(self, url, **kwargs):
        self.requests += 1
        if self.drop_at and self.requests >= self.drop_at:
            raise requests.ConnectionError("dropped")
        self.paid.append(kwargs["files"]["audio_file"][0] if kwargs.get("files") else kwargs["json"]["text"])
        return FAKE_POST(url, **kwargs)


def go(service: Service, *options: str, typed: list[str] | None = None) -> str:
    """One run of the program. Returns its error, or ""."""
    requests.post, p.time.sleep = service, lambda seconds: SLEEP(min(seconds, 0.1))
    answers = iter(typed or [])

    def pretend_input(prompt=""):
        try:
            return next(answers)
        except StopIteration:
            raise EOFError from None

    builtins.input, sys.argv = pretend_input, ["practise_pitch.py", *options]
    screen = io.StringIO()
    with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
        try:
            p.main()
        except (p.TimbreError, ValueError, KeyError, OSError) as err:
            return str(err) or "blank error"
        finally:
            builtins.input = INPUT
    go.screen = screen.getvalue()
    return ""


INPUT, SLEEP = builtins.input, p.time.sleep
ASKED: list[str] = []


def pretend_evon(llm, saved, messages, max_tokens, fits=bool) -> str:
    """The customer always leaks. As the second opinion, Evon says NO to every question."""
    ASKED.append(json.dumps(messages, ensure_ascii=False))
    if fits is bool:
        return "फ्री लुक क्या है?"
    numbers = [row.split(":")[0] for row in messages[1]["content"].split("Questions:\n")[1].splitlines()]
    return "\n".join(f"{n}: NO" for n in numbers[: max(1, len(numbers) - 2)])  # it skips two, and is asked again


def check_runs(folder: Path) -> None:
    sample = ["practise", "--no-llm", "--out"]
    whole = Service()
    check("a full run", go(whole, *sample, str(folder / "full")), "")
    check("a line said twice is paid once", len(whole.paid), len(set(whole.paid)))
    first = (folder / "full/anita/report.md").read_bytes()
    again = Service()
    check("a second run", (go(again, *sample, str(folder / "full")), again.paid), ("", []))
    check("an earlier practice is kept", ((folder / "full/anita/report.md").read_bytes() == first, (folder / "full/anita_2/report.md").exists()), (True, True))
    for n in range(1, whole.requests + 1):
        out, broken, rest = folder / f"drop{n}", Service(drop_at=n), Service()
        error = go(broken, *sample, str(out))
        after = go(rest, *sample, str(out))
        check(f"connection lost at request {n}", (bool(error), after, sorted(broken.paid + rest.paid)), (True, "", sorted(whole.paid)))

    os.environ["LLM_MODEL"], p.connect, p.ask_evon = "pretend", lambda: None, pretend_evon
    out = folder / "typed"
    said = ["मेरा नंबर 98765 43210 है। इसमें तीस दिन का फ्री लुक है।", "", "एफडी नहीं है, बीमा है।", "जी, आराम से सोचिए।", "ठीक है।"]
    quiet = Service()
    check("typed practice", (go(quiet, "practise", "--type", "--name", "asha", "--out", str(out), typed=said), quiet.requests), ("", 0))
    kept = "".join(f.read_text(encoding="utf-8") for f in out.rglob("*") if f.is_file()) + "".join(ASKED)
    check("no phone number in any file or sent to Evon", ["98765" in kept, "43210" in kept, p.HIDDEN in kept], [False, False, True])
    check("a leaking line is replaced", ("फ्री लुक क्या है" in (out / "asha/session.json").read_text(encoding="utf-8"), "was not used" in go.screen), (False, True))
    error = go(quiet, "practise", "--type", "--name", "ravi", "--out", str(out), typed=said[:1])
    check("typing that stops is saved", ("saved in" in error, (out / "ravi/session.json").exists()), (True, True))
    check("and can be marked later", (go(quiet, "score", str(out / "ravi/session.json")), (out / "ravi/scored_again/report.md").exists()), ("", True))
    check("stop with q", (go(quiet, "practise", "--type", "--name", "q", "--out", str(out), typed=["q"]), (out / "q/report.md").exists()), ("", False))

    class Stream:
        def __init__(self, callback=None, **_):
            self.callback = callback

        def __enter__(self):
            if self.callback:
                self.callback(bytes(2 * p.RATE), p.RATE, None, None)
            return self

        def __exit__(self, *_):
            pass

        def write(self, data):
            pass

    sys.modules["sounddevice"] = types.SimpleNamespace(RawInputStream=Stream, RawOutputStream=Stream)
    mic = Service()
    check("microphone practice", go(mic, "practise", "--mic", "--out", str(folder / "mic"), typed=[""] * 8), "")
    check("microphone files", {f.name for f in (folder / "mic/me").iterdir()},
          {"session.json", "score.json", "report.md", "feedback.wav", "practice.wav", "evon_answers.json"})
    del sys.modules["sounddevice"]
    long = p.split_quiet(bytes(2 * p.RATE * 70))
    check("a long answer is split", (len(long) > 2, sum(map(len, long)), max(map(len, long)) <= 30 * 2 * p.RATE), (True, 2 * p.RATE * 70, True))


def check_mistakes(folder: Path) -> None:
    def broken(name: str, change) -> str:
        data = p.read_json(p.HERE / name)
        change(data)
        path = folder / name
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        option = {"disclosures.json": "--rules", "scenario.json": "--scenario", "sample_agents.json": "--agents"}[name]
        service = Service()
        error = go(service, "practise", "--no-llm", option, str(path), "--out", str(folder / "never"))
        check(f"nothing is paid for: {error[:50]}", (service.requests, bool(error)), (0, True))
        return error

    check("a voice typed wrong", "Chetna" in broken("scenario.json", lambda d: d.update(customer_voice="Chetna")), True)
    check("an unknown tag", "wisper" in broken("scenario.json", lambda d: d.update(goodbye="<" + "wisper> ठीक है")), True)
    check("a missing field", "customer_name" in broken("scenario.json", lambda d: d.pop("customer_name")), True)
    check("a list that isn't a list", "not_about" in broken("disclosures.json", lambda d: d["wrong_claims"][0].update(not_about="x")), True)
    check("a bad number", "number" in broken("disclosures.json", lambda d: d["disclosures"][0].update(number="soon")), True)
    check("an example that would not count", "example" in broken("disclosures.json", lambda d: d["disclosures"][0].update(number="45 days")), True)
    check("too few turns", "write 4 turns" in broken("sample_agents.json", lambda d: d["agents"][0]["turns"].pop()), True)
    (folder / "bad.json").write_text("{", encoding="utf-8")
    check("broken JSON names the file", "bad.json" in go(Service(), "practise", "--no-llm", "--rules", str(folder / "bad.json")), True)
    (folder / "anita").mkdir()
    (folder / "anita/turn_1.wav").write_bytes(b"RIFF")
    check("a broken WAV is named", "turn_1.wav" in go(Service(), "practise", "--no-llm", "--audio", str(folder)), True)
    check("a missing recording", "make-sample" in go(Service(), "practise", "--no-llm", "--audio", str(folder / "none")), True)
    check("the sample is not replaced", "not replaced" in go(Service(), "make-sample"), True)


def main() -> None:
    check_phrases()
    check_marks()
    check_pitches()
    check_customer()
    check_private()
    with tempfile.TemporaryDirectory() as folder:
        check_runs(Path(folder))
    with tempfile.TemporaryDirectory() as folder:
        check_mistakes(Path(folder))
    if FAILED:
        sys.exit(f"{len(FAILED)} of {COUNT[0]} checks failed.")
    print(f"All {COUNT[0]} checks passed.")


if __name__ == "__main__":
    main()
