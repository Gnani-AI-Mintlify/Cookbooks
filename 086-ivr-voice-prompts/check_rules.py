"""Check the spoken numbers, the menu checks and what a changed line does. No network, no key, a few seconds.

    python check_rules.py
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ["TIMBRE_DRY_RUN"] = "1"
os.environ["GNANI_API_KEY"] = "vach_dry_run_key"

import dry_run  # noqa: E402  (the settings above must come first)
import make_phone_prompts as ivr  # noqa: E402

SAMPLE = json.loads((ivr.HERE / "phone_menu.json").read_text(encoding="utf-8"))


class Rules(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        self.menu = copy.deepcopy(SAMPLE)
        self.path = self.dir / "my_menu.json"

    def write(self):
        self.path.write_text(json.dumps(self.menu, ensure_ascii=False), encoding="utf-8")

    def problem(self, *expected: str):
        self.write()
        with self.assertRaises(ValueError) as caught:
            ivr.Menu(self.path)
        for text in expected:
            self.assertIn(text, str(caught.exception))

    def run_it(self, *args: str) -> tuple[str, list[str]]:
        """Run the program with beeps. Returns what it printed and the texts it sent."""
        self.write()
        dry_run.LOG.clear()
        shown = io.StringIO()
        with mock.patch("requests.post", dry_run.fake_post), contextlib.redirect_stdout(shown), \
                mock.patch.object(sys, "argv", ["x", "--menu", str(self.path), "--out", str(self.dir / "out"), *args]):
            ivr.main()
        return shown.getvalue(), [r["body"]["text"] for r in dry_run.LOG]

    def test_times(self):
        for time, hindi, english in [
            ("07:30", "सुबह साढ़े सात बजे", "seven thirty in the morning"), ("20:00", "रात आठ बजे", "eight in the evening"),
            ("13:30", "दोपहर डेढ़ बजे", "one thirty in the afternoon"), ("14:30", "दोपहर ढाई बजे", "two thirty in the afternoon"),
            ("09:15", "सुबह सवा नौ बजे", "nine fifteen in the morning"), ("12:45", "दोपहर पौने एक बजे", "twelve forty five in the afternoon"),
            ("17:05", "शाम पाँच बजकर पाँच मिनट", "five oh five in the evening"), ("12:00", "दोपहर बारह बजे", "twelve noon"),
            ("0:00", "रात बारह बजे", "twelve midnight"), ("16:59", "शाम चार बजकर उनसठ मिनट", "four fifty nine in the afternoon"),
            ("17:00", "शाम पाँच बजे", "five in the evening"), ("21:45", "रात पौने दस बजे", "nine forty five at night"),
        ]:
            self.assertEqual(ivr.fact_words({"time": time}, "hi"), hindi)
            self.assertEqual(ivr.fact_words({"time": time}, "en"), english)

    def test_phone_and_numbers(self):
        self.assertEqual(ivr.fact_words({"phone": "0731 26"}, "en"), "zero seven three one, two six")
        self.assertEqual(ivr.fact_words({"phone": "+91-98"}, "hi"), "प्लस नौ एक, नौ आठ")
        self.assertEqual(ivr.fact_words({"number": 124}, "hi"), "एक सौ चौबीस")
        self.assertEqual(ivr.fact_words({"number": 24}, "en"), "twenty four")
        for bad in ({"time": "24:00"}, {"time": "7.30"}, {"time": 730}, {"phone": 731}, {"phone": "ask"}, {"number": 1000}, {"number": True}, "24", {}):
            with self.assertRaises(ValueError):
                ivr.fact_words(bad, "hi")

    def test_spoken_key_is_the_real_key(self):
        self.menu["menus"]["home-menu"][0]["key"] = "7"
        self.write()
        said = {r["file"]: r["lines"][0][1] for r in ivr.Menu(self.path).recordings}
        self.assertTrue(said["en/home-menu"].startswith("To book a new visit, press seven."))
        self.assertTrue(said["hi/home-menu"].startswith("नया समय बुक करने के लिए सात दबाइए।"))
        self.assertIn("press star.", said["en/home-menu"])

    def test_menu_problems(self):
        main = self.menu["menus"]["main-menu"]
        main[1]["key"] = "1"  # the same key twice
        main[2]["key"] = "12"  # not on a phone
        main[3]["go"] = "reception"  # leads nowhere
        del main[0]["en"]  # missing in one language
        main[4]["hi"] = "फिर सुनने के लिए 9 दबाइए"
        self.menu["facts"]["opens"] = {"time": "25:00"}
        self.problem("key 1 is used twice", "'12' is not a key", "goes to 'reception'", 'the "en" line is missing',
                     "there is a digit", "leave out 'press'", 'facts, "opens"')

    def test_too_many_options(self):
        self.menu["menus"]["main-menu"].append({"key": "5", "hi": "पते के लिए", "en": "For our address", "go": "hold"})
        self.problem("6 choices are too many")

    def test_dead_ends(self):
        for option in self.menu["menus"]["home-menu"]:
            option["go"] = "home-menu"
        self.problem("home-menu: a caller here can never reach")
        self.menu = copy.deepcopy(SAMPLE)
        self.menu["menus"]["main-menu"][1]["go"] = "timings"
        self.problem("reports: no key leads here")
        self.menu = copy.deepcopy(SAMPLE)
        del self.menu["messages"]["reports"]["then"]
        self.problem('reports: "then" is')

    def test_words(self):
        self.menu["always"]["hold"] = {"hi": "Line par rahiye", "en": "Please <" + "wisper> hold {nmae} <"}
        self.problem("write Hindi in Hindi script", "unknown audio tag ['wisper']", "{nmae} is not in", "stray <")
        self.menu = copy.deepcopy(SAMPLE)
        self.menu["messages"]["Hold On"] = self.menu["messages"].pop("reports")
        self.problem("'Hold On' becomes a file name")

    def test_press_as_an_ordinary_word(self):
        option = self.menu["menus"]["main-menu"][1]
        option.update(hi="रक्त दबाव की जाँच के लिए", en="For press and media enquiries")
        self.write()
        ivr.Menu(self.path)
        for hindi, english in (("एक दबाइए", "Press one for reports"), ("बटन दबाएँ", "For reports, press the button"), ("एक दबाकर", "press star")):
            option.update(hi=hindi, en=english)
            self.problem("key 2 (hi): leave out 'press'", "key 2 (en): leave out 'press'")

    def test_names_that_would_be_ignored(self):
        self.menu["always"]["hold"]["voice"] = self.menu["menus"]["home-menu"][0]["speed"] = "x"
        self.menu["messages"]["timings"]["Then"] = "hold"
        self.problem("hold: 'voice' does nothing", "home-menu, key 1: 'speed' does nothing", "timings: 'Then' does nothing")
        self.menu = copy.deepcopy(SAMPLE)
        self.menu["Voice"] = self.menu.pop("voice")
        self.problem("'Voice' is not a part of a menu file")

    def test_a_line_that_is_only_a_fact(self):
        self.menu["always"]["hold"] = {"hi": "{help_phone}", "en": "{help_phone}."}
        self.write()
        ivr.Menu(self.path)
        self.menu["always"]["hold"] = {"hi": "।", "en": "..."}
        self.problem("hold (hi): there is nothing to say", "hold (en): there is nothing to say")
        self.menu["always"]["hold"] = {"hi": "Phone kijiye {help_phone}", "en": "Call {help_phone}"}
        self.problem("write Hindi in Hindi script")

    def test_two_entries_with_one_name(self):
        self.path.write_text('{"menus": {"a": [], "a": []}}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "two entries named 'a'"):
            ivr.Menu(self.path)

    def test_only_the_changed_line_is_made_again(self):
        first, sent = self.run_it()
        self.assertEqual(len(sent), 20)
        folder = self.dir / "out" / "recordings_test"
        before = {p: p.read_bytes() for p in folder.rglob("*.wav")}
        self.assertEqual(len(before), 18)
        self.assertEqual(self.run_it()[1], [])
        self.menu["always"]["hold"]["en"] = "Please wait. Someone will speak to you soon."
        shown, sent = self.run_it()
        self.assertEqual(sent, ["Please wait. Someone will speak to you soon."])
        self.assertIn("Files to upload: en/hold.wav.", shown)
        after = {p: p.read_bytes() for p in folder.rglob("*.wav")}
        self.assertEqual([p.name for p in before if before[p] != after[p]], ["hold.wav"])
        self.assertEqual(before.keys(), after.keys())
        self.assertEqual(len(self.run_it("--redo", "welcome")[1]), 2)
        self.assertFalse(list(self.dir.rglob("*.part")))

    def test_a_new_opening_time_changes_every_line_that_says_it(self):
        self.run_it()
        self.menu["facts"]["opens"] = {"time": "08:00"}
        self.assertEqual(len(self.run_it()[1]), 4)  # closed and timings, in two languages

    def test_a_stopped_run_still_lists_every_file_next_time(self):
        real, made = ivr.Pieces.make, []

        def stop_after_five(pieces, *line):
            if len(made) == 5:
                raise KeyboardInterrupt
            made.append(line)
            real(pieces, *line)

        with mock.patch.object(ivr.Pieces, "make", stop_after_five), self.assertRaises(KeyboardInterrupt):
            self.run_it()
        shown, sent = self.run_it()
        self.assertEqual(len(sent), 15)  # the five finished lines are not sent again
        self.assertIn("Files to upload: all.", shown)

    def test_a_stop_while_saving_still_lists_every_file_next_time(self):
        self.run_it()
        self.menu["facts"]["opens"] = {"time": "08:00"}
        real = ivr.save
        for locked in ("timings.wav", "preview_test.html"):
            def stop(path, data):
                if path.name == locked:
                    raise KeyboardInterrupt
                real(path, data)

            with mock.patch.object(ivr, "save", stop), self.assertRaises(KeyboardInterrupt):
                self.run_it()
        shown, sent = self.run_it()
        self.assertEqual(sent, [])
        self.assertIn("Files to upload: closed.wav, hi/timings.wav, en/timings.wav.", shown)
        self.assertIn("none, nothing changed", self.run_it()[0])

    def test_a_damaged_piece_is_named(self):
        self.run_it()
        piece = ivr.Pieces(self.dir / "out" / "pieces", "Shivani").path("en", self.menu["always"]["hold"]["en"])
        whole = piece.read_bytes()
        for broken in (b"", b"junk" * 99, whole[:3000], whole[:44]):
            piece.write_bytes(broken)
            with self.assertRaisesRegex(ValueError, "saved sound for en/hold is damaged. .* --redo en/hold "):
                self.run_it()
            self.assertEqual(dry_run.LOG, [])
        self.assertEqual(len(self.run_it("--redo", "en/hold")[1]), 1)
        self.assertEqual(self.run_it()[1], [])

    def test_a_second_test_run_still_shows_the_real_cost(self):
        self.run_it()
        shown, sent = self.run_it()
        self.assertEqual(sent, [])
        self.assertIn("A real run would send 20 line(s)", shown)
        with mock.patch.dict(os.environ):  # now the real recordings exist
            del os.environ["TIMBRE_DRY_RUN"]
            with mock.patch.object(ivr.time, "sleep"):
                self.run_it()
        self.assertIn("A real run would send 0 line(s), 0 characters.", self.run_it()[0])

    def test_one_language(self):
        self.menu["languages"] = {"hi": "1"}
        shown, sent = self.run_it()
        self.assertEqual(len(sent), 10)
        self.assertNotIn("दबाइए", sent[0])  # no language question

    def test_the_real_run_cannot_reuse_beeps(self):
        test = ivr.Pieces(self.dir, "Shivani").path("hi", "नमस्ते")
        with mock.patch.dict(os.environ):
            del os.environ["TIMBRE_DRY_RUN"]
            self.assertNotEqual(ivr.Pieces(self.dir, "Shivani").path("hi", "नमस्ते"), test)

    def test_the_page_shows_words_as_text(self):
        self.menu["always"]["hold"]["en"] = "Tom & Co <pauses> please hold"
        self.run_it()
        page = (self.dir / "out" / "preview_test.html").read_text(encoding="utf-8")
        self.assertIn("Tom \\u0026 Co \\u003cpauses> please hold", page)


if __name__ == "__main__":
    unittest.main()
