"""Test practise_pitch.py for free, against a pretend Timbre and Prisma service. No credits, no network.

    python dry_run.py practise_pitch.py practise --no-llm --out out/test
    python dry_run.py practise_pitch.py make-sample --out out/test_agents
    python dry_run.py check_rules.py

The pretend Timbre service sends back a quiet beep whose length grows with the text (about 0.08 s per
character, like a real voice), instead of a voice.

The pretend Prisma service "hears" the words saved in sample_transcripts.json for the sample agents, so the
free test runs the real rules and gives real marks. Any other recording is heard as a fixed Hindi sentence
("this is a sample dry-run transcript").

Evon (the AI that plays the customer and points at your words) is not pretended. Add --no-llm, so the answers
saved in sample_evon_answers.json are replayed instead.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last line printed says
how many characters and seconds a real run would bill.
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
PLACEHOLDER = "यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।"
SAVED = json.loads((Path(__file__).resolve().parent / "sample_transcripts.json").read_text(encoding="utf-8"))
LOG: list[dict] = []
SECONDS = [0.0]


class FakeResponse:
    status_code = 200
    text = ""

    def __init__(self, content: bytes = b"", payload: dict | None = None):
        self.content = content
        self.payload = payload

    def json(self) -> dict:
        if self.payload is None:
            raise ValueError("not JSON")
        return self.payload


def fake_wav(text: str, cfg: dict) -> bytes:
    """A beep as long as the line would take to say, in the format the script asked for."""
    rate = cfg.get("sample_rate", 48000)
    n = int(rate * max(0.3, len(text) * SECONDS_PER_CHAR))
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


def fake_post(url, headers=None, json=None, timeout=None, files=None, data=None, **_):
    if "/stt/v3" in url:  # Prisma speech-to-text
        name, sound = files["audio_file"]
        sound = sound if isinstance(sound, bytes) else sound.read()
        with wave.open(io.BytesIO(sound)) as w:
            SECONDS[0] += w.getnframes() / w.getframerate()
        LOG.append({"url": url, "file": name, "data": data})
        agent, _, turn = name.removesuffix(".wav").partition(".turn_")  # anita.turn_1.wav
        words = SAVED.get(agent, [])
        return FakeResponse(payload={"transcript": words[int(turn) - 1] if turn.isdecimal() and 0 < int(turn) <= len(words) else PLACEHOLDER})
    body = json or {}  # Timbre 3 text-to-speech: a beep instead of a voice
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {})))


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    script = Path(sys.argv[1]).resolve()
    if not script.exists():
        raise SystemExit(f"Error: File not found: {sys.argv[1]}")
    os.environ["GNANI_API_KEY"] = "vach_dry_run_key"  # your real key is never used in a test
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every request goes to the pretend service instead of Gnani
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        out = Path("out")
        out.mkdir(exist_ok=True)
        (out / "dry_run_requests.json").write_text(json.dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8")
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters, {SECONDS[0]:.1f} s of audio for Prisma")


if __name__ == "__main__":
    main()
