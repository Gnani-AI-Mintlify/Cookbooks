"""Test the tester against a pretend Timbre 3 and Prisma service. No network, no key.

    python dry_run.py test_voice_agent.py run --out out/test
    python dry_run.py test_voice_agent.py prove --out out/test_prove

Instead of a voice, the pretend Timbre 3 sends back a tone, about 0.08 s for each character, like a real
voice. Each text gets its own pitch. The pretend Prisma measures the pitch of the sound it is given and
returns that text. So the calls run in real time and the checks work on what was really "said", but
nothing here shows how well a real voice is understood.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many characters a real run would use.
"""

from __future__ import annotations

import array
import io
import json
import math
import os
import runpy
import struct
import sys
import threading
import wave
from pathlib import Path

import requests

SECONDS_PER_CHAR = 0.08  # measured on live Timbre 3 audio (Hindi)
RATE = 16000
PITCHES = [300 + 25 * i for i in range(140)]  # Hz
TEXTS: list[str] = []  # the text at each pitch, in the order they were first spoken
LOCK = threading.Lock()
LOG: list[dict] = []


class FakeResponse:
    status_code = 200
    text = ""

    def __init__(self, content: bytes = b"", payload: dict | None = None):
        self.content, self.payload = content, payload

    def json(self) -> dict:
        return self.payload


def fake_voice(text: str, rate: int) -> bytes:
    with LOCK:
        if text not in TEXTS:
            TEXTS.append(text)
        number = TEXTS.index(text)
    if number >= len(PITCHES):
        raise ValueError(f"The test run can tell {len(PITCHES)} different sentences apart. Test fewer calls with --only.")
    step = 2 * math.pi * PITCHES[number] / rate
    n = int(rate * max(0.3, len(text) * SECONDS_PER_CHAR))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(array.array("h", [int(4000 * math.sin(i * step)) for i in range(n)]).tobytes())
    data = bytearray(buf.getvalue())
    # The real API writes an "unknown length" header; copy that so the header fix gets tested too.
    data[4:8] = data[40:44] = struct.pack("<I", 0xFFFFFFFF)
    return bytes(data)


def fake_hearing(wav: bytes) -> str:
    """The text of each tone in the sound. Tones with 0.3 s of quiet between them are separate."""
    with wave.open(io.BytesIO(wav)) as w:
        sound = array.array("h", w.readframes(w.getnframes()))
    size = RATE // 50
    levels = [sum(map(abs, sound[i:i + size])) / size for i in range(0, len(sound), size)]
    loud = [i for i, level in enumerate(levels) if level > max(levels) * 0.4]
    said, begin = [], 0
    for i in range(len(loud)):
        if i + 1 == len(loud) or loud[i + 1] - loud[i] > 15:
            middle = (loud[begin] + loud[i]) * size // 2
            said.append(text_at_pitch(sound[max(0, middle - RATE // 16):middle + RATE // 16]))
            begin = i + 1
    return " ".join(said)


def text_at_pitch(piece: array.array) -> str:
    def strength(pitch: int) -> float:  # Goertzel: how much of one pitch is in the sound
        c, a, b = 2 * math.cos(2 * math.pi * pitch / RATE), 0.0, 0.0
        for s in piece:
            a, b = s + c * a - b, a
        return a * a + b * b - c * a * b

    return max(zip(TEXTS, PITCHES), key=lambda pair: strength(pair[1]))[0] if TEXTS else ""


def fake_post(url, headers=None, json=None, timeout=None, data=None, files=None, **_):
    if "/stt/" in url:
        LOG.append({"url": url, "form": dict(data or {})})
        return FakeResponse(payload={"success": True, "transcript": fake_hearing(files["audio_file"][1])})
    LOG.append({"url": url, "body": json})
    return FakeResponse(fake_voice(json["text"], json["audio_config"]["sample_rate"]))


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
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} characters")


if __name__ == "__main__":
    main()
