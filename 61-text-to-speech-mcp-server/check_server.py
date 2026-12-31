"""Check the server's rules and its real connection, for free. Nothing is sent to Gnani and nothing is played.

    python check_server.py

The last checks start the server as a separate program and talk to it over MCP, exactly as an AI app does.
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

os.environ["TIMBRE_DRY_RUN"] = "1"
os.environ["GNANI_API_KEY"] = "vach_dry_run_key"

import requests

import dry_run
import speech_server as s

HERE = Path(__file__).resolve().parent
SETTINGS = s.load_settings(HERE / "voice_settings.json")
failed: list[str] = []


def check(name: str, ok: bool, detail: object = "") -> None:
    print(f"  {'ok  ' if ok else 'FAIL'}  {name}" + ("" if ok else f"  -> {detail}"))
    if not ok:
        failed.append(name)


def error(work, *args) -> str:
    try:
        return f"no error, gave {work(*args)!r}"
    except (ValueError, s.TimbreError) as err:
        return str(err)


def same(name: str, got: object, want: object) -> None:
    check(name, got == want, got)


def refuses(name: str, words: str, work, *args) -> None:
    message = error(work, *args)
    check(name, words in message and not message.startswith("no error"), message)


def check_words() -> None:
    print("Text")
    same("marks an AI writes for the eye are dropped", s.clean("## Menu\n- **Dal** tadka\n- _Rice_ 🍚"), "Menu. Dal tadka. Rice")
    same("Hindi lines end with a danda", s.clean("दाल\nचावल"), "दाल। चावल")
    same("a link keeps its words", s.clean("See [the menu](https://example.com)."), "See the menu.")
    same("sums, codes and degrees are left alone", s.clean("5*3 is 15, 2^10, 2**10 and 3**2, __init__, snake_case, 25°C, ₹40"),
         "5*3 is 15, 2^10, 2**10 and 3**2, __init__, snake_case, 25°C, ₹40")
    same("tabs, old line ends and one-letter degrees", s.clean("Dal\tRice\rRoti 25℃"), "Dal Rice. Roti 25°C")
    same("joiners inside Indian letters stay", s.clean("क्\u200dष"), "क्\u200dष")
    same("a drawn-out word is not a web address", s.clean("Awww...so cute"), "Awww...so cute")
    refuses("a bare web address", "web address", s.clean, "Go to www.example.com")
    refuses("a code block", "code block", s.clean, "```\nx\n```")

    def text(words: str, language: str = "hi-IN") -> str:
        return s.check_text(words, language, SETTINGS)

    same("English words inside Hindi are fine", text("कल का order तैयार है"), "कल का order तैयार है")
    same("Marathi uses the same script as Hindi", text("जेवण तयार आहे", "mr-IN"), "जेवण तयार आहे")
    same("numbers alone can be said", text("1, 2, 3"), "1, 2, 3")
    same("less than and more than are not a tag", text("If 5 < 10 and 12 > 3, yes.", "en-IN"), "If 5 < 10 and 12 > 3, yes.")
    same("signs that count as letters", text("It\u02bcs 5 µg, 25º", "en-IN"), "It\u02bcs 5 µg, 25º")
    refuses("Hindi in English letters", "Devanagari", text, "Kal ka order bata dein")
    refuses("Tamil text marked as Hindi", "ta-IN", text, "வணக்கம்")
    refuses("Hindi text marked as English", "hi-IN or mr-IN", text, "नमस्ते", "en-IN")
    refuses("two languages in one request", "one language", text, "नमस्ते வணக்கம்")
    refuses("a script the voices don't read", "can't be read aloud: Oriya", text, "ନମସ୍କାର")
    refuses("nothing to say", "no words", text, " ... 🙂")
    refuses("only a tag", "no words", text, "<pauses>")
    refuses("an unknown tag", "Unknown audio tag(s): Chuckle", text, "<Chuckle> नमस्ते")
    refuses("a text over the limit", "601 characters", text, "क" * 601)
    start = time.monotonic()
    for junk in ("\n", "[", "*", "_", "<", "- "):
        error(text, junk * (s.MAX_RAW // len(junk)))
        error(text, junk * 1_000_000)
    check("huge text is refused quickly", time.monotonic() - start < 5, time.monotonic() - start)


def check_names() -> None:
    print("File names")
    same(".wav is added once", s.check_file_name(" menu_hindi.wav "), "menu_hindi")
    for bad in ("../menu", "a/b", "a\\b", "C:menu", "", ".env", "con", "NUL.wav", "मेन्यू", "a" * 61, "a\nb", "menu."):
        refuses(f"{bad[:12]!r}", "can't be used as file_name", s.check_file_name, bad)


def check_settings(folder: Path) -> None:
    print("Settings")
    for name, change, words in (
        ("a misspelled voice", {"voices": {**SETTINGS["voices"], "hi-IN": "kalpana"}}, "is not a voice"),
        ("a missing language", {"voices": {"hi-IN": "Kalpana"}}, "needs one line for each"),
        ("a speed between two steps", {"speed": 1.1}, "must be one of"),
        ("speed as true", {"speed": True}, "must be one of"),
        ("a limit of 0", {"daily_character_cap": 0}, "whole number"),
        ("a limit in quotes", {"daily_character_cap": "5000"}, "whole number"),
        ("a longer request than Timbre takes", {"max_characters_per_request": 2049}, "from 1 to 2048"),
        ("a misspelled setting", {"dayly_cap": 5}, "is not a setting"),
    ):
        path = folder / "settings.json"
        path.write_text(json.dumps({**SETTINGS, **change}), encoding="utf-8")
        refuses(name, words, s.load_settings, path)
    path.write_text(json.dumps(SETTINGS), encoding="utf-8-sig")
    same("a file saved with a byte order mark still loads", s.load_settings(path), SETTINGS)


def check_limits(folder: Path) -> None:
    print("Limits and files")
    requests.post = dry_run.fake_post
    speech = s.Speech({**SETTINGS, "daily_character_cap": 20}, folder / "cap", None)
    first = speech.make("नमस्ते", "hi-IN", None, "hello")
    check("the answer says what is left", "14 left today" in first, first)
    check("a second file gets a new name", "hello_2.wav" in speech.make("नमस्ते", "hi-IN", None, "hello"))
    sent = len(dry_run.LOG)
    refuses("the daily limit", "8 of today's 20 are left", speech.make, "नमस्ते दोस्तो", "hi-IN", None, "more")
    refuses("an unknown voice", "is not a voice here", speech.make, "नमस्ते", "hi-IN", "Priya", "x")
    same("a refused request is never sent", len(dry_run.LOG), sent)
    same("a second copy of the server sees the same count", s.Speech(SETTINGS, folder / "cap", None).cap.used(), 12)
    speech.cap.path.write_text(json.dumps({"day": "2020-01-01", "characters": 20}), encoding="utf-8")
    same("the count starts again the next day", speech.cap.used(), 0)
    speech.cap.path.write_text("broken", encoding="utf-8")
    refuses("a damaged count stops spending", "can't be read", speech.make, "नमस्ते", "hi-IN", None, "x")

    speech = s.Speech({**SETTINGS, "daily_character_cap": 30}, folder / "many", None)
    answers: list[str] = []
    threads = [threading.Thread(target=lambda: answers.append(error(speech.make, "नमस्ते", "hi-IN", None, "a"))) for _ in range(12)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    same("12 requests at once can't pass the limit", (sum("no error" in a for a in answers), speech.cap.used()), (5, 30))


def check_player() -> None:
    print("Speaker")
    playing, go = threading.Event(), threading.Event()
    heard: list[bytes] = []

    class Quiet(s.Player):
        def _play(self, audio: bytes) -> None:
            heard.append(audio)
            playing.set()
            go.wait(5)

    player = Quiet()
    for clip in (b"1", b"2", b"3"):
        player.play(clip, player.round)
    playing.wait(5)
    asked = player.round
    player.stop()
    go.set()
    check("a clip that was still being made when the user said stop", not player.play(b"late", asked))
    player.play(b"4", player.round)
    player.wait()
    same("stop skips what was waiting, and later clips still play", heard, [b"1", b"4"])

    class Broken(s.Player):
        def _play(self, audio: bytes) -> None:
            heard.append(audio)
            raise RuntimeError("no sound device")

    heard.clear()
    player = Broken()
    player.play(b"1", 0)
    player.play(b"2", 0)
    player.wait()
    same("a clip that can't be played doesn't end the voice", heard, [b"1", b"2"])
    speech = s.Speech(SETTINGS, Path("unused"), None)
    refuses("speaking with the sound switched off", "Use save_speech", speech.make, "नमस्ते", "hi-IN", None, None)


def check_two_copies(folder: Path) -> None:
    """Two AI apps, so two copies of the server as separate programs, with one limit and one folder."""
    print("Two copies of the server")
    code = ("import json,sys,pathlib; sys.path.insert(0, sys.argv[1]); import check_server as c; c.requests.post = c.dry_run.fake_post\n"
            "speech = c.s.Speech({**c.SETTINGS, 'daily_character_cap': 120}, pathlib.Path(sys.argv[2]), None)\n"
            "print(json.dumps([c.error(speech.make, 'नमस्ते', 'hi-IN', None, 'same') for _ in range(15)]))")
    copies = [subprocess.Popen([sys.executable, "-c", code, str(HERE), str(folder / "shared")], stdout=subprocess.PIPE,
                               encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"}) for _ in range(2)]
    answers = [a for copy in copies for a in json.loads(copy.communicate(timeout=60)[0])]
    made = sum("Saved" in a for a in answers)
    files = len(list((folder / "shared" / "speech").glob("*.wav")))
    same("30 requests, and exactly 20 fit the limit", (made, files), (20, 20))
    check("the others are told about the limit", sum("of today's 120 are left" in a for a in answers) == 10, set(answers))


async def check_connection(folder: Path) -> None:
    print("Connection, as an AI app makes it")
    from mcp import Client, StdioServerParameters

    out = folder / "app"
    server = StdioServerParameters(command=sys.executable, cwd=str(folder),
                                   args=[str(HERE / "dry_run.py"), str(HERE / "speech_server.py"), "serve", "--out", str(out)])
    async with Client(server) as app:
        tools = {t.name: t for t in (await app.list_tools()).tools}
        check("the four tools are there", {"list_voices", "save_speech", "speak_aloud", "stop_speaking"} <= set(tools), list(tools))
        same("the languages are a fixed list", tools["save_speech"].input_schema["properties"]["language"]["enum"], list(s.LANGUAGES))
        same("voice can be left out", sorted(tools["save_speech"].input_schema["required"]), ["file_name", "language", "text"])

        async def call(tool: str, **arguments) -> tuple[bool, str]:
            result = await app.call_tool(tool, arguments)
            return bool(result.is_error), result.content[0].text

        bad, text = await call("save_speech", text="नमस्ते", language="hi-IN", file_name="hello")
        check("a file is made", not bad and (out / "speech" / "hello.wav").exists(), text)
        bad, text = await call("save_speech", text="Namaste ji", language="hi-IN", file_name="hello")
        check("a refusal reaches the AI in plain words", bad and "Devanagari" in text, text)
        bad, text = await call("speak_aloud", text="Hello", language="fr-FR")
        check("a language that isn't on the list is refused", bad, text)
        bad, text = await call("list_voices")
        check("the server still works after refusals", not bad and "Left today: 4994" in text, text)
        check("the key is never in an answer", "vach_" not in text)


async def check_cancel(folder: Path) -> None:
    """An app that gives up on requests that are still waiting must not pay for them."""
    print("Requests the app cancels")
    import anyio
    from mcp import Client

    def slow_post(*args, **more):
        time.sleep(0.5)
        return dry_run.fake_post(*args, **more)

    requests.post, sent = slow_post, len(dry_run.LOG)
    speech = s.Speech(SETTINGS, folder / "cancel", None)
    async with Client(s.build_server(speech)) as app:
        with anyio.move_on_after(0.2):
            async with anyio.create_task_group() as group:
                for _ in range(5):
                    group.start_soon(app.call_tool, "save_speech", {"text": "नमस्ते", "language": "hi-IN", "file_name": "a"})
        await anyio.sleep(1.2)
    requests.post = dry_run.fake_post
    same("only the one that had started is sent", len(dry_run.LOG) - sent, 1)


def check_older_apps(folder: Path) -> None:
    """The connection as plain lines of JSON, the way apps with an older MCP version open it."""
    print("Connection from an older app")
    hello = {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "old-app", "version": "1"}}
    speak = {"name": "speak_aloud", "arguments": {"text": "नमस्ते", "language": "hi-IN"}}
    messages = [{"id": 1, "method": "initialize", "params": hello}, {"method": "notifications/initialized"},
                {"id": 2, "method": "tools/call", "params": speak}]
    server = subprocess.Popen([sys.executable, str(HERE / "dry_run.py"), str(HERE / "speech_server.py"), "serve",
                               "--out", str(folder / "old")], cwd=folder, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, encoding="utf-8")
    answers = []
    for message in messages:
        server.stdin.write(json.dumps({"jsonrpc": "2.0", **message}, ensure_ascii=False) + "\n")
        server.stdin.flush()
        if "id" in message:
            answers.append(json.loads(server.stdout.readline()))
    server.stdin.close()
    rest = server.stdout.read()
    server.wait(20)
    same("the same version is agreed", answers[0].get("result", {}).get("protocolVersion"), "2025-06-18")
    check("a tool works", "6 characters used" in json.dumps(answers[1]), answers[1])
    same("nothing but messages on the normal output", rest, "")


def main() -> None:
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        check_words()
        check_names()
        check_settings(folder)
        check_limits(folder)
        check_player()
        check_two_copies(folder)
        asyncio.run(check_cancel(folder))
        asyncio.run(check_connection(folder))
        check_older_apps(folder)
    if failed:
        sys.exit(f"{len(failed)} check(s) failed: {', '.join(failed)}")
    print("All checks passed.")


if __name__ == "__main__":
    main()
