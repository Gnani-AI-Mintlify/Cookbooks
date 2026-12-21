"""Test brand_voice_campaign.py for free, against a pretend Gnani service. No credits, no network.

    python dry_run.py brand_voice_campaign.py --translations sample_translations.json --out out/test_brand_voice

The pretend service stands in for the three Gnani services this cookbook uses:

- Voice Cloned TTS sends back a quiet beep whose length grows with the text (about 0.08 s
  per character, like a real voice) instead of the cloned voice.
- Prisma (speech-to-text) always "hears" the same fixed Hindi test sentence, so every clip's
  words check says "words differ, needs review". That is expected in a dry run.
- Voice Clone Embeddings always returns the same fingerprint, so every clip "matches" the voice.

That is enough to check the consent, the tags, the scripts and the output files. Evon (the AI
writing model) is not pretended, so pass --translations sample_translations.json as shown above.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many characters a real run would bill.
"""

from __future__ import annotations

import io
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

    def close(self) -> None:
        pass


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
    if "/stt/" in url:  # Prisma speech-to-text: a fixed transcript, so the rest of the script can run
        form = dict(data or {})
        LOG.append({"url": url, "form": form, "files": sorted((files or {}).keys())})
        language = str(form.get("language_code", "hi-IN")).split(",")[0]
        return FakeResponse(b"", {"success": True, "transcript": DRY_RUN_TRANSCRIPT,
                                  "model": form.get("model", "prisma-v2.5"),
                                  "detected_language_code": language if language != "indic-auto" else "hi-IN"})
    if "voice-clone/embeddings" in url:  # voice cloning: a fixed embedding, so every clip "matches" the reference
        LOG.append({"url": url, "files": sorted((files or {}).keys())})
        vector = struct.pack("<768f", *(math.sin(i) for i in range(768)))
        return FakeResponse(b"", {"success": True, "data": {"voice_clone_embedding": {
            "embedding": __import__("base64").b64encode(vector).decode(), "shape": [1, 768], "dtype": "torch.bfloat16"}}})
    body = json or {}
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
