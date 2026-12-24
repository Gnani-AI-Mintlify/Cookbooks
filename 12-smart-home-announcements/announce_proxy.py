"""A caching announcement proxy for Home Assistant: the API key stays here, common clips play offline.

Pre-render the common announcements once (needs internet and a Gnani API key):
    python3 announce_proxy.py prerender --announcements announcements.json --cache cache

Serve them on your home network (cached clips keep working with no internet):
    python3 announce_proxy.py serve --cache cache --port 8765 --host 0.0.0.0

Check the whole round trip without Home Assistant:
    python3 announce_proxy.py selftest --cache cache
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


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

AUDIO = AudioConfig(sample_rate=24000)  # clear on smart speakers, small enough to cache thousands of clips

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


def cache_key(text: str, voice: str, language: str) -> str:
    """Same text, voice, language and model always map to the same file, so it is rendered only once."""
    return hashlib.sha256(f"{MODEL}|{voice}|{language}|{text}".encode("utf-8")).hexdigest()[:20]


def seconds(audio: bytes) -> float:
    with wave.open(io.BytesIO(audio)) as w:
        return w.getnframes() / w.getframerate()


class Cache:
    """Clips on disk under cache/clips/, named by cache_key(). Renders only what is missing."""

    def __init__(self, folder: Path, client: TimbreClient | None):
        self.folder = folder
        self.client = client  # None means cache-only: nothing new is ever sent to the API
        self.lock = threading.Lock()
        self.billable = 0

    def path(self, key: str) -> Path:
        return self.folder / "clips" / f"{key}.wav"

    def get(self, text: str, voice: str, language: str) -> tuple[Path, bool]:
        """Return (clip path, was it already cached). Raises TimbreError if it must render and can't."""
        key = cache_key(text, voice, language)
        path = self.path(key)
        if path.exists():
            return path, True
        with self.lock:  # two requests for the same new phrase render it once
            if path.exists():
                return path, True
            if self.client is None:
                raise TimbreError("not cached, and the proxy is running cache-only")
            audio = self.client.synthesize(text, voice=voice, model=MODEL, language=language,
                                           audio_config=AUDIO)
            tmp = path.with_suffix(".part")
            tmp.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_bytes(audio)
            tmp.replace(path)  # a half-written file never looks like a cached clip
            self.billable += len(text)
            return path, False


def load_announcements(path: Path) -> dict:
    config = json.loads(path.read_text(encoding="utf-8"))
    for language, voice in config["voices"].items():
        if voice not in VOICES:  # otherwise a typo only shows up after earlier announcements are paid for
            raise ValueError(f"'{voice}' ({language} in {path.name}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    for name, by_language in config["announcements"].items():
        if not re.fullmatch(r"[a-z0-9_]+", name):
            raise ValueError(f"Announcement name {name!r} should use only a-z, 0-9 and _ (it becomes a URL).")
        for language, text in by_language.items():
            if language not in config["voices"]:
                raise ValueError(f"{name}: no voice set for {language} in 'voices'.")
            check_tags(text)
    return config


def server_password(folder: Path) -> str:
    """The password every web address needs when the server is open to your network. Made once, then kept."""
    path = folder / "server_password.txt"
    password = path.read_text(encoding="utf-8-sig").strip() if path.exists() else ""
    if not password:
        password = secrets.token_urlsafe(12)
        folder.mkdir(parents=True, exist_ok=True)
        path.write_text(password + "\n", encoding="utf-8")
        print(f"Made a password for the server and saved it in {path}: {password}")
    if len(password) < 8:
        raise ValueError(f"The password in {path} is too short. Use at least 8 letters or numbers, "
                         "or delete the file to get a new one.")
    return password


def ha_scripts(index: dict, base_url: str, media_player: str, password: str) -> str:
    """Home Assistant scripts.yaml: one script per announcement and language, plus one for any text."""
    out = ["# Generated by announce_proxy.py. Paste into scripts.yaml (or under script: in configuration.yaml).",
           "# The password in each URL is the proxy's own. The Gnani API key stays on the proxy.", ""]
    password = urllib.parse.quote(password, safe="")

    def play(url: str) -> list[str]:
        return ["  sequence:",
                "    - action: media_player.play_media",
                "      target:",
                f"        entity_id: {media_player}",
                "      data:",
                f'        media_content_id: "{url}"',
                "        media_content_type: music", ""]

    for entry in index["announcements"].values():
        script_id = f"announce_{entry['name']}_{entry['language'][:2]}"
        out += [f"{script_id}:", f'  alias: "Announce: {entry["name"]} ({entry["language"]})"']
        out += play(f"{base_url}/a/{entry['language']}/{entry['name']}.wav?password={password}")
    for language in index["voices"]:
        out += [f"announce_text_{language[:2]}:", f'  alias: "Announce any text ({language})"',
                "  fields:", "    message:", "      description: What to say", "      required: true"]
        out += play(f"{base_url}/say.wav?password={password}&lang={language}&text={{{{ message | urlencode }}}}")
    return "\n".join(out)


def prerender(args) -> None:
    config = load_announcements(args.announcements)
    cache = Cache(args.cache, TimbreClient())
    password = server_password(args.cache)
    index = {"model": MODEL, "voices": config["voices"], "announcements": {}}
    rendered = 0
    for name, by_language in config["announcements"].items():
        for language, text in by_language.items():
            path, was_cached = cache.get(text, config["voices"][language], language)
            length = seconds(path.read_bytes())
            if length < 0.3:
                raise TimbreError(f"{language}/{name} came back {length:.2f} s long. Delete {path} and run again.")
            rendered += not was_cached
            index["announcements"][f"{language}/{name}"] = {
                "name": name, "language": language, "voice": config["voices"][language],
                "text": text, "file": f"clips/{path.name}", "seconds": round(length, 2)}
            status = "cached  " if was_cached else "rendered"
            print(f"  {status}  {language}/{name:<16} {length:4.1f} s  {text[:44]}")
    args.cache.mkdir(parents=True, exist_ok=True)
    (args.cache / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    yaml_path = args.cache / "home_assistant_scripts.yaml"
    yaml_path.write_text(ha_scripts(index, args.base_url.rstrip("/"), args.media_player, password), encoding="utf-8")
    print(f"Rendered {rendered} new clip(s), {len(index['announcements']) - rendered} already cached.")
    print(f"Saved {args.cache}/index.json and {yaml_path.name}. Billable characters: {cache.billable}")


class Proxy(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128  # the usual 5 is too few when every speaker asks at the same moment

    def __init__(self, address, cache: Cache, index: dict, max_chars: int, max_new_per_hour: int,
                 password: str | None = None):
        super().__init__(address, Handler)
        self.cache, self.index = cache, index
        self.max_chars, self.max_new_per_hour = max_chars, max_new_per_hour
        self.password = password  # None: only this computer can reach the server, so none is needed
        self.recent_renders: dict[str, float] = {}  # phrase key: when it was made
        self.limit_lock = threading.Lock()

    def take_slot(self, key: str) -> bool:
        """Reserve one of this hour's new phrases before it is made, so requests arriving together can't pass the limit.
        The same phrase asked for several times at once (one per speaker) is made once, so it takes one slot."""
        with self.limit_lock:
            now = time.time()
            self.recent_renders = {k: t for k, t in self.recent_renders.items() if t > now - 3600}
            if key not in self.recent_renders:
                if len(self.recent_renders) >= self.max_new_per_hour:
                    return False
                self.recent_renders[key] = now
            return True

    def finish(self, key: str, made: bool) -> None:
        """Count a phrase that was made; give the slot back if it wasn't."""
        with self.limit_lock:
            if made:
                self.recent_renders[key] = time.time()
            else:
                self.recent_renders.pop(key, None)


class Handler(BaseHTTPRequestHandler):
    server: Proxy

    def log_message(self, *_):  # the default log prints every URL; we print one short line per clip instead
        pass

    def send_clip(self, path: Path, status: str) -> None:
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "audio/wav")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Cache", status)
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, answer: dict) -> None:
        body = json.dumps(answer).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def fail(self, code: int, message: str) -> None:
        body = json.dumps({"error": message}, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        print(f"  {code}  {message}")

    def do_GET(self) -> None:
        url = urllib.parse.urlsplit(self.path)
        index, cache = self.server.index, self.server.cache
        query = urllib.parse.parse_qs(url.query)
        given = query.get("password", [""])[0].encode("utf-8")
        allowed = self.server.password is None or hmac.compare_digest(given, self.server.password.encode("utf-8"))
        if url.path == "/health" and not allowed:  # enough to see that the server is reachable, and nothing more
            return self.send_json({"ok": True})
        if not allowed:
            return self.fail(401, "Wrong or missing password. Add ?password=... from server_password.txt to the address.")
        if url.path == "/health":
            ready = sum((cache.folder / e["file"]).is_file() for e in index["announcements"].values())
            return self.send_json({"ok": True, "announcements": ready, "missing": len(index["announcements"]) - ready,
                               "cached_clips": len(list((cache.folder / "clips").glob("*.wav"))),
                               "live": cache.client is not None})

        named = re.fullmatch(r"/a/([a-z]{2}-[A-Z]{2})/([a-z0-9_]+)\.wav", url.path)
        if named:  # a pre-rendered announcement: always served from disk, works offline
            entry = index["announcements"].get(f"{named[1]}/{named[2]}")
            if not entry:
                return self.fail(404, f"No announcement {named[2]!r} in {named[1]}. Run prerender after editing announcements.json.")
            if not (cache.folder / entry["file"]).is_file():  # deleted by hand, for example
                return self.fallback(named[1], f"the clip for {named[2]} is gone; run prerender to make it again")
            print(f"  hit       {named[1]}/{named[2]}")
            return self.send_clip(cache.folder / entry["file"], "hit")

        if url.path != "/say.wav":
            return self.fail(404, "Use /a/{language}/{name}.wav, /say.wav?lang=..&text=.. or /health")

        # Any text, for messages that change (names, guests, deliveries). Cached after the first time.
        text = " ".join(query.get("text", [""])[0].split())
        language = query.get("lang", ["hi-IN"])[0]
        voice = index["voices"].get(language)
        if not text or not voice:
            return self.fail(400, f"Send text= and a lang= the proxy has a voice for: {', '.join(index['voices'])}")
        if len(text) > self.server.max_chars:
            return self.fail(400, f"Text is {len(text)} characters; the limit is {self.server.max_chars}.")
        try:
            check_tags(text)
        except ValueError as err:
            return self.fail(400, str(err))

        key = cache_key(text, voice, language)
        if not cache.path(key).exists() and not self.server.take_slot(key):
            return self.fallback(language, f"over {self.server.max_new_per_hour} new phrases this hour")
        try:
            path, was_cached = cache.get(text, voice, language)
        except TimbreError as err:  # no internet, API down, or cache-only: say the generic line instead
            self.server.finish(key, made=False)
            return self.fallback(language, str(err))
        except Exception:  # anything else, such as a full disk
            self.server.finish(key, made=False)
            raise
        if not was_cached:
            self.server.finish(key, made=True)
        status = "hit" if was_cached else "miss"
        print(f"  {status:<8}  {language}  {len(text):3d} chars  {text[:44]}")
        self.send_clip(path, status)

    def fallback(self, language: str, reason: str) -> None:
        entry = self.server.index["announcements"].get(f"{language}/fallback")
        if not entry or not (self.server.cache.folder / entry["file"]).is_file():
            return self.fail(503, f"No clip to play ({reason}) and no 'fallback' clip for {language}.")
        print(f"  fallback  {language}  ({reason[:70]})")
        self.send_clip(self.server.cache.folder / entry["file"], "fallback")


def open_proxy(args, host: str, port: int, live: bool, password: str | None = None) -> Proxy:
    index_path = args.cache / "index.json"
    if not index_path.exists():
        raise ValueError(f"{index_path} not found. Run prerender first.")
    index = json.loads(index_path.read_text(encoding="utf-8"))
    client = None
    if live:
        try:
            client = TimbreClient()
        except TimbreError as err:
            print(f"No usable API key ({err}). Serving cached clips only.")
    return Proxy((host, port), Cache(args.cache, client), index, args.max_chars, args.max_new_per_hour, password)


def serve(args) -> None:
    private = args.host in ("127.0.0.1", "localhost")  # only programs on this computer can connect
    if not (args.cache / "index.json").exists():
        raise ValueError(f"{args.cache / 'index.json'} not found. Run prerender first.")
    password = None if private else server_password(args.cache)
    proxy = open_proxy(args, args.host, args.port, live=not args.offline, password=password)
    mode = "live + cache" if proxy.cache.client else "cache only"
    print(f"Serving {len(proxy.index['announcements'])} announcements on http://{args.host}:{args.port} ({mode}). "
          "Ctrl+C to stop.")
    if private:
        print("Only this computer can reach it. For speakers on your Wi-Fi, stop it and add --host 0.0.0.0")
    else:
        print(f"Every address needs the password in {args.cache / 'server_password.txt'}, like this: ...wav?password=...")
        scripts = args.cache / "home_assistant_scripts.yaml"
        if not scripts.exists() or urllib.parse.quote(password, safe="") not in scripts.read_text(encoding="utf-8"):
            print("The Home Assistant scripts don't have this password yet. Run prerender again and paste them in again.")
    try:
        proxy.serve_forever()
    finally:
        print(f"Stopped. Billable characters this session: {proxy.cache.billable}")


def selftest(args) -> None:
    """Start the proxy on a spare local port and call it the way Home Assistant would."""
    proxy = open_proxy(args, "127.0.0.1", 0, live=True)
    threading.Thread(target=proxy.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{proxy.server_address[1]}"
    language = args.language

    def fetch(path: str) -> tuple[str, float]:
        try:
            with urllib.request.urlopen(base + path, timeout=90) as response:
                return response.headers["X-Cache"], seconds(response.read())
        except urllib.error.HTTPError as err:
            raise TimbreError(f"{path} returned {err.code}: {err.read().decode('utf-8', 'replace')}") from None

    say = "/say.wav?" + urllib.parse.urlencode({"lang": language, "text": args.text})
    checks = [("named announcement", f"/a/{language}/doorbell.wav"),
              ("new text, first time", say),
              ("same text again", say)]
    try:
        for label, path in checks:
            status, length = fetch(path)
            print(f"  {label:<22} {status:<8} {length:4.1f} s")
        live_client, proxy.cache.client = proxy.cache.client, None  # pretend the internet is down
        status, length = fetch("/say.wav?" + urllib.parse.urlencode(
            {"lang": language, "text": f"{args.text} ({time.time():.0f})"}))
        proxy.cache.client = live_client
        print(f"  {'internet down':<22} {status:<8} {length:4.1f} s")
    finally:
        proxy.shutdown()
    print(f"Self-test passed against {args.cache}. Billable characters: {proxy.cache.billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)

    p = sub.add_parser("prerender", help="render every announcement once into the cache")
    p.add_argument("--announcements", type=Path, default=HERE / "announcements.json")
    p.add_argument("--cache", type=Path, default=HERE / "cache")
    p.add_argument("--base-url", default="http://homeassistant.local:8765",
                   help="where Home Assistant and your speakers reach this proxy")
    p.add_argument("--media-player", default="media_player.living_room_speaker")

    for name in ("serve", "selftest"):
        s = sub.add_parser(name)
        s.add_argument("--cache", type=Path, default=HERE / "cache")
        s.add_argument("--max-chars", type=int, default=200, help="longest text /say.wav accepts")
        s.add_argument("--max-new-per-hour", type=int, default=30, help="cap on new (billed) phrases per hour")
        if name == "serve":
            s.add_argument("--host", default="127.0.0.1", help="this computer only; 0.0.0.0 lets speakers on your "
                           "Wi-Fi fetch clips, with the password")
            s.add_argument("--port", type=int, default=8765)
            s.add_argument("--offline", action="store_true", help="never call the API; cached clips only")
        else:
            s.add_argument("--language", default="hi-IN")
            s.add_argument("--text", default="आरव स्कूल से घर आ गया है।")
    args = parser.parse_args()
    {"prerender": prerender, "serve": serve, "selftest": selftest}[args.mode](args)


if __name__ == "__main__":
    run(main)
