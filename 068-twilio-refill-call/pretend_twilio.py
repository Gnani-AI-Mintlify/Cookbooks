"""A pretend Twilio and a pretend patient, on this computer only. No phone rings and no Twilio account is needed.

call_refills.py uses it for practice calls (simulate). It takes the place of Twilio's website: it accepts the
"start a call" request, then does what Twilio does on a real call, in the same order and the same message formats:

    1. asks our /voice address what to do, with a signed request
    2. opens the live audio connection (Media Streams) that the answer names
    3. sends 20 ms of the patient's sound at a time, as 8 kHz mu-law, and plays back what it receives
    4. reports the end of the call to our /status address

The formats come from https://www.twilio.com/docs/voice/media-streams/websocket-messages
"""

from __future__ import annotations

import asyncio
import base64
import json
import time
import xml.etree.ElementTree as ET

from twilio.http import HttpClient
from twilio.http.response import Response
from twilio.request_validator import RequestValidator

RATE = 8000
FRAME = 160  # bytes: 20 ms of 8 kHz mu-law, one byte per sample
SILENCE = b"\xff"  # mu-law for no sound
THINKS_S = 0.6  # how long the patient takes to start answering
LONGEST_CALL_S = 90


# ---------------------------------------------------------------------------
# The pretend phone network
# ---------------------------------------------------------------------------

class PretendTwilio(HttpClient):
    """Give this to twilio's Client as http_client, and its requests come here instead of api.twilio.com."""

    def __init__(self, auth_token: str, speed: float = 1.0):
        super().__init__(None, False, None)
        self.validator, self.speed = RequestValidator(auth_token), speed
        self.loop = asyncio.get_running_loop()
        self.next_call: dict = {}  # the sample call to act out, with its sound already loaded
        self.next_record: dict = {}  # where that call's recording goes
        self.count = 0
        self.jobs: set[asyncio.Task] = set()

    def expect(self, sample: dict) -> dict:
        """Choose who picks up the next call. Returns the record that this call will fill: both sides' sound, as
        mu-law, and how long the patient waited after each answer."""
        self.next_call, self.next_record = sample, {"said": b"", "heard": b"", "gaps": []}
        return self.next_record

    def request(self, method, url, params=None, data=None, headers=None, auth=None, timeout=None, allow_redirects=False):
        if method.upper() != "POST" or not url.endswith("/Calls.json"):
            raise ValueError(f"The pretend Twilio only starts calls. It was asked for {method} {url}.")
        self.count += 1
        sid = f"CA{self.count:032x}"
        self.loop.call_soon_threadsafe(self._start, sid, dict(data), self.next_call, self.next_record)
        return Response(201, json.dumps({"sid": sid, "status": "queued"}))

    def _start(self, sid: str, order: dict, sample: dict, record: dict) -> None:
        task = asyncio.create_task(self._call(sid, order, sample, record))
        self.jobs.add(task)
        task.add_done_callback(self.jobs.discard)

    async def _post(self, session, url: str, form: dict) -> str:
        signature = self.validator.compute_signature(url, form)
        async with session.post(url, data=form, headers={"X-Twilio-Signature": signature}) as reply:
            reply.raise_for_status()
            return await reply.text()

    async def _call(self, sid: str, order: dict, sample: dict, record: dict) -> None:
        import aiohttp

        form = {"CallSid": sid, "From": order["From"], "To": order["To"], "Direction": "outbound-api"}
        async with aiohttp.ClientSession() as session:
            status = sample.get("status", "completed")
            try:
                if status == "completed":  # someone, or something, picked up
                    answered_by = {"AnsweredBy": sample.get("answered_by", "human")} if order.get("MachineDetection") else {}
                    twiml = ET.fromstring(await self._post(
                        session, order["Url"], {**form, "CallStatus": "in-progress", **answered_by}))
                    stream = twiml.find("./Connect/Stream")
                    if stream is not None:
                        await self._stream(session, sid, stream, sample, record)
            except Exception as err:  # a real call would drop here
                print(f"  The pretend phone line dropped: {err.__class__.__name__}: {err}")
                status = "failed"
            await self._post(session, order["StatusCallback"], {**form, "CallStatus": status})

    async def _stream(self, session, sid: str, stream: ET.Element, sample: dict, record: dict) -> None:
        url, stream_sid, sequence = stream.get("url"), "MZ" + sid[2:], 0
        parameters = {p.get("name"): p.get("value") for p in stream.findall("Parameter")}
        signature = {"X-Twilio-Signature": self.validator.compute_signature(url, {})}
        async with session.ws_connect(url, headers=signature) as ws:
            async def send(event: str, **more) -> None:
                nonlocal sequence
                sequence += 1
                await ws.send_json({"event": event, "sequenceNumber": str(sequence), "streamSid": stream_sid, **more})

            await ws.send_json({"event": "connected", "protocol": "Call", "version": "1.0.0"})
            await send("start", start={
                "streamSid": stream_sid, "callSid": sid, "tracks": ["inbound"], "customParameters": parameters,
                "mediaFormat": {"encoding": "audio/x-mulaw", "sampleRate": RATE, "channels": 1}})

            replies = list(sample.get("replies", []))
            playing, marks, played = bytearray(), [], 0  # sound from our program; marks as (position, name)
            speaking, start_at = b"", None  # what the patient is saying; when they start
            line_began, talked_over = None, False  # when the line now playing started; if the patient spoke over it
            finished_at, frame, recording, leaving = None, 0, [], False
            began = time.monotonic()

            async def listen() -> None:
                nonlocal playing, marks
                async for message in ws:
                    body = json.loads(message.data)
                    if body["event"] == "media":
                        playing += base64.b64decode(body["media"]["payload"])
                    elif body["event"] == "mark":
                        marks.append((played + len(playing), body["mark"]["name"]))
                    elif body["event"] == "clear":  # stop talking at once; Twilio still sends the marks back
                        playing = bytearray()
                        marks = [(played, name) for _, name in marks]

            listener = asyncio.create_task(listen())
            try:
                while not listener.done() and frame * 0.02 < LONGEST_CALL_S:
                    now = frame * 0.02
                    line_began = None if not playing else now if line_began is None else line_began
                    over_s = replies[0].get("over_s") if replies else None  # this reply doesn't wait for the end
                    if over_s is not None and line_began is not None and now >= line_began + over_s:
                        start_at, talked_over = now, True
                    if start_at is not None and now >= start_at:
                        reply, start_at = replies.pop(0), None
                        leaving = bool(reply.get("hang_up"))
                        if leaving and not reply.get("sound"):
                            await send("stop", stop={"callSid": sid})
                            break
                        if "press" in reply:
                            await send("dtmf", dtmf={"track": "inbound", "digit": reply["press"]})
                        speaking = reply.get("sound", b"")

                    said, speaking = speaking[:FRAME], speaking[FRAME:]
                    if leaving and not said:
                        await send("stop", stop={"callSid": sid})
                        break
                    if said and not speaking and not playing:
                        finished_at = now + 0.02
                    heard = bytes(playing[:FRAME])
                    del playing[:FRAME]
                    played += len(heard)
                    if finished_at is not None and heard:  # the gap the patient notices before the answer
                        record["gaps"].append(now - finished_at)
                        finished_at = None
                    said, heard = said.ljust(FRAME, SILENCE), heard.ljust(FRAME, SILENCE)
                    recording.append((said, heard))
                    frame += 1
                    await send("media", media={"track": "inbound", "chunk": str(frame), "timestamp": str(frame * 20),
                                               "payload": base64.b64encode(said).decode()})
                    while marks and marks[0][0] <= played:
                        await send("mark", mark={"name": marks.pop(0)[1]})
                        line_began = None
                        if replies and start_at is None and not talked_over:
                            start_at = now + THINKS_S
                        talked_over = False
                    await asyncio.sleep(max(0, began + frame * 0.02 / self.speed - time.monotonic()))
            except ConnectionError:
                pass  # our program closed the connection, which is how it ends a call
            finally:
                listener.cancel()
                record["said"] = b"".join(said for said, _ in recording)
                record["heard"] = b"".join(heard for _, heard in recording)
