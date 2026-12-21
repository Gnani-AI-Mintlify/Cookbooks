"""Test commentate_match.py for free, against a pretend Timbre service. No credits, no network.

    python dry_run.py commentate_match.py --no-llm --out out/test

Instead of a voice, the pretend service sends back a quiet beep whose length grows with
the text (about 0.08 s per character, like a real voice). That is enough to check the
match file, the ball feed, the score, the tags, the clips and commentary.json. Real clip
lengths differ a little, and the delivery-to-audio times are near zero because nothing
goes over the network.

Evon (the AI that writes the lines for fours, sixes, wickets and the winning ball) is not
pretended. Add --no-llm, as shown above, so the lines saved in sample_evon_lines.json are
replayed instead (and the fixed lines from match.json for any other big moment).

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many characters a real run would bill.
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


def fake_wav(text: str, cfg: dict, speed: float) -> bytes:
    """A beep as long as the line would take to say at that speed, in the format the script asked for."""
    rate = cfg.get("sample_rate", 48000)
    seconds = max(0.3, len(text) * SECONDS_PER_CHAR / speed)
    n = int(rate * seconds)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(cfg.get("num_channels", 1))
        w.setsampwidth(cfg.get("sample_width", 2))
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(800 * math.sin(i / 20))) for i in range(n)))
    data = bytearray(buf.getvalue())
    # The real API writes an "unknown length" header; copy that so the header fix gets tested too.
    data[4:8] = data[40:44] = struct.pack("<I", 0xFFFFFFFF)
    return bytes(data)


def fake_post(url, headers=None, json=None, timeout=None, **_):
    body = json or {}
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {}), body.get("speed", 1.0)))


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every request goes to the pretend service instead of Gnani
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        out = Path("out")
        out.mkdir(exist_ok=True)
        (out / "dry_run_requests.json").write_text(
            __import__("json").dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        chars = sum(len(r["body"].get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters")


if __name__ == "__main__":
    main()
