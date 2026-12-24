"""Test spot_churn_risk.py for free, against a pretend Timbre and Prisma Batch service. No credits, no network.

    python dry_run.py spot_churn_risk.py spot --no-llm --poll 0 --out out/test
    python dry_run.py spot_churn_risk.py make-sample --out out/test_calls

For spot, the pretend Prisma Batch service checks each recording can be read, says the job is
finished straight away, and "hears" the words saved in sample_transcripts.json, one line for each
piece of speech in the recording. So the free test runs the real rules: splitting the two sides,
putting the lines back in order, and checking every quote. A recording that isn't one of the five
sample calls is heard as a fixed Hindi sentence ("this is a sample dry-run transcript").

For make-sample, the pretend Timbre service sends back a quiet beep whose length grows with the
text (about 0.08 s per character, like a real voice), instead of a voice.

Evon (the AI that picks the level and the quote) is not pretended. Add --no-llm, so the answers
saved in sample_evon_answers.json are replayed instead.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last
line printed says how many characters and seconds a real run would bill.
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
from array import array
from pathlib import Path

import requests

SECONDS_PER_CHAR = 0.08  # measured on live Timbre 3 audio (Hindi)
PLACEHOLDER = "यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।"
SAVED = json.loads((Path(__file__).resolve().parent / "sample_transcripts.json").read_text(encoding="utf-8"))
LOG: list[dict] = []
JOBS: dict[str, dict] = {}  # job id -> {file name: segments}
SECONDS = [0.0]


class FakeResponse:
    status_code = 200

    def __init__(self, content: bytes = b"", payload: dict | None = None):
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


def speech_starts(samples: array, rate: int) -> list[float]:
    """Where each piece of speech starts, in seconds: pieces are at least 0.9 s of pure silence apart."""
    starts, last = [], None
    for i, s in enumerate(samples):
        if s:
            if last is None or i - last > 0.9 * rate:
                starts.append(i / rate)
            last = i
    return starts


def fake_transcript(name: str, data: bytes) -> list[dict]:
    """The saved words of this call, at the times of the recording that was sent."""
    with wave.open(io.BytesIO(data)) as w:
        rate, samples = w.getframerate(), array("h", w.readframes(w.getnframes()))
    SECONDS[0] += len(samples) / rate
    call_id, _, role = name.removesuffix(".wav").partition(".")[2].partition(".")  # 0001.call_01.customer.wav
    if call_id not in SAVED:
        lines = [(0.0, 1, PLACEHOLDER)]
    elif role:  # one side of a stereo call
        words = [t["text"] for t in SAVED[call_id]["turns"] if t["speaker"] == role]
        lines = [(start, 1, text) for start, text in zip(speech_starts(samples, rate), words)]
    else:  # a mono call: two voices
        lines = [(t["start"], 1 if t["speaker"] == "agent" else 2, t["text"]) for t in SAVED[call_id]["turns"]]
    return [{"segment_id": n, "start_time": start, "speaker_id": voice, "text": text}
            for n, (start, voice, text) in enumerate(lines)]


def fake_post(url, headers=None, json=None, timeout=None, files=None, **_):
    if "/stt/v3/batch/" in url:
        if url.endswith("/start"):
            LOG.append({"url": url})
            return FakeResponse(payload={"status": "STARTING"})
        config = __import__("json").loads(next(part[1] for name, part in files if name == "config"))
        audio = [part for name, part in files if name == "files"]
        LOG.append({"url": url, "config": config, "files": [part[0] for part in audio]})
        job_id = f"dry-run-{len(JOBS) + 1}"
        JOBS[job_id] = {name: fake_transcript(name, data) for name, data in audio}
        return FakeResponse(payload={"job_id": job_id, "status": "CREATED"})
    body = json or {}  # Timbre 3 text-to-speech: a beep instead of a voice
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {})))


def fake_get(url, headers=None, params=None, timeout=None, **_):
    LOG.append({"url": url})
    if url.startswith("https://dry-run.invalid/"):  # the pre-signed transcript link
        job_id, name = url.removeprefix("https://dry-run.invalid/").split("/")
        return FakeResponse(payload={"segments": JOBS[job_id][name]})
    if url.endswith("/files"):
        job_id = url.split("/")[-2]
        return FakeResponse(payload={"data": [{"original_path": name, "status": "COMPLETED",
                                               "transcript_url": f"https://dry-run.invalid/{job_id}/{name}"}
                                              for name in JOBS[job_id]]})
    return FakeResponse(payload={"status": "COMPLETED"})


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post, requests.get = fake_post, fake_get  # every request goes to the pretend service instead of Gnani
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        out = Path("out")
        out.mkdir(exist_ok=True)
        (out / "dry_run_requests.json").write_text(json.dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8")
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters, {SECONDS[0]:.1f} s of audio for Prisma")


if __name__ == "__main__":
    main()
