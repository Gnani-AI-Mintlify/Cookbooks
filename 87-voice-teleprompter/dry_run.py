"""Test follow_voice.py against a pretend Timbre and Prisma service. No network.

    python dry_run.py follow_voice.py follow --out out/test
    python dry_run.py check_matching.py
    python dry_run.py follow_voice.py serve --out out/test_page
    python dry_run.py follow_voice.py make-sample --out out/test_take.wav

The pretend Prisma does not listen. It plays back sample_heard.json: what the real Prisma heard in
sample_take.wav, each piece at the moment it arrived. So the marker moves through the sample as in a real run.
With another recording or your microphone, you still get the sample's words. The follow command
doesn't wait for the recording to play, so a test takes a few seconds.

Instead of a voice, the pretend Timbre 3 sends back a quiet beep whose length grows with the text
(about 0.08 s per character, like a real voice).

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last line
printed says how many characters and seconds of audio a real run would use.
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
    # The real API writes an "unknown length" header; mimic it so dry runs exercise the fix.
    data[4:8] = data[40:44] = struct.pack("<I", 0xFFFFFFFF)
    return bytes(data)


def fake_audio(body: dict) -> bytes:
    cfg = body.get("audio_config", {})
    if cfg.get("container") in {"wav", "raw", None}:
        wav = fake_wav(body.get("text", ""), cfg, body.get("speed", 1.0))
        return wav[44:] if cfg.get("container") == "raw" else wav  # raw: headerless 16-bit PCM
    return b"OggS-fake-audio"  # other formats: opaque bytes are enough


class FakePrismaStream:
    """Stands in for an asyncio websockets.connect() to the Prisma realtime endpoint (/stt/v3/stream).

    It counts the seconds of sound it is sent, and returns each saved piece of text when its time comes."""

    def __init__(self, url: str, headers: dict):
        import asyncio

        self.rate = int(headers.get("x-sample-rate", 16000))
        self.entry = {"url": url, "headers": {k: v for k, v in headers.items() if k != "x-api-key-id"},
                      "stream_seconds": 0.0}
        LOG.append(self.entry)
        self.pieces = json.loads((Path(__file__).resolve().parent / "sample_heard.json").read_text(encoding="utf-8"))
        self.queue: asyncio.Queue = asyncio.Queue()
        self.closed = False
        self.queue.put_nowait({"type": "connected", "config": {"sample_rate": self.rate, "chunk_size": 512}})

    async def send(self, message) -> None:
        if isinstance(message, str):
            return  # a commit: the saved pieces are already cut
        self.entry["stream_seconds"] = round(self.entry["stream_seconds"] + len(message) / 2 / self.rate, 3)
        while self.pieces and self.pieces[0]["at_s"] <= self.entry["stream_seconds"]:
            piece = self.pieces.pop(0)
            self.queue.put_nowait({"type": "transcript", "text": piece["heard"], "latency": piece["prisma_ms"], "is_final": True})

    async def recv(self) -> str:
        msg = await self.queue.get()
        if msg is None:
            import websockets

            raise websockets.exceptions.ConnectionClosedOK(None, None)
        return json.dumps(msg, ensure_ascii=False)

    def __aiter__(self):
        return self

    async def __anext__(self) -> str:
        msg = await self.queue.get()
        if msg is None:
            raise StopAsyncIteration
        return json.dumps(msg, ensure_ascii=False)

    async def close(self) -> None:
        if not self.closed:
            self.closed = True
            self.queue.put_nowait(None)


async def fake_prisma_connect(url, *args, additional_headers=None, **kwargs):
    return FakePrismaStream(url, dict(additional_headers or {}))


def fake_post(url, headers=None, json=None, timeout=None, **_):
    body = json or {}  # Timbre 3 text-to-speech: the sample recording (make-sample)
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_audio(body))


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every Timbre request goes to the pretend service instead of Gnani
    try:  # Prisma realtime (asyncio WebSocket)
        import websockets
        websockets.connect = fake_prisma_connect
    except ImportError:
        pass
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
        streamed = sum(r.get("stream_seconds", 0) for r in LOG)
        extra = f", {streamed:.1f} s of audio streamed to Prisma" if streamed else ""
        print(f"[dry run] {len(LOG)} request(s), {chars} characters{extra}")


if __name__ == "__main__":
    main()
