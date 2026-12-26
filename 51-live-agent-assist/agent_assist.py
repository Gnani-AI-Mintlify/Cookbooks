"""Live agent assist: on-screen suggestions for a human agent while the call is happening.

Both sides of a stereo call are captioned live by Gnani Prisma v3.0 realtime (one session
per channel). Each time the customer finishes a sentence, the matching section of your
playbook is found and Gnani Evon v3.5 writes a short suggestion: what to do and a line the
agent can say. Suggestions appear in the terminal and on a local web page, and with
--whisper Gnani Timbre v3.0 speaks a whispered tip into the agent's headset.

    python agent_assist.py samples/call_002.wav --dry-run
    python agent_assist.py samples/call_002.wav --web
    python agent_assist.py samples/call_002.wav --web --whisper
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import queue
import re
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import gnani
import pii

HERE = Path(__file__).resolve().parent
SAMPLE_RATE = 8000
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}


class Playbook:
    """Markdown sections, searched with BM25 (same idea as cookbook 47)."""

    def __init__(self, folder: Path):
        if not folder.is_dir():
            raise gnani.GnaniError(f"Error: playbook folder not found: {folder}")
        self.sections = []
        for f in sorted(folder.glob("*.md")):
            title, body = f.stem, []
            for line in f.read_text(encoding="utf-8").splitlines() + ["## end"]:
                if line.startswith("## "):
                    if "".join(body).strip():
                        self.sections.append({"title": title, "text": " ".join(body).strip(), "file": f.name})
                    title, body = line[3:].strip(), []
                elif not line.startswith("# "):
                    body.append(line.strip())
        if not self.sections:
            raise gnani.GnaniError(f"Error: no playbook sections (## headings in .md files) in {folder}.")
        self.toks = [gnani.normalize(s["title"] + " " + s["text"]).split() for s in self.sections]
        df = Counter(w for t in self.toks for w in set(t))
        self.idf = {w: math.log(1 + (len(self.toks) - d + 0.5) / (d + 0.5)) for w, d in df.items()}
        self.avg = sum(map(len, self.toks)) / len(self.toks)

    def search(self, query: str) -> tuple[float, dict]:
        q = gnani.normalize(query).split()
        best = (0.0, self.sections[0])
        for t, s in zip(self.toks, self.sections):
            tf = Counter(t)
            score = sum(self.idf.get(w, 0) * tf[w] * 2.2 / (tf[w] + 1.2 * (0.25 + 0.75 * len(t) / self.avg)) for w in q)
            best = max(best, (score, s), key=lambda x: x[0])
        return best


class Board:
    """Pushes captions and suggestions to the terminal and, optionally, a local web page."""

    PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Agent assist</title>
<style>body{font:16px system-ui,sans-serif;margin:0;display:grid;grid-template-columns:1fr 24rem;height:100vh}
#cap{overflow:auto;padding:1rem}#sug{background:#f4f7ff;overflow:auto;padding:1rem;border-left:1px solid #ccd}
.c{margin:.3rem 0}.customer{color:#0b4f9c}.agent{color:#333}.s{background:#fff;border-radius:8px;padding:.7rem;margin-bottom:.8rem;box-shadow:0 1px 3px #0002}
.s b{display:block;margin-bottom:.3rem}.say{font-style:italic;margin-top:.4rem}.src{color:#777;font-size:.8em}</style></head>
<body><div id="cap"><h3>Live captions</h3></div><div id="sug"><h3>Suggestions</h3></div>
<script>const es=new EventSource('/events');es.onmessage=e=>{const m=JSON.parse(e.data);
if(m.kind==='caption'){const d=document.createElement('div');d.className='c '+m.who;d.textContent=m.who+': '+m.text+(m.romanised&&m.romanised!==m.text?'  ('+m.romanised+')':'');cap.append(d);cap.scrollTop=1e9;}
else{const d=document.createElement('div');d.className='s';d.innerHTML='<b></b><div class=do></div><div class=say></div><div class=src></div>';
d.querySelector('b').textContent=m.title;d.querySelector('.do').textContent=m.do;d.querySelector('.say').textContent=m.say?'Say: '+m.say:'';
d.querySelector('.src').textContent=m.source||'';sug.prepend(d);}};</script></body></html>"""

    def __init__(self, port: int | None):
        self.clients: list[queue.Queue] = []
        if port:
            board = self

            class Handler(BaseHTTPRequestHandler):
                def log_message(self, *a):
                    pass

                def do_GET(self):
                    if self.path == "/events":
                        self.send_response(200)
                        self.send_header("Content-Type", "text/event-stream")
                        self.send_header("Cache-Control", "no-cache")
                        self.end_headers()
                        q: queue.Queue = queue.Queue()
                        board.clients.append(q)
                        try:
                            while True:
                                self.wfile.write(f"data: {q.get()}\n\n".encode())
                                self.wfile.flush()
                        except Exception:
                            board.clients.remove(q)
                        return
                    body = Board.PAGE.encode()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(body)

            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            print(f"Open http://localhost:{port} to see the agent's screen.")

    def push(self, msg: dict) -> None:
        data = json.dumps(msg, ensure_ascii=False)
        for q in list(self.clients):
            q.put(data)


# "Your card has been blocked", "कार्ड ब्लॉक कर दिया है". Not "will be blocked", "once it is blocked" or "कर दिया जाएगा".
DONE_RE = re.compile(r"(?<!once )(?<!after )(?<!when )(?<!if )\b(?:has|have|is|are|was|were|we've|i've|we|i)\b(?: (?:been|now|already|just|also))* "
                     r"(?:blocked|cancelled|canceled|refunded|sent|registered|raised|reversed|credited|resolved|fixed)\b"
                     r"|(?:ब्लॉक|ब्लाक|रजिस्टर|दर्ज|रद्द|कैंसल|कैंसिल|रिफंड|वापस|भेज|ठीक|block|register|refund|cancel)\s+(?:(?:कर|हो|भेज)\s+)?"
                     r"(?:दिया|दी|दिए|दिये|गया|गई|गयी|गए|चुक\S*)(?!\S)(?!\s+जा)", re.I)


def claims_done(say, earlier: str) -> bool:
    """True if a suggested line tells the customer something is already done, and nobody on the call has said so."""
    found = DONE_RE.search(re.sub(r"\b(once|after|when|if) (?:the |your |my )?\w+ (?=(?:is|has|was)\b)", r"\1 ", str(say or ""), flags=re.I))
    return bool(found) and not DONE_RE.search(earlier)


def mock_suggest(messages: list[dict]) -> str:
    text = messages[-1]["content"]
    section = text.split("Playbook section:", 1)[-1].strip().splitlines()
    body = " ".join(section[1:])
    first = re.sub(r"^Keywords:[^.]*?\s{2,}", "", body).strip() or body
    return json.dumps({"relevant": True, "title": section[0][:60] if section else "Suggestion",
                       "do": "(preview) " + first[:140], "say": "(preview) I understand, let me help you with that."},
                      ensure_ascii=False)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Live suggestions for a human agent: Prisma v3.0 captions -> Evon v3.5 -> screen and whisper.")
    p.add_argument("call", help="stereo call recording to play as if live (agent left, customer right)")
    p.add_argument("--playbook", default=str(HERE / "samples" / "playbook"), help="folder of Markdown playbook articles")
    p.add_argument("--agent-channel", type=int, default=0, help="channel of the agent, 0 = left (default 0)")
    p.add_argument("--language", default="hi-IN", choices=gnani.LANGUAGES, help="language for suggestions (default hi-IN)")
    p.add_argument("--web", action="store_true", help="show captions and suggestions on a local web page")
    p.add_argument("--port", type=int, default=8770, help="web page port (default 8770)")
    p.add_argument("--whisper", action="store_true", help="also speak a whispered tip (Timbre <whispers> tag)")
    p.add_argument("--min-score", type=float, default=1.0, help="playbook match below which no suggestion is shown (default 1.0)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre; spend nothing")
    return p


async def run(args) -> None:
    book = Playbook(Path(args.playbook))
    stereo, sr = gnani.load_audio(args.call, mono=False)
    if stereo.shape[1] < 2:
        raise gnani.GnaniError("Error: agent assist needs a stereo recording with the agent and customer on separate channels.")
    if sr != SAMPLE_RATE:
        stereo = gnani.resample(stereo, sr, SAMPLE_RATE)
    client = gnani.Gnani(dry_run=args.dry_run, min_interval=0)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_suggest)
    board = Board(args.port if args.web else None)
    play = gnani.player() if args.whisper else None
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "agent-assist"
    out_dir.mkdir(parents=True, exist_ok=True)
    log = open(out_dir / f"{Path(args.call).stem}_assist.jsonl", "w", encoding="utf-8")
    ref = gnani.ref_text_for(args.call) or ""
    said = {who.lower(): "\n".join(t for w, t in gnani.parse_speaker_lines(ref) if w.lower() == who.lower())
            for who in ("agent", "customer")}
    if args.web:
        await asyncio.sleep(2.0)                                  # time to open the page
    started = time.monotonic()
    recent: list[str] = []
    recent_masked: list[str] = []                                 # the same turns, safe to send and save
    suggested: set[str] = set()                                   # playbook sections already suggested in this call
    events: asyncio.Queue = asyncio.Queue()

    async def listen(label: str, channel: int):
        async with gnani.PrismaRealtime(client, sample_rate=SAMPLE_RATE, language=args.language,
                                        vad="telephony", mock_text=said.get(label) or None, label=label) as rt:
            task = asyncio.create_task(rt.stream_pcm(stereo[:, channel], realtime=not args.dry_run))
            async for event in rt.events():
                await events.put(event)
            await task

    async def suggest(text: str, at: float, masked: str, earlier: str):
        score, section = book.search(text)
        if score < args.min_score:                                # try again with the last few lines for context
            score, section = book.search(" ".join(recent[-3:]))
        if score < args.min_score or section["title"] in suggested:   # one suggestion per playbook section per call
            return
        messages = [
            {"role": "system", "content": (
                "You help a human call-centre agent during a live call. Using ONLY the playbook section, give one short "
                f"suggestion in {LANG_NAMES[args.language]} (or English for system names). Set relevant to false unless "
                "the section is about the problem or request in what the customer just said. A customer giving a detail "
                "the agent asked for (an email, a number, a name), saying yes or no, or making small talk is never "
                'relevant. Return JSON: {"relevant": true|false, "title": "3 to 6 words", '
                '"do": "what to do, one sentence", "say": "one sentence the agent can say"}')},
            {"role": "user", "content": f"Earlier in the call: {earlier}\n"
                                        f"Customer just said: {masked}\n\n"
                                        f"Playbook section: {section['title']}\n{section['text']}"}]
        reply = await asyncio.to_thread(llm.chat_json, messages, max_tokens=250, temperature=0.2)
        if reply.get("relevant") is not True:
            return
        if claims_done(reply.get("say"), earlier):             # "we have blocked your card", before anyone has: ask once more
            messages += [{"role": "assistant", "content": json.dumps(reply, ensure_ascii=False)},
                         {"role": "user", "content": "Nothing has been done yet, but your say tells the customer it has. Return the same JSON with "
                          "say rewritten as what the agent is about to do: 'I will block your card now', 'मैं अभी आपका कार्ड ब्लॉक करती हूँ'."}]
            again = await asyncio.to_thread(llm.chat_json, messages, max_tokens=250, temperature=0.2)
            said = again.get("say")
            reply["say"] = said if said and not claims_done(said, earlier) else ""   # no line is better than a false one
        suggested.add(section["title"])
        msg = {"kind": "suggestion", "at": round(at, 1), "title": reply.get("title", section["title"]),
               "do": reply.get("do", ""), "say": reply.get("say", ""), "source": f"{section['file']} > {section['title']}"}
        board.push(msg)
        print(f"  >> SUGGESTION ({msg['source']}): {msg['do']}")
        if msg["say"]:
            print(f"     say: {msg['say']}")
        log.write(json.dumps(msg, ensure_ascii=False) + "\n")
        if args.whisper and msg["do"]:
            audio = await asyncio.to_thread(client.tts_pcm, "<whispers> " + msg["do"][:200], "Tarika", args.language, 1.2, 24000)
            gnani.write_wav(out_dir / f"whisper_{int(at * 10):05d}.wav", audio, 24000)
            if play:
                play(audio, 24000, blocking=False)

    customer_channel = 1 - args.agent_channel
    listeners = [asyncio.create_task(listen("agent", args.agent_channel)),
                 asyncio.create_task(listen("customer", customer_channel))]
    pending = []

    failures: list[str] = []

    async def try_suggest(text: str, at: float, masked: str, earlier: str):
        """A failed suggestion must not stop the captions, but the agent has to know that help isn't coming."""
        try:
            await suggest(text, at, masked, earlier)
        except Exception as exc:
            failures.append(str(exc).removeprefix("Error: ") or exc.__class__.__name__)
            if len(failures) == 1:
                print(f"  !! No suggestion for this line: {failures[0]}")
                board.push({"kind": "suggestion", "at": round(at, 1), "title": "Suggestions are not working",
                            "do": failures[0], "say": "", "source": "agent assist"})

    async def drain():
        while True:
            event = await events.get()
            if event.get("type") != "transcript" or not event.get("text"):
                continue
            who, text = event["label"], event["text"]
            at = event.get("at_s", time.monotonic() - started)
            board.push({"kind": "caption", "who": who, "text": text, "romanised": gnani.romanise(text)})
            masked = pii.redact(text, asked=pii.last_ask(recent))[0]   # a bare "4719" is an OTP if the agent just asked for one
            log.write(json.dumps({"kind": "caption", "who": who, "at": round(at, 1), "text": masked},
                                 ensure_ascii=False) + "\n")
            print(f"  {at:6.1f}s {who:>8}: {text}")
            earlier = " / ".join(recent_masked[-3:])
            recent.append(text)
            recent_masked.append(masked)
            if who == "customer" and len(text.split()) >= 3:
                pending.append(asyncio.create_task(try_suggest(text, at, masked, earlier)))

    if args.dry_run:                       # a dry run is instant, so put the two channels back in time order
        await asyncio.gather(*listeners)
        collected = []
        while not events.empty():
            collected.append(events.get_nowait())
        for e in sorted(collected, key=lambda e: e.get("at_s", 0)):
            events.put_nowait(e)
        drainer = asyncio.create_task(drain())
        while not events.empty():
            await asyncio.sleep(0.01)
    else:
        drainer = asyncio.create_task(drain())
        await asyncio.gather(*listeners)
    await asyncio.sleep(0.5)
    drainer.cancel()
    await asyncio.gather(*pending)
    log.close()
    n = sum(1 for _ in open(out_dir / f"{Path(args.call).stem}_assist.jsonl", encoding="utf-8"))
    print(f"Call ended. Captions and suggestions ({n} lines, personal data masked) saved in {out_dir}")
    if failures:
        print(f"Warning: {len(failures)} suggestion(s) failed. First reason: {failures[0]}")
    gnani.print_usage(client.usage, args.dry_run)
    if args.web and not args.dry_run:
        print("The web page stays open for 30 seconds.")
        await asyncio.sleep(30)


def main() -> None:
    asyncio.run(run(build_parser().parse_args()))


if __name__ == "__main__":
    gnani.run_main(main)
