"""Test make_bulletin.py for free, against a pretend Timbre service. No credits, no network.

    python dry_run.py make_bulletin.py --scripts sample_scripts.json --time 18:00 --out out/test_bulletin

Instead of a voice, the pretend service sends back a quiet beep whose length grows with
the text (about 0.08 s per character, like a real voice, and shorter when the program asks
for a faster read). That is enough to check the feed, the running order, the tags, the fit
to the slot and the output files. Real timings differ a little.

Evon (the AI writing model) is not pretended. Pass --scripts sample_scripts.json, as above,
so the program uses Evon's saved Hindi scripts instead of calling Evon. For your own feed,
leave out --scripts: your real key from .env is used for Evon only (a few paise), and the
voices are still pretended and free.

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

    def __init__(self, content: bytes):
        self.content = content
        self.text = ""

    def json(self) -> dict:
        raise ValueError("not JSON")


def fake_wav(text: str, cfg: dict, speed: float) -> bytes:
    """A beep as long as the text would take to say, in the format the script asked for."""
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


def fake_audio(body: dict) -> bytes:
    cfg = body.get("audio_config", {})
    if cfg.get("container") in {"wav", "raw", None}:
        wav = fake_wav(body.get("text", ""), cfg, body.get("speed", 1.0))
        return wav[44:] if cfg.get("container") == "raw" else wav  # raw: headerless 16-bit PCM
    return b"OggS-fake-audio"  # other formats: opaque bytes are enough


def fake_post(url, headers=None, json=None, timeout=None, **_):
    body = json or {}
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_audio(body))


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    # Load your real key first (if there is one), so Evon can still write scripts for your own feed.
    # Timbre is always pretended below, so the voices stay free either way.
    from dotenv import load_dotenv
    load_dotenv(script.parent / ".env")
    if not os.getenv("GNANI_API_KEY", "").strip():  # no .env yet, or one with no key pasted in
        os.environ["GNANI_API_KEY"] = "vach_dry_run_key"
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every Timbre request goes to the pretend service instead of Gnani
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
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters")


if __name__ == "__main__":
    main()
