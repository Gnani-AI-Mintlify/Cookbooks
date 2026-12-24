"""Test call_refills.py for free, against a pretend Timbre and Prisma service. No credits, no network, no phone call.

    python dry_run.py call_refills.py simulate --out out/test
    python dry_run.py call_refills.py make-sample --out out/test_patients

Instead of a voice, the pretend Timbre sends back a quiet beep whose length grows with the text
(about 0.08 s per character, like a real voice). The pretend Prisma listens for loud and quiet
stretches like the real one, but it doesn't understand words: it answers with what the real Prisma
heard in the sample recordings, saved in sample_heard.json. For a recording that isn't in that
file, it answers with one fixed Hindi line, which the program can't use, so that call ends with
"needs_person". The calls run eight times faster than real ones.

Every request a real run would have sent to Gnani is saved to out/dry_run_requests.json, and the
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
HEARD: list[list[str]] = []  # what to answer on each connection, one list per practice call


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


class FakePrismaStream:
    """Stands in for an asyncio websockets.connect() to the Prisma realtime endpoint (/stt/v3/stream).

    A tiny fake VAD: a 1,024-byte frame louder than RMS 300 is speech, and a pause as long as x-min-silence-ms of quieter
    frames (or a commit) closes the segment and sends processing + transcript, like the real server.
    """

    SPEECH_RMS = 300

    def __init__(self, url: str, headers: dict):
        import asyncio

        self.rate = int(headers.get("x-sample-rate", 16000))
        self.silence_frames = max(1, round(int(headers.get("x-min-silence-ms", 500)) / 1000 * self.rate / 512))
        self.entry = {"url": url, "headers": {k: v for k, v in headers.items() if k != "x-api-key-id"},
                      "stream_seconds": 0.0}
        LOG.append(self.entry)
        self.queue: asyncio.Queue = asyncio.Queue()
        self.speech, self.quiet, self.segments, self.closed = 0, 0, 0, False
        self.lines = HEARD.pop(0) if HEARD else []
        self.queue.put_nowait({"type": "connected", "config": {"sample_rate": self.rate, "chunk_size": 512}})

    def _close_segment(self) -> None:
        if self.speech:
            self.segments += 1
            self.queue.put_nowait({"type": "processing"})
            text = self.lines.pop(0) if self.lines else DRY_RUN_TRANSCRIPT
            self.queue.put_nowait({"type": "transcript", "text": text, "segment_index": self.segments,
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


def fake_post(url, headers=None, json=None, timeout=None, **_):
    body = json or {}
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {}), body.get("speed", 1.0)))


def saved_transcripts(script: Path) -> list[list[str]]:
    """The lines of sample_heard.json, for the calls that will be made (all of them, or the ones after --only)."""
    if "simulate" not in sys.argv or "--patients" in sys.argv or "--audio" in sys.argv:
        return []
    heard = json.loads((script.parent / "sample_heard.json").read_text(encoding="utf-8"))
    return [list(lines) for name, lines in heard.items() if "--only" not in sys.argv or name in sys.argv]


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every request goes to the pretend service instead of Gnani
    HEARD.extend(saved_transcripts(script))
    try:
        import websockets
        websockets.connect = fake_prisma_connect  # Prisma realtime (WebSocket)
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
            json.dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        streamed = sum(r.get("stream_seconds", 0) for r in LOG)
        extra = f", {streamed:.1f} s of audio streamed to Prisma" if streamed else ""
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters{extra}")


if __name__ == "__main__":
    main()
