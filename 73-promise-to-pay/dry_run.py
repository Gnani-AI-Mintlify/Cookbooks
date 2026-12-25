"""Test extract_promises.py and its rules for free, against a pretend Timbre and Prisma Batch service.
No credits, no network.

    python dry_run.py extract_promises.py make-sample --out out/test_calls
    python dry_run.py extract_promises.py extract --no-llm --poll 0 --out out/test_run
    python dry_run.py check_rules.py

For make-sample, the pretend Timbre service sends back a quiet beep whose length grows with
the text (about 0.08 s per character, like a real voice), instead of a voice.

For extract, the pretend Prisma Batch service accepts each recording and says it is finished
straight away. For the sample calls it sends back what the real Prisma heard, saved in
sample_transcripts.json. For any other recording it sends back one fixed sentence.

Evon (the AI that points at the customer's words) is not pretended. Add --no-llm, so the
answers saved in sample_evon_turns.json are replayed instead.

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


# Prisma Batch: what the real Prisma heard in each sample recording, and one sentence for any other file.
SAVED = Path(__file__).resolve().parent / "sample_transcripts.json"
OTHER = [{"start_time": 0.0, "end_time": 3.0, "speaker_id": 0, "text": "यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।"}]
JOBS: list[str] = []  # the file name of each pretend job, in order


def fake_batch(method: str, url: str, files=None) -> FakeResponse:
    name = next((f[1][0] for f in files or [] if f[0] == "files"), None)
    LOG.append({"url": url, "method": method, "file": name})
    if method == "post" and not url.endswith("/start"):
        JOBS.append(name)
        return FakeResponse(b"", {"job_id": f"dry-run-{len(JOBS) - 1}", "status": "CREATED"})
    job = url.split("/jobs/")[1].split("/")[0]
    if url.endswith("/files"):
        return FakeResponse(b"", {"job_id": job, "data": [
            {"file_id": "f1", "status": "COMPLETED", "transcript_url": f"https://dry-run.invalid/{job}"}]})
    return FakeResponse(b"", {"job_id": job, "status": "COMPLETED"})


def fake_get(url, *args, **kwargs):
    if "/stt/v3/batch/" in url:
        return fake_batch("get", url)
    if url.startswith("https://dry-run.invalid/"):  # the pre-signed transcript link
        saved = json.loads(SAVED.read_text(encoding="utf-8")) if SAVED.exists() else {}
        return FakeResponse(b"", {"segments": saved.get(JOBS[int(url.rsplit("-", 1)[1])], OTHER)})
    return REAL_GET(url, *args, **kwargs)


REAL_GET = requests.get


def fake_post(url, headers=None, json=None, timeout=None, files=None, **_):
    if "/stt/v3/batch/" in url:  # Prisma Batch
        return fake_batch("post", url, files)
    body = json or {}  # Timbre 3 REST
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
            json.dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters")


if __name__ == "__main__":
    main()
