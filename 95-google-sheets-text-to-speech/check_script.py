"""Check Code.gs on the cases that go wrong in real sheets. No key, no internet, a few seconds.

    python check_script.py

It runs the real Code.gs against the pretend Google in pretend_google.js and a pretend Gnani, and moves the clock
instead of waiting. After you change Code.gs, run this first.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
import tempfile
from pathlib import Path

from dry_run import silent_mp3
from speak_sheet import HERE, PretendGoogle, add_earlier_results, read_csv, run

HEAD = ["Text", "Language", "Voice"]
MAKE = "makeAudio"


class Sheet(PretendGoogle):
    """A pretend Google with a pretend Gnani that can be slow, busy or broken."""

    def __init__(self, cells: list, answers: list | None = None, seconds: float = 2):
        super().__init__(cells, Path(tempfile.mkdtemp(dir=TEMP)) / "audio", "Test sheet", lambda: self.agree, quiet=True)
        self.agree = True
        self.sent: list[dict] = []
        self.answers = answers or []  # a status code, or an exception, for each request in turn. Then 200
        self.seconds = seconds
        self.during = None
        self.js.eval("saveKey('vach_test')")

    def on_fetch(self, url: str, headers: dict, payload: str, timeout: int) -> dict:
        body = json.loads(payload)
        self.sent.append(body)
        self.clock_skip += self.seconds
        if self.during:
            self.during()
        answer = self.answers.pop(0) if self.answers else 200
        if isinstance(answer, Exception):
            raise answer
        if answer == "empty":
            return {"code": 200, "text": "", "bytes": []}
        if answer != 200:
            return {"code": answer, "text": '{"message": "made-up problem"}', "bytes": []}
        audio = silent_mp3(body["text"], body["audio_config"], body["speed"])
        return {"code": 200, "text": "", "bytes": [b - 256 if b > 127 else b for b in audio]}

    @property
    def cells(self) -> list:
        return self.eval("world.tabs[0].cells")

    def column(self, name: str) -> list:
        at = self.cells[0].index(name)
        return [(row + [""] * 9)[at] for row in self.cells[1:]]

    def set(self, row: int, column: int, value: str) -> None:
        self.js.eval(f"(c => {{ (c[{row - 1}] ??= [])[{column - 1}] = {json.dumps(value)}; }})(world.tabs[0].cells)")

    def last(self, kind: str) -> str:
        return self.eval(f"world.{kind}[world.{kind}.length - 1]") or ""


def rows(count: int, length: int = 20) -> list:
    return [HEAD] + [[f"Row {i} ".ljust(length, "x"), "English", "Harshad"] for i in range(1, count + 1)]


def test_empty_rows_and_formulas():
    s = Sheet([HEAD, ["Hello there"], ["", "Hindi", "Riyaa"], ["   "], ["#REF!"], ["Loading..."], ["₹1,200 due on 5 Jan"]])
    s.choose(MAKE)
    assert [b["text"] for b in s.sent] == ["Hello there", "₹1,200 due on 5 Jan"], s.sent
    assert s.column("Voice status")[1:5] == ["", "", "Skipped: the formula shows #REF!", "Skipped: the formula shows Loading..."]


def test_only_new_and_changed_rows():
    s = Sheet(rows(3))
    s.choose(MAKE)
    s.choose(MAKE)
    assert len(s.sent) == 3, "a second run sent rows again"
    s.js.eval("world.tabs[0].cells.splice(1, 0, ['A new first row', 'English', 'Harshad'])")  # a row added at the top
    s.js.eval("world.tabs[0].cells.splice(1, 0, world.tabs[0].cells.pop())")                 # and the rows sorted
    s.choose(MAKE)
    assert [b["text"] for b in s.sent[3:]] == ["A new first row"], s.sent[3:]
    old = s.column("Audio link")[2]
    s.set(4, 1, "Changed words")
    s.choose(MAKE)
    assert s.sent[-1]["text"] == "Changed words" and len(s.sent) == 5
    assert s.column("Audio link")[2] != old and s.eval("world.trashed.length") == 1, "the old audio should be in the bin"
    s.set(4, 3, "Avinash")  # another voice is a change too
    s.choose(MAKE)
    assert len(s.sent) == 6 and s.sent[-1]["voice"] == "Avinash"
    s.set(4, 1, "")
    s.choose(MAKE)
    assert len(s.sent) == 6 and s.column("Audio link")[2] == "" and s.eval("world.trashed.length") == 3


def test_same_words_are_paid_for_once():
    s = Sheet([HEAD, ["Same"], ["Same"], ["Same", "", "Avinash"]])
    s.choose(MAKE)
    assert len(s.sent) == 2
    assert all(re.fullmatch(r"a[0-9a-f]{20}", x) for x in s.column("Audio ID")), "Sheets could read an ID as a number"
    links = s.column("Audio link")
    assert links[0] == links[1] != links[2]
    s.set(2, 1, "Different")
    s.choose(MAKE)
    assert s.eval("world.trashed.length") == 0, "audio another row still uses was put in the bin"


def test_a_copied_tab_keeps_its_audio():
    s = Sheet(rows(1))
    s.choose(MAKE)
    s.js.eval("world.tabs.push(JSON.parse(JSON.stringify(world.tabs[0])))")
    s.set(2, 1, "Changed")
    s.choose(MAKE)
    assert s.eval("world.trashed.length") == 0


def test_long_text():
    sentence = "This sentence is repeated to make a long row. "
    long_text = (sentence * 60 + "<clears throat> end").strip()  # about 2,800 characters
    s = Sheet([HEAD, [long_text], ["x" * 6001], ["y" * 2100]])
    s.choose(MAKE)
    parts = [b["text"] for b in s.sent]
    assert all(len(p) <= 2048 for p in parts) and len(parts) == 4, [len(p) for p in parts]
    assert " ".join(parts[:2]) == long_text and parts[0].endswith("."), "words were lost, or cut inside a sentence"
    assert s.column("Voice status")[1].startswith("Skipped: too long, 6001 characters"), s.column("Voice status")
    around = s.eval("[2040, 2045, 2050].map(n => split_('x'.repeat(n - 6) + ' a <clears throat> b ' + 'z'.repeat(30), 2048))")
    assert all("<clears throat>" in p[0] or "<clears throat>" in p[1] for p in around), "a tag was cut in two"


def test_stops_before_the_time_limit_and_goes_on():
    s = Sheet(rows(10), seconds=50)
    s.choose(MAKE)
    first = len(s.sent)
    assert 0 < first < 10 and not s.eval("world.stopped") and "6-minute" in s.last("toasts"), s.last("toasts")
    assert s.column("Voice status").count("Waiting") == 10 - first
    s.choose(MAKE)
    s.choose(MAKE)
    assert len(s.sent) == 10 and all(s.column("Audio link")), "rows were sent twice or left out"


def test_killed_by_google_half_way():
    s = Sheet(rows(6))
    s.during = lambda: setattr(s, "seconds", 400 if len(s.sent) == 3 else 2)
    s.answers = [200] * 9
    s.choose(MAKE)  # request 4 takes 400 seconds, so Google ends the script while it waits
    assert s.eval("world.stopped") and len(s.sent) == 4
    assert [bool(x) for x in s.column("Audio link")] == [True] * 3 + [False] * 3
    assert s.column("Voice status")[3:] == ["Making audio...", "Waiting", "Waiting"]
    s.during, s.seconds = None, 2
    s.choose(MAKE)
    assert len(s.sent) == 7 and all(s.column("Audio link")), "only the unfinished rows should be sent again"


def test_two_people_at_once():
    s = Sheet(rows(2))
    s.js.eval("world.lockedByOther = true")
    s.choose(MAKE)
    assert not s.sent and "Someone else is making audio" in s.last("dialogs")
    # Person B counted while A was working, and presses OK after A finished: nothing is left to send.
    s = Sheet(rows(2))

    def other_person_finishes():
        s.ask = None
        s.js.eval("makeAudio()")
        return True
    s.ask = other_person_finishes
    s.choose(MAKE)
    assert len(s.sent) == 2, f"sent {len(s.sent)} times"


def test_rows_added_after_the_question_are_not_sent():
    s = Sheet(rows(1))
    s.ask = lambda: s.set(3, 1, "Added while the question was open") or True
    s.choose(MAKE)
    assert len(s.sent) == 1 and "1 row(s) still to do" in s.last("toasts")


def test_sorted_or_edited_while_speaking():
    s = Sheet(rows(2))
    s.during = lambda: len(s.sent) == 1 and s.js.eval("world.tabs[0].cells.splice(1, 0, ['Pushed in', 'English', 'Harshad'])")
    s.choose(MAKE)
    assert s.column("Audio link")[0] == "" and all(s.column("Audio link")[1:]), "a link landed beside the wrong row"
    s = Sheet(rows(1))
    s.during = lambda: s.set(2, 1, "Edited meanwhile")
    s.choose(MAKE)
    assert s.column("Audio link") == [""] and s.eval("world.trashed.length") == 1


def test_cancel_and_count_send_nothing():
    s = Sheet(rows(2))
    s.agree = False
    s.choose(MAKE)
    s.choose("countCharacters")
    assert not s.sent and s.cells[0] == HEAD and "2 row(s) to send, 40 characters" in s.last("dialogs")


def test_limit_per_run():
    s = Sheet(rows(5, 5000), seconds=1)
    s.choose("countCharacters")
    assert "4 row(s) to send, 20000 characters" in s.last("dialogs") and "1 row(s) wait" in s.last("dialogs")


def test_problems_from_gnani():
    s = Sheet(rows(3), [401])
    s.choose(MAKE)
    assert len(s.sent) == 1 and "did not accept your key (401)" in s.last("toasts")
    s = Sheet(rows(1), [429, "empty"])
    s.choose(MAKE)
    assert len(s.sent) == 3 and s.column("Audio link")[0]
    s = Sheet(rows(2), [400])
    s.choose(MAKE)
    assert s.column("Voice status")[0] == "Failed: Gnani returned 400. made-up problem" and s.column("Audio link")[1]
    s = Sheet(rows(5), [RuntimeError("no internet")] * 5)
    s.choose(MAKE)
    assert len(s.sent) == 3, "after three failures in a row it should stop"


def test_drive_problems():
    s = Sheet(rows(3))
    s.js.eval("world.before.drive = () => { throw new Error('No permission'); }")
    s.choose(MAKE)
    assert not s.sent, "a Drive problem should show before anything is sent"
    s = Sheet(rows(3))
    s.during = lambda: s.js.eval("world.before.drive = () => { throw new Error('Drive is full'); }")
    s.choose(MAKE)
    assert len(s.sent) == 1 and "Drive is full" in s.column("Voice status")[0]


def test_key_and_wrong_input():
    s = Sheet(rows(1))
    s.choose(MAKE)
    assert "vach_" not in json.dumps([s.cells, s.eval("world.toasts"), s.eval("world.dialogs")]), "the key was shown"
    s.choose("askForKey")
    assert 'type="password"' in s.eval("world.page") and "vach_test" not in s.eval("world.page")
    s.choose("removeKey")
    s.choose(MAKE)
    assert "No key saved yet" in s.last("dialogs")
    try:
        s.js.eval("saveKey('hello')")
        raise AssertionError("a wrong key was saved")
    except Exception as err:
        assert "not a Gnani key" in str(err), err
    s = Sheet([["Words"], ["Hello"]])
    s.choose(MAKE)
    assert 'No column called "Text"' in s.last("dialogs")
    typo = "<" + "wisper>"  # in two pieces, or the repo's own tag check would report it
    s = Sheet([HEAD, ["a", "Klingon"], ["b", "", "riyaa"], [f"c {typo}"], ["d", "hi-in"], ["<slow> e", "TAMIL"]])
    s.choose(MAKE)
    assert [b["language"] for b in s.sent] == ["hi-IN", "ta-IN"]
    assert s.column("Voice status")[:3] == ['Skipped: unknown language "Klingon"', 'Skipped: unknown voice "riyaa"',
                                            f"Skipped: unknown tag {typo}"]


def test_other_columns_are_left_alone():
    s = Sheet([["Status", "TEXT ", "Notes"], ["paid", "Hello", "keep me"]])
    s.js.eval("world.tabs[0].maxColumns = 3")  # a sheet with no spare columns, as after an import
    s.choose(MAKE)
    assert s.cells[1][:3] == ["paid", "Hello", "keep me"] and s.cells[0][3:] == ["Voice status", "Audio link", "Audio ID"]


def test_signs_and_rows_with_nothing_to_say():
    s = Sheet([HEAD, ["5 < 10 and 10 > 5"], ["..."], ["<pauses>"]])
    s.choose(MAKE)
    assert [b["text"] for b in s.sent] == ["5 < 10 and 10 > 5"], s.sent
    assert s.column("Voice status")[1:] == ['Skipped: nothing to say in "..."', 'Skipped: nothing to say in "<pauses>"']
    assert "2 row(s) skipped" in s.last("toasts")
    s.choose(MAKE)
    assert "Nothing was sent" in s.last("toasts"), s.last("toasts")


def test_a_formula_that_is_loading_keeps_its_audio():
    s = Sheet(rows(1))
    s.choose(MAKE)
    words, link = s.cells[1][0], s.column("Audio link")[0]
    s.set(2, 1, "Loading...")
    s.choose(MAKE)
    assert s.column("Audio link") == [link] and s.eval("world.trashed.length") == 0, "audio was lost while a formula was loading"
    s.set(2, 1, words)
    s.choose(MAKE)
    assert len(s.sent) == 1, "the row was sent again"


def test_results_of_an_earlier_run_on_this_computer():
    out = Path(tempfile.mkdtemp(dir=TEMP))
    (out / "audio").mkdir()
    (out / "audio" / "a.mp3").write_bytes(b"x")
    earlier = [["Text", "Voice status", "Audio link", "Audio ID"], ["Hello", "Done", "audio/a.mp3", "a1"], ["Gone", "Done", "audio/b.mp3", "a2"]]
    for heading in (["Text"], ["TEXT", "Audio Link"], ["text", "voice status", "audio link", "audio id"]):
        cells = [heading, ["New"], ["Hello", *["https://drive.google.com/file/d/x1/view"] * (len(heading) - 1)], ["Gone"]]
        with contextlib.redirect_stdout(io.StringIO()):
            merged = add_earlier_results(cells, earlier, out / "audio")
        named = [dict(zip([h.lower() for h in merged[0]], row)) for row in merged[1:]]
        assert len(set(h.lower() for h in merged[0])) == len(merged[0]) == 4, merged[0]
        assert [row["audio link"] for row in named] == ["", "audio/a.mp3", ""], named
    table = out / "semicolons.csv"
    table.write_text("Text;Voice\nHello, you;Riyaa\n", encoding="utf-8")
    assert read_csv(table)[1] == ["Hello, you", "Riyaa"]


def test_script_files():
    code = (HERE / "Code.gs").read_text(encoding="utf-8")
    assert not re.search(r"vach_[A-Za-z0-9]{6,}", code), "a key is written in Code.gs"
    assert not re.search(r"\b(setTimeout|require\(|import |onEdit|newTrigger)", code), "not available in Apps Script, or runs by itself"
    manifest = json.loads((HERE / "appsscript.json").read_text(encoding="utf-8"))
    assert manifest["urlFetchWhitelist"] == ["https://api.vachana.ai/"] and len(manifest["oauthScopes"]) == 4
    s = Sheet(rows(1))
    s.choose("onOpen")
    assert all(s.eval(f"typeof {name} === 'function'") for _, name in s.eval("world.menu"))
    shared = HERE.parent / "tools" / "tags.json"
    if shared.exists():  # only in the full set of cookbooks
        config = json.loads(shared.read_text(encoding="utf-8"))
        assert s.eval("VOICES") == config["voices"] and s.eval("MODEL") == config["model"]
        assert sorted(s.eval("TAGS")) == sorted(t for tags in config["groups"].values() for t in tags)


def main() -> None:
    global TEMP
    os.environ["TIMBRE_DRY_RUN"] = "1"
    failed = 0
    with tempfile.TemporaryDirectory() as TEMP:
        for name, test in [(n, t) for n, t in globals().items() if n.startswith("test_")]:
            try:
                test()
                print(f"  ok      {name[5:].replace('_', ' ')}")
            except Exception as err:
                failed += 1
                print(f"  FAILED  {name[5:].replace('_', ' ')}: {type(err).__name__}: {err}")
    if failed:
        sys.exit(f"Error: {failed} check(s) failed.")
    print("All checks passed.")


if __name__ == "__main__":
    run(main)
