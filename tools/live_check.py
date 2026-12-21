"""Check that the key in .env works for all three Gnani APIs, for a few paise.

Sends one short Timbre 3 line (about 20 characters), transcribes that clip with Prisma
(about 2 s of audio) and asks Evon for a one-word reply. Prints usage, never the key.

    .venv/bin/python tools/live_check.py
"""

from __future__ import annotations

import io
import logging
import os
import sys
import time
import wave
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent  # the workspace or repo this copy sits in
load_dotenv(ROOT / ".env")
logging.getLogger("httpx").setLevel(logging.WARNING)

TEXT = "नमस्ते, यह एक जाँच है।"


def post(url: str, **kwargs) -> requests.Response:
    for attempt in range(4):  # the shared key allows about 1 request at a time; wait out 429s
        response = requests.post(url, timeout=60, **kwargs)
        if response.status_code != 429 and response.status_code < 500:
            return response
        time.sleep(2 * (attempt + 1))
    return response


def main() -> int:
    key = os.getenv("GNANI_API_KEY", "").strip()
    if not key.startswith("vach_"):
        print("FAIL  GNANI_API_KEY missing or malformed in .env")
        return 1
    ok = True
    headers = {"X-API-Key-ID": key}

    r = post("https://api.vachana.ai/api/v1/tts/inference", headers={**headers, "Content-Type": "application/json"},
             json={"text": TEXT, "model": "timbre-v3.0", "voice": "Kalpana", "language": "hi-IN",
                   "audio_config": {"sample_rate": 16000, "encoding": "linear_pcm", "num_channels": 1,
                                    "sample_width": 2, "container": "wav"}})
    audio = r.content if r.status_code == 200 else b""
    seconds = len(audio[44:]) / 32000 if audio else 0
    ok &= seconds > 0.3
    print(f"{'ok  ' if seconds > 0.3 else 'FAIL'}  Timbre  {r.status_code}  {len(TEXT)} characters -> {seconds:.1f} s")

    if audio:
        r = post("https://api.vachana.ai/stt/v3", headers=headers,
                 files={"audio_file": ("check.wav", io.BytesIO(audio))},
                 data={"model": "prisma-v3.0", "language_code": "hi-IN", "format": "transcribe"})
        transcript = r.json().get("transcript", "") if r.status_code == 200 else r.text[:120]
        ok &= r.status_code == 200 and bool(transcript)
        print(f"{'ok  ' if r.status_code == 200 else 'FAIL'}  Prisma  {r.status_code}  {seconds:.1f} s -> {transcript}")

    from openai import OpenAI

    llm = OpenAI(base_url=os.getenv("LLM_BASE_URL") or "https://api.vachana.ai/v1",
                 api_key=os.getenv("LLM_API_KEY", "").strip() or key, max_retries=6)
    try:
        reply = llm.chat.completions.create(model=os.getenv("LLM_MODEL") or "evon-v3.5", reasoning_effort="none",
                                            messages=[{"role": "user", "content": "Reply with the single word OK."}])
        print(f"ok    Evon    {reply.choices[0].message.content.strip()[:20]!r}  {reply.usage.total_tokens} tokens")
    except Exception as err:  # noqa: BLE001 - report any Evon failure in one line
        ok = False
        print(f"FAIL  Evon    {type(err).__name__}: {str(err)[:120]}")
    print("ALL LIVE APIS OK" if ok else "SOME LIVE CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
