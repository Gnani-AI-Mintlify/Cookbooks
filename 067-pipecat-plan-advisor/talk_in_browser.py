"""Talk to the plan advisor with your own microphone, on a page Pipecat serves.

    python -m pip install "pipecat-ai[runner,webrtc]~=1.19.0"
    python talk_in_browser.py -t webrtc --port 8767

Then open http://localhost:8767. The same file is the starting point for a phone line (see the README).
"""

from __future__ import annotations

import os
import sys

from advise_plan import HERE, TimbreClient, build_call, llm_api_key, load_shop, run, shown


async def bot(runner_args) -> None:
    """Pipecat's runner calls this once for every caller, so each one gets a fresh Advisor."""
    import aiohttp
    from pipecat.frames.frames import TTSSpeakFrame
    from pipecat.runner.utils import create_transport
    from pipecat.workers.runner import WorkerRunner

    shop = load_shop(HERE / "plans.json")
    transport = await create_transport(runner_args)

    def on_turn(heard: str, noted: dict, line: str, advisor) -> None:
        print(f"  caller  {heard}\n  bot     {shown(line)}", flush=True)

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
        worker, _ = build_call(transport, shop, session, on_turn)

        @transport.event_handler("on_client_connected")
        async def greet(_, client):
            await worker.queue_frame(TTSSpeakFrame(shop["greeting"]))

        @transport.event_handler("on_client_disconnected")
        async def hung_up(_, client):
            await worker.cancel()

        @worker.event_handler("on_pipeline_error")
        async def failed(_, frame):
            print(f"  Problem: {frame.error}", file=sys.stderr, flush=True)

        runner = WorkerRunner(handle_sigint=False)
        await runner.add_workers(worker)
        await runner.run()


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Hindi in any Windows terminal
        stream.reconfigure(encoding="utf-8")
    load_shop(HERE / "plans.json")  # a mistake in the plans stops here, not in the middle of a call
    TimbreClient()
    missing = [name for name in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(name, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file (see .env.example).")
    llm_api_key()
    try:
        from pipecat.runner.run import main as serve
        import aiortc  # noqa: F401
    except ImportError:
        raise ValueError('The browser page needs one more add-on. Run: '
                         'python -m pip install "pipecat-ai[runner,webrtc]~=1.19.0"') from None
    serve()


if __name__ == "__main__":
    run(main)
