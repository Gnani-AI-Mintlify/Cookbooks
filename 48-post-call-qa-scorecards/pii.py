"""pii.py: find and mask personal data in Indian call transcripts (Hindi, English and mixed).

Catches phone numbers, Aadhaar, PAN, card numbers, bank account numbers, OTPs, PIN codes,
email addresses (including spoken ones like "anita dot sharma at gmail dot com") and any
names you pass in. List each name in every script it may be written in (रमेश and Ramesh). Digits spoken one at a time ("9 8 7 6 ..." or "नौ आठ सात ...") are
joined first, so they are caught too.

Limits: this is pattern matching. It does not find names, addresses or dates of birth
it hasn't been told about. Review a sample of its output before you rely on it, and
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

_ACCOUNT = r"(?:account|a/c|अकाउंट|अकाउण्ट|खाता|खाते)"
_MONEY_NEXT = r"(?! ?(?:rupee|rs\b|रुप|रूप|/-|₹|lakh|लाख|thousand|हज़ार|हजार))"
_DATE = r"(?:\d{1,2}[-/ ]\d{1,2}[-/ ]\d{4}|(?:19|20)\d{2}-(?:19|20)?\d{2}(?:-\d{2})?)(?!\d)"

PATTERNS = [
    # Prisma can write an address with spaces around "@" and ".": "anita.sharma @ example.com"
    ("EMAIL", re.compile(r"[\w.+-]+ ?@ ?[\w-]+(?:\.[A-Za-z]{2,}| ?\. ?[a-z]{2,}| ?\. ?[A-Z]{2,}(?![a-z]))+(?![\w])")),
    ("EMAIL", re.compile(r"\b[\w]+(?:\s+(?:dot|डॉट)\s+[\w]+)*\s+(?:at|एट|ऐट)\s+[\w]+(?:\s+(?:dot|डॉट)\s+[\w]+)+", re.I)),
    ("PAN", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.I)),
    ("PAN", re.compile(r"(?:\bpan\b|पैन)\D{0,25}?\b([A-Z]{5}[ -]?\d{4}[ -]?[A-Z])\b", re.I)),
    ("CARD", re.compile(r"(?<!\d)(?:\d[ -]?){15,18}\d(?!\d)")),
    # Ten digits however they are split: "987 654 3210", "(98765) 43210", and "982201। 4567" across a pause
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


def join_spoken_digits(text: str) -> str:
    """'9 8 7 6' and 'नौ आठ सात छह' -> '9876', so numbers read out digit by digit are caught.
    Only runs of 4 or more digits are joined, so 'एक बार' (once) stays as it is."""
    text = text.translate(_NATIVE_DIGITS)
    unit = r"(?:\d|" + _DIGIT_WORD_RE.pattern[len("(?<!\\w)("):-len(")(?!\\w)")] + r")"
    run = re.compile(r"(?<![\w])(" + unit + r"(?:[ ,-]+" + unit + r"){3,})(?![\w])", re.I)

    def join(m):
        parts = re.split(r"[ ,-]+", m.group(1))
        return "".join(DIGIT_WORDS.get(p.lower(), p) for p in parts)
    return run.sub(join, text)


def find(text: str, names: list[str] | None = None) -> list[dict]:
    """Return [{'type', 'start', 'end', 'value'}] in the digit-joined text."""
    t = join_spoken_digits(text)
    hits, taken = [], []
    for kind, rx in PATTERNS:
        for m in rx.finditer(t):
            a, b = (m.start(1), m.end(1)) if rx.groups else (m.start(), m.end())
            if any(a < y and b > x for x, y in taken):
                continue
            label = "ACCOUNT" if kind == "AADHAAR" and _ACCOUNT_CONTEXT.search(t[max(0, a - 40):a]) else kind
            hits.append({"type": label, "start": a, "end": b, "value": t[a:b]})
            taken.append((a, b))
    for name in sorted(names or [], key=len, reverse=True):
        for m in re.finditer(re.escape(name), t, re.I):
            if not any(m.start() < y and m.end() > x for x, y in taken):
                hits.append({"type": "NAME", "start": m.start(), "end": m.end(), "value": m.group(0)})
                taken.append((m.start(), m.end()))
    return sorted(hits, key=lambda h: h["start"])


def redact(text: str, names: list[str] | None = None) -> tuple[str, list[dict]]:
    """Return (masked text, hits). Each hit's value is kept only as its type and last 4 digits."""
    t = join_spoken_digits(text)
    hits = find(text, names)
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
