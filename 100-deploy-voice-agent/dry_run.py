"""Test the voice agent against a pretend Prisma and Timbre service. No key and no network needed.

    python dry_run.py voice_server.py demo --no-llm --out out/test
    python dry_run.py voice_server.py serve --no-llm

Instead of a voice, the pretend Timbre service sends back a quiet beep whose length grows
with the text (about 0.08 s per character, like a real voice). The pretend Prisma service
can't listen: it returns the questions saved in sample_evon_turns.json, one after the other.
Evon (the AI that writes the answers) is not pretended. Add --no-llm, so its answers
saved in sample_evon_turns.json are replayed instead. The web server and its limits run for real.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many characters a real run would use.
"""

from __future__ import annotations

import base64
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
SAVED = Path(__file__).resolve().parent / "sample_evon_turns.json"
HEARD = list(json.loads(SAVED.read_text(encoding="utf-8")))  # what fake Prisma (speech-to-text) returns, in order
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

    def iter_lines(self, decode_unicode: bool = False):  # Timbre SSE
        yield from self.content.decode().splitlines()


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
        w.writeframes(b"".join(struct.pack("<h", int(1500 * math.sin(i / 20))) for i in range(n)))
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
    if "/stt/" in url:  # Prisma speech-to-text
        LOG.append({"url": url, "form": dict(data or {}), "files": sorted((files or {}).keys())})
        spoken = sum("/stt/" in r["url"] for r in LOG)
        return FakeResponse(b"", {"success": True, "transcript": HEARD[(spoken - 1) % len(HEARD)]})
    body = json or {}  # Timbre 3 text-to-speech: a beep instead of a voice
    LOG.append({"url": url, "body": body})
    if url.endswith("/tts/sse"):  # the beep in small pieces, like the real service
        audio = fake_audio(body)
        events = ["event: start", 'data: {"status": "streaming_started"}', ""]
        for i in range(0, len(audio), 4096):
            events += ["event: chunk", f'data: {{"audio": "{base64.b64encode(audio[i:i + 4096]).decode()}", "is_final": false}}', ""]
        events += ["event: complete", 'data: {"audio": "", "is_final": true}', ""]
        return FakeResponse("\n".join(events).encode())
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
        print(f"[dry run] {len(LOG)} request(s), {chars} characters")


if __name__ == "__main__":
    main()
