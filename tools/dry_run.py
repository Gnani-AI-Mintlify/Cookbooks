"""Run any cookbook script against a fake Timbre, voice cloning and Prisma API. No credits, no network.

The fake API returns a quiet tone whose length scales with the text (about 0.08 s
per character, like a real voice), which is enough to test parsing, tag checks,
stitching, timing and file output. Real timings still differ a little, so take
sample output for a README from a live run.

    python tools/dry_run.py 03-quiz-host/make_quiz_host.py --questions 03-quiz-host/questions.json

Every request the script would have sent is written to out/dry_run_requests.json.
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

    def iter_lines(self, decode_unicode: bool = False):  # Timbre SSE
        yield from self.content.decode().splitlines()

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


# Prisma Batch: a finished job whose transcript has three speakers, so diarization code can run.
BATCH_JOB = "dry-run-job"
BATCH_SEGMENTS = [
    (0.0, 4.2, 0, "Good morning. Rohit, payment API का status बताओ।"),
    (4.6, 9.1, 1, "PR raise हो गया है। Farhan, आज review कर दोगे?"),
    (9.5, 12.8, 2, "हाँ, lunch के बाद review कर लूँगा।"),
]


def fake_batch(method: str, url: str, files=None) -> FakeResponse:
    LOG.append({"url": url, "method": method, "files": [f[0] for f in files or []]})
    if method == "post":
        if url.endswith("/start"):
            return FakeResponse(b"", {"job_id": BATCH_JOB, "status": "STARTING"})
        return FakeResponse(b"", {"job_id": BATCH_JOB, "status": "CREATED", "total_files_accepted": 1})
    if url.endswith("/files") or "/files?" in url:
        return FakeResponse(b"", {"job_id": BATCH_JOB, "pagination": {"has_more": False, "next_cursor": None, "total_count": 1},
                                  "data": [{"file_id": "f1", "status": "COMPLETED", "duration_seconds": "12.80",
                                            "transcript_url": "https://dry-run.invalid/transcript.json"}]})
    return FakeResponse(b"", {"job_id": BATCH_JOB, "status": "COMPLETED"})


def fake_get(url, *args, **kwargs):
    if "/stt/v3/batch/" in url:
        return fake_batch("get", url)
    if url.startswith("https://dry-run.invalid/"):  # the pre-signed transcript link
        segments = [{"segment_id": i, "start_time": s, "end_time": e, "speaker_id": spk, "text": text}
                    for i, (s, e, spk, text) in enumerate(BATCH_SEGMENTS)]
        return FakeResponse(b"", {"job_id": BATCH_JOB, "duration_seconds": 12.8, "segments": segments,
                                  "full_transcript": " ".join(s[3] for s in BATCH_SEGMENTS)})
    return REAL_GET(url, *args, **kwargs)


REAL_GET = requests.get


def fake_post(url, headers=None, json=None, timeout=None, stream=False, data=None, files=None, **_):
    if "/stt/v3/batch/" in url:
        return fake_batch("post", url, files)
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
    if url.endswith("/tts/sse"):  # Timbre Server-Sent Events: start, audio chunks, complete
        events = ["event: start", 'data: {"status": "streaming_started"}', ""]
        for i, audio in enumerate(fake_chunks(body)):
            events += ["event: chunk", f'data: {{"chunk_index": {i + 1}, "audio": "{audio}", "is_final": false}}', ""]
        events += ["event: complete", 'data: {"audio": "", "is_final": true}', ""]
        return FakeResponse("\n".join(events).encode())
    return FakeResponse(fake_audio(body))


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"  # allow placeholder voice names
    requests.post = fake_post
    requests.get = fake_get  # Prisma Batch status and transcripts; other URLs pass through
    try:  # Timbre realtime (WebSocket), for the streaming cookbooks
        import websockets.sync.client
        websockets.sync.client.connect = FakeTimbreSocket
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
