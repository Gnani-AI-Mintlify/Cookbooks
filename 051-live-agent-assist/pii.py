"""pii.py: find and mask personal data in Indian call transcripts (Hindi, English and mixed).

Catches phone numbers (landlines too), Aadhaar, PAN, card numbers, bank account numbers, OTPs, PINs, CVVs, PIN codes,
UPI IDs, customer IDs, email addresses (including spoken ones like "anita dot sharma at example dot com") and any
names you pass in. List each name in every script it may be written in (रमेश and Ramesh). Digits spoken one at a time ("9 8 7 6 ..." or "नौ आठ सात ..."),
in pairs ("पैंतालीस इक्कीस ...") or with pauses between them are read as one number, so they are caught too.

A bare "4719" means nothing until you know the agent asked for an OTP. So go through a call turn by turn
and pass the turn that asked:  redact(text, names, asked=last_ask(earlier_turns))

Limits: this is pattern matching. It does not find names, addresses or dates of birth
it hasn't been told about. IFSC codes, passport, voter ID, licence and vehicle numbers and passwords are found when they are
named ("my passport number is ...") or have an unmistakable shape. It can miss a number given one digit per turn, and an email said
without "at" or "dot" unless the agent had just asked for it. What was asked is understood in Hindi and English only.
Review a sample of its output before you rely on it, and
use a reviewed PII service for production. Shared by cookbooks 48 and 51.
"""
from __future__ import annotations

import re

DIGIT_WORDS = {
    # Hindi / Marathi
    "शून्य": "0", "ज़ीरो": "0", "जीरो": "0", "एक": "1", "दो": "2", "तीन": "3", "चार": "4", "पाँच": "5", "पांच": "5",
    "छह": "6", "छः": "6", "सात": "7", "आठ": "8", "नौ": "9", "दोन": "2", "पाच": "5", "सहा": "6", "नऊ": "9",
    # English
    "zero": "0", "oh": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
    "seven": "7", "eight": "8", "nine": "9",
    # Tamil
    "பூஜ்யம்": "0", "ஒன்று": "1", "இரண்டு": "2", "மூன்று": "3", "நான்கு": "4", "ஐந்து": "5", "ஆறு": "6",
    "ஏழு": "7", "எட்டு": "8", "ஒன்பது": "9",
}
_DIGIT_WORD_RE = re.compile(r"(?<!\w)(" + "|".join(sorted(map(re.escape, DIGIT_WORDS), key=len, reverse=True)) + r")(?!\w)", re.I)
_NATIVE_DIGITS = str.maketrans("०१२३४५६७८९௦௧௨௩௪௫௬௭௮௯০১২৩৪৫৬৭৮৯", "0123456789" * 3)

# 10 to 99, for codes said in pairs: "सैंतालीस उन्नीस" is 47 19
_HINDI_10_99 = (
    "दस ग्यारह बारह तेरह चौदह पंद्रह/पन्द्रह सोलह सत्रह/सत्तरह अठारह/अट्ठारह उन्नीस "
    "बीस इक्कीस बाईस/बाइस तेईस/तेइस चौबीस पच्चीस छब्बीस सत्ताईस/सत्ताइस अट्ठाईस/अठाईस/अट्ठाइस उनतीस/उन्तीस "
    "तीस इकतीस/इकत्तीस बत्तीस तैंतीस/तेंतीस चौंतीस/चौतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस/उन्तालीस "
    "चालीस इकतालीस बयालीस/ब्यालीस तैंतालीस/तिरालीस चवालीस/चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास/उन्चास "
    "पचास इक्यावन/इकयावन बावन तिरपन/तिरेपन चौवन/चौव्वन पचपन छप्पन सत्तावन अट्ठावन/अठावन उनसठ "
    "साठ इकसठ बासठ तिरसठ/तिरेसठ चौंसठ/चौसठ पैंसठ छियासठ सड़सठ/सरसठ अड़सठ उनहत्तर "
    "सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर/सतत्तर अठहत्तर उन्यासी/उनासी "
    "अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी/अठासी नवासी "
    "नब्बे इक्यानवे/इक्यानबे बानवे/बानबे तिरानवे/तिरानबे चौरानवे/चौरानबे पचानवे/पंचानवे/पचानबे/पंचानबे छियानवे/छियानबे "
    "सत्तानवे/सत्तानबे अट्ठानवे/अट्ठानबे/अठानवे/अठानबे निन्यानवे/निन्यानबे"
).split()
_TENS = {"twenty": "2", "thirty": "3", "forty": "4", "fifty": "5", "sixty": "6", "seventy": "7", "eighty": "8", "ninety": "9"}
_TEENS = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_REPEAT = {"double": 2, "डबल": 2, "triple": 3, "ट्रिपल": 3}

_NUMBER_WORDS = {**DIGIT_WORDS, **{w: str(n) for n, words in enumerate(_HINDI_10_99, 10) for w in words.split("/")},
                 **{w: str(n) for n, w in enumerate(_TEENS, 10)}, **{w: d + "0" for w, d in _TENS.items()}}


def said_digits(word: str) -> str:
    """'सात' -> '7', 'सैंतालीस' -> '47', '4719' -> '4719', and '' for any other word."""
    return word if word.isdigit() else _NUMBER_WORDS.get(word, "")


# The letters of a PAN said one by one: "ए बी सी पी ई एक दो तीन चार एफ"
_LETTERS = {hindi: "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i] for i, names in enumerate(
    "ए बी सी डी ई एफ/एफ़ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी डब्ल्यू एक्स वाई ज़ेड/जेड/ज़ैड".split()) for hindi in names.split("/")}
_LETTER = r"(?:[A-Z]|" + "|".join(sorted(_LETTERS, key=len, reverse=True)) + r")"
_SPACED_PAN = re.compile(r"(?<!\S)(?:[A-Z]{5}|[A-Z]{3}[ -]?[A-Z]{2}|" + _LETTER + r"(?:[ ,-]+" + _LETTER + r"){4})[ ,-]*"
                         r"\d(?:[ -]?\d){3}[ ,-]*" + _LETTER + r"(?=[\s।,.?!]|$)")
_NOT_PAN = re.compile(r"(?:BLOCK|CLASS|FLOOR|PHASE|TOWER|HOUSE|ROUTE|GRADE|MODEL|MARCH|APRIL|INDIA|DELHI|TRAIN|ORDER)\b")

_ACCOUNT = r"(?:account|a/c|अकाउंट|अकाउण्ट|खाता|खाते)"
_MONEY_NEXT = r"(?! ?(?:rupee|rs\b|रुप|रूप|/-|₹|lakh|लाख|thousand|हज़ार|हजार))"
_MONEY_WORDS = r"debit|credit|balance|जमा|रुप|\brs\b|₹"
_DATE = r"(?:\d{1,2}[-/ ]\d{1,2}[-/ ]\d{4}|(?:19|20)\d{2}-(?:19|20)?\d{2}(?:-\d{2})?)(?!\d)"

PATTERNS = [
    # Prisma can write an address with spaces around "@" and ".": "anita.sharma @ example.com"
    ("EMAIL", re.compile(r"(?<![\w.+-])[\w.+-]+ ?@ ?[\w-]+(?:\.[A-Za-z]{2,}| ?\. ?[a-z]{2,}| ?\. ?[A-Z]{2,}(?![a-z]))+(?![\w])")),
    ("PAN", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.I)),
    ("PAN", _SPACED_PAN),
    ("PAN", re.compile(r"(?:\bpan\b|पैन)\D{0,25}?\b([A-Z]{5}[ -]?\d{4}[ -]?[A-Z])\b", re.I)),
    ("CARD", re.compile(r"(?<!\d)(?:\d[ -]?){15,18}\d(?!\d)")),
    # Ten digits however they are split: "987 654 3210", "(98765) 43210", and "987654। 3210" across a pause
    ("PHONE", re.compile(r"(?<!\d)(?<!\d\.)(?:\+?91[ .-]*|0)?\(?[6-9](?:(?:(?<=\d{3})(?:[ -]{1,3}|\) ?)(?=\d{3})|(?<=\d{5})(?:\.| ?/ ?)(?=\d{5}))?\d){9}(?!\d)")),
    ("PHONE", re.compile(r"(?<!\d)(?<!\d\.)(?!\d+00[।.,])[6-9](?:(?:(?<=\d{4})[।.,]+ +(?=\d{4}))?\d){9}(?!\d)" + _MONEY_NEXT)),
    ("ACCOUNT", re.compile(_ACCOUNT + r"(?:(?!debit|credit|balance|जमा|रुप|\brs\b|₹)\D){0,25}(?!" + _DATE + r")"
                           r"(\d(?:[ -]?\d){7,17})(?!\d)" + _MONEY_NEXT, re.I)),
    ("AADHAAR", re.compile(r"(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)")),
    ("ACCOUNT", re.compile(r"(?<!\d)\d{9,18}(?!\d)")),
    ("PINCODE", re.compile(r"(?:pin ?code|पिन ?कोड)\D{0,15}(\d{6})(?!\d)", re.I)),
    ("OTP", re.compile(r"(?:otp|ओटीपी|pin(?! ?code)|पिन(?! ?कोड))\D{0,15}(\d{4,6})(?!\d)", re.I)),
]

# A 12-digit number right after "account" is an account number, not Aadhaar.
_ACCOUNT_CONTEXT = re.compile(_ACCOUNT + r"\D*$", re.I)


# --- how people say an email, a PAN or a code ---

# An email read out: "anita dot sharma at the rate example dot com", "राकेश डॉट वर्मा एट द रेट एग्ज़ाम्पल डॉट कॉम".
# Every repeat below is limited, and a word never contains the signs that join words, so odd text can't slow the search down.
WORD = r"[^\s@।,.?!;:()\[\]\"'’|/_-]+"
DOT = r"(?:dot|डॉट|डाट|डौट|डोट)"
LINE = r"(?:underscore|अंडरस्कोर|hyphen|हाइफ़न|हाइफन|dash|डैश)"
JOIN = r"(?:[._-]{1,3}|\s{1,3}(?:" + DOT + "|" + LINE + r")\s{1,3})"
AT_RATE = r"(?:(?:at|एट|ऐट|अट)\s{1,3}(?:(?:the|द|दि|दी|डी)\s{1,3})?(?:rate|रेट))"
MAILBOX = r"(?:gmail|yahoo|hotmail|outlook|rediffmail|जीमेल|जी\s?मेल|याहू|हॉटमेल|आउटलुक|रेडिफमेल|रेडिफ़मेल)"
AT_SITE_RE = re.compile(r"\s{1,3}(?:(?:the|द|दि|दी|डी)\s|rate|रेट|" + MAILBOX + "|" + WORD + r"\s{1,3}" + DOT + r"\s)", re.I)  # "एट" is "at" before these
EMAIL_SHAPE_RE = re.compile(r"(?<![^\s(\"'])(?P<local>" + WORD + "(?:" + JOIN + WORD + r"){0,8})(?:\s{1,3}(?P<rate>" + AT_RATE + r")\s{1,3}|\s{0,3}(?P<sign>@)\s{0,3}"
                            r"|\s{1,3}(?:at|एट|ऐट)\s{1,3})(?P<site>(?:" + MAILBOX + "|" + WORD + ")(?:" + JOIN + WORD + r"){0,6})(?=[\s।,.?!;:)\"']|$)", re.I)
# Half an email, when the turn before asked for one: "anita dot sharma", then "at the rate example dot com".
HALF_EMAIL_RE = re.compile(r"(?<!\S)(?:(?:" + AT_RATE + r"|at|एट|ऐट|" + WORD + r")\s{1,3})?" + MAILBOX + "(?:" + JOIN + WORD + r"){0,6}(?!\w)"
                           r"|(?<!\S)" + WORD + r"(?:(?:_|\.(?=[A-Za-z]{2})|\s{1,3}(?:" + DOT + r"|underscore|अंडरस्कोर)\s{1,3})" + WORD + "){1,8}", re.I)
EMAIL_CUE_RE = re.compile(r"(?:e-?mail|ईमेल|ई-मेल|मेल आईडी|mail id)(?:\s(?:id|address|आईडी|आइडी|एड्रेस))?(?:\s(?:is|है))?[\s:,]{1,3}(?!(?:is|है|id|address|आईडी)\s)"
                          r"((?:" + WORD + r"\s{1,3}){1,4})$", re.I)
SITE_ENDS = {"com", "in", "co", "org", "net", "edu", "gov", "io", "info", "biz"}
# "Pay me at ...", "The rate is at ...": the word before "at" is not half of an address.
NOT_LOCAL = set("in me us it them him her you i we is am are was were be been now here there today tomorrow back online home office loan rate rates interest "
                "available buy bought order ordered live lives living stay staying work working look arrive reach reached call visit shop "
                "shopping meet meeting due open opens closes start starts login account booked price fixed flat house branch store stopped"
                .split())


# English digits that Prisma wrote in Hindi script: "फोर सेवन वन नाइन"
LOAN_DIGITS = {"जीरो": "शून्य", "वन": "एक", "टू": "दो", "थ्री": "तीन", "थ्रि": "तीन", "फोर": "चार", "फाइव": "पाँच", "फाईव": "पाँच", "सिक्स": "छह",
               "सेवन": "सात", "सेवेन": "सात", "एट": "आठ", "ऐट": "आठ", "नाइन": "नौ", "नाईन": "नौ"}
LOAN_REPEATS = {"डबल": 2, "ट्रिपल": 3, "double": 2, "triple": 3}


def loan_digit(word: str) -> str:
    """'फ़ोर' and 'फोर' -> 'चार', and '' for any other word."""
    return LOAN_DIGITS.get(word.replace("\u095b", "ज").replace("\u095e", "फ").replace("\u093c", ""), "")


def loan_digits(text: str, asked: str = "", least: int = 4) -> str:
    """'फोर सेवन वन नाइन' -> 'चार सात एक नौ', so the rules for Hindi digits find it.

    Only in a run of 4 digits or more (3 after a question, 2 if the answer is nothing else), because एट also means 'at'."""
    words = list(re.finditer(r"[^\s,।.?!-]+", text))
    if asked and asked_kinds(asked)[0]:
        least = 2 if all(loan_digit(w[0]) or said_digits(w[0].lower()) or w[0] in LOAN_REPEATS for w in words) else 3
    out, pos, i = [], 0, 0
    while i < len(words):
        j, count, sure, times = i, 0, False, 1
        while j < len(words) and (j == i or re.fullmatch(r"[\s,-]{1,3}", text[words[j - 1].end():words[j].start()])):
            word = words[j][0]
            digits = said_digits(word.lower())
            if word in LOAN_REPEATS:
                times = LOAN_REPEATS[word]
            elif loan_digit(word) and not (word in ("एट", "ऐट") and AT_SITE_RE.match(text, words[j].end())):
                count, times, sure = count + times, 1, sure or word not in ("एट", "ऐट")
            elif digits:
                count, times = count + len(digits) * times, 1
            else:
                break
            j += 1
        if sure and count >= least:
            for w in words[i:j]:
                if loan_digit(w[0]):
                    out += [text[pos:w.start()], loan_digit(w[0])]
                    pos = w.end()
        i = max(j, i + 1)
    return "".join(out) + text[pos:]


# Words that come before an email but are not part of it: "जी लिखिए राहुल सिंह एट एग्ज़ाम्पल डॉट कॉम"
NOT_IN_EMAIL = set("to on is at it its it's the a my your his id mail email e-mail address write contact send sent mailed and or for from please sure yes yeah ok okay "
                   "so hello hi sir madam इस को का की के पर से है हैं मेरा मेरी आपका आपकी उनका उनकी ईमेल ई-मेल मेल आईडी आइडी एड्रेस और या तो लिखिए लिखो भेजिए भेज भेजो दीजिए मुझे मैं "
                   "जी हाँ हां ओके ठीक अच्छा सर मैडम नोट कीजिए ये यह वो वह हैलो नमस्ते".split())


def email_start(text: str, start: int, asked: str) -> int:
    """Where a spoken email really begins: 'rahul dot singh 92 at example dot com' begins at rahul, not at 92."""
    def is_digits(word: str) -> bool:
        return bool(word.isdigit() or said_digits(word.lower()) or loan_digit(word))
    for _ in range(12):  # back over digits, and over a word with "dot" or "underscore" after it
        before = text[max(0, start - 100):start]
        first = re.match(WORD, text[start:])
        back = re.search(r"(?<!\S)" + WORD + r"\s{1,3}(?:" + DOT + "|" + LINE + r")\s{1,3}$", before, re.I)
        if not back and first and is_digits(first[0]):
            back = re.search(r"(?<!\S)" + WORD + r"(?:[._-]" + WORD + r"){0,4},?\s{1,3}$", before)
            if back and back[0].strip(" ,").lower() in NOT_IN_EMAIL | NOT_LOCAL:
                back = None
        if not back:
            break
        start -= len(back[0])
    cue = EMAIL_CUE_RE.search(text[max(0, start - 120):start])  # "my email is anita sharma at example dot com": the whole of it
    if cue:
        return start - len(cue[1])
    # "राहुल सिंह एट एग्ज़ाम्पल डॉट कॉम": the words before it too, if an email was asked for or they are all the turn says
    clause = re.split(r"[।,.?!;:]", text[max(0, start - 200):start])[-1]
    said = list(re.finditer(r"\S+", clause))
    words = [w[0].lower() for w in said]
    take = 0
    while take < min(6, len(words)) and words[-take - 1] not in NOT_IN_EMAIL | NOT_LOCAL:
        take += 1
    if take and ("EMAIL" in asked_kinds(asked)[0] or take == len(words) == 1):
        start -= len(clause) - said[-take].start()
    return start


def spoken_emails(text: str, asked: str = "") -> list[tuple[int, int]]:
    """(start, end) of every email in the text, however it was written down."""
    found, pos = [], 0
    while m := EMAIL_SHAPE_RE.search(text, pos):
        local, site = m["local"], m["site"].lower()
        ends = re.split(r"\s+" + DOT + r"\s+|\.", site)[1:]  # what follows each dot: "com", or "5" in "8.5 percent"
        real = bool(ends) and all(len(e) > 1 and not re.search(r"\d", e) and not said_digits(e) for e in ends)
        mailbox = re.match(MAILBOX, site)
        cue = EMAIL_CUE_RE.search(text[max(0, m.start() - 120):m.start()] + local + " ")
        if m["rate"] or m["sign"]:
            good = real or mailbox
        elif local.split()[-1].lower() in NOT_LOCAL and not cue or not real:
            good = False
        elif mailbox or re.search(r"\s" + DOT + r"\s", site):
            good = True
        else:  # "at amazon.in" is a website, "anita.sharma at example.com" an email
            good = ends[-1] in SITE_ENDS and (cue or re.search(r"[\d._-]", local) or m[0].strip() == text.strip(" ।.,?!"))
        if not good:
            pos = m.start("site")
            continue
        tight = m["sign"] and text[m.start("sign") - 1] != " "  # "sure anita@example.com": "sure" is not part of it
        found.append((m.start() if tight else email_start(text, m.start(), asked), m.end()))
        pos = m.end()
    return found


def half_emails(text: str, asked: str) -> list[tuple[int, int]]:
    """(start, end) of the parts of an email said over two turns, if the turn before asked for one."""
    found = []
    for m in HALF_EMAIL_RE.finditer(text) if "EMAIL" in asked_kinds(asked)[0] else ():
        start = max(email_start(text, m.start(), asked), found[-1][1] if found else 0)
        end = m.end()
        while (more := re.match(r"\s{1,3}(" + WORD + ")", text[end:end + 40])) and (more[1].isdigit() or said_digits(more[1].lower()) or loan_digit(more[1])):
            end += more.end()  # "rahul dot singh 92"
        found.append((start, end))
    return found


# --- which turn asked: "4719" on its own is an OTP only because the agent said "OTP बताइए" ---

ASK_WORDS = [(kind, re.compile(words, re.I)) for kind, words in (
    ("PINCODE", r"\bpin ?code|पिन ?कोड"),
    ("OTP", r"\botp\b|\bo\.? ?t\.? ?p\b|ओ ?टी ?पी|पासकोड|passcode|verification code|वेरिफिकेशन कोड|\bpin\b(?! ?code)|(?<!\S)पिन(?!\S)(?! ?कोड)|\bcvv\b|सीवीवी|(?<!pin )\bcode\b|(?<!पिन )(?<!\S)कोड(?!\S)"),
    ("AADHAAR", r"aadh?aa?r|आधार"),
    ("PAN", r"\bpan\b|(?<!\S)पैन(?!\S)"),
    ("EMAIL", r"e-?mail|ईमेल|ई-मेल|मेल आईडी|mail id"),
    ("ACCOUNT", r"\baccount|a/c|अकाउंट|अकाउण्ट|अकाउन्ट|एकाउंट|खाता|खाते|\bloan\b|लोन"),
    ("CARD", r"\bcard\b|कार्ड"),
    ("PHONE", r"mobile|phone|मोबाइल|फ़ोन|फोन|व्हाट्सएप|whatsapp"))]
# A request, not just a mention. "मैंने OTP बता दिया" is a mention.
REQUEST_RE = re.compile(r"\btell\b|\bshare|\bgive\b|confirm|provide|\bwhat\b|have your|\bhave the\b|\bneed\b|\benter\b|\bread\b|\bsay\b|please|verify|repeat|\bsend me\b|"
                        r"बता(?! ?(?:दिया|चुक|रह))|बोलिए|कहिए|दीजिए|दीजिये|दे दो|दे दें|दे सकत|भेजिए|डालिए|लिखवा|पढ़|चाहिए|क्या है|क्या हैं|क्या था|कृपया|प्लीज", re.I)
SENT_RE = re.compile(r"\bsent\b|received|\bgot\b|\bcome\b|\bget\b|भेजा|भेजी|आया|आई होगी|मिला|गया होगा", re.I)  # "मैंने OTP भेजा है" waits for an answer
WARNING_RE = re.compile(r"never|don.?t|do not|not (?:to )?(?:share|tell|give|ask)|no ?one|any ?one|anybody|(?<!\S)मत(?!\S)|किसी (?:को|से|के)|किसी और|"
                        r"नहीं (?:माँग|मांग|पूछ|बता|दे)|(?<!\S)(?:न|ना) (?:बता|दे|दी|कर)", re.I)
# Then the answer is a count, a date, a name or money, which should stay readable.
OTHER_QUESTION_RE = re.compile(r"कितन|(?<!\S)कब(?!\S)|तारीख|जन्म|रकम|राशि|किस्त|how (?:many|much|long|old)|\bwhen\b|\bdate\b|birth|amount|salary|instal|"
                               r"help|मदद|सहायता|your (?:full |good )?name|आपका (?:पूरा |शुभ )?नाम|address|आपका पता|बजट|budget|\bbill\b", re.I)
CLOSED_RE = re.compile(r"thank|धन्यवाद|शुक्रिया|verified|\bdone\b|वेरिफ\S* हो|हो (?:गया|चुका)", re.I)
LAST_FOUR_RE = re.compile(r"last|ending|आखिरी|आख़िरी|अंतिम", re.I)  # "कार्ड के आखिरी चार अंक", not the whole card number
FULL_ANSWER = {"OTP": 4, "CARD": 4, "PINCODE": 6, "ACCOUNT": 8, "PHONE": 10, "AADHAAR": 12}  # digits
FILLERS = set("जी हाँ हां है हैं और फिर उसके बाद ओके ठीक अच्छा सर मैडम मेरा मेरी ये यह वो वह जो वही नंबर नम्बर नोट कीजिए लिखिए लीजिए सही आया आई मिला मिल गया "
              "लिखा ओटीपी कोड कार्ड अकाउंट खाता मोबाइल फ़ोन फोन पिन आखिरी आख़िरी अंक "
              "yes yeah ok okay and then it's its it is the my number sir madam please so ji haan hai right correct otp code card account phone mobile pin last digits".split())
# A number close to one of these is money, a count, a time, an address or a reference, not a code.
PLAIN_BEFORE = re.compile(r"(?:₹|rs|rupees|रु|रुपये|रुपए|बैलेंस|balance|बकाया|due|किस्त|emi|ईएमआई|reference|रेफरेंस|रेफ़रेंस|ticket|टिकट|complaint|शिकायत|order|ऑर्डर|"
                          r"invoice|amount|रकम|राशि|limit|लिमिट|in|since|by|सन|साल|bill|बिल|paid|pay|payment|पेमेंट|भुगतान|transferred|recharge|रिचार्ज|plan|प्लान|"
                          r"price|cost|कीमत|charges?|चार्ज|fee|fees|फीस|फ़ीस|flat|house|room|gate|shop|flight|train|मकान|फ्लैट|दुकान|रूम|कमरा|"
                          r"january|february|march|april|may|june|july|august|september|october|november|december|"
                          r"जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर)", re.I)
PLAIN_AFTER = re.compile(r"(?:₹|/-|%|:|रुप|रूप|रु$|টাকা|ரூபா|రూపా|ರೂಪಾ|രൂപ|રૂપિ|ਰੁਪ|rupee|rs$|सौ$|हज़ार|हजार|लाख|करोड़|hundred|thousand|lakh|crore|percent|प्रतिशत|परसेंट|"
                         r"बजे|मिनट|minute|घंट|hour|दिन|days?$|हफ्त|हफ़्त|week|महीन|month|साल|year|तारीख|लोग|people|बार$|times?$|वाल|का$|की$|के$|में$|तक$|से$|am$|pm$|"
                         r"जन|फर|फ़र|मार्च|अप्रै|मई$|जून$|जुल|अग|सित|अक्टू|नव|दिस|jan|feb|mar|apr|may$|jun|jul|aug|sep|oct|nov|dec)", re.I)


def bare(word: str) -> str:
    return word.strip("।,.?!;:()\"'-").lower()


def asked_kinds(said: str) -> tuple[list[str], bool]:
    """(what a turn asks for, whether it really asks). A mention of an OTP counts too, but only as a weak ask (False).

    "OTP किसी को मत बताइए" is a warning, and "OTP भेजा है। कितनी किस्तें चाहिए?" ends with another question: neither asks."""
    kinds, strong = [], False
    for sentence, end in re.findall(r"([^।?!.]+(?:\.(?=\S)[^।?!.]*)*)([।?!.]*)", said):
        found, last = [], 0
        for kind, words in ASK_WORDS:
            spots = list(words.finditer(sentence))
            if spots:
                found.append(kind)
                last = max(last, spots[-1].end())
        if found:
            short = len(sentence.split()) <= 5  # "account number?", "और खाता?"

            def requests(part: str) -> bool:
                return bool(REQUEST_RE.search(part) or short and ("?" in end or re.search(r"number|नंबर|नम्बर", part, re.I)))
            if not WARNING_RE.search(sentence):
                asks = requests(sentence) or "OTP" in found and bool(SENT_RE.search(sentence))
                if asks or "OTP" in found and not CLOSED_RE.search(sentence):
                    kinds, strong = found, asks
            else:  # "OTP मुझे बताइए, और किसी को मत बताइए": one part asks
                parts = re.split(r",| but | and |लेकिन|(?<!\S)और(?!\S)", sentence)
                if any(any(words.search(p) for _, words in ASK_WORDS) and REQUEST_RE.search(p) and not WARNING_RE.search(p) for p in parts):
                    kinds, strong = found, True
        if OTHER_QUESTION_RE.search(sentence, last):
            kinds, strong = [], False
    return kinds, strong


def last_ask(earlier: list[str]) -> str:
    """The turn that the next one may be answering. If nothing is still being asked, simply the turn before.

    Looks back past short turns ("एक मिनट", "जी") and digits already given. An ask is over once it was answered in
    full and the talk went on, so a bill said later is not taken for an OTP."""
    digits, talk_since, heard = 0, False, set()
    for n, said in enumerate(reversed(earlier[-8:])):
        kinds, strong = asked_kinds(said)
        if kinds and (strong or n == 0):
            whole_card = kinds == ["CARD"] and not LAST_FOUR_RE.search(said)  # often read out in four pieces
            over = talk_since and digits >= (16 if whole_card else min(FULL_ANSWER.get(k, 99) for k in kinds))
            return earlier[-1] if over else said
        words = loan_digits(said, least=2).split()
        number = "".join(said_digits(bare(w)) for w in words)
        given = len(number)
        if OTHER_QUESTION_RE.search(said) or CLOSED_RE.search(said) or len(words) > 12 and given < len(words) / 2 \
                or re.search(DOT + r"\s+(?:com|in|कॉम|इन)(?!\w)", said):
            break  # the talk has moved on
        if given >= 2:
            digits += given if number not in heard else 0  # the agent often says each piece back
            heard.add(number)
        elif not digits:
            talk_since = True
    return earlier[-1] if earlier else ""


def answer_kind(words: list[str], start: int, end: int, digits: str, asked: str) -> str:
    """What the number in words[start:end] is, if the turn answers 'asked'. "" for money, dates, counts and ordinary talk."""
    kinds, strong = asked_kinds(asked)
    kinds = [k for k in kinds if k in FULL_ANSWER]
    if not kinds or not 2 <= len(digits) <= 19:
        return ""
    rest = [bare(w) for w in words[:start] + words[end:]]
    others = sum(bool(w) and w not in FILLERS and not said_digits(w) for w in rest)
    if others and (not strong or others > 3 or len(digits) < 4) or len(digits) < 4 and not strong:
        return ""
    if any(PLAIN_BEFORE.fullmatch(bare(w)) for w in words[max(0, start - 3):start]):
        return ""
    if end < len(words) and PLAIN_AFTER.match(words[end].lower().strip("।,.?!")):
        return ""
    said = " ".join(words[start:end])
    if re.search(r"₹|\d[:.%]\d|\d,\d{2,3}(?!\d)|/-", said) or others and len(digits) < 7 and digits.endswith("000"):
        return ""
    if re.fullmatch(r"[0-3]?\d[-/.][01]?\d[-/.](?:(?:19|20)\d\d|\d\d)|(?:19|20)\d\d[-/][01]?\d[-/][0-3]?\d", said.strip("।,.?!;:()\"'")):
        return ""
    return "OTP" if "OTP" in kinds and len(digits) <= 8 else next((k for k in kinds if k != "OTP"), "OTP")


FILLERS |= set(_REPEAT)


def _answers(t: str, asked: str) -> list[tuple[str, int, int]]:
    """(type, start, end) of the numbers and email parts in a turn that answers a question."""
    found = []
    found += [("EMAIL", a, b) for a, b in half_emails(t, asked)]  # "anita dot sharma" now, "at example dot com" in the next turn
    spans = [(m.start(), m.end()) for m in re.finditer(r"\S+", t)]
    words = [t[a:b] for a, b in spans]
    i = 0
    while i < len(words):
        digits, j, times = "", i, 1
        while j < len(words):  # one number, however many words it took: "forty seven nineteen", "98765 43210"
            word = bare(words[j])
            said = said_digits(re.sub(r"[-,]", "", word)) if re.search(r"\d", word) else "".join(map(said_digits, re.split(r"[-,]", word)))
            if word in _REPEAT and j + 1 < len(words) and said_digits(bare(words[j + 1])):
                times = _REPEAT[word]
            elif not said:
                break
            elif digits and bare(words[j - 1]) in _TENS and len(said) == 1 and said != "0":  # "forty seven" is 47, not 407
                digits = digits[:-1] + said
            else:
                digits, times = digits + said * times, 1
            j += 1
        if j == i:
            i += 1
            continue
        kind = answer_kind(words, i, j, digits, asked)
        if kind:
            first, last = words[i], words[j - 1]
            a = spans[i][0] + len(first) - len(first.lstrip("।,.?!;:()\"'-"))
            found.append((kind, a, spans[j - 1][1] - len(last) + len(last.rstrip("।,.?!;:()\"'-"))))
        i = j
    return found


# --- numbers read as one run, however they were split: "45, 21, 88, 76, 33, 09", "98765432. Ten" ---

# Words that say what a number is, before it ("the CVV is 4821") or right after it ("482913 ओटीपी आया है").
_SAYS = [
    ("PINCODE", 6, 6, r"\bpin ?code|पिन ?कोड|postal code|zip code"),
    ("OTP", 3, 4, r"\bcvv2?\b|\bcvc\b|सीवीवी|सी वी वी"),
    ("OTP", 4, 6, r"\b(?:upi|atm|m-?|debit card|card)? ?pin\b(?! ?code)|(?<!\S)पिन(?!\S)(?! ?कोड)|एमपिन"),
    ("OTP", 4, 8, r"\botp\b|ओ ?टी ?पी|पासकोड|passcode|(?<!error )(?<!promo )(?<!coupon )(?<!offer )(?<!branch )(?<!country )(?<!area )(?<!std )(?<!product )(?<!item )\bcode\b"
                  r"|(?<!एरर )(?<!प्रोमो )(?<!कूपन )(?<!ऑफर )(?<!ब्रांच )(?<!पिन )(?<!\S)कोड(?!\S)"),
    ("AADHAAR", 6, 12, r"aadh?aa?r|आधार"),
    ("PHONE", 6, 12, r"\bmobile\b|\bphone\b|\blandline\b|whatsapp|\bcontact number|\bcallback number|\bcall (?:me |us |him |her )?(?:on|at)\b|\bmy number\b"
                     r"|मोबाइल|फ़ोन|फोन|लैंडलाइन|व्हाट्सएप|(?:मेरा|घर का|हमारा) (?:नंबर|नम्बर)"),
]
_SAYS_BEFORE = [(kind, low, high, re.compile(r"(?:" + words + r")[^।?!\d]{0,32}$", re.I)) for kind, low, high, words in _SAYS]
_SAYS_AFTER = [(kind, low, high, re.compile(r"[\s,]*(?:is |was |ही |ये |यह |वो |तो )?(?:my |the |your |मेरा |आपका )?(?:" + words + ")", re.I))
               for kind, low, high, words in _SAYS if kind == "OTP"]
_GROUPED_MONEY = re.compile(r"\d{1,3}(?:,\d{2,3})+(?!\d)")  # 1,20,000: commas like these are only written in amounts
_CUSTOMER_ID = re.compile(r"(?:\b(?:customer|client|user|consumer|member|policy|crn)(?: ?(?:id|number|no\.?))|\bcrn|(?:कस्टमर|ग्राहक|कंज्यूमर|यूज़र|यूजर|पॉलिसी) (?:आईडी|आइडी|नंबर|संख्या|क्रमांक))"
                          r"(?:[\s:,-]|is\b|है(?!\S)|नंबर(?!\S)|number\b){1,12}((?=[A-Z0-9/-]*\d[A-Z0-9/-]*\d)[A-Z0-9][A-Z0-9/-]{3,}(?:[ -]\d+)*)", re.I)
# UPI IDs have no dot after the "@": "ramesh.k@okaxis", "रमेश.के@okaxiss". Said aloud, only with a payment name we know.
_UPI = re.compile(r"(?<![^\s(\"':,;])[^\s@,;:()\[\]।?!]{2,}@[A-Za-z][A-Za-z0-9]{1,}(?![\w.]*\.[A-Za-z]{2})(?!\w)")
_UPI_NAME = r"(?:ok ?(?:axis+|sbi|icici|hdfc ?bank)|ybl|ibl|axl|paytm|upi|apl|ओके ?एक्सिस|ओके ?एसबीआई|पेटीएम|वाईबीएल|यूपीआई)"
_UPI_SAID = re.compile(r"(?<!\S)(" + WORD + "(?:" + JOIN + WORD + r"){0,4}\s{1,3}" + AT_RATE + r"\s{1,3}" + _UPI_NAME + r")(?!\w)", re.I)
_UPI_SAID_PLAIN = re.compile(r"(?:\bupi\b|यूपीआई|\bvpa\b)[^।?!@]{0,24}?\s((?!(?:id|is|my|the|आईडी|है|मेरी|मेरा)\s)" + WORD + "(?:" + JOIN + WORD + r"){0,4}\s{1,3}(?:at|एट|ऐट)\s{1,3}" + _UPI_NAME + r")(?!\w)", re.I)


_SCORES = re.compile(r"\b(?:marks|scores?|ages?|rates?|prices?|temperatures?|sugar|weights?|percent)\b[\w ]{0,12}$|(?:अंक|रेट|दाम|उम्र|शुगर|वज़न|प्रतिशत)[^\d।]{0,12}$", re.I)


def number_runs(t: str) -> list[dict]:
    """Every run of number words and digits in a turn, with its digits joined. A comma, a dot or a pause doesn't end it."""
    spans = [(m.start(), m.end()) for m in re.finditer(r"\S+", t)]
    words = [t[a:b] for a, b in spans]
    runs, i = [], 0
    while i < len(words):
        groups, j, times = [], i, 1
        while j < len(words):
            word = bare(words[j])
            said = said_digits(re.sub(r"[-,./()+]", "", word)) if re.search(r"\d", word) else "".join(map(said_digits, re.split(r"[-,]", word)))
            if word in _REPEAT and j + 1 < len(words) and said_digits(bare(words[j + 1])):
                times = _REPEAT[word]
            elif not said:
                break
            elif groups and bare(words[j - 1]) in _TENS and len(said) == 1 and said != "0":  # "forty five" is 45
                groups[-1] = groups[-1][:-1] + said
            else:
                groups.append(said * times)
                times = 1
            j += 1
        if groups:
            first, last = words[i], words[j - 1]
            strip = "।,.?!;:()\"'-"
            runs.append({"start": spans[i][0] + len(first) - len(first.lstrip(strip)), "end": spans[j - 1][1] - len(last) + len(last.rstrip(strip)),
                         "groups": groups, "digits": "".join(groups), "before": words[max(0, i - 3):i], "after": words[j] if j < len(words) else ""})
        i = max(j, i + 1)
    return runs


def run_kind(t: str, run: dict) -> str:
    """What a whole run of digits is, from its length and the words beside it. "" for money, dates, counts and other numbers."""
    digits, groups, said = run["digits"], run["groups"], t[run["start"]:run["end"]]
    sizes = [len(g) for g in groups]
    if len(re.findall(r"(?<![\d.])\d{1,3}\.\d{1,2}(?![\d.])", said)) > 1:
        return ""  # rates: "8.25 8.50 8.75"
    if re.search(r"(?<!\d)(?:(?:19|20)\d\d-\d\d?-\d\d?|\d\d?([-/.])\d\d?\1(?:19|20)\d\d)(?!\d)", said):
        return ""  # a date with other numbers beside it
    if "₹" in said or _GROUPED_MONEY.search(said) or re.fullmatch(_DATE, said) or PLAIN_AFTER.match(run["after"].lower().strip("।,.?!")) \
            and not re.match(r"(?:का|की|के|से|में|is|hai|वाल)", run["after"]) or any(PLAIN_BEFORE.fullmatch(bare(w)) and not re.fullmatch(r"in|by|since|मई|may", bare(w)) for w in run["before"][-1:]):
        return ""
    before, after = t[max(0, run["start"] - 60):run["start"]], t[run["end"]:run["end"] + 40]
    cues = [(kind, low, high) for kind, low, high, rx in _SAYS_BEFORE if rx.search(before)]
    lists = len(groups) > 1 and (all(g.endswith("00") for g in groups) or all(re.fullmatch(r"(?:19|20)\d\d", g) for g in groups))
    if not lists or cues:  # not "4500, 6000, 3000" or "2019, 2020, 2021"
        even = len(set(sizes)) == 1 or sizes[:-1] and len(set(sizes[:-1])) == 1 and sizes[-1] < sizes[0]
        if len(digits) == 12 and digits[:2] == "91" and digits[2] in "6789" and groups[0] in ("91", digits[:12]):
            return "PHONE"
        if len(digits) == 16 and digits[0] in "23456" and (max(sizes) <= 4 or len(groups) <= 2) or len(digits) == 15 and digits[:2] in ("34", "37"):
            return "CARD"
        if len(digits) == 12 and digits[0] in "23456789" and even and max(sizes) <= 6:
            return "ACCOUNT" if _ACCOUNT_CONTEXT.search(before) else "AADHAAR"
        if len(digits) == 10 and digits[0] in "6789" and (set(sizes) == {2} and not _SCORES.search(before) or max(sizes) >= 5 or re.fullmatch(r"\d{2,4}(?:[. ]\d{2,4}){2,3}", said)):
            return "PHONE"
        if len(groups) > 1 and 9 <= len(digits) <= 18 and min(sizes) >= 2 and _ACCOUNT_CONTEXT.search(before) and not re.search(_MONEY_WORDS, before, re.I):
            return "ACCOUNT"
        if digits[0] == "0" and len(digits) in (10, 11) and digits[1] != "0" and (3 <= sizes[0] <= 5 or re.match(r"0\d{2,4}-", said)):
            return "PHONE"  # a landline: 022 2857 4412
    if re.fullmatch(r"(?:19|20)\d\d", digits):
        return ""
    for kind, low, high in cues + [(kind, low, high) for kind, low, high, rx in _SAYS_AFTER if rx.match(after)]:
        if low <= len(digits) <= high and not (kind == "PHONE" and digits.endswith("000")):  # "मोबाइल 15000 का है" is a price
            return kind
    return ""


def whole_numbers(t: str) -> list[tuple[str, int, int]]:
    """(type, start, end) of UPI IDs, customer IDs, and numbers that are only personal when the whole run is read."""
    found = [("UPI", m.start(), m.end()) for m in _UPI.finditer(t)]
    found += [("UPI", m.start(1), m.end(1)) for rx in (_UPI_SAID, _UPI_SAID_PLAIN) for m in rx.finditer(t)]
    found += [("ID", m.start(1), m.end(1)) for m in _CUSTOMER_ID.finditer(t)]
    for run in number_runs(t):
        if kind := run_kind(t, run):
            found.append((kind, run["start"], run["end"]))
    return found


def join_spoken_digits(text: str, asked: str = "") -> str:
    """'9 8 7 6' and 'नौ आठ सात छह' -> '9876', so numbers read out digit by digit are caught.
    'डबल पाँच' counts as two digits. Only runs of 4 or more are joined, so 'एक बार' (once) stays as it is."""
    text = loan_digits(text.translate(_NATIVE_DIGITS), asked)
    unit = r"(?:\d|" + _DIGIT_WORD_RE.pattern[len("(?<!\\w)("):-len(")(?!\\w)")] + r")"
    unit = r"(?:(?:" + "|".join(_REPEAT) + r")[ ,-]+)?" + unit
    run = re.compile(r"(?<![\w])(" + unit + r"(?:[ ,-]+" + unit + r"){3,})(?![\w])", re.I)

    def join(m):
        out, times = "", 1
        for p in re.split(r"[ ,-]+", m.group(1)):
            if p.lower() in _REPEAT:
                times = _REPEAT[p.lower()]
            else:
                out, times = out + DIGIT_WORDS.get(p.lower(), p) * times, 1
        return out
    text = run.sub(join, text)

    def join_pairs(m):  # "अट्ठानवे छिहत्तर चौवन बत्तीस दस" is a mobile number said in pairs
        digits = "".join(said_digits(w.lower()) for w in m[0].split())
        return digits if len(digits) == 10 and digits[0] in "6789" else m[0]
    return re.sub(r"(?<!\S)(?:" + "|".join(w for words in _HINDI_10_99 for w in words.split("/")) + r")(?: (?:"
                  + "|".join(w for words in _HINDI_10_99 for w in words.split("/")) + r")){4}(?![^\s।,.?!])", join_pairs, text)


# --- identity codes and passwords: "IFSC SBIN0001234", "पासपोर्ट नंबर एम एक दो तीन ...", "my password is Ramesh@123" ---

_STATES = "AN|AP|AR|AS|BH|BR|CG|CH|DD|DL|DN|GA|GJ|HP|HR|JH|JK|KA|KL|LA|LD|MH|ML|MN|MP|MZ|NL|OD|OR|PB|PY|RJ|SK|TN|TR|TS|UK|UP|WB"
_ID_SHAPES = [  # recognisable with no word around them
    ("IFSC", re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")),
    ("LICENCE", re.compile(rf"\b(?:{_STATES})[ -]?\d{{2}}[ -]?(?:19|20)\d{{2}}[ -]?\d{{7}}\b")),
    ("VEHICLE", re.compile(rf"\b(?:{_STATES})[ -]?\d{{1,2}}[ -]?[A-Z]{{1,3}}[ -]?\d{{4}}\b")),
]
_ID_LABELS = [  # (kind, what the code looks like, the words that name it)
    ("IFSC", re.compile(r"[A-Z]{4}[0O][A-Z0-9]{6}|[A-Z]{0,4}\d{5,7}"), r"\bifsc\b|आई ?एफ ?एस ?सी"),
    ("PASSPORT", re.compile(r"[A-Z]?\d{6,8}"), r"\bpassport\b|पासपोर्ट"),
    ("VOTER_ID", re.compile(r"[A-Z]{2,3}\d{6,8}"), r"\bvoter\b|\bepic\b|वोटर|मतदाता"),
    ("LICENCE", re.compile(rf"(?:{_STATES})\d{{9,15}}"), r"\blicen[cs]e\b|लाइसेंस"),
    ("VEHICLE", re.compile(rf"(?:{_STATES})\d{{1,2}}[A-Z]{{0,3}}\d{{3,4}}"), r"\b(?:vehicle|car|bike|scooter)\b|गाड़ी|गाड़ी|बाइक|वाहन|स्कूटर"),
]
_ID_FILLERS = set("code number no id card is my the its it's it this and कोड नंबर नम्बर आईडी आइडी कार्ड है हैं मेरा मेरी मेरे का की ये यह".split())
_PASSWORD = re.compile(r"(?:\bpassword\b|पासवर्ड)", re.I)
_PASSWORD_SAID = re.compile(r"\s*(?:is\b|है(?!\S)|:)\s*(?:है(?!\S)|:)?\s*", re.I)
_NOT_A_PASSWORD = set("""not wrong incorrect right correct same weak strong expired locked blocked working reset sent required needed invalid old new
    being getting given asked asking showing coming your my the a an to in on at least minimum maximum too very only also still already never always
    गलत ग़लत सही नहीं क्या भूल बदल बदलना वही पुराना नया कैसे कब कम""".split())


def _id_part(word: str) -> str | None:
    """The characters one word of a code stands for: 'एम' -> 'M', 'सात' -> '7', 'AB1234' -> itself. None for any other word."""
    core = word.strip("।,.?!;:()\"'")
    if core in _LETTERS:
        return _LETTERS[core]
    if said_digits(core.lower()):
        return said_digits(core.lower())
    if re.search(r"[^-][-/][^-]", core) and not re.fullmatch(r"[A-Za-z0-9/-]+", core):  # "M-एक"
        parts = [_id_part(p) for p in re.split(r"[-/]", core) if p]
        return None if None in parts else "".join(parts)
    if re.fullmatch(r"[A-Z]{1,5}|(?=[A-Za-z/-]*\d)[A-Za-z0-9/-]{2,17}", core):
        return re.sub(r"[/-]", "", core)
    return None


def private_ids(text: str) -> list[tuple[str, int, int]]:
    """(kind, start, end) of IFSC, passport, voter ID, licence and vehicle numbers, and of passwords."""
    found = [(kind, m.start(), m.end()) for kind, shape in _ID_SHAPES for m in shape.finditer(text)]
    words = [(m.group(), m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    for kind, looks, label in _ID_LABELS:
        for m in re.finditer(label, text, re.I):
            i = next((n for n, w in enumerate(words) if w[1] >= m.end()), len(words))
            skipped = 0
            while i < len(words) and skipped < 5 and (words[i][0].strip("।,.?!;:").lower() in _ID_FILLERS or not words[i][0].strip("।,.?!;:-")):
                i, skipped = i + 1, skipped + 1
            code, end, best = "", i, None
            while end < len(words) and (part := _id_part(words[end][0])) is not None and len(code + part) <= 17:
                code, end = code + part, end + 1
                if looks.fullmatch(code.upper()):
                    best = end
                if words[end - 1][0][-1] in "।?!":
                    break
            if best:
                last = words[best - 1][0]
                found.append((kind, words[i][1], words[best - 1][1] + len(last.rstrip("।,.?!;:()\"'"))))
    for m in _PASSWORD.finditer(text):
        said = _PASSWORD_SAID.match(text, m.end())
        if not said and not text[m.end():m.end() + 1].isspace():  # "password.", "passwords"
            continue
        start = said.end() if said else m.end() + len(text[m.end():]) - len(text[m.end():].lstrip())
        parts = [(w.group(), w.start(), w.end()) for w in re.finditer(r"\S+", text[start:start + 120])]
        end = 0
        for word, _, stop in parts[:10 if said else 1]:
            core = word.strip("।,.?!;:\"'").lower()
            if core in ("है", "हैं", "and", "और", "but", "लेकिन", "पर", "for", "please", "प्लीज़") or not end and core in _NOT_A_PASSWORD:
                break
            end = stop
            if word[-1] in "।,?!." and len(word) > 1:
                break
        value = text[start:start + end].rstrip("।,?!.")
        joined = "".join(said_digits(w.strip(",.").lower()) or w for w in value.split())
        digits, letters = sum(c.isdigit() for c in joined), re.search(r"[^\W\d_]", joined)
        strong = re.search(r"\S[@#$*_&!]\S?|\bat the rate\b|एट द रेट|\bhash\b|हैश|underscore|अंडरस्कोर", value, re.I)
        mixed = any(re.search(r"\d", w) and re.search(r"[^\W\d_]", w) for w in value.split())
        if value and (strong or mixed or said and digits >= 3 and (letters or len(value.split()) <= 8)):
            found.append(("PASSWORD", start, start + len(value)))
    found.sort(key=lambda f: (f[1], -f[2]))
    out = []
    for kind, a, b in found:
        if out and a < out[-1][2]:
            if b > out[-1][2]:  # two rules met: hide both
                out[-1] = (out[-1][0], out[-1][1], b)
            continue
        out.append((kind, a, b))
    return out


def find(text: str, names: list[str] | None = None, asked: str = "") -> list[dict]:
    """Return [{'type', 'start', 'end', 'value'}] in the digit-joined text. asked: the turn this one answers."""
    t = join_spoken_digits(text, asked)
    hits, taken = [], []
    for kind, a, b in private_ids(t):
        hits.append({"type": kind, "start": a, "end": b, "value": t[a:b]})
        taken.append((a, b))
    for a, b in spoken_emails(t, asked):
        if any(a < y and b > x for x, y in taken):
            continue
        hits.append({"type": "EMAIL", "start": a, "end": b, "value": t[a:b]})
        taken.append((a, b))
    for kind, rx in PATTERNS:
        for m in rx.finditer(t):
            a, b = (m.start(1), m.end(1)) if rx.groups else (m.start(), m.end())
            if any(a < y and b > x for x, y in taken) or kind == "PAN" and _NOT_PAN.match(t, a):
                continue
            label = "ACCOUNT" if kind == "AADHAAR" and _ACCOUNT_CONTEXT.search(t[max(0, a - 40):a]) else kind
            hits.append({"type": label, "start": a, "end": b, "value": t[a:b]})
            taken.append((a, b))
    for kind, a, b in _answers(t, asked):
        if not any(a < y and b > x for x, y in taken):
            hits.append({"type": kind, "start": a, "end": b, "value": t[a:b]})
            taken.append((a, b))
    for kind, a, b in whole_numbers(t):  # a longer find replaces the pieces inside it: "3782. [ACCOUNT]" becomes "[CARD]"
        inside = [h for h in hits if h["start"] < b and h["end"] > a]
        if any(h["start"] <= a and h["end"] >= b or h["start"] < a or h["end"] > b for h in inside):
            continue
        hits = [h for h in hits if h not in inside] + [{"type": kind, "start": a, "end": b, "value": t[a:b]}]
        taken = [(h["start"], h["end"]) for h in hits]
    letter = r"[A-Za-z\u0900-\u0963\u0980-\u0dff]"  # "राम" is not a name inside "आराम", nor "Ram" inside "Program"
    for name in sorted(names or [], key=len, reverse=True):
        # "Ramesh's", "Rameshbhai" and "Ramesh-ji" count, "Rameshwar" is another name
        end = r"(?=(?:bhai|ben|behen|bhen|kumar|kumari|jee|ji|भाई|बेन|कुमार|जी)?(?![A-Za-z]))" if name[-1:].isascii() else r"(?![ा-्])"  # राम, रामजी, रामको, but not रामायण
        for m in re.finditer(r"(?<!" + letter + r")" + re.escape(name) + end, t, re.I):
            if not any(m.start() < y and m.end() > x for x, y in taken):
                hits.append({"type": "NAME", "start": m.start(), "end": m.end(), "value": m.group(0)})
                taken.append((m.start(), m.end()))
    return sorted(hits, key=lambda h: h["start"])


def redact(text: str, names: list[str] | None = None, asked: str = "") -> tuple[str, list[dict]]:
    """Return (masked text, hits). Each hit's value is kept only as its type and last 4 digits.

    asked is the turn this one may be answering, from last_ask(). Leave it out for text that isn't a conversation."""
    t = join_spoken_digits(text, asked)
    hits = find(text, names, asked)
    out, pos = [], 0
    for h in hits:
        out.append(t[pos:h["start"]])
        out.append(f"[{h['type']}]")
        pos = h["end"]
    out.append(t[pos:])
    safe_hits = [{"type": h["type"], "last4": re.sub(r"\D", "", h["value"])[-4:] or None} for h in hits]
    return "".join(out), safe_hits


def mask_number(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    return "X" * max(0, len(digits) - 4) + digits[-4:]
