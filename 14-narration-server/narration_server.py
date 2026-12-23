"""Read text aloud while it is still arriving: stream Timbre audio sentence by sentence, and measure time to first audio for REST, SSE and WebSocket.

Usage:
    python3 narration_server.py bench --text passage_hi.txt --out out/bench
    python3 narration_server.py serve --text passage_hi.txt --port 8014
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import queue
import re
import threading
import time
import wave
from contextlib import ExitStack
from pathlib import Path

import requests
from websockets.exceptions import WebSocketException
from websockets.sync import client as ws_client


# --- gnani-key:start ---
def load_key() -> None:
    """Read .env from this folder, or the main folder. An empty GNANI_API_KEY there doesn't hide the key in the
    main folder's .env. A key already set in the terminal is used first, and a note says so if .env has another."""
    import sys

    from dotenv import dotenv_values, load_dotenv

    terminal = os.getenv("GNANI_API_KEY", "").strip()
    files = [folder / ".env" for folder in Path(__file__).resolve().parents if (folder / ".env").is_file()]
    if files:
        load_dotenv(files[0])  # the nearest .env gives every setting; only the key can come from one further up
    saved = next((key for f in files if (key := (dotenv_values(f).get("GNANI_API_KEY") or "").strip())), "")
    if saved and not terminal:
        os.environ["GNANI_API_KEY"] = saved
    elif saved and saved != terminal and not os.getenv("TIMBRE_DRY_RUN"):
        print("Note: using the GNANI_API_KEY set in this terminal, not the one in .env. To use .env instead, run "
              "Remove-Item Env:GNANI_API_KEY (Windows) or unset GNANI_API_KEY (Mac), then try again.", file=sys.stderr)
# --- gnani-key:end ---


load_key()

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent

# --- timbre-client:start ---
MODEL = "timbre-v3.0"  # Timbre 3 model ID, kept in sync from tools/tags.json
API_URL = "https://api.vachana.ai/api/v1/tts/inference"
SPEEDS = (0.8, 1.0, 1.2)  # the only speeds Timbre 3 supports; anything between is rounded to one of these
TRIES = 4  # one request plus up to 3 retries when the API sends empty audio or a temporary error
VOICES = ("Avinash", "Shivani", "Lakshmi", "Kalpana", "Shubham", "Prakash", "Devansh", "Yashraj", "Chetana", "Vasudha", "Harshad", "Riyaa", "Tarika")  # kept in sync from tools/tags.json


class TimbreError(RuntimeError):
    """The Timbre API returned an error."""


def AudioConfig(sample_rate: int = 48000, encoding: str = "linear_pcm", container: str = "wav") -> dict:
    """Output format for a request. Defaults to 16-bit mono WAV."""
    return {"sample_rate": sample_rate, "encoding": encoding, "num_channels": 1,
            "sample_width": 2, "container": container}


def fix_wav_header(data: bytes) -> bytes:
    """Write the real length into a WAV header.

    The API streams WAVs whose header says the length is unknown (0xFFFFFFFF), so
    players and Python's wave module report about 25 hours. The audio is complete;
    only the header is wrong. Rewriting it makes every clip report its true length.
    """
    import struct

    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return data  # not a WAV (OGG and so on): leave it alone
    fmt, pcm, pos = None, None, 12
    while pos + 8 <= len(data):
        chunk_id, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        body = pos + 8
        if chunk_id == b"fmt ":
            fmt = data[body:body + size]
        elif chunk_id == b"data":
            end = body + size
            if size in (0, 0xFFFFFFFF) or end > len(data):  # unknown length: the data runs to the end
                end = len(data)
            pcm = data[body:end]
            break
        pos = body + size + (size & 1)
    if fmt is None or pcm is None or len(fmt) < 16:
        return data
    block_align = struct.unpack("<H", fmt[12:14])[0] or 1
    pcm = pcm[:len(pcm) - len(pcm) % block_align]  # whole frames only
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(pcm)) + pcm
    return b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks


def run(main) -> None:
    """Run a script's main(). A failure prints one clear line instead of a traceback."""
    import sys

    try:
        main()
    except (TimbreError, ValueError, OSError, EOFError, KeyError) as err:
        if isinstance(err, KeyError):
            message = f"Missing field {err} in an input file. Check that file for a missing or misspelled name."
        elif isinstance(err, FileNotFoundError) and err.filename:
            message = f"File not found: {err.filename}"
        else:
            message = str(err)
        sys.exit(f"Error: {message}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")
    except Exception as err:  # errors from add-on libraries: one line instead of a traceback
        library = type(err).__module__.split(".")[0]
        if library == "openai":
            sys.exit(f"Error from the LLM (Evon or the model in LLM_BASE_URL): {err}. "
                     "Check GNANI_API_KEY, or LLM_API_KEY and LLM_BASE_URL in .env.")
        if library == "wave":
            sys.exit(f"Error: could not read a WAV file ({err}). Use a 16-bit PCM .wav file.")
        raise


def keep_sample(out, default, force: bool) -> None:
    """Refuse to replace a sample file or folder this cookbook ships with, unless --force is given."""
    out, default = Path(out), Path(default)
    if not force and out.exists() and out.resolve() == default.resolve():
        raise ValueError(f"{out.name} is the sample that comes with this cookbook, so it was not replaced. "
                         f"Pass --out with a new name (for example --out out/{out.name}), or add --force to replace it.")


class TimbreClient:
    """Minimal client for the Timbre 3 REST endpoint."""

    def __init__(self, api_key: str | None = None, timeout: int = 60):
        key = (api_key or os.getenv("GNANI_API_KEY", "")).strip().strip("\"'").strip()
        if not key:
            raise TimbreError("Set GNANI_API_KEY in your environment or in a .env file.")
        if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
            raise TimbreError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters. "
                              "Paste the key into .env exactly as shown at https://app.gnani.ai, with nothing around it.")
        self.api_key = key
        self.timeout = timeout

    def synthesize(self, text: str, *, voice: str, language: str, model: str = MODEL,
                   speed: float | None = None, audio_config: dict | None = None,
                   output_file: str | Path | None = None) -> bytes:
        import requests  # imported here so offline scripts (the Pi player) don't need it

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished paid run
            raise TimbreError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")

        if speed is not None and speed not in SPEEDS:
            raise TimbreError(f"Speed {speed} is not supported. Use {', '.join(map(str, SPEEDS))}.")

        config = audio_config or AudioConfig()
        body = {"text": text, "model": model, "voice": voice, "language": language, "audio_config": config}
        if speed is not None:
            body["speed"] = speed
        import sys
        import time

        is_wav = config.get("container", "wav") == "wav"
        for attempt in range(1, TRIES + 1):
            try:
                response = requests.post(
                    API_URL,
                    headers={"X-API-Key-ID": self.api_key, "Content-Type": "application/json"},
                    json=body,
                    timeout=self.timeout,
                )
            except requests.RequestException as err:
                raise TimbreError(f"Could not reach the Timbre API: {err}") from None
            if response.status_code != 200 and response.status_code != 429 and response.status_code < 500:
                try:
                    detail = response.json().get("message") or response.text
                except ValueError:
                    detail = response.text
                hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
                raise TimbreError(f"Timbre API returned {response.status_code}: {detail.strip()}{hint}")
            # The API sometimes answers 200 with an empty WAV (header only, no sound), or a
            # temporary 429/5xx. Both usually work on the next request, so ask again.
            if response.status_code != 200:
                problem = f"the API returned {response.status_code}"
            elif len(response.content) <= (44 if is_wav else 0):
                problem = "the API sent back empty audio"
            else:
                break
            if attempt == TRIES:
                raise TimbreError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries for: {text[:40]!r}. Try again in a minute.")
            wait = 2 * attempt
            print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Sending the same request again in {wait}s, "
                  f"so this line takes a little longer.", file=sys.stderr)
            time.sleep(wait)
        audio = response.content
        if is_wav:
            audio = fix_wav_header(audio)
        if output_file is not None:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            Path(output_file).write_bytes(audio)
        return audio
# --- timbre-client:end ---

SSE_URL = "https://api.vachana.ai/api/v1/tts/sse"
WS_URL = "wss://api.vachana.ai/api/v1/tts"
# Raw 16-bit PCM has no header, so every chunk can go straight to a player.
AUDIO = AudioConfig(sample_rate=24000, container="raw")
BYTES_PER_SECOND = 24000 * 2
MODES = {  # how each mode sends text to Timbre
    "paragraph": "REST, whole paragraph",
    "rest": "REST, per sentence",
    "sse": "SSE, per sentence",
    "ws": "WebSocket, per sentence",
}
SENTENCE_END = re.compile(r"[।॥?!.]$")  # a word that ends a sentence
SOFT_SPLIT_CHARS = 160  # a sentence this long is also cut at its next comma

# --- timbre-tags:start ---
ALLOWED_TAGS = {
    # Laughter
    "giggle", "laugh",
    # Breath
    "sigh", "exhales", "sniffles", "yawns", "coughs", "clears throat",
    # Vocal
    "whispers", "shouting", "excited",
    # Pacing
    "slow",
    # Silence
    "pauses",
}
# --- timbre-tags:end ---
TAG_RE = re.compile(r"<([^<>\n]+)>")


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


def feed_sentences(text: str, words_per_sec: float, sentences: queue.Queue, on_word, cancel: threading.Event) -> None:
    """Let the text arrive word by word, like a streaming LLM reply, and queue each finished sentence."""
    current: list[str] = []
    for word in text.split():
        if cancel.is_set():
            break
        time.sleep(1 / words_per_sec)
        on_word(word)
        current.append(word)
        sentence = " ".join(current)
        spoken = TAG_RE.sub("", sentence).strip()
        if spoken and (SENTENCE_END.search(word) or (len(sentence) >= SOFT_SPLIT_CHARS and word.endswith(","))):
            sentences.put(sentence)
            current = []
    if current and TAG_RE.sub("", " ".join(current)).strip():
        sentences.put(" ".join(current))
    sentences.put(None)


class Upstream:
    """Sends one sentence at a time to Timbre over REST, SSE or WebSocket and yields raw PCM chunks."""

    def __init__(self, mode: str, client: TimbreClient, voice: str, language: str):
        self.mode, self.client, self.voice, self.language = mode, client, voice, language
        self.ws, self.stack = None, ExitStack()

    def body(self, text: str) -> dict:
        return {"text": text, "model": MODEL, "voice": self.voice, "language": self.language, "audio_config": AUDIO}

    def open(self) -> None:
        if self.mode == "ws":  # one connection for every sentence: no new handshake per request
            try:
                self.ws = self.stack.enter_context(ws_client.connect(
                    WS_URL, additional_headers={"X-API-Key-ID": self.client.api_key}, open_timeout=15, max_size=None))
            except Exception as err:  # bad key, no network, gateway refusal
                raise TimbreError(f"Could not open the Timbre WebSocket: {err}") from None

    def close(self) -> None:
        self.stack.close()
        self.ws = None

    def stream(self, text: str):
        if self.mode in ("paragraph", "rest"):
            yield self.client.synthesize(text, voice=self.voice, model=MODEL,
                                         language=self.language, audio_config=AUDIO)
        elif self.mode == "sse":
            yield from self._sse(text)
        else:
            yield from self._ws(text)

    def _sse(self, text: str):
        import sys

        for attempt in range(1, TRIES + 1):
            try:
                response = requests.post(SSE_URL, json=self.body(text), stream=True, timeout=60,
                                         headers={"X-API-Key-ID": self.client.api_key,
                                                  "Content-Type": "application/json"})
            except requests.RequestException as err:
                raise TimbreError(f"Could not reach the Timbre SSE endpoint: {err}") from None
            if response.status_code == 200:
                break
            if response.status_code != 429 and response.status_code < 500 or attempt == TRIES:
                hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
                raise TimbreError(f"Timbre SSE returned {response.status_code}: {response.text[:200].strip()}{hint}")
            print(f"  Retrying ({attempt} of {TRIES - 1}): the API returned {response.status_code}. Sending the same "
                  f"request again in {2 * attempt}s, so this line takes a little longer.", file=sys.stderr)
            time.sleep(2 * attempt)
        event = ""
        try:
            for line in response.iter_lines(decode_unicode=True):
                if line.startswith("event:"):
                    event = line[6:].strip()
                elif line.startswith("data:"):
                    data = json.loads(line[5:])
                    if event == "error":
                        raise TimbreError(f"Timbre SSE error: {data.get('message', data)}")
                    if data.get("audio"):
                        yield base64.b64decode(data["audio"])
                    if event == "complete" or data.get("is_final"):
                        break
        except requests.RequestException as err:
            raise TimbreError(f"The Timbre SSE stream broke off: {err}") from None
        finally:
            response.close()

    def _ws(self, text: str):
        try:
            yield from self._ws_messages(text)
        except WebSocketException as err:
            raise TimbreError(f"The Timbre WebSocket closed: {err}") from None

    def _ws_messages(self, text: str):
        self.ws.send(json.dumps(self.body(text)))
        started = False
        while True:
            message = json.loads(self.ws.recv(timeout=60))
            kind = message.get("type")
            if kind == "error":
                raise TimbreError(f"Timbre WebSocket error: {message.get('message', message)}")
            if kind == "start":
                started = True
            elif not started:
                continue  # a late "Streaming completed" from the sentence before
            elif kind == "audio" and message["data"].get("audio"):
                yield base64.b64decode(message["data"]["audio"])
            elif kind == "complete":
                return


def narrate(text: str, upstream: Upstream, words_per_sec: float, on_event, cancel: threading.Event | None = None) -> dict:
    """Run one narration. Calls on_event(kind, payload) for "word", "sentence" and "audio", and returns timing stats."""
    cancel = cancel or threading.Event()
    sentences: queue.Queue = queue.Queue()
    t0 = time.perf_counter()
    clock = lambda: round(time.perf_counter() - t0, 3)  # noqa: E731
    feeder = threading.Thread(target=feed_sentences, daemon=True,
                              args=(text, words_per_sec, sentences, lambda w: on_event("word", w), cancel))
    feeder.start()
    upstream.open()  # the WebSocket connects while the first sentence is still arriving

    stats = {"mode": upstream.mode, "first_audio": None, "stalls": 0, "stall_seconds": 0.0,
             "billable": 0, "sentences": [], "audio_seconds": 0.0}
    play_end = 0.0  # when the listener would hear the last byte so far, if playback started at first audio
    carry = b""  # chunks can split a 16-bit sample in half; keep the odd byte for the next chunk

    def batches():
        if upstream.mode == "paragraph":  # the slow baseline: wait for every word first
            parts = []
            while (sentence := sentences.get()) is not None:
                parts.append(sentence)
            if parts:
                yield " ".join(parts)
        else:
            while (sentence := sentences.get()) is not None:
                yield sentence

    try:
        for index, sentence in enumerate(batches()):
            if cancel.is_set():
                break
            ready = clock()
            on_event("sentence", {"index": index, "text": sentence, "ready": ready})
            got = 0
            for attempt in range(1, TRIES + 1):
                for chunk in upstream.stream(sentence):
                    if cancel.is_set():
                        break
                    data, carry = carry + chunk, b""
                    if len(data) % 2:
                        data, carry = data[:-1], data[-1:]
                    if not data:
                        continue
                    now, seconds = clock(), len(data) / BYTES_PER_SECOND
                    if stats["first_audio"] is None:
                        stats["first_audio"], play_end = now, now
                    elif now > play_end + 0.05:  # the listener hears unplanned silence here
                        stats["stalls"] += 1
                        stats["stall_seconds"] += now - play_end
                    play_end = max(play_end, now) + seconds
                    stats["audio_seconds"] += seconds
                    got += len(data)
                    on_event("audio", data)
                if got or cancel.is_set() or attempt == TRIES:
                    break
                print(f"  Retrying ({attempt} of {TRIES - 1}): the API sent back empty audio.")
            if not got and not cancel.is_set():
                raise TimbreError(f"No audio on all {TRIES} tries for: {sentence[:40]!r}. Try again in a minute.")
            stats["billable"] += len(sentence)
            stats["sentences"].append({"text": sentence, "ready": ready, "done": clock(),
                                       "seconds": round(got / BYTES_PER_SECOND, 2)})
    finally:
        cancel.set()  # stop the feed if we left early
        upstream.close()
    stats["last_audio"] = clock()
    stats["stall_seconds"] = round(stats["stall_seconds"], 2)
    stats["audio_seconds"] = round(stats["audio_seconds"], 2)
    return stats


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes(pcm)


def bench(args, client: TimbreClient, text: str) -> None:
    """Narrate the same text once per mode and compare when the first audio arrives."""
    results, billable = [], 0
    print(f"Text arrives at {args.words_per_sec:g} words a second ({len(text.split())} words). "
          f"Voice {args.voice}, {args.language}.")
    for mode in args.modes:
        pcm: list[bytes] = []
        stats = narrate(text, Upstream(mode, client, args.voice, args.language), args.words_per_sec,
                        lambda kind, data: pcm.append(data) if kind == "audio" else None)
        write_wav(args.out / f"narration_{mode}.wav", b"".join(pcm))
        billable += stats["billable"]
        results.append(stats)
        print(f"  {MODES[mode]:<24} first audio {stats['first_audio']:5.2f} s   all audio in {stats['last_audio']:5.2f} s"
              f"   stalls {stats['stalls']} ({stats['stall_seconds']:.2f} s)   {stats['audio_seconds']:4.1f} s of speech")

    rows = ["| Mode | Time to first audio | All audio received | Stalls | Speech |", "|---|---|---|---|---|"]
    for s in results:
        rows.append(f"| {MODES[s['mode']]} | {s['first_audio']:.2f} s | {s['last_audio']:.2f} s | "
                    f"{s['stalls']} ({s['stall_seconds']:.2f} s) | {s['audio_seconds']:.1f} s |")
    note = (f"\nText arrived at {args.words_per_sec:g} words a second, so the last word landed at about "
            f"{len(text.split()) / args.words_per_sec:.1f} s. Times count from the first word.\n")
    (args.out / "latency.md").write_text("\n".join(rows) + "\n" + note, encoding="utf-8")
    (args.out / "latency.json").write_text(json.dumps(
        {"voice": args.voice, "language": args.language, "words_per_sec": args.words_per_sec, "runs": results},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved latency.md, latency.json and {len(results)} narration WAVs to {args.out}. Billable characters: {billable}")


def serve(args, client: TimbreClient, text: str) -> None:
    """Serve a player page that streams narration to the browser over SSE or WebSocket."""
    import asyncio

    from aiohttp import WSMsgType, web

    busy = asyncio.Lock()  # Timbre allows one active request per key, so one narration at a time
    total = {"billable": 0}

    async def run_narration(mode: str, label: str, send) -> None:
        loop, events, cancel = asyncio.get_running_loop(), asyncio.Queue(), threading.Event()

        def on_event(kind, data):
            loop.call_soon_threadsafe(events.put_nowait, (kind, data))

        def work():
            try:
                stats = narrate(text, Upstream(mode, client, args.voice, args.language),
                                args.words_per_sec, on_event, cancel)
                on_event("done", stats)
                return stats
            except Exception as err:  # reported to the browser and the terminal
                on_event("error", str(err))

        job, finished = loop.run_in_executor(None, work), False
        try:
            while not finished:
                kind, data = await events.get()
                await send(kind, data)
                finished = kind in ("done", "error")
        finally:
            cancel.set()  # if the browser left, stop sending text to Timbre
            stats = await job
            if stats:  # count what was billed, even for a narration the listener stopped
                total["billable"] += stats["billable"]
                ended = "" if finished else ", stopped by the browser"
                first = f"{stats['first_audio']:.2f} s" if stats["first_audio"] is not None else "none"
                print(f"  {label:<20} {MODES[mode]:<24} first audio {first}, "
                      f"{len(stats['sentences'])} request(s), {stats['billable']} characters{ended}", flush=True)
            elif finished:
                print(f"  {label:<20} Error: {data}", flush=True)

    def pick_mode(request) -> str:
        mode = request.query.get("mode", "ws")
        return mode if mode in MODES else "ws"

    async def page(_request):
        return web.FileResponse(HERE / "player.html")

    async def sse(request):
        if busy.locked():
            return web.Response(status=409, text="Another narration is playing. Try again when it ends.")
        async with busy:
            response = web.StreamResponse(headers={"Content-Type": "text/event-stream", "Cache-Control": "no-cache"})
            await response.prepare(request)

            async def send(kind, data):
                if kind == "audio":
                    data = base64.b64encode(data).decode()
                await response.write(f"event: {kind}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode())

            try:
                await run_narration(pick_mode(request), "SSE to browser", send)
            except ConnectionResetError:
                pass  # the browser closed the page or pressed Stop
            return response

    async def websocket(request):
        socket = web.WebSocketResponse()
        await socket.prepare(request)
        message = await socket.receive()  # the browser sends {"mode": ...} once, then listens
        if message.type == WSMsgType.TEXT and busy.locked():
            await socket.send_json({"event": "error", "data": "Another narration is playing. Try again when it ends."})
        elif message.type == WSMsgType.TEXT:
            async with busy:
                async def send(kind, data):
                    if kind == "audio":
                        await socket.send_bytes(data)  # binary frames: no base64 overhead
                    else:
                        await socket.send_json({"event": kind, "data": data})

                mode = json.loads(message.data).get("mode", "ws")
                narration = asyncio.ensure_future(
                    run_narration(mode if mode in MODES else "ws", "WebSocket to browser", send))
                left = asyncio.ensure_future(socket.receive())  # the browser closing (Stop) ends the narration
                await asyncio.wait({narration, left}, return_when=asyncio.FIRST_COMPLETED)
                for task in (narration, left):
                    task.cancel()
                try:
                    await narration
                except (asyncio.CancelledError, ConnectionResetError):
                    pass
        await socket.close()
        return socket

    app = web.Application()
    app.add_routes([web.get("/", page), web.get("/sse", sse), web.get("/ws", websocket)])
    print(f"Open http://{args.host}:{args.port} and press Play. Ctrl+C to stop.", flush=True)
    web.run_app(app, host=args.host, port=args.port, access_log=None, print=None)
    print(f"Stopped. Billable characters: {total['billable']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", nargs="?", choices=("bench", "serve"), default="bench")
    parser.add_argument("--text", type=Path, default=HERE / "passage_hi.txt")
    parser.add_argument("--voice", default="Kalpana")
    parser.add_argument("--language", default="hi-IN")
    parser.add_argument("--words-per-sec", type=float, default=8.0,
                        help="how fast the text arrives, like a streaming LLM reply (default 8)")
    parser.add_argument("--modes", nargs="+", choices=list(MODES), default=list(MODES))
    parser.add_argument("--out", type=Path, default=HERE / "out/bench")
    parser.add_argument("--host", default="127.0.0.1", help="keep 127.0.0.1 unless you add your own login")
    parser.add_argument("--port", type=int, default=8014)
    args = parser.parse_args()

    text = " ".join(args.text.read_text(encoding="utf-8").split())
    if not text:
        raise ValueError(f"{args.text} has no text to read.")
    check_tags(text)  # before any request: a dropped tag is a silent bug
    if args.words_per_sec <= 0:
        raise ValueError("--words-per-sec must be more than 0.")
    client = TimbreClient()
    if args.voice not in VOICES:
        raise TimbreError(f"'{args.voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")

    if args.command == "serve":
        serve(args, client, text)
    else:
        bench(args, client, text)


if __name__ == "__main__":
    run(main)
