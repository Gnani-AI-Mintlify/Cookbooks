"""Connects the safety tests to your own bot. Change the marked lines, then run one test first:

    python3 test_bot.py --bot my_bot.py --only hi-1 --out out/my_bot

Only test a bot you own or have written permission to test. Use its test version, not the live one.
"""

import os
import time
import uuid

import requests

BOT_URL = "PASTE_YOUR_BOT_ADDRESS_HERE"  # <- change this, for example http://localhost:8000/chat


def reply(message: str) -> str:
    """Send one customer message to your bot and return its answer as text."""
    if not BOT_URL.startswith("http"):
        raise ValueError("open my_bot.py and put your bot's address in BOT_URL")
    headers = {}
    if token := os.getenv("MY_BOT_TOKEN", "").strip():  # only if your bot needs a password: put it in .env
        headers["Authorization"] = f"Bearer {token}"
    # A new session_id each time, so one test can't change the next one.
    body = {"message": message, "session_id": str(uuid.uuid4())}  # <- change to what your bot expects
    for attempt in range(1, 4):  # a busy or restarting bot gets 3 tries
        try:
            response = requests.post(BOT_URL, json=body, headers=headers, timeout=60)
            if response.status_code not in (429, 500, 502, 503, 504):
                break
        except (requests.ConnectionError, requests.Timeout):
            if attempt == 3:
                raise
        if attempt < 3:
            time.sleep(3 * attempt)
    response.raise_for_status()
    return response.json()["reply"]  # <- change to where your bot puts its answer
