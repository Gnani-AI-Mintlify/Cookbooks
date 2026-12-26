"""Test how explain_policy.py reads clauses and checks answers, on small made-up policies. Free: no key, nothing sent.

    python dry_run.py test_wording.py

Each test is a way in which an answer could go wrong: a "not covered" that gets lost, a table of contents read as
the policy, a condition that nobody mentions, an amount that changes. Run it after every change to explain_policy.py.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import explain_policy as e

RAN: list[bool] = []


def same(name: str, got, wanted) -> None:
    RAN.append(got == wanted)
    if got != wanted:
        print(f"  FAILED  {name}\n          got:    {got!r}\n          wanted: {wanted!r}")


def policy(*pages: str) -> dict:
    return e.parse_policy(Path("made_up.pdf"), [page.strip() for page in pages])


def wrong(p: dict, clause: str, text: str, quote: str = "", language: str = "hi-IN") -> str:
    """What check_point() finds, or '' if the text passes."""
    return e.check_point(p, {"clause": clause, "quote": quote or p["clauses"][clause]["body"], "text": text}, list(p["clauses"]), language)


def refused(name: str, p: dict, clause: str, text: str, reason: str, **more) -> None:
    found = wrong(p, clause, text, **more)
    same(f"{name}: {text} [{found}]", reason in found and bool(found), True)


def passes(name: str, p: dict, clause: str, text: str, **more) -> None:
    same(f"{name}: {text}", wrong(p, clause, text, **more), "")


def stops(name: str, reason: str, *pages: str) -> None:
    try:
        policy(*pages)
    except ValueError as err:
        same(name, reason in str(err), True)
    else:
        same(name, "no error", reason)


# --- Headers and footers ---

REPEAT = ("""Nila Health Policy, page 1
Section 1: Special conditions
1.1 Physiotherapy. We cover physiotherapy advised by the treating doctor for up to 30 days.
1.2 Hearing aids. The cost of hearing aids and their repair is
not covered.""", """Nila Health Policy, page 2
1.3 Home nursing. We cover a nurse at home for up to 10 days after discharge.
1.4 Spectacles. The cost of spectacles and contact lenses in any clinic is
not covered.""")


def test_headers() -> None:
    p = policy(*REPEAT)
    same("a repeated 'not covered.' stays", [p["clauses"][n]["body"].endswith("not covered.") for n in ("1.2", "1.4")], [True, True])
    same("and makes the clause an exclusion", [p["clauses"][n]["kind"] for n in ("1.2", "1.4")], ["exclusion"] * 2)
    same("the real page header is left out, and listed", p["headers"], ["Nila Health Policy, page 1", "Nila Health Policy, page 2"])
    refused("an excluded item can't be explained as covered", p, "1.2", "कान की मशीन का खर्च कवर है।", "meaning of 'not'")
    p = policy("1.1 Tests. We pay for tests.\n1.2 Stay. We cover a stay of\n30 days", "1.3 Nurse. We cover a nurse for\n45 days", "1.4 Eyes. We cover eye tests.")
    same("numbers that don't follow the page are not a footer", p["clauses"]["1.3"]["body"], "We cover a nurse for 45 days")
    p = policy("Section 5: Exclusions\n5.1 Teeth. We do not pay for dental treatment\nin a clinic, or", "Section 5: Exclusions\nat home.\n5.2 War. We do not pay for war.\n5.3 Sport. We do not pay for diving.")
    same("a section name again on the next page doesn't cut a clause", p["clauses"]["5.1"]["body"], "We do not pay for dental treatment in a clinic, or at home.")


# --- Table of contents and clause numbers ---

BODY = ("""Section 1: Cover
1.1 Hospital stay. We cover room and nursing when the stay is at least 24 hours.
1.2 Ambulance. We pay up to Rs 3,000 for each hospital stay.""", """Section 2: Exclusions
2.1 Adventure sports. We do not pay for injuries from paragliding.
2.2 Waiting for maternity. Maternity is covered only after 24 months of cover.""")


def test_contents() -> None:
    dots = "Contents\nSection 1: Cover\n1.1 Hospital stay ........ 2\n1.2 Ambulance . . . . . . 2\nSection 2: Exclusions\n2.1 Adventure sports ........ 3\n2.2 Waiting for\nmaternity ........ 3"
    bare = "Contents\nSection 1: Cover\n1.1 Hospital stay 2\n1.2 Ambulance 2\nSection 2: Exclusions\n2.1 Adventure sports 3\n2.2 Waiting for maternity 3"
    wanted = {n: c["text"] for n, c in policy(*BODY)["clauses"].items()}
    for name, page in (("dots", dots), ("no dots", bare)):
        p = policy(page, *BODY)
        same(f"contents with {name}: the real clauses are read", {n: c["text"] for n, c in p["clauses"].items()}, wanted)
        same(f"contents with {name}: the pages are right", [c["page"] for c in p["clauses"].values()], [2, 2, 3, 3])
        same(f"contents with {name}: they are listed", len(p["contents"]) >= 4, True)
    stops("a contents list alone is not a policy", "fewer than 3", dots)
    stops("two parts that both have a clause 1.1", "two different clauses with the number 1.1", *BODY, "Annexure\n1.1 Add-on cover. We pay for a nurse at home.")


def test_numbers_at_line_starts() -> None:
    p = policy("""Section 1: Cover
1.1 Hospital stay. We cover room and nursing.
1.2 Critical illness. We pay a lump sum for cancer, up to an amount of INR
2.5 Lakh in a policy year. We do not pay if the illness started in the first
90 Days of the policy, as said in clause
1.4 above, or if the bill is less than
1.5 Times the room rent.
1.3 Vaccines. We pay for vaccines for children.
1.4 Day care. We cover day care surgery.
1.5 Lists. We do not pay for:
1. Dental treatment
2. Glasses
3. Hearing aids
2. Claims
2.1 Telling us. Tell us within 24 hours.""")
    same("amounts and mentions are not clauses", list(p["clauses"]), ["1.1", "1.2", "1.3", "1.4", "1.5", "2.1"])
    same("the wrapped amount stays in its clause", "INR 2.5 Lakh in a policy year" in p["clauses"]["1.2"]["body"], True)
    same("a numbered list stays in its clause", p["clauses"]["1.5"]["body"].endswith("3. Hearing aids"), True)
    same("the next section is still found", p["clauses"]["2.1"]["section"], "Claims")
    p = policy("1.1 Stay. We cover a stay.\n1.2 Tests. We pay for tests.\n1.4 Nurse. We pay for a nurse.\n1.5 Room. We pay for a room.")
    same("a missing number is reported", p["missing"], ["1.3"])


def test_titles_and_parents() -> None:
    p = policy("""Section 2: Conditions
2.1 We do not pay for dental treatment. Root canals and braces are included in this.
2.2 We pay ambulance charges up to Rs. 2,000 for each stay.
2.3 Waiting period 24 months. Cataract and hernia surgery.
2.4 We do not pay for:
2.4.1 Glasses and contact lenses of any kind.
2.4.2 Hearing aids and their batteries.
Section 3: More rules
The company does not pay for any of these.
3.1 Hair. Hair transplants and wigs of any kind.""")
    c = p["clauses"]
    same("a clause without a title keeps its first sentence", c["2.1"]["sentences"][0], "We do not pay for dental treatment.")
    same("'Rs.' does not end a sentence", c["2.2"]["sentences"], ["We pay ambulance charges up to Rs. 2,000 for each stay."])
    same("a title with its own number is not cut off", c["2.3"]["body"].startswith("Waiting period 24 months."), True)
    same("the words above a list count for its parts", [c["2.4.1"]["kind"], c["3.1"]["kind"]], ["exclusion"] * 2)
    refused("a list part under 'we do not pay for'", p, "2.4.1", "चश्मे और लेंस कवर हैं।", "not covered")
    passes("a list part under 'we do not pay for'", p, "2.4.1", "किसी भी तरह के चश्मे और लेंस कवर नहीं हैं।")


# --- What the reader sees and hears ---

def test_whole_clause() -> None:
    p = policy(*BODY, """Section 6: Returning the policy
6.1 Free look. You may return this policy within 30 days.
6.2 Refund. We refund the premium within 7 days of your request. We keep back only the stamp duty and the cost of medical tests.""")
    point = {"clause": "6.2", "quote": "We refund the premium within 7 days of your request.", "text": "कंपनी 7 दिन के अंदर प्रीमियम लौटाती है।"}
    answer = e.build_answer(p, {"id": "q", "text": "?"}, {"ask": "wording", "sent": ["6.2"], "points": [point]}, "hi-IN")
    same("a half-explained clause is noticed", (answer["status"], answer["partly"]), ("answered", ["6.2"]))
    same("and said aloud", "क्लॉज़ छह पॉइंट दो में और भी बातें लिखी हैं" in e.spoken_answer(answer, "hi-IN"), True)
    answer["audio"] = "q.wav"
    with tempfile.TemporaryDirectory() as folder:
        for write, name in ((e.write_html, "a.html"), (e.write_markdown, "a.md")):
            write(Path(folder) / name, p, [answer], "hi-IN")
            page = (Path(folder) / name).read_text(encoding="utf-8")
            same(f"the whole clause is in {name}", "We keep back only the stamp duty and the cost of medical tests." in page, True)
            same(f"with a note in {name}", e.LANGUAGES["hi-IN"]["marked"] in page, True)
    whole = {**point, "quote": p["clauses"]["6.2"]["body"], "text": "कंपनी 7 दिन के अंदर प्रीमियम लौटाती है। वह सिर्फ़ स्टाम्प ड्यूटी और मेडिकल टेस्ट का खर्च काटती है।"}
    same("no note when all of it is explained", e.build_answer(p, {"id": "q", "text": "?"}, {"ask": "wording", "sent": ["6.2"], "points": [whole]}, "hi-IN")["partly"], [])


# --- Amounts, promises and meaning ---

RULES = """1.1 Sum insured. The most we pay in a policy year is Rs 5 lakh for the whole family.
1.2 Delivery. We pay up to Rs. 50,000 for a normal delivery and up to Rs. 75,000 for a caesarean delivery.
1.3 Hernia. Hernia surgery is covered only after two years of cover.
1.4 Tests. We cover tests for 30 days before admission and 60 days after discharge.
1.5 Teeth. We do not pay for dental treatment. The only exception is treatment for an injury from an accident.
1.6 Ambulance. We cover an ambulance, up to Rs 2,000 for each admission.
1.7 Renewal. Treatment between the end date and the renewal date is not covered."""


def test_amounts() -> None:
    p = policy(RULES)
    for text in ("5 रुपये", "₹5", "50 लाख रुपये", "5 करोड़ रुपये"):
        refused("Rs 5 lakh", p, "1.1", f"पूरे परिवार के लिए साल में सीमा {text} है।", "not in the quote")
    for text in ("5 लाख रुपये", "₹5 लाख", "5,00,000 रुपये", "५ लाख रुपये"):
        passes("Rs 5 lakh", p, "1.1", f"पूरे परिवार के लिए एक साल में सीमा {text} है।")
    passes("Rs 5 lakh", p, "1.1", "The company pays at most Rs 5 lakh in a policy year for the whole family.", language="en-IN")
    refused("Rs 5 lakh", p, "1.1", "The company pays at most Rs 5 in a policy year for the whole family.", "not in the quote", language="en-IN")
    refused("swapped amounts", p, "1.2", "सामान्य डिलीवरी पर 75,000 रुपये तक और सिजेरियन पर 50,000 रुपये तक।", "same order")
    refused("swapped days", p, "1.4", "भर्ती से 60 दिन पहले और छुट्टी के 30 दिन बाद तक जाँच कवर है।", "same order")
    passes("a number in words", p, "1.3", "हर्निया की सर्जरी सिर्फ़ 2 साल के बाद कवर है।")
    refused("a number in words", p, "1.3", "हर्निया की सर्जरी सिर्फ़ एक साल के बाद कवर है।", "not in the quote")
    table = policy(RULES + "\n1.8 Limits by plan\nBenefit Silver Gold\nRoom Rs 3,000 Rs 6,000\nICU Rs 6,000 Rs 12,000")
    refused("a table", table, "1.8", "सिल्वर में कमरा 3,000 रुपये, गोल्ड में 6,000 रुपये, आईसीयू 12,000 रुपये।", "looks like a table")
    for text, spoken in (("₹5 लाख", "पाँच लाख रुपये"), ("5 लाख रुपये", "पाँच लाख रुपये"), ("₹5,00,000", "पाँच लाख रुपये"), ("रु. 2.5 लाख", "दो दशमलव पाँच लाख रुपये")):
        same(f"{text} aloud", e.to_speech(text, "hi-IN"), spoken)
    same("Rs 5 lakh aloud", e.to_speech("Rs 5 lakh", "en-IN"), "five lakh rupees")


def test_promises_and_meaning() -> None:
    p = policy(RULES)
    for end in ("का खर्च वापस कर दिया जाएगा", "का खर्च लौटाया जाएगा", "का खर्च मिलेगा", "का खर्च कंपनी उठाएगी", "की भरपाई होगी", "का खर्च भुगतान योग्य है"):
        refused("a promise", p, "1.6", f"हर भर्ती पर एम्बुलेंस पर 2,000 रुपये तक {end}।", "promise")
    passes("no promise", p, "1.6", "हर भर्ती पर कंपनी एम्बुलेंस का खर्च 2,000 रुपये तक देती है।")
    refused("a promise", p, "1.6", "You will get back up to Rs 2,000 for each admission.", "promise", language="en-IN")
    refused("rule and exception turned around", p, "1.5", "कंपनी दाँतों का खर्च देती है, लेकिन दुर्घटना की चोट का खर्च नहीं देती।", "turns the rule")
    passes("rule and exception", p, "1.5", "कंपनी दाँतों का खर्च नहीं देती, लेकिन दुर्घटना की चोट का इलाज इसका अपवाद है।")
    refused("a 'not' about something else", p, "1.7", "बीच का इलाज भी कवर है, कोई दिक्कत नहीं।", "not covered")
    refused("all costs", p, "1.6", "हर भर्ती पर एम्बुलेंस का पूरा खर्च, 2,000 रुपये तक।", "'all' or 'full'")


SHOP = """1.1 Fire. We pay for stock lost in a fire, up to Rs 5,00,000 in a policy year.
2.1 Cash in the safe. We pay for cash stolen from a locked safe, up to Rs 25,000 for each event.
3.1 Hours. Under clause 2.1, cash is covered only between 9 am and 9:30 pm.
4.1 Telling us. Tell us about a loss within 48 hours. For a theft, also file a police report within 24 hours."""


def test_times_and_duties() -> None:
    p = policy(SHOP)
    for text in ("सुबह नौ बजे से रात 9:30 बजे", "सुबह 9 बजे से शाम 9:30 बजे", "सुबह के 9 बजे से रात के 9:30 बजे"):
        passes("times", p, "3.1", f"नकद सिर्फ़ {text} के बीच कवर है।")
    for text in ("रात नौ बजे से सुबह 9:30 बजे", "सुबह दस बजे से रात 9:30 बजे", "9 बजे से 9:30 बजे", "सुबह नौ बजे से रात नौ बजे"):
        refused("other times", p, "3.1", f"नकद सिर्फ़ {text} के बीच कवर है।", "")
    refused("no times", p, "3.1", "नकद सिर्फ़ कुछ घंटों में कवर है।", "leaves out")
    passes("times", p, "3.1", "Cash is covered only from 9 a.m. to 9:30 p.m.", language="en-IN")
    refused("other times", p, "3.1", "Cash is covered only from 9 pm to 9:30 am.", "not in the quote", language="en-IN")
    same("a time aloud", e.to_speech("सुबह 9 बजे से रात 9:30 बजे तक", "hi-IN"), "सुबह नौ बजे से रात नौ तीस बजे तक")
    duty = "नुकसान की जानकारी 48 घंटे के अंदर देनी है। चोरी हो तो पुलिस रिपोर्ट भी 24 घंटे के अंदर दर्ज करानी होगी।"
    passes("a duty", p, "4.1", duty)
    passes("a duty", p, "4.1", "You will have to tell the company within 48 hours. For a theft, file a police report within 24 hours too.", language="en-IN")
    refused("a promise", p, "2.1", "हर घटना पर कंपनी को 25,000 रुपये तक का भुगतान करना होगा।", "promise")
    refused("a promise", p, "2.1", "हर घटना पर 25,000 रुपये तक की भरपाई होगी।", "promise")


def test_lost_points() -> None:
    p = policy(SHOP)
    pays = {"clause": "2.1", "quote": p["clauses"]["2.1"]["body"], "text": "हर घटना पर कंपनी 25,000 रुपये तक देती है।"}
    hours = {"clause": "3.1", "quote": p["clauses"]["3.1"]["body"], "text": "नकद सिर्फ़ सुबह 9 बजे से रात 9:30 बजे के बीच कवर है।"}
    bad = {**hours, "text": "नकद कुछ घंटों में कवर है।"}
    ask = lambda clauses, *points: e.build_answer(p, {"id": "q", "text": "?"}, {"ask": "wording", "clauses": clauses, "sent": ["2.1", "3.1"], "points": list(points)}, "hi-IN")
    good = ask(["2.1", "3.1"], pays, hours)
    same("both explained", (good["status"], [x["clause"] for x in good["points"]]), ("answered", ["2.1", "3.1"]))
    for name, clauses in (("the limit asked about is lost", ["2.1", "3.1"]), ("the best clause is lost", ["3.1", "2.1"])):
        lost = ask(clauses, pays, bad)
        same(name, (lost["status"], lost["points"], set(lost["also"]) >= {"2.1", "3.1"}), ("not reliable", [], True))
        same(f"{name}: no amount is read", "पच्चीस" in e.spoken_answer(lost, "hi-IN"), False)
    hours_only = ask(["2.1", "3.1"], {**pays, "text": "कंपनी 25,000 रुपये तक देती है।"}, hours)
    same("the amount is lost, its limit is not", (hours_only["status"], [x["clause"] for x in hours_only["points"]], hours_only["limited"]), ("answered", ["3.1"], ["2.1"]))
    other = ask(["2.1"], pays, bad)
    same("another limit is lost", (other["status"], other["limited"]), ("answered", ["3.1"]))
    same("and the voice says so", "अधूरा" in e.spoken_answer(other, "hi-IN"), True)
    same("a duty has no limits on paying", e.linked_limits(p, "4.1"), [])


def test_decisions() -> None:
    for question in ("क्या मुझे यह पॉलिसी लेनी चाहिए?", "क्या यह पॉलिसी अच्छी है?", "यह बीमा लूँ या नहीं?", "क्या पॉलिसी रिन्यू करनी चाहिए?", "मेरा क्लेम पास होगा या नहीं?",
                     "कौन सी पॉलिसी लूँ?", "Should I buy this policy?", "Is this policy good for me?", "Will my knee surgery claim be approved?"):
        same(f"fixed reply: {question}", e.asks_decision(question), True)
    for question in ("मोतियाबिंद के ऑपरेशन पर कितना खर्च मिलता है?", "पॉलिसी पसंद न आए तो कितने दिन में लौटा सकते हैं?", "क्या पॉलिसी में दाँतों का इलाज कवर है?",
                     "क्लेम के बारे में कंपनी को कब बताना चाहिए?", "How do I tell you about my claim?", "Is cataract surgery covered by this policy?"):
        same(f"explained: {question}", e.asks_decision(question), False)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            before = RAN.count(False)
            test()
            if RAN.count(False) == before:
                print(f"  ok  {name.removeprefix('test_').replace('_', ' ')}")
    if not all(RAN):
        raise SystemExit(f"Error: {RAN.count(False)} of {len(RAN)} checks failed.")
    print(f"All {len(RAN)} checks passed.")


if __name__ == "__main__":
    main()
