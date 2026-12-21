"""Barge-in playground: hear and measure interruption handling in your browser.

The page plays a long answer spoken by Gnani Timbre v3.0. Talk over it (or press "Simulate an
interruption" if you have no microphone): Gnani Prisma v3.0 detects your voice, the server
cancels the speech, and the page drops every queued chunk of audio at once. The page shows
how long each step took, so you can see where the time goes.

This file is the whole harness: a tiny web server for the page and one WebSocket that carries
microphone audio up and speech audio down. Your API key stays here, never in the browser,
and is asked for once on the first real run.

    python playground.py --self-test --dry-run    # free check, no browser or microphone
    python playground.py                          # open http://localhost:8780
"""
from __future__ import annotations

import argparse
import asyncio
import json
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np

import gnani

HERE = Path(__file__).resolve().parent
IN_RATE, OUT_RATE = 16000, 24000
LONG_ANSWER = {
    "hi-IN": ("आपके सवाल का पूरा जवाब यह है। आपका ऑर्डर कल हमारे गोदाम से निकला था, और अभी वह बेंगलुरु के सॉर्टिंग सेंटर में है। "
              "वहाँ से उसे डिलीवरी पार्टनर को सौंपा जाएगा, जो आमतौर पर एक या दो दिन लेता है। अगर आप चाहें तो मैं आपको ट्रैकिंग लिंक भेज सकती हूँ, "
              "या डिलीवरी का समय बदल सकती हूँ, या फिर आपको किसी सहायक से जोड़ सकती हूँ। बीच में कभी भी बोलिए, मैं रुक जाऊँगी।"),
    "en-IN": ("Here is the full answer to your question. Your order left our warehouse yesterday and is now at the sorting centre in "
              "Bengaluru. From there it goes to the delivery partner, which usually takes one or two days. If you like, I can send you "
              "the tracking link, change the delivery slot, or connect you to a person. Talk over me at any time and I will stop."),
}
ACK = {"hi-IN": "ठीक है, मैं रुक गई। आपने कहा: {text}", "en-IN": "Okay, I've stopped. You said: {text}"}


class Call:
    """One browser connection: a Prisma session listening, a Timbre session speaking."""

    def __init__(self, client, args, send_json, send_audio):
        self.client, self.args = client, args
        self.send_json, self.send_audio = send_json, send_audio
        self.speaking: asyncio.Task | None = None
        self.stt = self.tts = None
        self.t0 = time.monotonic()
        self.sim_speech_at = None
        self.playing_until = 0.0          # when the audio already sent will finish playing in the page

    def now(self) -> float:
        return round(time.monotonic() - self.t0, 3)

    async def speak(self, text: str, label: str) -> None:
        started = self.now()
        first = None
        await self.send_json({"type": "speaking", "label": label, "text": text, "romanised": gnani.romanise(text), "at": started})
        try:
            async for pcm in self.tts.speak(text):
                if first is None:
                    first = self.now()
                    await self.send_json({"type": "first_audio", "ms": int((first - started) * 1000)})
                self.playing_until = max(self.playing_until, self.now()) + len(pcm) / 2 / OUT_RATE
                await self.send_audio(pcm)
            await self.send_json({"type": "done_speaking", "at": self.now()})
        except asyncio.CancelledError:
            try:
                await self.send_json({"type": "cut", "at": self.now()})
            except Exception:
                pass                                            # the page has gone; nothing to tell it
            raise
        except gnani.GnaniError as exc:
            await self.report(str(exc))
        except Exception as exc:                                # page closed mid-answer, or the service dropped
            if not is_disconnect(exc):
                await self.report(f"Error: speech stopped ({exc.__class__.__name__}: {exc})")

    async def report(self, message: str) -> None:
        """One plain line in the terminal and on the page, instead of a stack trace."""
        print(f"  {message}")
        try:
            await self.send_json({"type": "error", "message": message})
        except Exception:
            pass

    def say(self, text: str, label: str) -> None:
        self.cancel()
        self.speaking = asyncio.create_task(self.speak(text, label))

    def cancel(self) -> bool:
        """Stop speaking. True if anything was still being sent or still playing in the page."""
        busy = bool(self.speaking and not self.speaking.done())
        if busy:
            self.speaking.cancel()
        playing = self.now() < self.playing_until
        self.playing_until = self.now()
        return busy or playing

    async def on_event(self, event: dict) -> None:
        kind = event.get("type")
        if kind == "speech_start":
            detected = self.now()
            was_speaking = self.cancel()
            msg = {"type": "barge_in" if was_speaking else "speech_start", "at": detected}
            if self.sim_speech_at is not None:                 # we know when the simulated voice really began
                msg["detect_ms"] = max(0, int((detected - self.sim_speech_at) * 1000))
            await self.send_json(msg)
        elif kind == "transcript" and event.get("text", "").strip():
            text = event["text"].strip()
            if self.cancel():                                   # still talking: make sure the page drops its queue too
                await self.send_json({"type": "barge_in", "at": self.now()})
            await self.send_json({"type": "transcript", "text": text, "romanised": gnani.romanise(text), "at": self.now()})
            self.say(ACK[self.args.language].format(text=text), "reply")
        elif kind == "error":
            await self.report(f"Prisma: {event.get('message')}")

    async def simulate(self) -> None:
        """Stream the sample caller as if it were the microphone, 2.5 s into the long answer."""
        caller, _ = gnani.load_audio(HERE / "samples" / "caller.wav", IN_RATE)
        regions = gnani.speech_regions(caller, IN_RATE, min_silence_s=1.0)    # the whole first sentence, commas included
        start, end = regions[0] if regions else (0.0, 3.0)
        clip = caller[int(max(0, start - 0.3) * IN_RATE): int((end + 0.2) * IN_RATE)]
        await asyncio.sleep(2.5)
        self.sim_speech_at = self.now() + 0.3
        await self.stt.stream_pcm(clip, realtime=True, tail_silence_s=1.5, close_when_done=False)

    async def simulate_safely(self) -> None:
        try:
            await self.simulate()
        except gnani.GnaniError as exc:
            await self.report(str(exc))
        except Exception as exc:
            if not is_disconnect(exc):
                await self.report(f"Error: the simulated interruption stopped ({exc.__class__.__name__}: {exc})")


def is_disconnect(exc: BaseException) -> bool:
    """True for 'the browser tab was closed or reloaded', which is normal and needs no message."""
    return exc.__class__.__name__.startswith("ConnectionClosed") or isinstance(exc, (ConnectionError, BrokenPipeError))


async def handle(ws, client, args):
    """One browser tab. Problems become one plain line in the terminal and on the page, never a stack trace."""
    try:
        await serve_tab(ws, client, args)
    except Exception as exc:
        if is_disconnect(exc):
            return
        message = str(exc) if isinstance(exc, gnani.GnaniError) else f"Error: {exc.__class__.__name__}: {exc}"
        print(f"  {message}")
        try:
            await ws.send(json.dumps({"type": "error", "message": message}, ensure_ascii=False))
        except Exception:
            pass


async def serve_tab(ws, client, args):
    async def send_json(obj):
        await ws.send(json.dumps(obj, ensure_ascii=False))

    async def send_audio(pcm: bytes):
        await ws.send(pcm)

    call = Call(client, args, send_json, send_audio)
    ref = gnani.ref_text_for(HERE / "samples" / "caller.wav")
    mock = ref.splitlines()[0] if ref else None
    async with gnani.TimbreRealtime(client, voice=args.voice, language=args.language, sample_rate=OUT_RATE) as tts, \
            gnani.PrismaRealtime(client, sample_rate=IN_RATE, language=args.language, vad="web-mic",
                                 mock_text=mock, idle_timeout_s=300) as stt:
        call.tts, call.stt = tts, stt
        events = asyncio.create_task(pump(stt, call))
        await send_json({"type": "ready", "sample_rate": OUT_RATE})
        try:
            async for msg in ws:
                if isinstance(msg, (bytes, bytearray)):
                    await stt.send_frames(bytes(msg))          # microphone audio from the page
                    continue
                try:
                    cmd = json.loads(msg).get("cmd")
                except (ValueError, AttributeError):
                    continue
                if cmd == "play_long":
                    call.say(LONG_ANSWER[args.language], "long answer")
                elif cmd == "simulate":
                    call.say(LONG_ANSWER[args.language], "long answer")
                    asyncio.create_task(call.simulate_safely())
                elif cmd == "stop":
                    call.cancel()
        finally:
            call.cancel()
            events.cancel()


async def pump(stt, call):
    try:
        async for event in stt.events():
            await call.on_event(event)
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        if not is_disconnect(exc):
            await call.report(f"Error: listening stopped ({exc.__class__.__name__}: {exc})")


async def self_test(client, args) -> None:
    """The browser's side, played by code: queue audio like the page does and stop it on barge-in."""
    log = []
    queued = {"until": 0.0}
    t0 = time.monotonic()

    async def send_json(obj):
        now = time.monotonic() - t0
        if obj["type"] == "barge_in":
            dropped = max(0.0, queued["until"] - now)
            queued["until"] = now
            obj["dropped_s"] = round(dropped, 2)
        log.append(obj)
        print("  " + json.dumps({k: v for k, v in obj.items() if k != "romanised"}, ensure_ascii=False))

    async def send_audio(pcm: bytes):
        now = time.monotonic() - t0
        queued["until"] = max(queued["until"], now) + len(pcm) / 2 / OUT_RATE

    call = Call(client, args, send_json, send_audio)
    ref = gnani.ref_text_for(HERE / "samples" / "caller.wav")
    async with gnani.TimbreRealtime(client, voice=args.voice, language=args.language, sample_rate=OUT_RATE) as tts, \
            gnani.PrismaRealtime(client, sample_rate=IN_RATE, language=args.language, vad="web-mic",
                                 mock_text=ref.splitlines()[0] if ref else None) as stt:
        call.tts, call.stt = tts, stt
        events = asyncio.create_task(pump(stt, call))
        call.say(LONG_ANSWER[args.language], "long answer")
        await call.simulate()
        await asyncio.sleep(3.0)
        events.cancel()
        call.cancel()
    cut = next((e for e in log if e["type"] == "barge_in"), None)
    if cut:
        print(f"Barge-in worked: speech stopped {cut.get('detect_ms', '?')} ms after the caller started talking, "
              f"{cut['dropped_s']} s of queued answer was dropped.")
    else:
        print("No barge-in happened: the answer had already finished, or no speech was detected.")


def serve_page(port: int, ws_port: int):
    page = (HERE / "web" / "playground.html").read_text(encoding="utf-8").replace("__WS_PORT__", str(ws_port))

    class Page(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            body = page.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", port), Page)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Barge-in playground: Prisma v3.0 realtime + Timbre v3.0 realtime in the browser.")
    p.add_argument("--port", type=int, default=8780, help="port for the page; the WebSocket uses the next one (default 8780)")
    p.add_argument("--language", default="hi-IN", choices=list(LONG_ANSWER), help="language of the answer (default hi-IN)")
    p.add_argument("--voice", default="Shivani", choices=gnani.ALL_VOICES, help="Timbre voice (default Shivani)")
    p.add_argument("--self-test", action="store_true", help="run one simulated interruption without a browser, then stop")
    p.add_argument("--no-browser", action="store_true", help="don't open the page automatically")
    p.add_argument("--dry-run", action="store_true", help="silent audio and simulated speech detection; spend nothing")
    return p


async def run(args) -> None:
    client = gnani.Gnani(dry_run=args.dry_run, min_interval=0)      # asks for the key once, if needed
    if args.self_test:
        await self_test(client, args)
        gnani.print_usage(client.usage, args.dry_run)
        return
    import logging
    import websockets
    logging.getLogger("websockets").setLevel(logging.CRITICAL)        # handle() prints plain messages instead
    page = serve_page(args.port, args.port + 1)
    async with websockets.serve(lambda ws, *_: handle(ws, client, args), "127.0.0.1", args.port + 1, max_size=None):
        url = f"http://localhost:{args.port}/"
        print(f"Playground running at {url}. Press Ctrl+C to stop.")
        if not args.no_browser:
            webbrowser.open(url)
        try:
            await asyncio.Future()
        finally:
            page.shutdown()


def main() -> None:
    asyncio.run(run(build_parser().parse_args()))


if __name__ == "__main__":
    gnani.run_main(main)
