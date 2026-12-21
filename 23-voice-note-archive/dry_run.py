"""Test voice_note_archive.py (and make_sample_export.py) for free, against a pretend Gnani service. No credits, no network.

    python dry_run.py voice_note_archive.py index --no-llm --poll 0 --db out/test_archive.db
    python dry_run.py voice_note_archive.py search payment --db out/test_archive.db
    python dry_run.py make_sample_export.py --out out/test_export

The pretend speech-to-text service (Prisma) does not listen to the audio. Every short note
gets back the same fixed Hindi sentence, and every long note (Prisma Batch) gets back a fixed
three-speaker transcript. The pretend text-to-speech service (Timbre 3) sends back a few
placeholder bytes instead of a voice. That is enough to check the files, the chat text, the
database and the search.

Evon (the AI writing model) is not pretended, so pass --no-llm to index during a dry run.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the
last line printed says how many requests and Timbre characters a real run would make.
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
    return b"OggS-fake-audio"  # other formats (the Ogg Opus sample notes): opaque bytes are enough


# Prisma Batch: a finished job whose transcript has three speakers.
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
    body = json or {}  # Timbre 3 text-to-speech (make_sample_export.py)
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_audio(body))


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
