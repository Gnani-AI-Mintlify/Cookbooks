"""Measure the name search on the sentences in test_sentences.json. Needs no key and sends nothing.

    python check_matching.py
"""

from __future__ import annotations

import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import monitor_media as mm  # noqa: E402


def measure(cases: list[dict], names: list[dict], limit: float) -> dict:
    """Count the mentions that were found, missed, and reported by mistake."""
    before, mm.SOUND_LIMIT = mm.SOUND_LIMIT, limit
    total, notes = Counter(), []
    for case in cases:
        found = mm.find_names([w for w, _, _ in mm.words_of(case["text"])], names)
        got, want = Counter(m["name"] for m in found), Counter(case["want"])
        total["said"] += sum(want.values())
        total["found"] += sum((got & want).values())
        total["false"] += sum((got - want).values())
        notes += [f"missed     {n}: {case['text']}" for n in (want - got).elements()]
        notes += [f"false hit  {n}: {case['text']}" for n in (got - want).elements()]
    mm.SOUND_LIMIT = before
    return {"said": total["said"], "found": total["found"], "false": total["false"], "notes": notes}


def main() -> None:
    data = json.loads((HERE / "test_sentences.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "names.txt"
        path.write_text("\n".join(data["names"]), encoding="utf-8")
        names = mm.read_names(path)
    steps = ((-1, "same spelling"), (mm.SAME_SOUND, "and same sound"), (mm.SOUND_LIMIT, "and to check (used)"), (0.35, "looser, to compare"))
    for part in ("tuning", "final"):
        print(f"{part}: {len(data[part])} sentences")
        for limit, what in steps:
            r = measure(data[part], names, limit)
            print(f"  {what:<20} found {r['found']:>2} of {r['said']}, false hits {r['false']}")
        for note in measure(data[part], names, mm.SOUND_LIMIT)["notes"]:
            print(f"        {note}")


if __name__ == "__main__":
    main()
