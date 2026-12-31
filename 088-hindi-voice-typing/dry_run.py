"""Test type_hindi_by_voice.py against a pretend Timbre and Prisma service. No network.

    python dry_run.py type_hindi_by_voice.py type-recording --out out/test
    python dry_run.py type_hindi_by_voice.py make-sample --out out/test_letter.wav

Instead of listening, the pretend Prisma service hands back the lines under "say" in
sample_letter.json, one per phrase. So the test run cuts the real recording at its pauses
and uses the real typing rules: commands, ordinary words and the undo. After the last line,
every phrase is "heard" as a fixed Hindi sentence ("this is a sample dry-run transcript").
It says nothing about how well Prisma hears.

Instead of a voice, the pretend Timbre service sends back a quiet beep whose length grows
with the text (about 0.08 s per character, like a real voice).

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many characters and seconds of audio a real run would use.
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
DRY_RUN_TRANSCRIPT = "यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।"  # what fake Prisma (speech-to-text) returns
LOG: list[dict] = []
SAMPLE_LINES = json.loads((Path(__file__).resolve().parent / "sample_letter.json").read_text(encoding="utf-8"))["say"]


class FakeResponse:
    status_code = 200

    def __init__(self, content: bytes, payload: dict | None = None):
        self.content = content
        self.payload = payload
        self.text = ""

    def json(self) -> dict:
        if self.payload is None:
            raise ValueError("not JSON")
        return self.payload


def fake_wav(text: str, cfg: dict, speed: float) -> bytes:
    """A beep as long as the line would take to say, in the format the script asked for."""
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


def fake_post(url, headers=None, json=None, timeout=None, stream=False, data=None, files=None, **_):
    if "/stt/" in url:  # Prisma speech-to-text: the next line of the sample letter
        form = dict(data or {})
        with wave.open(io.BytesIO(files["audio_file"][1])) as w:
            seconds = round(w.getnframes() / w.getframerate(), 2)
        LOG.append({"url": url, "form": form, "audio_seconds": seconds})
        transcript = SAMPLE_LINES.pop(0) if SAMPLE_LINES else DRY_RUN_TRANSCRIPT
        return FakeResponse(b"", {"success": True, "transcript": transcript})
    body = json or {}  # Timbre 3 text-to-speech: a beep instead of a voice
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_audio(body))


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
        heard = sum(r.get("audio_seconds", 0) for r in LOG)
        extra = f", {heard:.1f} s of audio sent to Prisma" if heard else ""
        print(f"[dry run] {len(LOG)} request(s), {chars} characters{extra}")


if __name__ == "__main__":
    main()
