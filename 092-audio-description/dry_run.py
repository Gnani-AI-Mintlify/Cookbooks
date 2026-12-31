"""Test add_audio_description.py against a pretend Prisma and Timbre service. No network.

    python dry_run.py add_audio_description.py gaps --out out/test
    python dry_run.py add_audio_description.py add --out out/test

The pretend Prisma service returns what Prisma heard in sample_video.mp4 on a real run, saved in sample_prisma.json,
so the gaps are the real ones. It returns the same lines for any other video.

Instead of a voice, the pretend Timbre service sends back a quiet beep whose length grows with the text (0.08 s per
character, shorter at the fast speed). ffmpeg runs for real, so the test makes a real video (with beeps).

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many characters a real run would use.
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
SAVED = Path(__file__).resolve().parent / "sample_prisma.json"
LOG: list[dict] = []


class FakeResponse:
    status_code = 200
    text = ""

    def __init__(self, content: bytes, payload: dict | None = None):
        self.content = content
        self.payload = payload

    def json(self) -> dict:
        if self.payload is None:
            raise ValueError("not JSON")
        return self.payload


def fake_wav(text: str, cfg: dict, speed: float) -> bytes:
    """A beep as long as the line would take to say at that speed, in the format the script asked for."""
    rate = cfg.get("sample_rate", 48000)
    n = int(rate * max(0.3, len(text) * SECONDS_PER_CHAR / speed))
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


def fake_batch(method: str, url: str, files=None) -> FakeResponse:
    """Prisma Batch: every job is finished at once."""
    LOG.append({"url": url, "method": method, "files": [f[0] for f in files or []]})
    if method == "get" and url.endswith("/files"):
        return FakeResponse(b"", {"data": [{"status": "COMPLETED", "transcript_url": "https://dry-run.invalid/transcript.json"}]})
    return FakeResponse(b"", {"job_id": "test-job", "status": "COMPLETED"})


def fake_get(url, headers=None, timeout=None, **_):
    if url.startswith("https://dry-run.invalid/"):
        return FakeResponse(b"", json.loads(SAVED.read_text(encoding="utf-8")))
    return fake_batch("get", url)


def fake_post(url, headers=None, json=None, timeout=None, files=None, **_):
    if "/stt/" in url:
        return fake_batch("post", url, files)
    body = json or {}
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {}), body.get("speed", 1.0)))


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post, requests.get = fake_post, fake_get  # every request goes to the pretend service instead of Gnani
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
        print(f"[dry run] {len(LOG)} request(s), {chars} characters")


if __name__ == "__main__":
    main()
