"""Test the filters, the daily cap, the overlay page and the live Twitch reader. No key, no Twitch account, no internet.

    python check_rules.py

Gnani and Twitch are both pretend here. The pretend Twitch runs on this computer and answers the way Twitch's
developer docs describe, so this shows the code follows the docs. It does not show that it works with the real Twitch.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import io
import json
import os
import tempfile
import threading
import time
import wave
from collections import deque
from pathlib import Path

os.environ["TIMBRE_DRY_RUN"] = "1"

import requests  # noqa: E402

import speak_chat as sc  # noqa: E402
import twitch_live as tw  # noqa: E402

RULES = sc.load_rules(sc.HERE / "chat_rules.json")
FAILED: list[str] = []


def expect(what: str, got, wanted) -> None:
    if got != wanted:
        FAILED.append(what)
        print(f"  FAILED  {what}\n          got    {got!r}\n          wanted {wanted!r}")


def clean(text: str, viewer: str = "some_viewer", emotes=(), **changes) -> str:
    """What would be spoken, or 'skip: why'."""
    try:
        return sc.Cleaner({**RULES, **changes}).clean(viewer, text, list(emotes))[1]
    except sc.Skip as why:
        return f"skip: {why}"


def test_filters() -> None:
    for text, wanted in {
        "bhai kya shot tha": "bhai kya shot tha",
        "nice shot 🔥🔥": "nice shot",
        "GG GG GG GG GG": "GG GG",
        "sooooooo good!!!!!!": "soo good!",
        "buy now buy now buy now buy now": "buy now buy now",
        "look www.spam.example/x now": "look now",
        "join discord.gg/abc": "join",
        "https://clips.example/abc": "skip: nothing left to say (link removed)",
        "<shouting> hello": "hello",
        "<<shouting>> hello": "hello",
        "call 98765 43210 now": "call now",
        "call +91-98765-43210": "call",
        "I have 250 coins": "I have 250 coins",
        "x" * 3 + "qwertyuiopasdfghjklzxcvbnm" + " hi": "hi",
        "!uptime": "skip: bot command",
        "loser": "skip: blocked word",
        "LOOOSER": "skip: blocked word",
        "l0ser": "skip: blocked word",
        "loser!!": "skip: blocked word",
        "@loser99 gg": "skip: blocked word",
        "l.o.s.e.r": "skip: blocked word",
        "l o s e r": "skip: blocked word",
        "lo\u200bser": "skip: blocked word",
        "ｌｏｓｅｒ": "skip: blocked word",
        "l<b>oser": "skip: blocked word",
        "तुम पागल हो": "skip: blocked word",
        "तुम पागल।": "skip: blocked word",  # the Hindi full stop
        "पागल९९": "skip: blocked word",
        "पा\u200dगल": "skip: blocked word",  # an invisible joiner
        "lo\u200dser": "skip: blocked word",
        "free\u200dfollowers": "skip: blocked word",
        "lo\u0336ser": "skip: blocked word",  # a line drawn through the letters
        "lóser": "skip: blocked word",
        "क्या बात है।": "क्या बात है।",
        "closer look": "closer look",  # 'loser' is inside another word here
        "Привет": "skip: letters from another script",
        "l\u043eser": "skip: letters from another script",  # a Cyrillic о
        "🔥🔥🔥": "skip: nothing left to say",
        "कल": "कल",
    }.items():
        expect(f"filter {text!r}", clean(text), wanted)
    expect("emote", clean("LUL nice LUL", emotes=["LUL"]), "nice")
    expect("a sign as the first letter", clean("so $illy", blocked_words=["silly"]), "skip: blocked word")
    expect("extra emote", clean("KEKW nice"), "nice")
    expect("blocked word in a name", clean("hi", viewer="xx_L0ser_xx"), "skip: blocked word in the name")
    expect("ignored viewer", clean("hi", viewer="Nightbot"), "skip: ignored viewer")
    expect("only after a command", clean("hello", only_after="!bolo"), "skip: does not start with !bolo")
    expect("after the command", clean("!bolo hello", only_after="!bolo"), "hello")
    long = clean("word " * 3 + "this is a much longer message that goes on " * 11)
    expect("long message is cut", len(long) <= RULES["max_message_characters"] and not long.endswith(" "), True)
    expect("different Hindi words stay different", sc.squash("कल") == sc.squash("काल"), False)
    for text, wanted in {"भाई मस्त": "Hindi", "bhai mast shot": "Hinglish", "nice shot": "English", "I am here": "English"}.items():
        expect(f"language of {text!r}", sc.pick_language(text)[1], wanted)
    # The longest messages Twitch allows must not slow the filters down.
    for text in ("a." * 250, "ab" * 250, "a b " * 125, "1 " * 250, "<" * 500, "हा" * 250, "a-" * 250, "ab cd ef " * 55):
        start = time.perf_counter()
        clean(text)
        expect(f"filter speed for {text[:8]!r}...", time.perf_counter() - start < 0.5, True)


def queue_with(**changes) -> tuple[sc.ChatQueue, list[str]]:
    log: list[str] = []
    return sc.ChatQueue({**RULES, **changes}, lambda message, status, why: log.append(f"{message['id']} {why}")), log


def msg(number, text: str | None = None, viewer: str | None = None) -> dict:
    letters = "".join(chr(97 + int(d)) for d in str(number))
    return {"id": str(number), "viewer": viewer or f"viewer_{letters}", "text": text or f"message {letters}x"}


def test_queue() -> None:
    q, log = queue_with(max_waiting=3)
    for n in range(1000):  # a raid: 1,000 viewers in one second
        q.add(msg(n), n / 1000)
    expect("a flood fills the queue once", (len(q.waiting), len(log)), (3, 997))
    q, log = queue_with(max_waiting=50)
    q.add(msg(1, "hello friends", "anu"), 0)
    q.add(msg(2, "another one", "anu"), 5)
    q.add(msg(3, "HELLO  friends!!", "ravi"), 6)
    q.add(msg(4, "another one", "anu"), RULES["same_viewer_wait_seconds"] + 1)
    expect("same viewer and same message", log, ["2 same viewer too soon", "3 same message again"])
    q, log = queue_with()
    q.add(msg(1), 0)
    expect("held for the moderators", (q.next(RULES["hold_seconds"] - 0.1), q.next(RULES["hold_seconds"])["message"]["id"]), (None, "1"))
    q.add(msg(2), 10)
    expect("too old", (q.next(11 + RULES["max_wait_seconds"]), log), (None, ["2 waited too long"]))
    q, log = queue_with()
    for n in (1, 2, 3):
        q.add({**msg(n), "viewer_id": f"id{n}"}, 0)
    q.delete(1, message_id="1")
    q.delete(1, viewer_id="id2")
    expect("deleted messages leave the queue", [i["message"]["id"] for i in q.waiting], ["3"])
    q.delete(1, everything=True)
    expect("cleared chat", len(q.waiting), 0)


def test_cap(folder: Path) -> None:
    path, day = folder / "count.json", [dt.date(2026, 12, 30)]
    cap = sc.DailyCap(path, 100, lambda: day[0])
    expect("under and over the cap", (cap.take(60), cap.take(41), cap.take(40), cap.take(1)), (True, False, True, False))
    expect("a restart keeps the count", sc.DailyCap(path, 100, lambda: day[0]).used, 100)
    one, two = (sc.DailyCap(folder / "both.json", 100, lambda: day[0]) for _ in range(2))
    expect("two copies share one cap", (one.take(60), two.take(60), two.take(40), one.take(1)), (True, False, True, False))
    day[0] = dt.date(2026, 12, 31)
    expect("a new day starts again", cap.take(10) and cap.used, 10)
    path.write_text("{", encoding="utf-8")
    try:
        sc.DailyCap(path, 100)
        expect("a damaged count file stops the program", "no error", "error")
    except ValueError:
        pass


class PretendTimbre:
    def __init__(self, seconds: float = 0.05, error: str = ""):
        self.sent, self.seconds, self.error = [], seconds, error

    def synthesize(self, text, **_) -> bytes:
        self.sent.append(text)
        if self.error:
            raise sc.TimbreError(self.error)
        out = io.BytesIO()
        with wave.open(out, "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(sc.RATE)
            w.writeframes(b"\0\0" * int(sc.RATE * self.seconds))
        return out.getvalue()


class Page:
    """Stands in for OBS: listens on /events and keeps what it is sent."""

    def __init__(self, overlay: sc.Overlay):
        self.got: list[dict] = []
        self.response = requests.get(overlay.url + "/events", stream=True, timeout=10)
        threading.Thread(target=self.listen, daemon=True).start()
        wait_for(lambda: overlay.open_pages())

    def listen(self) -> None:
        with contextlib.suppress(Exception):
            for line in self.response.iter_lines(chunk_size=1):
                if line.startswith(b"data: "):
                    self.got.append(json.loads(line[6:]))


def wait_for(check, seconds: float = 5) -> bool:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(0.01)
    return False


def live(events, timbre, cap: int = 5000, page: bool = True, **changes):
    """Run events through LiveReader and a real overlay server on this computer."""
    overlay = sc.Overlay(0)
    listener = Page(overlay) if page else None
    reader = sc.LiveReader({**RULES, "hold_seconds": 0, **changes}, sc.DailyCap(None, cap), timbre, overlay)
    error = None
    try:
        reader.run(events)
        time.sleep(0.05)
    except Exception as err:
        error = err
    finally:
        overlay.close()
    return reader, listener, error


def test_live() -> None:
    timbre = PretendTimbre()
    _, page, _ = live([msg(1, "<img src=x> hello"), msg(2)], timbre)
    expect("played in order", [m["text"] for m in page.got], ["hello", "message cx"])
    timbre = PretendTimbre()
    live([msg(1), msg(2)], timbre, page=False)
    expect("nothing is sent with no page open", timbre.sent, [])
    timbre = PretendTimbre()
    live([msg(n) for n in range(4)], timbre, cap=60)
    expect("the cap stops requests", (len(timbre.sent), sum(map(len, timbre.sent)) <= 60), (2, True))
    timbre = PretendTimbre(error="Timbre API returned 401: no")
    expect("a wrong key stops at once", (bool(live([msg(1), msg(2)], timbre)[2]), len(timbre.sent)), (True, 1))
    timbre = PretendTimbre(error="empty audio on all 4 tries")
    expect("three failures in a row stop it", (bool(live([msg(n) for n in range(4)], timbre)[2]), len(timbre.sent)), (True, 3))

    def deleted_while_playing():
        yield msg(1)
        wait_for(lambda: timbre.sent)
        time.sleep(0.2)
        yield {"delete": "1"}

    timbre, start = PretendTimbre(seconds=8), time.monotonic()
    _, page, _ = live(deleted_while_playing(), timbre)
    expect("a deleted message stops playing", (page.got[-1], time.monotonic() - start < 4), ({"stop": 1}, True))


def test_overlay() -> None:
    overlay = sc.Overlay(0)
    try:
        number = overlay.play("a", "b", b"RIFFxx")
        port = overlay.server.server_address[1]
        status = lambda path, **headers: requests.get(overlay.url + path, headers=headers, timeout=5).status_code  # noqa: E731
        expect("overlay addresses", [status(p) for p in ("/", f"/clip/{number}", "/clip/99", "/.env", "/../.env", "/clip/../.env")],
               [200, 200, 404, 404, 404, 404])
        expect("another site's name is refused", (status("/", Host="evil.example"), status("/", Host=f"localhost:{port}")), (403, 200))
        expect("only this computer can reach it", overlay.server.server_address[0], "127.0.0.1")
        for n in range(50):
            overlay.play("a", str(n), b"x")
        expect("old clips are dropped", len(overlay.clips), sc.CLIPS_KEPT)
        page = (sc.HERE / "overlay.html").read_text(encoding="utf-8")
        expect("the page never treats chat as HTML", any(f"{w} =" in page or f"{w}(" in page for w in ("innerHTML", "insertAdjacentHTML", "document.write")), False)
    finally:
        overlay.close()


# ---------------------------------------------------------------------------
# A pretend Twitch: sign-in and subscriptions by swapped requests.request, chat over a real local WebSocket
# ---------------------------------------------------------------------------
class Answer:
    def __init__(self, status: int, data: dict):
        self.status_code, self.data = status, data

    def json(self) -> dict:
        return self.data


class PretendTwitch:
    def __init__(self, scripts: list[list]):
        """scripts: for each connection, the messages to send after the welcome. The connection then closes."""
        from websockets.sync.server import serve

        self.scripts, self.calls, self.polls, self.valid, self.connections = deque(scripts), [], 0, "token-1", 0
        self.server = serve(self.talk, "127.0.0.1", 0)
        self.url = f"ws://127.0.0.1:{self.server.socket.getsockname()[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def talk(self, socket) -> None:
        self.connections += 1
        session = f"session-{self.connections}"
        script = self.scripts.popleft() if self.scripts else []
        socket.send(json.dumps({"metadata": {"message_id": f"w{self.connections}", "message_type": "session_welcome"},
                                "payload": {"session": {"id": session, "keepalive_timeout_seconds": 10}}}))
        if self.connections > 1 and script[:1] == ["moved"]:
            script = script[1:]  # a moved connection keeps its subscriptions
        else:
            wait_for(lambda: sum(c[1] == tw.API_URL and c[3]["transport"]["session_id"] == session and c[4] == 202
                                 for c in self.calls) == len(tw.EVENTS))
        for message in script:
            socket.send(json.dumps(message))
            if message["metadata"]["message_type"] == "session_reconnect":
                with contextlib.suppress(Exception):
                    socket.recv(timeout=5)  # stays open until the reader closes it

    def request(self, method, url, timeout=None, data=None, json=None, headers=None):
        status, answer = self.answer(url, data, headers)
        self.calls.append((method, url, data, json, status))
        return Answer(status, answer)

    def answer(self, url, data, headers) -> tuple[int, dict]:
        if url.endswith("/device"):
            return 200, {"device_code": "dc", "user_code": "ABCD", "verification_uri": "https://www.twitch.tv/activate", "interval": 0, "expires_in": 60}
        if url.endswith("/token") and data["grant_type"] == "refresh_token":
            self.valid = "token-2"
            return 200, {"access_token": "token-2", "refresh_token": "refresh-2"}
        if url.endswith("/token"):
            self.polls += 1
            return (400, {"message": "authorization_pending"}) if self.polls < 3 else (200, {"access_token": "token-1", "refresh_token": "refresh-1"})
        good = headers["Authorization"].split()[1] == self.valid
        if url.endswith("/validate"):
            return (200, {"login": "ira_plays", "user_id": "42", "scopes": [tw.SCOPE]}) if good else (401, {})
        return (202, {}) if good else (401, {})


def note(number, kind: str, **event) -> dict:
    return {"metadata": {"message_id": f"n{number}", "message_type": "notification"},
            "payload": {"subscription": {"type": kind}, "event": event}}


def chat(number, *fragments, **more) -> dict:
    pieces = [{"type": "text", "text": f} if isinstance(f, str) else f for f in fragments]
    return note(number, "channel.chat.message", broadcaster_user_id="42", chatter_user_id="7", chatter_user_name="Anu",
                message_id=f"m{number}", message={"text": "".join(p["text"] for p in pieces), "fragments": pieces}, **more)


def test_twitch() -> str:
    move = {"metadata": {"message_id": "r1", "message_type": "session_reconnect"}, "payload": {"session": {"reconnect_url": "MOVE"}}}
    revoked = {"metadata": {"message_id": "x1", "message_type": "revocation"}, "payload": {"subscription": {"status": "authorization_revoked"}}}
    first = [
        chat(1, "bhai ", {"type": "emote", "text": "Kappa"}, " mast"),
        chat(1, "sent twice"),
        {"metadata": {"message_id": "k1", "message_type": "session_keepalive"}, "payload": {}},
        chat(2, "from another channel", source_broadcaster_user_id="99"),
        note(3, "channel.chat.message_delete", message_id="m1"),
        note(4, "channel.chat.clear_user_messages", target_user_id="7"),
        note(5, "channel.chat.clear"),
        move,
    ]
    twitch = PretendTwitch([first, ["moved", chat(6, "after the move")], [chat(7, "after a drop"), revoked]])
    move["payload"]["session"]["reconnect_url"] = twitch.url
    real = requests.request, tw.SOCKET_URL, tw.trusted
    requests.request, tw.SOCKET_URL = twitch.request, twitch.url
    printed = io.StringIO()
    os.environ["TWITCH_CLIENT_ID"] = "client-1"
    try:
        expect("only Twitch's own addresses are followed",
               [tw.trusted(u) for u in ("wss://eventsub.wss.twitch.tv/ws?id=1", "wss://twitch.tv.evil.example/ws", "ws://eventsub.wss.twitch.tv/ws")],
               [True, False, False])
        tw.trusted = lambda url: url == twitch.url  # the pretend Twitch is on this computer
        with contextlib.redirect_stdout(printed):
            login = tw.log_in(sleep=lambda _: None)
            twitch.valid = "expired"  # the first subscription gets a 401, so the token is renewed
            events, error = [], ""
            try:
                for event in tw.read_chat(login, sleep=lambda _: None):
                    events.append(event)
            except tw.TwitchError as err:
                error = str(err)
        expect("signed in after waiting", (login.name, twitch.polls), ("ira_plays", 3))
        expect("live events", events, [
            {"id": "m1", "viewer": "Anu", "viewer_id": "7", "text": "bhai   mast"},
            {"delete": "m1"}, {"clear_viewer": "7"}, {"clear": True},
            {"id": "m6", "viewer": "Anu", "viewer_id": "7", "text": "after the move"},
            {"id": "m7", "viewer": "Anu", "viewer_id": "7", "text": "after a drop"}])
        expect("a stopped permission ends the program", "authorization_revoked" in error, True)
        asked = [c for c in twitch.calls if c[1] == tw.API_URL and c[4] == 202]
        expect("asked twice, not after the move", [c[3]["type"] for c in asked], list(tw.EVENTS) * 2)
        expect("reads only the streamer's own channel", {json.dumps(c[3]["condition"]) for c in asked}, {'{"broadcaster_user_id": "42", "user_id": "42"}'})
        expect("no token is printed", any(t in printed.getvalue() for t in ("token-", "refresh-")), False)
    finally:
        requests.request, tw.SOCKET_URL, tw.trusted = real
        twitch.server.shutdown()
        os.environ.pop("TWITCH_CLIENT_ID")


def main() -> None:
    sc.CLIP_GAP = 0.01
    with tempfile.TemporaryDirectory() as folder:
        for name, test in (("filters", test_filters), ("queue", test_queue), ("daily cap", lambda: test_cap(Path(folder))),
                           ("live reader", test_live), ("overlay page", test_overlay), ("pretend Twitch", test_twitch)):
            before, quiet = len(FAILED), io.StringIO()
            with contextlib.redirect_stdout(quiet):
                test()
            print("".join(line + "\n" for line in quiet.getvalue().splitlines() if line.startswith(("  FAILED", "          "))), end="")
            print(f"  {name:<16} {'ok' if len(FAILED) == before else 'FAILED'}", flush=True)
    if FAILED:
        raise SystemExit(f"{len(FAILED)} check(s) failed.")
    print("All checks passed.")


if __name__ == "__main__":
    main()
