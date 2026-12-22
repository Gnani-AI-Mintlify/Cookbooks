"""Test make_credit_memo.py for free, with the internet switched off. No credits, no network.

    python dry_run.py make_credit_memo.py --no-llm --out out/test

Evon (the AI that finds the facts in the notes) is not pretended. Add --no-llm, so the
answers saved in sample_evon_turns.json are replayed instead. Everything after Evon is the
real program: the check against the notes, the amounts, the missing fields and the memos.

If you forget --no-llm, the tester stops before anything is sent. It also blocks every
connection while the program runs, so a test can never cost anything.
"""

from __future__ import annotations

import os
import runpy
import socket
import sys
from pathlib import Path


def blocked(*_, **__):
    raise OSError("The free test tried to use the internet, so it was stopped. Nothing was sent.")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    if "--no-llm" not in sys.argv and not {"-h", "--help"} & set(sys.argv):
        raise SystemExit("Error: Add --no-llm to a free test. Evon is not pretended, so without it the real Evon would be asked.")
    os.environ["TIMBRE_DRY_RUN"] = "1"  # the same marker the other cookbooks' testers set
    socket.socket.connect = blocked
    socket.create_connection = blocked
    socket.getaddrinfo = blocked
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    runpy.run_path(str(script), run_name="__main__")
    print("[dry run] 0 request(s) sent, nothing charged")


if __name__ == "__main__":
    main()
