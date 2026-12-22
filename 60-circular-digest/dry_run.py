"""Test digest_circulars.py for free, with the internet switched off. No credits, no network.

    python dry_run.py digest_circulars.py digest --no-llm --out out/test

Evon (the AI that writes the summaries) is not pretended. Add --no-llm, so the summaries
saved in sample_summaries.json are replayed instead. Without it, this tester stops.

Everything else runs for real: reading the PDFs, checking every quote and number against
them, and writing the digest. Links can't be opened here and are listed as skipped. To try
your own files and links for free, use the check command, without this tester:

    python digest_circulars.py check my_circulars
"""

from __future__ import annotations

import runpy
import socket
import sys
from pathlib import Path


def no_network(*_, **__):
    raise OSError("the free test does not use the internet")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    if "digest" in sys.argv[2:] and "--no-llm" not in sys.argv:
        raise SystemExit("Error: add --no-llm to a test run. Without it, Evon is asked for real, and billed.")
    script = Path(sys.argv[1]).resolve()
    # Every connection, to Gnani or to a website, starts with one of these.
    socket.getaddrinfo = socket.create_connection = socket.socket.connect = no_network
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    runpy.run_path(str(script), run_name="__main__")
    print("[dry run] 0 requests sent, nothing billed")


if __name__ == "__main__":
    main()
