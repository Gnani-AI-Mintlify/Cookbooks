"""Read your own Twitch channel's chat, for speak_chat.py show --live.

Twitch's own sign-in page asks you to allow it, so no password is ever typed here. The only
permission asked for is user:read:chat: this program can read chat, and can't write, ban or change anything.
The sign-in is kept in memory only, so you allow it again the next time you start the program.

Built from Twitch's developer docs, and tested against a pretend Twitch (check_rules.py), not the real one.
"""

from __future__ import annotations

import json
import os
import time
from collections import deque
from urllib.parse import urlparse

import requests

LOGIN_URL = "https://id.twitch.tv/oauth2"
API_URL = "https://api.twitch.tv/helix/eventsub/subscriptions"
SOCKET_URL = "wss://eventsub.wss.twitch.tv/ws"
SCOPE = "user:read:chat"
EVENTS = ("channel.chat.message", "channel.chat.message_delete", "channel.chat.clear_user_messages", "channel.chat.clear")
CHECK_EVERY = 3600  # seconds: Twitch asks apps to check the sign-in when they start and every hour
MAX_BACKOFF = 60  # longest wait between tries when the connection is lost


class TwitchError(ValueError):
    """Something the streamer has to fix. Printed as one Error: line."""


class Dropped(Exception):
    """The connection was lost. The reader connects again."""


def call(method: str, url: str, **kwargs) -> requests.Response:
    try:
        return requests.request(method, url, timeout=20, **kwargs)
    except requests.RequestException as err:
        raise Dropped(f"could not reach Twitch ({type(err).__name__})") from None


def body(response) -> dict:
    try:
        data = response.json()
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


class Login:
    """The access token, and the account it belongs to."""

    def __init__(self, client_id: str, tokens: dict):
        self.client_id, self.access, self.refresh_token = client_id, tokens["access_token"], tokens.get("refresh_token", "")
        self.user_id = self.name = ""
        self.checked = 0.0

    def check(self) -> bool:
        """Ask Twitch whether the token still works, and whose it is."""
        response = call("GET", f"{LOGIN_URL}/validate", headers={"Authorization": f"OAuth {self.access}"})
        if response.status_code == 401:
            return False
        if response.status_code != 200:
            raise Dropped(f"Twitch returned {response.status_code} for the sign-in check")
        data = body(response)
        if SCOPE not in (data.get("scopes") or []):
            raise TwitchError(f"The Twitch sign-in does not include {SCOPE}. Start again and choose Authorize.")
        self.user_id, self.name, self.checked = data["user_id"], data["login"], time.monotonic()
        return True

    def refresh(self) -> None:
        response = call("POST", f"{LOGIN_URL}/token", data={
            "grant_type": "refresh_token", "refresh_token": self.refresh_token, "client_id": self.client_id})
        if response.status_code >= 500 or response.status_code == 429:
            raise Dropped(f"Twitch returned {response.status_code} for a new sign-in")
        data = body(response)
        if response.status_code != 200 or "access_token" not in data:
            raise TwitchError("Twitch ended the sign-in. Start the program again and allow it again.")
        # Each refresh token works once, so the new one replaces it.
        self.access, self.refresh_token = data["access_token"], data.get("refresh_token", "")

    def make_sure(self) -> None:
        if not self.check():
            self.refresh()
            if not self.check():
                raise TwitchError("Twitch ended the sign-in. Start the program again and allow it again.")


def log_in(sleep=time.sleep) -> Login:
    """Twitch's device code flow: show a short code, and wait until the streamer allows it on Twitch's site."""
    client_id = os.getenv("TWITCH_CLIENT_ID", "").strip()
    if not client_id:
        raise TwitchError("Set TWITCH_CLIENT_ID in your .env file to read your live chat. The README says how to get one.")
    try:
        response = call("POST", f"{LOGIN_URL}/device", data={"client_id": client_id, "scopes": SCOPE})
        data = body(response)
        if response.status_code != 200 or "device_code" not in data:
            raise TwitchError(f"Twitch did not accept TWITCH_CLIENT_ID ({response.status_code}: {data.get('message', 'no reason given')}). "
                              "Check it, and that the app's Client Type is Public.")
        print(f"Open {data['verification_uri']} in your browser, check the code is {data['user_code']}, and allow it.", flush=True)
        ends = time.monotonic() + float(data.get("expires_in", 1800))
        while time.monotonic() < ends:
            sleep(float(data.get("interval", 5)))
            answer = call("POST", f"{LOGIN_URL}/token", data={
                "client_id": client_id, "scopes": SCOPE, "device_code": data["device_code"],
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code"})
            tokens = body(answer)
            if answer.status_code == 200 and "access_token" in tokens:
                login = Login(client_id, tokens)
                login.make_sure()
                print(f"Signed in as {login.name}. Reading that channel's chat.", flush=True)
                return login
            if tokens.get("message") != "authorization_pending" and answer.status_code < 500:
                raise TwitchError(f"Twitch did not finish the sign-in: {tokens.get('message', answer.status_code)}. Start again.")
        raise TwitchError("Nobody allowed the sign-in in time. Start again.")
    except Dropped as err:
        raise TwitchError(f"The Twitch sign-in stopped: {err}. Check your internet connection and start again.") from None


def to_event(kind: str, event: dict) -> dict | None:
    """One Twitch notification in the shape speak_chat.py reads."""
    if kind == "channel.chat.message":
        source = event.get("source_broadcaster_user_id")
        if source and source != event["broadcaster_user_id"]:
            return None  # shared chat: written in another channel, where your moderators can't delete it
        pieces = event["message"].get("fragments") or [{"type": "text", "text": event["message"]["text"]}]
        text = "".join(" " if p.get("type") in ("emote", "cheermote", "gif") else p.get("text", "") for p in pieces)
        return {"id": event["message_id"], "viewer": event["chatter_user_name"], "viewer_id": event["chatter_user_id"], "text": text}
    if kind == "channel.chat.message_delete":
        return {"delete": event["message_id"]}
    if kind == "channel.chat.clear_user_messages":
        return {"clear_viewer": event["target_user_id"]}
    if kind == "channel.chat.clear":
        return {"clear": True}
    return None


def subscribe(login: Login, session_id: str) -> None:
    """Ask for chat messages and deletions. Twitch closes the connection if nothing is asked for within 10 seconds."""
    for kind in EVENTS:
        for attempt in (1, 2):
            response = call("POST", API_URL, headers={"Authorization": f"Bearer {login.access}", "Client-Id": login.client_id}, json={
                "type": kind, "version": "1",
                "condition": {"broadcaster_user_id": login.user_id, "user_id": login.user_id},
                "transport": {"method": "websocket", "session_id": session_id}})
            if response.status_code != 401 or attempt == 2:
                break
            login.refresh()
        if response.status_code == 429 or response.status_code >= 500:
            raise Dropped(f"Twitch returned {response.status_code}")
        if response.status_code != 202:
            raise TwitchError(f"Twitch would not send {kind} ({response.status_code}: {body(response).get('message', 'no reason given')}).")


def open_socket(url: str):
    """(socket, session) once Twitch has said welcome."""
    from websockets.exceptions import WebSocketException
    from websockets.sync.client import connect

    socket = None
    try:
        socket = connect(url, open_timeout=15, max_size=2**20)
        message = json.loads(socket.recv(timeout=15))
        if message["metadata"]["message_type"] != "session_welcome":
            raise Dropped("Twitch did not say welcome")
        return socket, message["payload"]["session"]
    except (WebSocketException, OSError, ValueError, KeyError) as err:
        if socket:
            socket.close()
        raise Dropped(f"could not open the chat connection ({type(err).__name__})") from None


def read_once(login: Login, seen: deque, on_connected=lambda: None):
    """Events from one connection, until it drops."""
    from websockets.exceptions import ConnectionClosed

    socket, session = open_socket(SOCKET_URL)
    try:
        subscribe(login, session["id"])
        on_connected()
        while True:
            if time.monotonic() - login.checked > CHECK_EVERY:
                login.make_sure()
            try:
                # Twitch sends a keepalive when chat is quiet. Hearing nothing for longer means the connection is gone.
                message = json.loads(socket.recv(timeout=(session.get("keepalive_timeout_seconds") or 10) + 5))
            except TimeoutError:
                raise Dropped("Twitch went quiet") from None
            except ConnectionClosed:
                raise Dropped("Twitch closed the connection") from None
            kind, payload = message["metadata"]["message_type"], message.get("payload") or {}
            if message["metadata"]["message_id"] in seen:
                continue  # Twitch can send the same notification twice, with the same id
            seen.append(message["metadata"]["message_id"])
            if kind == "notification":
                event = to_event(payload["subscription"]["type"], payload["event"])
                if event:
                    yield event
            elif kind == "session_reconnect":
                url = payload["session"]["reconnect_url"]
                if not trusted(url):
                    raise Dropped("Twitch sent an address that is not Twitch's")
                # The old connection stays open until the new one says welcome. The subscriptions move over by themselves.
                new_socket, session = open_socket(url)
                socket.close()
                socket = new_socket
            elif kind == "revocation":
                raise TwitchError(f"Twitch stopped sending chat ({payload.get('subscription', {}).get('status', 'no reason given')}). "
                                  "Start the program again and allow it again.")
    finally:
        socket.close()


def trusted(url: str) -> bool:
    parts = urlparse(url)
    return parts.scheme == "wss" and (parts.hostname or "").endswith(".twitch.tv")


def read_chat(login: Login, sleep=time.sleep):
    """Every chat event, for as long as the program runs. A lost connection is opened again."""
    seen, failures = deque(maxlen=1000), 0

    def connected() -> None:
        nonlocal failures
        failures = 0
        print("  Connected to Twitch chat.", flush=True)

    while True:
        try:
            yield from read_once(login, seen, connected)
        except Dropped as err:
            wait = min(MAX_BACKOFF, 2 ** failures)
            failures += 1
            print(f"  Twitch chat: {err}. Connecting again in {wait} s. Messages sent meanwhile are missed.", flush=True)
            sleep(wait)
