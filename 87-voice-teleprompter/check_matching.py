"""Check how the matcher copes with awkward speakers. No key and no network. It takes a few seconds.

    python dry_run.py check_matching.py

The first group in check_cases.json is written by hand. The others are made from the scripts: a jump from every
line to every other line, words dropped or changed at random, and remarks that are not in the script.
"""

import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import follow_voice as fv  # noqa: E402

ENOUGH = {"noisy": 0.97}  # chance can wipe out most of one line, and then the marker waits for the next one
CASES = json.loads((HERE / "check_cases.json").read_text(encoding="utf-8"))
OTHER_SPELLING = {"laptop": "लैपटॉप", "battery": "बैटरी", "screen": "स्क्रीन", "photo": "फोटो", "bill": "बिल", "share": "शेयर",
                  "keyboard": "कीबोर्ड", "2026": "दो हज़ार छब्बीस", "15": "पंद्रह", "पच्चीस": "25", "principal": "प्रिंसिपल"}


def after(script: fv.Script, line: int) -> fv.Matcher:
    """A matcher whose speaker has just finished this line (0 = not started)."""
    return fv.Matcher(script, (script.starts + [len(script.words)])[line])


def shown(matcher: fv.Matcher) -> int:
    """The line of the last word that was matched, from 1. 0 = not started."""
    return matcher.script.line_of[matcher.position - 1] + 1 if matcher.position else 0


def say(matcher: fv.Matcher, text: str, size: int = 4) -> int:
    """Give the matcher a few words at a time, as Prisma does. Returns how many words the marker moved."""
    words, before = text.split(), matcher.position
    for i in range(0, len(words), size):
        matcher.heard(" ".join(words[i:i + size]))
    return matcher.position - before


def hand_written(script: fv.Script) -> list[tuple[str, bool]]:
    rows = []
    for case in CASES["cases"]:
        matcher = after(script, case["from"])
        for text in case["heard"]:
            matcher.heard(text)
        rows.append((f"{case['name']}: line {case['line']}, got {shown(matcher)}", shown(matcher) == case["line"]))
    return rows


def jumps(script: fv.Script) -> list[tuple[str, bool]]:
    rows = []
    for start in range(len(script.lines) + 1):
        for target, line in enumerate(script.lines, 1):
            matcher = after(script, start)
            say(matcher, line)
            rows.append((f"after line {start}, reads line {target}, got {shown(matcher)}", shown(matcher) == target))
    return rows


def noisy(script: fv.Script) -> list[tuple[str, bool]]:
    rows = []
    for seed in range(60):
        rng, matcher = random.Random(seed), after(script, 0)
        for number, line in enumerate(script.lines, 1):
            kept = [w for w in line.split() if rng.random() >= 0.12]
            words = [rng.choice(["हम्म", "यार", "वो"]) if rng.random() < 0.08 else OTHER_SPELLING.get(w.strip("।,"), w)
                     for w in kept]
            say(matcher, " ".join(words), rng.randint(2, 6))
            rows.append((f"noisy reading {seed}, line {number}, got {shown(matcher)}", shown(matcher) == number))
    return rows


def off_script(script: fv.Script) -> list[tuple[str, bool]]:
    rows = []
    for line in range(len(script.lines)):
        for remark in CASES["off_script"]:
            moved = say(after(script, line), remark)
            rows.append((f"after line {line}, says {remark!r}, moved {moved} words", abs(moved) <= 1))
    return rows


def main() -> None:
    script = fv.load_script(HERE / "script.txt")
    other = fv.Script("\n".join(CASES["other_script"]), "other_script")
    wrong = total = 0
    for name, check, text in (("awkward moments, written by hand", hand_written, script),
                              ("a jump from every line to every line", jumps, script),
                              ("one word in five dropped or changed", noisy, script),
                              ("remarks that are not in the script", off_script, script),
                              ("another script: jumps", jumps, other),
                              ("another script: dropped or changed words", noisy, other),
                              ("another script: remarks", off_script, other)):
        rows = check(text)
        bad = [row for row, right in rows if not right]
        good = len(rows) - len(bad)
        passed = good >= ENOUGH.get(check.__name__, 1) * len(rows)
        print(f"  {'ok' if passed else 'NO'}    {name}: {good} of {len(rows)}")
        for row in bad[:12] if not passed else []:
            print(f"        {row}")
        wrong, total = wrong + (not passed), total + 1
    for remark in CASES["known_limits"]:  # not a pass or a fail: a remark made of the script's own words
        moved = [say(after(script, line), remark) for line in range(len(script.lines))]
        print(f"  known limit: {remark!r} moves the marker from {sum(abs(m) > 1 for m in moved)} of {len(moved)} places")
    print(f"{total - wrong} of {total} groups passed. Nothing was sent to Gnani.")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
