"""Check the typing rules with written phrases: no key, no microphone, nothing sent to Gnani.

    python3 check_rules.py

Run it after you change commands.json or the rules in type_hindi_by_voice.py.
"""

from __future__ import annotations

import json
import math
import random
import sys
from array import array

from type_hindi_by_voice import HERE, PhraseCutter, load_rules, type_phrase

try:
    RULES = load_rules(HERE / "commands.json")
except KeyError as err:
    sys.exit(f"Error: Missing field {err} in commands.json. Check it for a missing or misspelled name.")
except ValueError as err:  # a missing comma, or a setting that can't be used
    sys.exit(f"Error: {err}")
RULES["keep_automatic_marks"] = False  # the phrases below are written for this setting, whatever you chose

# (the text so far, what Prisma heard in one phrase, the text you should get)
PHRASES = [
    # A command is the last thing before a pause
    ("", "मैं ठीक हूँ पूर्ण विराम", "मैं ठीक हूँ।"),
    ("मैं ठीक हूँ", "पूर्ण विराम", "मैं ठीक हूँ।"),
    ("मैं ठीक हूँ", "पूर्णविराम।", "मैं ठीक हूँ।"),
    ("महोदय", "अल्प विराम", "महोदय,"),
    ("आप कैसे हैं", "प्रश्न चिह्न", "आप कैसे हैं?"),
    ("धन्यवाद", "नयी लाइन।", "धन्यवाद\n"),
    ("धन्यवाद", "New line.", "धन्यवाद\n"),
    ("", "मैं आ रहा हूँ, पूर्ण विराम, नई लाइन।", "मैं आ रहा हूँ।\n"),
    # The same words inside a phrase stay ordinary words
    ("", "पानी की नई लाइन बिछाई गई थी", "पानी की नई लाइन बिछाई गई थी"),
    ("", "नई लाइन कल से चालू होगी पूर्ण विराम", "नई लाइन कल से चालू होगी।"),
    ("", "वाक्य के अंत में पूर्ण विराम लगाइए", "वाक्य के अंत में पूर्ण विराम लगाइए"),
    ("", "मेट्रो की नई लाइनें", "मेट्रो की नई लाइनें"),
    # At the end of a phrase, "सिर्फ़ शब्द" keeps them as words
    ("", "इसे कहते हैं सिर्फ़ शब्द पूर्ण विराम", "इसे कहते हैं पूर्ण विराम"),
    ("", "इसे कहते हैं सिर्फ शब्द, नई लाइन। पूर्ण विराम।", "इसे कहते हैं नई लाइन।"),
    ("", 'इसे कहते हैं, सिर्फ़ शब्द "नई लाइन"।', "इसे कहते हैं नई लाइन"),
    ("", "सिर्फ़ शब्द पूर्ण विराम", "पूर्ण विराम"),
    # Spaces and marks
    ("पहला वाक्य।", "दूसरा वाक्य", "पहला वाक्य। दूसरा वाक्य"),
    ("पहली पंक्ति\n", "दूसरी पंक्ति", "पहली पंक्ति\nदूसरी पंक्ति"),
    ("दही\n", "नया पैराग्राफ", "दही\n\n"),
    ("क्या आप आएँगे।", "प्रश्न चिह्न", "क्या आप आएँगे?"),
    ("", "मैं कल आऊँगा।", "मैं कल आऊँगा"),
    ("कुछ", "।", "कुछ"),
    ("कुछ", "", "कुछ"),
    # "पिछला हटाओ" in the same breath takes out only that phrase
    ("पहला वाक्य।", "गलत बात पिछला हटाओ", "पहला वाक्य।"),
]


def type_all(lines: list[str]) -> str:
    text, history = "", []
    for heard in lines:
        result = type_phrase(text, heard, RULES)
        if result["undo"]:
            text = history.pop() if history else text
        elif result["text"] != text:
            history.append(text)
            text = result["text"]
    return text


def tone(seconds: float, level: int, rate: int = 16000) -> bytes:
    """A wobbling tone (speech) or, at a low level, room noise."""
    rng = random.Random(1)
    return array("h", (int(level * math.sin(i / 9) * (0.6 + 0.4 * math.sin(i / 900))) + int(rng.gauss(0, 20))
                       for i in range(int(rate * seconds)))).tobytes()


def cut(sound: bytes, step: int = 4096) -> list[tuple[float, bool]]:
    cutter, found = PhraseCutter(16000, 700), []
    for i in range(0, len(sound), step):
        found += cutter.feed(sound[i:i + step])
    return [(round(len(p["pcm"]) / 32000, 1), p["paused"]) for p in found + cutter.finish()]


def main() -> int:
    checks = [(f"{before!r} + {heard!r}", type_phrase(before, heard, RULES)["text"], want) for before, heard, want in PHRASES]
    checks += [
        ("as words", type_phrase("यह है", "नई लाइन", RULES, as_words=True)["text"], "यह है नई लाइन"),
        ("cut without a pause", type_phrase("", "पानी की नई लाइन", RULES, paused=False)["text"], "पानी की नई लाइन"),
        ("undo on its own", type_phrase("एक दो", "पिछला हटाओ", RULES)["undo"], True),
        ("undo takes out one phrase", type_all(["एक", "दो", "पिछला हटाओ", "तीन"]), "एक तीन"),
        ("undo with nothing to undo", type_all(["पिछला हटाओ", "एक"]), "एक"),
    ]
    sample = json.loads((HERE / "sample_letter.json").read_text(encoding="utf-8"))
    checks.append(("the sample letter", type_all(sample["say"]), sample["should_type"]))
    quiet, talk = tone(1.0, 0), tone(1.5, 6000)
    checks += [
        ("silence is never sent", cut(tone(5, 0)), []),
        ("a click is not a phrase", cut(quiet + tone(0.08, 9000) + quiet), []),
        ("two phrases, two pauses", len(cut(quiet + talk + quiet + talk + quiet)), 2),
        ("a short gap does not cut", len(cut(quiet + talk + tone(0.4, 0) + talk + quiet)), 1),
        ("long speech is cut before 30 s", [(s <= 25, p) for s, p in cut(quiet + tone(40, 6000) + quiet)],
         [(True, False), (True, True)]),
    ]
    wrong = [(name, got, want) for name, got, want in checks if got != want]
    for name, got, want in wrong:
        print(f"WRONG  {name}\n  got    {got!r}\n  wanted {want!r}")
    print(f"{len(checks) - len(wrong)} of {len(checks)} rules checks passed.")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
