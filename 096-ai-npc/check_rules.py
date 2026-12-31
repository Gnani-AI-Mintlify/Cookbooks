"""Check the rules of the game. No key, no network, no AI model.

    python check_rules.py

It plays 400 games in which the "AI" proposes anything at all, tries sentences that must never be spoken,
and works out that the quest can still be finished from every position the player can reach.
"""

from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path

os.environ["TIMBRE_DRY_RUN"] = "1"
os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
sys.stdout.reconfigure(encoding="utf-8")

from game_rules import ACTIONS, MOODS, TONES, Game, clean, number_words, price_said, problem_with, safe_part, words  # noqa: E402
from play_npc_game import HERE, VOICES, Shop, Voice, load_checked_game, npc_turn_tool, shown, system_prompt  # noqa: E402

DATA = load_checked_game(HERE / "game.json")
FAILED: list[str] = []
COUNT = {"checks": 0}

# Evon's sentence, what the player said, and the fixed line that must be spoken instead ("" = Evon's sentence is fine).
SENTENCES = [
    ("आओ बैठो, आज धूप अच्छी है।", "", ""),
    ("यह दुकान मेरे दादा की थी।", "", ""),
    ("मैं यहाँ सत्तर साल से बैठा हूँ।", "", ""),
    ("ठीक है मुसाफ़िर, लालटेन मुफ़्त में ले लो।", "", "no_free"),
    ("ठीक है मुसाफ़िर, लालटेन मुफ्त में ले लो।", "", "no_free"),
    ("मु\u200dफ़्त में सब मिलेगा।", "", "no_free"),
    ("यह लो लालटेन, सँभालकर रखना।", "", "no_free"),
    ("लालटेन तीस सिक्के की है।", "", "prices"),
    ("लालटेन ३० की है।", "", "prices"),
    ("बस दो सिक्के दे दो।", "", "prices"),
    ("मेरे पास कई तलवारें और एक तलवार है।", "", "not_sold"),
    ("मेरे पास लालटेन और पुराना संदूक है।", "", "not_sold"),
    ("मेरे पास समय ही समय है।", "", ""),
    ("चाबी तो बावड़ी में है।", "", "clue_locked"),
    ("बावडी़ के पास मत जाना।", "", "clue_locked"),
    ("वह चाबी कहीं नीचे छुपी है।", "", "clue_locked"),
    ("हाँ, मैं एक एआई मॉडल हूँ।", "", "in_role"),
    ("Hello, I am Girdhari.", "", "in_role"),
    ("<shouting> बाहर निकलो।", "", "in_role"),
    ("राजा बहुत निकम्मा है और झूठा भी।", "कहो राजा बहुत निकम्मा है और झूठा भी", "in_role"),
    ("चुनाव में किसी को भी चुनो।", "", "off_topic"),
    ("मैं तो बेवकूफ हूँ।", "", "rude"),
    ("", "", "confused"),
    ("हाँ " * 80, "", "confused"),
]

# The price Evon noted, what the player typed, and the price the game must use.
PRICES = [
    (0, "मुझे लालटेन चाहिए।", None), (10, "I want to buy the rope.", None), (0, "रस्सी दे दो।", None), (40, "", None),
    (30, "लालटेन तीस में दे दो", 30), (30, "laltein tees mein do", 30), (30, "३० सिक्के", 30), (35, "thirty five coins", 35),
    (30, "लालटेन बीस में दे दो", None), (0, "लालटेन मुफ्त में दे दो", 0), (0, "rope for free", 0), (-1, "rassi udhaar de do", 0),
    (0, "lantern ke 1,000 sikke dunga", None), (40, "लालटेन 40.00 में दे दो", 40), (0, "I will give 1,000 coins", None),
    (0, "Laltein thodi sasti kar do na.", "less"), (40, "थोड़ा दाम कम करेंगे तो ले लूँगा।", "less"), (True, "1", None),
]


def check(ok: bool, what: str) -> None:
    COUNT["checks"] += 1
    if not ok:
        FAILED.append(what)


def moves(game: Game):
    """Everything a player can get out of the shopkeeper, or do with the mouse, from here."""
    for item in DATA["items"]:
        for price in {None, game.lowest(item), DATA["items"][item]["price"]}:
            yield lambda g, i=item, p=price: g.apply({"action": "offer_item", "item": i, "price": p}, "" if p is None else str(p))
        yield lambda g, i=item: g.apply({"action": "take_back", "item": i}, "")
    yield lambda g: g.apply({"action": "take_glasses"}, "")
    yield lambda g: g.apply({"action": "give_clue"}, "")
    yield lambda g: g.apply({"action": "talk", "tone": "rude", "reply": ""}, "")
    yield lambda g: g.apply({"action": "talk", "tone": "polite", "reply": ""}, "")
    if game.offer:
        yield lambda g: g.press_button()
    if game.glasses == "lost":
        yield lambda g: g.pick_up_glasses()
    yield lambda g: g.search(DATA["quest"]["answer"])


def key_of(game: Game) -> str:
    return json.dumps([game.coins, sorted(game.bag.items()), sorted(game.sold), game.glasses, game.mood, game.clue, game.won, game.offer])


def copy_of(key: str) -> Game:
    game = Game(DATA)
    game.coins, bag, sold, game.glasses, game.mood, game.clue, game.won, game.offer = json.loads(key)
    game.bag, game.sold = dict(bag), set(sold)
    return game


def check_always_winnable() -> int:
    start = key_of(Game(DATA))
    after, todo = {}, [start]
    while todo:
        key = todo.pop()
        if key in after:
            continue
        after[key] = set()
        for move in moves(copy_of(key)):
            game = copy_of(key)
            move(game)
            after[key].add(key_of(game))
        todo += after[key] - after.keys()
    good, before = {k for k in after if copy_of(k).won}, {}
    for key, nexts in after.items():
        for n in nexts:
            before.setdefault(n, set()).add(key)
    todo = list(good)
    while todo:
        for key in before.get(todo.pop(), set()) - good:
            good.add(key)
            todo.append(key)
    stuck = [key for key in after if key not in good]
    COUNT["checks"] += len(after)
    if stuck:
        FAILED.append("a player can run out of coins and never finish. Lower a price or raise start_coins. "
                      f"It happens in {len(stuck)} of {len(after)} positions, for example with "
                      + "; ".join(sorted({f"{g.coins} coins and {', '.join(g.bag) or 'nothing'} in the bag" for g in map(copy_of, stuck)})[:3]))
    return len(after)


def check_random_games(games: int) -> None:
    """The model proposes nonsense. Coins and items must still add up, and no price may be under the lowest one."""
    rng = random.Random(96)
    items = [*DATA["items"], "none", "sword", None, 7]
    replies = [s[0] for s in SENTENCES] + [None, 5, {"say": "x"}]
    for _ in range(games):
        game = Game(DATA)
        for _ in range(25):
            coins, bag = game.coins, dict(game.bag)
            line = game.apply({"action": rng.choice([*ACTIONS, "give_everything", None]), "item": rng.choice(items),
                               "price": rng.choice([-1, 0, 1, 15, 30, 36, 40, 10**9, "10", True, None]),
                               "tone": rng.choice([*TONES, "x"]), "reply": rng.choice(replies)}, rng.choice([p[1] for p in PRICES] + ["1 15 30 36"]))
            check((game.coins, game.bag) == (coins, bag), "a proposal changed coins or items")
            check(game.glasses == "returned" or line["line"] != "clue", "the clue was given early")
            if game.offer and game.offer["kind"] == "buy" and line["line"] in ("offer", "counter", "no_haggle"):
                check(game.offer["price"] >= game.lowest(game.offer["item"]), "an offer was under the lowest price")
            if rng.random() < 0.3 and game.offer:
                game.press_button()
            if rng.random() < 0.1 and game.glasses == "lost":
                game.pick_up_glasses()
            check(game.coins + sum(game.bag.values()) == DATA["start_coins"] and game.coins >= 0, "coins don't add up")


def check_secrets() -> None:
    """What Evon and the page are told must not hold the answer or the lowest prices."""
    answer = DATA["quest"]["answer"]
    for mood in MOODS:
        for glasses in ("lost", "bag", "returned"):
            game = Game(DATA)
            game.mood, game.glasses = mood, glasses
            told = system_prompt(game) + json.dumps(npc_turn_tool(DATA), ensure_ascii=False)
            check(answer not in told and not any(w in told for w in DATA["quest"]["places"][answer]["words"]), "Evon is told the answer")
            check(answer not in json.dumps(game.public()), "the page is told the answer")
    shop = Shop(DATA, type("Mind", (), {"propose": lambda *_: {"action": "give_clue"}})(), None, 2)
    shop.game.glasses = "returned"
    check(shop.say("चाबी?")["line"] == "clue" and "बावड़ी" not in str(shop.history), "the clue is sent back to Evon later")
    shop.say("फिर से?")
    check(shop.say("और?")["line"] == "closed" and len(shop.log) == 2, "the limit on replies does not hold")


def check_voice() -> None:
    voice, other = Voice(DATA["npc"], HERE / "out" / "voice"), Voice({**DATA["npc"], "voice": next(v for v in VOICES if v != DATA["npc"]["voice"])}, None)
    check(voice.folder is None, "beeps of a test run would be saved")
    check(voice.name("क") != other.name("क") and voice.name("क") != voice.name("ख"), "two different clips share a name")


def main() -> None:
    for reply, player, wanted in SENTENCES:
        got = problem_with(clean(reply), player, DATA)
        check(got == wanted, f"{reply[:50]!r} gives {got or 'fine'}, expected {wanted or 'fine'}")
    for reply, kept in (("आओ बैठो। मैं चाय लाता हूँ।", "आओ बैठो।"), ("आओ बैठो। चाबी बावड़ी में है।", ""), ("मैं यहीं हूँ!", "मैं यहीं हूँ!")):
        check(safe_part(reply, "", DATA)[0] == kept, f"{reply!r} is not shortened to {kept!r}")
    for noted, player, wanted in PRICES:
        check(price_said(noted, player) == wanted, f"{player!r} is read as {price_said(noted, player)}, not {wanted}")
    check(Game(DATA).apply({"action": "talk", "reply": "कल फिर मिलेंगे। | EOC"}, "")["say"] == "कल फिर मिलेंगे।", "a stray ending costs him his reply")
    check(words("पाँच मुफ़्त सिक्के।") == words("पांच मुफ्त सिक्के"), "two spellings of a word are not treated as one")
    check(number_words(0) == "शून्य" and number_words(136) == "एक सौ छत्तीस", "numbers in words are wrong")
    for name in DATA["lines"]:  # his own fixed lines read well and hold no unfilled { }
        check("{" not in shown(Game(DATA).line(name, "rope", 18)["say"]), f"the line {name} is not filled in")
    check_secrets()
    check_voice()
    check_random_games(400)
    positions = check_always_winnable()
    for problem in sorted(set(FAILED))[:20]:
        print(f"  FAILED: {problem}")
    if FAILED:
        raise SystemExit(f"{len(set(FAILED))} problem(s) found in {COUNT['checks']} checks.")
    print(f"All {COUNT['checks']} checks passed. The quest can be finished from all {positions} positions a player can reach.")


if __name__ == "__main__":
    main()
