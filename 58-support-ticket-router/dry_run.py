"""Test route_tickets.py for free, with the internet switched off. No credits, no network.

    python dry_run.py route_tickets.py --no-llm --out out/test_tickets

Evon (the AI that sorts the tickets) is not pretended. Always add --no-llm, so the answers saved
in sample_evon_answers.json from a real run are replayed instead. Everything else is the real
program: reading the files, checking them, scoring the answers and writing the report.

Nothing can be sent by accident: this tester blocks every connection while the program runs.
"""

from __future__ import annotations

import runpy
import socket
import sys


def blocked(*args, **kwargs):
    raise OSError("the free test tried to use the internet, which is switched off")


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Usage: python dry_run.py route_tickets.py --no-llm --out out/test_tickets")
    if "--no-llm" not in sys.argv and "--help" not in sys.argv:
        sys.exit("Error: add --no-llm to a free test. Without it, the program would ask the real Evon.")
    socket.socket.connect = socket.create_connection = socket.getaddrinfo = blocked
    sys.argv = sys.argv[1:]
    runpy.run_path(sys.argv[0], run_name="__main__")
    print("[dry run] Internet switched off, nothing sent, nothing charged.")


if __name__ == "__main__":
    main()
