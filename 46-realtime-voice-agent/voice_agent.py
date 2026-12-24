"""A realtime voice agent that stops talking the moment the caller does.

Gnani Prisma v3.0 (realtime speech-to-text) listens, an LLM writes the reply as a stream
(Gnani Evon v3.5 by default, or any OpenAI-compatible model), and Gnani Timbre v3.0
(realtime text-to-speech) speaks it sentence by sentence, so the first words play while
the rest is still being written. When the caller starts speaking over the agent, playback
stops at once and the half-finished reply is dropped (barge-in).

Every turn's latency is measured: end of the caller's speech -> transcript -> first LLM
token -> first sentence -> first audio, and saved to latency.csv.

    python voice_agent.py --caller samples/caller.wav --dry-run     # simulated caller, free
    python voice_agent.py --caller samples/caller.wav               # simulated caller, real models
    python voice_agent.py --mic                                     # talk to it (use headphones)
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import re
import threading
import time
from pathlib import Path

import numpy as np

import gnani

HERE = Path(__file__).resolve().parent
IN_RATE, OUT_RATE = 16000, 24000
SENTENCE_END = re.compile(r"(.{12,}?[.!?।]+)(\s+|$)", re.S)   # speak in pieces of at least 12 characters


class Player:
    """Plays agent audio and can stop instantly. Without speakers, it plays 'virtually' in
    wall-clock time so barge-in still works, and records everything for conversation.wav."""

    def __init__(self, live: bool):
        self.lock = threading.Lock()
        self.buffer = bytearray()
        self.t0 = time.monotonic()
        self.virtual_until = 0.0
        self.agent_track = gnani.silence(0, OUT_RATE)
        self.stream = None
        if live:
            import sounddevice as sd
            self.stream = sd.RawOutputStream(samplerate=OUT_RATE, channels=1, dtype="int16", blocksize=1200,
                                             callback=self._callback)
            self.stream.start()

    def now(self) -> float:
        return time.monotonic() - self.t0

    def _callback(self, outdata, frames, _time, _status):
        n = frames * 2
        with self.lock:
            chunk = bytes(self.buffer[:n])
            del self.buffer[:n]
        outdata[:] = chunk + b"\x00" * (n - len(chunk))

    def play(self, pcm: bytes) -> None:
        start = max(self.now(), self.virtual_until)
        samples = np.frombuffer(pcm, dtype=np.int16)
        self.agent_track = gnani.mix_at(self.agent_track, samples, start, OUT_RATE)
        self.virtual_until = start + len(samples) / OUT_RATE
        if self.stream is not None:
            with self.lock:
                self.buffer.extend(pcm)

    @property
    def speaking(self) -> bool:
        if self.stream is not None:
            with self.lock:
                return len(self.buffer) > 0
        return self.now() < self.virtual_until

    def stop(self) -> None:
        cut = self.now()
        with self.lock:
            self.buffer.clear()
        if self.virtual_until > cut:                      # drop the audio that was never heard
            self.agent_track = self.agent_track[: int(cut * OUT_RATE)]
            self.virtual_until = cut

    def close(self) -> None:
        if self.stream is not None:
            while self.speaking:
                time.sleep(0.05)
            self.stream.stop()
            self.stream.close()


def mock_reply(messages: list[dict]) -> str:
    """Dry run stand-in for the LLM, so the conversation makes sense."""
    last = messages[-1]["content"]
    if "4421" in last:
        return "धन्यवाद। आपका ऑर्डर 4421 कल भेज दिया गया था। यह गुरुवार तक आपके पास पहुँच जाएगा, और आप ट्रैकिंग लिंक से इसे देख भी सकते हैं।"
    if "कब" in last:
        return "आपका ऑर्डर गुरुवार तक पहुँच जाएगा।"
    if "धन्यवाद" in last:
        return "आपका दिन शुभ हो। नमस्ते।"
    return "ज़रूर, मैं आपकी मदद करती हूँ। कृपया अपना ऑर्डर नंबर बताइए।"


class Agent:
    def __init__(self, args, client, llm, player):
        self.args, self.client, self.llm, self.player = args, client, llm, player
        prompt = Path(args.prompt).read_text(encoding="utf-8") if Path(args.prompt).is_file() else ""
        if not prompt:
            raise gnani.GnaniError(f"Error: agent prompt file not found or empty: {args.prompt}")
        self.history = [{"role": "system", "content": prompt}]
        self.turn_task: asyncio.Task | None = None
        self.turns: list[dict] = []
        self.barge_ins = 0

    async def speak_turn(self, user_text: str | None, heard_at: float, tts) -> None:
        """One agent turn: stream the LLM, cut it into sentences, speak each as soon as it's ready."""
        stats = {"turn": len(self.turns) + 1, "caller": user_text or "(greeting)", "heard_at_s": round(heard_at, 2)}
        self.turns.append(stats)
        if user_text:
            self.history.append({"role": "user", "content": user_text})
        messages = list(self.history)
        queue: asyncio.Queue = asyncio.Queue()
        loop = asyncio.get_running_loop()
        cancelled = threading.Event()

        def pump():                                       # the LLM client is synchronous; run it in a thread
            try:
                for piece in self.llm.stream(messages, max_tokens=160):
                    if cancelled.is_set():
                        break
                    loop.call_soon_threadsafe(queue.put_nowait, piece)
            except gnani.GnaniError as exc:
                loop.call_soon_threadsafe(queue.put_nowait, exc)
            loop.call_soon_threadsafe(queue.put_nowait, None)

        threading.Thread(target=pump, daemon=True).start()
        said, pending = "", ""
        try:
            while True:
                piece = await queue.get()
                if isinstance(piece, Exception):
                    raise piece
                if piece is None:
                    sentences, pending = ([pending.strip()] if pending.strip() else []), ""
                else:
                    stats.setdefault("llm_first_token_s", round(self.player.now() - heard_at, 3))
                    pending += piece
                    sentences = []
                    while m := SENTENCE_END.match(pending):
                        sentences.append(m.group(1).strip())
                        pending = pending[m.end():]
                for sentence in sentences:
                    stats.setdefault("first_sentence_s", round(self.player.now() - heard_at, 3))
                    heard = False
                    async for pcm in tts.speak(sentence):
                        if not heard:                     # in the history from its first sound, even if it is cut off
                            heard, said = True, said + sentence + " "
                        if "first_audio_s" not in stats:
                            stats["first_audio_s"] = round(self.player.now() - heard_at, 3)
                            print(f"  [latency] turn {stats['turn']}: first audio {stats['first_audio_s']:.2f} s after the caller stopped")
                        self.player.play(pcm)
                    print(f"  agent: {sentence}")
                if piece is None:
                    break
        except asyncio.CancelledError:
            cancelled.set()
            stats["interrupted"] = True
            raise
        finally:
            if said.strip():
                self.history.append({"role": "assistant", "content": said.strip() + (" [interrupted]" if stats.get("interrupted") else "")})

    def interrupt(self) -> None:
        """Stop talking, and mark the reply as interrupted in latency.csv and in the conversation history."""
        self.player.stop()
        if self.turn_task and not self.turn_task.done():
            self.turn_task.cancel()                       # still being written: the turn marks itself as it stops
        elif self.turns:                                  # already written, but its audio was still playing
            self.turns[-1]["interrupted"] = True
            last = self.history[-1]
            if last["role"] == "assistant" and not last["content"].endswith("[interrupted]"):
                last["content"] += " [interrupted]"

    async def on_event(self, event: dict, tts) -> None:
        kind = event.get("type")
        if kind == "speech_start" and (self.player.speaking or (self.turn_task and not self.turn_task.done())):
            self.barge_ins += 1
            print("  [barge-in] caller started speaking: agent stops")
            self.interrupt()
        elif kind == "transcript" and event.get("text", "").strip():
            text = event["text"].strip()
            print(f"  caller: {text}")
            if self.turn_task and not self.turn_task.done():
                self.interrupt()
            self.turn_task = asyncio.create_task(self.speak_turn(text, self.player.now(), tts))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Realtime voice agent with barge-in: Gnani Prisma v3.0 -> LLM -> Gnani Timbre v3.0.")
    p.add_argument("--caller", help="WAV of a caller to simulate a call (16 kHz mono works best)")
    p.add_argument("--mic", action="store_true", help="talk to the agent through your microphone and speakers")
    p.add_argument("--prompt", default=str(HERE / "samples" / "agent_prompt.txt"), help="system prompt file for the agent")
    p.add_argument("--language", default="hi-IN", choices=gnani.LANGUAGES, help="agent's speaking language (default hi-IN)")
    p.add_argument("--voice", default="Shivani", choices=gnani.ALL_VOICES, help="agent's Timbre voice (default Shivani)")
    p.add_argument("--greeting", default="नमस्ते, मैं मीरा हूँ, सुरक्षा स्टोर की AI असिस्टेंट। मैं आपकी क्या मदद कर सकती हूँ?",
                   help="first thing the agent says (keep the AI disclosure)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, the LLM and Timbre; spend nothing")
    return p


async def run(args) -> None:
    if not args.mic and not args.caller:
        raise gnani.GnaniError("Error: use --caller samples/caller.wav to simulate a call, or --mic to talk to it.")
    if args.mic:
        try:
            import sounddevice  # noqa: F401
        except Exception:
            raise gnani.GnaniError("Error: microphone input needs the sounddevice package. Run: pip install sounddevice") from None
    client = gnani.Gnani(dry_run=args.dry_run, min_interval=0)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_reply)
    player = Player(live=args.mic)
    agent = Agent(args, client, llm, player)
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "voice-agent"
    out_dir.mkdir(parents=True, exist_ok=True)

    caller = None
    if args.caller:
        caller, _ = gnani.load_audio(args.caller, IN_RATE)
    mock = gnani.ref_text_for(args.caller) if args.caller else None
    print(f"LLM: {llm.model} at {llm.base_url}")
    try:
        await hold_call(args, client, agent, player, caller, mock)
    finally:  # also when you end the call with Ctrl+C
        if agent.turns:  # a call that never connected must not replace the last one's files
            save_call(args, client, agent, player, caller, out_dir)


async def hold_call(args, client, agent: Agent, player: Player, caller, mock) -> None:
    async with gnani.TimbreRealtime(client, voice=args.voice, language=args.language, sample_rate=OUT_RATE) as tts, \
            gnani.PrismaRealtime(client, sample_rate=IN_RATE, language=args.language, vad="web-mic",
                                 mock_text=mock, idle_timeout_s=120) as stt:
        player.t0 = time.monotonic()
        greet = asyncio.create_task(agent_greet(agent, tts))
        if args.mic:
            sender = asyncio.create_task(stream_mic(stt))
            print("Talk to the agent. Press Ctrl+C to end the call.")
        else:
            sender = asyncio.create_task(stt.stream_pcm(caller, realtime=True, tail_silence_s=4.0))
        agent.turn_task = greet
        async for event in stt.events():
            await agent.on_event(event, tts)
        await sender
        if agent.turn_task and not agent.turn_task.done():
            try:
                await agent.turn_task
            except asyncio.CancelledError:
                pass
    player.close()


def save_call(args, client, agent: Agent, player: Player, caller, out_dir: Path) -> None:
    with open(out_dir / "latency.csv", "w", newline="", encoding="utf-8") as f:
        fields = ["turn", "caller", "heard_at_s", "llm_first_token_s", "first_sentence_s", "first_audio_s", "interrupted"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for t in agent.turns:
            w.writerow({k: t.get(k, "") for k in fields})
    if caller is not None:                               # a stereo recording of the call: caller left, agent right
        left = gnani.resample(caller, IN_RATE, OUT_RATE)
        n = max(len(left), len(player.agent_track))
        stereo = np.stack([np.pad(left, (0, n - len(left))), np.pad(player.agent_track, (0, n - len(player.agent_track)))], axis=1)
        gnani.write_wav(out_dir / "conversation.wav", stereo, OUT_RATE)
    firsts = sorted(t["first_audio_s"] for t in agent.turns if "first_audio_s" in t and t["caller"] != "(greeting)")
    if firsts and not args.dry_run:
        print(f"Latency to first audio: median {firsts[len(firsts) // 2]:.2f} s over {len(firsts)} turn(s)")
    print(f"Call ended: {len(agent.turns)} agent turn(s), {agent.barge_ins} barge-in(s). Files in {out_dir}")
    gnani.print_usage(client.usage, args.dry_run)


async def agent_greet(agent: Agent, tts) -> None:
    stats, heard = {"turn": 1, "caller": "(greeting)", "heard_at_s": 0.0}, False
    agent.turns.append(stats)
    try:
        async for pcm in tts.speak(agent.args.greeting):
            heard = True
            agent.player.play(pcm)
        print(f"  agent: {agent.args.greeting}")
    except asyncio.CancelledError:
        stats["interrupted"] = True
        raise
    finally:
        if heard:
            agent.history.append({"role": "assistant", "content": agent.args.greeting + (" [interrupted]" if stats.get("interrupted") else "")})


async def stream_mic(stt) -> None:
    import sounddevice as sd
    loop = asyncio.get_running_loop()
    queue: asyncio.Queue = asyncio.Queue()
    with sd.InputStream(samplerate=IN_RATE, channels=1, dtype="int16", blocksize=512,
                        callback=lambda d, *_: loop.call_soon_threadsafe(queue.put_nowait, d[:, 0].copy())):
        while True:
            await stt.send_frames((await queue.get()).tobytes())


def main() -> None:
    asyncio.run(run(build_parser().parse_args()))


if __name__ == "__main__":
    gnani.run_main(main)
