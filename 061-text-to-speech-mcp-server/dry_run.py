"""Test the MCP server for free, against a pretend Timbre service. Nothing is sent and nothing is played.

    python dry_run.py speech_server.py demo --out out/test

It runs speech_server.py unchanged. Instead of a voice, the pretend service sends back a beep about as long as the words
would take to say (0.08 s per character). That is enough to check the tools, the refusals, the limits and the files.

It can also stand in for the real server inside your AI app:

    python speech_server.py setup --pretend

Every request a real run would have sent is saved to dry_run_requests.json in the --out folder, and the last line says
how many characters a real run would use.
"""

from __future__ import annotations

import io
import json
import math
import os
import runpy
import struct
import sys
import wave
from pathlib import Path

import requests

SECONDS_PER_CHAR = 0.08  # measured on live Timbre 3 audio (Hindi)
LOG: list[dict] = []


class FakeResponse:
    status_code = 200
    text = ""

    def __init__(self, content: bytes):
        self.content = content

    def json(self) -> dict:
        raise ValueError("not JSON")


def beep(text: str, rate: int, speed: float) -> bytes:
    frames = int(max(0.3, len(text) * SECONDS_PER_CHAR / speed) * rate)
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(3000 * math.sin(2 * math.pi * 440 * i / rate))) for i in range(frames)))
    return out.getvalue()


def fake_post(url, headers=None, json=None, timeout=None, **_):
    body = json or {}
    LOG.append({"url": url, "body": body})
    return FakeResponse(beep(body.get("text", ""), body["audio_config"]["sample_rate"], body.get("speed") or 1.0))


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ["GNANI_API_KEY"] = "vach_dry_run_key"  # your real key is not used, even if there is one
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every request goes to the pretend service instead of Gnani
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv[:-1] else script.parent / "out"
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        out.mkdir(parents=True, exist_ok=True)
        (out / "dry_run_requests.json").write_text(
            __import__("json").dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8")
        chars = sum(len(r["body"].get("text", "")) for r in LOG)
        # The server's normal output carries messages to the AI app, so this line goes to the error output there.
        print(f"[dry run] {len(LOG)} request(s), {chars} characters", file=sys.stderr if "serve" in sys.argv else sys.stdout)


if __name__ == "__main__":
    main()
