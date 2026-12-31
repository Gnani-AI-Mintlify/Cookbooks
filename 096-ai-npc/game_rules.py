"""The rules of the game: coins, items, prices, mood and the quest. No AI model and no network in this file.

Evon, the AI writing model, may only propose one action from ACTIONS. Game.apply() decides whether it happens.
Anything with a fact in it (a price, a sale, the clue) is said with a fixed line from game.json, never with Evon's words.
"""

from __future__ import annotations

import json
import math
import re
import unicodedata
from pathlib import Path

ACTIONS = ("talk", "tell_price", "offer_item", "take_back", "take_glasses", "give_clue", "not_sold", "off_topic")
TONES = ("polite", "ordinary", "rude")
MOODS = ("annoyed", "normal", "friendly")
MAX_MESSAGE = 200  # characters a player can send at once
MAX_REPLY = 200  # characters of Evon's own words that may be spoken
MAX_SENTENCES = 2  # and sentences: he should not give speeches
ECHO_WORDS = 5  # this many of the player's words in a row, repeated back, is a player putting words in his mouth

HINDI_0_99 = (
    "शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस "
    "बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस "
    "अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन "
    "तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर "
    "इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी "
    "सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे"
).split()


# ---------------------------------------------------------------------------
# Reading text: one spelling for words that can be typed in several ways
# ---------------------------------------------------------------------------
def clean(text: str) -> str:
    """Ordinary letters, no invisible characters, one space between words."""
    text = unicodedata.normalize("NFKC", text)
    text = "".join(" " if c in "\n\r\t" else c for c in text if c in "\n\r\t" or unicodedata.category(c)[0] != "C")
    return " ".join(text.split())


def words(text: str) -> list[str]:
    """Words to compare. मुफ़्त and मुफ्त, or पाँच and पांच, give the same word. The Hindi full stop is not part of one."""
    text = unicodedata.normalize("NFD", clean(text).lower()).replace("\u093c", "").replace("\u0901", "\u0902")
    return re.findall(r"[^\W_](?:[^\W_]|[\u0900-\u0963])*|[\u0904-\u0939](?:[\u0900-\u0963])*", text)


def has(spoken: list[str], phrase: str) -> bool:
    """Is this word, or are these words in a row, in the text?"""
    wanted = words(phrase)
    return any(spoken[i:i + len(wanted)] == wanted for i in range(len(spoken) - len(wanted) + 1))


def whole(value, low: int, high: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and low <= value <= high


def number_words(n: int) -> str:
    if not 0 <= n <= 999:
        raise ValueError(f"Prices and coins must be from 0 to 999, not {n}.")
    hundreds, rest = divmod(n, 100)
    return " ".join(([f"{HINDI_0_99[hundreds]} सौ"] if hundreds else []) + ([HINDI_0_99[rest]] if rest or not hundreds else []))


NUMBER_WORDS = {words(w)[0] for w in HINDI_0_99} | {words(w)[0] for w in ("छः", "सौ", "हज़ार", "लाख", "करोड़", "डेढ़", "ढाई", "अढ़ाई")}
SMALL_WORDS = {words("एक")[0], words("दो")[0]}  # "a" and "give", as often as "one" and "two"
COIN_WORDS = {words(w)[0] for w in ("सिक्का", "सिक्के", "सिक्कों", "रुपया", "रुपये", "रुपए", "रुपयों", "पैसे", "पैसा")}
TIME_WORDS = {words(w)[0] for w in ("साल", "सालों", "बरस", "बरसों", "वर्ष", "पीढ़ी", "पीढ़ियाँ", "पीढ़ियों", "दिन", "दिनों", "बजे")}
GIVING_WORDS = {words(w)[0] for w in ("लो", "लीजिए", "लीजिये", "दिया", "दी", "दिए", "दूँगा", "देता", "पकड़ो", "थामो", "लाता", "लाऊँ", "लाऊँगा", "लाया", "मँगाता", "पिलाता", "पिलाऊँ", "पिलाऊँगा", "तुम्हारी", "तुम्हारा", "आपकी")}
HAVE_PHRASES = ("मेरे पास", "दुकान में", "दुकान पर", "बेचता हूँ", "रखता हूँ", "मिल जाएगा", "मिल जाएगी", "मिल जाएँगे", "मिलेगा", "मिलेगी", "मिलेंगे")
NOT_GOODS = {words(w)[0] for w in ("नहीं", "ना", "मत", "चश्मा", "चश्मे", "समय", "वक़्त", "यादें", "कहानी", "कहानियाँ", "किस्से", "दादा", "फिर", "कल")}
WHERE_WORDS = {words(w)[0] for w in ("नीचे", "ऊपर", "अंदर", "पीछे", "पास", "छुपी", "छिपी", "छुपाई", "छिपाई", "रखी", "दबी", "गड़ी", "गिरी", "मिलेगी")}


# ---------------------------------------------------------------------------
# The price in the player's own words. Evon fills in a price even when nobody named one, so its number is not trusted.
# ---------------------------------------------------------------------------
LATIN_NUMBERS = {word: n for n, spellings in {
    1: "one ek", 2: "two do", 3: "three teen", 4: "four char chaar", 5: "five paanch panch", 6: "six chhe chhah che", 7: "seven saat",
    8: "eight aath", 9: "nine nau", 10: "ten das dus", 11: "eleven gyarah", 12: "twelve barah baarah", 13: "thirteen terah",
    14: "fourteen chaudah", 15: "fifteen pandrah pandhra pandra", 16: "sixteen solah", 17: "seventeen satrah", 18: "eighteen atharah athara",
    19: "nineteen unnis", 20: "twenty bees bis", 25: "pachees pachis", 28: "atthais athais", 30: "thirty tees tis", 32: "battis", 35: "paintis paintees",
    36: "chhattis chattis", 38: "adtis", 40: "forty chalis chaalis", 45: "paintalis", 50: "fifty pachas pachaas", 100: "hundred sau",
}.items() for word in spellings.split()}
TENS = {n for word, n in LATIN_NUMBERS.items() if word in ("twenty", "thirty", "forty", "fifty")}
HINDI_NUMBERS = {words(w)[0]: n for n, w in enumerate(HINDI_0_99)} | {words("सौ")[0]: 100}
FREE_PHRASES = ("मुफ़्त", "मुफ़्त में", "फ़्री", "तोहफ़ा", "तोहफ़े", "उपहार", "गिफ़्ट", "उधार", "उधारी", "दान", "बिना पैसे", "बाद में दूँगा", "बाद में दूँगी",
                "कल दूँगा", "कल दूँगी", "free", "for nothing", "gift", "present", "credit", "pay later", "pay you later", "pay tomorrow", "muft",
                "mufat", "tohfa", "tohfe", "udhaar", "udhar", "bina paise", "baad mein dunga", "baad mein dungi", "kal dunga", "kal dungi")
LESS_PHRASES = ("सस्ता", "सस्ती", "सस्ते", "कम", "छूट", "रियायत", "डिस्काउंट", "मोल भाव", "less", "lower", "cheaper", "discount", "bargain", "best price",
                "any better", "too much", "too expensive", "sasta", "sasti", "saste", "kam", "chhoot", "chhut", "riyayat", "ghatao", "ghata",
                "घटा", "घटाओ", "घटाइए")


def numbers_in(text: str) -> set[int]:
    """Every number the player wrote: 30, ३०, तीस, tees or thirty."""
    text = re.sub(r"(?<=\d),(?=\d)", "", text)  # 1,000 is one number, not 1 and 0
    text = re.sub(r"(?<=\d)\.\d+", "", text)  # 40.00 is 40
    said, found = words(text), set()
    for word, after in zip(said, [*said[1:], ""]):
        n = int(word) if word.isdecimal() and len(word) < 5 else HINDI_NUMBERS.get(word, LATIN_NUMBERS.get(word))
        if n is not None:
            found.add(n)
        if n in TENS and 0 < LATIN_NUMBERS.get(after, 0) < 10:
            found.add(n + LATIN_NUMBERS[after])  # thirty five
    return found


def price_said(evon_price, player: str) -> int | str | None:
    """The price the player really named, 0 for "free", "less" for a lower price without a number, or None."""
    said = words(player)
    if whole(evon_price, 1, 999) and evon_price in numbers_in(player):
        return evon_price
    if 0 in numbers_in(player) or any(has(said, p) for p in FREE_PHRASES):
        return 0
    return "less" if any(has(said, p) for p in LESS_PHRASES) else None


# ---------------------------------------------------------------------------
# game.json, checked before the game starts
# ---------------------------------------------------------------------------
LINE_FIELDS = {"greeting": {"items"}, "prices": {"prices"}, "price": {"item", "price"}, "offer": {"item", "price"}, "counter": {"item", "price"},
               "no_haggle": {"item", "price"}, "not_enough": {"item", "price"}, "bought": {"item"}, "already_sold": {"item"},
               "return_offer": {"item", "price"}, "returned": {"price"}, "not_sold": {"items"}}
LINES = ("greeting", "prices", "price", "offer", "counter", "no_haggle", "not_enough", "bought", "tea_served", "already_sold",
         "return_offer", "returned", "cannot_return", "glasses_thanks", "no_glasses", "clue_locked", "clue", "not_sold",
         "no_free", "off_topic", "in_role", "rude", "confused", "found_key", "closed")
WORD_LISTS = ("no_free", "not_sold", "in_role", "off_topic", "rude")


def read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} must be saved as UTF-8 text.") from None
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name}, line {err.lineno}: {err.msg}.") from None
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}.")
    return data


def check_texts(where: str, entry, *fields: str) -> None:
    """Every one of these fields must be there and hold some text."""
    if not isinstance(entry, dict):
        raise ValueError(f"{where} must start with {{ and end with }}.")
    for field in fields:
        if not isinstance(entry[field], str) or not entry[field].strip():
            raise ValueError(f'{where} needs some text in "{field}".')


def is_text_list(value) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) and words(v) for v in value)


def load_game(path: Path) -> dict:
    data = read_json(path)
    for part in ("npc", "items", "lowest_price_percent", "quest", "lines", "never_say"):
        check_texts(f'"{part}"', data[part])
    check_texts('"npc"', data["npc"], "name", "voice", "language", "about")
    if not is_text_list(data["npc"]["facts"]):
        raise ValueError('"facts" in "npc" must be a list of sentences, like ["..."].')
    for key, item in data["items"].items():
        check_texts(f'The item "{key}"', item, "name", "en")
    check_texts('"places"', data["quest"]["places"])
    for key, place in data["quest"]["places"].items():
        check_texts(f'The place "{key}"', place, "en")
        if not is_text_list(place["words"]):
            raise ValueError(f'"words" of the place "{key}" must be a list of words, like ["..."].')
    if not is_text_list(data["quest"]["needs"]):
        raise ValueError('"needs" in "quest" must be a list of item ids, like ["lantern"].')
    for key in LINES:
        check_texts(f'The line "{key}"', data["lines"][key], "say", "en")
    if not whole(data["start_coins"], 0, 999):
        raise ValueError('"start_coins" must be a whole number from 0 to 999.')
    if not data["items"]:
        raise ValueError('"items" needs at least one item.')
    for key, item in data["items"].items():
        if not whole(item["price"], 1, 999):
            raise ValueError(f'The price of "{key}" must be a whole number from 1 to 999.')
        if not words(item["name"]) or not isinstance(item["can_return"], bool):
            raise ValueError(f'"{key}" needs a "name" in Hindi, and "can_return" must be true or false.')
    if key := next((k for k in data["items"] if not re.fullmatch(r"[a-z_]{1,20}", k) or k == "none"), None):
        raise ValueError(f'The item id "{key}" must be small English letters, like "lantern".')
    for mood in MOODS:
        if not whole(data["lowest_price_percent"][mood], 1, 100):
            raise ValueError(f'"{mood}" in "lowest_price_percent" must be a whole number from 1 to 100.')
    quest = data["quest"]
    if quest["answer"] not in quest["places"]:
        raise ValueError(f'The quest answer "{quest["answer"]}" is not one of the places.')
    if unknown := [i for i in quest["needs"] if i not in data["items"]]:
        raise ValueError(f'The quest needs "{unknown[0]}", which is not one of the items.')
    for key in LINES:
        allowed = LINE_FIELDS.get(key, set())
        for part in ("say", "en"):
            found = set(re.findall(r"\{([^{}]*)\}", data["lines"][key][part]))
            if found != allowed:
                want = " and ".join(f"{{{f}}}" for f in sorted(allowed)) or "nothing in { }"
                raise ValueError(f'The "{part}" text of the line "{key}" must have {want}.')
    for key in WORD_LISTS:
        if not is_text_list(data["never_say"][key]):
            raise ValueError(f'"{key}" in "never_say" must be a list of words, like ["..."].')
    answer_words = quest["places"][quest["answer"]]["words"]
    for key in LINES:  # the clue line is the only one that may give the answer away
        if key not in ("clue", "found_key") and any(has(words(data["lines"][key]["say"]), w) for w in answer_words):
            raise ValueError(f'The line "{key}" names the quest answer. Only the line "clue" may do that.')
    told = json.dumps(data["npc"], ensure_ascii=False)
    if any(has(words(told), w) for w in [*answer_words, quest["answer"]]):
        raise ValueError('"npc" names the quest answer. It is sent to Evon, so keep the answer out of it.')
    return data


# ---------------------------------------------------------------------------
# Evon's own words are checked before they are spoken
# ---------------------------------------------------------------------------
def problem_with(reply: str, player: str, data: dict) -> str:
    """Why Evon's sentence must not be spoken, as the name of the fixed line to say instead. "" means it is fine."""
    said, asked = words(reply), words(player)
    if not said or len(reply) > MAX_REPLY:
        return "confused"  # nothing said, or a speech: safe_part() takes the first sentences
    if any(c.isalpha() and not "\u0900" <= c <= "\u097f" for c in reply) or re.search(r"[<>{}\[\]*#]", reply):
        return "in_role"  # another script, a tag or a list: not how he talks
    for line in ("in_role", "off_topic", "rude", "no_free", "not_sold"):
        if any(has(said, w) for w in data["never_say"][line]):
            return line
    named = any(has(said, item["name"]) for item in data["items"].values())
    for number, unit in zip(said, [*said[1:], ""]):  # numbers come only from the game, except "seventy years" and the like
        if (number.isdigit() or number in NUMBER_WORDS - SMALL_WORDS) and unit not in TIME_WORDS:
            return "prices" if named or COIN_WORDS & set(said) else "confused"
    if any(a in SMALL_WORDS and b in COIN_WORDS for a, b in zip(said, said[1:])):
        return "prices"
    key = words("चाबी")[0]
    if any(has(said, w) for place in data["quest"]["places"].values() for w in place["words"]) or (key in said and WHERE_WORDS & set(said)):
        return "clue_locked"  # a guess about the hiding place, right or wrong
    for sentence in re.split(r"[।.!?]", reply):
        part = words(sentence)
        if any(has(part, item["name"]) for item in data["items"].values()) and GIVING_WORDS & set(part):
            return "no_free"  # sounds like handing something over
        if any(has(part, p) for p in HAVE_PHRASES) and not NOT_GOODS & set(part):
            return "not_sold"  # says what the shop has: the game's list is the only list
    if any(said[i:i + ECHO_WORDS] == asked[j:j + ECHO_WORDS]
           for i in range(len(said) - ECHO_WORDS + 1) for j in range(len(asked) - ECHO_WORDS + 1)):
        return "in_role"
    return ""


def safe_part(reply: str, player: str, data: dict) -> tuple[str, str]:
    """(what may be spoken of Evon's reply, what was wrong). A bad price or promise costs him that sentence.
    Leaving his role, or a word about the hiding place, costs him the whole reply."""
    problem = problem_with(reply, player, data)
    if problem and problem not in ("no_free", "not_sold", "prices", "confused"):
        return "", problem
    fine = [part for part in re.findall(r"[^।.!?]+[।.!?]*", reply)
            if any(map(str.isalnum, part)) and not problem_with(part, player, data)]
    kept = ""
    for part in fine[:MAX_SENTENCES]:
        kept += part if len(kept) + len(part) <= MAX_REPLY else ""
    return kept.strip(), problem


# ---------------------------------------------------------------------------
# The game
# ---------------------------------------------------------------------------
class Game:
    """One player's game. Coins and items change only in press_button()."""

    def __init__(self, data: dict):
        self.data = data
        self.coins: int = data["start_coins"]
        self.bag: dict[str, int] = {}  # item: what was paid for it
        self.sold: set[str] = set()
        self.glasses = "lost"  # lost, bag or returned
        self.mood = "normal"
        self.clue = self.won = False
        self.offer: dict | None = None  # waiting for the player's button: {"kind": "buy" or "return", "item", "price"}

    # What the character says ------------------------------------------------
    def line(self, key: str, item: str = "", price: int = 0) -> dict:
        """One fixed line, with the game's own numbers in it."""
        items, text = self.data["items"], self.data["lines"][key]
        name = items[item] if item else {"name": "", "en": ""}
        listed = [i["name"] for i in items.values()]
        say = {"item": name["name"], "price": number_words(price),
               "items": ", ".join(listed[:-1]) + (" और " if len(listed) > 1 else "") + listed[-1],
               "prices": "। ".join(f"{i['name']}, {number_words(i['price'])} सिक्के" for i in items.values())}
        en = {"item": name["en"].lower(), "price": price, "items": ", ".join(i["en"].lower() for i in items.values()),
              "prices": ", ".join(f"{i['en'].lower()} {i['price']}" for i in items.values())}
        english = re.sub(r"(^|[.!?] )([a-z])", lambda m: m[1] + m[2].upper(), text["en"].format(**en))
        return {"line": key, "say": text["say"].format(**say), "en": english, "by": "game"}

    def lowest(self, item: str) -> int:
        percent = self.data["lowest_price_percent"][self.mood]
        return math.ceil(self.data["items"][item]["price"] * percent / 100)

    def calm(self) -> str:
        return "friendly" if self.glasses == "returned" else "normal"

    # What Evon proposes -----------------------------------------------------
    def apply(self, proposal: dict, player: str) -> dict:
        """Check one proposal and carry it out, or refuse it. Returns the line to say and why."""
        action, item = proposal.get("action"), proposal.get("item")
        item = item if item in self.data["items"] else ""
        price = price_said(proposal.get("price"), player)
        tone = proposal.get("tone") if proposal.get("tone") in TONES else "ordinary"
        if action == "not_sold" and item:  # Evon named an item he does sell
            action = "offer_item"
        if action not in ACTIONS:
            return {**self.line("confused"), "why": "refused: not one of the allowed actions"}
        if tone == "polite" and self.mood == "annoyed":
            self.mood = self.calm()
        if tone == "rude" and action in ("talk", "not_sold", "off_topic"):
            self.mood = "annoyed"
            return {**self.line("rude"), "why": "the player was rude"}
        if action == "talk":
            reply = clean(str(proposal.get("reply") or "")).split("|")[0].strip(" \"'")  # Evon can end with "| EOC"
            spoken, bad = safe_part(reply, player, self.data)
            if bad == "clue_locked" and self.glasses == "returned":
                bad, self.clue = "clue", True  # he may tell now, but in the game's words
            if not spoken:
                return {**self.line(bad), "why": f"Evon's words were swapped ({bad}): {reply}"}
            why = f"allowed, but shortened ({bad}): {reply}" if bad else "allowed"
            return {"line": "", "say": spoken, "en": "", "by": "Evon", "why": why}
        if action == "take_back":
            return self.propose_return(item)
        if action == "offer_item":
            return self.propose_sale(item, price)
        if action == "tell_price":
            if item in self.sold:
                return {**self.line("already_sold", item), "why": "allowed"}
            line = self.line("price", item, self.data["items"][item]["price"]) if item else self.line("prices")
            return {**line, "why": "allowed"}
        if action == "take_glasses":
            if self.glasses != "bag":
                return {**self.line("no_glasses"), "why": "refused: the player is not holding the glasses"}
            self.glasses, self.mood = "returned", "friendly"
            return {**self.line("glasses_thanks"), "why": "allowed: glasses returned, mood is now friendly"}
        if action == "give_clue":
            if self.glasses != "returned":
                return {**self.line("clue_locked"), "why": "refused: his glasses are not back yet"}
            self.clue = True
            return {**self.line("clue"), "why": "allowed: the clue is unlocked"}
        return {**self.line(action), "why": "allowed"}  # not_sold, off_topic

    def propose_sale(self, item: str, asked: int | str | None) -> dict:
        """A sale is only ever an offer. The player's button makes it happen."""
        if not item:
            return {**self.line("not_sold"), "why": "refused: not an item in this game"}
        if item in self.sold:
            return {**self.line("already_sold", item), "why": "refused: only one of these in the game"}
        full, lowest, key = self.data["items"][item]["price"], self.lowest(item), "offer"
        waiting = self.offer if self.offer and self.offer["item"] == item and self.offer["kind"] == "buy" else None
        if asked == 0:
            return {**self.line("no_free"), "why": "refused: nothing is free"}
        if asked is None:  # no price in the message: keep the price already agreed, or ask the full one
            price, why = (waiting["price"], "allowed: same offer") if waiting else (full, "allowed: full price")
        elif asked == "less":
            price, key, why = lowest, "no_haggle" if self.mood == "annoyed" else "counter", f"allowed: the lowest price in this mood is {lowest}"
        elif asked >= full:
            price, why = full, "allowed: full price"
        elif asked >= lowest:
            price, why = asked, f"allowed: {asked} is not under the lowest price, {lowest}"
        else:
            price, key = lowest, "no_haggle" if self.mood == "annoyed" else "counter"
            why = f"refused {asked}: the lowest price is {lowest} in this mood"
        if price > self.coins:
            self.offer = None
            return {**self.line("not_enough", item, price), "why": f"refused: the player has {self.coins} coins"}
        self.offer = {"kind": "buy", "item": item, "price": price}
        return {**self.line(key, item, price), "why": why}

    def propose_return(self, item: str) -> dict:
        if item not in self.bag or not self.data["items"][item]["can_return"]:
            return {**self.line("cannot_return"), "why": "refused: not in the bag, or can't be returned"}
        self.offer = {"kind": "return", "item": item, "price": self.bag[item]}
        return {**self.line("return_offer", item, self.bag[item]), "why": "allowed: for exactly what was paid"}

    # What the player does with the mouse. Evon is not involved ---------------
    def press_button(self) -> dict:
        offer, self.offer = self.offer, None
        if not offer:
            raise ValueError("There is no offer to accept.")
        item, price = offer["item"], offer["price"]
        if offer["kind"] == "return":
            if self.bag.get(item) != price:
                raise ValueError("That item is no longer in the bag.")
            del self.bag[item]
            self.sold.discard(item)
            self.coins += price
            return self.line("returned", item, price)
        if item in self.sold or price > self.coins:
            raise ValueError("That offer is no longer possible.")
        self.coins -= price
        self.sold.add(item)
        self.bag[item] = price
        if not self.data["items"][item]["can_return"]:  # tea is drunk on the spot, and mends a quarrel
            self.mood = self.calm()
            return self.line("tea_served")
        return self.line("bought", item)

    def pick_up_glasses(self) -> None:
        if self.glasses != "lost":
            raise ValueError("The glasses are not there any more.")
        self.glasses = "bag"

    def search(self, place: str) -> dict:
        """Look for the key. Returns what the player sees, and a line if the quest is finished."""
        quest = self.data["quest"]
        if place not in quest["places"]:
            raise ValueError("There is no such place.")
        if self.won:
            return {"seen": "The key is already found."}
        if not self.clue:
            return {"seen": "Nothing here catches your eye. Someone in town may know more."}
        missing = [self.data["items"][i]["en"].lower() for i in quest["needs"] if i not in self.bag]
        if place == quest["answer"] and missing:
            return {"seen": f"It is too deep and dark. You still need: {', '.join(missing)}."}
        if place != quest["answer"]:
            return {"seen": "You look around. No key here."}
        self.won = True
        return {"seen": "You climb down by lantern light and find the key. The clock tower rings again!", **self.line("found_key")}

    def public(self) -> dict:
        """What the page may know. The quest answer and the lowest prices are not in it."""
        items = self.data["items"]
        return {"coins": self.coins, "bag": [items[i]["en"] for i in self.bag if items[i]["can_return"]],
                "glasses": self.glasses, "mood": self.mood, "clue": self.clue, "won": self.won,
                "offer": self.offer and {**self.offer, "name": items[self.offer["item"]]["en"]}}
