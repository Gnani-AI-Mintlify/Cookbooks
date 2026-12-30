"""Check the word list rules, the deck file and what a second import would do. No network, no key, a few seconds.

    python check_rules.py

It makes small decks of beeps in a temporary folder and opens each .apkg to look inside. Anki itself is not
used: import_into() below copies the rules in Anki's own import code (same ID, newer date, same note type).
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sqlite3
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

os.environ["TIMBRE_DRY_RUN"] = "1"
os.environ["GNANI_API_KEY"] = "vach_dry_run_key"

import dry_run  # noqa: E402  (the settings above must come first)
import make_anki_deck as deck  # noqa: E402


def read_apkg(path: Path) -> dict:
    """What is inside an .apkg: a zip with an SQLite database, a list of sounds, and the sounds."""
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as tmp:
        assert z.testzip() is None
        media = {name: z.read(number) for number, name in json.loads(z.read("media")).items()}
        Path(tmp, "c.db").write_bytes(z.read("collection.anki2"))
        with contextlib.closing(sqlite3.connect(Path(tmp, "c.db"))) as db:
            assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            notes = {guid: {"model": mid, "changed": mod, "fields": dict(zip(deck.FIELDS, flds.split("\x1f"))),
                            "cards": [o for (o,) in db.execute("SELECT ord FROM cards WHERE nid = ? ORDER BY ord", (nid,))]}
                     for nid, guid, mid, mod, flds in db.execute("SELECT id, guid, mid, mod, flds FROM notes ORDER BY id")}
            models, decks = map(json.loads, db.execute("SELECT models, decks FROM col").fetchone())
            home = {d for (d,) in db.execute("SELECT DISTINCT did FROM cards")}
    return {"notes": notes, "media": media, "models": models, "decks": decks, "home": home}


def import_into(collection: dict, package: dict) -> None:
    """Anki's default rules: a new ID is added; a known ID is updated only if newer; existing cards are never touched."""
    for guid, note in package["notes"].items():
        mine = collection.get(guid)
        if mine is None:
            collection[guid] = {**note, "reviews": {o: 0 for o in note["cards"]}}
            continue
        if mine["model"] == note["model"] and mine["changed"] < note["changed"]:
            mine.update(fields=note["fields"], changed=note["changed"])
        for o in note["cards"]:
            mine["reviews"].setdefault(o, 0)


class Rules(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        self.requests = 0
        self.clock = 1_800_000_000

    def words(self, text: str, name: str = "my_words.csv", encoding: str = "utf-8") -> Path:
        path = self.tmp / name
        path.write_text(text, encoding=encoding)
        return path

    def run_main(self, *options: str, live: bool = False) -> str:
        """Run the program as a reader would. live=True gives clips their real names; the sound is still a beep."""
        def post(*args, **kwargs):
            self.requests += 1
            return dry_run.fake_post(*args, **kwargs)

        printed = io.StringIO()
        self.requests = 0
        self.clock += 60
        settings = {"GNANI_API_KEY": "vach_dry_run_key", "TIMBRE_DRY_RUN": "" if live else "1"}
        with mock.patch("requests.post", post), mock.patch.dict(os.environ, settings), \
                mock.patch.object(deck.time, "time", lambda: self.clock), mock.patch.object(deck.time, "sleep"), \
                mock.patch.object(sys, "argv", ["x", "--out", str(self.tmp / "out"), *options]), \
                contextlib.redirect_stdout(printed):
            deck.main()
        return printed.getvalue()

    def build(self, text: str, *options: str, live: bool = True) -> dict:
        self.printed = self.run_main("--words", str(self.words(text)), *options, live=live)
        return read_apkg(self.tmp / "out" / ("my_words.apkg" if live else "my_words_test.apkg"))

    def fails(self, text: str, says: str, *options: str, **file) -> None:
        with self.assertRaisesRegex(ValueError, re.escape(says)):
            self.run_main("--words", str(self.words(text, **file)), *options)
        self.assertEqual(self.requests, 0, "a mistake must stop the program before anything is sent")

    # The deck file

    def test_sample_deck(self):
        self.run_main(live=True)
        apkg = read_apkg(self.tmp / "out" / "hindi_words.apkg")
        self.assertEqual(len(apkg["notes"]), 12)
        used = set()
        for note in apkg["notes"].values():
            self.assertEqual(note["cards"], [0])
            used |= set(re.findall(r"\[sound:([^\]]+)\]", " ".join(note["fields"].values())))
        self.assertEqual(used, set(apkg["media"]), "every sound on a card is in the file, and nothing else")
        for name, data in apkg["media"].items():
            self.assertRegex(name, r"^gnani_[0-9a-f]{12}_[0-9a-f]{8}\.mp3$")
            self.assertTrue(data[0] == 0xFF and data[1] & 0xE0 == 0xE0, "an MP3 frame")
        self.assertIn(str(deck.MODEL_ID), apkg["models"])
        self.assertTrue(all(str(d) in apkg["decks"] for d in apkg["home"]))

    def test_same_word_with_two_meanings(self):
        apkg = self.build("word,meaning,id\nकल,yesterday,\nकल,tomorrow,kal-2\n")
        self.assertEqual(len(apkg["notes"]), 2)
        self.assertEqual(self.requests, 1, "one sound is enough for both")

    def test_both_ways(self):
        self.assertEqual([n["cards"] for n in self.build("word,meaning\nघर,home\n", "--both-ways")["notes"].values()], [[0, 1]])

    # Importing again

    def test_editing_keeps_the_history(self):
        mine: dict = {}
        import_into(mine, self.build("word,meaning,example\nपानी,watr,पानी दो।\nघर,home,\n"))
        for note in mine.values():
            note["reviews"][0] = 7
        water, home = mine
        import_into(mine, self.build("word,meaning,example\nनाम,name,\nघर,home,\nपानी,water,ठंडा पानी दो।\n"))
        self.assertEqual(self.requests, 2, "only the new word and the new example are sent")
        self.assertEqual(len(mine), 3)
        self.assertEqual(mine[water]["fields"]["Meaning"], "water")
        self.assertIn("ठंडा", mine[water]["fields"]["Example"])
        self.assertEqual((mine[water]["reviews"], mine[home]["reviews"]), ({0: 7}, {0: 7}))

    def test_unchanged_card_keeps_the_learners_own_edit(self):
        mine: dict = {}
        text = "word,meaning\nघर,home\n"
        import_into(mine, self.build(text))
        note = next(iter(mine.values()))
        note["fields"] = {**note["fields"], "Meaning": "home, house"}
        note["changed"] += 5
        import_into(mine, self.build(text))
        self.assertEqual(note["fields"]["Meaning"], "home, house")

    def test_both_ways_later_adds_cards(self):
        mine: dict = {}
        text = "word,meaning\nघर,home\n"
        import_into(mine, self.build(text))
        next(iter(mine.values()))["reviews"][0] = 7
        import_into(mine, self.build(text, "--both-ways"))
        self.assertEqual(next(iter(mine.values()))["reviews"], {0: 7, 1: 0})

    def test_fixing_a_spelling_with_the_id_cell(self):
        before = self.build("word,meaning\nपनी,water\n")
        after = self.build("word,meaning,id\nपानी,water,पनी\n")
        self.assertEqual(list(before["notes"]), list(after["notes"]))

    def test_memory_lost(self):
        text = "word,meaning\nघर,home\n"
        before = self.build(text)
        (self.tmp / "out" / "my_words_memory.json").unlink()
        after = self.build(text)
        self.assertEqual(list(before["notes"]), list(after["notes"]))

    def test_two_decks_do_not_share_cards(self):
        text = "word,meaning\nघर,home\n"
        a, b = self.build(text, "--deck", "Home"), self.build(text, "--deck", "Travel")
        self.assertFalse(set(a["notes"]) & set(b["notes"]) or a["home"] & b["home"])

    # Saved clips

    def test_test_run_and_real_run_stay_apart(self):
        text = "word,meaning\nघर,home\n"
        test = self.build(text, live=False)
        real = self.build(text)
        self.assertEqual(self.requests, 1, "a real run must not use a beep")
        self.assertFalse(set(test["notes"]) & set(real["notes"]) or set(test["media"]) & set(real["media"]))
        self.build(text, live=False)
        self.build(text)
        self.assertEqual(self.requests, 0, "a test run must leave the real clips alone")

    def test_changes_send_only_what_changed(self):
        self.build("word,meaning\nघर,home\nनाम,name\n")
        self.build("word,meaning\nपानी,water\nघर,house\nनाम,name\n")
        self.assertEqual(self.requests, 1)
        self.build("word,meaning\nघर,house\n")
        self.assertEqual(self.requests, 0)
        self.assertEqual(len(list((self.tmp / "out" / "clips").iterdir())), 1, "old clips are cleaned up")
        self.assertIn("no longer in the list: पानी, नाम", self.printed)
        self.build("word,meaning\nघर,house\n", "--voice", next(v for v in deck.VOICES if v != deck.VOICE))
        self.assertEqual(self.requests, 1)
        self.assertEqual(len(list((self.tmp / "out" / "clips").iterdir())), 1, "the old voice is cleaned up")

    def test_two_lists_in_one_folder(self):
        a, b = self.words("word,meaning\nघर,home\nनाम,name\n", "a.csv"), self.words("word,meaning\nपानी,water\n", "b.csv")
        for path, sent in ((a, 2), (b, 1), (a, 0), (b, 0)):
            self.run_main("--words", str(path), live=True)
            self.assertEqual(self.requests, sent, "one list must not delete the sounds of the other")

    def test_damaged_memory_stops_before_sending(self):
        self.build("word,meaning\nघर,home\n")
        (self.tmp / "out" / "my_words_memory.json").write_text("\n")
        with self.assertRaisesRegex(ValueError, "my_words_memory.json .* is damaged"):
            self.build("word,meaning\nनाम,name\n")
        self.assertEqual(self.requests, 0)

    def test_redo(self):
        text = "word,meaning,example\nघर,home,घर चलो।\nनाम,name,\n"
        self.build(text)
        self.build(text, "--redo", "घर")
        self.assertEqual(self.requests, 2)
        self.fails(text, "--redo: पानी is not in my_words.csv", "--redo", "पानी")

    def test_a_word_said_twice_is_cut(self):
        rate = deck.RATE
        tone = deck.array("h", (int(8000 * ((i // 40) % 2 * 2 - 1)) for i in range(rate // 2)))
        twice = tone + deck.array("h", bytes(2 * rate)) + tone
        short, said_twice = deck.trim(twice, single=True)
        self.assertTrue(said_twice)
        self.assertLess(len(short), rate)
        self.assertEqual(deck.trim(twice, single=False), (twice, False))
        self.assertTrue(all(map(deck.one_word, ("पानी", "डॉ.", "हाँ।", "water"))))
        self.assertFalse(any(map(deck.one_word, ("कि.मी.", "रु. 25", "ठीक है", "<slow> पानी", "धीरे-धीरे", "1947"))))

    # Awkward cells

    def test_html_and_commas(self):
        apkg = self.build('word,meaning,example,example_meaning\n"<b>पानी</b> [sound:old.mp3]","water, drinking",'
                          '"पानी<br/>लाओ, जल्दी।",x &lt; 5 & <i>y</i>\n')
        fields = next(iter(apkg["notes"].values()))["fields"]
        self.assertEqual((fields["Word"], fields["Meaning"]), ("पानी", "water, drinking"))
        self.assertEqual((fields["Example"], fields["ExampleMeaning"]), ("पानी लाओ, जल्दी।", "x &lt; 5 &amp; y"))
        self.assertIn("from 1 row(s)", self.printed)

    def test_audio_tags_are_spoken_but_not_shown(self):
        slow = "<slow> धीरे चलो।"
        apkg = self.build(f"word,meaning,example\nधीरे,slowly,{slow}\n")
        self.assertEqual(next(iter(apkg["notes"].values()))["fields"]["Example"], "धीरे चलो।")
        self.assertIn(slow, self.printed)
        self.fails("word,meaning\n<" + "wisper>धीरे,slowly\n", "Unknown audio tag(s) ['wisper']")

    def test_other_ways_to_save_a_table(self):
        for text, encoding in (("word;meaning\nघर;home, house\n", "utf-8"), ("word\tmeaning\r\nघर\thome, house\r\n", "utf-8-sig"),
                               ("\nWord , Meaning,,\nघर, \"home, house\",,\n,,,\n", "utf-8")):
            rows = deck.load_words(self.words(text, encoding=encoding))
            self.assertEqual([(r["word"], r["meaning"]) for r in rows], [("घर", "home, house")])

    def test_mistakes_stop_with_a_clear_message(self):
        head = "word,meaning,example\n"
        for text, says in (
            (head + "घर,,\n", "line 2: the meaning is empty"),
            (head + ",home,\n", "line 2: the word is empty"),
            (head + "घर,home, house,घर चलो।\n", "line 2: this row has more cells than the heading"),
            (head + "घर,home,\nघर,house,\n", "line 3: 'घर' is already on line 2"),
            (head + 'घर,"home,\nनाम,name,\n', "a double quote is missing or in the wrong place"),
            (head + "घर,home,।\n", "there is nothing to say"),
            (head + "घर,home," + "क" * 301 + "\n", "has 301 characters. The most is 300"),
            (head + "???,home,\n", "is not saved as UTF-8 text"),
            ("घर,home\nनाम,name\n", "the first line must be column names"),
            ("word,meaning,exampel\nघर,home,\n", "the first line must be column names"),
            (head, "has no words"),
            ("", "has no words"),
        ):
            with self.subTest(says):
                self.fails(text, says)
        self.fails(head, "is not saved as UTF-8 text", encoding="utf-16")
        self.fails((head + "पानी,water,\n").encode("utf-8").decode("cp1252", errors="replace"), "are scrambled")
        self.fails(head + "घर,home,<slow चलो\n", "not part of a complete tag")
        self.fails(head, "is a spreadsheet file", name="my_words.xlsx")
        self.fails(head + "घर,home,\n", "'Shivni' is not a voice", "--voice", "Shivni")
        self.fails(head + "घर,home,\n", "'hindi' is not a language code", "--language", "hindi")
        self.fails(head + "घर,home,\n", "The deck name is empty", "--deck", " ")

    def test_the_same_line_twice(self):
        self.assertEqual(len(self.build("word,meaning\nघर,home\nघर,home\n")["notes"]), 1)
        self.assertIn("line 3 is the same as line 2", self.printed)


if __name__ == "__main__":
    unittest.main()
