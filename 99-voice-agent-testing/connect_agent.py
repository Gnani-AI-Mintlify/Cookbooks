"""A starting point for connecting your own agent. It answers every call with a tone. README: "Connect your own agent".

    python3 connect_agent.py
Then, in a second window:
    python3 test_voice_agent.py run --agent ws://127.0.0.1:8100 --only normal --out out/mine
"""

import asyncio
import json
import math
import struct

from websockets.asyncio.server import serve


def my_voice() -> bytes:
    # Put your agent's voice here: 16-bit mono sound, 16000 samples a second
    return b"".join(struct.pack("<h", int(4000 * math.sin(i / 6))) for i in range(16000))


async def call(ws) -> None:
    print("Call:", json.loads(await ws.recv()), flush=True)
    await ws.send(my_voice())  # the greeting
    talked, quiet = False, 0
    async for message in ws:
        if isinstance(message, str):  # the caller has hung up
            break
        # Put your agent's ears here: each message is 20 ms of the caller, 640 bytes
        loud = max(map(abs, struct.unpack("<320h", message))) > 2000
        talked, quiet = talked or loud, 0 if loud else quiet + 1
        if talked and quiet == 35:  # 0.7 s of quiet: the caller has finished
            talked = False
            await ws.send(my_voice())  # the answer
            await ws.send(json.dumps({"type": "saved", "record": {"time": "11:00"}}))


async def main() -> None:
    print("Waiting for calls on ws://127.0.0.1:8100. Press Ctrl + C to stop.", flush=True)
    async with serve(call, "127.0.0.1", 8100, origins=[None]):
        await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
