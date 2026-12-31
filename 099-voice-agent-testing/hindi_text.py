"""Make two spellings of the same Hindi or English words look the same, so code can compare them.

    11 बजे, ११ बजे, ग्यारह बजे and eleven बजे all become the same words.
    चार सात दो नौ, 4 7 2 9 and 47 29 all become 4729.
    जनवरी and January become the same word.
"""

from __future__ import annotations

import re
import unicodedata

HINDI = ("शून्य एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस "
         "इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस").split()
ENGLISH = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
           "seventeen eighteen nineteen twenty").split()
OTHER = {"छः": 6, "छ": 6, "छे": 6, "जीरो": 0, "पन्द्रह": 15, "अट्ठारह": 18, "सत्ताइस": 27, "अठाईस": 28, "अट्ठाइस": 28,
         "वन": 1, "टू": 2, "थ्री": 3, "फोर": 4, "फाइव": 5, "सिक्स": 6, "सेवन": 7, "एट": 8, "नाइन": 9, "टेन": 10,
         "इलेवन": 11, "ट्वेल्व": 12, "thirty": 30}


def spelling(text: str) -> str:
    """One spelling for each letter: no accents, no dots under letters, no invisible joiners, ordinary digits."""
    text = unicodedata.normalize("NFD", text.casefold())
    text = re.sub("[\u200b-\u200f\u2060\ufeff\u00ad\u0300-\u036f\u093c]", "", text)
    text = text.replace("ँ", "ं").replace("’", "'").replace("'", "")
    return "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in text)


NUMBERS = {spelling(word): n for words in (HINDI, ENGLISH) for n, word in enumerate(words)}
NUMBERS.update({spelling(word): n for word, n in OTHER.items()})
MONTHS = {spelling(hindi): english for hindi, english in zip(
    "जनवरी फरवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split(),
    "january february march april may june july august september october november december".split())}
MARKS = "।॥,.?!;\"()“”‘…|/–—-"


def plain(text: str) -> str:
    """The words, in one spelling, with numbers as digits and no punctuation."""
    text = spelling(text)
    text = re.sub(r"(\d{1,2})\.(\d{2})(?= ?(?:बजे|am|pm))", r"\1:\2", text)
    text = re.sub(r"\b([ap])\.? ?m\b\.?", r"\1m", text)
    text = re.sub(r"\bo[ -]clock\b", "oclock", text)
    text = re.sub(f"([{re.escape(MARKS)}])", r" \1 ", text)
    words = [str(NUMBERS[w]) if w in NUMBERS else MONTHS.get(w, w) for w in text.split()]  # Prisma writes जनवरी or January
    text = " ".join(words)
    text = re.sub(r"\b(20|30) - ([1-9])\b", lambda m: str(int(m[1]) + int(m[2])), text)  # twenty-seven
    if re.search(r"[a-z]", text):
        text = re.sub(r"\b(20|30) ([1-9])\b(?! \d)", lambda m: str(int(m[1]) + int(m[2])), text)  # twenty seven
    # Clock words: half past, quarter past, quarter to.
    text = re.sub(r"साढे (\d{1,2})\b", r"\1:30", text)
    text = re.sub(r"सवा (\d{1,2})\b", r"\1:15", text)
    text = re.sub(r"पौने (\d{1,2})\b", lambda m: f"{(int(m[1]) - 2) % 12 + 1}:45", text)
    text = re.sub(r"half past (\d{1,2})\b", r"\1:30", text)
    text = text.replace("डेढ बजे", "1:30 बजे").replace("ढाई बजे", "2:30 बजे")
    text = re.sub(r"\b0?(\d{1,2}):00\b", r"\1", text)
    # Digits said one by one, or in pairs, are one number.
    text = re.sub(r"(?<![\d:])\d(?:[ ,-]+\d(?![\d:]))+", lambda m: re.sub(r"\D", "", m[0]), text)
    text = re.sub(r"(?<![\d:])(\d{2})[ -]+(\d{2})(?![\d:])", r"\1\2", text)
    return " ".join(w for w in text.split() if w not in MARKS)


def contains(text: str, phrase: str) -> bool:
    """True if the phrase was said, as whole words."""
    return f" {plain(phrase)} " in f" {plain(text)} "
