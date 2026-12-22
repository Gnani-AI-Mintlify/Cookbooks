"""Test advise_plan.py for free, against a pretend Gnani service on your own computer. No credits, no key.

    python dry_run.py advise_plan.py call --out out/test
    python dry_run.py advise_plan.py make-sample --out out/test_caller
    python dry_run.py talk_in_browser.py -t webrtc --port 8767

The real Pipecat pipeline runs, with the real speech detector and the real Gnani plugin. Only the
other end is pretended, by a small server inside this program:
  - Prisma "hears" the next line saved in sample_turns.json, whatever the recording says.
  - Evon notes down what is saved next to that line.
  - Timbre 3 sends back a quiet beep (0.03 s per character, shorter than a real voice, so the test is quick).
That is enough to check your plans, the prices, the spoken lines and the whole call. It can't tell you
how well Prisma hears your own recordings.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last line
printed says how many characters a real run would bill.
"""

from __future__ import annotations

import asyncio
import base64
import io
import json
import math
import os
import runpy
import struct
import sys
import threading
import wave
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
SECONDS_PER_CHAR = 0.03
LOG: list[dict] = []


def beep(text: str, rate: int) -> bytes:
    n = int(rate * max(0.3, len(text) * SECONDS_PER_CHAR))
    return b"".join(struct.pack("<h", int(800 * math.sin(i / 20))) for i in range(n))


class FakeResponse:
    status_code = 200
    text = ""

    def __init__(self, content: bytes):
        self.content = content


def fake_post(url, headers=None, json=None, timeout=None, **_):
    """Timbre 3 over plain requests, which make-sample uses."""
    LOG.append({"url": url, "body": json})
    rate, buf = json["audio_config"]["sample_rate"], io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(beep(json["text"], rate))
    return FakeResponse(buf.getvalue())


def pretend_gnani() -> str:
    """Start the pretend server in the background. Returns its address."""
    from aiohttp import WSMsgType, web

    turns = json.loads((HERE / "sample_turns.json").read_text(encoding="utf-8"))
    heard = {"n": 0}

    async def prisma(request):
        form = await request.post()
        turn = turns[min(heard["n"], len(turns) - 1)]
        heard["n"] += 1
        LOG.append({"url": "/stt/v3", "form": {k: v for k, v in form.items() if isinstance(v, str)}})
        return web.json_response({"success": True, "transcript": turn["heard"]})

    async def evon(request):
        body = await request.json()
        LOG.append({"url": "/v1/chat/completions", "llm_body": body})
        turn = turns[max(0, min(heard["n"], len(turns)) - 1)]
        call = {"index": 0, "id": f"call_{heard['n']}", "type": "function",
                "function": {"name": "caller_said", "arguments": json.dumps(turn["noted"], ensure_ascii=False)}}
        base = {"id": "dry", "object": "chat.completion.chunk", "created": 0, "model": body["model"]}
        chunks = [
            {**base, "choices": [{"index": 0, "delta": {"role": "assistant", "tool_calls": [call]}, "finish_reason": None}]},
            {**base, "choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls"}]},
            {**base, "choices": [], "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}},
        ]
        response = web.StreamResponse(headers={"Content-Type": "text/event-stream"})
        await response.prepare(request)
        for chunk in chunks:
            await response.write(f"data: {json.dumps(chunk)}\n\n".encode())
        await response.write(b"data: [DONE]\n\n")
        return response

    async def timbre(request):
        ws = web.WebSocketResponse()
        await ws.prepare(request)
        async for message in ws:
            if message.type != WSMsgType.TEXT:
                continue
            body = json.loads(message.data)
            LOG.append({"url": "/api/v1/tts", "body": body})
            audio = beep(body["text"], body["audio_config"]["sample_rate"])
            for i in range(0, len(audio), 9600):
                part = base64.b64encode(audio[i:i + 9600]).decode()
                await ws.send_json({"type": "audio", "data": {"audio": part}})
            # The real service ends each request with these two messages.
            await ws.send_json({"type": "complete", "data": {"is_final": True}})
            await ws.send_json({"type": "complete", "message": "Streaming completed"})
        return ws

    ready, address = threading.Event(), {}

    async def serve():
        app = web.Application()
        app.router.add_post("/stt/v3", prisma)
        app.router.add_post("/v1/chat/completions", evon)
        app.router.add_get("/api/v1/tts", timbre)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0)  # 0: any free port
        await site.start()
        address["port"] = runner.addresses[0][1]
        ready.set()
        await asyncio.Event().wait()

    threading.Thread(target=lambda: asyncio.run(serve()), daemon=True).start()
    if not ready.wait(15):
        raise SystemExit("Error: the pretend server did not start. Close other programs and try again.")
    return f"127.0.0.1:{address['port']}"


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    # Set here, before the script reads .env, so a real key is never used in a test.
    os.environ["GNANI_API_KEY"] = "vach_dry_run_key"
    os.environ["LLM_API_KEY"] = ""
    os.environ["LLM_MODEL"] = "evon-v3.5"
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post
    if sys.argv[2:3] not in (["make-sample"], ["pick"]):  # everything else makes a call
        from loguru import logger

        logger.remove()  # Pipecat's own log; --debug turns it back on
        import pipecat_gnani.stt
        import pipecat_gnani.tts

        host = pretend_gnani()
        os.environ["LLM_BASE_URL"] = f"http://{host}/v1"
        pipecat_gnani.stt.GNANI_STT_REST_URL = f"http://{host}/stt/v3"
        pipecat_gnani.tts.GNANI_TTS_WS_URL = f"ws://{host}/api/v1/tts"
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        out = Path("out")
        out.mkdir(exist_ok=True)
        (out / "dry_run_requests.json").write_text(json.dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8")
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters")


if __name__ == "__main__":
    main()
