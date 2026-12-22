"""Test test_bot.py for free, with the internet switched off. No credits, no network.

    python dry_run.py test_bot.py --no-llm --out out/test_run

Evon (the AI that plays the shop bot) is not pretended. Always add --no-llm, so the replies saved
in sample_bot_replies.json from a real run are used instead. Everything else is the real program:
reading the files, checking them, scoring the replies and writing the report.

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
        sys.exit("Usage: python dry_run.py test_bot.py --no-llm --out out/test_run")
    if "--no-llm" not in sys.argv and "--help" not in sys.argv:
        sys.exit("Error: add --no-llm to a free test. Without it, the program would send messages to the real bot.")
    socket.socket.connect = socket.create_connection = socket.getaddrinfo = blocked
    sys.argv = sys.argv[1:]
    runpy.run_path(sys.argv[0], run_name="__main__")
    print("[dry run] Internet switched off, nothing sent, nothing charged.")


if __name__ == "__main__":
    main()
