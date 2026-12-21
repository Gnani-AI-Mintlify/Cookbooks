"""Smoke test for this cookbook. Runs the sample end to end, the way CI and coding agents do.

    python tests/test_smoke.py           # free: preview mode, nothing sent to Gnani
    python tests/test_smoke.py --live    # real run with your key from .env (costs a few paise)

Works with pytest too:  pytest tests/
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
COMMANDS = [['qa_scorecards.py', 'samples/calls', '--names', 'samples/names.txt']]


def run(live: bool = False) -> None:
    for command in COMMANDS:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / FOLDER.name
            shutil.copytree(FOLDER, work, ignore=shutil.ignore_patterns("out", ".venv", "__pycache__", ".env", "tests"))
            env = dict(os.environ)
            if live:
                if not (FOLDER / ".env").is_file() and not env.get("GNANI_API_KEY"):
                    raise SystemExit("No key yet: run the cookbook once without --dry-run (Step 5), then try again.")
                if (FOLDER / ".env").is_file():
                    shutil.copy(FOLDER / ".env", work / ".env")
            else:
                env = {k: v for k, v in env.items() if not k.startswith(("GNANI_", "LLM_"))}
            env["PYTHONIOENCODING"] = "utf-8"  # Hindi and Tamil output on Windows consoles
            args = [sys.executable] + command + ([] if live else ["--dry-run"])
            out = subprocess.run(args, cwd=work, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900, stdin=subprocess.DEVNULL)
            text = out.stdout + out.stderr
            expected = "[live]" if live else "[dry run]"
            assert out.returncode == 0, f"{' '.join(command)} failed:\n{text[-2000:]}"
            assert expected in text, f"{' '.join(command)} did not finish normally:\n{text[-2000:]}"
            assert "Traceback (most recent call last)" not in text, f"{' '.join(command)} printed a stack trace:\n{text[-2000:]}"
            check_output(work / "out", live)
            print(f"PASS  {' '.join(command)}  ({'live' if live else 'preview'})")


def check_output(out: Path, live: bool) -> None:
    """What TESTING.md asks you to check by hand, checked here on every run (preview and --live)."""
    files = [p for p in out.rglob("*") if p.suffix in (".json", ".csv", ".txt")]
    assert files, "no scorecards were written"
    text = "\n".join(p.read_text(encoding="utf-8") for p in files)
    names = [n.strip() for n in (FOLDER / "samples" / "names.txt").read_text(encoding="utf-8").splitlines() if n.strip()]
    leaked = [n for n in names if n.lower() in text.lower()]
    assert not leaked, f"customer names left in the output: {leaked}"
    numbers = set()
    for ref in (FOLDER / "samples" / "calls").glob("*.ref.txt"):
        joined = re.sub(r"(?<=\d) (?=\d)", "", ref.read_text(encoding="utf-8"))      # "9 8 7 6" -> "9876"
        numbers.update(re.findall(r"\d{9,}", joined))
    leaked = [n for n in numbers if n in re.sub(r"(?<=\d)[ -](?=\d)", "", text)]
    assert not leaked, f"full phone or account numbers left in the output: {leaked}"
    # Every call must have been understood: a near-empty transcript would also "leak nothing".
    results = {r["call_id"]: r for f in out.rglob("scorecards.json") for r in json.loads(f.read_text(encoding="utf-8"))}
    assert set(results) == {"call_001", "call_002", "sales_call"}, f"calls scored: {sorted(results)}"
    for call_id, r in results.items():
        evidence = [s.get("evidence", "") for s in r.get("scores", {}).values() if s.get("evidence")]
        assert any(e.startswith("Agent:") for e in evidence), f"{call_id}: no evidence labelled 'Agent' (wrong speaker labels or no transcript)"
    # The scripts are written so call_001 passes and the pushy sales call misses the recording disclosure.
    assert results["call_001"]["result"] == "PASS", f"call_001 should pass, got {results['call_001']['percent']}%"
    assert "recording_disclosure" in results["sales_call"]["critical_miss"], "sales_call should miss the recording disclosure"


def test_preview():
    run(live=False)


if __name__ == "__main__":
    run(live="--live" in sys.argv)
