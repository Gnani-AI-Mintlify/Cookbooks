"""Test write_incident_report.py for free, against a pretend Timbre and Prisma service. No credits, no network.

    python dry_run.py write_incident_report.py make-sample --out out/test_recordings
    python dry_run.py write_incident_report.py report --no-llm --out out/test
    python dry_run.py check_rules.py

Instead of a voice, the pretend Timbre sends back a quiet beep whose length grows with the text
(about 0.08 s per character, like a real voice). The pretend Prisma doesn't listen. For the sample
recordings it answers with the words the real Prisma wrote on a real run, saved in sample_answers.json.
For any other recording it answers with one fixed Hindi sentence.

Evon (the AI that sorts the sentences) is not pretended. Add --no-llm to report, so its saved answers are
replayed instead. Everything after that is the real program: the severity rules, the checks and the reports.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last line printed
says how many characters and how many seconds of audio a real run would bill.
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
DRY_RUN_TRANSCRIPT = "यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।"  # what fake Prisma returns for a recording it has no saved words for
SAVED = Path(__file__).resolve().parent / "sample_answers.json"  # also holds what the real Prisma heard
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


def fake_post(url, headers=None, json=None, timeout=None, stream=False, data=None, files=None, **_):
    if "/stt/" in url:  # Prisma speech-to-text: a fixed transcript, so the rest of the script can run
        form = dict(data or {})
        name, audio = files["audio_file"][:2]
        with wave.open(audio) as w:
            seconds = w.getnframes() / w.getframerate()
        LOG.append({"url": url, "form": form, "file": name, "audio_seconds": round(seconds, 2)})
        saved = __import__("json").loads(SAVED.read_text(encoding="utf-8")) if SAVED.exists() else {}
        heard = saved.get(Path(name).stem, {}).get("heard", {}).get(form.get("model"), DRY_RUN_TRANSCRIPT)
        language = str(form.get("language_code", "hi-IN")).split(",")[0]
        return FakeResponse(b"", {"success": True, "transcript": heard,
                                  "model": form.get("model", "prisma-v2.5"),
                                  "detected_language_code": language if language != "indic-auto" else "hi-IN"})
    body = json or {}  # Timbre text-to-speech: a beep instead of a voice
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_audio(body))


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    if "report" in sys.argv[2:3] and "--no-llm" not in sys.argv and not {"-h", "--help"} & set(sys.argv):
        raise SystemExit("Error: Add --no-llm to a free test. Evon is not pretended, so without it the real Evon would be asked.")
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every request goes to the pretend service instead of Gnani
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        out = Path("out")
        out.mkdir(exist_ok=True)
        (out / "dry_run_requests.json").write_text(
            __import__("json").dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        seconds = sum(r.get("audio_seconds", 0) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters, {seconds:.1f} s of audio for Prisma. Nothing was charged.")


if __name__ == "__main__":
    main()
