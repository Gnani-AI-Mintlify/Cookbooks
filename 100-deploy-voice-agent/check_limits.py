"""Check that every limit of the voice agent really stops what it should. No key is used and nothing is sent to Gnani.

Check your copy on this computer, after every change:
    python3 check_limits.py

Check your agent after it is online (it uses none of your allowance, because it never gives a right code):
    python3 check_limits.py --url https://my-agent.example.com

The first command starts the real server from voice_server.py with its public settings, but only on this computer,
with a pretend Gnani behind it, and plays visitors who break the rules.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import contextlib
import datetime as dt
import io
import json
import os
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urlparse

os.environ["TIMBRE_DRY_RUN"] = "1"
KEY = "vach_dry_run_key"
os.environ["GNANI_API_KEY"] = KEY  # a pretend key, so your own can't be used here

import requests  # noqa: E402
from aiohttp import ClientError, ClientSession, ClientTimeout, WSMsgType, web  # noqa: E402

import voice_server as vs  # noqa: E402

HOST, ORIGIN = "agent.example.com", "https://agent.example.com"
RAVI, MEENA, ARUN = "ravi-code-aaaa-1111", "meena-code-bbbb-2222", "arun-code-cccc-3333"
CODES = f"ravi:{RAVI},meena:{MEENA},arun:{ARUN}"
SPOKEN, ANSWER, SERVICE_TEXT = "मेरा गुप्त सवाल", "यह गुप्त जवाब है।", "private text from the service"
SENT: list[str] = []      # requests that would have gone to Gnani
SOUND_SECONDS: list[float] = []
BROKEN: set[str] = set()  # services that fail now
RESULTS: list[bool] = []
QUESTION = b"\x10\x01" * 16000  # one second of sound at 16,000 samples a second

vs.HELLO_S, vs.IDLE_S, vs.FINISH_S = 1.0, 1.5, 3  # shorter waits than the real ones, so the checks take seconds


def report(name: str, good: bool, seen: object = "") -> None:
    RESULTS.append(bool(good))
    print(f"  {'ok    ' if good else 'FAILED'}  {name}" + ("" if good else f"   (got: {seen})"), file=sys.__stdout__, flush=True)


# ---------------------------------------------------------------------------
# A pretend Gnani, and a pretend visitor
# ---------------------------------------------------------------------------
class Answer:
    def __init__(self, status: int, payload: dict | None = None, lines: tuple = ()):
        self.status_code, self.payload, self.lines, self.text = status, payload, lines, SERVICE_TEXT

    def json(self) -> dict:
        return self.payload

    def iter_lines(self, decode_unicode: bool = False):
        for line in self.lines:
            time.sleep(0.03)
            yield line

    def close(self) -> None:
        pass


def pretend_post(url, files=None, **_):
    service = "prisma" if "/stt/" in url else "timbre"
    SENT.append(service)
    if "silence" in BROKEN and service == "timbre":
        return Answer(200, lines=("event: complete", 'data: {"audio": "", "is_final": true}'))
    if service in BROKEN:
        return Answer(400)
    if service == "prisma":
        SOUND_SECONDS.append((len(files["audio_file"][1]) - 44) / 32000)
        return Answer(200, {"transcript": SPOKEN})
    sound = base64.b64encode(b"\x01\x00" * 2400).decode()
    return Answer(200, lines=("event: chunk", f'data: {{"audio": "{sound}"}}', "event: complete", 'data: {"audio": "", "is_final": true}'))


class PretendEvon:
    def answer(self, history, question):
        SENT.append("evon")
        time.sleep(0.3)
        return ANSWER


requests.post = pretend_post
vs.quiet_libraries()


@contextlib.asynccontextmanager
async def server(usage_file: Path | None = None, **changes):
    """The real server with its public settings, on a free port of this computer."""
    agent = vs.load_agent(vs.HERE / "agent.json")
    agent["limits"] = {"answers_per_day": 50, "calls_at_once": 2, "minutes_per_call": 1, "calls_per_visitor_per_hour": 50} | changes
    os.environ.update(ACCESS_CODES=CODES, ALLOWED_HOST=HOST, USAGE_FILE=str(usage_file or ""), OPEN_UNTIL="")
    desk = vs.Desk(vs.Settings(agent, public=True, port=0), PretendEvon())
    vs.SECRETS.update({KEY, RAVI, MEENA, ARUN})
    runner = web.AppRunner(vs.build_app(desk), access_log=None, shutdown_timeout=1)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", 0).start()
    desk.runner, desk.url = runner, f"http://127.0.0.1:{runner.addresses[0][1]}"
    try:
        yield desk
    finally:
        await runner.cleanup()


class Visitor:
    """One pretend browser."""

    def __init__(self, desk, session: ClientSession):
        self.desk, self.session, self.ws, self.seen = desk, session, None, []

    async def call(self, code: str) -> dict:
        self.ws = await self.session.ws_connect(self.desk.url + "/talk", origin=ORIGIN, headers={"Host": HOST})
        await self.ws.send_json({"type": "hello", "code": code})
        return await self.until("ready", "refused")

    async def until(self, *kinds: str) -> dict:
        """Read until one of these events. A closed line counts as {"type": "closed"}."""
        while True:
            message = await asyncio.wait_for(self.ws.receive(), 25)
            if message.type == WSMsgType.TEXT:
                self.seen.append(event := json.loads(message.data))
                if event["type"] in (*kinds, "ended"):
                    return event
            elif message.type != WSMsgType.BINARY:
                return {"type": "closed", "message": "", "code": self.ws.close_code}

    async def ask(self, sound: bytes = QUESTION, sent: bool = True) -> dict:
        await self.ws.send_json({"type": "speech", "rate": 16000})
        for i in range(0, len(sound), 32000):
            await self.ws.send_bytes(sound[i:i + 32000])
        if sent:
            await self.ws.send_json({"type": "sent"})
        return await self.until("listen", "problem")


async def talking(desk, session, code: str) -> Visitor:
    """A visitor who is in a call, after the greeting."""
    visitor = Visitor(desk, session)
    first = await visitor.call(code)
    assert first["type"] == "ready", first
    await visitor.until("listen")
    return visitor


async def status(session, url: str, **headers) -> int:
    async with session.get(url, headers=headers) as answer:
        return answer.status


# ---------------------------------------------------------------------------
# The checks
# ---------------------------------------------------------------------------
async def check_the_door(session) -> None:
    async with server() as desk:
        before = len(SENT)
        good = {"Host": HOST}
        report("the health check answers without a code or a known address", await status(session, desk.url + "/health", Host="10.0.0.7") == 200)
        async with session.get(desk.url + "/", headers=good) as page:
            text, headers = await page.text(), str(page.headers)
            report("the page opens at its own address", page.status == 200, page.status)
        report("the page holds no key and no access code", not any(s in text + headers for s in (KEY, RAVI, MEENA, ARUN)))
        report("the page can't be put inside another site", "frame-ancestors 'none'" in headers)
        report("another Host is refused", await status(session, desk.url + "/", Host="other.example.com") == 403)
        report("no other file can be opened", {await status(session, desk.url + path, **good) for path in
               ("/.env", "/agent.json", "/voice_server.py", "/../.env", "/%2e%2e/.env")} == {404})
        upgrade = {"Upgrade": "websocket", "Connection": "Upgrade", "Sec-WebSocket-Version": "13", "Sec-WebSocket-Key": "AAAAAAAAAAAAAAAAAAAAAA=="}
        for name, origin in (("another website", "https://other.example.com"), ("plain http", f"http://{HOST}"), ("no Origin", None)):
            extra = {"Origin": origin} if origin else {}
            code = await status(session, desk.url + "/talk", **good, **upgrade, **extra)
            report(f"a call from {name} is refused", code == 403, code)
        for name, code in (("a wrong code", "ravi-code-aaaa-1112"), ("an empty code", ""), ("a name instead of a code", "ravi")):
            started = time.monotonic()
            event = await Visitor(desk, session).call(code)
            report(f"{name} is refused, after a wait", event["type"] == "refused" and time.monotonic() - started >= 0.9, event)
        silent = Visitor(desk, session)
        silent.ws = await session.ws_connect(desk.url + "/talk", origin=ORIGIN, headers=good)
        event = await silent.until()
        report("a visitor who gives no code is cut off", event["type"] == "closed", event)
        crowd = [await session.ws_connect(desk.url + "/talk", origin=ORIGIN, headers=good) for _ in range(vs.MAX_WAITING)]
        code = await status(session, desk.url + "/talk", **good, **upgrade, Origin=ORIGIN)
        report(f"visitor {vs.MAX_WAITING + 1} at the door has to come back later", code == 503, code)
        await asyncio.gather(*(ws.close() for ws in crowd))
        report("nothing was sent to Gnani before a right code", len(SENT) == before, len(SENT) - before)


async def check_calls(session) -> None:
    async with server(calls_at_once=2) as desk:
        ravi, second = await talking(desk, session, RAVI), Visitor(desk, session)
        report("the right code lets a visitor in, and the agent greets", ravi.seen[1]["type"] == "say", ravi.seen)
        event = await second.call(RAVI)
        report("the same code can't be used in two calls at once", "already in use" in event["message"], event)
        meena = await talking(desk, session, MEENA)
        event = await Visitor(desk, session).call(ARUN)
        report("a third call is refused when two are open", "busy" in event["message"], event)
        await meena.ws.close()
        await asyncio.sleep(0.3)
        event = await Visitor(desk, session).call(ARUN)
        report("a place is free again after a call ends", event["type"] == "ready", event)
    async with server(calls_per_visitor_per_hour=2) as desk:
        for _ in range(2):
            visitor = await talking(desk, session, RAVI)
            await visitor.ws.close()
            await asyncio.sleep(0.2)
        event = await Visitor(desk, session).call(RAVI)
        report("a third call within the hour is refused when two are allowed", "too many calls" in event["message"], event)
        event = await Visitor(desk, session).call(MEENA)
        report("another visitor can still call", event["type"] == "ready", event)
        desk.allowance.calls["ravi"] = [t - 3601 for t in desk.allowance.calls["ravi"]]
        event = await Visitor(desk, session).call(RAVI)
        report("an hour later the visitor can call again", event["type"] == "ready", event)


async def check_one_call(session) -> None:
    async with server(minutes_per_call=1) as desk:
        desk.settings.limits["minutes_per_call"] = 0.05  # 3 seconds instead of a minute
        visitor, started = await talking(desk, session, RAVI), time.monotonic()
        while (event := await visitor.ask())["type"] == "listen":
            pass
        report("a call ends when its minutes are over", "minutes of this call are over" in event.get("message", "") and time.monotonic() - started < 4, event)
    async with server(calls_at_once=3) as desk:
        long, loud, quiet = [await talking(desk, session, code) for code in (RAVI, MEENA, ARUN)]
        SOUND_SECONDS.clear()
        event = await long.ask(QUESTION * 20, sent=False)
        report(f"a question is cut at {vs.MAX_SPEECH_S} seconds", event["type"] == "listen" and SOUND_SECONDS == [vs.MAX_SPEECH_S], (event, SOUND_SECONDS))
        await loud.ws.send_json({"type": "speech", "rate": 16000})
        await loud.ws.send_bytes(b"\x00" * (vs.MAX_MESSAGE + 1))
        event = await loud.until()
        report("one message that is too big closes the call", event["type"] == "closed" and event["code"] == 1009, event)
        event = await quiet.until("closed")
        report("a visitor who says nothing is cut off", "nothing was said" in event["message"], event)


async def check_the_allowance(session) -> None:
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "usage.json"
        async with server(file, answers_per_day=3, calls_at_once=3) as desk:  # the first greeting counts as one answer
            ravi, meena = await talking(desk, session, RAVI), await talking(desk, session, MEENA)
            await asyncio.gather(ravi.ask(), meena.ask())
            before = len(SENT)
            event = await ravi.ask()
            report("the answers of one day are shared by all visitors, then stop", "limit for today" in event["message"], event)
            event = await Visitor(desk, session).call(ARUN)
            report("no new call starts after that", "limit for today" in event["message"], event)
            report("and nothing more is sent to Gnani", len(SENT) == before, len(SENT) - before)
            desk.allowance.day = "2020-01-01"
            report("the next day starts again from zero", desk.allowance.answers_left() == 3, desk.allowance.answers)
            desk.allowance.day, desk.allowance.answers = desk.allowance.today(), 3
        async with server(file, answers_per_day=3) as desk:
            event = await Visitor(desk, session).call(RAVI)
            report("with USAGE_FILE, the count survives a restart", "limit for today" in event["message"], event)
        report("the usage file holds counts, not speech", SPOKEN not in file.read_text(encoding="utf-8"))
        async with server(file) as desk:
            ravi, before = await talking(desk, session, RAVI), len(SENT)
            desk.allowance.file = Path(folder) / "no such folder" / "usage.json"
            event, other = await ravi.ask(), await Visitor(desk, session).call(MEENA)
            report("if the count can't be saved, no one gets an answer", vs.NOT_COUNTED == event["message"] == other["message"] and len(SENT) == before, (event, other))
        file.write_text("{", encoding="utf-8")
        report("a damaged usage file stops the server, not the limit", "is damaged" in refusal(USAGE_FILE=str(file)))
    async with server(answers_per_day=3) as desk:
        report("without USAGE_FILE, a restart starts from zero (this is expected, see the README)", desk.allowance.answers_left() == 3)
        desk.settings.open_until = dt.date(2020, 1, 1)
        event = await Visitor(desk, session).call(RAVI)
        report("after OPEN_UNTIL the agent is closed", "closed" in event["message"], event)


async def check_failures(session) -> None:
    async with server() as desk:
        visitor = await talking(desk, session, RAVI)
        BROKEN.add("prisma")
        event = await visitor.ask()
        BROKEN.clear()
        report("when a service fails, the visitor gets a plain message", event.get("message") == "That didn't work. Please ask again.", event)
        await visitor.until("listen")
        event = await visitor.ask()
        report("and the call goes on", event["type"] == "listen", event)
    async with server() as desk:
        BROKEN.add("silence")
        event = await (visitor := await talking(desk, session, RAVI)).ask()
        BROKEN.clear()
        report("an answer without sound is a failure, and a silent greeting is not kept", event["type"] == "problem" and desk.greeting is None, event)
        await visitor.ws.close()


async def check_the_stop(session) -> None:
    async with server() as desk:
        busy, idle = await talking(desk, session, RAVI), await talking(desk, session, MEENA)
        asking = asyncio.create_task(busy.ask())
        await asyncio.sleep(0.15)  # the answer is being written now
        stopping = asyncio.create_task(desk.stop())
        await asyncio.sleep(0.05)
        report("if it is asked while the server stops, the health check says so", await status(session, desk.url + "/health") == 503)
        event = await Visitor(desk, session).call(ARUN)
        report("no new call starts while the server stops", "restarting" in event["message"], event)
        event = await idle.until()
        report("a waiting visitor is told, and the call is closed", "restarting" in event["message"], event)
        event = await asking
        report("an answer that has started is finished first", "restarting" in event.get("message", "") and
               any(e["type"] == "said" for e in busy.seen[busy.seen.index({"type": "heard", "text": SPOKEN}):]), busy.seen)
        await stopping


def refusal(**settings) -> str:
    """The message the server stops with for these host settings."""
    os.environ.update({"ACCESS_CODES": CODES, "ALLOWED_HOST": HOST, "USAGE_FILE": "", "OPEN_UNTIL": ""} | settings)
    try:
        made = vs.Settings(vs.load_agent(vs.HERE / "agent.json"), public=True, port=0)
        vs.Allowance(made.limits, made.usage_file)
    except ValueError as err:
        return str(err)
    return "it started"


def check_the_start() -> None:
    report("it won't go public without access codes", "Set ACCESS_CODES" in refusal(ACCESS_CODES=""))
    report("it won't go public with a short code", "12 or more" in refusal(ACCESS_CODES="ravi:1234"))
    report("it won't go public without its address", "Set ALLOWED_HOST" in refusal(ALLOWED_HOST=""))
    report("it won't start with a wrong date", "must be a date" in refusal(OPEN_UNTIL="31/01/2027"))
    used = {}
    vs.prepare = lambda args, **k: (_ for _ in ()).throw(ValueError("stop here"))
    vs.web.run_app = lambda app, **k: used.update(k)
    vs.build_app, real = lambda desk: web.Application(), vs.build_app
    vs.prepare = lambda args, **k: desk
    agent = vs.load_agent(vs.HERE / "agent.json")
    for public in (False, True):
        os.environ.update(ACCESS_CODES=CODES, ALLOWED_HOST=HOST, PORT="8080", OPEN_UNTIL="")
        desk = vs.Desk(vs.Settings(agent, public=public, port=8100), PretendEvon())
        vs.serve(argparse.Namespace(public=public, port=8100, browser=False))
        want = "0.0.0.0" if public else "127.0.0.1"
        report("with --public it accepts visitors from outside" if public else "without --public only this computer can reach it", used["host"] == want, used)
    vs.build_app = real


async def check_here() -> None:
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        async with ClientSession(timeout=ClientTimeout(total=60)) as session:
            for name, check in (("The door", check_the_door), ("Calls", check_calls), ("One call", check_one_call),
                                ("The allowance", check_the_allowance), ("When something fails", check_failures), ("Stopping", check_the_stop)):
                print(name, file=sys.__stdout__)
                await check(session)
        print("Starting", file=sys.__stdout__)
        check_the_start()
    log = printed.getvalue()
    print("The log")
    report("the log has a line for each call", log.count("started") > 5)
    report("the log holds no key, no access code and no speech", not any(s in log for s in (KEY, RAVI, MEENA, ARUN, SPOKEN, ANSWER, SERVICE_TEXT)))


async def check_online(address: str) -> None:
    """A deployed agent, seen from outside. It never gives a right code, so it can't start a call."""
    parts = urlparse(address if "://" in address else f"https://{address}")
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError("--url must be an address like https://my-agent.example.com.")
    url, socket = f"{parts.scheme}://{parts.netloc}", f"{'wss' if parts.scheme == 'https' else 'ws'}://{parts.netloc}/talk"
    print(f"Checking {url}. A sleeping server can take a minute to wake up.")
    async with ClientSession(timeout=ClientTimeout(total=120)) as session:
        try:
            report("the microphone can work at this address (https, or this computer)", parts.scheme == "https" or parts.hostname in ("localhost", "127.0.0.1"))
            report("the health check answers", await status(session, url + "/health") == 200)
            async with session.get(url + "/") as page:
                text = await page.text()
                report("the page opens", page.status == 200 and "Start the call" in text, page.status)
                report("the page asks for an access code", 'NEEDS_CODE = "yes"' in text)
                report("no key is in the page", "vach_" not in text)
            report("no other file can be opened", {await status(session, url + p) for p in ("/.env", "/agent.json", "/voice_server.py")} == {404})
            try:
                async with session.ws_connect(socket, origin="https://other.example.com"):
                    report("a call from another website is refused", False, "it was accepted")
            except ClientError as err:
                report("a call from another website is refused", getattr(err, "status", 0) == 403, err)
            async with session.ws_connect(socket, origin=url) as ws:
                await ws.send_json({"type": "hello", "code": "this-is-not-a-code"})
                event = json.loads((await ws.receive(60)).data)
                report("a wrong access code is refused", event["type"] == "refused", event)
        except (ClientError, TimeoutError) as err:
            raise ValueError(f"Could not reach {url} ({type(err).__name__}). Check the address, and that the host shows the agent as live.") from None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", help="check an agent that is already online, from outside")
    args = parser.parse_args()
    asyncio.run(check_online(args.url) if args.url else check_here())
    failed = RESULTS.count(False)
    if failed:
        sys.exit(f"{failed} of {len(RESULTS)} checks FAILED. Don't put this copy online until they pass.")
    print(f"All {len(RESULTS)} checks passed.")


if __name__ == "__main__":
    vs.run(main)
