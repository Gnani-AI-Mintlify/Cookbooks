"""Test hotel_agent.py for free, against a pretend Gnani service on this computer. No credits, no internet.

    python dry_run.py hotel_agent.py call --out out/test
    python dry_run.py hotel_agent.py make-sample --out out/test_caller

LiveKit Agents, the Gnani plugin and the hotel logic are the real ones. They talk to a small pretend
server here instead of Gnani:
- Prisma (hearing) waits for a caller turn to end, then returns the words saved in sample_evon_turns.json
- Evon (deciding) replays its replies and tool calls from the same file, which came from a real run
- Timbre (speaking) returns a quiet beep, about 0.08 s per character, instead of a voice
That is enough to check the turn-taking, the tools, the prices, the read-back and the bookings.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last line
printed says how many characters a real run would bill.
"""

from __future__ import annotations

import array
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
from aiohttp import WSMsgType, web

SECONDS_PER_CHAR = 0.08  # measured on live Timbre 3 audio (Hindi)
LOG: list[dict] = []
HEARD: list[tuple[str, str]] = []  # (words, language) of every caller turn, in order
EVON: list[dict] = []              # Evon's saved replies, in order


def fake_wav(text: str, cfg: dict) -> bytes:
    """A beep as long as the line would take to say, in the format the script asked for."""
    rate = cfg.get("sample_rate", 48000)
    n = int(rate * max(0.3, len(text) * SECONDS_PER_CHAR))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(array.array("h", (int(800 * math.sin(i / 20)) for i in range(n))).tobytes())
    data = bytearray(buf.getvalue())
    # The real API writes an "unknown length" header; copy that so the header fix gets tested too.
    data[4:8] = data[40:44] = struct.pack("<I", 0xFFFFFFFF)
    return bytes(data)


class FakeResponse:
    status_code = 200
    text = ""

    def __init__(self, content: bytes):
        self.content = content

    def json(self) -> dict:
        raise ValueError("not JSON")


def fake_post(url, headers=None, json=None, timeout=None, **_):
    body = json or {}
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {})))


async def fake_prisma(request: web.Request) -> web.WebSocketResponse:
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    await ws.send_json({"type": "connected"})
    LOG.append({"url": "/stt/v3/stream", "body": {"model": request.headers.get("model")}})
    talking, quiet = False, 0.0
    async for message in ws:
        if message.type != WSMsgType.BINARY:
            continue  # "commit" and settings: the pause below decides when a turn is over
        samples = array.array("h", message.data)
        if max(map(abs, samples), default=0) > 400:
            if not talking:
                await ws.send_json({"type": "speech_start"})
            talking, quiet = True, 0.0
        else:
            quiet += len(samples) / 16000
        if talking and quiet > 0.7 and HEARD:
            talking = False
            words, language = HEARD.pop(0)
            await ws.send_json({"type": "transcript", "is_final": True, "text": words,
                                "detected_language_code": language})
    return ws


async def fake_timbre(request: web.Request) -> web.WebSocketResponse:
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    body = await ws.receive_json()
    LOG.append({"url": "/api/v1/tts", "body": body})
    audio = base64.b64encode(fake_wav(body["text"], body["audio_config"])).decode()
    await ws.send_json({"type": "audio", "data": {"audio": audio}})
    await ws.send_json({"type": "complete"})
    await ws.close()
    return ws


async def fake_evon(request: web.Request) -> web.StreamResponse:
    LOG.append({"url": "/v1/chat/completions", "body": await request.json()})
    saved = EVON.pop(0) if EVON else {"text": "यह ड्राई रन का नमूना जवाब है।", "tools": []}
    delta: dict = {"role": "assistant", "content": saved["text"] or None}
    if saved["tools"]:
        delta["tool_calls"] = [{"index": i, "id": f"call_{len(LOG)}_{i}", "type": "function", "function": t}
                               for i, t in enumerate(saved["tools"])]
    base = {"id": f"dry-{len(LOG)}", "object": "chat.completion.chunk", "created": 0, "model": "evon-dry-run"}
    response = web.StreamResponse(headers={"Content-Type": "text/event-stream"})
    await response.prepare(request)
    for choice in ({"index": 0, "delta": delta, "finish_reason": None},
                   {"index": 0, "delta": {}, "finish_reason": "tool_calls" if saved["tools"] else "stop"}):
        await response.write(f"data: {json.dumps({**base, 'choices': [choice]})}\n\n".encode())
    await response.write(b"data: [DONE]\n\n")
    return response


def start_server() -> int:
    """Run the pretend service in the background. Returns its port."""
    ready, port = threading.Event(), []

    async def serve() -> None:
        app = web.Application()
        app.add_routes([web.get("/stt/v3/stream", fake_prisma), web.get("/api/v1/tts", fake_timbre),
                        web.post("/v1/chat/completions", fake_evon)])
        runner = web.AppRunner(app)
        await runner.setup()
        await web.TCPSite(runner, "127.0.0.1", 0).start()
        port.append(runner.addresses[0][1])
        ready.set()
        await asyncio.Event().wait()

    threading.Thread(target=lambda: asyncio.run(serve()), daemon=True).start()
    if not ready.wait(20):
        raise SystemExit("Error: the pretend service could not start. Close other programs and try again.")
    return port[0]


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    script = Path(sys.argv[1]).resolve()
    saved = json.loads((script.parent / "sample_evon_turns.json").read_text(encoding="utf-8"))
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv[:-1] else ""
    for call_id, call in saved.items():
        if only in ("", call_id):
            HEARD.extend((words, call["language"]) for words in call["heard"])
            EVON.extend(call["evon"])

    address = f"http://127.0.0.1:{start_server()}"
    os.environ.update(GNANI_API_KEY="vach_dry_run_key", TIMBRE_DRY_RUN="1", GNANI_BASE_URL=address,
                      LLM_BASE_URL=f"{address}/v1", LLM_MODEL="evon-dry-run", LLM_API_KEY="")
    requests.post = fake_post  # make-sample uses Timbre's plain web address, so that is replaced here
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        out = Path("out")
        out.mkdir(exist_ok=True)
        (out / "dry_run_requests.json").write_text(json.dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8")
        chars = sum(len(r["body"].get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} billable characters")


if __name__ == "__main__":
    main()
