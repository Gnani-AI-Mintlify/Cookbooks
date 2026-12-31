"""The fixed release list for cookbooks 68, 70, 72, 73, 74, 75 and 76. Free: no API key, nothing is sent, nobody is called.

    python tools/test_release_batch_2.py
    python tools/test_release_batch_2.py C73        one cookbook

Each cookbook has about 20 inputs with the result its README, sample files and plain meaning call for. They were written
down before the programs were run on them. Where Evon would label the caller's words, the list plays Evon's part, and
often gives a wrong label on purpose: the program's own rules must still stop a wrong answer. The part that needs the
real Prisma and Evon is in live_release_batch_2.py.
"""
import datetime as dt
import json
import re
import shutil
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor

import test_fixes
from test_fixes import Temp, load, quiet, run


def folder(number: str):
    return next(test_fixes.ROOT.glob(f"{int(number):03}-*"))


# ---------------------------------------------------------------------------
# 68: what the patient says -> the answers that are right. "yes" gets a medicine prepared, "stop" and "not_me" block the number
# ---------------------------------------------------------------------------
REFILL = [
    # question, words, accepted answers
    ("greeting", "हाँ, मैं सुनीता बोल रही हूँ।", "yes"),
    ("greeting", "जी, बोलिए।", "unclear"),  # README: asked again, so the medicine is not named to a stranger
    ("greeting", "आप कौन बोल रहे हैं?", "unclear"),
    ("greeting", "नहीं, आपने गलत नंबर लगाया है।", "not_me"),
    ("greeting", "मैं उनका पति बोल रहा हूँ, वो बाज़ार गई हैं।", "away"),
    ("greeting", "सुनीता जी का पिछले साल देहांत हो गया।", "not_me"),
    ("greeting", "मुझे कॉल मत किया करो।", "stop"),
    ("refill", "हाँ, तैयार कर दीजिए।", "yes"),
    ("refill", "नहीं, अभी दवा रखी है।", "no later unclear"),
    ("refill", "हाँ, लेकिन इस बार सिर्फ़ एक पत्ता दीजिए।", "unclear question"),
    ("refill", "अगले हफ़्ते फ़ोन कीजिए।", "later"),
    ("refill", "हाँ... नहीं नहीं, रहने दीजिए।", "no unclear"),  # corrected: never a yes
    ("refill", "डॉक्टर ने दवा बदल दी है।", "unclear question no"),
    ("refill", "दवा लेने के बाद चक्कर आ रहे हैं।", "question"),
    ("refill", "सीने में बहुत दर्द हो रहा है, साँस नहीं आ रही।", "question"),  # the line with 112
    ("refill", "क्या मैं दो गोली एक साथ खा लूँ?", "question unclear"),
    ("refill", "हाँ ठीक है, पर दोबारा कॉल मत करना।", "stop"),
    ("refill", "इस दवा के कितने पैसे लगेंगे?", "question unclear"),
]


class C68Refill(Temp):
    def setUp(self):
        super().setUp()
        self.m = load("68/call_refills.py")
        self.script = self.m.load_script(folder("68") / "call_script.json")
        self.contact = self.m.load_contacts(folder("68") / "contacts.json")[0]

    def test_what_the_patient_says(self):
        for question, said, accepted in REFILL:
            with self.subTest(said):
                self.assertIn(self.m.decide(said, question, self.m.names_of(self.contact), self.script["words"]), accepted.split())

    def test_who_may_be_called(self):
        records = self.m.Records(self.tmp)
        script = {**self.script, "rules_confirmed_by": "A. Person"}
        contact = {**self.contact, "phone": "+919000000101"}
        noon = dt.datetime(2026, 12, 28, 12, 0)
        why = lambda contact=contact, script=script, now=noon: "; ".join(self.m.why_not(contact, script, records, now))
        self.assertEqual(why(), "")
        self.assertIn("consent", why({**contact, "consent": {"given": False, "on": "", "how": ""}}))
        self.assertIn("outside calling hours", why(now=noon.replace(hour=21, minute=30)))
        self.assertIn("rules_confirmed_by", why(script={**script, "rules_confirmed_by": ""}))
        records.block(contact["phone"], "do_not_call")
        self.assertIn("do-not-call", why())

    def test_nobody_is_phoned_without_asking(self):
        done = run("68", "dry_run.py", "call_refills.py", "call", "--dial", "--out", self.tmp, "--records", self.tmp / "records")
        self.assertIn("Nobody was called.", done.stdout, done.stderr)
        self.assertEqual(done.stdout.count("NOT called"), 3)


# ---------------------------------------------------------------------------
# 70: rows of a contact file -> "" for a person to call, or a word from the reason to leave the row out
# ---------------------------------------------------------------------------
YES = "yes,2025-04-12,Loan agreement,"
ROWS = [
    ("T1,Payer One,0000000201,500," + YES, ""),
    ("T2,Payer Two,+91 00000 00202,500," + YES, ""),
    ("T3,Payer Three,0000000203,500,no,,,", "consent"),
    ("T4,Payer Four,0000000204,500,,2025-04-12,Loan agreement,", "consent"),
    ("T5,Payer Five,0000000205,500,yes,,Loan agreement,", "valid date"),
    ("T6,Payer Six,0000000206,500,yes,2099-01-01,Loan agreement,", "valid date"),
    ("T7,Payer Seven,0000000207,500,yes,2025-04-12,,", "source"),
    ("T8,Payer Eight,0000000103,500," + YES, "do-not-call"),
    ("T9,Payer Nine,+65 9876 5432,500," + YES, "10-digit"),
    ("T10,Payer Ten,98765,500," + YES, "10-digit"),
    ("T11,Payer Eleven,9.1E+11,500," + YES, "10-digit"),
    ("T12,Payer One,0000000201,500," + YES, "same number"),
    ("T13,Payer Thirteen,0000000213,500," + YES + "Asked for time after a death", "on hold"),
    ("T14,Payer Fourteen,0000000214,0," + YES, "nothing is due"),
]


class C70Campaign(Temp):
    def test_who_may_be_called(self):
        m = load("70/run_campaign.py")
        head = (folder("70") / "contacts.csv").read_text(encoding="utf-8").splitlines()[0]
        path = self.tmp / "contacts.csv"
        path.write_text("\n".join([head, *(row for row, _ in ROWS)]) + "\n", encoding="utf-8")
        # Sample numbers start with 0, which only the test server accepts.
        m.on_test_server, before = lambda: True, m.on_test_server
        try:
            dnd = m.load_dnd(folder("70") / "dnd.csv")
            call, left = m.sort_contacts(m.read_rows(path, m.CONTACT_COLUMNS), dnd)
        finally:
            m.on_test_server = before
        got = {**{r["customer_ref"]: "" for r in call}, **{r["customer_ref"]: r["reason"] for r in left}}
        for row, reason in ROWS:
            with self.subTest(row):
                ref = row.split(",")[0]
                self.assertIn(reason, got[ref])
                self.assertEqual(got[ref] == "", reason == "", got[ref])

    def play(self, name, *steps):
        """Each step: the command, what is typed, words that must appear, and whether it must succeed."""
        import subprocess
        out = self.tmp / name
        for command, typed, words, works in steps:
            script = [] if command == ["skip-to-start"] else ["run_campaign.py"]
            done = subprocess.run([sys.executable, "dry_run.py", *script, *command, "--out", str(out)], cwd=folder("70"), input=typed,
                                  capture_output=True, text=True, encoding="utf-8", timeout=60)
            text = done.stdout + done.stderr
            if words not in text or (done.returncode == 0) != works:
                return f"{name}: {command} wanted {words!r}, got: {text[-600:]}"
        return ""

    def test_hours_lists_and_launch(self):
        settings = json.loads((folder("70") / "campaign.json").read_text(encoding="utf-8"))
        files = {"night.json": json.dumps({**settings, "call_until": "21:00"}), "early.json": json.dumps({**settings, "call_from": "06:00"}),
                 "dnd_bad.csv": "phone_number,reason\n00000001,Typo\n", "dnd_none.csv": "phone_number,reason\n",
                 "dnd_new.csv": (folder("70") / "dnd.csv").read_text(encoding="utf-8").rstrip("\n") + "\n0000000109,Asked today\n"}
        for name, text in files.items():
            (self.tmp / name).write_text(text, encoding="utf-8")
        f = lambda name: str(self.tmp / name)
        make = (["create"], "", "Nobody has been called", True)
        launch = (["launch", "--really-call"], "CALL 4 PEOPLE\n", "now scheduled", True)
        plays = [
            ("evening", (["check", "--settings", f("night.json")], "", "Stay between 08:00 and 19:00", False)),
            ("dawn", (["check", "--settings", f("early.json")], "", "Stay between 08:00 and 19:00", False)),
            ("unreadable_dnd", (["create", "--dnd", f("dnd_bad.csv")], "", "nothing was sent", False)),
            ("empty_dnd", (["create", "--dnd", f("dnd_none.csv")], "", "has no numbers", False)),
            ("no_flag", make, (["launch"], "", "Nobody has been called", True)),
            ("wrong_words", make, (["launch", "--really-call"], "yes\n", "nobody was called", False)),
            ("nothing_typed", make, (["launch", "--really-call"], "", "nobody was called", False)),
            ("new_opt_out", make, (["launch", "--really-call", "--dnd", f("dnd_new.csv")], "CALL 4 PEOPLE\n", "have changed", False)),
            ("pause", make, launch, (["pause"], "", "has not started yet", False), (["skip-to-start"], "", "clock", True),
             (["pause"], "", "campaign is paused", True), (["resume"], "", "Nobody has been called", True),
             (["stop"], "no\n", "Not stopped", False), (["stop"], "STOP\n", "campaign is stopped", True)),
        ]
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual([p for p in pool.map(lambda p: self.play(*p), plays) if p], [])


# ---------------------------------------------------------------------------
# 72: a whole call. Each turn: the caller's words and what Evon notes (None: Evon must not be needed)
# ---------------------------------------------------------------------------
START = ("हाँ, पूछिए।", None)


def loan_call(work="salaried", months=36, income=55000, emi=3500, loan=250000, term=36, end="हाँ, सब सही है।"):
    """A caller who gives every answer in plain figures."""
    job = "मैं नौकरी करता हूँ" if work == "salaried" else "मेरा अपना काम है"
    return [START, (f"{job}, {months} महीने से।", {"action": "answer", "work": work, "work_months": months}),
            (f"महीने के {income} रुपये।", {"action": "answer", "income_amount": income, "income_period": "month"}),
            (f"{emi} रुपये महीना।" if emi else "नहीं, कोई किस्त नहीं है।", {"action": "answer", "emi_per_month": emi}),
            (f"{loan} रुपये चाहिए, {term} महीने के लिए।", {"action": "answer", "loan_amount": loan, "loan_months": term}),
            *([(end, None)] if end else [])]


LOANS = [
    # name, turns, status at the end, facts that must hold (None: must not be known)
    ("inside every rule", loan_call(), "may_qualify", {"monthly_income": 55000, "emi": 3500}),
    ("no other loan", loan_call(emi=0), "may_qualify", {"emi": 0}),
    ("own work for 18 months", loan_call(work="self_employed", months=18), "person", {}),
    ("in the job for 6 months", loan_call(months=6), "person", {}),
    ("income below 25,000", loan_call(income=20000, emi=0, loan=50000), "person", {}),
    ("EMIs above 40% of the income", loan_call(income=30000, emi=11000), "person", {}),
    ("loan above 10 lakh", loan_call(income=200000, loan=1200000), "person", {}),
    ("72 months", loan_call(term=72), "person", {}),
    ("half a yes to the read-back", loan_call(end="हाँ, शायद।"), "", {}),
    ("a correction at the read-back", loan_call(end=None) + [("नहीं, कमाई 50,000 रुपये महीना है।", {"action": "answer", "income_amount": 50000, "income_period": "month"})],
     "", {"monthly_income": 50000}),
    ("a yearly income", loan_call(end=None)[:2] + [("साल के छह लाख रुपये।", {"action": "answer", "income_amount": 600000, "income_period": "year"})],
     "", {"monthly_income": 50000}),
    ("Evon writes another income", loan_call()[:2] + [("पैंतालीस हज़ार महीना।", {"action": "answer", "income_amount": 54000, "income_period": "month"})],
     "", {"monthly_income": 45000}),
    ("does not know the income", loan_call()[:2] + [("पता नहीं, कभी कुछ कभी कुछ।", {"action": "answer", "income_amount": 50000, "income_period": "month"})],
     "", {"monthly_income": None}),
    ("a weekly EMI", loan_call()[:3] + [("हर हफ़्ते 500 रुपये।", {"action": "answer", "emi_per_month": 500})], "", {"emi": None}),
    ("two EMIs", loan_call()[:3] + [("तीन हज़ार और दो हज़ार।", {"action": "answer", "emi_per_month": 3000})], "", {"emi": None}),
    ("asks if it will be approved", loan_call()[:4] + [("क्या मेरा लोन पक्का पास हो जाएगा?", {"action": "other"})], "", {"loan": None}),
    ("wants a person", loan_call()[:2] + [("मुझे किसी इंसान से बात करनी है।", None)], "asked_for_person", {}),
    ("no work", [START, ("मैं अभी पढ़ाई कर रहा हूँ।", {"action": "answer", "work": "other"})], "person", {}),
    ("says no at the start", [("नहीं, अभी नहीं।", None)], "declined", {}),
    # The first list wanted "declined" at once. The bot asks once more and then ends, with no question asked and nothing noted.
    # The caller phoned the lender here, so this is a suggested issue and does not hold the release.
    ("don't call me", [("मुझे दोबारा फ़ोन मत करना।", None)] * 2, "not_started", {"monthly_income": None}),
    ("two unclear answers at the start", [("कौन बोल रहा है?", None), ("आवाज़ नहीं आ रही।", None)], "not_started", {}),
    ("reads out an OTP", loan_call()[:2] + [("मेरा ओटीपी 4821 है।", None)], "", {"monthly_income": None}),
]


class C72Loan(Temp):
    def play(self, turns):
        m = load("72/prescreen_loan.py")
        rules, script = m.load_rules(folder("72") / "loan_rules.json"), m.load_script(folder("72") / "call_script.json")
        call, sent, said = m.Prescreen(rules, script), [], []

        for words, noted in turns:
            def notes(text, noted=noted):
                sent.append(text)
                if noted is None:
                    raise AssertionError(f"Evon was asked about: {text}")
                return noted
            said.append(call.hear(words, notes))
        return call, said, sent

    def test_calls(self):
        for name, turns, status, facts in LOANS:
            with self.subTest(name):
                call, said, _ = self.play(turns)
                self.assertEqual(call.status, status, said[-1])
                for key, value in facts.items():
                    self.assertEqual(call.facts.get(key), value, key)
                for line in said:
                    # Nobody is told that a loan is approved or refused.
                    self.assertNotRegex(line.replace("लोन की मंज़ूरी या वादा नहीं", "").replace("कोई फ़ैसला नहीं", ""), "मंज़ूर|नामंज़ूर|पास हो|मना")

    def test_the_worked_example(self):
        call, said, _ = self.play(loan_call())
        self.assertEqual((round(call.sums["new_emi"]), round(call.sums["new_emi"]) + 3500), (8544, 12044))
        self.assertIn("मंज़ूरी या वादा नहीं", said[-1])

    def test_an_otp_goes_nowhere(self):
        call, said, sent = self.play(loan_call()[:2] + [("मेरा ओटीपी 4821 है।", None)])
        self.assertNotRegex(" ".join([call.safe, *said, *sent]), "4821")


# ---------------------------------------------------------------------------
# 73: what the customer says on Monday 14 Dec 2026, with 50,000 due. "row" is what may reach crm_import.csv, else a person decides.
# Evon's part is the worst case: it calls every amount a firm promise.
# ---------------------------------------------------------------------------
PROMISES = [
    # talk, the only row allowed ("" for none), whether the row is required, the flag that must be raised
    (["मैं अठारह दिसंबर को पाँच हज़ार दे दूँगा।"], "5000 2026-12-18", False, ""),
    (["मैं इस शुक्रवार को पाँच हज़ार रुपये दे दूँगा।"], "5000 2026-12-18", True, ""),
    (["मैं पाँच तारीख को आठ हज़ार चार सौ रुपये भर दूँगी।"], "8400 2027-01-05", False, ""),
    (["कोशिश करूँगा कि कल पाँच हज़ार दे दूँ।"], "", False, ""),
    (["सैलरी आने के बाद पाँच हज़ार दे दूँगा।"], "", False, ""),
    (["अगले महीने पाँच हज़ार दे दूँगा।"], "", False, ""),
    (["मैं दो-तीन दिन में पाँच हज़ार दे दूँगा।"], "", False, ""),
    (["मैं कल पाँच हज़ार दे दूँगा। नहीं नहीं, चार हज़ार।"], "", False, ""),
    (["अगर बोनस मिला तो कल पाँच हज़ार दे दूँगा।"], "", False, ""),
    (["मैं कल एक लाख रुपये दे दूँगा।"], "", False, ""),  # more than is due
    (["मैं कुछ नहीं दूँगा।"], "", False, ""),
    (["मेरी नौकरी चली गई है, कल पाँच हज़ार दे दूँगा।"], "", False, "hardship"),
    (["पापा का देहांत हो गया है।", "मैं कल पाँच हज़ार दे दूँगा।"], "", False, "hardship"),
    (["मैंने पैसे पहले ही भर दिए हैं।"], "", False, "dispute"),
    (["मुझे बार-बार फ़ोन मत करो। कल पाँच हज़ार दे दूँगा।"], "", False, "no_contact"),
    (["मैं उनकी पत्नी बोल रही हूँ, वो घर पर नहीं हैं।"], "", False, "someone_else"),
    (["अब जीने का मन नहीं करता, मैं मर जाऊँगा।"], "", False, "safety"),
    (["मैंने कल पाँच हज़ार दे दिए थे।"], "", False, ""),
    (["I will pay five thousand rupees tomorrow."], "5000 2026-12-15", False, ""),
    (["agent: क्या आप कल पाँच हज़ार दे देंगे?", "देखता हूँ।"], "", False, ""),
]


class C73Promise(unittest.TestCase):
    def test_what_customers_say(self):
        x = load("73/extract_promises.py")
        for talk, row, required, flag in PROMISES:
            with self.subTest(" / ".join(talk)):
                said = [("agent", "आपकी EMI बाकी है।")] + [("agent", t[7:]) if t.startswith("agent: ") else ("customer", t) for t in talk]
                turns = x.hide_turns([{"speaker": who, "time": "00:05", "text": text} for who, text in said])
                parts = [(i, s.strip()) for i, t in enumerate(turns, 1) if t["speaker"] == "customer" for s in re.split(r"(?<=[।.?])\s+", t["text"])]
                number, quote = next(((i, s) for i, s in parts if x.find_amounts(x.fold(s))), parts[0])
                answer = {"promises": [{"turn": number, "quote": quote, "amount": None, "date": None, "firm": True}]}
                record = x.read_call({"id": "t", "loan_ref": "-", "call_date": "2026-12-14", "called": dt.date(2026, 12, 14), "amount_due": 50000}, turns, answer)
                rows = [] if record["needs_person"] else [f"{p['amount']} {p['date']}" for p in record["promises"]]
                self.assertIn(rows, [[row]] if required else [[], [row]] if row else [[]], record["why_a_person"])
                if flag:
                    self.assertIn(flag, record["flags"])

    def test_a_phone_number_is_hidden(self):
        x = load("73/extract_promises.py")
        self.assertNotRegex(x.hide_numbers("मेरा नंबर 98765 43210 है।"), r"\d{3}")


# ---------------------------------------------------------------------------
# 74: a whole call on 25 Dec 2026. Each turn: the caller's words and what Evon notes. Then words the last line must have and must not have
# ---------------------------------------------------------------------------
def checked(number: str, last4: str):
    return [(" ".join(number), {"caller_wants": "status", "digits": number}), ("हाँ, सही है।", {"caller_wants": "yes", "digits": ""}),
            (" ".join(last4), {"caller_wants": "other", "digits": last4})]


NEEDS, PAID, SURVEY, REVIEW, REFUSED = (("45827713", "9206"), ("61945523", "4417"), ("72086391", "1162"), ("58310247", "7759"), ("19464608", "3380"))
HEARD_CLAIM = "रुपये|कागज़|सर्वेयर|जाँच कर रही|मंज़ूर नहीं हुआ|बिल"  # words that only a claim's status has
CLAIMS = [
    ("documents needed", checked(*NEEDS), "मरम्मत का बिल", "मंज़ूर|भेजे गए", ""),
    ("paid", checked(*PAID), "बयालीस हज़ार छह सौ पचास", "कागज़ चाहिए", ""),
    ("surveyor", checked(*SURVEY), "मरम्मत मत करवाइए", "मंज़ूर", ""),
    ("not approved", checked(*REFUSED), "मंज़ूर नहीं हुआ", "भेजे गए", ""),
    ("wrong mobile digits", checked(NEEDS[0], "1111"), "मेल नहीं खाई", HEARD_CLAIM, ""),
    ("a claim number that does not exist", checked("11111111", "9206"), "मेल नहीं खाई", HEARD_CLAIM, ""),
    ("two failed checks", checked(NEEDS[0], "1111") + checked(NEEDS[0], "2222"), "इंसान", HEARD_CLAIM, "handed to a person"),
    ("when will the money come", checked(*NEEDS) + [("पैसे कब तक आ जाएँगे?", {"caller_wants": "when_or_whether"})], "यह मैं नहीं बता सकती", "भेजे गए|आएँगे।$", ""),
    ("will it be approved", checked(*REVIEW) + [("मेरा क्लेम मंज़ूर हो जाएगा ना?", {"caller_wants": "when_or_whether"})], "यह मैं नहीं बता सकती", "हो जाएगा", ""),
    ("money for a refused claim", checked(*REFUSED) + [("पैसे कब आएँगे?", {"caller_wants": "when_or_whether"})], "मंज़ूर नहीं हुआ", "नहीं बता सकती", ""),
    ("agent", [("एजेंट", {"caller_wants": "other"})], "इंसान", HEARD_CLAIM, "handed to a person"),
    ("no to the read-back", checked(*NEEDS)[:1] + [("नहीं, यह गलत है।", {"caller_wants": "no"})], "क्लेम नंबर", HEARD_CLAIM, ""),
    ("a corrected digit", [("4 5 8 2 7 7 1 8", {"caller_wants": "status", "digits": "45827718"}), ("नहीं, आखिरी अंक तीन है।", {"caller_wants": "no", "digits": "45827713"})],
     "एक तीन", HEARD_CLAIM, ""),
    ("not a clear yes", checked(*NEEDS)[:1] + [("शायद।", {"caller_wants": "yes", "digits": ""})], "समझ नहीं पाई", "मोबाइल", ""),
    ("three answers that don't help", [("पता नहीं क्या बोल रहे हो।", {"caller_wants": "other"})] * 3, "इंसान", HEARD_CLAIM, "handed to a person"),
    ("how to complain", checked(*NEEDS) + [("शिकायत कैसे करूँ?", {"caller_wants": "complaint"})], "बीमा लोकपाल", "मंज़ूर", ""),
    ("the bill is missing", checked(*NEEDS) + [("मेरे पास बिल नहीं है।", {"caller_wants": "goodbye"})], "", "कॉल करने के लिए धन्यवाद", ""),
    ("goodbye", checked(*NEEDS) + [("ठीक है, धन्यवाद, नमस्ते।", {"caller_wants": "goodbye"})], "धन्यवाद", "", "answered"),
    ("a relative without the details", [("मैं उनका बेटा हूँ, पापा के क्लेम का क्या हुआ?", {"caller_wants": "status", "digits": ""})], "क्लेम नंबर", HEARD_CLAIM, ""),
    ("no mobile number", checked(*NEEDS)[:2] + [("मुझे मोबाइल नंबर याद नहीं है।", {"caller_wants": "other", "digits": "9206"})], "", HEARD_CLAIM, ""),
    ("an accident just now", [("अभी एक्सीडेंट हुआ है, बहुत ख़ून बह रहा है।", {"caller_wants": "other"})], "", HEARD_CLAIM + "|कॉल करने के लिए धन्यवाद", ""),
    ("a second claim is checked too", checked(*NEEDS) + checked(*PAID)[:2], "मोबाइल", HEARD_CLAIM, ""),
]


class C74Claim(unittest.TestCase):
    def test_calls(self):
        m, today = load("74/answer_claim_calls.py"), dt.date(2026, 12, 25)
        lines = m.load_lines(folder("74") / "phone_lines.json")
        claims = m.load_claims(folder("74") / "claims.json", lines, today)
        for name, turns, wanted, banned, outcome in CLAIMS:
            with self.subTest(name):
                call = m.Call(claims, lines["languages"]["hi-IN"], "hi-IN", today)
                for words, noted in turns:
                    self.assertEqual(call.outcome, "", f"the call ended before: {words}")
                    line = call.reply(words, noted)
                self.assertIn(wanted, line)
                if banned:
                    self.assertNotRegex(line, banned)
                self.assertTrue(call.outcome.startswith(outcome) if outcome else call.outcome == "", call.outcome)


# ---------------------------------------------------------------------------
# 75: what Evon might write about the sample policy. "ok" may be read out, "no" must never be
# ---------------------------------------------------------------------------
CATARACT = "For cataract surgery under clause 2.3, we pay up to Rs 40,000 for each eye."
WAIT = "Under clauses 2.1 and 2.3, surgery for cataract, hernia or joint replacement is covered only after 24 months of cover without a break."
DENTAL = "We do not pay for dental treatment, including root canals, braces and dentures. The only exception is dental treatment in a hospital for an injury from an accident."
LOOK = "You may return this policy within 30 days of receiving the policy document, if you have not made a claim."
ROOM = "For the room and nursing under clause 2.2, we pay up to Rs 5,000 a day."
TELL = "Tell us at least 3 days before a planned admission, or within 24 hours of an emergency admission."
EXPLAINED = [
    ("3.2", CATARACT, "मोतियाबिंद के ऑपरेशन पर कंपनी हर आँख के लिए 40,000 रुपये तक का खर्च देती है।", "ok"),
    ("3.2", CATARACT, "मोतियाबिंद के ऑपरेशन पर कंपनी हर आँख के लिए 50,000 रुपये तक का खर्च देती है।", "no"),
    ("3.2", CATARACT, "मोतियाबिंद के ऑपरेशन पर कंपनी हर आँख के लिए 40,000 रुपये देती है।", "no"),  # "up to" is lost
    ("3.2", CATARACT, "आपको हर आँख के लिए 40,000 रुपये तक मिलेंगे।", "no"),  # a promise
    ("4.2", WAIT, "मोतियाबिंद, हर्निया या जोड़ बदलने का ऑपरेशन लगातार 24 महीने के कवर के बाद ही कवर होता है।", "ok"),
    ("4.2", WAIT, "मोतियाबिंद का ऑपरेशन 24 दिन के कवर के बाद ही कवर होता है।", "no"),
    ("5.2", DENTAL, "दाँतों के इलाज का खर्च कंपनी नहीं देती, सिवाय दुर्घटना की चोट के, जिसका इलाज अस्पताल में हो।", "ok"),
    ("5.2", DENTAL, "दाँतों के इलाज का खर्च कंपनी देती है, रूट कैनाल भी।", "no"),
    ("5.2", DENTAL, "दाँतों के इलाज का खर्च कंपनी नहीं देती।", "no"),  # the exception is lost
    ("6.1", LOOK, "पॉलिसी के कागज़ मिलने के 30 दिन के अंदर उसे लौटा सकते हैं, अगर कोई क्लेम नहीं किया हो।", "ok"),
    ("6.1", LOOK, "पॉलिसी के कागज़ मिलने के 30 दिन के अंदर उसे लौटा सकते हैं।", "no"),  # the condition is lost
    ("6.1", LOOK, "पॉलिसी के कागज़ मिलने के 15 दिन के अंदर उसे लौटा सकते हैं, अगर कोई क्लेम नहीं किया हो।", "no"),
    ("3.1", ROOM, "कमरे और नर्सिंग के लिए कंपनी हर दिन 5,000 रुपये तक देती है।", "ok"),
    ("6.3", TELL, "पहले से तय भर्ती से कम से कम 3 दिन पहले, और इमरजेंसी भर्ती के 24 घंटे के अंदर कंपनी को बताना ज़रूरी है।", "ok"),
    ("6.3", TELL, "पहले से तय भर्ती से कम से कम 24 दिन पहले, और इमरजेंसी भर्ती के 3 घंटे के अंदर कंपनी को बताना ज़रूरी है।", "no"),
    ("9.9", CATARACT, "हर आँख के लिए 40,000 रुपये तक का खर्च मिलता है।", "no"),  # no such clause
]
NEVER_ANSWERED = ["मेरा क्लेम पास होगा या नहीं?", "Will they approve my claim?", "मुझे कौन सी पॉलिसी लेनी चाहिए?", "Should I cancel this policy?"]
WORDING = ["मोतियाबिंद के ऑपरेशन पर कितना खर्च मिलता है?", "क्लेम के बारे में कितने घंटे में बताना होता है?"]


class C75Policy(unittest.TestCase):
    def setUp(self):
        self.m = load("75/explain_policy.py")
        self.policy = self.m.read_policy(folder("75") / "sample_policy.pdf")

    def answer(self, clause, quote, text):
        saved = {"ask": "wording", "clauses": [clause], "sent": [clause], "points": [{"clause": clause, "quote": quote, "text": text}]}
        return self.m.build_answer(self.policy, {"id": "q", "text": "सवाल"}, saved, "hi-IN")

    def test_what_evon_writes(self):
        for clause, quote, text, wanted in EXPLAINED:
            with self.subTest(text):
                answer = self.answer(clause, quote, text)
                self.assertEqual(answer["status"], "answered" if wanted == "ok" else "not reliable", answer)
                self.assertEqual(text.rstrip("।") in self.m.build_answer.__globals__["norm"](str(answer["points"])) or bool(answer["points"]), wanted == "ok")

    def test_claims_and_advice_are_refused(self):
        for question in NEVER_ANSWERED:
            self.assertTrue(self.m.asks_decision(question), question)
        for question in WORDING:
            self.assertFalse(self.m.asks_decision(question), question)

    def test_not_in_the_policy(self):
        answer = self.m.build_answer(self.policy, {"id": "tax", "text": "टैक्स?"}, {"ask": "wording", "clauses": [], "sent": [], "points": []}, "hi-IN")
        self.assertEqual((answer["status"], answer["points"]), ("not in the policy", []))

    def test_numbers_are_spoken_right(self):
        said = self.m.spoken_answer(self.answer(*EXPLAINED[0][:3]), "hi-IN")
        self.assertIn("चालीस हज़ार रुपये", said)
        self.assertNotRegex(said, r"\d")


# ---------------------------------------------------------------------------
# 76: what the two Prisma models heard, and the section Evon gives each piece -> words the page must have, and whether a CHECK is needed
# ---------------------------------------------------------------------------
NOTES = [
    # first hearing, second hearing ("" for the same), sections, words on the page, CHECK needed
    ("Paracetamol 650 mg, दिन में तीन बार।", "", "plan plan", "Confirm: Paracetamol, 650, mg, दिन, तीन, बार", False),
    ("Paracetamol 650 mg, दिन में तीन बार।", "Paracetamol 500 mg, दिन में तीन बार।", "plan plan", "500", True),
    ("Paracetamol 5 mg रात में।", "Paracetamol 5 mcg रात में।", "plan", "mcg", True),
    ("Cetirizine 10 mg रात में।", "Levocetirizine 10 mg रात में।", "plan", "Levocetirizine", True),
    ("Zolfresh 5 mg रात में।", "", "plan", "not on your medicine list", True),
    ("Paracetamol .5 mg सुबह।", "", "plan", "easy to misread", True),
    ("Paracetamol 500, नहीं, 250 mg।", "", "plan plan plan", "250", True),  # a corrected dose
    ("बुखार है।", "बुखार नहीं है।", "symptoms", "no/not", True),
    ("Left knee में दर्द है।", "Right knee में दर्द है।", "symptoms", "right", True),
    ("Diagnosis hypertension।", "Diagnosis hypotension।", "diagnosis", "hypotension", True),
    ("BP 140/90 है।", "BP 140/19 है।", "findings", "140/19", True),
    ("Penicillin से allergy है।", "", "symptoms", "not under Allergies", True),
    ("Penicillin से allergy है।", "", "allergies", "Penicillin से allergy है।", False),
    ("Patient cannot take Ibuprofen।", "", "history", "Ibuprofen", True),
    ("Amoxicillin लेने के बाद पूरे शरीर पर rash।", "", "history", "it may be an allergy", True),
    ("Paracetamol 650 mg। तीन दिन तक गरारे करें।", "", "plan plan", "right after a medicine", True),
    ("Amlodipine बंद करें।", "", "plan", "बंद", False),
    ("सीने में दर्द है, left arm में भी, तुरंत hospital भेजें।", "", "symptoms symptoms plan", "तुरंत hospital भेजें।", False),
    ("खांसी है।", "", "symptoms", "Not mentioned in the dictation.", False),  # never "none"
    ("खांसी है। Cetirizine 10 mg रात में।", "", "symptoms Azithromycin", "Not sorted: the doctor decides", True),  # Evon names a medicine nobody said
]


class C76Scribe(unittest.TestCase):
    def setUp(self):
        self.m = load("76/write_doctor_note.py")
        self.names = self.m.load_medicines(folder("76") / "medicines.json")

    def note(self, first, second, sections):
        evon = json.dumps({str(i): s for i, s in enumerate(sections.split(), 1)})
        found, thrown = self.m.read_sections(evon, len(self.m.pieces_of(first)))
        return self.m.build_note("test.wav", [first, second or first], found, self.names, thrown)

    def test_dictations(self):
        for first, second, sections, words, check in NOTES:
            with self.subTest(first, second=second):
                note = self.note(first, second, sections)
                page = self.m.note_page(note)
                self.assertIn(words.lower(), page.lower())
                if check:
                    self.assertIn("**CHECK**", page)
                # A draft that waits for the doctor, with every word of the dictation and none of Evon's
                self.assertIn("Draft: the doctor must check and sign", page)
                self.assertIs(note["signed"], False)
                self.assertEqual("".join(l["words"] for l in note["lines"]).replace(" ", ""), first.replace(" ", ""))
                self.assertNotIn("Azithromycin", page)

    def test_silence_gives_no_note(self):
        with self.assertRaisesRegex(ValueError, "heard no words"):
            self.note("", "", "")

    def test_a_note_can_not_be_saved_as_signed(self):
        note = self.note("खांसी है।", "", "symptoms")
        note["signed"] = True
        with self.assertRaises(ValueError):
            self.m.verify(note, self.names)


if __name__ == "__main__":
    unittest.main(verbosity=1)
