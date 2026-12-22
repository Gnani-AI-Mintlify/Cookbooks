"""Test triage_complaints.py for free, with the network switched off. No credits, no key needed.

    python dry_run.py triage_complaints.py --no-llm --out out/test_triage

Evon (the AI that sorts the complaints and drafts the replies) is not pretended. Add --no-llm,
so the answers saved in sample_evon_triage.json are replayed instead. Everything else is the real
program: your files are checked, the dates are worked out, the replies are checked and the review
pack is written.

If the program tries to reach Evon anyway, this tester stops it before anything is sent.
"""

from __future__ import annotations

import os
import runpy
import socket
import sys
from pathlib import Path


def no_network(*_args, **_kwargs):
    raise SystemExit("Error: this free test has no network, and Evon is not pretended. Add --no-llm to the command.")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ["GNANI_API_KEY"] = "vach_dry_run_key"  # never the real key, even if .env has one
    os.environ["LLM_API_KEY"] = ""
    os.environ["TIMBRE_DRY_RUN"] = "1"
    socket.getaddrinfo = no_network
    socket.create_connection = no_network
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    runpy.run_path(str(script), run_name="__main__")
    print("[dry run] Nothing was sent and nothing was charged.")


if __name__ == "__main__":
    main()
