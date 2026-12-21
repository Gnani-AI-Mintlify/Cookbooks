"""Test narration_server.py for free, against a pretend Timbre service. No credits, no network.

    python dry_run.py narration_server.py bench --words-per-sec 200 --out out/test_bench

Instead of a voice, the pretend service sends back a quiet beep whose length grows with
the text (about 0.08 s per character, like a real voice). It pretends all three ways the
program talks to Timbre 3: REST (one finished clip), SSE (the clip in small pieces) and
WebSocket (one open connection, the clip in small pieces). That is enough to check the
text, the tags, the sentence splitting and the output files. The times are not real.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many characters a real run would bill.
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

    def iter_lines(self, decode_unicode: bool = False):  # Timbre SSE
        yield from self.content.decode().splitlines()

    def close(self) -> None:
        pass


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


def fake_chunks(body: dict) -> list[str]:
    """Fake audio for one streaming request, base64-encoded in 4 KB pieces like the real API."""
    audio = fake_audio(body)
    return [base64.b64encode(audio[i:i + 4096]).decode() for i in range(0, len(audio), 4096)]


class FakeTimbreSocket:
    """Stands in for websockets.sync.client.connect() to the Timbre realtime endpoint."""

    def __init__(self, url, *args, **kwargs):
        self.url, self.pending = url, []

    def send(self, message: str) -> None:
        body = json.loads(message)
        LOG.append({"url": self.url, "body": body})
        self.pending.append({"type": "start", "message": "Streaming started"})
        self.pending += [{"type": "audio", "data": {"chunk_index": i + 1, "audio": a, "is_final": False}}
                         for i, a in enumerate(fake_chunks(body))]
        self.pending += [{"type": "complete", "data": {"audio": "", "is_final": True}},
                         {"type": "complete", "message": "Streaming completed"}]  # the real API sends both

    def recv(self, timeout=None) -> str:
        return json.dumps(self.pending.pop(0))

    def close(self) -> None:
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def fake_post(url, headers=None, json=None, timeout=None, stream=False, data=None, files=None, **_):
    body = json or {}
    LOG.append({"url": url, "body": body})
    if url.endswith("/tts/sse"):  # Timbre Server-Sent Events: start, audio chunks, complete
        events = ["event: start", 'data: {"status": "streaming_started"}', ""]
        for i, audio in enumerate(fake_chunks(body)):
            events += ["event: chunk", f'data: {{"chunk_index": {i + 1}, "audio": "{audio}", "is_final": false}}', ""]
        events += ["event: complete", 'data: {"audio": "", "is_final": true}', ""]
        return FakeResponse("\n".join(events).encode())
    return FakeResponse(fake_audio(body))  # Timbre REST: one finished clip


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # REST and SSE requests go to the pretend service instead of Gnani
    import websockets.sync.client
    websockets.sync.client.connect = FakeTimbreSocket  # and so does the WebSocket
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
