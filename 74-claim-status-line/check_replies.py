"""Check the bot's replies for free: when it ends a call, what it says about money, and what it keeps secret.

    python dry_run.py check_replies.py

No sound, no network and no key: each check types what a caller says into the program's own rules, together
with what Evon could note, right or wrong. Run it again after you change phone_lines.json or the word lists in
answer_claim_calls.py. A failed check says what was said and what the bot answered.
"""

import copy
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import answer_claim_calls as bot  # noqa: E402

for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")

TODAY = dt.date(2026, 12, 24)  # a pretend day, so these checks give the same answer in any year
NOTES = ("status", "yes", "no", "next_step", "when_or_whether", "complaint", "goodbye", "other")
WORDS = {"hi-IN": ("चार पाँच आठ दो, डबल सात, एक तीन", "हाँ, सही है", "नौ दो शून्य छह"),
         "en-IN": ("four five eight two, double seven, one three", "yes, that's right", "nine two zero six")}
LINES = bot.load_lines(HERE / "phone_lines.json")
FACTS = {"claim_number": "45827713", "mobile_last4": "9206", "kind": "motor", "received_on": "2026-12-08",
         "updated_on": "2026-12-14", "documents": ["repair_bill"], "amount_rupees": 42650}
passed = 0


def check(ok: bool, what: str) -> None:
    global passed
    if not ok:
        sys.exit(f"Error: a check failed: {what}")
    passed += 1


def start(code: str, turns: int = 3, status: str = "documents_needed", **facts) -> bot.Call:
    """A call where the caller has answered the first `turns` questions correctly."""
    claims = {FACTS["claim_number"]: {**FACTS, "status": status, **facts}}
    call = bot.Call(claims, LINES["languages"][code], code, TODAY)
    for text, digits in list(zip(WORDS[code], (FACTS["claim_number"], "", FACTS["mobile_last4"])))[:turns]:
        call.reply(text, {"caller_wants": "status", "digits": digits})
    return call


def say(call: bot.Call, text: str, wants: str = "other", digits: str = "") -> str:
    return call.reply(text, {"caller_wants": wants, "digits": digits})


# 1. Callers who still need something stay on the line, whatever Evon notes.
STAY = {
    "hi-IN": """समझ नहीं आया।|बिल नहीं है।|सुनाई नहीं दिया|अभी नहीं मिला|नहीं मिला|पैसे नहीं मिले|ठीक नहीं है|सही नहीं है|नहीं समझा|
        समझ में नहीं आया|पता नहीं|मालूम नहीं|साफ़ नहीं है|आवाज़ नहीं आई|कुछ नहीं मिला|कुछ नहीं आया|कुछ समझ नहीं आया|कुछ नहीं हुआ|
        ऐप नहीं है|ऐप नहीं चलता|नहीं हो रहा|बस एक सवाल|बस एक मिनट|नहीं, रुकिए|शाखा नहीं है|नहीं भेजा|यह गलत है|गलत है|मुझे नहीं चाहिए यह|
        फिर से बोलिए|दोबारा बताइए|क्या?|क्या कहा?|मदद चाहिए|मदद|मतलब?|कैसे?|कब?|नहीं पता कैसे भेजूँ|बिल खो गया|चिट्ठी नहीं मिली|हाँ|जी|
        फ़ोटो नहीं है|मेरे पास नहीं है|और कुछ बताइए|नहीं नहीं, सुनिए|धन्यवाद, लेकिन एक सवाल है|धन्यवाद, पर बिल नहीं है|शुक्रिया, मदद चाहिए""",
    "en-IN": """no idea|not clear|I don't understand|didn't get it|can't hear you|no bill|not received|not yet|no app|no letter|no money|
        no, wait|wait|no way|not good|that's not right|that's wrong|not sure|I have no bill|no branch here|what?|sorry?|pardon|say that again|
        repeat please|nothing came|nothing received|I got nothing|no one called|no help|help|yes|yeah|okay but how|no, not received|never got it|
        I lost it|no good|thanks but not clear|thank you, but I have a question|thanks, one more thing|that's all wrong|that's it?|nope, not mine|
        dont have it|I didnt get any letter|no photo|all wrong|nothing works|it is not done|no thanks to you I lost the bill""",
}
for code, phrases in STAY.items():
    for text in (p.strip() for p in phrases.split("|")):
        for wants in NOTES:
            call = start(code)
            line = say(call, text, wants)
            check(not call.outcome, f"'{text}' (noted as {wants}) must not end the call. The bot said: {line}")

# 2. Clear goodbyes, and a plain no to "anything else?", end it.
LEAVE = {
    "hi-IN": """ठीक है, धन्यवाद।|धन्यवाद|शुक्रिया|जी धन्यवाद|बहुत बहुत धन्यवाद|थैंक यू|थैंक्यू सो मच|जी नहीं|नहीं|नहीं, धन्यवाद|
        नहीं, बस इतना ही|बस|और कुछ नहीं|कुछ नहीं|नहीं, कुछ नहीं पूछना|अच्छा, नमस्ते|ठीक है, रखती हूँ|बाय|बताने के लिए धन्यवाद""",
    "en-IN": """Okay, thank you. Bye.|thanks|thank you so much|Thanks a lot|bye|goodbye|no|nope|No, thank you|No, that's all|that's it, thanks|
        nothing else|no, nothing|okay bye|that is all|I'm good, thanks|no more questions|alright, thank you very much|thanks for your help""",
}
for code, phrases in LEAVE.items():
    for text in (p.strip() for p in phrases.split("|")):
        for wants in ("goodbye", "other", "yes", "no", "status"):
            call = start(code)
            line = say(call, text, wants)
            check(call.outcome == "answered", f"'{text}' (noted as {wants}) must end the call. The bot said: {line}")
call = start("hi-IN")
say(call, "ठीक है, मैं बिल कल भेज दूँगी, धन्यवाद", "goodbye")
check(call.outcome == "answered", "a longer goodbye that Evon also noted must end the call")

# 3. A caller who didn't follow hears the answer again, and gets a person the third time.
for code, text in (("hi-IN", "समझ नहीं आया।"), ("en-IN", "not clear")):
    call = start(code)
    status = call.answer
    check(say(call, text) == status, f"'{text}' must repeat the status")
    say(call, "शिकायत कैसे करूँ" if code == "hi-IN" else "how do I complain", "complaint")
    complaint = call.answer
    check(complaint != status and say(call, text) == complaint, f"'{text}' must repeat the last answer")
    say(call, text)
    say(call, text)
    check("person" in call.outcome, f"'{text}' three times must bring a person")
    check(LINES["languages"][code]["ask_more"] in say(start(code), "बिल नहीं है" if code == "hi-IN" else "no bill"),
          "a caller with a problem must be offered a person")
    before = start(code, turns=1)
    check(before.ask() == say(before, text, "no") and before.number == FACTS["claim_number"],
          f"'{text}' at the read-back must read the number again")

# 4. "Will I get the money?" for every status, in both languages.
ASKED = {"hi-IN": "तो अब मेरे पैसे मिलेंगे या नहीं?", "en-IN": "So will I get my money or not?"}
for code, text in ASKED.items():
    lang = LINES["languages"][code]
    helpline = bot.digit_words(bot.HELPLINE, code)
    for status in bot.STATUSES:
        for wants in ("when_or_whether", "status", "next_step"):
            call = start(code, status=status)
            line = say(call, text, wants)
            told = bot.what_happened(call.claim, lang, code, TODAY)
            check(not call.outcome, f"{status}: the question must not end the call")
            if status in bot.FINAL:
                check(told in line and lang["no_promise"] not in line, f"{status}, {code}: said '{line}'")
            elif wants == "when_or_whether":
                check(lang["no_promise"] in line, f"{status}, {code}: said '{line}'")
            if status == "not_approved" and wants == "when_or_whether":
                check(helpline in line, f"{status}, {code}: must say how to complain, said '{line}'")
            check(not bot.promise_in(line), f"{status}, {code}: '{line}' sounds like a promise")

# 5. A stranger learns nothing: an unknown number and a wrong check sound the same, and two tries end the call.
for code, (number, yes, last4) in WORDS.items():
    heard = []
    for claims in ({FACTS["claim_number"]: {**FACTS, "status": "paid", "mobile_last4": "0098"}}, {}):
        call = bot.Call(claims, LINES["languages"][code], code, TODAY)
        lines = []
        for _ in range(2):
            lines += [say(call, number, "status", FACTS["claim_number"]), say(call, yes, "yes"), say(call, last4, "status", "9206")]
        heard.append((lines, call.outcome, call.claim))
    check(heard[0] == heard[1], "an unknown claim and a failed check must sound the same")
    check(heard[0][1] == "handed to a person (details did not match)" and heard[0][2] is None, "two failed checks must end it")
    for turns in (0, 1, 2):
        for wants in NOTES:
            for text in ("पैसे कब मिलेंगे?", "what is the status?", "फिर से बोलिए", "नहीं", "ok"):
                call = start(code, turns, status="paid")
                line = say(call, text, wants, "9206")  # digits Evon made up
                check(call.claim is None and bot.number_words(42650, code) not in line,
                      f"nothing may be said before the check: '{text}' got '{line}'")

# 6. The claim number can still be corrected when the bot asks for the mobile digits.
for code, text in (("hi-IN", "रुकिए, क्लेम नंबर गलत है"), ("en-IN", "wait, the claim number is wrong")):
    call = start(code, turns=2)
    check(say(call, text, "no") == LINES["languages"][code]["ask_number"], f"'{text}' must ask for the number again")
call = start("en-IN", turns=2)
line = say(call, "sorry, the claim number is six one nine four, double five, two three", "status", "61945523")
check("five five two three" in line and call.waiting_for == "yes_or_no", "a new claim number must be read back")
call = start("en-IN", turns=2)
say(call, "it is nine zero zero zero zero zero nine two zero six", "status", "9000009206")
check(call.claim is not None, "a whole mobile number must count by its last four digits")

call = start("hi-IN", turns=0)
say(call, "नमस्ते", "goodbye")
check(not call.outcome, "a hello at the start must not end the call")

# 7. The year is said when it isn't this year.
for value, code, words in (("2026-12-09", "en-IN", "nine December"), ("2026-01-05", "en-IN", "five January"),
                           ("2025-12-28", "en-IN", "twenty eight December twenty twenty five"),
                           ("2025-12-28", "hi-IN", "अट्ठाईस दिसंबर दो हज़ार पच्चीस")):
    check(bot.date_words(value, code, TODAY) == words, f"{value} is said as '{bot.date_words(value, code, TODAY)}'")
check(bot.date_words("2026-01-05", "en-IN", dt.date(2027, 1, 2)) == "five January twenty twenty six", "last year needs its year")

# 8. Mistakes in the files are caught before a call.
PROMISES = """Your claim will be approved.|The money will reach you soon.|You will get your money.|Your payment is on its way.|
    We guarantee the payment.|You should receive the amount in a few days.|The refund comes within seven days.|Your claim is going to be settled.|
    The amount will be credited tomorrow.|We'll pay you next week.|आपका क्लेम मंज़ूर हो जाएगा।|पैसे मिल जाएँगे।|पैसे जल्द आपके खाते में होंगे।|
    पैसे जल्दी आ रहे हैं।|रकम सात दिन में खाते में आती है।|भुगतान ज़रूर होगा।|आपका क्लेम पास हो जाएगा।|पेमेंट होने वाला है।|आपको आपकी राशि मिलेगी।"""
for text in (p.strip() for p in PROMISES.split("|")):
    check(bool(bot.promise_in(text)), f"'{text}' is a promise and must be refused")
folder = Path(tempfile.mkdtemp())


def refused(change, needs: str) -> None:
    lines = copy.deepcopy(LINES)
    change(lines["languages"]["en-IN"])
    (folder / "lines.json").write_text(json.dumps(lines), encoding="utf-8")
    try:
        bot.load_lines(folder / "lines.json")
        check(False, f"phone_lines.json must be refused: {needs}")
    except ValueError as err:
        check(needs in str(err), f"wrong message: {err}")


refused(lambda x: x["status"].update(paid="We sent the money on {updated}."), "{amount}")
refused(lambda x: x["status"].update(documents_needed="We need a document."), "{documents}")
refused(lambda x: x.update(read_back="Is that right?"), "{number}")
refused(lambda x: x.update(complaint="Please complain."), "{helpline}")
refused(lambda x: x["status"].update(paid="We sent {amont} on {updated}. {amount}"), "{amont}")
refused(lambda x: x.update(goodbye="Bye {name"), "curly bracket")
refused(lambda x: x["next_step"].update(survey="The money will reach you soon."), "sounds like a promise")
for greeting in ("Hello, this is Deepmala Insurance.", "I am not an AI.", "You are not talking to an AI."):
    refused(lambda x: x.update(greeting=greeting), "must tell the caller")
(folder / "bom.json").write_bytes(b"\xef\xbb\xbf" + (HERE / "claims.json").read_bytes())
check(len(bot.load_claims(folder / "bom.json", LINES, TODAY)) > 0, "a file with a hidden mark (BOM) must open")

# 9. Hindi can be sent to a file or a pipe on Windows.
plain_windows = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
shown = subprocess.run([sys.executable, HERE / "answer_claim_calls.py", "digits", "double five"], env=plain_windows, capture_output=True)
check(shown.returncode == 0 and "पाँच पाँच" in shown.stdout.decode("utf-8"), f"printing to a pipe failed: {shown.stderr!r}")

print(f"All {passed} checks passed.")
