"""Proxy server for the drop-in voice accessibility widget (public/widget.js).

Any website can add one <script> tag and get a "Listen in हिन्दी / தமிழ் / English" button
and spoken navigation. The browser never sees your API key: the widget talks to this small
server, and this server talks to Gnani.

  POST /api/tts       {text, lang, page_lang} -> MP3, spoken by Gnani Timbre v3.0.
                      If the page is in another language, Gnani Evon v3.5 translates it first.
  POST /api/command   WAV of a spoken command -> {transcript, romanised, action, target},
                      heard by Gnani Prisma v3.0 ("next", "अगला", "நிறுத்து", "go to contact")
  GET  /widget.js     the widget;  GET /  a demo page to try it on

Your key is asked for once, on the first real run, and saved in .env.

    python app.py --simulate --dry-run    # free self-test, no browser or microphone needed
    python app.py                         # start the server, open http://localhost:8790
    python app.py --allowed-origins https://www.example.com --behind-proxy    # on a public server, see Step 6
"""
from __future__ import annotations

import argparse
import json
import re
import threading
import time
import webbrowser
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
PUBLIC = HERE / "public"
MAX_TEXT = 1500
MAX_AUDIO_BYTES = 2_000_000
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}
VOICE_FOR = {"en-IN": "Tarika"}                         # every other language uses Shivani

# Spoken commands. Matching is on normalised words, so punctuation and case don't matter.
COMMANDS = [
    ("next", ["next", "next section", "aage", "agla", "अगला", "आगे", "अगला सेक्शन", "அடுத்து", "அடுத்தது", "ಮುಂದೆ", "ముందుకు"]),
    ("previous", ["previous", "back", "go back", "pichla", "पिछला", "पीछे", "முந்தைய", "பின்னால்", "ಹಿಂದೆ", "వెనుకకు"]),
    ("stop", ["stop", "pause", "ruko", "रुको", "बंद करो", "रुकिए", "நிறுத்து", "நிறுத்துங்கள்", "ನಿಲ್ಲಿಸು", "ఆపు"]),
    ("read", ["read", "start", "play", "padho", "पढ़ो", "सुनाओ", "शुरू", "படி", "படிங்க", "ಓದು", "చదువు"]),
    ("top", ["top", "start again", "beginning", "ऊपर", "शुरू से", "மேலே", "ಮೇಲೆ", "పైకి"]),
]
GOTO = [r"^go to (.+)$", r"^(.+) (?:पर|पे) जाओ$", r"^(.+?) (?:par|pe) jao$", r"^(.+)க்கு போ$"]
LANG_WORDS = {"hindi": "hi-IN", "हिंदी": "hi-IN", "हिन्दी": "hi-IN", "tamil": "ta-IN", "தமிழ்": "ta-IN",
              "english": "en-IN", "अंग्रेज़ी": "en-IN", "kannada": "kn-IN", "ಕನ್ನಡ": "kn-IN"}


def match_command(text: str) -> dict:
    t = gnani.normalize(text)
    for lang_word, code in LANG_WORDS.items():
        if gnani.normalize(lang_word) in t.split():
            return {"action": "language", "target": code}
    for pattern in GOTO:
        m = re.match(pattern, t)
        if m:
            return {"action": "goto", "target": m.group(1).strip()}
    best, best_score = None, 0.0
    for action, phrases in COMMANDS:
        for p in phrases:
            score = gnani.fuzzy_find(t, p) if len(t.split()) <= 4 else 0.0
            if score > best_score:
                best, best_score = action, score
    return {"action": best if best_score >= 0.8 else "unknown", "target": None}


class Proxy:
    def __init__(self, args):
        self.args = args
        self.client = gnani.Gnani(dry_run=args.dry_run, min_interval=0.3)   # asks for the key once if needed
        self.llm = gnani.LLM(dry_run=args.dry_run, usage=self.client.usage,
                             mock=lambda m: "(preview translation) " + m[-1]["content"][:200])
        self.cache_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "tts-cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.hits: dict[str, list[float]] = defaultdict(list)
        self.lock = threading.Lock()

    def allowed(self, origin: str | None) -> bool:
        return origin in self.args.allowed_origins  # a browser always names the website on these requests

    def visitor(self, address: str, forwarded: str | None) -> str:
        """Who is asking, for the rate limit. Behind a web server every request comes from that server's address, so with
        --behind-proxy use the last address in X-Forwarded-For: the one the web server added. Earlier ones can be made up."""
        last = (forwarded or "").split(",")[-1].strip()
        return last if self.args.behind_proxy and last else address

    def rate_ok(self, ip: str) -> bool:
        now = time.time()
        with self.lock:
            for old in [k for k, times in self.hits.items() if now - times[-1] >= 60]:  # visitors who have left
                del self.hits[old]
            recent = [t for t in self.hits[ip] if now - t < 60]
            recent.append(now)
            self.hits[ip] = recent
            return len(recent) <= self.args.rate_limit

    def tts(self, body: dict) -> bytes:
        text = str(body.get("text", "")).strip()[:MAX_TEXT]
        lang = body.get("lang") if body.get("lang") in gnani.LANGUAGES else "hi-IN"
        page_lang = str(body.get("page_lang", "en")).lower()
        if not text:
            raise ValueError("no text")
        key = gnani.file_hash(text, lang, page_lang, gnani.TIMBRE_MODEL)
        cached = self.cache_dir / f"{key}.mp3"
        if cached.is_file():
            return cached.read_bytes()
        if not lang.lower().startswith(page_lang[:2]) and self.args.translate:
            text = self.llm.chat([
                {"role": "system", "content": f"Translate this web page text into simple, natural spoken {LANG_NAMES[lang]}. "
                                              "Keep names, numbers and phone numbers. Reply with the translation only."},
                {"role": "user", "content": text}], max_tokens=900, temperature=0.2)
            text = gnani.ensure_language(self.llm, text, lang)
        audio = self.client.tts(text, VOICE_FOR.get(lang, "Shivani"), lang, 1.0, "mp3", 24000)
        cached.write_bytes(audio)
        return audio

    def command(self, wav: bytes, mock: str | None = None) -> dict:
        result = self.client.stt(wav, filename="command.wav", language="hi-IN,ta-IN,en-IN", fmt="transcribe", mock_text=mock)
        text = (result.get("transcript") or "").strip()
        return {"transcript": text, "romanised": gnani.romanise(text), "language": result.get("detected_language_code"),
                **match_command(text)}


def make_handler(proxy: Proxy):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *a):
            if self.path.startswith("/api/"):
                print(f"  {self.command} {self.path} {a[1] if len(a) > 1 else ''}")

        def cors(self):
            origin = self.headers.get("Origin")
            if origin and proxy.allowed(origin):
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")

        def reply(self, code, body: bytes, ctype: str):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.cors()
            self.end_headers()
            self.wfile.write(body)

        def error(self, code, message):
            self.reply(code, json.dumps({"error": message}).encode(), "application/json")

        def do_OPTIONS(self):
            self.send_response(204 if proxy.allowed(self.headers.get("Origin")) else 403)
            self.cors()
            self.end_headers()

        def do_GET(self):
            files = {"/": ("demo.html", "text/html; charset=utf-8"), "/widget.js": ("widget.js", "application/javascript; charset=utf-8")}
            if self.path.split("?")[0] not in files:
                return self.error(404, "not found")
            name, ctype = files[self.path.split("?")[0]]
            self.reply(200, (PUBLIC / name).read_bytes(), ctype)

        def do_POST(self):
            if not proxy.allowed(self.headers.get("Origin")):
                return self.error(403, "this website is not on the allowed list (--allowed-origins)")
            forwarded = ",".join(self.headers.get_all("X-Forwarded-For") or [])
            if not proxy.rate_ok(proxy.visitor(self.client_address[0], forwarded)):
                return self.error(429, "too many requests; wait a minute")
            size = int(self.headers.get("Content-Length") or 0)
            if size > MAX_AUDIO_BYTES:
                return self.error(413, "request too large")
            body = self.rfile.read(size)
            try:
                if self.path == "/api/tts":
                    return self.reply(200, proxy.tts(json.loads(body or b"{}")), "audio/mpeg")
                if self.path == "/api/command":
                    return self.reply(200, json.dumps(proxy.command(body), ensure_ascii=False).encode(), "application/json")
                return self.error(404, "not found")
            except gnani.GnaniError as exc:
                return self.error(502, str(exc))
            except (ValueError, json.JSONDecodeError) as exc:
                return self.error(400, str(exc))
    return Handler


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # the usual 5 is too few when many visitors press Listen at the same moment


def simulate(proxy: Proxy, port: int) -> None:
    """Self-test without a browser or microphone: call the server like the widget would."""
    import requests
    base = f"http://127.0.0.1:{port}"
    origin = proxy.args.allowed_origins[0]
    js = requests.get(base + "/widget.js", timeout=10)
    print(f"widget.js: {js.status_code}, {len(js.content)} bytes")
    text = "Heavy rain can slow buses and close some roads."
    r = requests.post(base + "/api/tts", json={"text": text, "lang": "hi-IN", "page_lang": "en"}, headers={"Origin": origin}, timeout=120)
    print(f"Listen in Hindi: {r.status_code}, {len(r.content)} bytes of MP3")
    sample = PUBLIC / "sample.wav"
    cmd = proxy.command(sample.read_bytes(), mock=gnani.ref_text_for(sample))
    print(f"Spoken command: \"{cmd['transcript']}\" ({cmd['romanised']}) -> action: {cmd['action']}")
    blocked = requests.post(base + "/api/tts", json={"text": "x", "lang": "hi-IN"}, headers={"Origin": "https://not-allowed.example"}, timeout=10)
    print(f"Request from a website not on the list: {blocked.status_code} (blocked, as expected)")
    for phrase in ["अगला", "நிறுத்து", "go to contact", "tamil mein padho"]:
        print(f"  command check: {phrase!r:22} -> {match_command(phrase)}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Proxy for the Gnani voice accessibility widget (Timbre v3.0, Prisma v3.0, Evon v3.5).")
    p.add_argument("--port", type=int, default=8790, help="port to listen on (default 8790)")
    p.add_argument("--allowed-origins",
                   help="comma-separated websites allowed to use this proxy (default: the local demo page, on the port you chose)")
    p.add_argument("--rate-limit", type=int, default=60, help="requests per minute per visitor (default 60)")
    p.add_argument("--behind-proxy", action="store_true",
                   help="a web server such as Caddy passes requests on to this one: count each visitor by the address it adds")
    p.add_argument("--no-translate", dest="translate", action="store_false", help="read the page as it is, without translating")
    p.add_argument("--simulate", action="store_true", help="run a self-test without a browser or microphone, then stop")
    p.add_argument("--no-browser", action="store_true", help="don't open the demo page automatically")
    p.add_argument("--out", default="out", help="folder for the audio cache (default out)")
    p.add_argument("--dry-run", action="store_true", help="silent audio and simulated answers; spend nothing")
    return p


def main() -> None:
    args = build_parser().parse_args()
    if args.allowed_origins is None:  # the demo page itself, on whichever port it was started
        args.allowed_origins = f"http://localhost:{args.port},http://127.0.0.1:{args.port}"
    args.allowed_origins = [o.strip().rstrip("/") for o in args.allowed_origins.split(",") if o.strip()]
    proxy = Proxy(args)
    try:
        server = Server(("127.0.0.1", args.port), make_handler(proxy))
    except OSError:
        raise gnani.GnaniError(f"Error: port {args.port} is busy. Close the other program or use --port {args.port + 1}.") from None
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if args.simulate:
        simulate(proxy, args.port)
        server.shutdown()
        gnani.print_usage(proxy.client.usage, args.dry_run)
        return
    url = f"http://localhost:{args.port}/"
    print(f"Widget proxy running. Open {url} and click Listen. Press Ctrl+C to stop.")
    print(f"To add it to your own site:  <script src=\"{url}widget.js\" data-langs=\"hi-IN,ta-IN,en-IN\" defer></script>")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        server.shutdown()
        print("Stopped.")
        gnani.print_usage(proxy.client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
