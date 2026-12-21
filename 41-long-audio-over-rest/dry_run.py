"""Test transcribe_in_pieces.py for free, against a pretend Timbre and Prisma service (REST and Batch).
No credits, no network.

    python dry_run.py transcribe_in_pieces.py transcribe --out out/test
    python dry_run.py transcribe_in_pieces.py compare --poll 0 --out out/test_compare
    python dry_run.py transcribe_in_pieces.py make-sample --out out/test_report.wav

transcribe and compare really cut the recording at its pauses, so you see how many pieces a
real run would send. The pretend Prisma then hears the same Hindi placeholder sentence in every
piece, and the pretend Batch job sends back a short three-speaker meeting about a "payment API",
so the word and name scores in compare come out very low. That is expected: it is enough to check
your recording, the cutting and the output files. Pass --poll 0 so the test doesn't wait between
Batch status checks.

For make-sample, the pretend Timbre service sends back a quiet beep whose length grows with
the text (about 0.08 s per character, like a real voice), instead of a voice.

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
DRY_RUN_TRANSCRIPT = "यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।"  # what the pretend Prisma REST hears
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


def fake_wav(text: str, cfg: dict) -> bytes:
    """A beep as long as the line would take to say, in the format the script asked for."""
    rate = cfg.get("sample_rate", 48000)
    n = int(rate * max(0.3, len(text) * SECONDS_PER_CHAR))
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


# Prisma Batch: a finished job with a fixed three-speaker transcript.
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


def fake_post(url, headers=None, json=None, timeout=None, data=None, files=None, **_):
    if "/stt/v3/batch/" in url:  # Prisma Batch
        return fake_batch("post", url, files)
    if "/stt/" in url:  # Prisma REST: the fixed sentence, so the rest of the script can run
        form = dict(data or {})
        LOG.append({"url": url, "form": form, "files": sorted((files or {}).keys())})
        return FakeResponse(b"", {"success": True, "transcript": DRY_RUN_TRANSCRIPT, "model": form.get("model")})
    body = json or {}  # Timbre 3 REST (make-sample)
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {})))


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every request goes to the pretend service instead of Gnani
    requests.get = fake_get  # Prisma Batch status and transcripts; other URLs pass through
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
