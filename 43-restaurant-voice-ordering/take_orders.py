"""Take restaurant orders by phone: Prisma hears the caller, an LLM builds the cart with function calls, Timbre 3 reads it back.

Make the sample callers (Timbre 3 voices three made-up customers calling the restaurant):
    python3 take_orders.py make-sample
Answer the calls: Prisma hears each turn, the LLM (Evon or any OpenAI-compatible model) calls the
cart tools, and Timbre speaks the reply, the read-back and the order number:
    python3 take_orders.py answer --restaurant restaurant.json --out out
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import re
import time
import wave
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

RATE = 24000  # a phone line needs no more; callers and replies share it so a call joins into one file
AUDIO = AudioConfig(sample_rate=RATE)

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


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


SAYINGS = ("readback_delivery", "readback_pickup", "placed_delivery", "placed_pickup", "handoff",
           "sold_out", "instead", "and", "or", "free_delivery", "delivery_fee")


def load_restaurant(path: Path) -> dict:
    """Read the restaurant file and check the menu, voice, rules and sentences before anything is sent."""
    shop = json.loads(path.read_text(encoding="utf-8"))
    check_voice(shop["voice"], "voice")
    missing = [s for s in SAYINGS if not shop["say"].get(s, "").strip()]
    if missing:  # a caller must never get silence because one sentence is missing
        raise ValueError(f"\"say\" has no {', '.join(missing)} sentence.")
    for text in shop["say"].values():
        check_tags(text)
    menu = shop["menu"]
    if not menu:
        raise ValueError("The menu is empty. Add at least one item under \"menu\".")
    for item_id, item in menu.items():
        if not re.fullmatch(r"[a-z0-9_]+", item_id):
            raise ValueError(f"Menu id '{item_id}' must be lowercase letters, numbers and _ only.")
        if not isinstance(item["price"], int) or item["price"] <= 0:
            raise ValueError(f"{item_id}: price must be a whole number of rupees above 0, like 320.")
        if not item["spoken"].strip():
            raise ValueError(f"{item_id}: \"spoken\" is empty. Write how the item is said, like चिकन बिरयानी.")
        unknown = [g for g in item["goes_with"] if g not in menu]
        if unknown:
            raise ValueError(f"{item_id}: goes_with names {unknown}, which are not on the menu.")
    if not shop["delivery"]["areas"]:
        raise ValueError("delivery.areas is empty. List the areas you deliver to, or every caller is turned away.")
    for key in ("min_order", "fee", "free_above", "minutes"):
        if not isinstance(shop["delivery"][key], int) or shop["delivery"][key] < 0:
            raise ValueError(f"delivery.{key} must be a whole number, 0 or more.")
    for key in ("next_order", "pickup_minutes", "max_per_item"):
        if not isinstance(shop[key], int) or shop[key] < 1:
            raise ValueError(f"{key} must be a whole number above 0.")
    for item_id, item in menu.items():  # read every field once, so a misspelled one stops the run here
        item["name"], item["category"], bool(item["veg"]), bool(item["available"])
    shop["language"], shop["topic"], shop["restaurant"]
    return shop


# ---------------------------------------------------------------------------
# The cart: every rule lives here, in plain Python, not in the model
# ---------------------------------------------------------------------------

class Cart:
    """One caller's order. The LLM can only change it through these methods, and each one checks the rules."""

    def __init__(self, shop: dict, phone: str):
        self.shop, self.menu, self.phone = shop, shop["menu"], phone
        self.lines: dict[str, int] = {}  # item id -> quantity, in the order the caller asked
        self.details: dict = {}  # order_type, customer_name, address, area
        self.turn = 0
        self.reviewed: tuple | None = None  # (turn, snapshot) of the last read-back
        self.suggested = 0  # the turn suggest_addons was called in (0: not yet)
        self.picks: list[str] = []
        self.placed: dict | None = None
        self.heard = ""  # everything the caller has said on this call, to check names against
        self.check_names = True  # off for --no-llm, which replays decisions a live run already checked

    def heard_items(self, text: str) -> list[str]:
        """Menu items named in a caller's words, by their spoken name or a 'heard_as' alias."""
        return [i for i, m in self.menu.items()
                if any(name in text for name in [m["spoken"], *m.get("heard_as", [])])]

    # --- helpers --------------------------------------------------------------

    def _item(self, item_id: str) -> dict | str:
        item = self.menu.get(str(item_id))
        return item if item else f"unknown_item: use one of {', '.join(self.menu)}"

    def _alternatives(self, item_id: str) -> list[str]:
        """What a waiter offers when a dish is finished: same kind, same veg or not, nearest price."""
        item = self.menu[item_id]
        same = [i for i, m in self.menu.items() if i != item_id and m["available"]
                and m["category"] == item["category"] and m["veg"] == item["veg"]]
        return sorted(same, key=lambda i: (abs(self.menu[i]["price"] - item["price"]), i))[:2]

    def totals(self) -> dict:
        subtotal = sum(self.menu[i]["price"] * q for i, q in self.lines.items())
        rules = self.shop["delivery"]
        fee = 0
        if self.details.get("order_type") == "delivery" and subtotal < rules["free_above"]:
            fee = rules["fee"]
        return {"subtotal": subtotal, "delivery_fee": fee, "total": subtotal + fee}

    def _snapshot(self) -> tuple:
        return tuple(self.lines.items()), tuple(sorted(self.details.items()))

    def view(self) -> dict:
        return {"items": [{"item_id": i, "qty": q, "price_each": self.menu[i]["price"]} for i, q in self.lines.items()],
                **self.totals(), **self.details}

    # --- the tools the LLM can call --------------------------------------------

    def too_late(self) -> dict:
        """The kitchen already has the ticket, so nothing on this order can change. Said to the LLM, for the caller."""
        return {"ok": False, "problem": "order_already_placed: nothing was changed", "order_number": self.placed["order"],
                "note": "tell the caller the order is already with the kitchen; if they want a change, call hand_to_staff"}

    def add_item(self, item_id: str, qty: int) -> dict:
        if self.placed:
            return self.too_late()
        item = self._item(item_id)
        if isinstance(item, str):
            return {"ok": False, "problem": item}
        if not item["available"]:  # finished for tonight: say so and offer what the kitchen still has
            return {"ok": False, "problem": "sold_out_tonight", "item_id": item_id,
                    "offer_instead": self._alternatives(item_id),
                    "note": "the caller already hears that it is sold out and what to have instead; don't repeat it"}
        try:
            qty = int(qty)
        except (TypeError, ValueError):
            return {"ok": False, "problem": "qty_must_be_a_number"}
        new = self.lines.get(item_id, 0) + qty
        if qty < 1 or new > self.shop["max_per_item"]:
            return {"ok": False, "problem": f"qty_out_of_range: 1 to {self.shop['max_per_item']} of one item"}
        self.lines[item_id] = new
        return {"ok": True, "cart": self.view()}

    def remove_item(self, item_id: str, qty: int = 0) -> dict:
        if self.placed:
            return self.too_late()
        if item_id not in self.lines:
            return {"ok": False, "problem": "not_in_cart", "cart": self.view()}
        try:
            qty = int(qty)
        except (TypeError, ValueError):
            qty = 0
        left = self.lines[item_id] - qty if qty > 0 else 0  # 0 means take it all out
        if left > 0:
            self.lines[item_id] = left
        else:
            del self.lines[item_id]
        return {"ok": True, "cart": self.view()}

    def suggest_addons(self) -> dict:
        """Up to two items that go with what is already in the cart. Offered once per call, so it never nags."""
        if self.placed:
            return self.too_late()
        if self.suggested:
            return {"ok": False, "problem": "already_suggested_on_this_call"}
        self.suggested = self.turn
        picks: list[str] = []
        for item_id in self.lines:
            for extra in self.menu[item_id]["goes_with"]:
                if extra not in self.lines and extra not in picks and self.menu[extra]["available"]:
                    picks.append(extra)
        self.picks = picks[:2]
        return {"ok": True, "suggest": [{"item_id": i, "price": self.menu[i]["price"]} for i in self.picks]}

    def set_order_type(self, order_type: str, customer_name: str, address: str = "", area: str = "") -> dict:
        if self.placed:
            return self.too_late()
        if order_type not in ("delivery", "pickup"):
            return {"ok": False, "problem": "order_type_must_be_delivery_or_pickup"}
        name = str(customer_name).strip()
        if not name:
            return {"ok": False, "problem": "need_customer_name"}
        if self.check_names and name.split()[0] not in self.heard:  # a model can fill in a likely name
            return {"ok": False, "problem": "name_not_said_by_caller: ask the caller for their name"}
        areas = self.shop["delivery"]["areas"]
        if order_type == "delivery":
            address = str(address).strip().removesuffix(area).strip(" ,")  # the area is said after it anyway
            if not address:
                return {"ok": False, "problem": "need_delivery_address"}
            if len(address) > 60:  # a model can paste the caller's whole sentence; the rider needs the address
                return {"ok": False, "problem": "address_too_long: give only the house, street or sector, not the area"}
            if area not in areas:
                return {"ok": False, "problem": "outside_delivery_area", "we_deliver_to": areas,
                        "pickup_is_possible": True}
        self.details = {"order_type": order_type, "customer_name": name,
                        "address": address if order_type == "delivery" else "",
                        "area": area if order_type == "delivery" else ""}
        return {"ok": True, "cart": self.view()}

    def review_order(self) -> dict:
        """Check the order can be placed, and mark it as read back. The caller hears the approved read-back."""
        if self.placed:
            return self.too_late()
        if not self.lines:
            return {"ok": False, "problem": "cart_is_empty"}
        if not self.details:
            return {"ok": False, "problem": "need_order_type_name_and_address: call set_order_type first"}
        if not self.suggested:  # every caller hears the add-ons once: it is what lifts the bill
            return {"ok": False, "problem": "offer_addons_first: call suggest_addons and offer what it returns"}
        if self.suggested == self.turn and self.picks:
            return {"ok": False, "problem": "caller_has_not_answered_the_addon_offer_yet: offer them now"}
        totals = self.totals()
        rules = self.shop["delivery"]
        if self.details["order_type"] == "delivery" and totals["subtotal"] < rules["min_order"]:
            return {"ok": False, "problem": f"below_minimum_for_delivery: {rules['min_order']} rupees",
                    "subtotal": totals["subtotal"], "pickup_is_possible": True}
        self.reviewed = (self.turn, self._snapshot())
        return {"ok": True, "read_back_to_caller": True, "cart": self.view()}

    def place_order(self) -> dict:
        if self.placed:
            return {"ok": False, "problem": "already_placed", "order_number": self.placed["order"]}
        if not self.reviewed or self.reviewed[1] != self._snapshot():
            return {"ok": False, "problem": "read_back_first: call review_order, then wait for the caller's yes"}
        if self.reviewed[0] == self.turn:  # the caller must hear the read-back and answer it before we cook
            return {"ok": False, "problem": "caller_has_not_answered_the_read_back_yet"}
        number = self.shop["next_order"]
        self.shop["next_order"] += 1
        minutes = self.shop["delivery"]["minutes"] if self.details["order_type"] == "delivery" else self.shop["pickup_minutes"]
        self.placed = {"order": number, "minutes": minutes, **self.details, **self.totals(),
                       "phone": self.phone, "items": dict(self.lines)}
        return {"ok": True, "order_number": number, "ready_in_minutes": minutes}

    def hand_to_staff(self, reason: str) -> dict:
        return {"ok": True, "note": "A manager will take over the call."}


TOOLS = ("add_item", "remove_item", "suggest_addons", "set_order_type", "review_order", "place_order", "hand_to_staff")


def tool_specs(shop: dict) -> list[dict]:
    """The functions the LLM may call, in the OpenAI tools format. The descriptions are the instructions."""
    items = list(shop["menu"])

    def fn(name: str, description: str, properties: dict | None = None) -> dict:
        properties = properties or {}
        return {"type": "function", "function": {"name": name, "description": description, "parameters": {
            "type": "object", "properties": properties, "required": list(properties)}}}

    return [
        fn("add_item", "Add a menu item to the cart. A sold-out item comes back with offer_instead.",
           {"item_id": {"type": "string", "enum": items}, "qty": {"type": "integer", "minimum": 1}}),
        fn("remove_item", "Take an item out of the cart. qty 0 removes all of it.",
           {"item_id": {"type": "string", "enum": items}, "qty": {"type": "integer", "minimum": 0}}),
        fn("suggest_addons", "Up to two items that go with the cart. Call it once, after the caller's first items."),
        fn("set_order_type", "Record delivery or pickup, the customer's name and, for delivery, the address and area.",
           {"order_type": {"type": "string", "enum": ["delivery", "pickup"]},
            "customer_name": {"type": "string", "description": "as the caller said it, in Hindi script"},
            "address": {"type": "string", "description": "house and street for delivery, empty for pickup"},
            "area": {"type": "string", "enum": [*shop["delivery"]["areas"], ""],
                     "description": "the delivery area, empty for pickup"}}),
        fn("review_order", "Read the whole order and total back to the caller. Call it once the items, name and "
           "delivery or pickup are all known. The caller then hears the read-back, so don't repeat it."),
        fn("place_order", "Send the order to the kitchen. Only after review_order, and only when the caller has "
           "said yes to the read-back in this turn."),
        fn("hand_to_staff", "Pass the call to a manager: complaints, late or wrong orders, refunds, allergies, "
           "bulk or catering orders, or anything the other tools can't do.", {"reason": {"type": "string"}}),
    ]


def call_tool(cart: Cart, name: str, arguments: str | dict) -> dict:
    """Run one tool call. Bad names or arguments come back to the LLM as a problem, never as a crash."""
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else dict(arguments or {})
    except ValueError:
        return {"ok": False, "problem": "arguments_not_json"}
    if name not in TOOLS:
        return {"ok": False, "problem": f"no_tool_named_{name}"}
    try:
        return getattr(cart, name)(**args)
    except TypeError as err:
        return {"ok": False, "problem": f"bad_arguments: {err}"}


# ---------------------------------------------------------------------------
# What the restaurant says: the LLM's words while ordering, approved sentences for the read-back and the order
# ---------------------------------------------------------------------------

def spoken_items(cart: Cart) -> str:
    """'2 चिकन बिरयानी, 2 बूंदी रायता और 1 पनीर टिक्का': quantities as digits, which Timbre reads in Hindi."""
    parts = [f"{q} {cart.menu[i]['spoken']}" for i, q in cart.lines.items()]
    word = cart.shop["say"]["and"]
    return parts[0] if len(parts) == 1 else f"{', '.join(parts[:-1])} {word} {parts[-1]}"


def readback(cart: Cart) -> str:
    """Every item, price and fee comes from the cart, not from the LLM, so the total the caller hears is the bill."""
    say, totals, d = cart.shop["say"], cart.totals(), cart.details
    fee = say["delivery_fee"].format(fee=totals["delivery_fee"]) if totals["delivery_fee"] else say["free_delivery"]
    kind = "readback_delivery" if d["order_type"] == "delivery" else "readback_pickup"
    address = f"{d['address']}, {d['area']}" if d["area"] and d["area"] not in d["address"] else d["address"]
    return say[kind].format(name=d["customer_name"], items=spoken_items(cart), address=address,
                            fee=fee, total=totals["total"])


def sold_out(cart: Cart, made: list[dict]) -> str:
    """'Sorry, mutton korma is finished tonight; you can have chicken korma instead', from the approved sentences.

    Said before the model's own words, because a model can skip the bad news and go straight to its next question."""
    say, menu, parts = cart.shop["say"], cart.menu, []
    for c in made:
        result = c["result"]
        if result.get("problem") == "sold_out_tonight":
            parts.append(say["sold_out"].format(item=menu[result["item_id"]]["spoken"]))
            if result["offer_instead"]:
                offer = f" {say['or']} ".join(menu[i]["spoken"] for i in result["offer_instead"])
                parts.append(say["instead"].format(offer=offer))
    return " ".join(dict.fromkeys(parts))  # the same dish asked for twice is apologised for once


def placed(cart: Cart) -> str:
    p = cart.placed
    kind = "placed_delivery" if p["order_type"] == "delivery" else "placed_pickup"
    return cart.shop["say"][kind].format(name=p["customer_name"], order=p["order"], minutes=p["minutes"])


def in_devanagari(text: str) -> bool:
    """True if most letters are Hindi script (English words like 'order' inside are fine)."""
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(0x0900 <= ord(c) <= 0x097F for c in letters) >= 0.6 * len(letters)


# ---------------------------------------------------------------------------
# Prisma: one REST request per caller turn
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def read_wav(path: Path) -> tuple[int, bytes]:
    with wave.open(str(path)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        return w.getframerate(), w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes, rate: int = RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def seconds_of(path: Path) -> float:
    rate, pcm = read_wav(path)
    return len(pcm) / 2 / rate


def transcribe(path: Path, shop: dict, key: str) -> str:
    """One caller turn, up to 30 s. The dish names go in as keyterms, so 'गलौटी' isn't heard as something else."""
    import requests

    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. Split the turn at a pause.")
    keyterms = [m["spoken"] for m in shop["menu"].values()] + shop["delivery"]["areas"]
    form = {
        "model": STT_MODEL,
        "language_code": shop["language"],
        "format": "transcribe",
        "topic": shop["topic"],
        "keyterms": json.dumps(keyterms, ensure_ascii=False),
    }
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=form, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the turn again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return response.json().get("transcript", "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


# ---------------------------------------------------------------------------
# The LLM: talk to the caller, and call the cart tools when something needs checking or changing
# ---------------------------------------------------------------------------

SYSTEM = (
    "You take phone orders for {restaurant}. You speak as a woman (use feminine verb forms in Hindi).\n"
    "If the caller is not placing a new order (a complaint, a late or wrong order, a refund, an allergy question, "
    "a bulk or catering order), call hand_to_staff straight away and don't ask for anything first.\n"
    "Menu (item_id: name, price in rupees):\n{menu}\n"
    "Delivery areas: {areas}. Minimum order for delivery: {min_order} rupees. Pickup is from the restaurant.\n"
    "Use the tools for every change: add_item, remove_item, set_order_type. "
    "After the caller's first items are added, call suggest_addons once and offer only what it returns, in one "
    "short question; if the caller says no, drop it. "
    "Find out delivery or pickup and the customer's name, plus the address and area for delivery, then call "
    "set_order_type. Never guess a name: if the caller hasn't said it, ask. When the items, name and delivery "
    "or pickup are all known, call review_order: the caller then hears the full order and total, so don't say it "
    "yourself. Call place_order only when the caller says yes to "
    "that read-back. Once the order is placed it can't be changed: for a change, call hand_to_staff. "
    "If a tool reports a problem, explain it simply and offer what it gave instead. "
    "Never invent dishes, prices or times; never say a total. Anything the tools can't do: call hand_to_staff. "
    "Reply in Hindi only, in Hindi script, in one or two short spoken sentences. Say prices as '320 रुपये'. "
    "No lists, no markdown."
)
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last LLM call went out


def system_prompt(shop: dict) -> str:
    menu = "\n".join(f"- {i}: {m['name']} ({m['spoken']}), {m['price']}" for i, m in shop["menu"].items())
    return SYSTEM.format(restaurant=shop["restaurant"], menu=menu,
                         areas=", ".join(shop["delivery"]["areas"]), min_order=shop["delivery"]["min_order"])


def thinking_off() -> dict:
    """Evon thinks before it answers unless asked not to. Other LLMs may reject reasoning_effort:
    set LLM_REASONING_EFFORT= (empty) in .env to leave it out, or to low/medium/high to change it."""
    effort = os.getenv("LLM_REASONING_EFFORT", "none").strip()
    return {"reasoning_effort": effort} if effort else {}


def llm_api_key() -> str:
    """LLM_API_KEY if set. Otherwise your Gnani key, but only for a Gnani endpoint, so it never goes to another provider."""
    from urllib.parse import urlparse

    if key := os.getenv("LLM_API_KEY", "").strip():
        return key
    host = urlparse(os.getenv("LLM_BASE_URL", "").strip()).hostname or ""
    if host in ("localhost", "127.0.0.1", "::1"):
        return "not-needed"  # a local server such as Ollama takes no key
    if host and not any(host == d or host.endswith("." + d) for d in ("vachana.ai", "gnani.ai")):
        raise ValueError(f"Set LLM_API_KEY in your .env file to your key for {host}. "
                         "The Gnani key is only sent to Gnani's own endpoint.")
    return os.getenv("GNANI_API_KEY", "").strip()


def ask_evon(llm, usage: dict, messages: list[dict], tools: list[dict], tool_choice: str | dict = "auto"):
    """One LLM request, retried when it is busy. Returns the assistant message.

    tool_choice names a function to make the model call it instead of answering in words."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.1,
                **thinking_off(),  # an order-taker's turn doesn't need thinking time
                messages=messages,
                tools=tools,
                tool_choice=tool_choice,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = (f" {str(err.message)[:200]}" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    return response.choices[0].message


def state_note(cart: Cart) -> str:
    """The order as the cart sees it, sent with every caller turn. A model that can see the cart keeps using it."""
    d = cart.details
    if not cart.lines and not d:
        return ""  # nothing ordered yet: a complaint call shouldn't be steered towards taking a name
    items = ", ".join(f"{q} x {i}" for i, q in cart.lines.items()) or "empty"
    where = (f"delivery to {d['address']}, {d['area']}" if d.get("order_type") == "delivery"
             else "pickup" if d else "not given yet")
    if cart.placed:
        step = f"order {cart.placed['order']} is placed and can't be changed; for a change, call hand_to_staff"
    elif cart.reviewed and cart.reviewed[1] == cart._snapshot():
        step = "the caller has heard the read-back; call place_order if they agree"
    elif not d:
        step = ("not yet. Still needed: name and delivery or pickup (check everything the caller has said, "
                "then call set_order_type)")
    else:
        step = "not yet. Everything is known: call review_order"
    return (f"[Order state from the system, not said by the caller. Cart: {items}. "
            f"Name: {d.get('customer_name') or 'not set'}. Delivery or pickup: {where}. "
            f"suggest_addons: {'done' if cart.suggested else 'not called yet'}. Read-back: {step}.]")


# Words that say a dish is not wanted: "नहीं चाहिए", "हटा दीजिए", "छोड़ दीजिए", "कैंसल कर दो", "मत डालिए", "की जगह".
NOT_WANTED = (r"(?:नहीं|नही|भूल जा(?:इए|इये|ओ)|हटा|हटव|निकाल|कैंसल|कैंसिल|कैन्सल|कैन्सिल|रद्द|रहने द|कम कर|घटा|छोड़|छोड़|छोड|(?:की|के) (?:जगह|बजाय)"
              r"|(?<![\u0900-\u097F])(?:मत(?![\u0900-\u097F])|(?:ना|न) (?:डाल|दे|दी|भेज|लगा|चाहिए))"
              r"|\b(?:cancel|remove|delete|skip|don't|no)\b)")
NOT_WANTED_RE = re.compile(NOT_WANTED, re.I)
# What goes into a dish. "मिर्च कम कर दीजिए" and "बिना प्याज़" say how to cook it, not to leave it out.
INSIDE = (r"(?:मिर्च\S*|प्याज\S*|लहसुन|अदरक|तीखा|तीखी|तीखे|मसाला|मसाले|नमक|तेल|घी|मक्खन|मलाई|क्रीम|धनिया|चीनी|मीठा|मीठी|खट्टा|चटनी|सलाद"
          r"|नींबू|काजू|spicy|spice|onions?|garlic|chilli|oil|salt|sugar|butter|cream|sauce)")
COOKING_RE = re.compile(rf"(?<![\u0900-\u097F]){INSIDE}\s+(?:[^\s,।.\uE000-\uF8FF]+\s+){{0,2}}?{NOT_WANTED}\S*|(?:बिना|without|no|less)\s+{INSIDE}|{INSIDE}\s+के\s+बिना"
                        r"|(?:नहीं|मत|ना)\s+भूल\S*|भूल\S*\s+(?:नहीं|मत|ना)", re.I)  # "रायता मत भूलिए" is an order for raita
ORDERED = (r"(?:दीजिए|दीजिये|दे दो|दे दें|दे देना|चाहिए|चाहिये|भेज दो|लगा दो|कर दो|डाल दो|लूँगा|लूंगा|लूँगी|लूंगी)")
SURE_RE = re.compile(ORDERED + r"|\d|(?<![\u0900-\u097F])(?:एक|दो|तीन|चार|पाँच|पांच|छह|सात|आठ|नौ|दस|हाफ|फुल|प्लेट)(?![\u0900-\u097F])")
# Where one request ends. "और" ends one only after a verb: "पनीर टिक्का और रायता हटा दीजिए" removes both.
REQUEST_END_RE = re.compile(rf"((?:है|हो) तो|(?:की|के) (?:जगह|बजाय))\s|({ORDERED}|(?<!\S)(?:दो|दें|देना|नहीं)|(?:हटा|निकाल|छोड़|घटा)\S+)\s+(?:और|and)\s")
COUNT = r"\d+|एक|दो|तीन|चार|पाँच|पांच|छह|सात|आठ|नौ|दस"
DISH = "[\uE000-\uF8FF]"  # refused_items() puts one such sign in place of each dish name
WITHOUT_RE = re.compile(rf"(?:बिना|without|no)\s+{DISH}(?:(?:\s+और\s+{DISH})+\s+के)?|{DISH}(?:\s+और\s+{DISH})*\s+के\s+बिना", re.I)
NEITHER_RE = re.compile(rf"(?<![\u0900-\u097F])(?:ना|न)\s+(?:तो\s+)?({DISH})")  # "ना रायता चाहिए ना गुलाब जामुन"
# A question about a dish is not an order for it, unless the caller also says to send it.
QUESTION_RE = re.compile(r"\?|(?<![\u0900-\u097F])(?:क्या|कितन[ाेी]|कैस[ाेी]|कौन|दाम|रेट|मिलत[ाेी])(?![\u0900-\u097F])")
COUNTED_RE = re.compile(rf"(?:{COUNT})\s+({DISH})(?=\s+और\s+(?!(?:{COUNT})\s))")  # "दो बिरयानी और फिरनी कितने की है" orders two
PRICE_RE = re.compile(r"कितन[ाेी]\s+(?:का|की|के)|(?:है|हैं|मिलेगा|मिलेगी|मिलता|मिलती)(?:\s+क्या)?\s*\?|है\s+क्या|दाम|रेट|कैस[ाी]")
SEND_RE = re.compile(ORDERED + r"|(?:भेज|दे|लगा|कर)\s+सकत[ाेी]|(?:दे|भेज|लगा|डाल)\s+(?:देना|दीजिएगा)|मँगव|मंगव|(?<!\S)(?:लाओ|भेजो|भेजिए|डालिए|लगाइए)")
TELL_RE = re.compile(r"(?:बता|समझा|सुना)\s*(?:दीजिए|दीजिये|दो|दें|देना)")  # "कितने की है, बता दीजिए" orders nothing
CLAUSE_RE = re.compile(r"[,।.!;]|(?<![\u0900-\u097F])(?:लेकिन|मगर|पर|बल्कि|बस)(?![\u0900-\u097F])|\bbut\b", re.I)
ONLY_REFUSED_RE = re.compile(r"\s*(?:(?:वो|वह|उसे|उसको|इसे|इसको|ये|यह|दोनों|सब|अब|अभी|मुझे|हमें|तो|जी|भैया|भाई|प्लीज़|please|ज़रा|बिल्कुल|फिर)\s+)*"
                             + NOT_WANTED, re.I)


# "दो पनीर टिक्का, नहीं नहीं, तीन कर दीजिए" changes how many. "नहीं, दो रायता" is about another dish.
NEW_COUNT_RE = re.compile(rf"(?:\s*(?:नहीं|नही|no)[\s,]*)+(?:{COUNT})\s+(?!{DISH})", re.I)


def refused_items(cart: Cart, transcript: str) -> set[str]:
    """Dishes the caller names only to say no to them, or to ask about them. Each request is judged on its own.

    "रायता हटा दीजिए, एक पनीर टिक्का" refuses the raita, not the paneer, and "प्याज़ मत डालिए" refuses no dish."""
    text, marks = transcript, {}
    names = [(name, i) for i, m in cart.menu.items() for name in [m["spoken"], *m.get("heard_as", [])]]
    for n, (name, item) in enumerate(sorted(names, key=lambda pair: -len(pair[0]))):
        marks[chr(0xE000 + n)] = item  # one sign per dish, so "मसाला" in a dish name isn't read as spice
        text = text.replace(name, chr(0xE000 + n))
    for c in {c for c in text if c in marks}:  # "एक चिकन बिरयानी, पर बिरयानी रहने दीजिए": its short name, if no other dish ends the same
        short = cart.menu[marks[c]]["spoken"].split()[-1]
        if sum(cart.menu[marks[o]]["spoken"].split()[-1] == short for o in {o for o in text if o in marks}) == 1:
            text = re.sub(rf"(?<!\S){re.escape(short)}(?=[\s,।.?!]|$)", c, text)
    refused = {marks[c] for found in WITHOUT_RE.findall(text) for c in found if c in marks}  # "बिना रायता के"
    text = WITHOUT_RE.sub(" ", TELL_RE.sub(" ", COOKING_RE.sub(" ", text)))
    text = REQUEST_END_RE.sub(lambda m: f"{m[0]}, ", text).replace("?", " ?,")
    pieces = [p for p in CLAUSE_RE.split(text) if p.strip()]
    for n, piece in enumerate(pieces):
        named = {marks[c] for c in piece if c in marks}
        neither = NEITHER_RE.findall(piece)
        if len(neither) > 1 or neither and NEITHER_RE.match(piece.strip()):
            refused |= {marks[c] for c in neither}
        following = pieces[n + 1] if n + 1 < len(pieces) and not any(c in marks for c in pieces[n + 1]) else ""
        asked = QUESTION_RE.search(piece) or not SURE_RE.search(piece) and PRICE_RE.search(following)
        later_order = any(SEND_RE.search(p) and not NOT_WANTED_RE.search(p) and not any(c in marks for c in p) for p in pieces[n + 1:])
        if asked and not SEND_RE.search(piece) and not later_order:  # "है क्या? एक दे दीजिए" is an order
            refused |= named - {marks[c] for c in COUNTED_RE.findall(QUESTION_RE.split(piece)[0])}
        no = NOT_WANTED_RE.search(piece) or (n + 1 < len(pieces) and ONLY_REFUSED_RE.match(pieces[n + 1])
                                             and not NEW_COUNT_RE.match(", ".join(pieces[n + 1:])))
        if not no and not SURE_RE.search(piece):  # a list: "पनीर टिक्का, रायता हटा दीजिए"
            for later in pieces[n + 1:]:
                if not any(c in marks for c in later) or SURE_RE.search(NOT_WANTED_RE.split(later)[0]):
                    break
                if NOT_WANTED_RE.search(later):
                    no = True
                    break
        refused |= named if no else set()
    return refused


def nudge(cart: Cart, transcript: str, made: list[dict]) -> tuple[str, str]:
    """When the model answers in words but skipped a tool the turn clearly needed: (what to tell it, tool to force).

    A model can say 'I've added that' or 'your order is confirmed' without calling a tool, and the
    caller would believe it. The cart, not the model's words, decides what happened, so ask again.
    The tool is forced only where calling it can't do harm: a wrong name or address is refused by the cart."""
    tried = {c["name"] for c in made}
    named = [i for i in cart.heard_items(transcript) if i not in cart.lines
             and not any(c["name"] in ("add_item", "remove_item") and c["arguments"].get("item_id") == i for c in made)]
    if named:  # "गुलाब जामुन नहीं" names a dish the caller doesn't want
        refused = refused_items(cart, transcript)
        named = [i for i in named if i not in refused]
    if named:
        return f"(The caller asked for {', '.join(named)}. Call add_item for it before you reply.)", "add_item"
    if cart.placed:
        return "", ""
    if cart.reviewed and cart.reviewed[0] < cart.turn and cart.reviewed[1] == cart._snapshot() \
            and "place_order" not in tried:
        return ("(The caller has heard the read-back. If they said yes, call place_order now. "
                "If they want a change, make it with the tools.)"), ""
    if cart.lines and not cart.suggested:
        return "(Call suggest_addons now and offer the caller only what it returns.)", "suggest_addons"
    if cart.suggested == cart.turn and cart.picks:
        return "", ""  # the caller hasn't answered the add-on offer yet, so the read-back waits
    if cart.lines and cart.details and "review_order" not in tried:
        return "(Items, name and delivery or pickup are all known. Call review_order now.)", "review_order"
    if cart.lines and not cart.details and "set_order_type" not in tried:
        return ("(Read everything the caller has said on this call. If they already gave their name and said "
                "delivery or pickup, call set_order_type now instead of asking again.)"), "set_order_type"
    return "", ""


def stray_items(cart: Cart, reply: str, made: list[dict]) -> list[str]:
    """Dishes the reply names that are neither in the cart nor offered this turn (an add-on or a sold-out swap)."""
    offered = set(cart.picks if cart.suggested == cart.turn else [])
    for c in made:
        offered.update(c["result"].get("offer_instead", []))
        if c["name"] == "remove_item":  # "I've taken the paneer tikka out" names it too
            offered.add(c["arguments"].get("item_id"))
    return [cart.menu[i]["spoken"] for i in cart.heard_items(reply) if i not in cart.lines and i not in offered]


def evon_turn(llm, usage: dict, messages: list[dict], tools: list[dict], cart: Cart,
              transcript: str) -> tuple[list[dict], str]:
    """Let the LLM call tools until it has something to say. Returns (tool calls made, its reply)."""
    made, nudged, choice, rephrased, doubted = [], 0, "auto", False, False
    for _ in range(10):  # a turn rarely needs more than three tool rounds; stop a loop early
        message = ask_evon(llm, usage, messages, tools, choice)
        messages.append(message.model_dump(exclude_none=True))
        choice = "auto"
        if not message.tool_calls:
            reply = TAG_RE.sub("", message.content or "").replace("*", "").strip()  # spoken: drop stray markup
            hint, force = nudge(cart, transcript, made) if nudged < 3 else ("", "")
            added = {c["arguments"].get("item_id") for c in made if c["name"] == "add_item" and c["result"].get("ok")}
            dropped = sorted(added & set(cart.lines) & refused_items(cart, transcript)) if not cart.placed and not doubted else []
            if dropped:  # "एक चिकन बिरयानी, पर बिरयानी रहने दीजिए": added, though the caller took it back
                doubted = True
                hint, force = (f"(The caller may have said no to {', '.join(dropped)} in that same sentence. Read it again. If they don't want it, "
                               "call remove_item now. If they do, change nothing.)"), ""
            if hint:
                messages.append({"role": "user", "content": hint})
                nudged += 1
                # Evon refuses tool_choice "required" when there is more than one tool, so name the function.
                choice = {"type": "function", "function": {"name": force}} if force else "auto"
                continue
            if reply and not in_devanagari(reply):
                # The model can answer in English or Hinglish letters even when asked for Hindi. Ask once more.
                messages.append({"role": "user", "content": "(Say that again in Hindi, in Hindi script.)"})
                continue
            wrong = stray_items(cart, reply, made)
            if wrong and not rephrased:
                # The model can say "I've added mutton korma" right after the cart refused it. Ask once more.
                rephrased = True
                messages.append({"role": "user", "content": f"(Your reply mentions {', '.join(wrong)}, which is not "
                                 "in the cart and not on offer. Say it again without mentioning it.)"})
                continue
            return made, reply
        for call in message.tool_calls:
            result = call_tool(cart, call.function.name, call.function.arguments)
            try:
                arguments = json.loads(call.function.arguments or "{}")
            except ValueError:
                arguments = {"raw": call.function.arguments}
            made.append({"name": call.function.name, "arguments": arguments, "result": result})
            messages.append({"role": "tool", "tool_call_id": call.id,
                             "content": json.dumps(result, ensure_ascii=False)})
    return made, ""  # no answer after ten rounds: hand the call to a person


def replay_turn(record: dict, cart: Cart) -> tuple[list[dict], str]:
    """--no-llm: run the tool calls a live run made (sample_evon_turns.json) against the cart, for free."""
    made = [dict(c, result=call_tool(cart, c["name"], c["arguments"])) for c in record["tool_calls"]]
    return made, record["reply"]


# ---------------------------------------------------------------------------
# make-sample: three callers, voiced by Timbre 3
# ---------------------------------------------------------------------------

def turn_file(audio_dir: Path, call: dict, n: int) -> Path:
    return audio_dir / call["id"] / f"turn_{n}.wav"


def load_calls(path: Path) -> list[dict]:
    calls = json.loads(path.read_text(encoding="utf-8"))["calls"]
    ids = [c["id"] for c in calls]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Two calls share an id in {path.name}. Give every call its own id.")
    for call in calls:
        if not re.fullmatch(r"[A-Za-z0-9_]+", call["id"]):
            raise ValueError(f"Call id '{call['id']}' must be letters, numbers and _ only.")
        if not call["turns"]:
            raise ValueError(f"Call {call['id']} has no turns.")
    return calls


def make_sample(calls_path: Path, out: Path) -> None:
    calls = load_calls(calls_path)
    for call in calls:
        check_voice(call["voice"], call["id"])
        for text in call["turns"]:
            check_tags(text)
    client, billable = TimbreClient(), 0
    for call in calls:
        for n, text in enumerate(call["turns"], start=1):
            path = turn_file(out, call, n)
            client.synthesize(text, voice=call["voice"], model=MODEL, language=call["language"],
                              audio_config=AUDIO, output_file=path)
            billable += len(text)
            print(f"  {call['id']:<22} turn {n}  {seconds_of(path):4.1f}s  {text}")
    print(f"Saved {sum(len(c['turns']) for c in calls)} caller turns to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# answer: every call, turn by turn
# ---------------------------------------------------------------------------

def kitchen_ticket(cart: Cart) -> str:
    """What the kitchen printer gets: English dish names, quantities, and where it goes."""
    p = cart.placed
    lines = [f"ORDER {p['order']}  {p['order_type'].upper()}  ready in {p['minutes']} min",
             f"{p['customer_name']}  {p['phone']}"]
    if p["order_type"] == "delivery":
        lines.append(f"{p['address']}, {p['area']}" if p["area"] not in p["address"] else p["address"])
    lines.append("-" * 32)
    lines += [f"{q:>3} x {cart.menu[i]['name']}" for i, q in p["items"].items()]
    lines.append("-" * 32)
    if p["delivery_fee"]:
        lines.append(f"Delivery fee  Rs {p['delivery_fee']}")
    lines.append(f"TOTAL  Rs {p['total']}  (cash on {'delivery' if p['order_type'] == 'delivery' else 'pickup'})")
    return "\n".join(lines) + "\n"


def open_list(path: Path, columns: list[str]) -> None:
    """Get a list such as orders.csv ready before the first paid request. Rows from earlier runs stay in it.
    If someone changed its columns, that file is kept under a new name and a new list is started."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        try:
            with open(path, newline="", encoding="utf-8-sig") as f:
                same = next(csv.reader(f), None) == columns
        except UnicodeDecodeError:  # saved by a spreadsheet program in another encoding
            same = False
        if same:
            ends_well = path.read_bytes().endswith(b"\n")
            with open(path, "ab") as f:  # also fails here, before anything is paid for, if the file is locked
                f.write(b"" if ends_well else b"\r\n")
            return
        kept, n = path.with_name(f"{path.stem}_{datetime.datetime.now():%Y%m%d-%H%M%S}{path.suffix}"), 1
        while kept.exists():
            n += 1
            kept = path.with_name(f"{path.stem}_{datetime.datetime.now():%Y%m%d-%H%M%S}_{n}{path.suffix}")
        path.rename(kept)
        print(f"Note: the columns of {path.name} were changed, so it is kept as {kept.name} and a new {path.name} is started.")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Hindi
        csv.writer(f).writerow(columns)


def add_row(path: Path, columns: list[str], row: dict) -> None:
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=columns).writerow(row)


def first_column(paths) -> list[str]:
    """The first value of every row in these lists, to see which numbers earlier runs gave out."""
    found = []
    for path in paths:
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
            found += [row[0].strip() for row in csv.reader(f) if row]
    return found


ORDER_COLUMNS = ["order", "call", "phone", "name", "type", "address", "area", "items", "subtotal", "delivery_fee",
                 "total", "ready_in_min"]


def carry_on_numbers(shop: dict, out: Path) -> None:
    """Start after the highest order number already in this folder, so two customers never hold the same number."""
    used = [p.stem for p in (out / "tickets").glob("*.txt")] + first_column(out.glob("orders*.csv"))
    used = [int(number) for number in used if re.fullmatch(r"[0-9]+", number)]
    if used and max(used) >= shop["next_order"]:
        shop["next_order"] = max(used) + 1
        print(f"Note: {out} already has orders up to {max(used)}. They are kept, and this run starts at "
              f"{shop['next_order']}. To start a separate list, use another --out folder.")


def answer(args) -> None:
    shop = load_restaurant(args.restaurant)
    calls = load_calls(args.calls)
    for call in calls:
        for n in range(1, len(call["turns"]) + 1):
            if not turn_file(args.audio, call, n).exists():
                raise ValueError(f"{turn_file(args.audio, call, n)} is missing. Run make-sample first.")

    llm, replay, usage = None, {}, {"calls": 0, "tokens": 0}
    if args.llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_api_key(), max_retries=0)
    else:
        replay = json.loads(args.replay.read_text(encoding="utf-8"))
        gaps = [c["id"] for c in calls if len(replay.get(c["id"], [])) < len(c["turns"])]
        if gaps:  # checked up front, so a replay never stops halfway through a paid run
            raise ValueError(f"{args.replay.name} has no saved LLM turns for {', '.join(gaps)}. "
                             "Run without --no-llm for your own calls.")

    client = TimbreClient()
    tools = tool_specs(shop)
    log, orders, evon_turns = [], [], {}
    billable, prisma_seconds, everything = 0, 0.0, b""
    gap = bytes(int(0.5 * RATE) * 2)
    tickets, order_list = args.out / "tickets", args.out / "orders.csv"
    carry_on_numbers(shop, args.out)
    open_list(order_list, ORDER_COLUMNS)
    for call in calls:
        cart = Cart(shop, call["phone"])
        cart.check_names = llm is not None  # the dry run's pretend Prisma never hears a name
        messages =[{"role": "system", "content": system_prompt(shop)}]
        print(f"Call {call['id']} from {call['phone']}:")
        conversation, status = b"", "no order"
        for n in range(1, len(call["turns"]) + 1):
            cart.turn = n
            audio = turn_file(args.audio, call, n)
            transcript = transcribe(audio, shop, client.api_key)
            prisma_seconds += seconds_of(audio)
            cart.heard += " " + transcript
            messages.append({"role": "user", "content": f"{transcript}\n\n{state_note(cart)}".strip()})
            if llm is not None:
                made, reply = evon_turn(llm, usage, messages, tools, cart, transcript)
            else:
                made, reply = replay_turn(replay[call["id"]][n - 1], cart)
            evon_turns.setdefault(call["id"], []).append(
                {"tool_calls": [{"name": c["name"], "arguments": c["arguments"]} for c in made], "reply": reply})

            # What the caller hears: approved sentences for the read-back and the order, so prices can't drift.
            ok = {c["name"] for c in made if c["result"].get("ok")}
            if "place_order" in ok:
                spoken, status = placed(cart), f"order {cart.placed['order']} placed"
            elif "hand_to_staff" in ok or not reply and "review_order" not in ok:
                spoken, status = shop["say"]["handoff"], "handed to staff"
            elif "review_order" in ok:
                spoken, status = readback(cart), "read back, waiting for yes"
            else:
                spoken = f"{sold_out(cart, made)} {reply}".strip()
            check_tags(spoken)
            reply_path = args.out / "calls" / call["id"] / f"reply_{n}.wav"
            client.synthesize(spoken, voice=shop["voice"], model=MODEL, language=shop["language"],
                              audio_config=AUDIO, output_file=reply_path)
            billable += len(spoken)

            print(f"  caller           {transcript}")
            for c in made:
                result = c["result"]
                outcome = "ok" if result.get("ok") else result.get("problem", "?")
                extra = result.get("offer_instead") or [s["item_id"] for s in result.get("suggest", [])] or ""
                if c["name"] == "place_order" and result.get("ok"):
                    extra = f"order {result['order_number']}"
                shown = ", ".join(str(v) for v in c["arguments"].values() if v != "")
                print(f"    tool  {c['name']}({shown}) -> {outcome} {extra}".rstrip())
            print(f"  restaurant {seconds_of(reply_path):5.1f}s  {' '.join(TAG_RE.sub('', spoken).split())}")
            log.append({"call": call["id"], "phone": call["phone"], "turn": n, "transcript": transcript,
                        "tool_calls": made, "llm_reply": reply, "spoken": spoken,
                        "reply_file": str(reply_path.relative_to(args.out)), "cart": cart.view(), "status": status})
            rate, pcm = read_wav(audio)
            if rate == RATE:  # caller, then the restaurant's reply: one file to hear the whole call
                conversation += pcm + gap + read_wav(reply_path)[1] + gap
        if cart.placed:
            p = cart.placed
            tickets.mkdir(parents=True, exist_ok=True)
            (tickets / f"{p['order']}.txt").write_text(kitchen_ticket(cart), encoding="utf-8")
            orders.append({"order": p["order"], "call": call["id"], "phone": p["phone"], "name": p["customer_name"],
                           "type": p["order_type"], "address": p["address"], "area": p["area"],
                           "items": "; ".join(f"{q} x {shop['menu'][i]['name']}" for i, q in p["items"].items()),
                           "subtotal": p["subtotal"], "delivery_fee": p["delivery_fee"], "total": p["total"],
                           "ready_in_min": p["minutes"]})
            add_row(order_list, ORDER_COLUMNS, orders[-1])  # saved call by call, so a later failure loses no order
        write_wav(args.out / "calls" / call["id"] / "conversation.wav", conversation)
        everything += conversation + gap * 2
        print(f"  -> {status}")

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "calls.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "evon_turns.json").write_text(json.dumps(evon_turns, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_wav(args.out / "conversation.wav", everything)
    print(f"Saved orders.csv, tickets, calls.json and conversation.wav to {args.out}. "
          f"{len(orders)} order(s) placed. Billable characters: {billable}. "
          f"Audio sent to Prisma: {prisma_seconds:.1f} s. Evon: {usage['calls']} calls, {usage['tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample callers with Timbre 3")
    m.add_argument("--calls", type=Path, default=HERE / "sample_calls.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_calls")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    a = sub.add_parser("answer", help="answer every call: Prisma, the LLM with cart tools, Timbre")
    a.add_argument("--calls", type=Path, default=HERE / "sample_calls.json", help="who called, from which number")
    a.add_argument("--audio", type=Path, default=HERE / "sample_calls",
                   help="folder with CALL_ID/turn_N.wav for every call (16-bit mono, up to 30 s each)")
    a.add_argument("--restaurant", type=Path, default=HERE / "restaurant.json")
    a.add_argument("--out", type=Path, default=HERE / "out")
    a.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays the tool calls saved in --replay instead of asking the LLM (free)")
    a.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_calls", args.force)
        make_sample(args.calls, args.out)
    else:
        answer(args)


if __name__ == "__main__":
    run(main)
