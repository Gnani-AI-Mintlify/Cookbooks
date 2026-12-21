"""Smoke test for this cookbook. Runs the sample end to end, the way CI and coding agents do.

    python tests/test_smoke.py           # free: preview mode, nothing sent to Gnani
    python tests/test_smoke.py --live    # real run with your key from .env (costs a few paise)

Works with pytest too:  pytest tests/
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
COMMANDS = [['interview_coach.py', 'samples/support_executive.json', '--answers', 'samples/answers']]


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
    """Checks on what the run produced. This cookbook has none beyond a clean finish."""


def test_preview():
    run(live=False)


if __name__ == "__main__":
    run(live="--live" in sys.argv)
