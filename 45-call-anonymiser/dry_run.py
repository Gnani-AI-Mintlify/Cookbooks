"""Test anonymise_calls.py for free, against a pretend Timbre and Prisma service. No credits, no network.

    python dry_run.py anonymise_calls.py anonymise --audio out/test_calls --out out/test

Instead of a voice, the pretend Timbre service sends back a quiet beep whose length grows
with the text (about 0.08 s per character, like a real voice). Instead of listening, the
pretend Prisma service "hears" a short call, one sentence per turn, with a name, a mobile
number and an OTP in it. So the free test runs the real rules: finding the details,
replacing them with fakes and re-voicing every turn. A re-voiced turn is "heard" as a fixed
Hindi sentence ("this is a sample dry-run transcript"), so the leak check finds nothing.

Make the pretend calls first, in their own folder:

    python dry_run.py anonymise_calls.py make-sample --out out/test_calls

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
DRY_RUN_TRANSCRIPT = "यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।"  # what fake Prisma hears in a re-voiced turn
CALL_TURNS = [  # what fake Prisma hears in the original call, turn after turn
    "नमस्ते, मैं प्रिया बोल रही हूँ। बताइए, क्या मदद करूँ?",
    "मेरा नाम राजेश कुमार है। मेरा कार्ड खो गया है।",
    "ठीक है राजेश जी। अपना मोबाइल नंबर बताइए।",
    "9876543210",
    "मैंने ओटीपी भेजा है, बताइए।",
    "ओटीपी है 471925।",
    "कार्ड बंद हो गया है, फ़ीस 200 रुपये है।",
    "ठीक है, धन्यवाद।",
]
HEARD = [0]
LOG: list[dict] = []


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
    if "/stt/" in url:  # Prisma speech-to-text: the recording's script if make-sample saved one
        form = dict(data or {})
        LOG.append({"url": url, "form": form, "files": sorted((files or {}).keys())})
        language = str(form.get("language_code", "hi-IN")).split(",")[0]
        transcript = DRY_RUN_TRANSCRIPT
        audio = (files or {}).get("audio_file")
        if audio and not str(audio[0]).startswith("anon_"):  # a turn of the original call
            transcript = CALL_TURNS[HEARD[0] % len(CALL_TURNS)]
            HEARD[0] += 1
        return FakeResponse(b"", {"success": True, "transcript": transcript,
                                  "model": form.get("model", "prisma-v2.5"),
                                  "detected_language_code": language if language != "indic-auto" else "hi-IN"})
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
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters")


if __name__ == "__main__":
    main()
