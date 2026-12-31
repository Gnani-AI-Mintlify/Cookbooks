"""Test the sheet script against a pretend Timbre service and a pretend Google. Nothing is sent, no account is used.

    python dry_run.py speak_sheet.py speak --out out/test

It runs speak_sheet.py, which runs Code.gs, unchanged. Instead of a voice, the pretend service sends back a silent MP3
whose length grows with the text (about 0.08 s per character, like a real voice). That is enough to check which rows
are sent, the links, the statuses and the files. A test run never waits, never asks a question, and marks its rows
with other IDs, so a real run doesn't take the silent files for finished audio.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last line printed says how
many characters a real run would use.
"""

from __future__ import annotations

import json
import math
import os
import runpy
import sys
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


def silent_mp3(text: str, cfg: dict, speed: float) -> bytes:
    """A silent MP3 as long as the line would take to say, in the format Code.gs asks for (24 kHz, 64 kbit/s, mono)."""
    if (cfg.get("container"), cfg.get("sample_rate"), cfg.get("bitrate")) != ("mp3", 24000, "64k"):
        raise ValueError("dry_run.py only knows the audio format mp3, 24000, 64k. Change silent_mp3() to match Code.gs.")
    frame = bytes((0xFF, 0xF3, 0x84, 0xC4)) + bytes(188)  # 24 thousandths of a second
    return frame * math.ceil(max(0.3, len(text) * SECONDS_PER_CHAR / speed) / 0.024)


def fake_post(url, headers=None, json=None, timeout=None, **_):
    body = json or {}
    LOG.append({"url": url, "body": body})
    return FakeResponse(silent_mp3(body.get("text", ""), body.get("audio_config", {}), body.get("speed", 1.0)))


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
        print(f"[dry run] {len(LOG)} request(s), {chars} characters")


if __name__ == "__main__":
    main()
