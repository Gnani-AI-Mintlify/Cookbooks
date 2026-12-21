"""Test monitor_compliance.py for free, against a pretend Timbre and Prisma service. No credits, no network.

    python dry_run.py monitor_compliance.py make-call --out out/test_call.wav
    python dry_run.py monitor_compliance.py monitor --audio out/test_call.wav --no-browser --out out/test_monitor

make-call, and the spoken alerts in monitor: instead of a voice, the pretend Timbre service
sends back a quiet beep whose length grows with the text (about 0.08 s per character, like a real voice).

monitor: the pretend Prisma realtime service listens to each side of the call. Every time
someone stops talking, it sends back the same placeholder sentence
("यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।", "this is a dry-run sample transcript"). No rule
matches that sentence, so every required disclosure is reported as missed. That is enough to
check the call file, the rules, the deadlines, the alerts and the output files.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many characters and seconds of audio a real run would bill.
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


class FakeResponse:
    status_code = 200

    def __init__(self, content: bytes):
        self.content = content
        self.text = ""

    def json(self) -> dict:
        raise ValueError("not JSON")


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


def fake_post(url, headers=None, json=None, timeout=None, **_):
    """Timbre 3 REST (make-call): a beep for every line."""
    body = json or {}
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {}), body.get("speed", 1.0)))


class FakePrismaStream:
    """Stands in for an asyncio websockets.connect() to the Prisma realtime endpoint (/stt/v3/stream).

    A tiny fake VAD: a 1,024-byte frame louder than RMS 520 is speech (the fake tone, over light hiss), and 500 ms of quieter
    frames (or a commit) closes the segment and sends processing + transcript, like the real server.
    """

    SPEECH_RMS = 520

    def __init__(self, url: str, headers: dict):
        import asyncio

        self.rate = int(headers.get("x-sample-rate", 16000))
        self.silence_frames = max(1, round(int(headers.get("x-min-silence-ms", 500)) / 1000 * self.rate / 512))
        self.entry = {"url": url, "headers": {k: v for k, v in headers.items() if k != "x-api-key-id"},
                      "stream_seconds": 0.0}
        LOG.append(self.entry)
        self.queue: asyncio.Queue = asyncio.Queue()
        self.speech, self.quiet, self.segments, self.closed = 0, 0, 0, False
        self.queue.put_nowait({"type": "connected", "config": {"sample_rate": self.rate, "chunk_size": 512}})

    def _close_segment(self) -> None:
        if self.speech:
            self.segments += 1
            self.queue.put_nowait({"type": "processing"})
            self.queue.put_nowait({"type": "transcript", "text": DRY_RUN_TRANSCRIPT, "segment_index": self.segments,
                                   "audio_duration_ms": round(self.speech * 512 / self.rate * 1000), "latency": 300,
                                   "detected_language_code": "hi-IN", "is_final": True})
        self.speech = self.quiet = 0

    async def send(self, message) -> None:
        if isinstance(message, str):
            if json.loads(message).get("type") == "commit":
                self._close_segment()
            return
        self.entry["stream_seconds"] = round(self.entry["stream_seconds"] + len(message) / 2 / self.rate, 3)
        samples = struct.unpack(f"<{len(message) // 2}h", message)
        rms = math.sqrt(sum(s * s for s in samples) / max(1, len(samples)))
        if rms > self.SPEECH_RMS:
            self.speech, self.quiet = self.speech + 1, 0
        elif self.speech:
            self.quiet += 1
            if self.quiet >= self.silence_frames:
                self._close_segment()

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


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every Timbre request goes to the pretend service instead of Gnani
    try:
        import websockets
        websockets.connect = fake_prisma_connect  # Prisma realtime (asyncio WebSocket)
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
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters{extra}")


if __name__ == "__main__":
    main()
