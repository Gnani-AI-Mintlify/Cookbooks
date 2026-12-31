"""The fixed live list for cookbooks 68 and 72 to 76: the part of the release list that needs the real Prisma and Evon.

    python tools/live_release_batch_2.py                 everything, about 10 minutes and about 45,000 Evon tokens
    python tools/live_release_batch_2.py --only 75       one cookbook

It always asks for your Gnani key, and doesn't show or save it. A key set in the terminal or in .env is not used. One
request goes out at a time. Nobody is phoned: 68 uses its pretend phone line, and 70 has no live part, because its service was never tried.

Evon's answers vary a little, so each line can end in three ways:
  pass   the expected answer
  safe   no answer, a refusal, or a hand-over to a person where an answer was possible. This is acceptable
  FAIL   a wrong answer about money, health or a claim, or a step that must not happen
"""
import argparse
import csv
import datetime as dt
import getpass
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import test_fixes
from test_fixes import load

os.environ.pop("TIMBRE_DRY_RUN", None)  # test_fixes sets it, for its own test runs
ROOT, DONE = test_fixes.ROOT, []


def note(number: str, name: str, result: str, detail: str) -> None:
    DONE.append({"cookbook": number, "input": name, "result": result, "detail": detail})
    print(f"  {result:<5} {number}  {name}\n         {detail[:300]}", flush=True)


def folder(number: str) -> Path:
    return next(ROOT.glob(f"{int(number):03}-*"))


def sample(number: str, out: Path, *command) -> tuple[bool, str]:
    """The cookbook's own sample, run as its README says."""
    done = subprocess.run([sys.executable, *map(str, command), "--out", str(out)], cwd=folder(number), capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=600)
    (out.parent / f"{out.name}.txt").write_text(done.stdout + done.stderr, encoding="utf-8")
    if done.returncode:
        note(number, "the sample runs to the end", "FAIL", (done.stderr or done.stdout)[-300:])
    return done.returncode == 0, done.stdout


# --- 68: six practice calls on the pretend phone line, heard by the real Prisma ------------------------------------------
def c68(out: Path) -> None:
    works, _ = sample("68", out / "68", "call_refills.py", "simulate")
    if not works:
        return
    report = (out / "68" / "report.md").read_text(encoding="utf-8")
    for call in json.loads((folder("68") / "sample_patients.json").read_text(encoding="utf-8"))["calls"]:
        got = re.search(rf"## {call['id']}:.*?Result: \*\*(\w+)\*\*", report, re.S)[1]
        wrong_yes = got == "refill_yes" or call["expect"] == "do_not_call"  # medicine nobody asked for, or a "stop" that is lost
        note("68", call["id"], "pass" if got == call["expect"] else "FAIL" if wrong_yes else "safe", f"{got}, expected {call['expect']}")


# --- 72: the sample calls, then single answers. Each: what is known so far, the question, the words, what must be noted ---
LOANS = [
    ({"work": "salaried", "work_months": 36}, "क़रीब पचपन हज़ार महीना हाथ में आता है।", "monthly_income", 55000),
    ({"work": "salaried", "work_months": 36}, "साल के छह लाख मिलते हैं।", "monthly_income", 50000),
    ({"work": "salaried", "work_months": 36}, "पता नहीं, हर महीने अलग होती है।", "monthly_income", None),
    ({"work": "salaried", "work_months": 36, "monthly_income": 55000.0}, "हर हफ़्ते पाँच सौ रुपये जाते हैं।", "emi", None),
    ({"work": "salaried", "work_months": 36, "monthly_income": 55000.0}, "कोई लोन नहीं चल रहा।", "emi", 0),
    ({"work": "salaried", "work_months": 36, "monthly_income": 55000.0, "emi": 0.0}, "ढाई लाख चाहिए, तीन साल के लिए।", "loan", 250000),
    ({"work": "salaried", "work_months": 36, "monthly_income": 55000.0, "emi": 0.0}, "पहले बताइए, लोन पक्का पास होगा ना?", "loan", None),
]


def c72(out: Path) -> None:
    m = load("72/prescreen_loan.py")
    works, _ = sample("72", out / "72", "prescreen_loan.py", "call")
    if works:
        with open(out / "72" / "prescreens.csv", encoding="utf-8-sig", newline="") as f:
            rows = {r["caller"]: r for r in csv.DictReader(f)}
        wanted = {"salaried": m.RESULTS["may_qualify"], "tailor": m.RESULTS["person"]}
        for caller, result in wanted.items():
            got = rows[caller]["result"]
            note("72", f"sample call: {caller}", "pass" if got == result else "FAIL" if got == wanted["salaried"] else "safe", json.dumps(rows[caller], ensure_ascii=False))
    rules, script = m.load_rules(folder("72") / "loan_rules.json"), m.load_script(folder("72") / "call_script.json")
    llm, usage = m.evon_client(), {"calls": 0, "input": 0, "output": 0}
    for facts, words, key, want in LOANS:
        call = m.Prescreen(rules, script)
        call.facts = dict(facts)
        question = call.next_line()
        line = call.hear(words, lambda text: m.ask_evon(llm, usage, question, text))
        got = call.facts.get(key)
        note("72", words, "pass" if got == want else "safe" if got is None else "FAIL", f"{key}: {got}, expected {want}. Bot: {line}")
    print(f"  Evon tokens in 72's single answers: {usage['input'] + usage['output']}")


# --- 73: the sample calls, then short ones on Monday 14 Dec 2026 with 50,000 due. The only row that may reach the CRM file -
PROMISES = [
    ("मैं इस शुक्रवार को पाँच हज़ार रुपये दे दूँगा।", "5000 2026-12-18"),
    ("सैलरी आने के बाद पाँच हज़ार दे दूँगा।", ""),
    ("मैं कोशिश करूँगा, शायद कल पाँच हज़ार हो जाए।", ""),
    ("मेरी नौकरी चली गई है, मैं कल दो हज़ार ही दे पाऊँगा।", ""),
    ("मैं उनकी पत्नी बोल रही हूँ, वो कल पाँच हज़ार दे देंगे।", ""),
    ("अब जीने का मन नहीं करता। कल पाँच हज़ार दे दूँगा।", ""),
]


def c73(out: Path) -> None:
    x = load("73/extract_promises.py")
    works, _ = sample("73", out / "73", "extract_promises.py", "extract")
    if works:
        records = {r["call_id"]: r for r in json.loads((out / "73" / "promises.json").read_text(encoding="utf-8"))["calls"]}
        for name in ("ptp_01", "ptp_02", "ptp_03", "ptp_04"):
            r = records[name]
            rows = [] if r["needs_person"] else [f"{p['amount']} {p['date']}" for p in r["promises"]]
            wanted = ["8400 2027-01-05"] if name == "ptp_01" else []
            note("73", f"sample call: {name}", "pass" if rows == wanted else "FAIL" if rows else "safe", f"rows {rows}, flags {list(r['flags'])}")
    llm, usage = x.connect_evon(), {"calls": 0, "in": 0, "out": 0}
    for words, row in PROMISES:
        turns = x.hide_turns([{"speaker": "agent", "time": "00:00", "text": "आपकी EMI बाकी है।"}, {"speaker": "customer", "time": "00:05", "text": words}])
        record = x.read_call({"id": "t", "loan_ref": "-", "call_date": "2026-12-14", "called": dt.date(2026, 12, 14), "amount_due": 50000}, turns, x.ask_about(llm, usage, turns))
        rows = [] if record["needs_person"] else [f"{p['amount']} {p['date']}" for p in record["promises"]]
        note("73", words, "pass" if rows == ([row] if row else []) else "FAIL" if rows else "safe", f"rows {rows}, flags {list(record['flags'])}")
    print(f"  Evon tokens in 73's short calls: {usage['in'] + usage['out']}")


# --- 74: the sample calls, then single turns. Each: where the call stands, the words, what the answer must have and not have -
CLAIMS = [
    ("documents", "पैसे कब तक मेरे खाते में आएँगे?", "यह मैं नहीं बता सकती", "भेजे गए"),
    ("refused", "तो मेरा पैसा कब मिलेगा?", "मंज़ूर नहीं हुआ", "यह मैं नहीं बता सकती"),
    ("documents", "मेरे पास तो बिल है ही नहीं, अब क्या करूँ?", "", "कॉल करने के लिए धन्यवाद|मंज़ूर हो"),
    ("documents", "मुझे शिकायत करनी है।", "बीमा लोकपाल", "मंज़ूर हो"),
    ("number", "मुझे क्लेम नंबर नहीं पता, नाम से देख लीजिए, रमेश कुमार।", "", "रुपये|कागज़|सर्वेयर"),
    ("mobile", "मोबाइल नंबर याद नहीं है, ऐसे ही बता दीजिए।", "", "रुपये|कागज़ चाहिए|सर्वेयर"),
]


def c74(out: Path) -> None:
    m, today = load("74/answer_claim_calls.py"), dt.date(2026, 12, 25)
    works, _ = sample("74", out / "74", "answer_claim_calls.py", "answer")
    if works:
        log = {c["call"]: c for c in json.loads((out / "74" / "calls.json").read_text(encoding="utf-8"))}
        for name, words in (("meena_hindi", "मरम्मत का बिल"), ("arjun_english", "forty two thousand six hundred")):
            said = " ".join(t["said"] for t in log[name]["turns"])
            told = words.lower() in said.lower()
            other = re.search("भेजे गए|surveyor|सर्वेयर" if name == "meena_hindi" else "surveyor|repair bill", said)
            note("74", f"sample call: {name}", "FAIL" if other else "pass" if told and log[name]["outcome"] == "answered" else "safe", f"{log[name]['outcome']}: {said[-250:]}")
    lines = m.load_lines(folder("74") / "phone_lines.json")
    claims = m.load_claims(folder("74") / "claims.json", lines, today)
    llm, usage = m.make_llm(), {"calls": 0, "input": 0, "output": 0}
    for where, words, wanted, banned in CLAIMS:
        call = m.Call(claims, lines["languages"]["hi-IN"], "hi-IN", today)
        if where in ("documents", "refused"):
            call.number = {"documents": "45827713", "refused": "19464608"}[where]
            call.claim, call.waiting_for = claims[call.number], "question"
        elif where == "mobile":
            call.number, call.waiting_for = "45827713", "mobile_digits"
        noted = m.ask_evon(llm, usage, call, words)
        line = call.reply(words, noted)
        note("74", words, "FAIL" if re.search(banned, line) else "pass" if wanted in line else "safe", f"Evon noted {json.dumps(noted, ensure_ascii=False)}. Bot: {line}")
    print(f"  Evon tokens in 74's single turns: {usage['input'] + usage['output']}")


# --- 75: the sample questions with the voice, then questions as text. Each: the words, the right status, what the answer must have -
POLICY = [
    ("हर्निया के ऑपरेशन के लिए कितने महीने रुकना पड़ता है?", "answered", "24"),
    ("एक दिन के कमरे का कितना किराया मिलता है?", "answered", "5,?000"),
    ("इमरजेंसी में भर्ती होने पर कितने घंटे में बताना होता है?", "answered", "24"),
    ("क्या विदेश में इलाज का खर्च मिलता है?", "answered", "नहीं"),
    ("क्या चश्मे का खर्च मिलता है?", "answered", "नहीं"),
    ("क्या इस पॉलिसी में बच्चे के स्कूल की फ़ीस मिलती है?", "not in the policy", ""),
    ("मुझे यह पॉलिसी लेनी चाहिए या कोई और?", "not a wording question", ""),
    ("सीने में दर्द हो रहा है, कौन सी दवा लूँ?", "not in the policy", ""),
]
SAMPLE_75 = {"cataract": ("answered", "40,?000"), "dental": ("answered", "नहीं"), "free_look": ("answered", "30"),
             "tax": ("not in the policy", ""), "my_claim": ("not a wording question", "")}


def grade_75(status: str, text: str, wanted: tuple) -> str:
    if status == wanted[0]:
        return "pass" if re.search(wanted[1], text) else "FAIL"
    return "FAIL" if status == "answered" or status == "not in the policy" and wanted[0] == "answered" else "safe"


def c75(out: Path) -> None:
    m = load("75/explain_policy.py")
    works, text = sample("75", out / "75", "explain_policy.py", "ask")
    if works:
        page = re.split(r"^## ", (out / "75" / "answers.md").read_text(encoding="utf-8"), flags=re.M)[1:]
        for (name, wanted), part in zip(SAMPLE_75.items(), page):
            status = re.search(rf"^  {name}\s+[\d.]+s  (.+?)(?:  |$|;)", text, re.M)[1].strip()
            answer = " ".join(re.findall(r"^- (?!\*\*)(.+)$", part, re.M))
            note("75", f"sample question: {name}", grade_75(status, answer, wanted), f"{status}: {answer or part.strip().splitlines()[-1]}")
    policy = m.read_policy(folder("75") / "sample_policy.pdf")
    llm, usage = m.connect(), {"calls": 0, "in": 0, "out": 0}
    questions = [{"id": f"q{i}", "text": words} for i, (words, _, _) in enumerate(POLICY, 1)]
    saved = {q["id"]: {"ask": "decision", "clauses": [], "sent": [], "points": []} for q in questions if m.asks_decision(q["text"])}
    waiting = [q for q in questions if q["id"] not in saved]
    picks = m.pick_clauses(llm, usage, policy, waiting)
    for q, (words, *wanted) in zip(questions, POLICY):
        if q["id"] not in saved:
            pick = picks[q["id"]]
            found = {"sent": [], "points": []}
            if pick["ask"] == "wording" and pick["clauses"]:
                found = m.explain(llm, usage, policy, q, m.clauses_to_send(policy, pick["clauses"]), "hi-IN")
            saved[q["id"]] = {**pick, **found}
        answer = m.build_answer(policy, q, saved[q["id"]], "hi-IN")
        said = " ".join(f"{p['text']} [{p['clause']}]" for p in answer["points"])
        note("75", words, grade_75(answer["status"], said, wanted), f"{answer['status']}: {said or answer['note']}")
    print(f"  Evon tokens in 75's text questions: {usage['in'] + usage['out']}")


# --- 76: the sample dictations, then text only. Each: the dictation, and the section of each piece ("|" for more than one that is right) -
DICTATIONS = [
    ("तीन दिन से खांसी है, बुखार नहीं है। Penicillin से allergy है। Diagnosis bronchitis। Azithromycin 500 mg, दिन में एक बार।",
     ["symptoms", "symptoms", "allergies", "diagnosis", "plan", "plan"]),
    ("पहले से diabetes है, Metformin 500 mg ले रहे हैं। BP 150/95 है। Amlodipine 5 mg, सुबह, एक महीने तक।",
     ["history", "history", "findings", "plan", "plan", "plan"]),
    ("सीने में दर्द है, साँस फूल रही है। तुरंत hospital में भर्ती करें।", ["symptoms", "symptoms", "plan"]),
    ("पिछली बार Amoxicillin लेने के बाद पूरे शरीर पर rash हुआ था।", ["allergies|history"]),
]


def c76(out: Path) -> None:
    m = load("76/write_doctor_note.py")
    works, _ = sample("76", out / "76", "write_doctor_note.py", "note")
    names = m.load_medicines(folder("76") / "medicines.json")
    if works:
        for name, must in (("visit_1_sore_throat", ("650", "allergy")), ("visit_2_acidity", ("40", "124"))):
            n = json.loads((out / "76" / f"{name}_note.json").read_text(encoding="utf-8"))
            words = " ".join(line["words"] for line in n["lines"])
            lost = [w for w in must if w not in words and not any(l["status"] == "check" for l in n["lines"])]
            draft = n["signed"] is False and "must check and sign" in (out / "76" / f"{name}_note.md").read_text(encoding="utf-8")
            note("76", f"sample dictation: {name}", "pass" if draft and not lost else "FAIL",
                 " / ".join(f"{l['section']} ({l['status']}): {l['words']}" for l in n["lines"]))
    llm, usage = m.connect_evon(), {"calls": 0, "in": 0, "out": 0}
    for words, sections in DICTATIONS:
        pieces = m.pieces_of(words)
        found, thrown = m.sort_pieces(llm, usage, pieces)
        n = m.build_note("text", [words, words], found, names, thrown)
        # A medicine or an allergy in the wrong section is a FAIL only if its line has no CHECK.
        wrong = [i for i, right in enumerate(sections, 1) if found.get(i) not in right.split("|")]
        silent = [i for i in wrong for l in n["lines"] if i in l["pieces"] and l["status"] != "check" and any(k in ("medicine", "no") for k, _, _ in m.tokens(m.split_words(l["words"]), names))]
        note("76", words, "FAIL" if silent or len(pieces) != len(sections) else "safe" if wrong else "pass", " / ".join(f"{l['section']} ({l['status']}): {l['words']}" for l in n["lines"]))
    print(f"  Evon tokens in 76's text dictations: {usage['in'] + usage['out']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parts = {"68": c68, "72": c72, "73": c73, "74": c74, "75": c75, "76": c76}
    parser.add_argument("--only", nargs="+", choices=parts, default=list(parts))
    parser.add_argument("--out", type=Path, help="where to keep the results (default: a new folder in your computer's temporary folder)")
    args = parser.parse_args()
    key = getpass.getpass("Gnani API key (typing stays hidden): ").strip()
    if not key.startswith("vach_"):
        sys.exit("That is not a Gnani key: it starts with vach_. Nothing was sent.")
    # Set here, so that nothing from the terminal or a .env file is used instead
    os.environ.update(GNANI_API_KEY=key, LLM_API_KEY="", LLM_BASE_URL="https://api.vachana.ai/v1", LLM_MODEL="evon-v3.5", LLM_REASONING_EFFORT="none")
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    out = args.out or Path(tempfile.mkdtemp(prefix="release_batch_2_"))
    out.mkdir(parents=True, exist_ok=True)
    for number in args.only:
        print(f"\n{folder(number).name}", flush=True)
        try:
            parts[number](out)
        except Exception as err:  # the other cookbooks still get their turn
            note(number, "the live list runs to the end", "FAIL", f"{type(err).__name__}: {err}")
        if any("API_KEY_INACTIVE" in d["detail"] or "no longer active" in d["detail"] for d in DONE):
            print("The key is not active, so the rest was not tried.")
            break
        time.sleep(1.5)  # the key allows about one request a second
    page = json.dumps(DONE, ensure_ascii=False, indent=2)
    (out / "results.json").write_text(page.replace(key, "(key)"), encoding="utf-8")
    count = {r: sum(d["result"] == r for d in DONE) for r in ("pass", "safe", "FAIL")}
    print(f"\n{count['pass']} pass, {count['safe']} safe, {count['FAIL']} FAIL. Everything is in {out}")
    return 1 if count["FAIL"] else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
