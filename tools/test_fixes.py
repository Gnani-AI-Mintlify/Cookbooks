"""Checks for mistakes that were found and fixed, so they can't come back. Free: no API key, nothing is sent.

    python tools/test_fixes.py

Each test names its cookbook. To see that a test really catches its mistake, run it on an older copy:

    python tools/test_fixes.py --root path/to/old/copy
"""
import asyncio
import concurrent.futures
import contextlib
import copy
import csv
import datetime as dt
import importlib.util
import inspect
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
if "--root" in sys.argv:
    at = sys.argv.index("--root")
    ROOT = Path(sys.argv[at + 1]).resolve()
    del sys.argv[at:at + 2]
os.environ["TIMBRE_DRY_RUN"] = "1"
os.environ["PYTHONUTF8"] = "1"
LOADED = {}


def load(script: str):
    """Import one cookbook script, such as '34/archive_calls.py', without letting same-named helpers mix."""
    if script not in LOADED:
        number, name = script.split("/")
        path = next(ROOT.glob(f"{int(number):03}-*/{name}"))
        sys.path.insert(0, str(path.parent))
        spec = importlib.util.spec_from_file_location(f"cookbook_{number}_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        try:
            spec.loader.exec_module(module)
        finally:
            sys.path.pop(0)
            for helper in ("gnani", "pii"):
                sys.modules.pop(helper, None)
        LOADED[script] = module
    return LOADED[script]


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return function(*args, **kwargs)


def run(number: str, *command, cwd: Path | None = None) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("LLM_", "GNANI_", "TIMBRE_"))}
    return subprocess.run([sys.executable, *map(str, command)], cwd=cwd or next(ROOT.glob(f"{int(number):03}-*")), env=env,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=100,
                          stdin=subprocess.DEVNULL)


def write_silence(path: Path, rate: int = 16000, seconds: float = 0.5) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(bytes(int(rate * seconds) * 2))


class Temp(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)


class C04Subtitles(Temp):
    def test_a_subtitle_with_a_broken_time_stops_the_run(self):
        m = load("04/srt_to_voiceover.py")
        srt = self.tmp / "a.srt"
        good = "1\n00:00:01,000 --> 00:00:02,000\nएक\n\n2\n00:00:03,000 --> 00:00:04,000\nदो\n"
        srt.write_text(good, encoding="utf-8")
        self.assertEqual(len(m.parse_srt(srt)), 2)
        srt.write_text(good.replace("03,000 -->", "03,000 ->"), encoding="utf-8")
        with self.assertRaises(ValueError):
            m.parse_srt(srt)
        srt.write_text("WEBVTT\n\n" + good + "\n\u200b\n\nNOTE made by me\n", encoding="utf-8")
        self.assertEqual(len(m.parse_srt(srt)), 2)


class C05Game(Temp):
    def go(self, *flags, translate=None):
        m = load("05/localise_and_voice.py")
        lines = {"lines": [{"key": "hello", "character": "hero", "text": self.english}]}
        (self.tmp / "s.json").write_text(json.dumps(lines), encoding="utf-8")
        fake = types.SimpleNamespace(synthesize=lambda text, **k: k["output_file"] and write_silence(Path(k["output_file"])))
        saved = {k: getattr(m, k) for k in ("TimbreClient", "translate", "llm_api_key")}
        env, argv = dict(os.environ), sys.argv
        m.TimbreClient, m.llm_api_key = (lambda: fake), (lambda: "x")
        m.translate = translate or (lambda *a: self.fail("translated when it should not be"))
        os.environ.update(LLM_BASE_URL="http://localhost:1", LLM_MODEL="x")
        sys.argv = ["x", "--strings", str(self.tmp / "s.json"), "--characters", str(self.characters()),
                    "--languages", "hi-IN", "--out", str(self.tmp / "out"), *flags]
        try:
            quiet(m.main)
        finally:
            sys.argv = argv
            os.environ.clear()
            os.environ.update(env)
            for k, v in saved.items():
                setattr(m, k, v)
        return json.loads((self.tmp / "out/translations.json").read_text(encoding="utf-8"))

    def characters(self) -> Path:
        source = json.loads(next(ROOT.glob("005-*/characters.json")).read_text(encoding="utf-8"))
        path = self.tmp / "c.json"
        path.write_text(json.dumps({"hero": next(iter(source.values()))}), encoding="utf-8")
        return path

    def test_your_own_translation_is_kept(self):
        self.english = "Hello"
        self.assertEqual(self.go(translate=lambda *a: "नमस्ते")["hi-IN"]["hello"], "नमस्ते")
        mine = self.tmp / "out/translations.json"
        mine.write_text(json.dumps({"hi-IN": {"hello": "प्रणाम"}}), encoding="utf-8")
        self.assertEqual(self.go()["hi-IN"]["hello"], "प्रणाम")
        self.english = "Hello!"  # your own correction is never replaced
        self.assertEqual(self.go()["hi-IN"]["hello"], "प्रणाम")

    def test_edited_english_is_translated_again(self):
        self.english = "Hello"
        self.go(translate=lambda *a: "नमस्ते")
        self.english = "Goodbye"
        self.assertEqual(self.go(translate=lambda *a: "अलविदा")["hi-IN"]["hello"], "अलविदा")

    def test_translations_flag_leaves_the_saved_file_alone(self):
        self.english = "Hello"
        saved, other = self.tmp / "out/translations.json", self.tmp / "other.json"
        saved.parent.mkdir()
        both = {"hi-IN": {"hello": "नमस्ते"}, "ta-IN": {"hello": "வணக்கம்"}}
        saved.write_text(json.dumps(both), encoding="utf-8")
        other.write_text(json.dumps({"hi-IN": {"hello": "प्रणाम"}}), encoding="utf-8")
        self.assertEqual(self.go("--translations", str(other)), both)


class C13Discharge(Temp):
    def setUp(self):
        super().setUp()
        self.m = load("13/make_discharge_pack.py")
        self.sample = json.loads(next(ROOT.glob("013-*/sample_approved.json")).read_text(encoding="utf-8"))

    def test_sample_is_approved(self):
        self.assertEqual(self.m.approval_hash(self.sample), self.sample["approval"]["sha256"])

    def test_any_edit_after_approval_is_noticed(self):
        for edit in (lambda d: d.update(patient_ref="SOMEONE-ELSE"), lambda d: next(x for x in d["lines"] if x["id"] == "warning_1").update(kind="label"),
                     lambda d: d["notes"].update(patient_ref="X"), lambda d: d["approval"].update(by="Dr. Nobody")):
            draft = copy.deepcopy(self.sample)
            edit(draft)
            self.assertNotEqual(self.m.approval_hash(draft), self.sample["approval"]["sha256"])

    def test_two_patients_never_share_a_folder(self):
        out = self.tmp / "pack"
        out.mkdir()
        (out / "manifest.json").write_text(json.dumps({"patient_ref": "OTHER"}), encoding="utf-8")
        args = types.SimpleNamespace(draft=next(ROOT.glob("013-*/sample_approved.json")), out=out, speed=1.0,
                                     template=next(ROOT.glob("013-*/sheet_template.html")), audio_url=None)
        self.m.TimbreClient, real = (lambda: self.fail("went on to voice it")), self.m.TimbreClient
        try:
            with self.assertRaisesRegex(ValueError, "another patient"):
                quiet(self.m.cmd_render, args)
        finally:
            self.m.TimbreClient = real

    def test_a_failed_render_keeps_the_audio_already_made(self):
        old = self.tmp / "pack/audio/01_intro.wav"
        write_silence(old)
        def fail(*a, **k):
            raise RuntimeError("service down")
        self.m.TimbreClient, real = (lambda: types.SimpleNamespace(synthesize=fail)), self.m.TimbreClient
        args = types.SimpleNamespace(draft=next(ROOT.glob("013-*/sample_approved.json")), out=self.tmp / "pack", speed=1.0,
                                     template=next(ROOT.glob("013-*/sheet_template.html")), audio_url=None)
        try:
            with self.assertRaises(RuntimeError):
                quiet(self.m.cmd_render, args)
        finally:
            self.m.TimbreClient = real
        self.assertTrue(old.exists())

    def test_an_approved_draft_is_not_replaced(self):
        out = self.tmp / "pack"
        out.mkdir()
        before = json.dumps(self.sample)
        (out / "draft.json").write_text(before, encoding="utf-8")
        r = run("13", "make_discharge_pack.py", "draft", "--out", out)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("approved", r.stdout + r.stderr)
        self.assertEqual((out / "draft.json").read_text(encoding="utf-8"), before)


class C15Bulletin(unittest.TestCase):
    def test_after_midnight_is_night_not_morning(self):
        said = load("15/make_bulletin.py").spoken_time
        for hour in (0, 1, 2, 3):
            self.assertTrue(said(hour).startswith("रात"), said(hour))
        self.assertTrue(said(6).startswith("सुबह"))


class C19Minutes(unittest.TestCase):
    def test_a_task_given_to_someone_else_is_marked_for_checking(self):
        m = load("19/meeting_to_minutes.py")
        turns = [{"start": 37.0, "who": "Ananya", "text": "रिलीज नोट्स तुम लिखोगे Wednesday शाम तक।"},
                 {"start": 49.0, "who": "Rohit", "text": "डन, और अनन्या, QA टीम को एक्सेस चाहिए।"},
                 {"start": 55.0, "who": "Ananya", "text": "मैं आज ही एक्सेस दिलवा देती हूँ।"}]
        for owner, said_at, doubt in (("Ananya", "00:49", True), ("Ananya", "00:37", True), ("Rohit", "00:49", False),
                                      ("Ananya", "00:55", False)):
            item = {"owner": owner, "said_at": said_at}
            self.assertEqual(m.owner_in_doubt(item, turns, lambda t: t["who"]), doubt, item)
        for own in ("I'll send you the report by Friday", "Thank you, I will fix the login bug", "मैं आपको रिपोर्ट भेज दूँगा",
                    "आपको रिपोर्ट भेज दूँगी", "आप देखिए, मैं कर दूँगा", "आपको कल भेज देता हूँ", "as you know the bug is mine"):
            turns = [{"start": 5.0, "who": "Ananya", "text": own}]
            self.assertFalse(m.owner_in_doubt({"owner": "Ananya", "said_at": "00:05"}, turns, lambda t: t["who"]), own)


        for given in ("you'll write the notes", "I want you to write the notes", "I think you should fix the login bug",
                      "मैं चाहता हूँ कि तुम ये लिखो", "मुझे लगता है आप ये कर दीजिए", "ये आपका काम है"):
            turns = [{"start": 5.0, "who": "Ananya", "text": given}]
            self.assertTrue(m.owner_in_doubt({"owner": "Ananya", "said_at": "00:05"}, turns, lambda t: t["who"]), given)


class C24Forms(Temp):
    def setUp(self):
        super().setUp()
        self.m = load("24/voice_form_filler.py")
        self.form = self.m.load_form(next(ROOT.glob("024-*/form.json")))

    def test_a_field_without_a_recording_is_not_complete(self):
        first = self.form["fields"][0]["id"]
        write_silence(self.tmp / "a" / f"{first}.wav")
        out = self.tmp / "out"
        out.mkdir()
        (out / "heard.json").write_text(json.dumps(
            {first: {"texts": ["एक"], "latency_ms": 1, "keyterms_confirmed": 0}}, ensure_ascii=False), encoding="utf-8")
        saved = {k: getattr(self.m, k) for k in ("to_value", "TimbreClient")}
        self.m.to_value = lambda *a: ("x", "ok", "")
        self.m.TimbreClient = lambda: types.SimpleNamespace(
            synthesize=lambda text, **k: write_silence(Path(k["output_file"]), self.m.RATE))
        try:
            quiet(self.m.fill, next(ROOT.glob("024-*/form.json")), self.tmp / "a", out, False, True)
        finally:
            for k, v in saved.items():
                setattr(self.m, k, v)
        record = json.loads((out / "record.json").read_text(encoding="utf-8"))
        self.assertFalse(record["complete"])
        self.assertEqual(len(record["fields"]), len(self.form["fields"]))

    def test_a_number_heard_digit_by_digit_is_kept_when_evon_returns_nothing(self):
        phone, day = {"type": "phone"}, dt.date(2026, 12, 25)
        for heard in ("9, 8, 7, 6, 5, 4, 3, 2, 1, 0।", "98765 43210"):
            self.assertEqual(self.m.check_value(phone, None, heard, day), ("9876543210", ""), heard)
        for heard in ("नहीं, 98765 43210 गलत है", "9, 8, 7, 6, 5", "पता नहीं", "।", "98765 43210, 98765 43211"):
            self.assertTrue(self.m.check_value(phone, None, heard, day)[1], heard)  # these still go to a person

    def test_changed_form_does_not_write_under_the_old_headings(self):
        def rows(form):
            return [{"id": f["id"], "value": f["id"], "status": "ok"} for f in form["fields"]]
        self.m.write_record(self.form, rows(self.form), self.tmp)
        changed = copy.deepcopy(self.form)
        changed["fields"].reverse()
        _, path = self.m.write_record(changed, rows(changed), self.tmp)
        with open(path, newline="", encoding="utf-8-sig") as f:
            last = list(csv.DictReader(f))[-1]
        for field in changed["fields"]:
            self.assertEqual(last[field["id"]], field["id"])


class C27Reading(unittest.TestCase):
    def test_only_a_full_correct_reading_is_praised(self):
        m = load("27/reading_fluency.py")
        story = "एक दिन मोहन से मिला और घर गया".split()

        def clip(heard):
            asked = {}
            real, m.practice_text = m.practice_text, lambda *a, **k: asked.setdefault("text", real(*a, **k))
            try:  # the same steps as assess(), with a made-up transcript
                ops = m.align(m.words(" ".join(story)), m.words(" ".join(heard)))
                result = m.score(story, heard, ops, 10.0, 60)
                unread = [story[p] for op, p, _ in ops if op == "unread"]
                try:
                    m.practice_text("Asha", result["missed_words"], "en-IN", None, unread)
                except TypeError:  # the old version never looked at the unread words
                    m.practice_text("Asha", result["missed_words"], "en-IN", None)
            finally:
                m.practice_text = real
            return asked["text"]

        self.assertIn("Well done", clip(story))
        for heard in ([], story[:3], [w for w in story if w != "से"]):
            self.assertNotIn("Well done", clip(heard), heard)


class C28Clinic(unittest.TestCase):
    def test_a_promise_without_action_is_sent_back(self):
        m = load("28/book_appointments.py")
        clinic = m.load_clinic(next(ROOT.glob("028-*/clinic.json")))
        data = json.loads(next(ROOT.glob("028-*/calendar.json")).read_text(encoding="utf-8"))
        calendar = m.Calendar(data, clinic, "9000000000")
        said = iter(["ज़रा रुकिए, मैं देख रही हूँ।", "किस दिन आना चाहेंगे?"])
        real, m.ask_evon = m.ask_evon, lambda *a: types.SimpleNamespace(
            content=(text := next(said)), tool_calls=None, model_dump=lambda **k: {"role": "assistant", "content": text})
        try:
            _, reply = m.evon_turn(None, {}, [], [], calendar, "hi-IN", clinic)
        finally:
            m.ask_evon = real
        self.assertEqual(reply, "किस दिन आना चाहेंगे?")


    def test_a_false_cancelled_is_never_spoken(self):
        m = load("28/book_appointments.py")
        clinic = m.load_clinic(next(ROOT.glob("028-*/clinic.json")))
        data = json.loads(next(ROOT.glob("028-*/calendar.json")).read_text(encoding="utf-8"))
        look = types.SimpleNamespace(id="1", function=types.SimpleNamespace(name="my_appointments", arguments="{}"))
        def message(text, calls=None):
            return types.SimpleNamespace(content=text, tool_calls=calls, model_dump=lambda **k: {})
        said = iter([message("", [look]), message("आपका अपॉइंटमेंट रद्द हो गया है।"), message("आपका अपॉइंटमेंट रद्द हो गया है।")])
        real, m.ask_evon = m.ask_evon, lambda *a: next(said)
        try:
            made, reply = m.evon_turn(None, {}, [], [], m.Calendar(data, clinic, "+91 00000 00003"), "hi-IN", clinic)
        finally:
            m.ask_evon = real
        self.assertEqual((len(made), reply), (1, ""))  # an empty reply hands the call to a person
        for text in ("आपका अपॉइंटमेंट 26 नवंबर को शाम पाँच बजे है।", "कल 10:30 और 11:00 बजे के समय खाली हैं, कृपया एक चुन लीजिए।"):
            said = iter([message("", [look]), message(text), message(text)])  # true, and worth saying
            m.ask_evon = lambda *a: next(said)
            try:
                reply = m.evon_turn(None, {}, [], [], m.Calendar(data, clinic, "+91 00000 00003"), "hi-IN", clinic)[1]
            finally:
                m.ask_evon = real
            self.assertEqual(reply, text)
        for done in ("এটি সফলভাবে বাতিল করা হয়েছে।", "உங்கள் அப்பாயிண்ட்மென்ட் ரத்து செய்யப்பட்டது.", "Your appointment has been cancelled."):
            self.assertTrue(m.DONE_RE.search(done), done)

    def test_a_complete_reply_without_a_question_mark_is_spoken(self):
        m = load("28/book_appointments.py")
        clinic = m.load_clinic(next(ROOT.glob("028-*/clinic.json")))
        data = json.loads(next(ROOT.glob("028-*/calendar.json")).read_text(encoding="utf-8"))
        real = m.ask_evon
        for text in ("कृपया मरीज़ का नाम बताइए।", "डॉक्टर सुबह दस बजे से शाम पाँच बजे तक मिलते हैं।"):
            m.ask_evon = lambda *a: types.SimpleNamespace(content=text, tool_calls=None, model_dump=lambda **k: {})
            try:
                _, reply = m.evon_turn(None, {}, [], [], m.Calendar(data, clinic, "9000000000"), "hi-IN", clinic)
            finally:
                m.ask_evon = real
            self.assertEqual(reply, text)


class C32Maths(unittest.TestCase):
    def test_different_maths_sounds_different_and_clear(self):
        m = load("32/make_talking_book.py")
        for language, root_end in (("hi-IN", "वर्गमूल ख़त्म"), ("en-IN", "end root")):
            say = lambda source: m.say_maths(source, m.words_for(language), "test")
            for a, b in ((r"\sqrt{2gh}", r"2g\sqrt{h}"), (r"\frac{1}{2}mv^2", r"\frac{1}{2mv^2}"), ("2^{n+1}", "2^n+1")):
                self.assertNotEqual(say(a), say(b))
            self.assertIn(root_end, say(r"\sqrt{2gh}"))
            self.assertIn(root_end, say(r"2g\sqrt{h}"))
            self.assertIn("1,00,000", say("1,00,000"))
            simple = say(r"\frac{20\ \text{N}}{0.08\ \text{m}^2} = 250\ \text{Pa}")  # clear already: nothing added
            self.assertNotIn("भिन्न", simple)
            self.assertNotIn("fraction", simple)


class C34Archive(unittest.TestCase):
    def text(self, said, asked=None):
        m = load("34/archive_calls.py")
        try:
            return m.process_turn(said, set(), *([asked] if asked else []))["text"]
        except TypeError:  # the old version never looked at the turn before
            return m.process_turn(said, set())["text"]

    def test_personal_numbers_are_masked(self):
        for said in ("मैंने 5000 रुपये 9876543210 पर भेजे थे।", "मेरा नंबर 98765-43210 है", "मेरा नंबर 987654। 3210 है",
                     "मेरा नंबर +91 9876543210 है", "मेरा नंबर +919876543210 है"):
            shown = self.text(said)
            self.assertIn("[PHONE]", shown, said)
            self.assertNotRegex(shown, r"3210|98765", said)
        for code in ("4821।", "0482।"):
            self.assertNotIn(code[:4], self.text(code, "कृपया OTP बताइए।"))

    def test_more_ways_to_say_a_number(self):
        for said in ("नंबर 98765 - 43210 है", "नंबर 98765... 43210 है", "पाँच हज़ार 98765 43210 पर भेजे"):
            shown = self.text(said)
            self.assertIn("[PHONE]", shown, said)
            self.assertNotIn("14567", shown, said)
        self.assertNotIn("913", self.text("OTP 482-913 है"))

    def test_dates_times_and_amounts_are_not_masked(self):
        for said in ("60000, 50000 रुपये", "दो चेक थे, 75000, 25000 रुपये", "23-12-2026 10-30 बजे", "2023-2024 2024-2025 का स्टेटमेंट"):
            self.assertNotIn("[", self.text(said), said)
        for said in ("पौने बारह बजे", "सवा ग्यारह बजे फोन करना", "साढ़े तीन बजे"):
            self.assertEqual(self.text(said), said)
        self.assertNotIn("[", self.text("60000, 50000 दिए"))
        self.assertIn("125000", self.text("एक लाख 25000 रुपये"))
        self.assertNotIn("4821", self.text("4821 भेजा है", "कृपया OTP बताइए।"))
        for said in ("मुझे 5000 भेजने हैं", "2026 में खाता खोला था", "मेरा बैलेंस 5000 है"):
            self.assertNotIn("[OTP]", self.text(said, "कृपया OTP बताइए।"), said)

    def test_amounts_stay(self):
        self.assertIn("5000", self.text("मैंने 5000 रुपये भेजे थे।"))
        self.assertIn("1,25,000", self.text("मैंने 1,25,000 रुपये भेजे थे।").replace("125000", "1,25,000"))


class C40Survey(Temp):
    def ask(self, said, **question):
        q = {"type": "number", "min": 0, "max": 100000, **question}
        return load("40/fill_survey_forms.py").parse_answer(q, said, {})

    def test_numbers(self):
        for said, value in (("पौने आठ हज़ार", 7750), ("सवा सात हज़ार", 7250), ("सवा सौ", 125), ("पौने दो सौ", 175),
                            ("साढ़े तीन हज़ार", 3500), ("पाँच", 5)):
            self.assertEqual(self.ask(said), (value, "ok"), said)

    def test_unclear_answers_are_flagged(self):
        for said in ("दो तीन लोग हैं", "दो-तीन लोग", "ढाई", "चार नहीं", "दो सवा दो सौ", "हज़ार-बारह सौ", "चार साढ़े चार हज़ार",
                     "सौ दो सौ", "ढाई तीन हज़ार", "हज़ार दो हज़ार"):
            self.assertNotEqual(self.ask(said)[1], "ok", said)
        value, status = self.ask("एक भी नहीं")
        self.assertEqual(value, 0)
        self.assertNotEqual(status, "ok")
        options = [{"value": "handpump", "say": ["हैंडपंप"]}, {"value": "tap", "say": ["नल"]}]
        self.assertNotEqual(self.ask("हैंडपंप नहीं है, नदी से", type="choice", options=options)[1], "ok")
        self.assertEqual(self.ask("हम चार हैं, और कोई नहीं")[0], 4)
        self.assertEqual(self.ask("हैंडपंप से, और कुछ नहीं", type="choice", options=options), ("handpump", "ok"))
        self.assertEqual(self.ask("हैंडपंप से", type="choice", options=options), ("handpump", "ok"))

    def test_corrections_in_answers_csv_are_kept(self):
        m = load("40/fill_survey_forms.py")
        survey = m.load_survey(next(ROOT.glob("040-*/survey.json")))
        ids = [q["id"] for q in survey["questions"]]
        blank = {"value": 1, "status": "ok", "heard": "x", "at": 0.0}
        answers = {q: dict(blank) for q in ids[:-1]}  # the last question was added to the survey later
        answers[ids[0]] = {"value": None, "status": "check: no number heard", "heard": "", "at": 0.0}
        folder = self.tmp / "interviews"
        folder.mkdir()
        item = {"id": "HH-001", "recording": "a.wav", "seconds": 1, "answers": answers, "transcript": []}
        (folder / "HH-001.json").write_text(json.dumps(item), encoding="utf-8")
        quiet(m.write_tables, survey, self.tmp)
        table = self.tmp / "answers.csv"
        for _ in range(3):  # the correction must survive every later run, not just the next one
            with open(table, newline="", encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
            rows[0][ids[0]] = "42"
            with open(table, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            for _ in range(2):
                quiet(m.write_tables, survey, self.tmp)
                with open(table, newline="", encoding="utf-8-sig") as f:
                    self.assertEqual(next(csv.DictReader(f))[ids[0]], "42")


    def test_a_table_spoiled_by_excel_is_refused_and_old_corrections_expire(self):
        m = load("40/fill_survey_forms.py")
        survey = m.load_survey(next(ROOT.glob("040-*/survey.json")))
        name, income = "head_name", "monthly_income"
        folder, table = self.tmp / "interviews", self.tmp / "answers.csv"
        folder.mkdir()

        def save(earned):
            answers = {q["id"]: {"value": 1, "status": "ok", "heard": "x", "at": 0.0} for q in survey["questions"]}
            answers[name]["value"], answers[income]["value"] = "रमेश भूरिया", earned
            (folder / "HH-1.json").write_text(json.dumps(
                {"id": "HH-1", "recording": "a.wav", "seconds": 1, "answers": answers, "transcript": []}), encoding="utf-8")

        def read():
            with open(table, newline="", encoding="utf-8-sig") as f:
                return next(csv.DictReader(f))
        save(7500)
        quiet(m.write_tables, survey, self.tmp)
        good = table.read_bytes()
        table.write_bytes(good.decode("utf-8-sig").replace("7500", "8000").encode("cp1252", "replace"))
        with self.assertRaises(ValueError):
            quiet(m.write_tables, survey, self.tmp)
        self.assertFalse((self.tmp / "corrections.json").exists())
        table.write_bytes(good.replace(b"7500", b"8000"))
        quiet(m.write_tables, survey, self.tmp)
        self.assertEqual((read()[name], read()[income]), ("रमेश भूरिया", "8000"))
        table.write_bytes(table.read_bytes().replace(b"8000", b"8500"))
        save(12000)  # corrected once more, and recorded again before the next run
        quiet(m.write_tables, survey, self.tmp)
        self.assertEqual(read()[income], "12000")


class C45Anonymiser(Temp):
    def test_everyday_words_are_not_names_and_common_spellings_are(self):
        m = load("45/anonymise_calls.py")
        settings = m.load_settings(next(ROOT.glob("045-*/calls.json")), next(ROOT.glob("045-*/sample_calls")))
        cls = next(c for c in vars(m).values() if isinstance(c, type) and hasattr(c, "add_name"))
        book = cls(settings, settings["calls"][0])
        for name in ("माया", "मान", "वर्मा", "जय", "राव", "नेहा", "राजेश"):
            book.add_name(name, "")
        self.assertEqual(book.redact("I may call the good man on Monday", 1)[0], "I may call the good man on Monday")
        for said in ("Maya", "Verma", "Jai", "Rao", "Neha's", "Neha/Rajesh", "नेहा/राजेश", "राजेशजी,", "Rajesh-ji",
                     "Rajesh,Neha"):
            shown = book.redact(f"yes {said} here", 1)[0]
            self.assertIn("[", shown, said)
            self.assertNotRegex(shown, "Maya|Verma|Jai|Rao|Neha|Rajesh|नेहा|राजेश")
            self.assertTrue(book.leaks(said), said)
        self.assertEqual(book.redact("60 km/h पर follow-up w/o delay", 1)[0], "60 km/h पर follow-up w/o delay")

    def test_short_names_are_found_in_both_scripts(self):
        m = load("45/anonymise_calls.py")
        settings = m.load_settings(next(ROOT.glob("045-*/calls.json")), next(ROOT.glob("045-*/sample_calls")))
        names = {"नेहा": "Neha", "आशा": "Asha", "अमन": "Aman", "खान": "Khan", "सिंह": "Singh", "प्रिया": "Priya"}
        book = m.Anonymiser(settings, settings["calls"][0]) if hasattr(m, "Anonymiser") else None
        if book is None:
            cls = next(c for c in vars(m).values() if isinstance(c, type) and hasattr(c, "add_name"))
            book = cls(settings, settings["calls"][0])
        for hindi, english in names.items():
            book.add_name(hindi, "")
            self.assertIsNotNone(book.name_part(english.lower()), english)
        self.assertIsNone(book.name_part("phone"))

    def test_plus_91_number_is_found(self):
        m = load("45/anonymise_calls.py")
        settings = m.load_settings(next(ROOT.glob("045-*/calls.json")), next(ROOT.glob("045-*/sample_calls")))
        cls = next(c for c in vars(m).values() if isinstance(c, type) and hasattr(c, "add_name"))
        for said in ("मेरा नंबर +919876543210 है", "मेरा नंबर +91 9876543210 है"):
            shown, spoken = cls(settings, settings["calls"][0]).redact(said, 1)
            self.assertNotIn("9876543210", shown.replace(" ", ""))

    def test_old_copies_of_a_call_are_removed(self):
        source = next(ROOT.glob("045-*/anonymise_calls.py")).read_text(encoding="utf-8")
        body = source[source.index("def anonymise_call("):source.index("def anonymise(args)")]
        self.assertRegex(body, r'for place in \("shareable", "held_back"\)[\s\S]+unlink\(missing_ok=True\)')


class C48And51Masking(unittest.TestCase):
    def test_common_formats(self):
        for script in ("48/pii.py", "51/pii.py"):
            m = load(script)
            for said, kind in (("call 987 654 3210", "PHONE"), ("(98765) 43210", "PHONE"), ("987654। 3210", "PHONE"),
                               ("+91-98765-43210", "PHONE"), ("98765 43210", "PHONE"), ("PAN abcde1234f", "PAN"),
                               ("PAN ABCDE 1234 F", "PAN"), ("account number 12345678", "ACCOUNT"),
                               ("मेरा खाता नंबर 123456789012", "ACCOUNT"), ("Anita.Sharma@Example.COM", "EMAIL")):
                self.assertIn(kind, [h["type"] for h in m.find(said)], f"{script}: {said}")
            self.assertEqual(m.find("I paid 5000 rupees on 12 December 2026"), [])
            for said in ("account opened on 12-12-2026", "खाते में 12-12-2026 को पैसे आए", "account statement 2023-2024",
                         "My account was debited 15000000", "rates are 8.5 9.5 7.25 6.75 10.5", "रेट 8.25 8.50 8.75 9.00 है",
                         "60000. 50000 rupees", "marks 85 90 78 88 92", "paid 60000, 50000 and 40000", "invoice 6789 2024 25", "7 2026-12-24 5", "CLASS 2026 A", "BLOCK 1234 A"):
                self.assertEqual(m.find(said), [], f"{script}: {said}")
            for said in ("98765, 43210", "98765 - 43210", "pan abcde 1234 f", "send 9876543210 rupees 500", "98765.43210", "98765 / 43210",
                         "aadhaar 1234 5678 9012-3"):
                self.assertTrue(m.find(said), f"{script}: {said}")
            self.assertNotIn("90", m.redact("A/c 5010 0234 5678 90")[0])
            self.assertNotIn("90", m.redact("खाता संख्या 5010-0234-5678-90")[0])
            email = [h["value"] for h in m.find("Write to a@example.com. Please call me")]
            self.assertEqual(email, ["a@example.com"])

    def test_the_two_copies_are_the_same(self):
        a, b = (next(ROOT.glob(f"{int(n):03}-*/pii.py")).read_bytes() for n in ("48", "51"))
        self.assertEqual(a, b)


class C49Interview(Temp):
    def test_a_wrong_answers_folder_stops_the_run(self):
        r = run("49", "interview_coach.py", "samples/support_executive.json", "--answers", self.tmp / "none", "--dry-run")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no answers found", r.stdout + r.stderr)


class C52Crm(unittest.TestCase):
    def test_dates(self):
        m, today = load("52/app.py"), dt.date(2026, 12, 23)  # a Wednesday
        for said, date in (("Thursday", "2026-12-24"), ("next week Tuesday", "2026-12-29"), ("next Tuesday", "2026-12-29"),
                           ("tomorrow", "2026-12-24"), ("today", "2026-12-23"), ("day after tomorrow", "2026-12-25"),
                           ("गुरुवार", "2026-12-24"), ("Wednesday", "2026-12-30"), ("15 January", "2027-01-15"),
                           ("in 3 days", "2026-12-26")):
            self.assertEqual(m.resolve_date(said, today), date, said)

    def test_a_date_worked_out_by_the_model_is_not_trusted(self):
        m = load("52/app.py")
        today = dt.date(2026, 12, 23)
        self.assertIsNone(m.resolve_date("2027-01-05", today))
        self.assertIn("check", m.day_said("2027-01-05", today))
        self.assertEqual(m.day_said({"day": "next week tuesday", "date": None}, today), "2026-12-29")
        self.assertIsNone(m.day_said("null", today))
        for memo in ("मंगलवार को शाम 5 बजे। डेक भेजना है।", "call at 11 a.m. Tuesday", "Tuesday 11am", "ग्यारह बजे", "at 5 on Friday", "Tuesday at five pm",
                     "half past four in the evening", "Tuesday, 5 in the evening", "5 P M", "around 5", "at eleven thirty", "साढ़े चार पर"):
            self.assertTrue(m.TIME_SAID_RE.search(memo), memo)
        self.assertFalse(m.TIME_SAID_RE.search("मंगलवार को मिलेंगे, 30 minutes की कॉल"))

    def test_dates_that_are_easy_to_get_wrong(self):
        m, today = load("52/app.py"), dt.date(2026, 12, 23)
        for said, date in (("monday, 4 january", "2027-01-04"), ("tuesday 5 january", "2027-01-05"), ("january 5th", "2027-01-05"),
                           ("15 january 2028", "2028-01-15"), ("december 2027", None), ("first monday of january", None),
                           ("last friday", None), ("not today, friday", None), ("3 decks", None), ("maybe 5", None),
                           ("friday in 2 weeks", None), ("in 2 weeks thursday", None), ("in 2 weeks", "2027-01-06"), ("कल या परसों", None),
                           ("अगले महीने सोमवार", None), ("5 or 6 january", None), ("10 to 12 january", None)):
            self.assertEqual(m.resolve_date(said, today), date, said)


class C56Delivery(Temp):
    def test_exceptions_from_every_run_are_kept(self):
        import shutil
        source = next(ROOT.glob("056-*"))
        copy_ = self.tmp / source.name
        shutil.copytree(source, copy_, ignore=shutil.ignore_patterns("out", "__pycache__"))
        counts = []
        for _ in range(2):
            for name in sorted(p.name for p in (copy_ / "public").glob("update_*.wav")):
                r = run("56", "app.py", f"public/{name}", "--dry-run", cwd=copy_)
                self.assertEqual(r.returncode, 0, r.stderr)
            path = next(copy_.rglob("exceptions.csv"), None)
            self.assertIsNotNone(path, "the samples should give at least one exception")
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count("\ufeff"), 1)
            counts.append(len(text.splitlines()) - 1)
        self.assertGreater(counts[0], 0)
        self.assertEqual(counts[1], 2 * counts[0])


class C66Hotel(unittest.TestCase):
    def test_a_new_enquiry_forgets_the_old_read_back(self):
        try:
            m = load("66/hotel_agent.py")
        except ImportError:
            self.skipTest("cookbook 66 has its own environment")
        agent = types.SimpleNamespace(draft={"room_id": "old"}, booked=True, log=[],
                                      books=types.SimpleNamespace(problem=lambda *a: "too many guests"),
                                      _note=lambda tool, result, **k: result)
        cls = next(c for c in vars(m).values() if isinstance(c, type) and hasattr(c, "check_rooms"))
        import asyncio
        method = cls.check_rooms
        method = getattr(method, "__wrapped__", None) or getattr(method, "_func", None) or method
        asyncio.run(method(agent, "2026-12-24", 1, 9))
        self.assertIsNone(agent.draft)


def wav_bytes(seconds: float = 0.5, rate: int = 24000, level: int = 0) -> bytes:
    data = io.BytesIO()
    with wave.open(data, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(level.to_bytes(2, "little", signed=True) * int(rate * seconds))
    return data.getvalue()


class FakeTimbre:
    """Stands in for TimbreClient. Writes down every text it is asked to voice."""
    api_key = "vach_test"

    def __init__(self):
        self.sent = []

    def synthesize(self, text, output_file=None, **kwargs):
        self.sent.append(text)
        audio = wav_bytes(level=100 + len(self.sent))
        if output_file:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            Path(output_file).write_bytes(audio)
        return audio


class Blocker(Temp):
    """A run with the network cut off: any request that isn't replaced by the test fails."""

    def setUp(self):
        super().setUp()
        self.timbre = FakeTimbre()
        for item in (mock.patch.dict(os.environ, {"GNANI_API_KEY": "vach_test", "LLM_MODEL": "evon-v3.5",
                                                  "LLM_BASE_URL": "https://api.vachana.ai/v1"}),
                     mock.patch("requests.sessions.Session.request", side_effect=AssertionError("a request was sent"))):
            item.start()
            self.addCleanup(item.stop)

    def start(self, m, *args, **replace):
        """Run the script's main() as if typed in a terminal. Returns what it printed."""
        if hasattr(m, "TimbreClient"):
            replace.setdefault("TimbreClient", lambda *a, **k: self.timbre)
        out = io.StringIO()
        with contextlib.ExitStack() as stack:
            for name, value in replace.items():
                stack.enter_context(mock.patch.object(m, name, value))
            stack.enter_context(mock.patch.object(sys, "argv", ["script.py", *map(str, args)]))
            stack.enter_context(contextlib.redirect_stdout(out))
            try:
                m.main()
            finally:
                self.printed = out.getvalue()
        return self.printed

    def edited(self, source: str, change) -> Path:
        """A copy of a cookbook's JSON file with one change made to it."""
        path = next(ROOT.glob(source))
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data)
        changed = self.tmp / path.name
        changed.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return changed

    def folder_copy(self, number: str, env: str) -> Path:
        folder = self.tmp / number
        shutil.copytree(next(ROOT.glob(f"{int(number):03}-*")), folder,
                        ignore=shutil.ignore_patterns("out", ".venv", ".env", "__pycache__", "*.mp3"))
        (folder / ".env").write_text(env, encoding="utf-8")
        return folder


class PaidOnce(Blocker):
    """What has been paid for is kept, and is not paid for again."""

    def test_36_both_speeds_are_kept(self):
        m = load("36/make_shorts.py")
        batch = {"voice": "Shivani", "language": "hi-IN"}
        video, saved = {"id": "a", "script": "पहला वाक्य यहाँ है। दूसरा वाक्य यहाँ है।"}, {}
        with mock.patch.object(m, "speech_bounds", lambda samples, rate: (0, len(samples))):
            for speed in (1.0, 1.2):
                m.voice_sentences(self.timbre, saved, self.tmp, video, batch, speed)
            paid = len(self.timbre.sent)
            for speed in (1.0, 1.2):
                m.voice_sentences(self.timbre, saved, self.tmp, video, batch, speed)
        self.assertEqual(len(self.timbre.sent), paid, "a second run paid again")

    def test_32_a_paragraph_added_at_the_top_costs_one_paragraph(self):
        m = load("32/make_talking_book.py")
        blocks = [{"id": "h", "kind": "heading", "level": 1, "text": "शीर्षक"}]
        blocks += [{"id": f"p{n}", "kind": "paragraph", "text": f"यह पैराग्राफ {word} है।"}
                   for n, word in enumerate(("पहला", "दूसरा", "तीसरा", "चौथा"))]
        spoken = self.tmp / "spoken.json"

        def render():
            spoken.write_text(json.dumps({"title": "T", "language": "hi-IN", "source": "chapter.md", "blocks": blocks},
                                         ensure_ascii=False), encoding="utf-8")
            self.start(m, "render", "--spoken", spoken)
            folder = self.tmp / "audio"
            saved = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
            names = [f"{n:03d}_{b['kind']}.wav" for n, b in enumerate(blocks, start=1)]
            return {saved[name]["text"]: (folder / name).read_bytes() for name in names}
        before = render()
        self.timbre.sent.clear()
        blocks.insert(1, {"id": "new", "kind": "paragraph", "text": "यह नया है।"})
        after = render()
        self.assertEqual(self.timbre.sent, ["यह नया है।"])
        for text, audio in before.items():
            self.assertEqual(after[text], audio, f"the wrong audio is saved for {text}")

    def test_19_the_transcript_is_saved_before_evon_is_asked(self):
        m = load("19/meeting_to_minutes.py")
        doc = {"duration_seconds": 4, "segments": [
            {"speaker_id": 0, "start_time": 0, "end_time": 2, "text": "नमस्ते सब लोग"},
            {"speaker_id": 1, "start_time": 2, "end_time": 4, "text": "नमस्ते"}]}

        def broken(*args, **kwargs):
            raise ValueError("Evon did not reply with JSON")
        with self.assertRaisesRegex(ValueError, "Evon did not"):
            self.start(m, "--out", self.tmp / "out", transcribe_meeting=lambda *a, **k: doc, name_with_evon=broken)
        self.assertTrue((self.tmp / "out/prisma_transcript.json").exists())

    def test_22_finished_hinglish_lines_are_saved(self):
        m = load("22/make_subtitles.py")
        words = ("एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ")
        doc = {"duration_seconds": 400, "segments": [
            {"speaker_id": 0, "start_time": n * 4, "end_time": n * 4 + 3, "text": f"{words[n % 8]} {words[n // 8]} बात"}
            for n in range(60)]}
        calls = []

        def evon(llm, usage, system, text, *rest):
            calls.append(text)
            if len(calls) > 1:
                raise ValueError("Evon is busy")
            return {n: "ek do baat" for n in json.loads(text)}
        with self.assertRaisesRegex(ValueError, "busy"):
            self.start(m, "--out", self.tmp, transcribe=lambda *a, **k: doc, ask_evon=evon)
        self.assertTrue((self.tmp / "hinglish.json").exists(), "the lines already paid for were lost")
        self.assertGreater(len(json.loads((self.tmp / "hinglish.json").read_text(encoding="utf-8"))["lines"]), 20)

    def test_40_one_failed_recording_keeps_the_others(self):
        m = load("40/fill_survey_forms.py")
        folder, sent, broken = self.tmp / "rec", [], {"HH-2"}
        for n in (1, 2, 3):
            write_silence(folder / f"HH-{n}.wav", seconds=0.5 + n / 10)

        def prisma(method, url, key, **kwargs):
            if method == "post" and not url.endswith("/start"):
                sent.append(kwargs["files"][1][1][0])
                return {"job_id": sent[-1]}
            if url.endswith("/files"):
                if any(name in url for name in broken):
                    return {"data": [{"status": "FAILED", "error_message": "damaged"}]}
                return {"data": [{"status": "COMPLETED", "transcript_url": "link"}]}
            return {"duration_seconds": 1, "segments": []} if url == "link" else {"status": "COMPLETED"}
        args = ("fill", "--audio", folder, "--out", self.tmp / "out", "--poll", "0")
        with self.assertRaises(ValueError):
            self.start(m, *args, prisma=prisma)
        self.assertEqual({p.stem for p in (self.tmp / "out/interviews").glob("*.json")}, {"HH-1", "HH-3"})
        self.assertTrue((self.tmp / "out/answers.csv").exists())
        self.assertIn("HH-2", self.printed)
        sent.clear()
        broken.clear()
        self.start(m, *args, prisma=prisma)
        self.assertEqual(sent, ["HH-2.wav"], "recordings already paid for were sent again")

    def test_a_retry_sends_the_whole_recording_again(self):
        """A busy reply (429) is retried. The first try must not use up the file, or the second one is empty."""
        clip = self.tmp / "a.wav"
        write_silence(clip)
        for script, function in (("19/meeting_to_minutes.py", "transcribe_meeting"), ("21/hybrid_transcript.py", "transcribe_meeting"),
                                 ("22/make_subtitles.py", "transcribe"), ("23/voice_note_archive.py", "transcribe_long"),
                                 ("23/voice_note_archive.py", "transcribe_short"), ("34/archive_calls.py", "run_jobs"),
                                 ("40/fill_survey_forms.py", "run_jobs"), ("41/transcribe_in_pieces.py", "batch_transcribe")):
            sizes, m = [], load(script)

            class Enough(Exception):
                pass

            def post(url, files=None, **kwargs):
                parts = files.values() if isinstance(files, dict) else [part for name, part in files if name == "files"]
                for name, data, *_ in parts:
                    sizes.append(len(data if isinstance(data, bytes) else data.read()))
                if len(sizes) == 2:
                    raise Enough
                return types.SimpleNamespace(status_code=429, text="busy", headers={})
            config, job = {}, {"path": clip, "config": {}, "rec": {"id": "a"}, "id": "a"}
            arguments = {"audio": clip, "path": clip, "config": config, "language": "hi-IN", "fmt": "transcribe", "context": {"language_code": "hi-IN", "format": "transcribe"}, "key": "k",
                         "poll": 0, "timeout": 1, "jobs": [job], "finished": None, "remember": None, "report": {"language_code": "hi-IN"}}
            called = getattr(m, function)
            given = [arguments[name] for name in inspect.signature(called).parameters if name in arguments]
            with self.subTest(f"{script} {function}"), mock.patch("requests.post", post), mock.patch("time.sleep"), \
                    self.assertRaises(Enough):
                quiet(called, *given)
            self.assertEqual(sizes, [clip.stat().st_size] * 2, script)

    def test_40_a_lost_connection_does_not_pay_twice(self):
        m = load("40/fill_survey_forms.py")
        folder, sent, polls = self.tmp / "rec", [], []
        write_silence(folder / "HH-1.wav")

        def prisma(method, url, key, **kwargs):
            if method == "post" and not url.endswith("/start"):
                sent.append(url)
                return {"job_id": "job"}
            if url.endswith("/job"):
                polls.append(url)
                if len(polls) == 1:
                    raise ValueError("Could not reach Prisma: ConnectionError")
                return {"status": "RUNNING" if len(polls) < 4 else "COMPLETED"}
            if url.endswith("/files"):
                return {"data": [{"status": "COMPLETED", "transcript_url": "link"}]}
            return {"duration_seconds": 1, "segments": []}
        args = ("fill", "--audio", folder, "--out", self.tmp / "out", "--poll", "0.01", "--timeout")
        with self.assertRaises(ValueError):  # the first run gives up while the job is still running
            self.start(m, *args, "0", prisma=prisma)
        self.start(m, *args, "5", prisma=prisma)
        self.assertEqual(len(sent), 1, "the recording was sent and paid for twice")
        self.assertTrue((self.tmp / "out/interviews/HH-1.json").exists())
        polls.clear()

    def test_a_new_voice_makes_new_clips(self):
        m = load("26/front_desk_phrasebook.py")
        book = m.load_phrasebook(next(ROOT.glob("026-*/phrasebook.json")))
        quiet(m.build_clips, book, self.tmp, self.timbre)
        code = next(iter(book["languages"]))
        book["languages"][code]["voice"] = "Riyaa" if book["languages"][code]["voice"] != "Riyaa" else "Tarika"
        self.timbre.sent.clear()
        quiet(m.build_clips, book, self.tmp, self.timbre)
        self.assertEqual(len(self.timbre.sent), sum(c == code for _, c, _ in m.replies(book)))
        for script in ("27/reading_fluency.py", "29/viva_tutor.py"):
            m, saved, clip = load(script), {}, self.tmp / script[:2] / "a.wav"
            self.timbre.sent.clear()
            for voice in ("Shivani", "Shivani", "Riyaa"):
                m.render_if_changed(self.timbre, saved, "k", "नमस्ते", clip, voice, "hi-IN")
            self.assertEqual(len(self.timbre.sent), 2, script)

    def test_55_a_new_voice_makes_a_new_clip_and_the_script_is_romanised(self):
        command = ["app.py", "--dry-run", "--out", self.tmp]
        first = run("55", *command)
        self.assertIn("mujhe", first.stdout)
        run("55", *command, "--voice", "Riyaa")
        folder = self.tmp / "dry-run/coach/hi-01"
        self.assertIn("mujhe", (folder / "report.html").read_text(encoding="utf-8"))
        self.assertEqual(len([p for p in folder.glob("reference_*.wav") if "_1.0" in p.name]), 2)

    def test_46_ctrl_c_still_saves_the_timings(self):
        m = load("46/voice_agent.py")

        async def talk(agent, tts):
            agent.turns.append({"turn": 1, "caller": "(greeting)", "first_audio_s": 0.5})
            await asyncio.sleep(30)

        async def call():
            task = asyncio.create_task(m.run(args))
            await asyncio.sleep(1)
            task.cancel()  # what Python does to the running call on Ctrl+C
            await task
        caller = next(ROOT.glob("046-*")) / "samples/caller.wav"
        args = m.build_parser().parse_args(["--caller", str(caller), "--dry-run", "--out", str(self.tmp)])
        with mock.patch.object(m, "agent_greet", talk), self.assertRaises(asyncio.CancelledError):
            quiet(asyncio.run, call())
        saved = self.tmp / "dry-run/voice-agent/latency.csv"
        self.assertTrue(saved.exists(), "the timings were lost")
        self.assertIn("(greeting)", saved.read_text(encoding="utf-8"))


class CheckedFirst(Blocker):
    """Mistakes in a settings file or a recording are found before anything is paid for."""

    def refused(self, script, *args, says):
        with self.assertRaises((ValueError, OSError, KeyError)) as caught:
            self.start(load(script), *args)
        self.assertEqual(self.timbre.sent, [], script)
        self.assertIn(says, str(caught.exception), script)

    def test_misspelled_voices(self):
        def last(voices):
            voices[list(voices)[-1]] = "Shivanee"

        def character(data):
            data[list(data)[-1]]["voices"] = {"bn-IN": "Shivanee"}
        out = ("--out", self.tmp / "out")
        notes = next(ROOT.glob("017-*/sample_notes.json"))
        for script, *args in (
                ("02/make_episode.py", "--cast", self.edited("002-*/cast.json", lambda d: last(d["voices"])), *out),
                ("12/announce_proxy.py", "prerender", "--cache", self.tmp / "cache", "--announcements",
                 self.edited("012-*/announcements.json", lambda d: last(d["voices"]))),
                ("17/produce_episode.py", "--show", self.edited("017-*/show.json", lambda d: last(d["hosts"])),
                 "--notes", notes, *out),
                ("05/localise_and_voice.py", "--characters", self.edited("005-*/characters.json", character),
                 "--translations", next(ROOT.glob("005-*/sample_translations.json")), *out)):
            with self.subTest(script):
                self.timbre.sent.clear()
                self.refused(script, *args, says="Shivanee")

    def test_17_missing_show_settings(self):
        for field in ("author", "feed", "show", "slug"):
            with self.subTest(field):
                self.timbre.sent.clear()
                self.refused("17/produce_episode.py", "--show", self.edited("017-*/show.json", lambda d: d.pop(field)),
                             "--notes", next(ROOT.glob("017-*/sample_notes.json")), "--out", self.tmp / "out", says=field)

    def test_26_bad_recordings(self):
        write_silence(self.tmp / "v/a.wav", 24000)
        bad = self.tmp / "v/b.wav"
        for make in (lambda: bad.write_bytes(b"not a recording"), lambda: write_silence(bad, 24000, 31)):
            make()
            self.refused("26/front_desk_phrasebook.py", "listen", "--audio", self.tmp / "v", "--no-llm",
                         "--out", self.tmp / "out", says="b.wav is")

    def test_27_bad_recording(self):
        def students(data):
            for n, student in enumerate(data["students"]):
                student["recording"] = str(self.tmp / f"s{n}.wav")
                write_silence(self.tmp / f"s{n}.wav")
            (self.tmp / f"s{n}.wav").write_bytes(b"not a recording")
        self.refused("27/reading_fluency.py", "assess", "--class-file", self.edited("027-*/class.json", students),
                     "--out", self.tmp / "out", says=".wav is not")

    def test_28_bad_recording(self):
        m = load("28/book_appointments.py")
        calls = json.loads(next(ROOT.glob("028-*/sample_calls.json")).read_text(encoding="utf-8"))["calls"]
        turns = [m.turn_file(self.tmp / "calls", c, n) for c in calls for n in range(1, len(c["turns"]) + 1)]
        for path in turns:
            write_silence(path, 24000)
        turns[-1].write_bytes(b"not a recording")
        self.refused("28/book_appointments.py", "answer", "--audio", self.tmp / "calls", "--no-llm",
                     "--out", self.tmp / "out", says=".wav is not")

    def test_without_a_key_the_gnani_key_is_named(self):
        for number, script in (("05", "localise_and_voice.py"), ("15", "make_bulletin.py"), ("16", "brand_lexicon.py"),
                               ("17", "produce_episode.py"), ("18", "make_announcements.py")):
            with self.subTest(number):
                folder = self.folder_copy(number, "LLM_BASE_URL=https://api.vachana.ai/v1\nLLM_MODEL=evon-v3.5\n")
                command = [script, "audition"] if number == "16" else [script, "--out", folder / "o"]
                result = run(number, *command, cwd=folder)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Set GNANI_API_KEY", result.stderr)

    def test_json_typing_mistakes_name_the_file(self):
        bad = self.tmp / "bad.json"
        bad.write_text('{\n "criteria": [\n  {"id": 1}\n  {"id": 2}\n ]\n}', encoding="utf-8")
        phrases = self.folder_copy("55", "")
        (phrases / "data/phrases.json").write_text(bad.read_text(encoding="utf-8"), encoding="utf-8")
        for number, name, *command in (("48", "bad.json", "qa_scorecards.py", "samples/calls", "--rubric", bad),
                                       ("49", "bad.json", "interview_coach.py", bad, "--answers", self.tmp),
                                       ("55", "phrases.json", "app.py")):
            with self.subTest(number):
                result = run(number, *command, "--dry-run", "--out", self.tmp / "out", cwd=phrases if number == "55" else None)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn(name, result.stderr)
                self.assertIn("line 4", result.stderr)

    def test_24_hindi_in_topic_is_explained(self):
        form = self.edited("024-*/form.json", lambda d: d.update(topic="फ़सल बीमा"))
        result = run("24", "dry_run.py", "voice_form_filler.py", "fill", "--form", form, "--out", self.tmp / "out", "--no-llm")
        self.assertIn("write it in English letters", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_a_missing_file_you_named_stops_the_run(self):
        for number, option, name in (("52", "--contacts", "nowhere.csv"), ("53", "--glossary", "nowhere.txt")):
            with self.subTest(number):
                sample = next(next(ROOT.glob(f"{int(number):03}-*")).rglob("*.wav"))
                result = run(number, "app.py", sample, option, name, "--dry-run", "--out", self.tmp / "out")
                self.assertEqual(result.returncode, 1)
                self.assertIn(name, result.stderr)


class Behaviour(Blocker):
    def test_12_requests_arriving_together_stay_under_the_limit(self):
        m = load("12/announce_proxy.py")

        class Slow(FakeTimbre):
            def synthesize(self, text, **kwargs):
                time.sleep(0.05)
                return super().synthesize(text)
        client = Slow()
        index = {"voices": {"hi-IN": "Shivani"}, "announcements": {}}
        server = m.Proxy(("127.0.0.1", 0), m.Cache(self.tmp, client), index, 200, 3)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_address[1]}/say.wav?lang=hi-IN&text="

        def ask(n):
            try:
                urllib.request.urlopen(base + urllib.parse.quote(f"मेहमान नंबर {n}"), timeout=20).read()
            except urllib.error.HTTPError as err:  # over the limit
                err.close()
        with contextlib.redirect_stdout(io.StringIO()), concurrent.futures.ThreadPoolExecutor(12) as pool:
            list(pool.map(ask, range(12)))
        self.assertEqual(len(client.sent), 3)
        server.recent_renders, server.max_new_per_hour, played = type(server.recent_renders)(), 1, []

        def same(n):  # one phrase on four speakers at once is one new phrase
            try:
                played.append(len(urllib.request.urlopen(base + urllib.parse.quote("दरवाज़े पर कोई है"), timeout=20).read()))
            except urllib.error.HTTPError as err:
                err.close()
        with contextlib.redirect_stdout(io.StringIO()), concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(pool.map(same, range(4)))
        self.assertEqual((len(client.sent), len(played)), (4, 4))

    def test_env_notes_after_a_value_are_dropped(self):
        env = self.tmp / ".env"
        env.write_text('T_A=https://x.in/v1   # the address\nT_B=   # nothing\nT_C="a # b"  # note\nT_D=a#b\n', encoding="utf-8")
        g, here = load("46/gnani.py"), os.getcwd()
        self.addCleanup(os.chdir, here)
        os.chdir(self.tmp)
        quiet(g.load_env)
        os.chdir(here)
        self.assertEqual([os.environ.get(k, "") for k in ("T_A", "T_B", "T_C", "T_D")], ["https://x.in/v1", "", "a # b", "a#b"])

    def test_gnani_copies_are_the_same(self):
        self.assertEqual(len({p.read_bytes() for p in ROOT.glob("0[45][0-9]-*/gnani.py")}), 1)

    def test_57_the_demo_page_works_on_another_port(self):
        seen = {}

        def proxy(args):
            seen["origins"] = args.allowed_origins
            raise InterruptedError
        with self.assertRaises(InterruptedError):
            self.start(load("57/app.py"), "--port", "8795", "--dry-run", Proxy=proxy)
        self.assertIn("http://localhost:8795", seen["origins"])

    def test_56_the_webhook_in_env_is_used(self):
        folder = self.folder_copy("56", "DISPATCH_WEBHOOK_URL=http://127.0.0.1:9/hook\n")
        script = ("import app\nreal = app.build_parser\n"
                  "def parser():\n    print('WEBHOOK', real().get_default('webhook'))\n    raise SystemExit\n"
                  "app.build_parser = parser\napp.main()\n")
        self.assertIn("WEBHOOK http://127.0.0.1:9/hook", run("56", "-c", script, cwd=folder).stdout)

    def test_23_search_takes_several_words(self):
        m = load("23/voice_note_archive.py")
        db = self.tmp / "a.db"
        contextlib.closing(m.open_db(db)).__exit__()
        for words, query in ((("payment", "friday"), "payment friday"), (("Hosur Road",), "Hosur Road")):
            seen = []
            with self.assertRaises(ValueError), contextlib.closing(m.open_db(db)) as opened:
                self.start(m, "search", *words, "--db", db, open_db=lambda path: opened,
                           fts_query=lambda text: seen.append(text) or "")  # finds no word, so the search stops
            self.assertEqual(seen, [query])

    def test_42_the_sample_searches_work_with_your_own_catalogue(self):
        m = load("42/search_by_voice.py")
        cat = m.load_catalogue(next(ROOT.glob("042-*/catalogue.json")))
        sample = self.edited("042-*/sample_searches.json", lambda d: d["searches"][0].update(expect="not-in-this-shop"))
        searches = quiet(m.load_searches, sample, cat)["searches"]
        self.assertEqual(len(searches), 10)
        self.assertTrue(all(q.get("unchecked") for q in searches if q["expect"] is None))  # this shop may sell those

    def test_40_a_question_added_later_does_not_stop_the_run(self):
        m = load("40/fill_survey_forms.py")
        survey = m.load_survey(next(ROOT.glob("040-*/survey.json")))
        answers = {q["id"]: {"value": 1, "status": "ok", "heard": "x", "at": 0.0} for q in survey["questions"]}
        (self.tmp / "interviews").mkdir()
        (self.tmp / "interviews/HH-1.json").write_text(json.dumps(
            {"id": "HH-1", "recording": "a.wav", "seconds": 1, "answers": answers, "transcript": []}), encoding="utf-8")
        survey["questions"].append({**survey["questions"][0], "id": "toilet"})
        quiet(m.write_tables, survey, self.tmp)
        with open(self.tmp / "answers.csv", newline="", encoding="utf-8-sig") as f:
            self.assertIn("toilet", next(csv.DictReader(f)))

    def test_41_ffmpeg_never_writes_over_its_own_input(self):
        path = self.tmp / "report.wav"
        with wave.open(str(path), "wb") as w:  # stereo, so it has to be converted
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(16000)
            w.writeframes(bytes(64000))
        result = run("41", "transcribe_in_pieces.py", "transcribe", "--audio", path, "--out", self.tmp / "out")
        self.assertIn("report_16k.wav", result.stderr)

    def test_a_file_over_10_mb_comes_with_a_command(self):
        g = load("53/gnani.py")
        big = self.tmp / "standup.wav"
        with open(big, "wb") as f:
            f.truncate(11 * 1024 * 1024)
        client = g.Gnani(dry_run=True)
        client.dry_run = False
        with self.assertRaises(g.GnaniError) as caught:
            client.batch_submit(files=[big], config={})
        self.assertIn(f'ffmpeg -i "{big}"', str(caught.exception))

    def test_51_a_failed_suggestion_is_shown(self):
        m = load("51/agent_assist.py")

        def refused(messages):
            raise RuntimeError("the key has no Evon access")
        call = next(iter(sorted((next(ROOT.glob("051-*")) / "samples").glob("*.wav"))))
        args = m.build_parser().parse_args([str(call), "--dry-run", "--out", str(self.tmp)])
        out = io.StringIO()
        with mock.patch.object(m, "mock_suggest", refused), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            asyncio.run(m.run(args))
        self.assertIn("no Evon access", out.getvalue())

    def test_50_hindi_letters_left_in_a_telugu_line_are_fixed(self):
        m = load("50/dub.py")
        good, mixed = "ఇది చాలా మంచి ఆలోచన", "ఇది చాలా अच्छा ఆలోచన"
        segments = [{"id": 0, "text": "यह बहुत अच्छा विचार है", "budget": 60}]

        class Evon:
            dry_run = False

            def __init__(self, *replies):
                self.replies = list(replies)

            def chat_json(self, messages, **kwargs):
                return {"lines": [{"id": 0, "text": self.replies.pop(0)}]}
        self.assertEqual(quiet(m.translate, Evon(mixed, good), segments, "te-IN", "")[0], good)
        self.assertEqual(quiet(m.translate, Evon(mixed, mixed, good), segments, "te-IN", "")[0], good)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):  # never fixed: say which line and word, and keep going
            m.translate(Evon(mixed, mixed, mixed), segments, "te-IN", "")
        self.assertIn("अच्छा", out.getvalue())

        class Drops(Evon):  # the last try fails: the line is still usable, so the dub goes on
            def chat_json(self, messages, **kwargs):
                if not self.replies:
                    raise m.gnani.GnaniError("Error: busy")
                return super().chat_json(messages)
        self.assertEqual(quiet(m.translate, Drops(mixed, mixed), segments, "te-IN", "")[0], mixed)
        english = "ఈ dashboard చాలా బాగుంది"  # English words are normal
        self.assertEqual(quiet(m.translate, Evon(english), segments, "te-IN", "")[0], english)

    def test_all_13_tags_are_allowed(self):
        load("02/make_episode.py").check_tags("<clears throat> सुनिए।")


class Speeds(unittest.TestCase):
    def test_only_supported_speeds_are_used(self):
        """Timbre 3 supports 0.8, 1.0 and 1.2 (https://docs.gnani.ai/api/TTS/limits.md)."""
        wrong = []
        for path in sorted(ROOT.glob("[0-9]*-*/**/*")):
            if path.suffix not in (".py", ".json", ".md") or {"out", ".venv", "node_modules"} & set(path.parts) \
                    or path.parts[len(ROOT.parts)].endswith("-odia-translation"):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for found in re.finditer(r'(?:"speed": |\bspeed=|--speed |SPEED = |[Ss]peed )(\d\.\d+)', text):
                if float(found[1]) not in (0.8, 1.0, 1.2):
                    wrong.append(f"{path.relative_to(ROOT)}: {found[0]}")
            wrong += [f"{path.relative_to(ROOT)}: M??_SPEED"] * bool(re.search(r"\bM(?:IN|AX)_SPEED\b", text))
        self.assertEqual(wrong, [])


class SafetyPrivacyAndPhones(Blocker):
    """Items found by an outside tester in cookbooks 7, 12, 26, 34, 40, 45, 48, 51 and 57."""

    # Each list is one conversation, and the words that must not survive in any turn
    ASKED = ((["कृपया OTP बताइए", "एक मिनट", "चार सात एक नौ"], "चार सात"),
             (["Please share the OTP", "just a second", "ok", "4719"], "4719"),
             (["OTP please", "forty seven nineteen"], "forty"),
             (["ओटीपी बताइए", "चार सात", "जी", "एक नौ"], "एक नौ"),
             (["अपना अकाउंट नंबर बताइए", "5010 0234"], "0234"),
             (["आपका मोबाइल नंबर बताइए", "98765", "43210"], "43210"))
    EMAILS = ("anita dot sharma at the rate example dot com", "राकेश डॉट वर्मा एट द रेट एग्ज़ाम्पल डॉट कॉम", "anita underscore sharma at example dot co dot in",
              "मेरा ईमेल है अनीता शर्मा एट एग्ज़ाम्पल डॉट कॉम", "anita at the rate gmail", "anita.sharma@example.com")
    PANS = ("ABCPE 1234 F", "A B C P E 1 2 3 4 F", "ए बी सी पी ई एक दो तीन चार एफ", "ABCPE1234F")
    NOT_PERSONAL = ("interest at the rate of 8 percent", "look at the example", "मैं 15 तारीख तक पूरा पेमेंट कर दूँगा।", "हम छह लोग हैं")

    # ---- 07

    def bot(self, update_text, edited=False, fail=None):
        """Send one Telegram update to the bot's own handlers. Returns (texts voiced, log)."""
        m = load("07/indic_voice_bot.py")
        from telegram import Update
        body = {"message_id": 1, "date": 1, "chat": {"id": 1, "type": "private"}, "text": update_text,
                "from": {"id": 5, "is_bot": False, "first_name": "A"},
                "entities": [{"type": "bot_command", "offset": 0, "length": len(update_text.split()[0])}]}
        if edited:
            body["edit_date"] = 2
        handlers = []

        class App:
            def builder(self):
                return self
            token = lambda self, _: self
            build = lambda self: self
            run_polling = lambda self: None
            add_handler = lambda self, handler: handlers.append(handler)
        with mock.patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": "1:a"}):
            self.start(m, Application=App())
        client = types.SimpleNamespace(username="bot", defaults=None)
        update = Update.de_json({"update_id": 1, ("edited_message" if edited else "message"): body}, None)
        update.effective_message.set_bot(client)
        self.replies, sent = [], []

        async def reply(text=None, voice=None, **_):
            self.replies.append(text or voice)

        def synthesize(text, **_):
            sent.append(text)
            if fail:
                raise m.TimbreError(fail)
            return b"ogg"
        m.last_request.clear()
        m.tts = types.SimpleNamespace(synthesize=synthesize)
        log = io.StringIO()
        handler = m.logging.StreamHandler(log)
        m.log.addHandler(handler)
        m.log.propagate = False
        self.addCleanup(m.log.removeHandler, handler)
        takes = [h for h in handlers if h.check_update(update) not in (None, False)]
        if takes:
            message = types.SimpleNamespace(reply_text=reply, reply_voice=lambda voice: reply(voice=voice))
            asyncio.run(takes[0].callback(types.SimpleNamespace(effective_user=types.SimpleNamespace(id=5), message=message),
                                          types.SimpleNamespace(args=update_text.split()[1:])))
        return sent, log.getvalue()

    def test_49_07_an_edited_message_is_not_voiced_again(self):
        try:
            import telegram  # noqa: F401
        except ImportError:
            self.skipTest("python-telegram-bot is not installed")
        self.assertEqual(len(self.bot("/say coach नमस्ते दोस्त")[0]), 1)
        self.assertEqual(self.bot("/say coach नमस्ते दोस्त", edited=True)[0], [])

    def test_9_07_the_message_is_never_logged(self):
        try:
            import telegram  # noqa: F401
        except ImportError:
            self.skipTest("python-telegram-bot is not installed")
        sent, log = self.bot("/say coach मेरा राज़ यह है", fail='Timbre API returned 400: {"text": "मेरा राज़ यह है"}')
        self.assertEqual(len(sent), 1)
        self.assertNotIn("राज़", log)
        self.assertIn("returned 400", log)  # still enough to find the cause

    # ---- 12

    def home_server(self, *flags):
        """Start 'serve' with the given options, as a user would. Returns (address, server)."""
        m = load("12/announce_proxy.py")
        cache = self.tmp / "cache"
        write_silence(cache / "clips/doorbell.wav")
        write_silence(cache / "clips/fallback.wav")
        clips = {f"hi-IN/{name}": {"language": "hi-IN", "name": name, "file": f"clips/{name}.wav", "text": name}
                 for name in ("doorbell", "fallback")}
        (cache / "index.json").write_text(json.dumps({"voices": {"hi-IN": "Shivani"}, "announcements": clips}), encoding="utf-8")
        seen, ready, done = {}, threading.Event(), threading.Event()

        class Local(m.Proxy):
            def __init__(self, address, *args, **kwargs):  # the test never opens a port to the network
                seen["host"] = address[0]
                super().__init__(("127.0.0.1", 0), *args, **kwargs)
                seen["server"] = self
                ready.set()
        thread = threading.Thread(target=lambda: (self.start(m, "serve", "--cache", cache, *flags, Proxy=Local), done.set()), daemon=True)
        thread.start()
        self.assertTrue(ready.wait(10))
        self.addCleanup(thread.join, 10)
        self.addCleanup(seen["server"].server_close)
        self.addCleanup(seen["server"].shutdown)
        return f"http://127.0.0.1:{seen['server'].server_address[1]}", seen

    def get(self, address):
        try:
            with urllib.request.urlopen(address, timeout=10) as reply:
                return reply.status, reply.read()
        except urllib.error.HTTPError as err:
            with err:
                return err.code, err.read()

    def test_1_12_the_server_is_private_by_default(self):
        base, seen = self.home_server("--offline")
        self.assertEqual(seen["host"], "127.0.0.1")
        self.assertEqual(self.get(base + "/a/hi-IN/doorbell.wav")[0], 200)

    def test_1_12_an_open_server_needs_the_password(self):
        base, _ = self.home_server("--offline", "--host", "0.0.0.0")
        self.assertEqual(self.get(base + "/a/hi-IN/doorbell.wav")[0], 401)
        self.assertEqual(self.get(base + "/say.wav?lang=hi-IN&text=a&password=wrong")[0], 401)
        self.assertNotIn(b"announcements", self.get(base + "/health")[1])
        password = (self.tmp / "cache/server_password.txt").read_text(encoding="utf-8").strip()
        self.assertEqual(self.get(f"{base}/a/hi-IN/doorbell.wav?password={password}")[0], 200)
        self.assertEqual(json.loads(self.get(f"{base}/health?password={password}")[1])["announcements"], 2)

    def test_50_12_and_57_many_can_connect_at_once(self):
        self.assertGreaterEqual(load("12/announce_proxy.py").Proxy.request_queue_size, 64)
        sizes = [c.request_queue_size for c in vars(load("57/app.py")).values()
                 if isinstance(c, type) and hasattr(c, "request_queue_size")]
        self.assertGreaterEqual(max(sizes), 64)

    def test_51_12_a_deleted_clip_plays_the_fallback(self):
        base, _ = self.home_server("--offline")
        (self.tmp / "cache/clips/doorbell.wav").unlink()
        self.assertEqual(self.get(base + "/a/hi-IN/doorbell.wav")[0], 200)
        (self.tmp / "cache/clips/fallback.wav").unlink()
        self.assertEqual(self.get(base + "/a/hi-IN/doorbell.wav")[0], 503)

    # ---- 26

    def desk(self, transcript, language, evon):
        """One visitor through 'answer'. Returns the visit as staff see it."""
        m, out = load("26/front_desk_phrasebook.py"), self.tmp / "desk"
        book = next(ROOT.glob("026-*/phrasebook.json"))
        write_silence(self.tmp / "v.wav")
        fake = types.SimpleNamespace(OpenAI=lambda **_: "evon")
        with mock.patch.dict(sys.modules, {"openai": fake}), mock.patch.object(m, "TimbreClient", lambda: self.timbre), \
                mock.patch.object(m, "transcribe", lambda *a: (transcript, language)), \
                mock.patch.object(m, "match_evon", lambda *a: evon):
            quiet(m.listen, book, self.tmp / "v.wav", out, True, False)
        return json.loads((out / "visits.json").read_text(encoding="utf-8"))[0]

    def test_5_26_an_emergency_tells_staff_to_act(self):
        for language in ("hi-IN", "te-IN"):  # te-IN isn't in the phrasebook: that must not hide the emergency
            visit = self.desk("मेरे पिताजी गिर गए", language, ("emergency", "My father fell", ""))
            self.assertTrue(visit["status"].startswith("ALERT"), visit["status"])
            self.assertIn("CALL A NURSE", visit["status"])
            self.assertNotIn("nurse", visit["reply_en"].lower())  # nothing has called one
        self.assertIn("te-IN", visit["status"])
        maybe = self.desk("...", "hi-IN", ("no_match", "He is not breathing?", "check: unsure, maybe emergency"))
        self.assertTrue(maybe["status"].startswith("ALERT"), maybe["status"])
        self.assertEqual(self.desk("रिपोर्ट कहाँ मिलेगी", "hi-IN", ("reports", "Where are reports?", ""))["status"], "ok")
        page = next(ROOT.glob("026-*/desk_template.html")).read_text(encoding="utf-8")
        self.assertIn('v.status.startsWith("ALERT")', page)

    # ---- 34

    def heard(self, turns, names=()):
        m = load("34/archive_calls.py")
        names = {m.fold(n) for n in names}
        ask = getattr(m, "last_ask", lambda earlier: earlier[-1] if earlier else "")
        return [m.process_turn(t, names, ask(turns[:i]))["text"] for i, t in enumerate(turns)]

    def test_7_34_emails_pans_and_answers_are_masked(self):
        for turns, secret in self.ASKED:
            self.assertNotIn(secret, " ".join(self.heard(turns)[1:]), turns)
        for said in self.EMAILS:
            self.assertRegex(self.heard([said])[0], r"^(मेरा ईमेल है )?\[EMAIL\]$", said)
        for said in self.PANS:
            self.assertEqual(self.heard([said]), ["[PAN]"])
        for said in (*self.NOT_PERSONAL[:3], "BLOCK 1234 A"):
            self.assertNotIn("[", self.heard([said])[0])
        self.assertNotIn("[", self.heard(["OTP बताइए", "एक मिनट", "मैंने 2999 रुपये दिए थे"])[2])

    def test_8_34_names_with_something_attached_are_masked(self):
        for said, shown in (("Rohan's account", "[NAME]'s account"), ("Rohan’s", "[NAME]’s"), ("Mr.Kulkarni", "Mr.[NAME]"),
                            ("Kulkarni-ji", "[NAME]-ji"), ("सुनीताजी", "[NAME]जी"), ("Rohan/Kulkarni", "[NAME]/[NAME]"),
                            ("D'Souza's", "[NAME]'s"), ("Balaji", "[NAME]"), ("Rohan,", "[NAME],"), ("Rohanpur", "Rohanpur")):
            self.assertEqual(self.heard([said], ("Rohan", "Kulkarni", "सुनीता", "Balaji", "D'Souza")), [shown])

    def test_13_34_decimal_amounts(self):
        m = load("34/archive_calls.py")
        for said, amounts in (("2.5 lakh rupees", [250000]), ("3.5 लाख", [350000]), ("1.25 crore", [12500000]), ("Rs.500", [500]),
                              ("Rs.50,000", [50000]), ("2.5lakh", [250000]), ("two point five lakh", [250000]), ("₹1,250.75", [1250]),
                              ("दो दशमलव पाँच लाख", [250000]), ("ढाई लाख", [250000]), ("Rs. 500", [500]), ("पच्चीस हज़ार रुपये", [25000]),
                              ("8.5 percent", []), ("10.30 बजे", []), ("2-3 lakh", []), ("कुछ हज़ार रुपये", [])):
            self.assertEqual(m.process_turn(said, set())["amounts"], amounts, said)

    def bank(self, broken, sent):
        """A pretend Prisma. Uploads are written to 'sent'; files whose name is in 'broken' fail."""
        def prisma(method, url, key, **kwargs):
            if method == "post" and not url.endswith("/start"):
                sent.append(kwargs["files"][1][1][0])
                return {"job_id": sent[-1]}
            if url.endswith("/files"):
                if any(name in url for name in broken):
                    return {"data": [{"status": "FAILED", "error_message": "damaged"}]}
                return {"data": [{"status": "COMPLETED", "transcript_url": "link"}]}
            return ({"duration_seconds": 1, "segments": [{"start_time": 0, "end_time": 1, "speaker_id": 1, "text": "नमस्ते"}]}
                    if url == "link" else {"status": "COMPLETED"})
        return prisma

    def test_41_34_one_failed_call_keeps_the_others(self):
        m, sent, broken = load("34/archive_calls.py"), [], {"call_02_customer"}
        args = ("archive", "--out", self.tmp / "out", "--poll", "0")
        with mock.patch.dict(os.environ):
            del os.environ["TIMBRE_DRY_RUN"]
            with self.assertRaises(ValueError):
                self.start(m, *args, prisma=self.bank(broken, sent))
            lines = (self.tmp / "out/archive.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertEqual({json.loads(line)["call_id"] for line in lines}, {"call_01", "call_03"})
            self.assertIn("call_02", self.printed)
            sent.clear()
            broken.clear()
            self.start(m, *args, prisma=self.bank(broken, sent))
            self.assertEqual(sent, ["call_02_customer.wav"], "work already paid for was sent again")
            with open(self.tmp / "out/calls.csv", newline="", encoding="utf-8-sig") as f:
                self.assertEqual([r["call_id"] for r in csv.DictReader(f)], ["call_01", "call_02", "call_03"])
            sent.clear()
            self.start(m, *args, "--again", prisma=self.bank(broken, sent))
            self.assertEqual(len(sent), 5)
        with self.assertRaises(ValueError):  # a free test never writes over a real archive
            self.start(m, *args, prisma=self.bank(broken, sent))

    def test_48_34_and_40_a_free_test_does_not_invent_lengths(self):
        folder = self.tmp / "mp3"
        folder.mkdir()
        for name in ("a", "b"):
            (folder / f"{name}.mp3").write_bytes(b"ID3" + name.encode() * 500)
        calls = self.edited("034-*/calls.json", lambda d: d.update(calls=[
            {"id": n, "audio": f"{n}.mp3", "language_code": "hi-IN"} for n in ("a", "b")]))
        for number, command in (("34", ("archive_calls.py", "archive", "--calls", calls)), ("40", ("fill_survey_forms.py", "fill"))):
            shown = run(number, next(ROOT.glob(f"{int(number):03}-*/dry_run.py")), next(ROOT.glob(f"{int(number):03}-*/{command[0]}")), *command[1:],
                        "--audio", folder, "--out", self.tmp / number, "--poll", "0", cwd=self.tmp).stdout
            self.assertIn("Prisma audio: 0.0 s", shown)
            self.assertIn("The length of 2", shown)

    # ---- 40

    def answer(self, qid, said):
        m = load("40/fill_survey_forms.py")
        survey = m.load_survey(next(ROOT.glob("040-*/survey.json")))
        return m.parse_answer(next(q for q in survey["questions"] if q["id"] == qid), said, survey)

    def test_14_40_a_borewell_is_not_a_tap(self):
        for said in ("नलकूप से", "नल-कूप से", "tube well", "borewell", "ट्यूबवेल है"):
            self.assertEqual(self.answer("water_source", said), ("borewell", "ok"), said)
        for said, value in (("नल से आता है", "tap"), ("कुएँ से", "well"), ("टैंकरों से", "tanker"), ("हैंडपंप से, और कुछ नहीं", "handpump")):
            self.assertEqual(self.answer("water_source", said), (value, "ok"), said)
        value, status = self.answer("water_source", "नलजल योजना")
        self.assertTrue(value is None and status.startswith("check"), status)
        self.assertFalse(load("40/fill_survey_forms.py").asks({"listen_for": ["ration"]}, "registration number"))

    def test_14_40_decimal_amounts(self):
        for said, value in (("7.5 हज़ार", 7500), ("1.5 लाख", 150000), ("सात पॉइंट पाँच हज़ार", 7500), ("Rs.7500", 7500), ("साढ़े सात हज़ार", 7500)):
            self.assertEqual(self.answer("monthly_income", said), (value, "ok"), said)
        for said in ("कुछ हज़ार", "7-8 हज़ार"):
            self.assertTrue(self.answer("monthly_income", said)[1].startswith("check"), said)
        self.assertTrue(self.answer("members", "2.5")[1].startswith("check"))

    # ---- 45

    def anonymise(self, turns):
        m = load("45/anonymise_calls.py")
        settings = m.load_settings(next(ROOT.glob("045-*/calls.json")), next(ROOT.glob("045-*/sample_calls")))
        book = m.Redactor(settings, {**settings["calls"][0], "known_names": []})
        for turn in turns:
            for name, gender in m.names_said(turn):
                book.add_name(name, gender)
        ask = getattr(m, "last_ask", lambda earlier: "")
        self.book = book
        return [book.redact(t, i, ask(turns[:i]) or (turns[i - 1] if i else ""))[0] for i, t in enumerate(turns)]

    def test_6_45_long_names_emails_and_pans_are_replaced(self):
        for said, name in (("मेरा नाम राजेश कुमार शर्मा है", "शर्मा"), ("मैं राजेश कुमार शर्मा बोल रहा हूँ", "राजेश"),
                           ("मैं सिटी बैंक से प्रिया बोल रही हूँ", "प्रिया"), ("my name is Rohan Kumar Verma", "Verma"),
                           ("मेरा नाम राजेश है", "राजेश")):
            self.assertNotIn(name, self.anonymise([said])[0], said)
        for said in ("मैं सच बोल रहा हूँ", "मैं दिल्ली से बोल रहा हूँ", "मेरा नाम लिस्ट में नहीं है", *self.NOT_PERSONAL):
            self.assertEqual(self.anonymise([said])[0], said)
        for said in self.EMAILS:
            self.assertRegex(self.anonymise([said])[0], r"^(मेरा ईमेल है )?\[user1@example.com\]$", said)
        for said in self.PANS:
            self.assertRegex(self.anonymise([said])[0], r"^\[[A-Z]{5}\d{4}[A-Z]\]$", said)
            self.assertTrue(self.book.leaks(said), said)
        for turns, secret in self.ASKED:
            self.assertNotIn(secret, " ".join(self.anonymise(turns)[1:]), turns)

    # ---- 48 and 51

    def test_7_48_and_51_emails_pans_and_answers_are_masked(self):
        for script in ("48/pii.py", "51/pii.py"):
            m = load(script)

            def said_in(turns):
                if not hasattr(m, "last_ask"):
                    return [m.redact(t)[0] for t in turns]
                return [m.redact(t, None, m.last_ask(turns[:i]))[0] for i, t in enumerate(turns)]
            for turns, secret in self.ASKED:
                self.assertNotIn(secret, " ".join(said_in(turns)[1:]), turns)
            for said in self.EMAILS:
                self.assertRegex(m.redact(said)[0], r"^(मेरा ईमेल है )?\[EMAIL\]$", said)
            for said in self.PANS:
                self.assertEqual(m.redact(said)[0], "[PAN]")
            for said in self.NOT_PERSONAL:
                self.assertEqual(m.redact(said)[0], said)
            for turns in (["OTP किसी को मत बताइए", "मैंने 2999 रुपये दिए थे"], ["OTP भेजा है। कितनी किस्तें चाहिए?", "12"],
                          ["अपना अकाउंट नंबर बताइए", "खाता 2019 में खोला था"], ["OTP बताइए", "मुझे 5000 भेजने हैं"]):
                self.assertEqual(said_in(turns), turns)
            self.assertEqual(m.redact("आराम से, राम", ["राम"])[0], "आराम से, [NAME]")

    CALL = "Agent: कृपया OTP बताइए\nCustomer: एक मिनट\nCustomer: 4719\nCustomer: मेरा रिफंड कब आएगा, पैसे वापस चाहिए\n"

    def test_7_48_the_ai_never_sees_a_bare_otp(self):
        m, prompts = load("48/qa_scorecards.py"), []
        turns = [line.split(": ", 1) for line in self.CALL.splitlines()]
        call = {"original_path": "c.wav", "speaker_labels": ["Agent", "Customer"], "segments": [
            {"speaker_id": 1 + (who == "Customer"), "start_time": i, "end_time": i + 1, "text": text} for i, (who, text) in enumerate(turns)]}
        write_silence(self.tmp / "c.wav")
        original = m.score_call

        def score(llm, rubric, transcript, *args):
            prompts.append(transcript)
            return original(llm, rubric, transcript, *args)
        with mock.patch.object(m.gnani.Gnani, "batch_results", lambda *a, **k: ([call], [])):
            self.start(m, self.tmp / "c.wav", "--dry-run", "--out", self.tmp / "out", score_call=score)
        self.assertIn("[OTP]", prompts[0])
        self.assertNotIn("4719", prompts[0])

    def test_7_51_the_ai_and_the_log_never_get_a_bare_otp(self):
        m, prompts = load("51/agent_assist.py"), []

        def suggest(messages):
            prompts.append(messages[-1]["content"])
            return '{"relevant": false}'
        sample = next(iter(sorted((next(ROOT.glob("051-*")) / "samples").glob("*.wav"))))
        args = m.build_parser().parse_args([str(sample), "--dry-run", "--out", str(self.tmp)])

        class Realtime:  # both sides of the call, in order
            def __init__(self, *a, label="", **k):
                self.label = label

            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                pass

            async def stream_pcm(self, *a, **k):
                pass

            async def events(self):
                for i, line in enumerate(SafetyPrivacyAndPhones.CALL.splitlines()):
                    who, text = line.split(": ", 1)
                    if who.lower() == self.label:
                        yield {"type": "transcript", "label": self.label, "text": text, "at_s": i}
        with mock.patch.object(m, "mock_suggest", suggest), mock.patch.object(m.gnani, "PrismaRealtime", Realtime):
            quiet(asyncio.run, m.run(args))
        saved = next(self.tmp.rglob("*_assist.jsonl")).read_text(encoding="utf-8")
        self.assertTrue(prompts, "no suggestion was asked for, so nothing was tested")
        self.assertNotIn("4719", saved + " ".join(prompts))
        self.assertIn("[OTP]", saved)
        self.assertIn("[OTP]", prompts[-1])

    def test_60_51_the_readme_says_which_audio_is_saved(self):
        text = next(ROOT.glob("051-*/README.md")).read_text(encoding="utf-8")
        self.assertNotIn("No audio is saved", text)
        self.assertIn("whisper_*.wav", text)

    # ---- 57

    def widget(self, *flags):
        """The widget's server on a free port. Returns ask(headers) -> status."""
        m = load("57/app.py")
        args = m.build_parser().parse_args(["--dry-run", "--rate-limit", "3", "--out", str(self.tmp), *flags])
        args.allowed_origins = ["https://good.example"]
        server = m.ThreadingHTTPServer(("127.0.0.1", 0), m.make_handler(m.Proxy(args)))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()

        def ask(**headers):
            request = urllib.request.Request(f"http://127.0.0.1:{server.server_address[1]}/api/tts", method="POST",
                                             data=json.dumps({"text": "hello", "lang": "en-IN"}).encode(),
                                             headers={k.replace("_", "-"): v for k, v in headers.items()})
            with contextlib.redirect_stdout(io.StringIO()):
                return self.get(request)[0]
        return ask

    def test_11_57_only_listed_websites_are_answered(self):
        ask = self.widget()
        self.assertEqual([ask(Origin="https://good.example"), ask(Origin="https://bad.example"), ask()], [200, 403, 403])
        self.assertNotIn("only accepts requests from websites you allow", next(ROOT.glob("057-*/README.md")).read_text(encoding="utf-8"))

    def test_56_57_visitors_behind_a_web_server_are_counted_apart(self):
        good = {"Origin": "https://good.example"}
        ask = self.widget("--behind-proxy")
        self.assertEqual([ask(**good, X_Forwarded_For=f"203.0.113.{n}") for n in range(5)], [200] * 5)
        # the first address is whatever the visitor typed; the last is what the web server saw
        self.assertEqual([ask(**good, X_Forwarded_For=f"10.0.0.{n}, 203.0.113.99") for n in range(4)], [200, 200, 200, 429])

    def test_56_57_a_made_up_address_is_ignored_by_default(self):
        ask = self.widget()
        self.assertEqual([ask(Origin="https://good.example", X_Forwarded_For=f"10.0.0.{n}") for n in range(4)], [200, 200, 200, 429])


class RightAnswers(Blocker):
    def test_19_44_please_fix_it_is_not_a_yes(self):
        m = load("44/fill_form.py")
        for said in ("इसे ठीक कर दीजिए।", "सही कर दीजिए", "ठीक करो", "please correct it"):
            self.assertIsNot(m.parse_yes_no(said), True, said)
        for said in ("ठीक है", "हाँ, सही है।", "जी हाँ"):
            self.assertIs(m.parse_yes_no(said), True, said)

    def test_14_40_a_free_test_does_not_use_up_a_recording(self):
        folder, out = self.tmp / "rec", self.tmp / "out"
        write_silence(folder / "HH-1.wav")
        script = ("fill_survey_forms.py", "fill", "--audio", folder, "--out", out, "--poll", "0")
        run("40", "dry_run.py", *script)
        saved = json.loads((out / "synced.json").read_text(encoding="utf-8"))
        real = __import__("hashlib").sha1((folder / "HH-1.wav").read_bytes()).hexdigest()
        self.assertNotIn(real, saved.values())  # a real run looks for exactly this
        (out / "synced.json").write_text(json.dumps({"HH-1": real}), encoding="utf-8")
        again = run("40", "dry_run.py", *script)
        self.assertIn("holds real results", again.stdout + again.stderr)

    """Cookbooks 16, 18, 19, 21, 22, 27, 37, 42, 43, 44 and 62."""

    def json(self, pattern):
        return json.loads(next(ROOT.glob(pattern)).read_text(encoding="utf-8"))

    # ---- 18: station announcements
    def announce(self, change=None, station=None):
        """Run the sample feed with a changed Hindi platform-change line. Returns that train's notes."""
        def edit(data):
            for english in data["hi-IN"]:
                if "will now leave" in english and change:
                    data["hi-IN"][english] = change
        args = ["--translations", self.edited("018-*/sample_translations.json", edit), "--out", self.tmp / "out"]
        if station:
            args += ["--station", self.edited("018-*/station.json", station)]
        self.timbre.synthesize = self.right_rate(24000)
        self.start(load("18/make_announcements.py"), *args)
        return self.printed

    def right_rate(self, rate):
        def synthesize(text, output_file=None, **kwargs):
            self.timbre.sent.append(text)
            path = Path(output_file or self.tmp / "clip.wav")
            write_silence(path, rate)
            return path.read_bytes()
        return synthesize

    def test_4_18_swapped_platforms_are_held(self):
        start = "गाड़ी संख्या 1 6 5 2 6, आइलैंड एक्सप्रेस, "
        for line in ("अब प्लेटफॉर्म नंबर 3 से रवाना होगी, प्लेटफॉर्म नंबर 7 से नहीं।", "अब प्लेटफॉर्म 7 के बजाय 3 से रवाना होगी।",
                     "प्लेटफ़ॉर्म 7 की जगह प्लेटफ़ॉर्म 3 से रवाना होगी।", "प्लेटफॉर्म 3 और 7।"):
            with self.subTest(line):
                self.assertIn("hi-IN skipped", self.announce(start + line))

    def test_4_18_control_right_lines_still_play(self):
        self.assertNotIn("skipped", self.announce())
        start = "गाड़ी संख्या 1 6 5 2 6, आइलैंड एक्सप्रेस, "
        for line in ("अब प्लेटफॉर्म 3 के बजाय 7 से रवाना होगी।", "प्लेटफ़ॉर्म 3 से नहीं, प्लेटफ़ॉर्म 7 से रवाना होगी।"):
            with self.subTest(line):
                self.assertNotIn("skipped", self.announce(start + line))

    def test_4_18_an_older_station_file_holds_only_platform_changes(self):
        printed = self.announce(station=lambda s: s.pop("number_words", None))
        self.assertEqual(printed.count("hi-IN skipped"), 1)

    def test_4_18_delay_and_time_cannot_swap(self):
        def edit(data):
            for english, text in data["hi-IN"].items():
                if "running late" in english:
                    data["hi-IN"][english] = text.replace("40", "X").replace("15:25", "40").replace("X", "15:25")
        self.timbre.synthesize = self.right_rate(24000)
        self.start(load("18/make_announcements.py"), "--out", self.tmp / "out",
                   "--translations", self.edited("018-*/sample_translations.json", edit))
        self.assertIn("hi-IN skipped", self.printed)

    def test_47_18_19_21_22_misspelled_voice_costs_nothing(self):
        def station(data):
            data["voices"]["kn-IN"] = "Laxmi"
        with self.assertRaises(ValueError):
            self.announce(station=station)
        self.assertEqual(self.timbre.sent, [])
        for script, setup in (("19/make_sample_meeting.py", "team.json"), ("21/make_sample_meeting.py", "team.json"),
                              ("22/make_sample_vlog.py", "video.json")):
            def last(data):
                if "voices" in data:
                    data["voices"][list(data["voices"])[-1]] = "Shivanee"
                else:
                    data["members"][-1]["voice"] = "Shivanee"
            with self.subTest(script):
                changed = self.edited(f"{int(script[:2]):03}-*/{setup}", last)
                option = "--video" if script.startswith("22") else "--team"
                self.timbre.sent.clear()
                with self.assertRaises(ValueError):
                    self.start(load(script), option, changed, "--out", self.tmp / "a.wav")
                self.assertEqual(self.timbre.sent, [])

    def test_4_18_unknown_language_is_refused_first(self):
        def station(data):
            data["order"].append("kn-XX")
            data["voices"]["kn-XX"], data["intro"]["kn-XX"] = "Lakshmi", "x"
        with self.assertRaises(ValueError):
            self.announce(station=station)
        self.assertEqual(self.timbre.sent, [])

    # ---- 62: credit memo
    def rupees(self, note):
        m, field = load("62/make_credit_memo.py"), {"id": "x", "label": "x", "type": "money", "cues": []}
        return m.read_money(field, [field], note, (0, len(note)), m.number_runs(note)).get("value")

    def test_12_62_loose_number_is_not_added(self):
        for note in ("60 lakh 3", "4 crore 20", "4 crore 2025 mein", "1 crore 200 lakh"):
            self.assertIsNone(self.rupees(note), note)
        for note in ("60 lakh 3 saal ke liye", "60 लाख 3 साल के लिए", "60 lakh 12% par", "60 lakh 36 EMI", "60 lakh, 3 saal"):
            self.assertEqual(self.rupees(note), 6_000_000, note)

    def test_12_62_control_normal_amounts(self):
        for note, value in (("1 crore 10 lakh", 11_000_000), ("60 lakh 50 hazaar", 6_050_000), ("4 crore 20 lakh", 42_000_000),
                            ("42 hazaar 500", 42_500), ("1.5 crore", 15_000_000)):
            self.assertEqual(self.rupees(note), value, note)

    # ---- 37: cricket
    def cricket(self, line, out=False, must=("four",)):
        m = load("37/commentate_match.py")
        match = m.load_match(next(ROOT.glob("037-*/match.json")))
        return m.check_line(line, {"batter": "समीर ख़ान", "batter_out": out, "must_say": list(must)}, match, [])

    def test_15_37_number_spellings_and_false_results(self):
        for tail in ("पांच रन और", "पन्द्रह", "छः", "एक रन चाहिए", "५", "मैच जीत लिया", "और छक्का", "विरोधी की हार"):
            self.assertTrue(self.cricket(f"<excited> समीर ख़ान का चौका, {tail}!"), tail)

    def test_15_37_control_good_lines_pass(self):
        for line in ("<excited> समीर ख़ान का एक शानदार शॉट, चौका!", "<excited> एक और चौका, समीर ख़ान ने कमाल कर दिया!"):
            self.assertFalse(self.cricket(line), line)
        self.assertFalse(self.cricket("<excited> समीर ख़ान का चौका, मैच जीत लिया!", must=("win", "four")))

    def test_16_37_own_match_does_not_speak_the_sample(self):
        def match(data):
            data.update(batting_team="पुणे पैंथर्स", bowling_team="नागपुर नाइट्स",
                        players={"A One": "अमित राणे", "B Two": "भरत शिंदे"})
        own = self.edited("037-*/match.json", match)
        balls = self.tmp / "my_balls.json"
        balls.write_text(json.dumps([{"id": "19.4", "bowler": "A One", "batter": "B Two", "runs": 0,
                                      "out": {"how": "bowled"}}]), encoding="utf-8")
        m = load("37/commentate_match.py")
        self.start(m, "--match", own, "--balls", balls, "--no-llm", "--out", self.tmp / "out")
        self.assertIn("भरत शिंदे", " ".join(self.timbre.sent))
        self.assertNotIn("विकास जोशी", " ".join(self.timbre.sent))
        self.timbre.sent.clear()  # the sample match still replays the saved lines
        self.start(m, "--no-llm", "--out", self.tmp / "sample")
        self.assertIn("विकास जोशी", " ".join(self.timbre.sent))
        self.assertIn(" saved ", self.printed)

    # ---- 43: restaurant
    def cart(self):
        m = load("43/take_orders.py")
        shop = m.load_restaurant(next(ROOT.glob("043-*/restaurant.json")))
        cart = m.Cart(shop, "+91 90000 00001")
        cart.turn = 1
        return m, shop, cart

    def dish(self, cart):
        item = next(i for i, d in cart.menu.items() if not d.get("sold_out") and cart.add_item(i, 1)["ok"])
        return item, cart.menu[item]["spoken"]

    def test_17_43_a_removed_dish_is_not_put_back(self):
        m, _, cart = self.cart()
        item, spoken = self.dish(cart)
        made = [{"name": "remove_item", "arguments": {"item_id": item}, "result": cart.remove_item(item)}]
        self.assertNotEqual(m.nudge(cart, f"{spoken} हटा दीजिए", made)[1], "add_item")
        self.assertNotEqual(m.nudge(cart, f"{spoken} कैंसल कर दो", [])[1], "add_item")
        self.assertEqual(m.stray_items(cart, f"{spoken} हटा दिया है।", made), [])
        self.assertEqual(m.nudge(cart, f"एक {spoken} दीजिए", [])[1], "add_item")  # control: a wanted dish is still nudged

    def test_18_43_nothing_changes_after_the_order_is_placed(self):
        m, _, cart = self.cart()
        item, _ = self.dish(cart)
        cart.placed = {"order": 211}
        before = dict(cart.lines)
        for result in (cart.add_item(item, 1), cart.remove_item(item), cart.suggest_addons(), cart.review_order(),
                       cart.set_order_type("pickup", "x")):
            self.assertFalse(result.get("ok"))
            self.assertIn("already_placed", str(result.get("problem")))
        self.assertEqual(cart.lines, before)

    def test_10_43_the_phone_number_is_not_in_the_prompt(self):
        m, shop, _ = self.cart()
        self.assertNotIn("phone number is", m.SYSTEM)
        self.assertIn(shop["restaurant"], m.system_prompt(shop))

    # ---- 44: pension form
    def test_19_44_dont_know_is_not_a_no(self):
        m = load("44/fill_form.py")
        for text in ("पता नहीं", "मुझे मालूम नहीं है", "याद नहीं", "I don't know", "शायद", "हाँ, नहीं नहीं", "कह नहीं सकती"):
            self.assertIsNone(m.parse_yes_no(text), text)

    def test_19_44_control_plain_answers(self):
        m = load("44/fill_form.py")
        for text in ("नहीं", "जी नहीं", "नहीं, सही नहीं है", "नहीं, कोई पेंशन नहीं मिलती", "नहीं, बहत्तर साल", "no"):
            self.assertIs(m.parse_yes_no(text), False, text)
        for text in ("हाँ", "जी हाँ", "सही है", "ठीक है", "yes"):
            self.assertIs(m.parse_yes_no(text), True, text)

    # ---- 27: reading
    def test_20_27_near_words_are_misread_and_shown(self):
        m = load("27/reading_fluency.py")

        def read(one, other):
            ops = m.align(m.words(one), m.words(other))
            return m.score(one.split(), other.split(), ops, 10.0, 60)
        for one, other in (("बजाकर", "बताकर"), ("हँसने", "हँसते"), ("house", "horse"), ("there", "three")):
            result = read(f"{one} x", f"{other} x")
            self.assertEqual(result["correct"], 1, other)
            self.assertTrue(result["substitutions"][0]["check"], other)

    def test_20_27_control_spelling_variants_are_correct(self):
        m = load("27/reading_fluency.py")
        for one, other in (("पकौड़े", "पकोड़े"), ("आँगन", "आंगन"), ("ज़रूरत", "जरुरत"), ("colour", "color")):
            ops = m.align(m.words(one), m.words(other))
            self.assertEqual(m.score([one], [other], ops, 10.0, 60)["correct"], 1, one)

    # ---- 21: names on speakers
    def names(self, *turns):
        m = load("21/hybrid_transcript.py")
        members = m.load_team(next(ROOT.glob("021-*/team.json")))["members"] if hasattr(m, "load_team") \
            else self.json("021-*/team.json")["members"]
        turns = [{"speaker_id": s, "text": t, "start": i * 5.0, "end": i * 5.0 + 4} for i, (s, t) in enumerate(turns)]
        return m.name_speakers(turns, members)[0]

    def test_21_21_talking_about_kavya_does_not_make_you_kavya(self):
        for line in ("Kavya, मैं numbers share करता हूँ।", "मैं Kavya को भेज दूँगा।", "मैं Kavya से बात करूँगा।"):
            self.assertNotEqual(self.names((1, line), (2, "ठीक है।")).get(1), "Kavya", line)

    def test_21_21_a_tie_stays_unnamed(self):
        names = self.names((1, "Hi, मैं Kavya, Pune से।"), (2, "Hello, मैं Kavya, Pune से।"))
        self.assertNotIn("Kavya", names.values())

    def test_21_21_control_introductions_still_count(self):
        names = self.names((1, "Good afternoon. मैं Priya, Bengaluru office से।"), (2, "Hi, मैं Imran, Hyderabad से join कर रहा हूँ।"),
                           (3, "Kavya here from Pune."))
        self.assertEqual(names, {1: "Priya", 2: "Imran", 3: "Kavya"})

    def test_22_alias_advice_is_gone(self):
        for number in ("19", "21"):
            readme = next(ROOT.glob(f"{int(number):03}-*/README.md")).read_text(encoding="utf-8")
            self.assertNotRegex(readme, r"spellings of your product names as `aliases`", number)

    # ---- 22: subtitles
    def test_23_22_fixes_that_changed_something_are_listed(self):
        transcript = {"duration_seconds": 4, "segments": [
            {"start_time": 0.0, "end_time": 3.0, "speaker_id": 0, "text": "मेरी car keys यहाँ हैं।"}]}
        path = self.tmp / "p.json"
        path.write_text(json.dumps(transcript), encoding="utf-8")
        self.start(load("22/make_subtitles.py"), "--prisma-json", path, "--no-hinglish", "--out", self.tmp / "out")
        self.assertIn("keys -> कीस (1x)", self.printed)
        self.assertIn("keys -> कीस (1x)", (self.tmp / "out" / "report.md").read_text(encoding="utf-8"))

    # ---- 16: brand names
    def test_24_16_similar_terms_get_their_own_clip(self):
        folder = self.tmp / "lexicon"
        folder.mkdir()
        data = self.json("016-*/lexicon/hi-IN.json")
        data["entries"] = [{"term": t, "say": s, "status": "pending", "note": ""}
                           for t, s in (("Flexipay", "फ्लेक्सीपे"), ("Flexipay+", "फ्लेक्सीपे प्लस"))]
        (folder / "hi-IN.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.start(load("16/brand_lexicon.py"), "--lexicon", folder, "audition", "--languages", "hi-IN", "--no-suggest",
                   "--out", self.tmp / "out")
        items = json.loads((self.tmp / "out/hi-IN/audition.json").read_text(encoding="utf-8"))["items"]
        self.assertEqual(len({i["written"] for i in items} | {i["lexicon"] for i in items}), 4)
        self.assertEqual(items[0]["written"], "flexipay_written.wav")  # control: the first name is as before

    def test_24_16_a_repeated_key_or_bad_voice_is_refused_first(self):
        def twice(data):
            data["lines"][1]["key"] = data["lines"][0]["key"]

        def voice(data):
            data["lines"][-1]["voice"] = "Shivanee"
        for change in (twice, voice):
            with self.assertRaises(ValueError):
                self.start(load("16/brand_lexicon.py"), "render", "--script", self.edited("016-*/script.json", change),
                           "--out", self.tmp / "out")
            self.assertEqual(self.timbre.sent, [])

    # ---- 42: product search
    def shop(self, change=None):
        m = load("42/search_by_voice.py")
        cat = m.load_catalogue(self.edited("042-*/catalogue.json", change or (lambda data: None)))
        return m, cat, m.product_keys(cat), {p["id"]: p for p in cat["products"]}

    def test_30_42_a_generic_word_offers_what_the_shop_has(self):
        m, cat, keys, _ = self.shop()
        for text, first in (("आटा", "atta-gharonda"), ("चाय चाहिए", "tea-pahadipatti"), ("toothpaste", "toothpaste-freshora"),
                            ("tooth paste", "toothpaste-freshora"), ("rice", "rice-kesarbagh"), ("साबुन", "dishbar-chamko")):
            self.assertIn(first, m.find(text, cat, keys)["products"], text)
        self.assertEqual(m.find("मसाला", cat, keys)["result"], "ask which")
        for text in ("Colgate", "Colgate toothpaste", "मोबाइल का चार्जर"):  # control: not something else instead
            self.assertEqual(m.find(text, cat, keys)["result"], "not found", text)

    def test_31_42_two_sizes_are_told_apart(self):
        def change(data):
            data["products"].append({**data["products"][0], "id": "big", "size_hi": "दस किलो", "price": 470})
        m, cat, keys, products = self.shop(change)
        small = cat["products"][0]["id"]
        name = cat["products"][0]["name_hi"]
        for text, want in ((f"{name} दस किलो", "big"), (f"{name} 10kg", "big"), (f"{name} पाँच किलो", small)):
            self.assertEqual(m.find(text, cat, keys)["products"], [want], text)
        asked = m.reply_text(m.find(name, cat, keys), products)
        self.assertIn("दस किलो", asked)
        self.assertIn("पाँच किलो", asked)

    def test_30_42_control_sample_searches(self):
        m, cat, keys, _ = self.shop()
        for q in self.json("042-*/sample_searches.json")["searches"]:
            self.assertTrue(m.is_right(m.find(q["text"], cat, keys), q["expect"]), q["id"])


class KeptWork(Blocker):
    """Cookbooks 2, 11, 24, 28, 32, 46, 52, 53, 56 and 59: items from the outside tester's list."""

    def write(self, name, value) -> Path:
        path = self.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False), encoding="utf-8")
        return path

    def gnani(self, m, reply, *args, stt=None):
        """Run one of cookbooks 46 to 57 in preview mode, with Evon answering reply (a dict, or a list of them)."""
        replies, real = iter(reply if isinstance(reply, list) else [reply]), m.gnani.LLM
        fake = lambda **k: real(**{**k, "mock": lambda messages: json.dumps(next(replies), ensure_ascii=False)})
        with mock.patch.object(m.gnani, "LLM", fake):
            return self.start(m, *args, "--dry-run", "--out", self.tmp / "out")

    # 02
    def test_28_02_old_stems_are_removed_and_yours_stay(self):
        m, out = load("02/make_episode.py"), self.tmp / "ep"
        stems = out / "stems"
        self.start(m, "--out", out)
        self.assertEqual(len(list(stems.glob("*.wav"))), 9)
        for mine in ("010_MUSIC.wav", "door slam.wav", "notes.txt"):
            (stems / mine).write_bytes(b"x")
        short = self.write("short.txt", "TITLE: t\nSCENE: x\nPRIYA: नमस्ते।\nARJUN: चलो।\n")
        self.start(m, "--script", short, "--out", out)
        self.assertEqual(sorted(p.name for p in stems.iterdir()),
                         ["001_PRIYA.wav", "002_ARJUN.wav", "010_MUSIC.wav", "door slam.wav", "notes.txt"])

    # 32
    def test_27_32_old_section_playlists_are_removed_and_yours_stay(self):
        m, out = load("32/make_talking_book.py"), self.tmp / "book"

        def book(*titles):
            blocks = [{"id": f"b{n}", "kind": "heading", "level": 2, "text": t} for n, t in enumerate(titles)]
            self.start(m, "render", "--spoken", self.write("book/spoken.json", {"title": "T", "language": "hi-IN", "blocks": blocks}))
            return sorted(p.name for p in (out / "sections").iterdir())
        self.assertEqual(book("8.1 बल", "8.2 दाब", "याद रखें"), ["01_8-1.m3u8", "02_8-2.m3u8", "03.m3u8"])
        self.write("book/sections/my_favourites.m3u8", "#EXTM3U\n#PLAYLIST:mine\n../audio/001_heading.wav\n")
        self.write("book/sections/04_revision.m3u8", "#EXTM3U\nsong.mp3\n")
        self.assertEqual(book("9.1 भार"), ["01_9-1.m3u8", "04_revision.m3u8", "my_favourites.m3u8"])

    # 24
    def test_29_24_questions_follow_the_voice_and_language(self):
        m = load("24/voice_form_filler.py")
        form = {"prompt_voice": "Shivani", "language": "hi-IN",
                "fields": [{"id": "a", "prompt": "नाम?"}, {"id": "b", "prompt": "गाँव?"}]}
        ask = lambda: (self.timbre.sent.clear(), m.render_prompts(form, self.tmp, self.timbre))[1]
        self.assertGreater(ask(), 0)
        self.assertEqual(ask(), 0)
        for field, value in (("prompt_voice", "Avinash"), ("language", "mr-IN")):
            form[field] = value
            ask()
            self.assertEqual(self.timbre.sent, ["नाम?", "गाँव?"], field)
            self.assertEqual(ask(), 0)

    def test_29_24_questions_paid_for_are_kept_after_an_error(self):
        m = load("24/voice_form_filler.py")
        form = {"prompt_voice": "Shivani", "language": "hi-IN",
                "fields": [{"id": "a", "prompt": "नाम?"}, {"id": "b", "prompt": "गाँव?"}]}
        real = self.timbre.synthesize

        def fails(text, **k):
            if text == "गाँव?":
                raise ValueError("busy")
            return real(text, **k)
        with mock.patch.object(self.timbre, "synthesize", fails), self.assertRaises(ValueError):
            m.render_prompts(form, self.tmp, self.timbre)
        self.timbre.sent.clear()
        m.render_prompts(form, self.tmp, self.timbre)
        self.assertEqual(self.timbre.sent, ["गाँव?"])

    # 28
    def clinic(self, **change) -> dict:
        return {**json.loads(next(ROOT.glob("028-*/clinic.json")).read_text(encoding="utf-8")), **change}

    def answer(self, *args, stt=None):
        m = load("28/book_appointments.py")
        self.heard = 0

        def transcribe(*a):
            self.heard += 1
            if stt and self.heard >= stt:
                raise ValueError("Prisma is busy")
            return "नमस्ते", "hi-IN"
        return self.start(m, "answer", "--no-llm", "--out", self.tmp / "out", *args, transcribe=transcribe)

    def changes(self) -> list[dict]:
        with open(self.tmp / "out/changes.csv", newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

    def test_36_28_times_already_past_are_not_offered_or_booked(self):
        m, day = load("28/book_appointments.py"), dt.date(2026, 11, 24)
        at = lambda *t: m.Calendar({"next_id": 1, "appointments": []}, self.clinic(today="2026-11-24"), "+91 1",
                                   now=lambda: dt.datetime.combine(day, dt.time(*t)))
        self.assertEqual(at(0).find_slots("dr_mehta", str(day))["free_slots"][0], "09:00")
        self.assertEqual(at(10, 40).find_slots("dr_mehta", str(day))["free_slots"], ["11:00", "11:30", "12:00", "12:30"])
        refused = at(10, 40).book("dr_mehta", str(day), "09:00", "X")
        self.assertEqual((refused["ok"], refused["problem"]), (False, "time_already_passed"))
        self.assertTrue(at(10, 40).book("dr_mehta", str(day), "11:00", "X")["ok"])
        late = at(20).find_slots("dr_mehta", str(day))
        self.assertEqual((late["problem"], late["next_days_with_free_slots"][0]), ("no_times_left_today", "2026-11-25"))
        self.assertTrue(at(20).book("dr_mehta", "2026-11-25", "09:00", "X")["ok"])

    def test_36_28_the_clinic_clock(self):
        m = load("28/book_appointments.py")
        utc = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
        for offset, hours in (("+05:30", 5.5), ("-03:00", -3)):
            now = m.clinic_now(self.clinic(today="auto", utc_offset=offset))
            self.assertLess(abs(now - utc - dt.timedelta(hours=hours)), dt.timedelta(minutes=1))
        self.assertEqual(m.clinic_now(self.clinic(today="2020-01-01")), dt.datetime(2020, 1, 1))
        with self.assertRaisesRegex(ValueError, "auto"):
            m.load_clinic(self.write("c.json", self.clinic(today="tomorrow")))

    def test_38_28_a_later_failure_keeps_the_bookings_already_confirmed(self):
        with self.assertRaises(ValueError):
            self.answer(stt=3)  # the second call fails
        self.assertIn("-> booked", self.printed)
        saved = json.loads((self.tmp / "out/calendar.json").read_text(encoding="utf-8"))["appointments"]
        self.assertIn(("2026-11-25", "10:30", "राकेश कुमार"), [(a["date"], a["time"], a["patient"]) for a in saved])
        self.assertEqual([c["action"] for c in self.changes()], ["booked"])

    def test_38_28_a_change_is_saved_before_it_is_confirmed(self):
        real, sent = self.timbre.synthesize, []

        def fails(text, **k):
            sent.append(text)
            if len(sent) == 2:  # the sentence that confirms the first booking
                raise ValueError("Timbre is busy")
            return real(text, **k)
        with mock.patch.object(self.timbre, "synthesize", fails), self.assertRaises(ValueError):
            self.answer()
        self.assertEqual([c["action"] for c in self.changes()], ["booked"])

    def test_39_28_earlier_changes_and_calendar_are_kept(self):
        self.answer()
        first, out = self.changes(), self.tmp / "out"
        self.assertEqual([c["action"] for c in first], ["booked", "rescheduled", "cancelled"])
        last = json.loads(next(ROOT.glob("028-*/sample_calls.json")).read_text(encoding="utf-8"))["calls"][3:]
        self.answer("--calendar", out / "calendar.json", "--calls", self.write("one.json", {"calls": last}))
        self.assertEqual(self.changes(), first)
        self.assertEqual(list(out.glob("calendar_*.json")), [])
        before = (out / "calendar.json").read_bytes()
        self.answer("--calls", self.tmp / "one.json")  # starts again from the sample calendar
        self.assertEqual([p.read_bytes() for p in out.glob("calendar_*.json")], [before])
        self.assertEqual((out / "changes.csv").read_bytes().count(b"\xef\xbb\xbf"), 1)

    def test_39_28_a_file_with_other_columns_is_left_alone(self):
        old = self.write("out/changes.csv", "call,action\nx,booked\n")
        self.answer()
        self.assertEqual(old.read_text(encoding="utf-8"), "call,action\nx,booked\n")
        self.assertEqual(len((self.tmp / "out/changes_2.csv").read_text(encoding="utf-8-sig").splitlines()), 4)

    def test_10_28_the_phone_number_is_not_sent_to_evon(self):
        m, seen = load("28/book_appointments.py"), []
        reply = types.SimpleNamespace(content="किस दिन आना चाहेंगे?", tool_calls=None,
                                      model_dump=lambda **k: {"role": "assistant", "content": "किस दिन आना चाहेंगे?"})

        def ask(*args):
            seen.append(repr(args))
            return reply
        with mock.patch.dict(os.environ, {"LLM_BASE_URL": "http://localhost:1/v1"}):
            self.start(m, "answer", "--out", self.tmp / "out", ask_evon=ask, transcribe=lambda *a: ("नमस्ते", "hi-IN"))
        self.assertEqual(len(seen), 6)
        for call in json.loads(next(ROOT.glob("028-*/sample_calls.json")).read_text(encoding="utf-8"))["calls"]:
            self.assertNotIn(call["phone"], "".join(seen))

    # 46
    def agent(self, m, words, speak):
        llm = types.SimpleNamespace(stream=lambda *a, **k: iter(words))
        args = types.SimpleNamespace(prompt=next(ROOT.glob("046-*/samples/agent_prompt.txt")), greeting="नमस्ते, मैं मीरा हूँ।")
        return m.Agent(args, None, llm, m.Player(False)), types.SimpleNamespace(speak=speak)

    def test_32_46_a_reply_cut_off_while_playing_is_marked(self):
        m = load("46/voice_agent.py")

        async def long_audio(text):
            yield bytes(2 * m.OUT_RATE * 5)

        async def call(when):
            agent, tts = self.agent(m, ["आपका ऑर्डर कल भेज दिया गया था। "], long_audio)
            if when == "greeting":
                await m.agent_greet(agent, tts)
            else:
                agent.turn_task = asyncio.create_task(agent.speak_turn("कहाँ है?", 0, tts))
                await agent.turn_task
            if when == "finished":
                agent.player.stop()
            await agent.on_event({"type": "speech_start"}, tts)
            return agent
        for when in ("reply", "greeting"):
            agent = quiet(asyncio.run, call(when))
            self.assertTrue(agent.turns[-1].get("interrupted"), when)
            self.assertTrue(agent.history[-1]["content"].endswith("[interrupted]"), when)
        agent = quiet(asyncio.run, call("finished"))  # heard to the end: not marked
        self.assertNotIn("interrupted", agent.turns[-1])
        self.assertNotIn("[interrupted]", agent.history[-1]["content"])

    def test_32_46_a_reply_cut_off_in_its_first_sentence_is_in_the_history(self):
        m = load("46/voice_agent.py")

        async def slow(text):
            yield bytes(4800)
            await asyncio.sleep(30)

        async def call(greeting):
            agent, tts = self.agent(m, ["आपका ऑर्डर कल भेज दिया गया था। "], slow)
            agent.turn_task = asyncio.create_task(m.agent_greet(agent, tts) if greeting else agent.speak_turn("कहाँ है?", 0, tts))
            await asyncio.sleep(0.1)
            await agent.on_event({"type": "speech_start"}, tts)
            await asyncio.sleep(0.05)
            return agent
        for greeting in (True, False):
            agent = quiet(asyncio.run, call(greeting))
            self.assertTrue(agent.turns[-1].get("interrupted"))
            self.assertTrue(agent.history[-1]["content"].endswith("[interrupted]"), agent.history[-1])

    # 52
    MEMO = {"summary": "s", "action_items": [], "intros": [], "follow_up_meeting": None, "email": None}

    def memo(self, name, *args, to=None) -> list[dict]:
        self.gnani(load("52/app.py"), {**self.MEMO, "people": [{"name": name, "company": "", "where_met": "HSR"}],
                                       "email": to and {"to": to, "subject": "s", "body": "b"}}, *args)
        with open(self.tmp / "out/dry-run/crm/contacts.csv", newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

    def test_35_52_people_from_earlier_memos_stay(self):
        sheet = self.tmp / "out/dry-run/crm/contacts.csv"
        names = lambda rows: [r["name"] for r in rows]
        mine = self.write("mine.csv", "name,company,email,city\nAsha Rao,Tarang,asha@example.com,Pune\nRahul Jain,A,,\nRahul Jain,B,,\n")
        use = ("--contacts", mine)
        start = ["Asha Rao", "Rahul Jain", "Rahul Jain"]
        self.assertEqual(names(self.memo("Ravi", *use)), start + ["Ravi"])
        rows = self.memo("Sunita", *use)
        self.assertEqual(names(rows), start + ["Ravi", "Sunita"])
        self.assertEqual(rows[0]["city"], "Pune")
        self.assertEqual(names(self.memo(" ravi ", *use)), start + ["Ravi", "Sunita"])  # no duplicates
        edited = sheet.read_text(encoding="utf-8-sig").replace("Ravi,,,", "Ravi,,ravi@example.com,").replace("asha@", "asha.rao@")
        sheet.write_text(edited, encoding="utf-8-sig")  # an edit in the sheet stays
        mine.write_text(mine.read_text(encoding="utf-8").replace("Pune", "Goa"), encoding="utf-8")  # and one in your own file arrives
        rows = self.memo("Ravi", *use)
        self.assertEqual((rows[0]["email"], rows[0]["city"], rows[3]["email"]), ("asha.rao@example.com", "Goa", "ravi@example.com"))
        self.assertEqual(names(self.memo("Meena", "--contacts", sheet)), start + ["Ravi", "Sunita", "Meena"])

    def test_35_52_the_sample_people_leave_with_the_sample_file(self):
        self.memo("Ravi")
        mine = self.write("mine.csv", "name,company,email\nAsha Rao,Tarang,asha@example.com\n")
        self.assertEqual([r["name"] for r in self.memo("Sunita", "--contacts", mine)], ["Asha Rao", "Ravi", "Sunita"])

    def test_53_52_contact_headers(self):
        m = load("52/app.py")
        for header in ("Name,Company,Email", "Full Name,Organisation,E-mail Address", " NAME ,company name,Email ID"):
            rows = m.read_contacts(self.write("c.csv", f"{header}\nAsha Rao,Tarang,a@example.com\n"))
            self.assertEqual(rows, [{"name": "Asha Rao", "company": "Tarang", "email": "a@example.com"}], header)
        rows = m.read_contacts(self.write("c.csv", "First Name,Last Name,Organization Name,E-mail 1 - Value\nAsha,Rao,Tarang,a@example.com\n"))
        self.assertEqual((rows[0]["name"], rows[0]["company"], rows[0]["email"]), ("Asha Rao", "Tarang", "a@example.com"))
        for text, says in (("person_ref,firm\n7,Tarang\n", "person_ref"), ("Name;Email\nAsha;a@example.com\n", "Name;Email")):
            with mock.patch.object(m, "transcribe", side_effect=AssertionError("the memo was sent")), \
                    self.assertRaisesRegex(m.gnani.GnaniError, says):
                self.memo("Ravi", "--contacts", self.write("bad.csv", text))

    def test_35_52_an_email_is_never_addressed_to_the_wrong_namesake(self):
        for rows, to in (("Asha Rao,A,a@example.com\n", "a@example.com"), ("Asha Rao,A,a@example.com\nAsha Rao,B,b@example.com\n", "Asha Rao")):
            shutil.rmtree(self.tmp / "out", ignore_errors=True)
            self.memo("Asha Rao", "--contacts", self.write("c.csv", "name,company,email\n" + rows), to="asha rao")
            draft = next((self.tmp / "out/dry-run/crm").glob("*.eml")).read_text(encoding="utf-8")
            self.assertIn(f"To: {to}\n".lower(), draft.lower())

    # 53
    def test_33_53_the_time_and_owner_reach_linear_jira_and_slack(self):
        m, sent = load("53/app.py"), []
        data = {"tasks": [{"title": "Fix it", "description": "Slow API.", "owner": "Priya", "due": "2026-12-24", "priority": "high", "ts": "00:12"},
                          {"title": "Look", "owner": None, "due": None, "ts": None}]}
        keys = {"LINEAR_API_KEY": "x", "LINEAR_TEAM_ID": "T", "JIRA_BASE_URL": "http://j", "JIRA_EMAIL": "a", "JIRA_API_TOKEN": "x",
                "SLACK_WEBHOOK_URL": "http://s"}
        post = lambda url, json=None, **k: (sent.append((url, json)), types.SimpleNamespace(status_code=200, text="{}"))[1]
        with mock.patch.dict(os.environ, keys), mock.patch("requests.post", post):
            m.post_all(data, m.slack_blocks(data, "T", dt.date(2026, 12, 21)), "T")
        linear = [body["variables"]["i"] for url, body in sent if "linear" in url]
        self.assertEqual(linear[0], {"teamId": "T", "title": "Fix it", "dueDate": "2026-12-24", "priority": 2,
                                     "description": "Slow API.\n\nFrom standup at 00:12. Owner: Priya."})
        self.assertNotIn("dueDate", linear[1])
        self.assertNotIn("None", json.dumps(linear[1]))
        for place in ("http://s", "http://j"):
            text = json.dumps([body for url, body in sent if url.startswith(place)])
            self.assertIn("00:12", text)
            self.assertIn("Priya", text)
        self.assertEqual([{**i, "teamId": "T"} for i in m.linear_issues(data)], linear)  # the saved file is what is sent
        refuse = lambda url, **k: types.SimpleNamespace(status_code=200, text='{"errors": [{"message": "bad team"}]}')
        with mock.patch.dict(os.environ, {"LINEAR_API_KEY": "x", "LINEAR_TEAM_ID": "T"}), mock.patch("requests.post", refuse):
            self.assertIn("NOT created", m.post_all(data, [], "T")[0])

    # 56
    def test_34_56_payment_rules(self):
        m = load("56/app.py")

        def types_of(payment, status="delivered", amount=100, mode="cash", due="850"):
            order = {"order_id": "1", "payment": payment, "cod_amount": due}
            return [i["type"] for i in m.route({"order_id": "1", "status": status, "amount": amount, "payment_mode": mode, "confidence": 1}, {"1": order})]
        for payment in ("COD", "COD ", "cod", "Cash", "Cash on delivery", "cash-on-delivery", "C.O.D."):
            self.assertEqual(types_of(payment), ["amount_mismatch"], payment)
            self.assertEqual(types_of(payment, amount=850), [], payment)
        self.assertEqual(types_of("COD", "partially_delivered"), ["amount_mismatch"])
        self.assertEqual(types_of("COD", "partially_delivered", None, "none"), ["missing_payment"])
        for payment in ("prepaid", "prepaid ", "Pre-paid"):
            self.assertEqual(types_of(payment), ["cash_on_prepaid"], payment)
            self.assertEqual(types_of(payment, amount=None, mode="none"), [], payment)
        for payment in ("cheque", ""):
            self.assertEqual(types_of(payment), ["unknown_payment_type"], payment)
        self.assertEqual(types_of("COD", "failed"), ["amount_mismatch", "not_delivered"])
        self.assertEqual(types_of("COD", "failed", None, "none"), ["not_delivered"])

    def test_52_56_amounts_in_the_manifest(self):
        m = load("56/app.py")
        for text, amount in (("1,250", 1250), ("₹1,250", 1250), ("Rs. 1250", 1250), ("Rs 1,25,000.50", 125000.5), ("1250/-", 1250), ("850", 850)):
            orders = m.load_manifest(self.write("m.csv", f'Order ID,area,payment,cod_amount\n4821,HSR,COD,"{text}"\n'))
            self.assertEqual(orders["4821"]["cod_amount"], amount, text)
        for text in ("12,50", "abc", "", "-5", "nan", "850 or 900"):
            path = self.write("m.csv", f'order_id,area,payment,cod_amount\n1,HSR,prepaid,\n4821,HSR,COD,"{text}"\n')
            with mock.patch.object(m.gnani.Gnani, "stt", side_effect=AssertionError("a recording was sent")), \
                    self.assertRaisesRegex(m.gnani.GnaniError, "4821"):
                self.gnani(m, {}, "--manifest", path)
        with self.assertRaisesRegex(m.gnani.GnaniError, "cod_amount"):
            m.load_manifest(self.write("m.csv", "order_id,area,payment\n1,HSR,COD\n"))

    def test_52_56_exceptions_survive_a_later_error(self):
        m, real = load("56/app.py"), load("56/app.py").gnani.Gnani.stt
        count = []

        def stt(client, *args, **kwargs):
            count.append(1)
            if len(count) == 2:
                raise m.gnani.GnaniError("Error: busy")
            return real(client, *args, **kwargs)
        reply = {"order_id": "4821", "status": "Delivered", "payment_mode": "Cash", "amount": "₹800", "confidence": "high"}
        with mock.patch.object(m.gnani.Gnani, "stt", stt), self.assertRaises(m.gnani.GnaniError):
            self.gnani(m, [reply] * 3, "--no-confirm")
        text = (self.tmp / "out/dry-run/dispatch/exceptions.csv").read_text(encoding="utf-8-sig")
        self.assertIn("collected Rs 800, expected Rs 850", text)

    # 59
    def triage(self, *args, fail_after=99, complaints=None):
        m = load("59/triage_complaints.py")
        answers = json.loads(next(ROOT.glob("059-*/sample_evon_triage.json")).read_text(encoding="utf-8"))
        self.asked = []

        def ask(llm, usage, item, text, *rest):
            if len(self.asked) == fail_after:
                raise ValueError("Evon is busy")
            self.asked.append(item["id"][-1])
            return {**answers[item["id"]], "text": text}
        self.start(m, "--out", self.tmp / "out", *(("--complaints", complaints) if complaints else ()), *args, ask_about=ask)
        return self.saved()

    def saved(self):
        ids = lambda value: "".join(i[-1] for i in value)
        read = lambda name: json.loads((self.tmp / "out" / name).read_text(encoding="utf-8"))
        return ids(sorted(read("evon_triage.json"))), ids(r["id"] for r in read("triage.json"))

    def test_37_59_the_rest_joins_what_was_already_paid_for(self):
        for rest in (("--only", "TB-1044", "TB-1045", "TB-1046"), ()):
            shutil.rmtree(self.tmp / "out", ignore_errors=True)
            with self.assertRaises(ValueError):
                self.triage(fail_after=2)
            self.assertEqual(self.triage(*rest), ("23456", "23456"))
            self.assertEqual("".join(self.asked), "456")
            pack = (self.tmp / "out/review_pack.md").read_text(encoding="utf-8")
            self.assertEqual(pack.count("\n## TB-"), 5)

    def test_37_59_only_asks_again_and_changed_text_is_not_reused(self):
        self.assertEqual(self.triage("--only", "TB-1043"), ("3", "3"))
        self.triage()
        self.assertEqual("".join(self.asked), "2456")
        self.assertEqual(self.triage("--only", "TB-1043"), ("23456", "23456"))
        self.assertEqual("".join(self.asked), "3")
        changed = self.edited("059-*/complaints.json", lambda d: d["complaints"][0].update(text="My card was charged twice at a shop."))
        self.assertEqual(self.triage("--only", "TB-1043", complaints=changed)[1], "3456")  # no old answer beside a new text
        self.triage(complaints=changed)
        self.assertEqual("".join(self.asked), "2")
        with mock.patch.dict(os.environ, {"LLM_MODEL": "another-model"}):
            self.triage(complaints=changed)
        self.assertEqual("".join(self.asked), "23456")

    # 11
    def ad(self, campaign, *args, reject=(), translate=None):
        m = load("11/brand_voice_campaign.py")
        self.translated, spoken = [], {}

        def fake_translate(llm, text, language, *rest):
            self.translated.append((language, text))
            return translate or {"ta-IN": "வணக்கம்", "bn-IN": "নমস্কার"}[language] + "।" * len(self.translated), 1

        def clone(key, text, embedding, path):
            self.timbre.sent.append(text)
            spoken[path] = text
            write_silence(path, seconds=0.5 + len(self.timbre.sent) / 100)
        self.timbre.sent.clear()
        vector = {"embedding": "AACAPwAAgD8=", "shape": [1, 2]}
        self.start(m, "--campaign", self.write("ad.json", campaign), "--out", self.tmp / "out", *args,
                   check_consent=lambda *a: {}, verify_statement=lambda *a: "(dry run)", embed=lambda *a: vector, translate=fake_translate,
                   synthesize_cloned=clone, transcribe=lambda key, path, *a: "क" if spoken[path] in reject else spoken[path])
        with open(self.tmp / "out/report.csv", newline="", encoding="utf-8") as f:
            return {(r["language"], r["key"]): r["status"] for r in csv.DictReader(f)}

    @staticmethod
    def campaign(offer, languages=("hi-IN", "ta-IN", "bn-IN")):
        return {"campaign": "c", "brand": "B", "source_language": "hi-IN", "languages": list(languages),
                "lines": [{"key": "open", "text": "नमस्ते सबको"}, {"key": "offer", "text": offer}]}

    def test_25_11_a_changed_offer_is_translated_again(self):
        self.ad(self.campaign("पचास ग्राम मुफ़्त"))
        self.assertEqual(len(self.translated), 4)
        self.ad(self.campaign("पचास ग्राम मुफ़्त"))
        self.assertEqual((self.translated, self.timbre.sent), ([], []))
        self.ad(self.campaign("सौ ग्राम मुफ़्त"))
        self.assertEqual(self.translated, [("ta-IN", "सौ ग्राम मुफ़्त"), ("bn-IN", "सौ ग्राम मुफ़्त")])
        self.assertEqual(len(self.timbre.sent), 3)

    def test_25_11_your_own_translation_of_an_old_offer_is_flagged(self):
        saved = self.tmp / "out/translations.json"
        self.ad(self.campaign("पचास ग्राम मुफ़्त"))

        def mine(text):
            data = json.loads(saved.read_text(encoding="utf-8"))
            data["ta-IN"]["offer"] = text
            saved.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        mine("என் வரி")
        self.assertEqual(self.ad(self.campaign("पचास ग्राम मुफ़्त"))["ta-IN", "offer"], "ok")
        for flags in ((), ("--translations", saved)):
            for _ in range(2):  # it stays flagged until a person acts
                self.assertIn("source line changed", self.ad(self.campaign("सौ ग्राम मुफ़्त"), *flags)["ta-IN", "offer"], flags)
        self.assertEqual(json.loads(saved.read_text(encoding="utf-8"))["ta-IN"]["offer"], "என் வரி")
        self.assertTrue(self.ad(self.campaign("सौ ग्राम मुफ़्त"), "--checked")["ta-IN", "offer"].startswith("ok"))
        self.assertTrue(self.ad(self.campaign("सौ ग्राम मुफ़्त"))["ta-IN", "offer"].startswith("ok"))
        self.assertIn("source line changed", self.ad(self.campaign("दो सौ ग्राम मुफ़्त"))["ta-IN", "offer"])
        mine("என் புதிய வரி")  # changing the translation too is enough
        self.assertEqual(self.ad(self.campaign("दो सौ ग्राम मुफ़्त"))["ta-IN", "offer"], "ok")

    def test_25_11_a_folder_from_before_this_fix_is_flagged_too(self):
        self.ad(self.campaign("पचास ग्राम मुफ़्त"))
        (self.tmp / "out/translation_sources.json").unlink(missing_ok=True)
        for _ in range(2):
            status = self.ad(self.campaign("सौ ग्राम मुफ़्त"))
            self.assertIn("source line changed", status["bn-IN", "offer"])
            self.assertEqual(status["bn-IN", "open"], "ok, reused")

    def test_26_11_a_rejected_clip_never_passes_as_the_good_one(self):
        good, bad = self.campaign("पचास ग्राम मुफ़्त", ["hi-IN"]), self.campaign("सौ ग्राम मुफ़्त", ["hi-IN"])
        clip = self.tmp / "out/hi-IN/offer.wav"
        self.assertEqual(self.ad(good)["hi-IN", "offer"], "ok")
        self.assertEqual(self.ad(good)["hi-IN", "offer"], "ok, reused")
        self.assertIn("needs review", self.ad(bad, reject=["सौ ग्राम मुफ़्त"])["hi-IN", "offer"])
        self.assertEqual(self.ad(good)["hi-IN", "offer"], "ok")
        self.assertEqual(self.timbre.sent, ["पचास ग्राम मुफ़्त"])
        write_silence(clip, seconds=2)  # replaced without a word in the log, as when a run stops halfway
        self.assertEqual(self.ad(good)["hi-IN", "offer"], "ok")


class DosesAndLimits(Blocker):
    """Cookbooks 13, 15, 20, 23, 33, 41, 49, 50, 63, 64 and 66."""

    def test_2_66_only_a_plain_yes_books(self):
        # The word lists and yes_or_no() are run on their own, so this works without LiveKit installed.
        source = next(ROOT.glob("066-*/hotel_agent.py")).read_text(encoding="utf-8")
        import unicodedata
        m = {"re": re, "unicodedata": unicodedata}
        exec(source[source.index("YES = set("):source.index("# ---------------------------------------------------------------------------",
                                                            source.index("def yes_or_no("))], m)
        for said in ("Yes.", "Yes, that's correct.", "Correct.", "That's correct, thank you.", "It's correct, please book it.",
                     "Yes, correct.", "Yes, please confirm it.", "Yes, go ahead.", "ठीक है", "ठीक है।", "सही है", "जी, सही है।", "सब ठीक है",
                     "ठीक है, बुक कर दीजिए", "ठीक है कर दीजिए", "जी, बुक कर दीजिए", "जी हाँ, पक्का कर दीजिए।", "हाँ जी, सही।", "ji haan",
                     "theek hai", "sahi hai ji"):
            self.assertEqual(m["yes_or_no"](said), "yes", said)
        for said in ("Please correct it.", "Correct my booking please.", "Please correct.", "Yes, please correct it.", "Correct it",
                     "I would like to correct it", "Correct the booking", "ok correct this", "Is that correct", "ठीक कर दीजिए", "सही कर दीजिए",
                     "ठीक करो", "इसे सही करें", "इसे ठीक कर दीजिए", "जी, इसे ठीक कर दीजिए", "हाँ सही कर दो", "बुकिंग ठीक कीजिए", "मेरी बुकिंग सही करिए",
                     "theek kar dijiye", "theek kar dijiye ji", "sahi kar do", "yes?", "हम्म", "हाँ, 26 दिसंबर"):
            self.assertEqual(m["yes_or_no"](said), "unclear", said)
        for said in ("No.", "Yes, but change the date", "नहीं", "हाँ, लेकिन तारीख बदल दीजिए"):
            self.assertEqual(m["yes_or_no"](said), "no", said)

    MEDICINE = "Metformin 500 mg. Take 1 tablet in the morning and at night, after food, for 30 days."
    TRANSLATED = {
        "hi": "मेटफॉर्मिन 500 मिलीग्राम। 1 गोली सुबह और रात को, खाने के बाद, 30 दिन तक।",
        "ta": "மெட்ஃபார்மின் 500 மி.கி. காலையிலும் இரவிலும் 1 மாத்திரை, 30 நாட்களுக்கு.",
        "te": "మెట్‌ఫార్మిన్ 500 మి.గ్రా. ఉదయం, రాత్రి 1 మాత్ర, 30 రోజులు.",
        "kn": "ಮೆಟ್ಫಾರ್ಮಿನ್ 500 ಮಿ.ಗ್ರಾಂ. ಬೆಳಿಗ್ಗೆ ಮತ್ತು ರಾತ್ರಿ 1 ಮಾತ್ರೆ, 30 ದಿನಗಳವರೆಗೆ.",
        "ml": "മെറ്റ്ഫോർമിൻ 500 മില്ലിഗ്രാം. രാവിലെയും രാത്രിയും 1 ഗുളിക, 30 ദിവസത്തേക്ക്.",
        "mr": "मेटफॉर्मिन 500 मिलीग्रॅम. सकाळी आणि रात्री 1 गोळी, 30 दिवसांसाठी.",
        "bn": "মেটফর্মিন 500 মিলিগ্রাম। সকালে ও রাতে 1টি বড়ি, 30 দিন ধরে।",
        "gu": "મેટફોર્મિન 500 મિલિગ્રામ. સવારે અને રાત્રે 1 ગોળી, 30 દિવસ સુધી.",
        "pa": "ਮੈਟਫਾਰਮਿਨ 500 ਮਿਲੀਗ੍ਰਾਮ। ਸਵੇਰੇ ਅਤੇ ਰਾਤ ਨੂੰ 1 ਗੋਲੀ, 30 ਦਿਨਾਂ ਲਈ।",
        "en": MEDICINE,
    }

    def test_3_13_swapped_numbers_are_refused_in_every_language(self):
        m = load("13/make_discharge_pack.py")
        for language, text in self.TRANSLATED.items():
            self.assertEqual(m.problems({"en": self.MEDICINE, "text": text}), "", language)
            for swap in ({"1": "30", "30": "1"}, {"500": "30", "30": "500"}, {"500": "1", "1": "500"}):
                swapped = re.sub(r"\d+", lambda n: swap.get(n[0], n[0]), text)
                self.assertNotEqual(m.problems({"en": self.MEDICINE, "text": swapped}), "", swapped)

    def test_3_13_doses_times_and_dates(self):
        m = load("13/make_discharge_pack.py")
        insulin = "Insulin: 10 units in the morning and 6 units at night."
        often = "Take 2 tablets 3 times a day for 5 to 7 days."
        visit = "Come back on 7 December at 10:30."
        for en, text in ((insulin, "इंसुलिन: सुबह 10 यूनिट और रात को 6 यूनिट।"), (often, "2 गोली दिन में 3 बार, 5 से 7 दिन तक।"),
                         (often, "दिन में 3 बार 2 गोलियाँ, 5-7 दिन तक।"), (visit, "7 दिसंबर को 10:30 बजे आएं।"),
                         ("Drink 1,500 ml of water.", "1500 मिली पानी पिएं।")):
            self.assertEqual(m.problems({"en": en, "text": text}), "", text)
        for en, text in ((insulin, "इंसुलिन: सुबह 6 यूनिट और रात को 10 यूनिट।"), (insulin, "इंसुलिन: रात को 10 यूनिट और सुबह 6 यूनिट।"),
                         (often, "3 गोली दिन में 2 बार, 5 से 7 दिन तक।"), (visit, "10:30 दिसंबर को 7 बजे आएं।"),
                         ("Take 50 mcg daily.", "रोज 50 mg लें।"), (often, "5 की 3, 7 और 2")):
            self.assertNotEqual(m.problems({"en": en, "text": text}), "", text)

    def test_3_13_the_shipped_approved_translations_still_pass(self):
        m = load("13/make_discharge_pack.py")
        for line in json.loads(next(ROOT.glob("013-*/sample_approved.json")).read_text(encoding="utf-8"))["lines"]:
            self.assertEqual(m.problems(line), "", line["id"])

    def test_40_20_and_33_refuse_a_long_call_and_keep_a_cut_one(self):
        long, short = self.tmp / "long.wav", self.tmp / "short.wav"
        write_silence(long, 8000, 15.5 * 60)
        write_silence(short, 8000, 1)
        for script, call, command in (("20/live_call_captions.py", "caption_call", "caption"),
                                      ("33/monitor_compliance.py", "monitor_call", "monitor")):
            m = load(script)
            self.assertEqual(list(m.read_channels(short, ["Agent"])[1]), ["Agent"])
            with self.assertRaises(ValueError) as caught:
                m.read_channels(long, ["Agent"])
            self.assertIn("15", str(caught.exception))
            self.assertIn("ffmpeg", str(caught.exception))

            async def hang_up(sides, rate, headers, board, silence_ms):
                item = {"call_time_s": 1.0, "speaker": "Agent", "text": "नमस्ते", "delay_s": 1.0, "flags": []}
                (board.items if hasattr(board, "items") else board.captions).append(item)
                raise ValueError("Prisma closed the Agent stream: session limit")
            out = self.tmp / command
            options = ["--audio", short, "--no-browser", "--out", out] + (["--no-spoken"] if command == "monitor" else [])
            with self.assertRaises(ValueError):  # still a failed run
                self.start(m, command, *options, **{call: hang_up})
            self.assertIn("नमस्ते", (out / "captions_cut_short.jsonl").read_text(encoding="utf-8"))
            note = next(out.glob("*.md")).read_text(encoding="utf-8")
            self.assertIn("stopped before the end of the call", note)

    def test_42_49_feedback_is_saved_after_each_question(self):
        m = load("49/interview_coach.py")
        real, calls = m.gnani.LLM.chat_json, []

        def fails_on_the_third(llm, *args, **kwargs):
            calls.append(1)
            if len(calls) == 3:
                raise m.gnani.GnaniError("Error: Evon sent back broken JSON")
            return real(llm, *args, **kwargs)
        folder = next(ROOT.glob("049-*"))
        command = [folder / "samples/support_executive.json", "--answers", next(p for p in folder.glob("samples/*") if p.is_dir()),
                   "--dry-run", "--out"]
        with mock.patch.object(m.gnani.LLM, "chat_json", fails_on_the_third), self.assertRaises(m.gnani.GnaniError):
            self.start(m, *command, self.tmp / "cut")
        saved = [p.read_text(encoding="utf-8") for p in (self.tmp / "cut").rglob("*.md")]
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0].count("**Score:**"), 2)
        self.assertIn("Not finished", saved[0])
        self.start(m, *command, self.tmp / "whole")
        whole = next((self.tmp / "whole").rglob("*.md")).read_text(encoding="utf-8")
        self.assertIn("**Overall: ", whole)
        self.assertNotIn("Not finished", whole)

    def test_43_23_prisma_is_paid_once_when_evon_fails(self):
        m = load("23/voice_note_archive.py")
        export, heard = self.tmp / "export", []
        export.mkdir()
        write_silence(export / "note.wav")

        def transcribe(path, context, key):
            heard.append(path.name)
            return "payment Friday तक", "hi-IN"

        def busy(*args):
            raise ValueError("Evon is busy")

        def opened(path, open_db=m.open_db):
            db = open_db(path)
            self.addCleanup(db.close)  # Windows can't delete the folder while the file is open
            return db
        with mock.patch.object(m, "AUDIO_TYPES", {".wav"}), mock.patch.object(m, "open_db", opened):
            command = ("index", "--export", export, "--db", self.tmp / "a.db")
            with self.assertRaises(ValueError):
                self.start(m, *command, transcribe_short=transcribe, evon_client=lambda: object(), enrich=busy)
            self.start(m, *command, transcribe_short=transcribe, evon_client=lambda: object(),
                       enrich=lambda *a: {"summary": "Payment by Friday", "keywords": ["payment"], "roman": "payment Friday tak"})
        self.assertEqual(heard, ["note.wav"])
        self.assertIn("Payment by Friday", (self.tmp / "archive.md").read_text(encoding="utf-8"))

    def test_45_15_a_broken_feed_leaves_no_old_bulletin(self):
        m = load("15/make_bulletin.py")
        old = [self.tmp / n for n in ("bulletin_1800.wav", "cue_sheet_1800.csv", "running_order_1800.json")]
        keep = [self.tmp / n for n in ("bulletin_1700.wav", "my_notes.txt", "scripts.json")]
        for path in old + keep:
            path.write_text("{}", encoding="utf-8")
        (self.tmp / "feed.json").write_text('{"station": ', encoding="utf-8")
        with self.assertRaises(ValueError):
            self.start(m, "--feed", self.tmp / "feed.json", "--time", "18:00", "--out", self.tmp)
        self.assertEqual([p.name for p in old if p.exists()], [])
        self.assertTrue(all(p.exists() for p in keep))

    def test_46_15_a_new_story_does_not_pay_for_the_others_again(self):
        m = load("15/make_bulletin.py")
        story = lambda n: {"id": f"s{n}", "body": f"Story {n}.", "voicer": False}
        text = lambda size: {"place": "पुणे", "headline": "ख", "lead": "क" * size, "voicer": ""}
        self.assertTrue(hasattr(m, "reuse_scripts"), "every change of line-up is paid for again")
        old = [{**story(n), "targets": {"lead": 200}} for n in range(4)]
        scripts = {m.wire_key(s): {**text(200), "wire": m.wire_copy(s)} for s in old}
        now = [{**s, "targets": {"lead": 194}} for s in old]
        self.assertEqual(len(m.reuse_scripts(now, scripts)), 4)  # close enough: nothing is written again
        self.assertEqual(m.reuse_scripts([{**s, "targets": {"lead": 120}} for s in old], scripts), {})  # far too long
        shorter = [{**s, "targets": {"lead": 175}} for s in old]  # each fits, but together they would run over
        kept = m.reuse_scripts(shorter, scripts)
        self.assertLessEqual(25 * len(kept), 0.05 * 175 * 4)
        self.assertEqual(m.reuse_scripts([{**now[0], "body": "Changed."}], scripts), {})  # new wire copy: written again

    def test_54_50_a_long_recording_is_made_small_enough(self):
        m = load("50/dub.py")
        media, sent = self.tmp / "talk.wav", []
        write_silence(media, 16000, 6 * 60)  # 11 MB

        def submit(client, files, config):
            sent.extend(Path(f) for f in files)
            raise m.gnani.GnaniError("stop here")
        with mock.patch.object(m.gnani.Gnani, "batch_submit", submit), self.assertRaises(m.gnani.GnaniError) as caught:
            self.start(m, media, "--to", "te-IN", "--dry-run", "--out", self.tmp / "out")
        if shutil.which("ffmpeg"):
            self.assertLess(sent[0].stat().st_size, 10 * 1024 * 1024)
        with mock.patch.object(m.gnani, "have_ffmpeg", lambda: False), mock.patch.object(m.gnani.Gnani, "batch_submit", submit), \
                self.assertRaises(m.gnani.GnaniError) as caught:
            self.start(m, media, "--to", "te-IN", "--dry-run", "--out", self.tmp / "out")
        self.assertIn("ffmpeg", str(caught.exception))

    def test_55_41_batch_alone_takes_mp3_and_long_files(self):
        m = load("41/transcribe_in_pieces.py")
        mp3, long = self.tmp / "talk.mp3", self.tmp / "long.wav"
        mp3.write_bytes(b"ID3 not really sound")
        write_silence(long, 1000, 21 * 60)
        for path in (mp3, long):
            self.start(m, "compare", "--methods", "batch", "--audio", path, "--out", self.tmp / "out",
                       batch_transcribe=lambda *a: ("नमस्ते", 20.0, 1260.0))
            self.assertIn("नमस्ते", (self.tmp / "out/compare.md").read_text(encoding="utf-8"))
            self.assertIn("1260.0 s", self.printed)
        write_silence(long, 8000, 21 * 60)
        with self.assertRaises(ValueError) as caught:
            m.split_recording(long, 25, 0.25)  # over 20 minutes and over the upload limit
        self.assertIn("long_small.mp3", str(caught.exception))

    def test_57_a_used_up_day_is_not_retried(self):
        try:
            import httpx
            import openai
        except ImportError:
            self.skipTest("openai is not installed")

        def client(body, tried):
            def create(**kwargs):
                tried.append(1)
                request = httpx.Request("POST", "http://127.0.0.1")
                raise openai.RateLimitError("Too many requests", response=httpx.Response(429, request=request), body=body)
            return types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)))
        used, busy = {"code": "daily_token_quota_exceeded"}, {"code": "rate_limit_exceeded"}
        for number in ("23/voice_note_archive.py", "63/compare_answers.py", "64/test_bot.py"):
            m = load(number)
            for body, words in ((used, "used up"), (busy, "busy")):
                tried = []
                llm = client(body, tried)
                with mock.patch.object(time, "sleep"), self.assertRaises(ValueError) as caught, contextlib.redirect_stderr(io.StringIO()):
                    if number.startswith("63"):
                        quiet(m.ask, {"name": "Evon", "client": llm, "model": "x", "extra": {}}, "s", "q", {})
                    elif number.startswith("64"):
                        quiet(m.ask_evon, llm, __import__('collections').Counter(), "s", "q")
                    else:
                        quiet(m.ask_evon, llm, {"calls": 0, "tokens": 0}, "s", "q")
                self.assertIn(words, str(caught.exception), number)
                (self.assertEqual if body is used else self.assertGreater)(len(tried), 1, number)


class MaskingReview(Blocker):
    """Found by a reviewer in the masking rules of 34, 45, 48 and 51, and in 26 --no-llm."""

    # One call per line, turns split by " / ". Nothing here is personal, except digits given right after a real question.
    EVERYDAY = """
        The FD is at 7.25 percent now
        Home loan at 8.5 percent मिल रहा है
        I will call you at 4.30 pm
        I live at M.G. Road near St. Marks
        My bill is due at Rs.500 now
        I bought it at amazon.in yesterday
        I bought the car at 2.5 lakh rupees
        I ordered it at flipkart.com last week
        You can apply at www.example.com today
        Please check at example.co.in for the form
        Visit us at example dot com for offers
        हमारी वेबसाइट example.com पर देखिए
        Look at the screen, sir
        The meeting is at 11 am tomorrow
        Meet me at 5.30 near the gate
        The gold rate is at 6,250 per gram
        EMI is at 12,500 rupees per month
        I am at home. Call me later
        I stay at St. Thomas Mount
        He works at H.D.F.C. branch
        Interest at the rate of 8 percent
        Interest is charged at the rate of 2.5 percent
        I was at the bank at 10.15 yesterday
        The train is at 6.45 am
        The plan is at 299 for 28 days
        We are at No. 24, Park Street
        Dollar is at 84.10 today
        Petrol is at 102.50 rupees
        She arrived at 9.00 sharp
        The shop at Sector 18 is closed
        नमस्ते, मैं आपकी क्या मदद कर सकता हूँ?
        Good morning, how can I help you?
        जी हाँ, बोलिए
        ठीक है, धन्यवाद
        Thank you for calling, have a nice day
        एक मिनट रुकिए
        मुझे 5000 रुपये भेजने हैं
        मेरा बैलेंस 45230 रुपये है
        मैंने 2499 का रिचार्ज किया था
        मुझे 2 लाख का लोन चाहिए
        मेरी किस्त 4850 रुपये है
        पिछले महीने का बिल 1999 था
        My last bill was 2499
        I paid 1999 on 12 March
        I transferred 2500 on 12 March 2024
        मैंने 12 मार्च 2024 को पैसे भेजे थे
        मेरी नौकरी 2019 में लगी थी
        I opened it in 2015
        मेरा जन्म 1985 में हुआ था
        पंद्रह तारीख को आऊँगा
        शाम पाँच बजे फोन कीजिए
        सुबह 10:30 बजे आइए
        साढ़े चार बजे तक रुकिए
        हम छह लोग हैं
        दो तीन दिन लगेंगे
        चार पाँच बार फोन किया
        सात आठ घंटे से बिजली नहीं है
        मेरे दो बच्चे हैं, एक दस साल का
        twenty five thousand rupees
        two or three days
        The fee is one thousand two hundred rupees
        पच्चीस हज़ार रुपये
        डेढ़ लाख रुपये
        साढ़े तीन प्रतिशत ब्याज
        ब्याज 10.5 प्रतिशत है
        GST 18 percent लगेगा
        1,25,000 रुपये जमा किए
        Rs 3,500 कट गए
        ₹450 का चार्ज लगा
        ₹2,00,000 की लिमिट है
        फ्लैट नंबर 402, तीसरी मंज़िल
        House number 27, second cross
        मैं सेक्टर 21 में रहता हूँ
        गली नंबर 5 में आइए
        Order number 4827 कहाँ है?
        मेरा ऑर्डर KD-4827 नहीं आया
        टिकट नंबर 7731 देख लीजिए
        Flight 6E 203 is late
        Train 12951 is on time
        गाड़ी 40 किलोमीटर चली है
        The package is 2.5 kg
        Version 3.2 is out
        Room 305, please
        Coach B4, seat 32
        काउंटर नंबर 3 पर जाइए
        मुझे टोकन 45 मिला है
        आराम से बोलिए
        यह program अच्छा है
        राम राम जी
        Rameshwar temple is far
        मेरा कार्ड खो गया है
        My card is lost
        Please block my card
        मुझे चेक बुक चाहिए
        OTP नहीं आया
        मुझे OTP नहीं मिला
        मेरा PAN कार्ड खो गया
        आधार कार्ड साथ लाइए
        My email is not working
        मेरा ईमेल बदलना है
        मेरा मोबाइल नंबर बंद है
        My phone is broken
        Look at my account
        I am looking at the options
        आठ एट नौ
        The score was 3-2
        We open 9-5
        10-15 मिनट लगेंगे
        2-3 दिन में आ जाएगा
        12-12-2026 को आया था
        12/03/2024 की रसीद है
        Monday to Friday, 9 to 6
        It costs 99.99 dollars
        Block 1234 A
        BLOCK 1234 A
        कल 38 डिग्री था
        Section 80C में छूट है
        Form 16 चाहिए
        I need a 3 BHK flat
        4G और 5G दोनों चलते हैं
        Windows 11 पर नहीं चलता
        Call me after 7
        यह दवाई दिन में 3 बार लीजिए
        500 mg की गोली
        BP 120 by 80 है
        शुगर 140 है
        उम्र 45 साल
        I am 62 years old
        हमने 24 घंटे इंतज़ार किया
        50 percent off चल रहा है
        Buy 2 get 1 free
        मैच में 287 रन बने
        Channel 502 नहीं आ रहा
        बस नंबर 335 से आइए
        Gate number 4 par aaiye
        10 मिनट में पहुँचता हूँ
        आपकी कंप्लेंट दर्ज हो गई है
        We will call you back in 48 hours
        मैं कल फिर फोन करूँगा
        क्या लोन मिल सकता है?
        Is there any charge?
        सर, लाइन पर बने रहिए
        That is right
        Sorry, wrong number
        आवाज़ नहीं आ रही
        Can you repeat that?
        दोबारा बोलिए
        Who is speaking?
        The rate is at its lowest
        Sale at big.bazaar store
        Meet at Cafe dot near the mall
        The meeting is at five dot
        एक सौ पचास रुपये
        तीन सौ पचहत्तर का बिल
        nineteen eighty five में बनी थी
        eleven thirty बजे
        OTP किसी को मत बताइए। / जी ठीक है / मुझे 2499 वाला रिचार्ज करना है
        We will never ask for your OTP. How can I help? / My bill is 2499 this month
        Never share your PIN with anyone / ok / I paid 2499 yesterday
        अपना पिन किसी से शेयर न करें / ठीक है / मेरा 1999 का प्लान है
        OTP please / 4719 / Thank you, verified / My last bill was 2499 and I paid 1999
        OTP बताइए / 4719 / धन्यवाद, वेरिफाई हो गया / मैंने 2999 का सामान लिया
        Account number please / 50100234567890 / Thank you / I paid 1999 and I transferred 2500 on 12 March 2024
        OTP भेजा है। कितनी किस्तें चाहिए? / 12
        OTP बताइए / एक मिनट रुकिए
        OTP किसी को मत बताइए / ठीक है, मैंने 2999 रुपये दिए थे
        आपके खाते में पैसे आ जाएँगे / मैंने 2999 का सामान लिया
        अपना अकाउंट नंबर बताइए / खाता 2019 में खोला था
        कार्ड नंबर बताइए / 10 15 मिनट लगेंगे
        फोन नंबर बताइए / दो तीन चार दिन बाद बताता हूँ
        OTP नहीं आया / 10:30 बजे भेजा था
        अपना ईमेल बताइए / ठीक है, लिखिए
        आपका बजट कितना है? / 2500
        How much did you pay? / 2499
        कब आया था? / 2019 में
        How many cards do you have? / 2
        What is your bill amount? / 1850
        Account number please / It was opened on 2024-03-12
        अकाउंट नंबर बताइए / 12/03/2024 को खोला था
        Your account number? / 2024-03-12
    """
    # The same, then the words that must be gone.
    PERSONAL = """
        मेरा नंबर 9876543210 है | 9876543210
        My number is 98765 43210 | 43210
        call me on +91 98765 43210 | 43210
        मेरा मोबाइल नौ आठ सात छह पाँच चार तीन दो एक शून्य है | सात छह
        nine eight seven six five four three two one zero | seven six
        अट्ठानवे छिहत्तर चौवन बत्तीस दस | अट्ठानवे
        अट्ठानवे छिहत्तर चौवन बत्तीस दस | छिहत्तर
        double nine eight seven six five four three two one | seven six
        मेरा नंबर 98765-43210 है | 43210
        आपका मोबाइल नंबर बताइए / 98765 / 43210 | 98765
        आपका मोबाइल नंबर बताइए / 98765 / 43210 | 43210
        What is your phone number? / 9876543210 | 9876543210
        anita.sharma@example.com | sharma
        mail me at anita.sharma@example.com please | sharma
        anita dot sharma at the rate example dot com | sharma
        anita dot sharma at example dot com | sharma
        my email is anita sharma at example dot com | sharma
        राकेश डॉट वर्मा एट द रेट एग्ज़ाम्पल डॉट कॉम | वर्मा
        राकेश डॉट वर्मा एट एग्ज़ाम्पल डॉट कॉम | राकेश
        मेरा ईमेल है अनीता शर्मा एट एग्ज़ाम्पल डॉट कॉम | शर्मा
        anita underscore sharma at example dot co dot in | sharma
        anita at the rate gmail | anita
        anita at the rate yahoo | anita
        अनीता एट द रेट जीमेल | अनीता
        anita99@example.com | anita99
        rahul at example dot com is my mail | rahul
        आपकी ईमेल आईडी क्या है? / अनीता डॉट शर्मा / एट एग्ज़ाम्पल डॉट कॉम | शर्मा
        आपकी ईमेल आईडी क्या है? / अनीता / एट जीमेल डॉट कॉम | जीमेल
        May I have your email? / anita dot sharma / at example dot com | sharma
        May I have your email? / anita / at gmail dot com | gmail
        अपना ईमेल बताइए / anita dot sharma / at the rate example dot com | sharma
        What is your email id? / anita.sharma at example.com | sharma
        Email please / rakesh99@example.com | rakesh99
        PAN ABCPE1234F है | 1234
        ABCPE 1234 F | 1234
        A B C P E 1 2 3 4 F | 1 2 3 4
        ए बी सी पी ई एक दो तीन चार एफ | दो तीन
        मेरा पैन नंबर ABCPE1234F | ABCPE
        आधार 2345 6789 0123 है | 6789
        मेरा आधार नंबर 234567890123 है | 234567890123
        card number 4111 1111 1111 1111 | 4111
        कार्ड नंबर 4111111111111111 | 411111111111
        मेरा अकाउंट नंबर 50100234567890 है | 50100234567890
        account number 50100234567890 | 50100234567890
        Account number please / 50 10 2034 | 2034
        Account number please / 50100234567890 | 50100234567890
        Can I have your account? / 50100234567890 | 50100234567890
        और खाता? / 50100234567890 | 50100234567890
        अपना अकाउंट नंबर बताइए / 5010 0234 | 0234
        account number please / 50100234 | 50100234
        OTP है 4719 | 4719
        my OTP is 4719 | 4719
        मेरा ओटीपी 471925 है | 471925
        कृपया OTP बताइए / चार सात एक नौ | चार सात
        कृपया OTP बताइए / एक मिनट / चार सात एक नौ | एक नौ
        Please share the OTP / just a second / ok / 4719 | 4719
        OTP please / forty seven nineteen | nineteen
        ओटीपी बताइए / चार सात / जी / एक नौ | चार सात
        ओटीपी बताइए / चार सात / जी / एक नौ | एक नौ
        ओटीपी बताइए / सैंतालीस उन्नीस | उन्नीस
        ओटीपी बताइए। / जी वो है 4719। | 4719
        OTP बताइए / 4719 है जो आया है | 4719
        OTP मुझे बताइए, और किसी को मत बताइए / 4719 | 4719
        ओटीपी आया होगा / हाँ आया है, चार सात एक नौ दो पाँच | सात एक
        Your PIN code please / 560034 | 560034
        अपना पिन कोड बताइए / 560034 | 560034
        पिनकोड 560034 है | 560034
        कार्ड के आखिरी चार अंक बताइए / 4821 | 4821
        Please enter your PIN / 4821 | 4821
        CVV बताइए / 482 | 482
        What is the verification code? / 834512 | 834512
    """

    @staticmethod
    def calls(text):
        return [line.strip() for line in text.strip().splitlines()]

    def mask(self, book, turns, names=()):
        """The turns after one cookbook's masking, each told which turn it answers, as the cookbook itself does."""
        def asked(m, i):
            before = turns[i - 1] if i else ""
            return m.last_ask(turns[:i]) if hasattr(m, "last_ask") else before
        if book == "34":
            m = load("34/archive_calls.py")
            return [m.process_turn(t, {m.fold(n) for n in names}, asked(m, i))["text"] for i, t in enumerate(turns)]
        if book == "45":
            m, folder = load("45/anonymise_calls.py"), next(ROOT.glob("045-*"))
            settings = m.load_settings(folder / "calls.json", folder / "sample_calls")
            redactor = m.Redactor(settings, {**settings["calls"][0], "known_names": []})
            for turn in turns:
                for name, gender in m.names_said(turn):
                    redactor.add_name(name, gender)
            return [redactor.redact(t, i, asked(m, i) or (turns[i - 1] if i else ""))[0] for i, t in enumerate(turns)]
        m = load(book + "/pii.py")
        return [m.redact(t, list(names), asked(m, i))[0] for i, t in enumerate(turns)]

    def kept(self, book, *turns):
        self.assertEqual(self.mask(book, list(turns)), list(turns), book)

    def test_everyday_sentences_are_left_alone(self):
        given = re.compile(r"4719|50100234567890")  # the answers in these calls
        for book in ("34", "48", "51"):
            for line in self.calls(self.EVERYDAY):
                turns = line.split(" / ")
                for turn, out in zip(turns, self.mask(book, turns)):
                    if not given.fullmatch(turn):
                        self.assertNotIn("[", out, (book, turns))

    def test_everyday_sentences_45(self):
        """45 swaps any number of 4 digits or more that isn't money, so only the words and short numbers must stay."""
        words = lambda text: re.sub(r"\[[^\]]*\]|\d[\d,.:/-]*", "", text).split()
        for line in self.calls(self.EVERYDAY):
            turns = line.split(" / ")
            long = sum(len(re.sub(r"\D", "", n)) >= 4 for n in re.findall(r"\d[\d ,.:/-]*", " ".join(turns)))
            out = self.mask("45", turns)
            if long:
                self.assertEqual(words(" ".join(out)), words(" ".join(turns)), turns)
            else:
                self.assertNotIn("[", " ".join(out), turns)

    def test_personal_details_are_masked(self):
        for book in ("34", "45", "48", "51"):
            for line in self.calls(self.PERSONAL):
                call, secret = line.split(" | ")
                self.assertNotIn(secret, " ".join(self.mask(book, call.split(" / "))), (book, call))

    def test_1_a_time_a_rate_or_a_website_is_not_an_email(self):
        for book in ("34", "45", "48", "51"):
            for text in ("The FD is at 7.25 percent now", "I live at M.G. Road near St. Marks", "I bought it at amazon.in yesterday"):
                self.kept(book, text)
        self.assertEqual(load("34/archive_calls.py").process_turn("I bought the car at 2.5 lakh rupees", set())["amounts"], [250000])

    def test_2_and_9_everyday_words_are_not_names_45(self):
        said = lambda text: [name for name, _ in load("45/anonymise_calls.py").names_said(text)]
        for text, name in (("My name is Rohan. My card is lost.", "rohan"), ("My name is Rohan. Please block my card.", "rohan"),
                           ("My name is Neha Verma And I need a loan", "neha verma"), ("My name is S. Kumar", "s kumar"),
                           ("मेरा नाम राजेश कुमार शर्मा है", "राजेश कुमार शर्मा"), ("मैं प्रिया बोल रही हूँ", "प्रिया")):
            self.assertEqual(said(text), [name], text)
        for word in "आख़िरी बार|लगातार|दोबारा|जल्दी|सीधे|कस्टमर|वकील".split("|"):
            self.assertEqual(said(f"मैं {word} बोल रहा हूँ"), [], word)
        for text in ("मेरा नाम अपडेट करना है", "सर बोल रहा हूँ"):
            self.assertEqual(said(text), [], text)

    def test_3_a_listed_name_with_bhai_ben_or_kumar(self):
        names = ["Ramesh", "Priya", "रमेश", "राम", "Ram"]
        for book in ("34", "48", "51"):
            for text in ("Rameshbhai से बात हुई", "Rameshkumar here", "Priyaben called", "रमेशभाई आए", "रमेशजी"):
                self.assertIn("[NAME]", self.mask(book, [text], names)[0], (book, text))
            for text in ("आराम से program करो", "Rameshwar", "रामायण"):
                self.assertEqual(self.mask(book, [text], names), [text], book)

    def test_4_odd_text_does_not_hang(self):
        code = ("import sys; sys.path.insert(0, '.'); import {0} as m\n"
                "for unit in ('x-', '-', 'x_', '.', 'x.', 'at ', 'x dot ', '1 ', '1-', '@', ' '):\n"
                "    text = (unit * 5000)[:5000]\n    {1}")
        for book, module, call in (("34", "archive_calls", "m.process_turn(text, set(), 'What is your email?')"), ("48", "pii", "m.redact(text, None, 'What is your email?')"),
                                   ("45", "anonymise_calls", "m.join_pan(m.join_emails(text, 'What is your email?')); m.names_said(text)")):
            try:
                done = subprocess.run([sys.executable, "-c", code.format(module, call)], cwd=next(ROOT.glob(f"{int(book):03}-*")),
                                      capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
            except subprocess.TimeoutExpired:
                self.fail(f"{book} hangs on odd text")
            self.assertEqual(done.returncode, 0, done.stderr[-500:])

    def test_5_and_6_a_warning_or_an_answered_question_is_not_open(self):
        for book in ("34", "48", "51"):
            self.kept(book, "OTP किसी को मत बताइए।", "जी ठीक है", "मुझे 2499 वाला रिचार्ज करना है")
            self.kept(book, "We will never ask for your OTP. How can I help?", "My bill is 2499 this month")
            out = self.mask(book, ["OTP please", "4719", "Thank you, verified", "My last bill was 2499 and I paid 1999"])
            self.assertIn("OTP", out[1])
            self.assertEqual(out[3], "My last bill was 2499 and I paid 1999")

    def test_8_the_kind_of_number_is_known_34(self):
        for ask in ("Can I have your account?", "और खाता?"):
            self.assertIn("[ACCOUNT ending 7890]", self.mask("34", [ask, "50100234567890"])[1])
        self.assertIn("[PINCODE]", self.mask("34", ["Your PIN code please", "560034"])[1])

    def test_11_no_llm_hears_an_emergency_26(self):
        m = load("26/front_desk_phrasebook.py")
        book = json.loads((next(ROOT.glob("026-*")) / "phrasebook.json").read_text(encoding="utf-8"))
        for heard in ("emergency! please help", "इमर्जेंसी है", "एक्सीडेंट हो गया है", "मेरे पिताजी बेहोश हो गए हैं", "बहुत खून बह रहा है",
                      "விபத்து நடந்தது", "মা অজ্ঞান হয়ে গেছে"):
            self.assertEqual(m.match_keyterms(book, heard)[0], "emergency", heard)
        for heard, phrase in (("खून की रिपोर्ट कहाँ मिलेगी", "reports"), ("वार्ड कहाँ है", "find_ward")):
            self.assertEqual(m.match_keyterms(book, heard)[0], phrase)

    def test_12_amounts_after_of_34(self):
        amounts = lambda text: load("34/archive_calls.py").process_turn(text, set())["amounts"]
        self.assertEqual(amounts("fee of hundred rupees"), [100])
        self.assertEqual(amounts("a loan of lakh rupees"), [100000])
        self.assertEqual(amounts("a couple of hundred rupees"), [])


class AnswersReview(Blocker):
    def test_18_a_reply_left_in_english_is_not_announced(self):
        m = load("18/make_announcements.py")
        self.assertFalse(m.in_script_of("train number 1 2 6 2 8, Karnataka Express, is arriving on platform number 5.", "kn-IN"))
        self.assertTrue(m.in_script_of("ರೈಲು ಸಂಖ್ಯೆ 1 2 6 2 8, Karnataka, ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ ಸಂಖ್ಯೆ 5 ಕ್ಕೆ ಆಗಮಿಸುತ್ತಿದೆ", "kn-IN"))
        for language, word in (("hi-IN", "गाड़ी"), ("mr-IN", "गाडी"), ("ta-IN", "வண்டி"), ("te-IN", "రైలు"), ("ml-IN", "ട്രെയിൻ"),
                               ("bn-IN", "ট্রেন"), ("gu-IN", "ટ્રેન"), ("pa-IN", "ਗੱਡੀ"), ("en-IN", "train")):
            self.assertTrue(m.in_script_of(word, language), language)
        self.assertEqual(m.tidy("train number 1 2 6 2 8, ಕರ್ನಾಟಕ", "12628", "ರೈಲು ಸಂಖ್ಯೆ"), "ರೈಲು ಸಂಖ್ಯೆ 1 2 6 2 8, ಕರ್ನಾಟಕ")

    """Everyday sentences for cookbooks 18, 21, 27, 37, 42, 43, 44 and 62."""

    def folder(self, number):
        return next(ROOT.glob(f"{int(number):03}-*"))

    # ---- 44: yes, no, or ask again
    def yes_no(self, want, *lines):
        m = load("44/fill_form.py")
        for text in lines:
            with self.subTest(text):
                self.assertIs(m.parse_yes_no(text), want)

    def test_44_na_in_the_middle_is_a_no(self):
        self.yes_no(False, "जी बेटा, कोई पेंशन ना मिलत है।", "जी, पेंशन ना मिलती है", "जी खाता ना है", "जी, मेरा खाता न है",
                    "जी बेटा, ना", "सही ना है", "ठीक ना है", "जी, और कोई नहीं", "और कोई नहीं मिलती", "मुझे याद है, नहीं मिलती")

    def test_44_dialect_no(self):
        self.yes_no(False, "नाहीं", "नाहीं बेटा", "नइखे", "खाता नइखे", "जी, पेंशन नइखे मिलत", "नाय", "nahi",
                    "हमका कौनो पेंशन नाहीं मिलत")

    def test_44_doubtful_is_asked_again(self):
        self.yes_no(None, "हाँ, पेंशन ना मिलती", "हाँ न", "हमका नाहीं मालूम", "मालूम नइखे", "याद ना है", "समझ में नहीं आया", "का पता",
                    "हो सकता है", "खाता बा ना", "मिलती है ना", "विधवा पेंशन मिलती है, और कुछ नहीं", "ठीक कर दीजिए")

    def test_44_control_everyday_yes_and_no(self):
        self.yes_no(True, "हाँ", "हाँ जी", "जी", "जी हाँ", "हाँ है", "हाँ, खाता है", "ठीक है", "सही है", "बिल्कुल", "जी, सही है")
        self.yes_no(False, "नहीं", "जी नहीं", "नहीं जी", "ना", "ना जी", "जी ना", "नहीं है ना", "नहीं, सही नहीं है", "नहीं, बहत्तर साल")

    def test_44_yes_with_a_tag(self):
        self.yes_no(True, "हाँ ना", "जी है ना", "ठीक है ना", "जी, खाता है ना", "हाँ है ना बेटा")

    def test_44_an_option_after_a_no_is_still_an_answer(self):
        m = load("44/fill_form.py")
        form = m.load_form(self.folder("44") / "pension_form.json")
        form["fields"] = [f for f in form["fields"] if f["id"] == "gender"]
        write_silence(self.tmp / "said.wav", m.RATE)
        voice = types.SimpleNamespace(say=lambda text: (self.tmp / "said.wav", True))
        for text, value in (("औरत हूँ ना", "Female"), ("नहीं बेटा, औरत हूँ", "Female"), ("महिला", "Female"), ("महिला नहीं", None), ("ना महिला", None)):
            person = {"id": "p", "turns": [text, text]}
            for n in (1, 2):
                write_silence(self.tmp / "p" / f"turn_{n}.wav", m.RATE)
            stats = {"prisma_seconds": 0}
            with mock.patch.object(m, "transcribe", lambda *a: text):
                result = quiet(m.fill_one, form, person, self.tmp, voice, "key", 1, stats)
            self.assertEqual(result["answers"]["gender"]["value"], value, text)

    # ---- 21: names
    def named(self, text):
        members = json.loads((self.folder("21") / "team.json").read_text(encoding="utf-8"))["members"]
        turns = [{"speaker_id": s, "text": t, "start": s, "end": s + 1} for s, t in ((1, text), (2, "ठीक है"), (3, "ok"))]
        return load("21/hybrid_transcript.py").name_speakers(turns, members)[0].get(1)

    def test_21_more_ways_to_introduce_yourself(self):
        for text, name in (("मैं Imran और Hyderabad office से join कर रहा हूँ।", "Imran"), ("मैं Kavya और मुझे sync पर बोलना है", "Kavya"),
                           ("Main Kavya aur main Pune se hoon", "Kavya"), ("Kavya from Pune here", "Kavya"),
                           ("मैं यहाँ Pune से Kavya", "Kavya"), ("मैं Priya और Arjun मेरे साथ हैं", "Priya")):
            with self.subTest(text):
                self.assertEqual(self.named(text), name)

    def test_21_talking_about_someone_is_not_an_introduction(self):
        for text in ("मैं Kavya और Imran को भेज दूँगा", "मैं कल से Kavya के साथ काम करूँगा", "Kavya, मैं numbers share करता हूँ।", "Is Kavya here?"):
            with self.subTest(text):
                self.assertIsNone(self.named(text))

    # ---- 42: product search
    def searched(self, wanted):
        m = load("42/search_by_voice.py")
        cat = m.load_catalogue(self.folder("42") / "catalogue.json")
        keys = m.product_keys(cat)
        for ids, texts in wanted.items():
            for text in texts:
                with self.subTest(text):
                    self.assertEqual(" ".join(sorted(m.find(text, cat, keys)["products"])), ids)

    def test_42_polite_words_do_not_hide_the_product(self):
        self.searched({"atta-gharonda": ["आटा दे दो", "आटा लाओ", "आटे का पैकेट", "भैया आटा है क्या"],
                       "rice-kesarbagh": ["हमको चावल चाहिए", "can I get some rice"], "oil-rasoiraja": ["तेल की बोतल"],
                       "milk-dailydhaara": ["भैया दूध दे दीजिए", "I would like milk"],
                       "sugar-safedmoti": ["चीनी दे दीजिए", "give me sugar"],
                       "biscuit-biskootking": ["बिस्कुट", "बिस्किट", "biscuit", "biscuits"]})

    def test_42_the_main_word_decides(self):
        self.searched({"": ["आलू", "aloo", "नीम"], "bhujia-kripalu": ["भुजिया", "आलू भुजिया"],
                       "masala-zaykedar-chhole masala-zaykedar-garam": ["मसाला", "मसाले"], "haldi-navratna": ["हल्दी"]})

    def test_42_control_brands_and_things_not_sold(self):
        self.searched({"": ["Colgate", "मोबाइल का चार्जर", "Colgate toothpaste", "टमाटर"], "atta-gharonda": ["गरौंदा आटा"],
                       "ghee-shuddhika": ["शुद्धिका घी"], "chips-krunchoo-masala chips-krunchoo-salted": ["क्रंचू"],
                       "biscuit-biskootking": ["बिस्कूट किंग बिस्कुट"]})

    # ---- 43: which dish is nudged
    def nudged(self, wanted):
        m = load("43/take_orders.py")
        for text, dishes in wanted.items():
            cart = m.Cart(m.load_restaurant(self.folder("43") / "restaurant.json"), "1")
            cart.turn = 1
            hint, tool = m.nudge(cart, text, [])
            with self.subTest(text):
                self.assertEqual({i for i in cart.menu if tool == "add_item" and i in hint}, set(dishes.split()))

    def test_43_cooking_wishes_do_not_refuse_the_dish(self):
        self.nudged({"एक पनीर टिक्का, मिर्च कम कर दीजिए": "paneer_tikka", "एक पनीर टिक्का, प्याज़ मत डालिए": "paneer_tikka",
                     "दो चिकन बिरयानी, तीखा कम करना": "chicken_biryani", "रायता नहीं, गुलाब जामुन दीजिए": "gulab_jamun",
                     "एक पनीर टिक्का दीजिए और रायता हटा दीजिए": "paneer_tikka"})

    def test_43_a_refused_dish_is_not_forced(self):
        self.nudged(dict.fromkeys(("चिकन बिरयानी छोड़ दीजिए", "चिकन बिरयानी घटा दीजिए", "पनीर टिक्का और रायता हटा दीजिए",
                                   "पनीर टिक्का, वो हटा दीजिए", "रायता ना भेजें"), ""))

    def test_43_control_plain_orders(self):
        self.nudged({"एक पनीर टिक्का दीजिए": "paneer_tikka", "दो चिकन बिरयानी और एक रायता": "chicken_biryani raita",
                     "गुलाब जामुन नहीं चाहिए": "", "एक चिकन बिरयानी दे दो ना": "chicken_biryani"})

    # ---- 62: amounts
    def amounts(self, wanted):
        m, field = load("62/make_credit_memo.py"), {"id": "x", "label": "x", "type": "money", "cues": []}
        for note, value in wanted.items():
            with self.subTest(note):
                self.assertEqual(m.read_money(field, [field], note, (0, len(note)), m.number_runs(note)).get("value"), value)

    def test_62_thousands_after_lakh_add_up(self):
        self.amounts({"2 lakh 5000": 205_000, "3 lakh 7500": 307_500, "Net profit 4 lakh 8000 hai": 408_000})

    def test_62_things_are_not_money(self):
        self.amounts({"25 lakh ek machine ke liye chahiye": 2_500_000, "25 lakh 2 gaadi ke liye": 2_500_000,
                      "पच्चीस लाख 2 मशीनों के लिए": 2_500_000, "85 lakh 30 employees": 8_500_000, "60 lakh 3 varshon ke liye": 6_000_000,
                      "25 lakh 2 nayi machine ke liye": 2_500_000, "4 crore 2025 mein": None, "60 lakh 3": None})

    def test_62_control_everyday_amounts(self):
        self.amounts({"4.2 crore": 42_000_000, "2 lakh 50 hazaar 500": 250_500, "साढ़े तीन करोड़": 35_000_000, "12 L": 1_200_000,
                      "5 lakh 25,000": 525_000, "60 lakh": 6_000_000, "18 lakh hai": 1_800_000, "40-45 lakh": None, "42": None})

    # ---- 18: platforms with a letter
    def held(self, language, line, new="7A", old="3"):
        m, folder = load("18/make_announcements.py"), self.folder("18")
        station, feed = (json.loads((folder / f).read_text(encoding="utf-8")) for f in ("station.json", "train_status.json"))
        train = {**feed["trains"][2], "platform": new, "old_platform": old}
        template = station["templates"]["platform_change"]
        words = {**station["number_words"][language], "train_no": [station["train_number_words"][language] + " #"]}
        line = f"{station['train_number_words'][language]} 1 6 5 2 6, {line}"
        return bool(m.problem(line, m.body_text(template, train), template, train, words))

    def test_18_platform_letters_in_any_spelling(self):
        for said in ("7A", "7 A", "7-A", "7ए", "7 ए"):
            self.assertFalse(self.held("hi-IN", f"प्लेटफॉर्म 3 के बजाय {said} से रवाना होगी।"), said)
        for said in ("7ಎ", "7 ಎ"):
            self.assertFalse(self.held("kn-IN", f"ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ 3 ಬದಲಿಗೆ {said} ರಿಂದ ಹೊರಡಲಿದೆ."), said)
        self.assertFalse(self.held("hi-IN", "प्लेटफॉर्म 3 बी के बजाय 3 ए से रवाना होगी।", "3A", "3B"))

    def test_18_control_a_wrong_letter_or_swap_is_held(self):
        for line in ("प्लेटफॉर्म 3 के बजाय 7बी से रवाना होगी।", "प्लेटफॉर्म 7ए के बजाय 3 से रवाना होगी।", "प्लेटफॉर्म 3 के बजाय 7 से रवाना होगी।"):
            self.assertTrue(self.held("hi-IN", line), line)

    # ---- 37: cricket
    def test_37_one_word_wickets_and_won_hearts(self):
        m = load("37/commentate_match.py")
        match = m.load_match(self.folder("37") / "match.json")
        four = {"batter": "समीर ख़ान", "batter_out": False, "must_say": ["four"]}
        wicket = {"batter": "विकास जोशी", "batter_out": True, "must_say": ["wicket"]}
        for ball, line in ((wicket, "विकास जोशी रनआउट हो गए!"), (wicket, "विकास जोशी क्लीनबोल्ड!"),
                           (four, "समीर ख़ान का चौका, दर्शकों ने दिल जीत लिया!")):
            self.assertFalse(m.check_line(f"<excited> {line}", ball, match, []), line)
        self.assertTrue(m.check_line("<excited> समीर ख़ान का चौका, मैच जीत लिया!", four, match, []))  # control

    # ---- 27: reading
    def test_27_a_nasal_dot_is_a_spelling_slip(self):
        m = load("27/reading_fluency.py")

        def same(one, other):
            return m.align(m.words(one), m.words(other))[0][0] in ("ok", "close")
        for one, other in (("उन्होंने", "उन्होने"), ("बच्चों", "बच्चो"), ("किताबें", "किताबे"), ("पहुँचा", "पहुचा"), ("दुनिया", "दुनियां"),
                           ("क्योंकि", "क्यूंकि")):
            self.assertTrue(same(one, other), one)
        for one, other in (("आँधी", "आधी"), ("कहाँ", "कहा"), ("मैं", "में"), ("बजाकर", "बताकर")):  # control: other words
            self.assertFalse(same(one, other), one)


class KeptWorkReview(Blocker):
    """Cookbooks 2 to 59 again: what an independent reviewer found after the 60 fixes."""
    write, gnani, memo, triage, saved, ad = (getattr(KeptWork, n) for n in ("write", "gnani", "memo", "triage", "saved", "ad"))
    campaign, MEMO = staticmethod(KeptWork.campaign), KeptWork.MEMO

    @staticmethod
    def no_length(path, size=0xFFFFFFFF):
        """Make a WAV look streamed: its header has no real length."""
        data = bytearray(path.read_bytes())
        data[4:8] = data[40:44] = size.to_bytes(4, "little")
        path.write_bytes(bytes(data))

    # 41
    def test_r1_41_batch_advice_works_for_any_length(self):
        m = load("41/transcribe_in_pieces.py")
        for minutes in (30, 64, 120):
            talk = self.tmp / f"talk{minutes}.wav"
            write_silence(talk, 8000, minutes * 60)
            with self.assertRaises(ValueError) as caught:
                m.split_recording(talk, 25, 0.25)
            says = str(caught.exception)
            seconds = int(says.split("-segment_time ")[1].split()[0]) if "-segment_time" in says else minutes * 60
            kbps = int(says.split("-b:a ")[1].split("k")[0])
            self.assertLess(seconds * kbps * 1000 / 8, 10_000_000, says)
            self.assertIn("part0.mp3" if minutes > 40 else "_small.mp3", says)
            talk.unlink()
        big = self.tmp / "talk.mp3"  # not a WAV, so its length isn't known
        big.write_bytes(bytes(11 * 1024 * 1024))
        self.assertIn("-segment_time", m.batch_command(big))

    # 20, 33 and 41
    def test_r5_20_33_41_a_wav_without_a_length_is_measured(self):
        for size in (0xFFFFFFFF, 0):
            short = self.tmp / "short.wav"
            write_silence(short, 8000, 3)
            self.no_length(short, size)
            for script in ("20/live_call_captions.py", "33/monitor_compliance.py"):
                rate, sides = load(script).read_channels(short, ["Agent"])
                self.assertEqual((rate, len(sides["Agent"])), (8000, 48000))
            self.assertEqual(len(load("41/transcribe_in_pieces.py").read_wav(short)[1]), 24000)
            self.assertEqual(load("11/brand_voice_campaign.py").seconds(short), 3)
        long = self.tmp / "long.wav"
        write_silence(long, 8000, 16 * 60)
        self.no_length(long)
        for script in ("20/live_call_captions.py", "33/monitor_compliance.py"):
            with self.assertRaisesRegex(ValueError, "16.0 minutes"):
                load(script).read_channels(long, ["Agent"])

    def test_r2_20_33_a_cut_short_run_never_replaces_a_whole_one(self):
        short = self.tmp / "short.wav"
        write_silence(short, 8000, 1)
        for script, call, command, note in (("20/live_call_captions.py", "caption_call", "caption", "call_notes"),
                                            ("33/monitor_compliance.py", "monitor_call", "monitor", "compliance_report")):
            m, out = load(script), self.tmp / command
            options = ["--audio", short, "--no-browser", "--out", out] + (["--no-spoken"] if command == "monitor" else [])

            def heard(text, cut):
                async def streamed(sides, rate, headers, board, silence_ms):
                    item = {"call_time_s": 1.0, "speaker": "Agent", "text": text, "delay_s": 1.0, "flags": []}
                    (board.items if hasattr(board, "items") else board.captions).append(item)
                    if cut:
                        raise ValueError("Prisma closed the Agent stream")
                    return [1.0]
                return {call: streamed}
            read = lambda name: (out / name).read_text(encoding="utf-8")
            self.start(m, command, *options, **heard("पहली", False))
            with self.assertRaises(ValueError):
                self.start(m, command, *options, **heard("आधी", True))
            for name in ("captions.jsonl", f"{note}.md"):
                self.assertIn("पहली", read(name))
            for name in ("captions_cut_short.jsonl", f"{note}_cut_short.md"):
                self.assertIn("आधी", read(name))
            with open(out / f"{note}.md", "a", encoding="utf-8") as f:
                f.write("my own note\n")
            self.start(m, command, *options, **heard("दूसरी", False))  # the next whole call
            self.assertIn("दूसरी", read("captions.jsonl"))
            self.assertEqual(list(out.glob("*_cut_short*")), [])
            kept = "".join(p.read_text(encoding="utf-8") for p in out.glob("earlier_*/*"))
            for words in ("पहली", "आधी", "my own note"):
                self.assertIn(words, kept)

    def test_r2_41_a_corrected_transcript_is_kept(self):
        m, out = load("41/transcribe_in_pieces.py"), self.tmp / "out"

        def fake(pieces, *args, **kwargs):
            for p in pieces:
                p.update(text="नमस्ते", back_s=1.0)
            return 1.0
        for _ in range(2):
            self.start(m, "transcribe", "--out", out, transcribe_pieces=fake)
            (out / "transcript.txt").write_text("my correction", encoding="utf-8")
        self.assertIn("my correction", [p.read_text(encoding="utf-8") for p in out.glob("earlier_*/transcript.txt")])

    # 53
    def test_r2_53_yesterdays_standup_is_kept(self):
        m, folder = load("53/app.py"), self.tmp / "out/dry-run/standup"
        run = lambda: self.gnani(m, {"decisions": [], "blockers": [], "tasks": [], "people": []})
        run()
        (folder / "notes.json").write_text("my edit", encoding="utf-8")
        run()
        self.assertEqual([p.read_text(encoding="utf-8") for p in folder.glob("earlier_*/notes.json")], ["my edit"])
        self.assertNotEqual((folder / "notes.json").read_text(encoding="utf-8"), "my edit")

    # 56
    def test_r3_56_a_total_row_is_skipped_and_real_errors_stay(self):
        m = load("56/app.py")
        head, good = "order_id,area,customer,payment,cod_amount,slot\n", "4821,HSR,A,COD,850,\n"
        for row in ("Total,,,,2910,\n", ",,,,2910,\n", "Grand Total: 2 orders,,,,2910,\n", "कुल 2,,,,2910,\n"):
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                orders = m.load_manifest(self.write("m.csv", head + good + row))
            self.assertEqual(list(orders), ["4821"], row)
            self.assertIn("line 3", printed.getvalue())
        for rows in (good + "4822,HSR,B,COD,,\n", "Total,,,,2910,\n"):
            with self.assertRaises(m.gnani.GnaniError):
                quiet(m.load_manifest, self.write("m.csv", head + rows))

    def test_r6_r9_56_returned_orders_and_other_spellings(self):
        m = load("56/app.py")
        for status in ("failed", "rescheduled", "returned"):
            event = {"order_id": "1", "status": status, "amount": 100, "payment_mode": "cash", "confidence": 1}
            found = m.route(event, {"1": {"order_id": "1", "payment": "COD", "cod_amount": "850"}})
            self.assertEqual([(i["type"], i["route_to"]) for i in found],
                             [("amount_mismatch", "finance"), ("not_delivered", "customer_support")], status)

        def read(payment, due):
            orders = quiet(m.load_manifest, self.write("m.csv", f'order_id,area,payment,cod_amount\n1,HSR,"{payment}",{due}\n'))
            return m.payment_type(orders["1"]["payment"], orders["1"]["cod_amount"])
        for payment in ("Cash on Delivery (COD)", "COD", "C.O.D.", "cash/UPI", "UPI on delivery", "Pay on Delivery", "कैश ऑन डिलीवरी"):
            self.assertEqual(read(payment, 850), "cod", payment)
        for payment in ("Prepaid (UPI)", "Online", "Paid Online", "UPI", "Card", "Credit Card", "Pre-paid", "Net Banking"):
            self.assertEqual(read(payment, 0), "prepaid", payment)
        for payment, due in (("UPI", 850), ("Card", 850), ("not paid", 0), ("Unpaid", 0), ("partly paid", 0), ("Paid / COD", 0),
                             ("credit", 0), ("cheque", 0), ("", 0)):
            self.assertIsNone(read(payment, due), payment)

    # 59
    def test_r4_59_answers_of_the_old_version_are_asked_again(self):
        self.triage()
        path = self.tmp / "out/evon_triage.json"
        old = json.loads(path.read_text(encoding="utf-8"))
        for answer in old.values():
            answer.pop("asked_with", None)
        path.write_text(json.dumps(old), encoding="utf-8")
        self.start(load("59/triage_complaints.py"), "--no-llm", "--replay", path, "--out", self.tmp / "replayed")  # free, as before
        self.triage()
        self.assertEqual("".join(self.asked), "23456")
        self.triage()
        self.assertEqual(self.asked, [])

    def test_r4_59_what_a_reviewer_wrote_is_kept(self):
        self.triage()
        pack = self.tmp / "out/review_pack.md"
        self.triage()
        self.assertEqual(list(pack.parent.glob("review_pack_*")), [])  # nothing changed, so nothing piles up
        pack.write_text(pack.read_text(encoding="utf-8") + "name Asha", encoding="utf-8")
        self.triage()
        self.assertIn("name Asha", "".join(p.read_text(encoding="utf-8") for p in pack.parent.glob("review_pack_*")))
        self.assertNotIn("name Asha", pack.read_text(encoding="utf-8"))

    # 52
    def test_r7_52_switching_contacts_files_loses_no_edits(self):
        sheet = self.tmp / "out/dry-run/crm/contacts.csv"
        a = ("--contacts", self.write("a.csv", "name,company,email\nAsha Rao,Tarang,a@example.com\nMohan,Nila,\nRahul Jain,A,ra@example.com\nVikram,V,\n"))
        b = ("--contacts", self.write("b.csv", "name,company,email\nAsha Rao,Tarang,a@example.com\nBela,B,\nRahul Jain,B,rb@example.com\n"))
        by = lambda rows: {(r["name"], r["company"]): r["email"] for r in rows}
        self.memo("Ravi", *a)
        text = sheet.read_text(encoding="utf-8-sig").replace("Mohan,Nila,", "Mohan,Nila,mohan@example.com").replace("ra@", "new.ra@")
        sheet.write_text("".join(line for line in text.splitlines(True) if "Vikram" not in line), encoding="utf-8-sig")
        rows = by(self.memo("Mohan", *b))  # the memo adds a Mohan while the other file is in use
        self.assertEqual(rows["Rahul Jain", "B"], "rb@example.com")
        self.assertIn("Mohan", self.printed)
        self.assertIn(("Ravi", ""), rows)
        rows = self.memo("Ravi", *a)
        self.assertEqual(by(rows), {("Asha Rao", "Tarang"): "a@example.com", ("Mohan", "Nila"): "mohan@example.com",
                                    ("Rahul Jain", "A"): "new.ra@example.com", ("Ravi", ""): ""})
        self.assertEqual(len(rows), 4)
        a[1].write_text("name,company,email\nAsha Rao,Tarang,a@example.com\n", encoding="utf-8")  # now they really are deleted
        self.assertEqual([r["name"] for r in self.memo("Ravi", *a)], ["Asha Rao", "Ravi"])

    def test_r7_52_a_run_stopped_while_switching_loses_no_edits(self):
        m, sheet = load("52/app.py"), self.tmp / "out/dry-run/crm/contacts.csv"
        a = ("--contacts", self.write("a.csv", "name,company,email\nMohan,Nila,\n"))
        b = ("--contacts", self.write("b.csv", "name,company,email\nBela,B,\n"))
        for stop_at in ("contacts.csv", "contacts_last_run.json"):
            for back in (a, b):
                shutil.rmtree(self.tmp / "out", ignore_errors=True)
                self.memo("Ravi", *a)
                sheet.write_text(sheet.read_text(encoding="utf-8-sig").replace("Mohan,Nila,", "Mohan,Nila,m@example.com"), encoding="utf-8-sig")
                real, seen = Path.replace, []

                def stops(path, target):
                    seen.append(Path(target).name)
                    if seen[-1] == stop_at and (stop_at == "contacts.csv" or len(seen) == 3):
                        raise KeyboardInterrupt
                    return real(path, target)
                with mock.patch.object(Path, "replace", stops), contextlib.suppress(KeyboardInterrupt, SystemExit):
                    self.memo("Ravi", *b)
                self.assertEqual(seen[-1], stop_at)
                self.memo("Ravi", *back)
                rows = self.memo("Ravi", *a)
                self.assertEqual([(r["name"], r["email"]) for r in rows if r["name"] == "Mohan"], [("Mohan", "m@example.com")])

    # 11
    def test_r8_11_a_line_and_its_translation_changed_together_in_an_old_folder(self):
        self.ad(self.campaign("पचास ग्राम मुफ़्त"))
        self.ad(self.campaign("पचास ग्राम मुफ़्त"), reject=["வணக்கம்।।"])
        saved = self.tmp / "out/translations.json"
        (self.tmp / "out/translation_sources.json").unlink(missing_ok=True)
        data = json.loads(saved.read_text(encoding="utf-8"))
        data["ta-IN"]["offer"] = "என் புதிய வரி"
        saved.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        status = self.ad(self.campaign("सौ ग्राम मुफ़्त"))
        self.assertEqual(status["ta-IN", "offer"], "ok")
        self.assertIn("source line changed", status["bn-IN", "offer"])  # this one was not changed
        self.assertEqual(self.ad(self.campaign("सौ ग्राम मुफ़्त"))["ta-IN", "offer"], "ok, reused")

    def test_r8_11_a_translation_that_was_already_old_is_flagged(self):
        self.ad(self.campaign("पचास ग्राम मुफ़्त"))
        out = self.tmp / "out"
        log = out / "usage_log.jsonl"
        rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
        for row in rows:  # the old version, run again after the offer changed: it kept the old translations
            if (row["language"], row["key"]) == ("hi-IN", "offer"):
                row["text"] = "सौ ग्राम मुफ़्त"
        with open(log, "a", encoding="utf-8") as f:
            f.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
        (out / "translation_sources.json").unlink(missing_ok=True)
        self.assertIn("source line changed", self.ad(self.campaign("सौ ग्राम मुफ़्त"))["ta-IN", "offer"])

    # 32
    def test_r10_32_a_copied_playlist_stays(self):
        m, out = load("32/make_talking_book.py"), self.tmp / "book"

        def book(*titles):
            blocks = [{"id": f"b{n}", "kind": "heading", "level": 2, "text": t} for n, t in enumerate(titles)]
            self.start(m, "render", "--spoken", self.write("book/spoken.json", {"title": "T", "language": "hi-IN", "blocks": blocks}))
        book("8.1 बल", "8.2 दाब")
        shutil.copy(out / "sections/02_8-2.m3u8", out / "sections/99_revision.m3u8")
        book("9.1 भार")
        self.assertEqual(sorted(p.name for p in (out / "sections").iterdir()), ["01_9-1.m3u8", "99_revision.m3u8"])

    def test_r10_32_a_teachers_corrections_are_kept(self):
        m, book = load("32/make_talking_book.py"), self.tmp / "book"
        for _ in range(2):
            self.start(m, "prepare", "--out", book)
        self.assertEqual(len(list(book.iterdir())), 1)
        (book / "spoken.json").write_text("my corrections", encoding="utf-8")
        self.start(m, "prepare", "--out", book)
        self.assertEqual([p.read_text(encoding="utf-8") for p in book.glob("spoken_*.json")], ["my corrections"])

    # 15
    def test_r11_15_the_last_saved_script_wins(self):
        m = load("15/make_bulletin.py")
        story = {"id": "s", "body": "Story.", "voicer": False}
        script = lambda text: {"place": "पुणे", "headline": "ख", "lead": text * 200, "voicer": "", "wire": m.wire_copy(story)}
        at = lambda n: {**story, "targets": {"lead": n}}
        old, fixed = script("क"), script("ग")
        scripts = {m.wire_key(at(196)): old, m.wire_key(at(210)): fixed}
        for target in (199, 196):  # 196: the older script was written for exactly this length
            self.assertEqual(m.reuse_scripts([at(target)], scripts), {"s": fixed}, target)
        self.assertEqual(m.reuse_scripts([at(210)], scripts), {})  # its own key: main() uses it as it is
        self.assertEqual(m.reuse_scripts([at(400)], scripts), {})  # far too short now: written again


class DosesReview(Blocker):
    def test_13_the_languages_own_digits_become_0_to_9(self):
        m = load("13/make_discharge_pack.py")
        reply = types.SimpleNamespace(usage=None, choices=[types.SimpleNamespace(message=types.SimpleNamespace(
            content=json.dumps({"a": "Metformin ৫০০ মিলিগ্রাম, ৩০ দিন", "b": "५ मिनट"})))])
        llm = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=lambda **k: reply)))
        with mock.patch.dict(os.environ, {"LLM_MODEL": "x"}):
            got = m.ask_evon(llm, {"a": "Metformin 500 mg, 30 days", "b": "5 minutes"}, "bn-IN", {"calls": 0, "tokens": 0})
        self.assertEqual(got, {"a": "Metformin 500 মিলিগ্রাম, 30 দিন", "b": "5 मिनट"})

    """Cookbook 13: ordinary discharge sentences in ten languages pass, and the same ones with two numbers swapped don't."""

    LANGUAGES = "hi mr bn ta te kn ml gu pa".split()
    # The English line, then Hindi, Marathi, Bengali, Tamil, Telugu, Kannada, Malayalam, Gujarati and Punjabi.
    LINES = """
Take 2 tablets 3 times a day for 5 days.
2 गोलियाँ दिन में 3 बार, 5 दिन तक लें।
2 गोळ्या दिवसातून 3 वेळा, 5 दिवस घ्या.
2টি ট্যাবলেট দিনে 3 বার, 5 দিন খান।
2 மாத்திரைகளை ஒரு நாளைக்கு 3 முறை, 5 நாட்களுக்கு எடுத்துக்கொள்ளுங்கள்.
2 మాత్రలు రోజుకు 3 సార్లు, 5 రోజుల పాటు వేసుకోండి.
2 ಮಾತ್ರೆಗಳನ್ನು ದಿನಕ್ಕೆ 3 ಬಾರಿ, 5 ದಿನಗಳವರೆಗೆ ತೆಗೆದುಕೊಳ್ಳಿ.
2 ഗുളികകൾ ദിവസം 3 തവണ, 5 ദിവസത്തേക്ക് കഴിക്കുക.
2 ગોળીઓ દિવસમાં 3 વખત, 5 દિવસ સુધી લો.
2 ਗੋਲੀਆਂ ਦਿਨ ਵਿੱਚ 3 ਵਾਰ, 5 ਦਿਨਾਂ ਤੱਕ ਲਓ।

Take 5 ml of syrup 3 times a day for 7 days.
5 मि.ली. सिरप दिन में 3 बार, 7 दिन तक लें।
5 मि.ली. सिरप दिवसातून 3 वेळा, 7 दिवस घ्या.
5 মি.লি. সিরাপ দিনে 3 বার, 7 দিন ধরে খান।
5 மி.லி. சிரப்பை ஒரு நாளைக்கு 3 தடவை, 7 நாட்கள் குடியுங்கள்.
5 మి.లీ. సిరప్ రోజుకు 3 సార్లు, 7 రోజులు తాగండి.
5 ಮಿ.ಲೀ. ಸಿರಪ್ ದಿನಕ್ಕೆ 3 ಸಲ, 7 ದಿನ ಕುಡಿಯಿರಿ.
5 മി.ലി. സിറപ്പ് ദിവസം 3 പ്രാവശ്യം, 7 ദിവസം കുടിക്കുക.
5 મિ.લી. સિરપ દિવસમાં 3 વાર, 7 દિવસ લો.
5 ਮਿ.ਲੀ. ਸਿਰਪ ਦਿਨ ਵਿੱਚ 3 ਵਾਰ, 7 ਦਿਨ ਲਓ।

Take 10 units of insulin in the morning and 6 units at night.
सुबह 10 यूनिट इंसुलिन और रात को 6 यूनिट लें।
सकाळी 10 युनिट इन्सुलिन आणि रात्री 6 युनिट घ्या.
সকালে 10 ইউনিট ইনসুলিন এবং রাতে 6 ইউনিট নিন।
காலையில் 10 யூனிட் இன்சுலின், இரவில் 6 யூனிட் எடுத்துக்கொள்ளுங்கள்.
పొద్దున 10 యూనిట్ల ఇన్సులిన్, రాత్రి 6 యూనిట్లు తీసుకోండి.
ಬೆಳಿಗ್ಗೆ 10 ಯೂನಿಟ್ ಇನ್ಸುಲಿನ್ ಮತ್ತು ರಾತ್ರಿ 6 ಯೂನಿಟ್ ತೆಗೆದುಕೊಳ್ಳಿ.
രാവിലെ 10 യൂണിറ്റ് ഇൻസുലിനും രാത്രി 6 യൂണിറ്റും എടുക്കുക.
સવારે 10 યુનિટ ઇન્સ્યુલિન અને રાત્રે 6 યુનિટ લો.
ਸਵੇਰੇ 10 ਯੂਨਿਟ ਇਨਸੁਲਿਨ ਅਤੇ ਰਾਤ ਨੂੰ 6 ਯੂਨਿਟ ਲਓ।

Put 2 drops in each eye 4 times a day for 10 days.
हर आँख में 2 बूँदें दिन में 4 बार, 10 दिन तक डालें।
प्रत्येक डोळ्यात 2 थेंब दिवसातून 4 वेळा, 10 दिवस टाका.
প্রতি চোখে 2 ফোঁটা করে দিনে 4 বার, 10 দিন দিন।
ஒவ்வொரு கண்ணிலும் 2 சொட்டுகள், நாளுக்கு 4 முறை, 10 நாட்கள் விடுங்கள்.
ప్రతి కంటిలో 2 చుక్కలు రోజుకు 4 సార్లు, 10 రోజులు వేయండి.
ಪ್ರತಿ ಕಣ್ಣಿಗೆ 2 ಹನಿಗಳನ್ನು ದಿನಕ್ಕೆ 4 ಬಾರಿ, 10 ದಿನ ಹಾಕಿ.
ഓരോ കണ്ണിലും 2 തുള്ളി വീതം ദിവസം 4 തവണ, 10 ദിവസം ഒഴിക്കുക.
દરેક આંખમાં 2 ટીપાં દિવસમાં 4 વખત, 10 દિવસ નાખો.
ਹਰ ਅੱਖ ਵਿੱਚ 2 ਬੂੰਦਾਂ ਦਿਨ ਵਿੱਚ 4 ਵਾਰ, 10 ਦਿਨ ਪਾਓ।

Take 2 puffs every 6 hours.
हर 6 घंटे में 2 पफ लें।
दर 6 तासांनी 2 पफ घ्या.
প্রতি 6 ঘণ্টায় 2 পাফ নিন।
6 மணி நேரத்திற்கு ஒருமுறை 2 பஃப் எடுங்கள்.
ప్రతి 6 గంటలకు 2 పఫ్‌లు తీసుకోండి.
ಪ್ರತಿ 6 ಗಂಟೆಗಳಿಗೊಮ್ಮೆ 2 ಪಫ್ ತೆಗೆದುಕೊಳ್ಳಿ.
ഓരോ 6 മണിക്കൂറിലും 2 പഫ് എടുക്കുക.
દર 6 કલાકે 2 પફ લો.
ਹਰ 6 ਘੰਟਿਆਂ ਬਾਅਦ 2 ਪਫ ਲਓ।

Shake the 250 mg/5 ml syrup and give 10 ml.
250 मि.ग्रा./5 मि.ली. सिरप को हिलाएँ और 10 मि.ली. दें।
250 मि.ग्रॅ./5 मि.ली. सिरप हलवा आणि 10 मि.ली. द्या.
250 মি.গ্রা./5 মি.লি. সিরাপ ঝাঁকিয়ে 10 মি.লি. দিন।
250 மி.கி./5 மி.லி. சிரப்பை குலுக்கி 10 மி.லி. கொடுங்கள்.
250 మి.గ్రా./5 మి.లీ. సిరప్‌ను కదిపి 10 మి.లీ. ఇవ్వండి.
250 ಮಿ.ಗ್ರಾಂ./5 ಮಿ.ಲೀ. ಸಿರಪ್ ಅಲುಗಾಡಿಸಿ 10 ಮಿ.ಲೀ. ಕೊಡಿ.
250 മി.ഗ്രാം./5 മി.ലി. സിറപ്പ് കുലുക്കി 10 മി.ലി. കൊടുക്കുക.
250 મિ.ગ્રા./5 મિ.લી. સિરપ હલાવીને 10 મિ.લી. આપો.
250 ਮਿ.ਗ੍ਰਾ./5 ਮਿ.ਲੀ. ਸਿਰਪ ਹਿਲਾ ਕੇ 10 ਮਿ.ਲੀ. ਦਿਓ।

Take 1 tablet of 650 mg every 6 hours if you have fever.
बुखार हो तो हर 6 घंटे में 650 मिलीग्राम की 1 गोली लें।
ताप असल्यास दर 6 तासांनी 650 मिलीग्रॅमची 1 गोळी घ्या.
জ্বর হলে প্রতি 6 ঘণ্টায় 650 মিলিগ্রামের 1টি ট্যাবলেট খান।
காய்ச்சல் இருந்தால் 6 மணி நேரத்திற்கு ஒருமுறை 650 மில்லிகிராம் 1 மாத்திரை எடுங்கள்.
జ్వరం ఉంటే ప్రతి 6 గంటలకు 650 మిల్లీగ్రాముల 1 టాబ్లెట్ వేసుకోండి.
ಜ್ವರ ಇದ್ದರೆ ಪ್ರತಿ 6 ಗಂಟೆಗೆ 650 ಮಿಲಿಗ್ರಾಂನ 1 ಮಾತ್ರೆ ತೆಗೆದುಕೊಳ್ಳಿ.
പനിയുണ്ടെങ്കിൽ ഓരോ 6 മണിക്കൂറിലും 650 മില്ലിഗ്രാമിന്റെ 1 ഗുളിക കഴിക്കുക.
તાવ હોય તો દર 6 કલાકે 650 મિલિગ્રામની 1 ગોળી લો.
ਬੁਖਾਰ ਹੋਵੇ ਤਾਂ ਹਰ 6 ਘੰਟੇ ਬਾਅਦ 650 ਮਿਲੀਗ੍ਰਾਮ ਦੀ 1 ਗੋਲੀ ਲਓ।

Take 500 mg twice a day for 30 days.
500 mg दिन में दो बार, 30 दिनों तक लें।
500 mg दिवसातून दोनदा, 30 दिवसांसाठी घ्या.
500 mg দিনে দুবার, 30 দিন ধরে খান।
500 mg ஒரு நாளைக்கு இருமுறை, 30 நாட்களுக்கு எடுங்கள்.
500 mg రోజుకు రెండుసార్లు, 30 రోజులు తీసుకోండి.
500 mg ದಿನಕ್ಕೆ ಎರಡು ಬಾರಿ, 30 ದಿನ ತೆಗೆದುಕೊಳ್ಳಿ.
500 mg ദിവസം രണ്ടുതവണ, 30 ദിവസം കഴിക്കുക.
500 mg દિવસમાં બે વાર, 30 દિવસ લો.
500 mg ਦਿਨ ਵਿੱਚ ਦੋ ਵਾਰ, 30 ਦਿਨ ਲਓ।

Come for a check-up on 7 December at 11 am.
7 दिसंबर को सुबह 11 बजे जाँच के लिए आएँ।
7 डिसेंबरला सकाळी 11 वाजता तपासणीसाठी या.
7 ডিসেম্বর সকাল 11টায় পরীক্ষার জন্য আসুন।
டிசம்பர் 7 அன்று காலை 11 மணிக்கு பரிசோதனைக்கு வாருங்கள்.
డిసెంబర్ 7న ఉదయం 11 గంటలకు పరీక్షకు రండి.
ಡಿಸೆಂಬರ್ 7 ರಂದು ಬೆಳಿಗ್ಗೆ 11 ಗಂಟೆಗೆ ತಪಾಸಣೆಗೆ ಬನ್ನಿ.
ഡിസംബർ 7-ന് രാവിലെ 11 മണിക്ക് പരിശോധനയ്ക്ക് വരുക.
7 ડિસેમ્બરે સવારે 11 વાગ્યે તપાસ માટે આવો.
7 ਦਸੰਬਰ ਨੂੰ ਸਵੇਰੇ 11 ਵਜੇ ਜਾਂਚ ਲਈ ਆਓ।

Come to the clinic on 7 December, between 10 am and 1 pm.
7 दिसंबर को सुबह 10 बजे से दोपहर 1 बजे के बीच क्लिनिक आएँ।
7 डिसेंबर रोजी सकाळी 10 ते दुपारी 1 वाजेदरम्यान क्लिनिकमध्ये या.
7 ডিসেম্বর সকাল 10টা থেকে দুপুর 1টার মধ্যে ক্লিনিকে আসুন।
டிசம்பர் 7 அன்று காலை 10 மணி முதல் மதியம் 1 மணிக்குள் கிளினிக்குக்கு வாருங்கள்.
డిసెంబర్ 7న ఉదయం 10 నుండి మధ్యాహ్నం 1 గంట మధ్య క్లినిక్‌కు రండి.
ಡಿಸೆಂಬರ್ 7 ರಂದು ಬೆಳಿಗ್ಗೆ 10 ರಿಂದ ಮಧ್ಯಾಹ್ನ 1 ಗಂಟೆಯ ನಡುವೆ ಕ್ಲಿನಿಕ್‌ಗೆ ಬನ್ನಿ.
ഡിസംബർ 7-ന് രാവിലെ 10 മണിക്കും ഉച്ചയ്ക്ക് 1 മണിക്കും ഇടയിൽ ക്ലിനിക്കിൽ വരുക.
7 ડિસેમ્બરે સવારે 10 થી બપોરે 1 વાગ્યાની વચ્ચે ક્લિનિક પર આવો.
7 ਦਸੰਬਰ ਨੂੰ ਸਵੇਰੇ 10 ਵਜੇ ਤੋਂ ਦੁਪਹਿਰ 1 ਵਜੇ ਦੇ ਵਿਚਕਾਰ ਕਲੀਨਿਕ ਆਓ।

The clinic is open from 10 am to 5 pm.
क्लिनिक सुबह 10 बजे से शाम 5 बजे तक खुला है।
क्लिनिक सकाळी 10 ते सायंकाळी 5 वाजेपर्यंत उघडे असते.
ক্লিনিক সকাল 10টা থেকে বিকেল 5টা পর্যন্ত খোলা।
கிளினிக் காலை 10 மணி முதல் மாலை 5 மணி வரை திறந்திருக்கும்.
క్లినిక్ ఉదయం 10 గంటల నుండి సాయంత్రం 5 గంటల వరకు తెరిచి ఉంటుంది.
ಕ್ಲಿನಿಕ್ ಬೆಳಿಗ್ಗೆ 10 ಗಂಟೆಯಿಂದ ಸಂಜೆ 5 ಗಂಟೆಯವರೆಗೆ ತೆರೆದಿರುತ್ತದೆ.
ക്ലിനിക് രാവിലെ 10 മണി മുതൽ വൈകിട്ട് 5 മണി വരെ തുറന്നിരിക്കും.
ક્લિનિક સવારે 10 વાગ્યાથી સાંજે 5 વાગ્યા સુધી ખુલ્લું છે.
ਕਲੀਨਿਕ ਸਵੇਰੇ 10 ਵਜੇ ਤੋਂ ਸ਼ਾਮ 5 ਵਜੇ ਤੱਕ ਖੁੱਲ੍ਹਾ ਹੈ।

Call us if the fever is above 100.4 F for more than 2 days.
अगर बुखार 2 दिन से ज़्यादा 100.4 F से ऊपर रहे तो हमें फ़ोन करें।
ताप 2 दिवसांपेक्षा जास्त काळ 100.4 F च्या वर राहिल्यास फोन करा.
জ্বর 2 দিনের বেশি 100.4 ডিগ্রির উপরে থাকলে ফোন করুন।
காய்ச்சல் 2 நாட்களுக்கு மேல் 100.4 டிகிரிக்கு மேல் இருந்தால் அழையுங்கள்.
జ్వరం 2 రోజుల కంటే ఎక్కువ 100.4 డిగ్రీల పైన ఉంటే ఫోన్ చేయండి.
ಜ್ವರ 2 ದಿನಕ್ಕಿಂತ ಹೆಚ್ಚು 100.4 ಡಿಗ್ರಿಗಿಂತ ಮೇಲಿದ್ದರೆ ಕರೆ ಮಾಡಿ.
പനി 2 ദിവസത്തിൽ കൂടുതൽ 100.4 ഡിഗ്രിക്ക് മുകളിലാണെങ്കിൽ വിളിക്കുക.
તાવ 2 દિવસથી વધુ 100.4 ડિગ્રીથી ઉપર રહે તો ફોન કરો.
ਬੁਖਾਰ 2 ਦਿਨਾਂ ਤੋਂ ਵੱਧ 100.4 ਡਿਗਰੀ ਤੋਂ ਉੱਪਰ ਰਹੇ ਤਾਂ ਫ਼ੋਨ ਕਰੋ।

If your blood sugar is below 70, take 3 spoons of sugar.
अगर शुगर 70 से नीचे हो तो 3 चम्मच चीनी लें।
साखर 70 च्या खाली असेल तर 3 चमचे साखर घ्या.
সুগার 70 এর নিচে হলে 3 চামচ চিনি খান।
சர்க்கரை அளவு 70-க்கு கீழே இருந்தால் 3 ஸ்பூன் சர்க்கரை சாப்பிடுங்கள்.
షుగర్ 70 కంటే తక్కువ ఉంటే 3 చెంచాల చక్కెర తీసుకోండి.
ಸಕ್ಕರೆ ಮಟ್ಟ 70 ಕ್ಕಿಂತ ಕಡಿಮೆ ಇದ್ದರೆ 3 ಚಮಚ ಸಕ್ಕರೆ ತಿನ್ನಿ.
ഷുഗർ 70-ൽ താഴെയാണെങ്കിൽ 3 സ്പൂൺ പഞ്ചസാര കഴിക്കുക.
સુગર 70 થી નીચે હોય તો 3 ચમચી ખાંડ લો.
ਸ਼ੂਗਰ 70 ਤੋਂ ਘੱਟ ਹੋਵੇ ਤਾਂ 3 ਚਮਚ ਖੰਡ ਲਓ।

Keep your blood pressure below 140/90 and check it every 7 days.
बीपी 140/90 से नीचे रखें और हर 7 दिन में जाँचें।
रक्तदाब 140/90 च्या खाली ठेवा आणि दर 7 दिवसांनी तपासा.
রক্তচাপ 140/90 এর নিচে রাখুন এবং প্রতি 7 দিনে মাপুন।
இரத்த அழுத்தத்தை 140/90-க்கு கீழே வைத்து, 7 நாட்களுக்கு ஒருமுறை பாருங்கள்.
బీపీని 140/90 కంటే తక్కువగా ఉంచి, ప్రతి 7 రోజులకు చూసుకోండి.
ರಕ್ತದೊತ್ತಡವನ್ನು 140/90 ಕ್ಕಿಂತ ಕೆಳಗೆ ಇಟ್ಟು, ಪ್ರತಿ 7 ದಿನಗಳಿಗೊಮ್ಮೆ ಪರೀಕ್ಷಿಸಿ.
രക്തസമ്മർദ്ദം 140/90-ൽ താഴെ നിർത്തുക, ഓരോ 7 ദിവസത്തിലും പരിശോധിക്കുക.
બીપી 140/90 થી નીચે રાખો અને દર 7 દિવસે તપાસો.
ਬੀਪੀ 140/90 ਤੋਂ ਹੇਠਾਂ ਰੱਖੋ ਅਤੇ ਹਰ 7 ਦਿਨਾਂ ਬਾਅਦ ਜਾਂਚੋ।

Walk for 20 minutes, 5 days a week.
हफ़्ते में 5 दिन, 20 मिनट टहलें।
आठवड्यातून 5 दिवस, 20 मिनिटे चाला.
সপ্তাহে 5 দিন, 20 মিনিট হাঁটুন।
வாரத்தில் 5 நாட்கள், 20 நிமிடங்கள் நடக்கவும்.
వారానికి 5 రోజులు, 20 నిమిషాలు నడవండి.
ವಾರದಲ್ಲಿ 5 ದಿನ, 20 ನಿಮಿಷ ನಡೆಯಿರಿ.
ആഴ്ചയിൽ 5 ദിവസം, 20 മിനിറ്റ് നടക്കുക.
અઠવાડિયામાં 5 દિવસ, 20 મિનિટ ચાલો.
ਹਫ਼ਤੇ ਵਿੱਚ 5 ਦਿਨ, 20 ਮਿੰਟ ਸੈਰ ਕਰੋ।

Take 10 units before breakfast and 6 units before dinner.
नाश्ते से पहले 10 यूनिट और रात के खाने से पहले 6 यूनिट लें।
नाश्त्यापूर्वी 10 युनिट आणि रात्रीच्या जेवणापूर्वी 6 युनिट घ्या.
সকালের নাস্তার আগে 10 ইউনিট এবং রাতের খাবারের আগে 6 ইউনিট নিন।
காலை உணவுக்கு முன் 10 யூனிட், இரவு உணவுக்கு முன் 6 யூனிட் எடுங்கள்.
అల్పాహారానికి ముందు 10 యూనిట్లు, రాత్రి భోజనానికి ముందు 6 యూనిట్లు తీసుకోండి.
ಉಪಾಹಾರಕ್ಕೆ ಮೊದಲು 10 ಯೂನಿಟ್, ರಾತ್ರಿ ಊಟಕ್ಕೆ ಮೊದಲು 6 ಯೂನಿಟ್ ತೆಗೆದುಕೊಳ್ಳಿ.
പ്രഭാതഭക്ഷണത്തിന് മുമ്പ് 10 യൂണിറ്റും അത്താഴത്തിന് മുമ്പ് 6 യൂണിറ്റും എടുക്കുക.
નાસ્તા પહેલાં 10 યુનિટ અને રાતના જમવા પહેલાં 6 યુનિટ લો.
ਨਾਸ਼ਤੇ ਤੋਂ ਪਹਿਲਾਂ 10 ਯੂਨਿਟ ਅਤੇ ਰਾਤ ਦੇ ਖਾਣੇ ਤੋਂ ਪਹਿਲਾਂ 6 ਯੂਨਿਟ ਲਓ।

Take 2 tablets after lunch and 1 after dinner.
दोपहर के खाने के बाद 2 गोलियाँ और रात के खाने के बाद 1 गोली लें।
दुपारच्या जेवणानंतर 2 गोळ्या आणि रात्रीच्या जेवणानंतर 1 घ्या.
দুপুরের খাবারের পর 2টি বড়ি এবং রাতের খাবারের পর 1টি বড়ি খান।
மதிய உணவுக்குப் பின் 2 மாத்திரைகள், இரவு உணவுக்குப் பின் 1 மாத்திரை எடுங்கள்.
మధ్యాహ్న భోజనం తర్వాత 2 మాత్రలు, రాత్రి భోజనం తర్వాత 1 వేసుకోండి.
ಮಧ್ಯಾಹ್ನದ ಊಟದ ನಂತರ 2 ಮಾತ್ರೆ, ರಾತ್ರಿ ಊಟದ ನಂತರ 1 ಮಾತ್ರೆ ತೆಗೆದುಕೊಳ್ಳಿ.
ഉച്ചഭക്ഷണത്തിന് ശേഷം 2 ഗുളികയും അത്താഴത്തിന് ശേഷം 1 ഗുളികയും കഴിക്കുക.
બપોરના જમ્યા પછી 2 ગોળી અને રાતના જમ્યા પછી 1 ગોળી લો.
ਦੁਪਹਿਰ ਦੇ ਖਾਣੇ ਤੋਂ ਬਾਅਦ 2 ਗੋਲੀਆਂ ਅਤੇ ਰਾਤ ਦੇ ਖਾਣੇ ਤੋਂ ਬਾਅਦ 1 ਗੋਲੀ ਲਓ।

Take 2 tablets at bedtime and 1 in the morning.
सोते समय 2 गोलियाँ और सुबह 1 गोली लें।
झोपताना 2 गोळ्या आणि सकाळी 1 गोळी घ्या.
ঘুমানোর সময় 2টি ট্যাবলেট এবং সকালে 1টি খান।
தூங்கும் முன் 2 மாத்திரைகள், காலையில் 1 மாத்திரை எடுங்கள்.
పడుకునే ముందు 2 మాత్రలు, ఉదయం 1 మాత్ర వేసుకోండి.
ಮಲಗುವ ಮುನ್ನ 2 ಮಾತ್ರೆ, ಬೆಳಗ್ಗೆ 1 ಮಾತ್ರೆ ತೆಗೆದುಕೊಳ್ಳಿ.
ഉറങ്ങുന്നതിന് മുമ്പ് 2 ഗുളികയും രാവിലെ 1 ഗുളികയും കഴിക്കുക.
સૂતી વખતે 2 ગોળી અને સવારે 1 ગોળી લો.
ਸੌਣ ਵੇਲੇ 2 ਗੋਲੀਆਂ ਅਤੇ ਸਵੇਰੇ 1 ਗੋਲੀ ਲਓ।

Take 10 units in the evening and 6 units at night.
शाम को 10 यूनिट और रात को 6 यूनिट लें।
संध्याकाळी 10 युनिट आणि रात्री 6 युनिट घ्या.
সন্ধ্যায় 10 ইউনিট এবং রাতে 6 ইউনিট নিন।
மாலையில் 10 யூனிட், இரவில் 6 யூனிட் எடுங்கள்.
సాయంత్రం 10 యూనిట్లు, రాత్రి 6 యూనిట్లు తీసుకోండి.
ಸಂಜೆ 10 ಯೂನಿಟ್, ರಾತ್ರಿ 6 ಯೂನಿಟ್ ತೆಗೆದುಕೊಳ್ಳಿ.
വൈകുന്നേരം 10 യൂണിറ്റും രാത്രി 6 യൂണിറ്റും എടുക്കുക.
સાંજે 10 યુનિટ અને રાત્રે 6 યુનિટ લો.
ਸ਼ਾਮ ਨੂੰ 10 ਯੂਨਿਟ ਅਤੇ ਰਾਤ ਨੂੰ 6 ਯੂਨਿਟ ਲਓ।

Drink 2 litres of water a day and eat less than 5 grams of salt.
दिन में 2 लीटर पानी पिएँ और 5 ग्राम से कम नमक खाएँ।
दिवसाला 2 लिटर पाणी प्या आणि 5 ग्रॅमपेक्षा कमी मीठ खा.
দিনে 2 লিটার জল পান করুন এবং 5 গ্রামের কম নুন খান।
நாளுக்கு 2 லிட்டர் தண்ணீர் குடித்து, 5 கிராமுக்கு குறைவாக உப்பு சேருங்கள்.
రోజుకు 2 లీటర్ల నీళ్లు తాగి, 5 గ్రాముల కంటే తక్కువ ఉప్పు తినండి.
ದಿನಕ್ಕೆ 2 ಲೀಟರ್ ನೀರು ಕುಡಿಯಿರಿ, 5 ಗ್ರಾಂಗಿಂತ ಕಡಿಮೆ ಉಪ್ಪು ತಿನ್ನಿ.
ദിവസം 2 ലിറ്റർ വെള്ളം കുടിക്കുക, 5 ഗ്രാമിൽ കുറവ് ഉപ്പ് കഴിക്കുക.
દિવસમાં 2 લિટર પાણી પીઓ અને 5 ગ્રામથી ઓછું મીઠું ખાઓ.
ਦਿਨ ਵਿੱਚ 2 ਲੀਟਰ ਪਾਣੀ ਪੀਓ ਅਤੇ 5 ਗ੍ਰਾਮ ਤੋਂ ਘੱਟ ਲੂਣ ਖਾਓ।

Do not lift more than 5 kg for 6 weeks.
6 हफ़्तों तक 5 किलो से ज़्यादा वज़न न उठाएँ।
6 आठवडे 5 किलोपेक्षा जास्त वजन उचलू नका.
6 সপ্তাহ 5 কেজির বেশি ওজন তুলবেন না।
6 வாரங்களுக்கு 5 கிலோவுக்கு மேல் தூக்க வேண்டாம்.
6 వారాల పాటు 5 కిలోల కంటే ఎక్కువ బరువు ఎత్తకండి.
6 ವಾರಗಳ ಕಾಲ 5 ಕೆ.ಜಿ.ಗಿಂತ ಹೆಚ್ಚು ಭಾರ ಎತ್ತಬೇಡಿ.
6 ആഴ്ചത്തേക്ക് 5 കിലോയിൽ കൂടുതൽ ഭാരം ഉയർത്തരുത്.
6 અઠવાડિયાં સુધી 5 કિલોથી વધુ વજન ન ઉપાડો.
6 ਹਫ਼ਤਿਆਂ ਤੱਕ 5 ਕਿਲੋ ਤੋਂ ਵੱਧ ਭਾਰ ਨਾ ਚੁੱਕੋ।

Come back after 2 weeks, on 21 December 2026 at 10:30 am.
2 हफ़्ते बाद, 21 दिसंबर 2026 को सुबह 10:30 बजे फिर आएँ।
2 आठवड्यांनी, 21 डिसेंबर 2026 रोजी सकाळी 10:30 वाजता परत या.
2 সপ্তাহ পরে, 21 ডিসেম্বর 2026 সকাল 10:30টায় আবার আসুন।
2 வாரங்களுக்குப் பிறகு, 2026 டிசம்பர் 21 அன்று காலை 10:30 மணிக்கு வாருங்கள்.
2 వారాల తర్వాత, 2026 డిసెంబర్ 21న ఉదయం 10:30 గంటలకు మళ్లీ రండి.
2 ವಾರಗಳ ನಂತರ, 2026 ಡಿಸೆಂಬರ್ 21 ರಂದು ಬೆಳಿಗ್ಗೆ 10:30 ಕ್ಕೆ ಮತ್ತೆ ಬನ್ನಿ.
2 ആഴ്ചയ്ക്ക് ശേഷം, 2026 ഡിസംബർ 21-ന് രാവിലെ 10:30-ന് വീണ്ടും വരുക.
2 અઠવાડિયાં પછી, 21 ડિસેમ્બર 2026ના રોજ સવારે 10:30 વાગ્યે ફરી આવો.
2 ਹਫ਼ਤੇ ਬਾਅਦ, 21 ਦਸੰਬਰ 2026 ਨੂੰ ਸਵੇਰੇ 10:30 ਵਜੇ ਫਿਰ ਆਓ।

Take 1 capsule a day for 3 months.
रोज़ 1 कैप्सूल, 3 महीने तक लें।
रोज 1 कॅप्सूल, 3 महिने घ्या.
প্রতিদিন 1টি ক্যাপসুল, 3 মাস ধরে খান।
தினமும் 1 கேப்சூல், 3 மாதங்களுக்கு எடுங்கள்.
రోజూ 1 క్యాప్సూల్, 3 నెలల పాటు వేసుకోండి.
ದಿನಕ್ಕೆ 1 ಕ್ಯಾಪ್ಸೂಲ್, 3 ತಿಂಗಳು ತೆಗೆದುಕೊಳ್ಳಿ.
ദിവസവും 1 കാപ്സ്യൂൾ, 3 മാസം കഴിക്കുക.
રોજ 1 કેપ્સ્યુલ, 3 મહિના સુધી લો.
ਰੋਜ਼ 1 ਕੈਪਸੂਲ, 3 ਮਹੀਨੇ ਤੱਕ ਲਓ।

Take 1 tablet a day for 5 to 7 days.
रोज़ 1 गोली, 5 से 7 दिन तक लें।
रोज 1 गोळी, 5 ते 7 दिवस घ्या.
প্রতিদিন 1টি ট্যাবলেট, 5 থেকে 7 দিন খান।
தினமும் 1 மாத்திரை, 5 முதல் 7 நாட்கள் எடுங்கள்.
రోజూ 1 మాత్ర, 5 నుండి 7 రోజులు వేసుకోండి.
ದಿನಕ್ಕೆ 1 ಮಾತ್ರೆ, 5 ರಿಂದ 7 ದಿನ ತೆಗೆದುಕೊಳ್ಳಿ.
ദിവസവും 1 ടാബ്ലെറ്റ്, 5 മുതൽ 7 ദിവസം വരെ കഴിക്കുക.
રોજ 1 ગોળી, 5 થી 7 દિવસ લો.
ਰੋਜ਼ 1 ਗੋਲੀ, 5 ਤੋਂ 7 ਦਿਨ ਲਓ।

Take 50 mcg 30 minutes before breakfast.
नाश्ते से 30 मिनट पहले 50 माइक्रोग्राम लें।
नाश्त्याच्या 30 मिनिटे आधी 50 मायक्रोग्रॅम घ्या.
নাস্তার 30 মিনিট আগে 50 মাইক্রোগ্রাম খান।
காலை உணவுக்கு 30 நிமிடங்களுக்கு முன் 50 மைக்ரோகிராம் எடுங்கள்.
అల్పాహారానికి 30 నిమిషాల ముందు 50 మైక్రోగ్రాములు తీసుకోండి.
ಉಪಾಹಾರಕ್ಕೆ 30 ನಿಮಿಷ ಮೊದಲು 50 ಮೈಕ್ರೋಗ್ರಾಂ ತೆಗೆದುಕೊಳ್ಳಿ.
പ്രഭാതഭക്ഷണത്തിന് 30 മിനിറ്റ് മുമ്പ് 50 മൈക്രോഗ്രാം കഴിക്കുക.
નાસ્તાની 30 મિનિટ પહેલાં 50 માઇક્રોગ્રામ લો.
ਨਾਸ਼ਤੇ ਤੋਂ 30 ਮਿੰਟ ਪਹਿਲਾਂ 50 ਮਾਈਕ੍ਰੋਗ੍ਰਾਮ ਲਓ।

Take 2 teaspoons 3 times a day.
2 छोटे चम्मच दिन में 3 बार लें।
2 लहान चमचे दिवसातून 3 वेळा घ्या.
2 চা চামচ দিনে 3 বার খান।
2 தேக்கரண்டி ஒரு நாளைக்கு 3 முறை குடியுங்கள்.
2 టీస్పూన్లు రోజుకు 3 సార్లు తీసుకోండి.
2 ಟೀಚಮಚ ದಿನಕ್ಕೆ 3 ಬಾರಿ ತೆಗೆದುಕೊಳ್ಳಿ.
2 ടീസ്പൂൺ ദിവസം 3 തവണ കഴിക്കുക.
2 નાની ચમચી દિવસમાં 3 વખત લો.
2 ਛੋਟੇ ਚਮਚ ਦਿਨ ਵਿੱਚ 3 ਵਾਰ ਲਓ।
"""

    @staticmethod
    def swapped(text: str, first: str, second: str) -> str:
        """The text with two numbers in each other's place."""
        return re.sub(r"\d+(?:[.:/]\d+)*", lambda n: {first: second, second: first}.get(n[0], n[0]), text)

    def test_3_13_ordinary_lines_pass_and_swapped_ones_do_not(self):
        m = load("13/make_discharge_pack.py")
        groups = [group.splitlines() for group in self.LINES.strip().split("\n\n")]
        self.assertGreaterEqual(len(groups), 25)
        wrong = []
        for english, *texts in groups:
            self.assertEqual(len(texts), 9, english)
            numbers = list(dict.fromkeys(re.findall(r"\d+(?:[.:/]\d+)*", english)))
            pairs = [(a, b) for i, a in enumerate(numbers) for b in numbers[i + 1:]
                     if "2026" not in (a, b)]  # "2026 December 21" is still the same day
            for language, text in zip(["en"] + self.LANGUAGES, [english] + texts):
                if problem := m.problems({"en": english, "text": text}):
                    wrong.append(f"refused {language}: {text}: {problem}")
                wrong += [f"accepted {language}: {self.swapped(text, *pair)}" for pair in pairs
                          if not m.problems({"en": english, "text": self.swapped(text, *pair)})]
        self.assertEqual(wrong, [], "\n" + "\n".join(wrong))

    def test_3_13_clock_times_dates_and_meals(self):
        m = load("13/make_discharge_pack.py")
        two = "Take 10 units in the evening and 6 units at night."
        clock = "Take 1 tablet at 8 am and 2 tablets at 9 pm."
        for en, text in (("Come on 7 December 2026 at 11 am.", "7 दिसंबर 2026 को सुबह 11 बजे आएँ।"),
                         ("Come on December 7, 2026 at 10 am.", "7 दिसंबर 2026 को सुबह 10 बजे आएँ।"),
                         ("Come on December 7, 2026 at 10 a.m.", "2026 டிசம்பர் 7 அன்று காலை 10 மணிக்கு வாருங்கள்."),
                         ("Take 10 units in the morning and 6 units in the evening.", "सुबह 10 यूनिट और रात को 6 यूनिट लें।"),
                         ("Take 10 units after lunch and 6 units before bed.", "दोपहर के खाने के बाद 10 यूनिट और सोने से पहले 6 यूनिट लें।"),
                         ("Take 10 units before breakfast and 6 units before supper.", "সকালের জলখাবারের আগে 10 ইউনিট, রাতের খাবারের আগে 6 ইউনিট নিন।"),
                         (two, "വൈകിട്ട് 10 യൂണിറ്റുകൾ, രാത്രി 6 യൂണിറ്റുകൾ എടുക്കുക."), (two, "বিকেলে 10 ইউনিট, রাতে 6 ইউনিট নিন।"),
                         (two, "सायंकाळी 10 युनिट आणि रात्री 6 युनिट घ्या."), (clock, "सुबह 8 बजे 1 गोली और रात 9 बजे 2 गोली लें।"),
                         ("Take 10 units at 8 am and 6 at 9 pm.", "सुबह 8 बजे 10 यूनिट और रात 9 बजे 6 यूनिट लें।"),
                         ("Take 10 units before breakfast, 8 before lunch and 6 before dinner.",
                          "नाश्ते से पहले 10, दोपहर के खाने से पहले 8 और रात के खाने से पहले 6 यूनिट लें।"),
                         ("Drink 200 ml of juice and lie down for 10 minutes.", "200 मि. ली. जूस पिएँ और 10 मिनट लेटें।"),
                         ("The course is 6 months, including 2 months in hospital.", "कोर्स 6 महीने का है, जिसमें 2 महीने अस्पताल के शामिल हैं।")):
            self.assertEqual(m.problems({"en": en, "text": text}), "", text)
        for en, text in ((two, "रात को 10 यूनिट और शाम को 6 यूनिट लें।"), (two, "रात को 6 यूनिट और शाम को 10 यूनिट लें।"),
                         (two, "இரவில் 10 யூனிட், மாலையில் 6 யூனிட் எடுங்கள்."), (clock, "रात 9 बजे 1 गोली और सुबह 8 बजे 2 गोली लें।"),
                         ("Take 10 units before breakfast and 6 units before dinner.", "रात के खाने से पहले 10 यूनिट और नाश्ते से पहले 6 यूनिट लें।"),
                         ("Take 2 tablets after lunch and 1 after dinner.", "रात के खाने के बाद 2 गोलियाँ और दोपहर के खाने के बाद 1 गोली लें।"),
                         ("Take 10 units at 8 am and 6 at 9 pm.", "सुबह 8 बजे 6 यूनिट और रात 9 बजे 10 यूनिट लें।"),
                         ("Start with 5 mg for 7 days, then 10 mg for 14 days.", "14 दिन 5 mg, फिर 7 दिन 10 mg लें।"),
                         ("Open from 10 am to 5 pm.", "सुबह 5 बजे से शाम 10 बजे तक खुला है।")):
            self.assertNotEqual(m.problems({"en": en, "text": text}), "", text)


class MaskingSecondReview(Blocker):
    """Three leaks a second reviewer found in the maskers of 34, 45, 48 and 51."""

    BOOKS = ("34", "45", "48", "51")
    mask = MaskingReview.mask

    def gone(self, call, *secrets):
        """None of the secrets is left in the answers of this call (turns split by ' / ')."""
        turns = call.split(" / ")
        for book in self.BOOKS:
            out = self.mask(book, turns)
            for secret in secrets:
                self.assertNotIn(secret, " ".join(out[1:] or out), (book, call))

    def kept(self, call):
        turns = call.split(" / ")
        for book in self.BOOKS:
            self.assertEqual(self.mask(book, turns), turns, book)

    def test_1_the_whole_spoken_email_goes(self):
        self.gone("rahul dot singh 92 at example dot com", "rahul", "singh")
        self.gone("राहुल डॉट सिंह 92 एट एग्ज़ाम्पल डॉट कॉम", "राहुल", "सिंह")
        self.gone("राहुल सिंह एट एग्ज़ाम्पल डॉट कॉम", "राहुल")
        self.gone("neha underscore gupta 7 at example dot co dot in", "neha", "gupta")
        self.gone("नेहा गुप्ता वन टू थ्री एट एग्ज़ाम्पल डॉट कॉम", "नेहा", "गुप्ता", "वन")
        self.gone("आपका ईमेल बताइए / जी लिखिए राहुल कुमार सिंह एट एग्ज़ाम्पल डॉट कॉम", "राहुल", "कुमार")
        self.gone("email id? / rahul dot singh 92 / at example dot com", "rahul", "92")

    def test_1_words_around_an_email_stay(self):
        for book in ("34", "48", "51"):
            self.assertEqual(self.mask(book, ["send it to rahul dot singh 92 at example dot com please"]), ["send it to [EMAIL] please"])
            self.assertEqual(self.mask(book, ["आपका ईमेल बताइए", "जी लिखिए राहुल सिंह एट एग्ज़ाम्पल डॉट कॉम"])[1], "जी लिखिए [EMAIL]")
        self.kept("Send it to anita at the branch")
        self.kept("You can log in at mybank dot com")
        self.kept("आपका ईमेल बताइए / मुझे याद नहीं है, घर पर देखूँगा")

    def test_2_english_digits_in_hindi_script(self):
        self.gone("ओटीपी बताइए / फोर सेवन वन नाइन", "फोर", "नाइन", "चार")
        self.gone("ओटीपी बताइए / फ़ोर सेवन / जी / वन नाइन", "सेवन", "नाइन")
        self.gone("मोबाइल नंबर बताइए / नाइन एट वन ज़ीरो फोर फाइव सिक्स सेवन टू थ्री", "नाइन", "फाइव", "थ्री")
        self.gone("मेरा नंबर नाइन एट वन जीरो डबल फाइव सिक्स सेवन टू थ्री है", "सिक्स", "छह")

    def test_2_the_same_words_in_everyday_talk_stay(self):
        for call in ("आठ एट नौ", "वन टू थ्री बोलिए", "फोर व्हीलर का लोन चाहिए", "ओटीपी बताइए / थ्री फोर दिन में दूँगा"):
            self.kept(call)

    def test_3_a_card_number_read_in_pieces(self):
        self.gone("Your card number please? / four five three two / yes / one two three four five six seven eight / go on / nine zero one two",
                  "four five", "one two", "nine zero", "9012")
        self.gone("कार्ड नंबर बताइए / 4532 / 4532 / 1234 / जी 1234 / 5678 / 5678 जी / 9012", "9012")  # the agent says each piece back

    def test_3_the_card_question_closes_again(self):
        for call in ("Your card number please? / 4532123456789012 / ok / I need 2499 now", "कार्ड के आखिरी चार अंक बताइए / 4821 / ठीक है / मुझे 2499 चाहिए"):
            for book in ("34", "48", "51"):
                self.assertEqual(self.mask(book, call.split(" / "))[3], call.split(" / ")[3], (book, call))


class AnswersSecondReview(Blocker):
    """44 and 43: not hearing the question is no answer, and asking about a dish is no order."""

    def fields_44(self, m):
        return {f["id"]: f for f in m.load_form(Path(m.__file__).parent / "pension_form.json")["fields"]}

    def check_yes_no(self, sentences, want):
        m = load("44/fill_form.py")
        for text in sentences.split("|"):
            with self.subTest(text):
                self.assertIs(m.parse_yes_no(text), want)

    def test_44_not_hearing_or_understanding_is_not_a_no(self):
        self.check_yes_no("सुनाई नहीं दिया|सुनाई नहीं दे रहा|ठीक से सुनाई नहीं दिया|मैंने सुना नहीं|जी नहीं सुना|"
                          "आवाज़ नहीं आ रही|आवाज़ साफ़ नहीं आ रही|मैं समझी नहीं|मैं समझा नहीं|नहीं, फिर से बोलिए", None)

    def test_44_asking_to_repeat_is_not_a_yes(self):
        self.check_yes_no("जी फिर से बोलिए|जी क्या कहा|जी क्या|हाँ क्या|जी बोलिए|हाँ, बोलिए|ठीक से बोलिए|जी?|हाँ?|"
                          "जी दोबारा बताइए|जी, एक बार और बोलिए", None)

    def test_44_real_answers_still_count(self):
        self.check_yes_no("जी|हाँ जी|जी हाँ|जी हाँ।|हाँ, मिलती है|हाँ है, आगे बोलिए|हाँ, सुनाई दे रहा है|"
                          "खाता है क्या, हाँ है|जी, क्या बताऊँ, मिलती है|हैलो, जी हाँ", True)
        self.check_yes_no("नहीं, फिर से बोलती हूँ|जी नहीं|नहीं मिलती बेटा|खाता खुलवाया नहीं|"
                          "आपने ठीक नहीं सुना, बहत्तर|नहीं, आप गलत समझीं", False)

    def test_44_a_request_to_repeat_is_not_a_name(self):
        m = load("44/fill_form.py")
        name = self.fields_44(m)["name"]
        for text in ("क्या?", "जी क्या", "फिर से बोलिए", "सुनाई नहीं दिया", "मैं समझी नहीं", "क्या कहा", "जी बोलिए"):
            with self.subTest(text):
                self.assertIsNone(m.parse(name, text))

    def test_44_real_names_and_values_still_count(self):
        m = load("44/fill_form.py")
        fields = self.fields_44(m)
        for fid, text, want in (("name", "मेरा नाम रामवती देवी है", "रामवती देवी"), ("name", "कहकशाँ बेगम", "कहकशाँ बेगम"),
                                ("name", "समझदार सिंह", "समझदार सिंह"), ("age", "अड़सठ साल", 68),
                                ("bank", "स्टेट बैंक में", "State Bank of India")):
            with self.subTest(text):
                self.assertEqual(m.parse(fields[fid], text), want)

    def test_44_read_back_not_heard_goes_to_staff_not_ok(self):
        m = load("44/fill_form.py")
        form = m.load_form(Path(m.__file__).parent / "pension_form.json")
        form["fields"] = [f for f in form["fields"] if f["id"] == "mobile"]
        heard = ["9876543210", "जी फिर से बोलिए", "सुनाई नहीं दिया", "जी क्या कहा"]
        (self.tmp / "p").mkdir()
        for n in range(1, len(heard) + 1):
            write_silence(self.tmp / "p" / f"turn_{n}.wav", m.RATE)
        write_silence(self.tmp / "say.wav", m.RATE)
        voice = types.SimpleNamespace(say=lambda text: (self.tmp / "say.wav", True))
        with mock.patch.object(m, "transcribe", side_effect=heard):
            record = quiet(m.fill_one, form, {"id": "p", "turns": heard}, self.tmp, voice, "key", 1, {"prisma_seconds": 0})
        self.assertEqual(record["answers"]["mobile"]["status"], "for_staff")

    def check_nudge(self, cases):
        m = load("43/take_orders.py")
        for text, want in cases:
            with self.subTest(text):
                cart = m.Cart(m.load_restaurant(Path(m.__file__).parent / "restaurant.json"), "1")
                cart.turn = 1
                hint, tool = m.nudge(cart, text, [])
                got = hint.split("asked for ")[1].split(". Call")[0].split(", ") if tool == "add_item" else []
                self.assertEqual(sorted(got), sorted(want))

    def test_43_a_question_about_a_dish_is_not_an_order(self):
        self.check_nudge([("फिरनी कितने की है?", []), ("आपके यहाँ गलौटी कबाब मिलता है क्या?", []),
                          ("चिकन बिरयानी और मटन बिरयानी में क्या अच्छा है?", []), ("फिरनी कितने की है, बता दीजिए", []),
                          ("दो चिकन बिरयानी, रायता साथ में आता है क्या?", ["chicken_biryani"]),
                          ("क्या मुझे दो चिकन बिरयानी मिल सकती है", [])])

    def test_43_without_and_neither_refuse_only_their_dish(self):
        self.check_nudge([("एक वेज बिरयानी बिना रायता के", ["veg_biryani"]), ("ना रायता चाहिए ना गुलाब जामुन", []),
                          ("रायता के बिना एक चिकन बिरयानी", ["chicken_biryani"]),
                          ("बिना रायता चिकन बिरयानी", ["chicken_biryani"])])

    def test_43_remove_one_and_add_another(self):
        self.check_nudge([("रायता हटा दो और एक फिरनी लगा दो", ["phirni"]), ("चिकन बिरयानी भूलना मत", ["chicken_biryani"])])

    def test_43_orders_with_a_question_in_them_still_count(self):
        self.check_nudge([("एक चिकन कोरमा दीजिए, तीखा है क्या?", ["chicken_korma"]), ("रायता मत भूलिए", ["raita"]),
                          ("चिकन बिरयानी है? एक दे दीजिए", ["chicken_biryani"]), ("पनीर टिक्का और रायता हटा दीजिए", []),
                          ("क्या आप दो चिकन बिरयानी भेज सकते हैं", ["chicken_biryani"])])


class FilesSecondReview(Blocker):
    def test_15_a_corrected_fill_story_is_used_again(self):
        m = load("15/make_bulletin.py")
        story = {"id": "s", "body": "Story.", "voicer": False}
        at = lambda n: {**story, "targets": {"lead": n}}
        fixed = {"place": "", "headline": "", "lead": "ग" * 90, "voicer": "", "wire": m.wire_copy(story)}
        scripts = {m.wire_key(at(92)): fixed}
        self.assertEqual(m.fits_as_fill(at(100), scripts), fixed)
        self.assertIsNone(m.fits_as_fill(at(200), scripts))
        self.assertIsNone(m.fits_as_fill({**at(100), "voicer": True}, scripts))
        self.assertIsNone(m.fits_as_fill({**at(100), "body": "New facts."}, scripts))

    def corrected(self, household, saved_as, extra=""):
        m = load("40/fill_survey_forms.py")
        survey = {"questions": [{"id": "village"}]}
        out = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, out, True)
        (out / "answers_saved.json").write_text(json.dumps({household: {"village": "Rampur"}}), encoding="utf-8")
        (out / "answers.csv").write_text(f"household,village{',notes' if extra else ''}\n{saved_as},Sitapur{extra}\n", encoding="utf-8-sig")
        with mock.patch.object(m, "saved_value", lambda interview, qid: "Rampur"), contextlib.redirect_stdout(io.StringIO()) as said:
            got = m.read_corrections(survey, [{"id": household}], out)
        return got, said.getvalue(), sorted(p.name for p in out.glob("answers_2*.csv"))

    def test_40_excel_drops_the_zero_of_a_household(self):
        got, _, copies = self.corrected("0141", "141")
        self.assertEqual(got["0141"]["village"]["value"], "Sitapur")
        self.assertEqual(copies, [])

    def test_40_what_cannot_be_put_back_is_kept_in_a_copy(self):
        got, said, copies = self.corrected("20261118101500", "2.02611E+13")
        self.assertEqual((got, len(copies)), ({}, 1))
        self.assertIn("2.02611E+13", said)
        got, said, copies = self.corrected("HH-1", "HH-1", ",call back")
        self.assertEqual((got["HH-1"]["village"]["value"], len(copies)), ("Sitapur", 1))
        self.assertIn("notes", said)


class FirstTimeUser(Blocker):
    """Twelve mistakes found by following the READMEs as a first-time user, with real calls."""

    def ran(self, number, *command):
        done = run(number, *command)
        self.assertEqual(done.returncode, 0, done.stderr[-800:] + done.stdout[-800:])
        return done.stdout

    def rows(self, path):
        with Path(path).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    # ---- a second run must not replace the first one's orders, forms or edits
    def test_43_a_second_run_keeps_the_first_orders(self):
        for _ in range(2):
            said = self.ran("43", "dry_run.py", "take_orders.py", "answer", "--no-llm", "--out", self.tmp)
        self.assertIn("already has orders up to 212", said)
        self.assertEqual(sorted(p.stem for p in (self.tmp / "tickets").glob("*.txt")), ["211", "212", "213", "214"])
        self.assertEqual([next(iter(row.values())) for row in self.rows(self.tmp / "orders.csv")], ["211", "212", "213", "214"])

    def test_44_a_second_applicant_keeps_the_first_form(self):
        for person in ("ramvati", "raghunath"):
            one = self.edited("044-*/sample_applicants.json",
                              lambda data: data.update(applicants=[a for a in data["applicants"] if a["id"] == person]))
            self.ran("44", "dry_run.py", "fill_form.py", "fill", "--applicants", one, "--out", self.tmp / "out")
        out = self.tmp / "out"
        self.assertEqual([next(iter(row.values())) for row in self.rows(out / "applications.csv")], ["LHP-1041", "LHP-1042"])
        for folder in ("applications", "receipts", "sessions"):
            self.assertEqual(len(list((out / folder).iterdir())), 2, folder)

    def test_13_an_edited_draft_is_not_replaced(self):
        m, out = load("13/make_discharge_pack.py"), self.tmp / "d"
        sample = json.loads(next(ROOT.glob("013-*/sample_approved.json")).read_text(encoding="utf-8"))
        texts = {line["id"]: line["text"] for line in sample["lines"]}
        notes = self.tmp / "notes.json"
        notes.write_text(json.dumps(sample["notes"], ensure_ascii=False), encoding="utf-8")
        fake = types.SimpleNamespace(OpenAI=lambda **_: "evon")
        def draft():
            with mock.patch.dict(sys.modules, {"openai": fake}):
                self.start(m, "draft", "--notes", notes, "--out", out, ask_evon=lambda *a: dict(texts))
        draft()
        draft()  # nobody touched it: a new draft may take its place
        path = out / "draft.json"
        changed = json.loads(path.read_text(encoding="utf-8"))
        changed["lines"][0]["text"] = "नमस्ते जी।"
        path.write_text(json.dumps(changed, ensure_ascii=False, indent=2), encoding="utf-8")
        with contextlib.suppress(SystemExit, ValueError):
            draft()
        self.assertIn("नमस्ते जी।", path.read_text(encoding="utf-8"))

    def test_19_21_22_62_a_file_edited_by_hand_is_kept(self):
        for number, name, command in (
                ("19", "transcript.md", ["dry_run.py", "meeting_to_minutes.py", "--no-llm", "--poll", "0"]),
                ("21", "transcript.md", ["dry_run.py", "hybrid_transcript.py", "--no-llm", "--poll", "0"]),
                ("22", "subtitles.hi.srt", ["dry_run.py", "make_subtitles.py", "--no-hinglish", "--poll", "0"]),
                ("62", "missing_fields.csv", ["make_credit_memo.py", "--no-llm"])):
            with self.subTest(number):
                out = self.tmp / number
                self.ran(number, *command, "--out", out)
                path = out / name
                made = path.read_bytes()
                path.write_bytes(made + "\nमेरा सुधार\n".encode())
                for _ in range(2):
                    self.ran(number, *command, "--out", out)
                kept = [p for p in out.glob(f"{path.stem}_2*{path.suffix}")]
                self.assertEqual(len(kept), 1)
                self.assertIn("मेरा सुधार", kept[0].read_text(encoding="utf-8"))
                self.assertEqual(path.read_bytes(), made)

    # ---- one failed visitor must not lose the others
    def test_26_a_failure_keeps_the_other_visitors(self):
        m, out = load("26/front_desk_phrasebook.py"), self.tmp / "desk"
        for name in ("a", "b", "c"):
            write_silence(self.tmp / f"v/{name}.wav")
        calls = iter([("reports", "Where are the reports?", ""), ValueError("Evon did not reply with JSON"), ("reports", "Reports?", "")])
        def evon(*_):
            answer = next(calls)
            if isinstance(answer, Exception):
                raise answer
            return answer
        fake = types.SimpleNamespace(OpenAI=lambda **_: "evon")
        with mock.patch.dict(sys.modules, {"openai": fake}), mock.patch.object(m, "TimbreClient", lambda: self.timbre), \
                mock.patch.object(m, "transcribe", lambda *a: ("मेरे पिताजी को साँस नहीं आ रही", "hi-IN")), \
                mock.patch.object(m, "match_evon", evon), self.assertRaises(ValueError):
            quiet(m.listen, next(ROOT.glob("026-*/phrasebook.json")), self.tmp / "v", out, True, False)
        visits = json.loads((out / "visits.json").read_text(encoding="utf-8"))
        self.assertEqual([v["status"] == "ok" for v in visits], [True, False, True])
        self.assertEqual(len(self.rows(out / "desk_log.csv")), 3)
        self.assertTrue((out / "desk.html").exists())

    # ---- answers that were saved wrong and marked ok
    def test_44_yes_about_something_that_stopped_is_not_yes(self):
        m = load("44/fill_form.py")
        for said in ("हाँ, पहले मिलती थी।", "जी, अब बंद हो गई।"):
            self.assertIsNone(m.parse_yes_no(said), said)
        self.assertIs(m.parse_yes_no("हाँ, खाता है।"), True)
        self.assertIs(m.parse_yes_no("नहीं, कोई पेंशन नहीं मिलती।"), False)

    def test_40_another_number_is_not_the_answer(self):
        m = load("40/fill_survey_forms.py")
        survey = json.loads(next(ROOT.glob("040-*/survey.json")).read_text(encoding="utf-8"))
        asked = {q["id"]: q for q in survey["questions"]}
        for question, said in (("monthly_income", "हफ्ते के दो हज़ार"), ("members", "दस से कम"), ("members", "मैं, पत्नी और दो बच्चे"),
                               ("mobile", "9876543210 या 9876543211")):
            self.assertNotEqual(m.parse_answer(asked[question], said, survey)[1], "ok", said)
        for question, said, value in (("monthly_income", "बारह हज़ार महीना", 12000), ("members", "छह लोग हैं", 6),
                                      ("mobile", "नौ आठ सात छह पाँच चार तीन दो एक शून्य", "9876543210")):
            self.assertEqual(m.parse_answer(asked[question], said, survey), (value, "ok"), said)

    def test_62_a_target_a_limit_or_a_loss_is_not_the_turnover(self):
        m = load("62/make_credit_memo.py")
        field = {"id": "annual_turnover", "label": "Yearly turnover (stated)", "period": "year"}
        for note, plain in (("Turnover target 5 crore", False), ("Turnover -5 crore", False), ("Turnover 5 crore se kam", False),
                            ("Turnover 5 crore last year", True)):
            at = note.index("5 crore")
            self.assertEqual(not m.not_plain(field, note, at, at + len("5 crore")), plain, note)

    # ---- private numbers that stayed readable
    def test_34_48_51_pins_and_cvvs_are_masked(self):
        archive = load("34/archive_calls.py")
        masks = [lambda text: archive.process_turn(text, set(), "")["text"]]
        masks += [lambda text, m=load(f"{n}/pii.py"): m.redact(text)[0] for n in ("48", "51")]
        for mask in masks:
            for said in ("मेरा UPI पिन 4829 है", "my ATM PIN is 4829", "the CVV is 482", "सीवीवी चार आठ दो"):
                self.assertNotRegex(mask(said), r"4829|482|चार आठ", said)
            self.assertIn("4829", mask("मेरी किस्त 4829 रुपये है"))
        self.assertIn("5000", masks[0]("PIN से 5000 निकाले"))
        self.assertNotIn("5000", masks[0]("मेरा PIN 5000 है"))

    def test_34_a_full_stop_inside_a_number_does_not_uncover_it(self):
        said = lambda text: load("34/archive_calls.py").process_turn(text, set(), "")["text"]
        for text, shown in (("My card number is 3782822463. 10005 and the CVV is 4821.", "My card number is [CARD ending 0005] and the CVV is [OTP]."),
                            ("Call me on 98765432. 10, please", "Call me on [PHONE], please"),
                            ("Call me on ninety eight, seventy six, fifty four, thirty two. ten.", "Call me on [PHONE]."),
                            ("मेरा नंबर अट्ठानवे छिहत्तर चौवन बत्तीस। दस है", "मेरा नंबर [PHONE] है"),
                            ("मेरा आधार 4763981558. 34 है", "मेरा आधार [AADHAAR] है"),
                            ("खाता नंबर 501002345। 678 है", "खाता नंबर [ACCOUNT ending 5678] है"),
                            ("card is 378282246. 10005 ok", "card is [NUMBER] ok"), ("OTP is 482. 913", "OTP is [OTP]"),
                            ("My number is 9876543210. 45 minutes later call me", "My number is [PHONE]. 45 minutes later call me"),
                            ("reference 12345678. 36 महीने का लोन", "reference [NUMBER]. 36 महीने का लोन"),
                            ("खाता नंबर 501002345678. 2500 रुपये कटे", "खाता नंबर [ACCOUNT ending 5678]. 2500 रुपये कटे")):
            self.assertEqual(said(text), shown)
        for text in ("Balance is 60000. 50000 rupees came", "EMI 4829. 12 तारीख को कटेगी", "भाव 1250. 1300 तक जाएगा", "I paid 4500. 20 days ago"):
            self.assertEqual(said(text), text)

    def test_48_51_upi_ids_landlines_and_customer_numbers_are_masked(self):
        for n in ("48", "51"):
            m = load(f"{n}/pii.py")
            for said, secret in (("UPI ID anita@okaxis", "anita"), ("ग्राहक आईडी 55123", "55123"), ("लैंडलाइन 011 2345 6789", "6789")):
                self.assertNotIn(secret, m.redact(said)[0], said)
            self.assertIn("150000", m.redact("मोबाइल 150000 का है")[0])

    # ---- translations that were wrong and marked ok
    def test_13_a_lost_half_is_caught(self):
        m = load("13/make_discharge_pack.py")
        english = "Warfarin 2.5 mg. Take half tablet at night, after dinner, for 15 days."
        self.assertTrue(m.problems({"en": english, "text": "வார்ஃபாரின் 2.5 மிகி. இரவு உணவுக்குப் பிறகு, 15 நாட்கள் சாப்பிடவும்."}))
        for text in ("வார்ஃபாரின் 2.5 மிகி. இரவு உணவுக்குப் பிறகு அரை மாத்திரை, 15 நாட்கள்.",
                     "वारफेरिन 2.5 मिलीग्राम। रात को खाने के बाद आधी गोली, 15 दिन तक लें।"):
            self.assertEqual(m.problems({"en": english, "text": text}), "", text)
        for dose, said in (("two tablets", "2 tablets"), ("one and a half tablets", "one and a half tablets"),
                           ("one-half tablet", "one-half tablet"), ("one 500 mg tablet", "one 500 mg tablet")):
            self.assertEqual(m.dose_in_digits(dose), said)
        sample = json.loads(next(ROOT.glob("013-*/sample_approved.json")).read_text(encoding="utf-8"))
        self.assertEqual([line["id"] for line in sample["lines"] if m.problems(line)], [])

    def test_18_no_heading_and_no_training_course_is_read_out(self):
        m, out = load("18/make_announcements.py"), self.tmp / "a"
        ready = json.loads(next(ROOT.glob("018-*/sample_translations.json")).read_text(encoding="utf-8"))
        def translate(_llm, text, language, note=""):
            line = ready[language][text]
            return ("रेलवे की घोषणा हिंदी में:\n\n" + line.replace("गाड़ी संख्या", "प्रशिक्षण संख्या") if language == "hi-IN" else line), 10
        fake = types.SimpleNamespace(OpenAI=lambda **_: "evon")
        with mock.patch.dict(sys.modules, {"openai": fake}):
            self.start(m, "--out", out, translate=translate)
        lines = json.loads((out / "translations.json").read_text(encoding="utf-8"))["hi-IN"].values()
        self.assertEqual(len(lines), 3)
        for line in lines:
            self.assertTrue(line.startswith("गाड़ी संख्या 1 "), line)
        self.assertFalse([text for text in map(str, self.timbre.sent) if "घोषणा" in text or "प्रशिक्षण" in text])


class OpenItems(Blocker):
    """The smaller mistakes from the same test: wrong answers, details left readable, and lost edits."""
    # ---- masking: commas, IDs and passwords
    def test_34_commas_inside_a_number_do_not_uncover_it(self):
        said = lambda text, asked="": load("34/archive_calls.py").process_turn(text, set(), asked)["text"]
        for text, asked, shown in (("Call me on ninety eight, seventy six, fifty four, thirty two, ten", "", "Call me on [PHONE]"),
                                   ("मेरा नंबर अट्ठानवे, छिहत्तर, चौवन, बत्तीस, दस है", "", "मेरा नंबर [PHONE] है"),
                                   ("98, 76, 54, 32, 10", "अपना मोबाइल नंबर बताइए।", "[PHONE]"),
                                   ("card number 3782822463, 10005", "", "card number [CARD ending 0005]"),
                                   ("मेरा आधार 45, 21, 88, 76, 33, 09 है", "", "मेरा आधार [AADHAAR] है")):
            self.assertEqual(said(text, asked), shown)
        for text in ("किस्तें 4500, 6000, 3000 थीं", "I paid 4500, 6000, 3000", "EMIs were 4520, 6035, 3010", "marks 85, 90, 78, 88, 92",
                     "2019, 2020, 2021 में loan लिए", "85, 90, 78, 88, 92 लोग आए", "60000, 50000 दिए"):
            self.assertEqual(said(text), text)

    def test_34_upi_ids_dotted_phones_and_loan_codes(self):
        said = lambda text: load("34/archive_calls.py").process_turn(text, set(), "")["text"]
        for text, shown in (("my UPI is ramesh at the rate okaxis", "my UPI is [EMAIL]"), ("my UPI id is ramesh at okaxis", "my UPI id is [EMAIL]"), ("call 9876.543.210", "call [PHONE]"),
                            ("loan account number LN00452187 है", "loan account number [NUMBER] है")):
            self.assertEqual(said(text), shown)
        for text in ("I paid at Paytm office", "rate 9876.50 है", "loan EMI 4500 है", "look at paytm"):
            self.assertEqual(said(text), text)

    def test_34_amounts_said_in_a_row_stay_apart(self):
        done = lambda text: load("34/archive_calls.py").process_turn(text, set(), "")
        for text, shown, amounts in (
                ("I paid four thousand five hundred six thousand and three thousand rupees", "I paid 4500 6000 and 3000 rupees", [4500, 6000, 3000]),
                ("चार हज़ार पाँच सौ छह हज़ार रुपये", "4500 6000 रुपये", [4500, 6000]),
                ("two lakh fifty thousand five hundred rupees", "250500 rupees", [250500]),
                ("five hundred thousand rupees", "500000 rupees", [500000]),
                ("ढाई लाख रुपये", "250000 रुपये", [250000]), ("six hundred and fifty rupees", "650 rupees", [650])):
            self.assertEqual((done(text)["text"], done(text)["amounts"]), (shown, amounts))

    def test_34_48_51_ids_and_passwords(self):
        for name, mask in (("34", lambda t: load("34/archive_calls.py").process_turn(t, set(), "")["text"]),
                           ("48", lambda t: load("48/pii.py").redact(t)[0]), ("51", lambda t: load("51/pii.py").redact(t)[0])):
            for text, shown in (("IFSC code SBIN0001234 है", "IFSC code [IFSC] है"),
                                ("IFSC is S B I N zero zero zero one two three four", "IFSC is [IFSC]"),
                                ("my passport number is M1234567", "my passport number is [PASSPORT]"),
                                ("पासपोर्ट नंबर एम एक दो तीन चार पाँच छह सात है", "पासपोर्ट नंबर [PASSPORT] है"),
                                ("पासपोर्ट नंबर M-एक दो तीन चार पाँच छह सात है", "पासपोर्ट नंबर [PASSPORT] है"),
                                ("voter ID ABC1234567", "voter ID [VOTER_ID]"), ("car number MH 12 AB 1234", "car number [VEHICLE]"),
                                ("driving licence MH12 20110012345", "driving licence [LICENCE]"),
                                ("My password is Ramesh@123", "My password is [PASSWORD]"), ("पासवर्ड है ramesh123", "पासवर्ड है [PASSWORD]")):
                self.assertEqual(mask(text), shown, name)
            for text in ("password भूल गया", "password is wrong, I tried 3 times", "password must be 8 characters", "गाड़ी नंबर 12951 लेट है",
                         "bike की EMI 4500 है", "IFSC code बताइए", "the car is 5 years old"):
                self.assertEqual(mask(text), text, name)

    def test_45_a_year_is_not_a_private_number(self):
        m = load("45/anonymise_calls.py")
        kind = lambda text, asked="": (lambda t: next(m.number_kind(*(lambda d, e: (d, t, i, e))(*m.number_run(t, i)), asked.split())
                                                      for i in range(len(t)) if m.number_run(t, i)[0]))(text.split())
        self.assertIsNone(kind("मैंने 2019 में खाता खोला"))
        self.assertIsNone(kind("customer since 2021"))
        self.assertEqual(kind("ओटीपी 2019 है"), "otp")
        self.assertEqual(kind("मेरा कार्ड 2019 है"), "account")

    def test_58_59_hide_upi_ids_pans_and_codes(self):
        for hide in (load("58/route_tickets.py").hide_personal, load("59/triage_complaints.py").mask):
            for text in ("मेरी UPI आईडी ramesh.k@okaxis है", "PAN ABCDE1234F", "OTP 482913 बता दिया", "मेरा पिन 4829 है", "CVV: 482"):
                self.assertNotRegex(hide(text), r"ramesh|ABCDE|\d{3}", text)
            for text in ("OTP के बाद 24500 रुपये कट गए", "OTP 500 रुपये", "order DB4821 नहीं आया", "2 pin plug टूटा"):
                self.assertEqual(hide(text), text)

    # ---- answers that were wrong with nothing said about it
    def test_44_two_numbers_or_a_yearly_income_are_asked_again(self):
        m = load("44/fill_form.py")
        income = {"id": "income", "type": "number", "min": 0, "max": 100000, "question": "आपके परिवार की महीने की कुल आमदनी कितने रुपये है?"}
        for said in ("पाँच छह हज़ार", "बारह हज़ार सालाना", "साल में बारह हज़ार", "दो हज़ार तीन हज़ार", "रोज़ चार सौ"):
            self.assertIsNone(m.parse(income, said), said)
        for said, value in (("दो हज़ार पाँच सौ", 2500), ("साढ़े तीन हज़ार", 3500), ("3,000", 3000), ("एक लाख", 100000), ("डेढ़ सौ", 150),
                            ("महीने में तीन हज़ार", 3000), ("तीन हज़ार दो सौ पचास", 3250)):
            self.assertEqual(m.parse(income, said), value, said)
        self.assertEqual(m.parse_number("अड़सठ, अड़सठ साल"), 68)

    def test_43_a_dish_taken_back_in_the_same_sentence_is_checked(self):
        m = load("43/take_orders.py")
        shop = m.load_restaurant(next(ROOT.glob("043-*/restaurant.json")))
        cart = m.Cart(shop, "1")
        said = "तीन पनीर टिक्का, और एक चिकन बिरयानी, पर बिरयानी रहने दीजिए।"
        self.assertEqual(m.refused_items(cart, said), {"chicken_biryani"})
        self.assertEqual(m.refused_items(cart, "एक चिकन बिरयानी और एक वेज बिरयानी दीजिए"), set())
        self.assertEqual(m.refused_items(cart, "दो पनीर टिक्का चाहिए। नहीं नहीं, तीन कर दीजिए और एक चिकन बिरयानी पर बिरयानी रहने दीजिए।"), {"chicken_biryani"})
        self.assertEqual(m.refused_items(cart, "पनीर टिक्का, नहीं, दो मटन बिरयानी"), {"paneer_tikka"})
        call = lambda name, **args: types.SimpleNamespace(id="1", function=types.SimpleNamespace(name=name, arguments=json.dumps(args)))
        reply = lambda text="", *calls: types.SimpleNamespace(content=text, tool_calls=list(calls), model_dump=lambda **_: {"role": "assistant"})
        cart.suggested, cart.turn, messages = 1, 1, []
        cart.picks = ["raita"]
        turns = iter([reply("", call("add_item", item_id="paneer_tikka", qty=3), call("add_item", item_id="chicken_biryani", qty=1)),
                      reply("ठीक है।"), reply("", call("remove_item", item_id="chicken_biryani")), reply("ठीक है।")])
        with mock.patch.object(m, "ask_evon", lambda *a, **k: next(turns)):
            m.evon_turn(None, {}, messages, [], cart, said)
        self.assertEqual(list(cart.lines), ["paneer_tikka"])

    def test_42_dish_soap_by_what_it_is_for(self):
        m = load("42/search_by_voice.py")
        shop = m.load_catalogue(next(ROOT.glob("042-*/catalogue.json")))
        find = lambda text: m.find(text, shop, m.product_keys(shop))
        self.assertEqual(find("बर्तन धोने का साबुन")["products"], ["dishbar-chamko"])
        self.assertEqual(find("कपड़े धोने का साबुन")["result"], "not found")

    def test_52_a_date_just_gone_or_two_days_need_a_person(self):
        import datetime
        m, today = load("52/app.py"), datetime.date(2026, 12, 24)
        for said in ("20 december", "monday and wednesday", "5 and 6 january"):
            self.assertIn("check this date", m.day_said(said, today))
        for said, day in (("15 january", "2027-01-15"), ("monday", "2026-12-28"), ("24 december", "2026-12-24"), ("20 december 2026", "2026-12-20")):
            self.assertEqual(m.day_said(said, today), day)
        memo = "उन्हें Monday and Wednesday को demo देना है और शुक्रवार तक price list भेजनी है"
        self.assertEqual(m.day_said("monday", today, memo), "monday and wednesday (check this date)")
        self.assertEqual(m.day_said("friday", today, memo), "2026-12-25")

    def test_54_a_product_named_update_can_be_searched(self):
        m = load("54/app.py")
        for sql in ("SELECT * FROM products WHERE name='Update Kit'", "SELECT * FROM products WHERE name='a;b'"):
            self.assertEqual(m.check_sql(sql), sql)
        for sql in ("SELECT 1; DROP TABLE x", "SELECT 1 -- '\n; drop table x --'", "SELECT 'it''s'; delete from x", "WITH a AS (SELECT 1) DELETE FROM x",
                    "SELECT 1 /* ' */; drop table x /* ' */"):
            with self.assertRaises(Exception, msg=sql):
                m.check_sql(sql)

    def test_56_upi_collected_on_a_prepaid_order(self):
        m, orders = load("56/app.py"), {"1": {"payment": "Prepaid", "cod_amount": "0"}}
        kinds = lambda mode, amount: [i["type"] for i in m.route({"order_id": "1", "confidence": 1, "status": "delivered", "payment_mode": mode, "amount": amount}, orders)]
        self.assertEqual(kinds("upi", 500), ["paid_on_prepaid"])
        self.assertEqual(kinds("card", 500), ["paid_on_prepaid"])
        self.assertEqual(kinds("upi", None), [])

    def test_09_a_table_is_read_as_sentences(self):
        page = self.tmp / "a.md"
        page.write_text("# T\n| City | Trains |\n|---|:-:|\n| **Pune** | 12 |\n| Agra | |\n\nEnd a | b\n", encoding="utf-8")
        self.assertEqual([b["text"] for b in load("09/article_to_audio.py").parse_article(page)], ["T", "City: Pune, Trains: 12.", "City: Agra.", "End a | b"])

    # ---- safety
    def test_18_the_wrong_event_is_not_announced(self):
        m, station = load("18/make_announcements.py"), json.loads(next(ROOT.glob("018-*/station.json")).read_text(encoding="utf-8"))
        words = station["event_words"]["hi-IN"]
        for event, text, fine in (("cancelled", "गाड़ी संख्या 1 2 आज रद्द है।", True), ("cancelled", "गाड़ी संख्या 1 2 आ रही है।", False),
                                  ("arriving", "गाड़ी संख्या 1 2 प्लेटफॉर्म 3 पर आ रही है।", True), ("arriving", "गाड़ी संख्या 1 2 रद्द है।", False),
                                  ("delayed", "गाड़ी संख्या 1 2, 20 मिनट देरी से, 4 बजे पहुँचेगी।", True), ("delayed", "गाड़ी संख्या 1 2 आ रही है।", False),
                                  ("platform_change", "गाड़ी संख्या 1 2 अब प्लेटफॉर्म 3 से जाएगी।", True)):
            self.assertEqual(m.wrong_event(text, event, words) == "", fine, text)
        self.assertEqual(m.wrong_event("anything", "cancelled", {}), "")

    def test_18_a_train_due_just_before_midnight(self):
        import datetime
        m, now = load("18/make_announcements.py"), datetime.datetime(2026, 12, 24, 0, 5)
        self.assertEqual(m.at("23:55", now), datetime.datetime(2026, 12, 23, 23, 55))
        self.assertEqual(m.at("22:00", now), datetime.datetime(2026, 12, 24, 22, 0))
        self.assertTrue(m.plan_times({"expected": "23:55"}, {"before_expected": [10, 2]}, now, now + datetime.timedelta(hours=1)))

    def test_51_a_suggestion_does_not_claim_something_is_done(self):
        m = load("51/agent_assist.py")
        for say in ("Your card has been blocked.", "We have already blocked your card", "हमने आपके कार्ड को ब्लॉक कर दिया है", "शिकायत दर्ज हो गई है", "I've sent the link"):
            self.assertTrue(m.claims_done(say, "मेरे card से पैसे कट गए"), say)
        for say in ("I'll block your card now", "Your card will be blocked", "Once your card is blocked, you get a number", "मैं कार्ड ब्लॉक कर देता हूँ",
                    "कार्ड ब्लॉक कर दिया जाएगा", "Refunds take 5 to 7 days", "", None):
            self.assertFalse(m.claims_done(say, ""), say)
        self.assertFalse(m.claims_done("शिकायत दर्ज कर दी है", "मैंने शिकायत दर्ज कर दी है"))

    def test_26_more_emergencies_without_evon(self):
        m, book = load("26/front_desk_phrasebook.py"), json.loads(next(ROOT.glob("026-*/phrasebook.json")).read_text(encoding="utf-8"))
        for said in ("पिताजी को साँस लेने में तकलीफ़ है", "साँप ने काट लिया", "सीने में दर्द हो रहा है", "she has chest pain", "শ্বাসকষ্ট হচ্ছে", "நெஞ்சு வலி"):
            self.assertIn("emergency", " ".join(m.match_keyterms(book, said)), said)
        self.assertLessEqual(sum(len(p.get("keyterms", [])) for p in book["phrases"]), 200)

    def test_27_a_missing_key_is_reported_before_any_request(self):
        m = load("27/reading_fluency.py")
        sent = mock.Mock(side_effect=AssertionError("a request was sent"))
        with mock.patch.dict(os.environ, {"GNANI_API_KEY": ""}), mock.patch("requests.post", sent), self.assertRaises(m.TimbreError) as err:
            quiet(m.assess, next(ROOT.glob("027-*/class.json")), self.tmp / "o", True, True)
        self.assertIn("Set GNANI_API_KEY", str(err.exception))

    def test_29_58_60_a_report_edited_by_hand_is_kept(self):
        for script, name in (("29/viva_tutor.py", "report.md"), ("58/route_tickets.py", "report.md"), ("60/digest_circulars.py", "digest.md")):
            m, path = load(script), self.tmp / script[:2] / name
            path.parent.mkdir()
            m.save_text(path, "one\n")
            path.write_text("one, corrected\n", encoding="utf-8")
            for _ in range(2):
                quiet(m.save_text, path, "two\n")
            kept = list(path.parent.glob(f"{path.stem}_2*.md"))
            self.assertEqual([p.read_text(encoding="utf-8") for p in kept], ["one, corrected\n"], script)


class NewCookbooks(Blocker):
    """Mistakes found in cookbooks 68 to 77 with real calls. 75 has its own tests in 075-*/test_wording.py."""

    def test_68_family_is_not_a_wrong_number(self):
        m = load("68/call_refills.py")
        script = json.loads(next(ROOT.glob("068-*/call_script.json")).read_text(encoding="utf-8"))
        said = lambda text, question="greeting": m.decide(text, question, ["सुनीता जोशी", "सुनीता"], script["words"])
        for text in ("मैं उनकी बेटी बोल रही हूँ, मम्मी सो रही हैं।", "नहीं, वो सो रही हैं।", "वो घर पर नहीं हैं।", "She is sleeping."):
            self.assertEqual(said(text), "away", text)
        for text in ("गलत नंबर है", "मैं उनका बेटा हूँ, उनका नंबर बदल गया है।", "मम्मी का देहांत हो गया, मैं उनकी बेटी हूँ।", "मैं सुनीता नहीं हूँ।"):
            self.assertEqual(said(text), "not_me", text)
        self.assertEqual(said("मैं उनकी बेटी हूँ, दोबारा फ़ोन मत करना।"), "stop")

    def test_68_family_ends_with_a_person_and_no_block(self):
        import asyncio
        m = load("68/call_refills.py")
        for text, outcome, blocked in (("मैं उनकी बेटी हूँ, वो सो रही हैं।", "needs_person", []), ("गलत नंबर है", "wrong_person", ["wrong_person"])):
            for before in ("refill_yes", "do_not_call"):
                call, seen = m.Call.__new__(m.Call), []
                call.names, call.talk, call.transcripts = ["सुनीता जोशी", "सुनीता"], [], []
                call.words = json.loads(next(ROOT.glob("068-*/call_script.json")).read_text(encoding="utf-8"))["words"]
                call.contact, call.clock, call.last_loud, call.outcome = {}, 0.0, 0.0, before
                call.on_block = lambda contact, why: seen.append(why)

                async def last_words():
                    call.events = asyncio.Queue()
                    call.events.put_nowait(("heard", text))
                    ending = asyncio.create_task(call._last_words("refill"))
                    await asyncio.sleep(0.05)
                    call.clock = 5.0  # they have been quiet for a while, so it stops listening
                    call.events.put_nowait(("heard", "जी"))
                    await ending

                asyncio.run(last_words())
                kept = before == "do_not_call" and outcome == "needs_person"
                self.assertEqual((call.outcome, seen), (before if kept else outcome, blocked), (text, before))

    def test_69_says_which_node_is_needed_before_the_download(self):
        m = load("69/dry_run.py")
        for version, fine in (("v24.24.0", True), ("v25.9.0", False), ("v22.1.0", False)):
            with mock.patch.object(m.shutil, "which", lambda name: name), \
                    mock.patch.object(m.subprocess, "run", return_value=mock.Mock(stdout=version + "\n")):
                if fine:
                    self.assertIn("--yes", m.n8n_command(None))
                else:
                    with self.assertRaisesRegex(ValueError, f"needs Node.js 24, but this computer has {version}"):
                        m.n8n_command(None)
        n8n = m.PrivateN8n.__new__(m.PrivateN8n)
        n8n.folder, n8n.log = self.tmp, mock.Mock()
        (self.tmp / "n8n.log").write_text("Error: the real reason\n" + "npm warn deprecated x\n" * 40, encoding="utf-8")
        self.assertEqual(n8n.tail(), "Error: the real reason")

    def test_72_a_plain_figure_is_used_when_evon_writes_another(self):
        m, folder = load("72/prescreen_loan.py"), next(ROOT.glob("072-*"))
        rules, script = m.load_rules(next(folder.glob("*rules*.json"))), m.load_script(folder / "call_script.json")

        def heard(text, args, **facts):
            call = m.Prescreen(rules, script)
            call.facts = {"work": "salaried", "work_months": 30, **facts}
            call.next_line()
            call.hear(text, lambda words: args)
            return call.facts

        for text, evon, want in (("पैंतीस हज़ार महीना मान लीजिए।", 45000, 35000), ("महीने के अट्ठावन हज़ार रुपये।", 52000, 58000), ("महीने के चालीस हज़ार।", 40000, 40000)):
            self.assertEqual(heard(text, {"income_amount": evon, "income_period": "month"})["monthly_income"], want, text)
        self.assertEqual(heard("दो लाख चाहिए, तीन साल के लिए।", {"loan_amount": 300000, "loan_months": 36}, monthly_income=50000.0, emi=0.0)["loan"], 200000)
        for text, evon in (("तीस चालीस हज़ार।", 35000), ("पैंतीस हज़ार नहीं।", 45000), ("पाँच सौ रुपये रोज़।", 15000), ("पैंतीस हज़ार पति की सैलरी है।", 45000),
                           ("पैंतीस हज़ार और पत्नी के बीस हज़ार।", 55000), ("सत्तर हज़ार का आधा।", 35000)):
            self.assertNotIn("monthly_income", heard(text, {"income_amount": evon, "income_period": "month"}), text)

    def test_74_the_callers_own_digits_count(self):
        import datetime
        m, folder = load("74/answer_claim_calls.py"), next(ROOT.glob("074-*"))
        today = datetime.date(2026, 12, 25)
        lines = m.load_lines(folder / "phone_lines.json")
        claims = m.load_claims(folder / "claims.json", lines, today)

        def after(state, text, noted, number="72086391"):
            call = m.Call(claims, lines["languages"]["hi-IN"], "hi-IN", today)
            call.number, call.waiting_for = number, state
            call.reply(text, {"caller_wants": "status", "digits": noted})
            return call

        for text, noted in (("11:62", "62"), ("ग्यारह बासठ", "1122"), ("एक एक छह दो", "1162")):
            self.assertIsNotNone(after("mobile_digits", text, noted).claim, text)
        self.assertEqual(after("claim_number", "सात दो शून्य आठ, छह तीन नौ एक", "7208639", "").number, "72086391")
        for text, noted in (("1163", "1162"), ("62", "1162"), ("पता नहीं", "1162"), ("एक एक छह", "1162")):
            self.assertIsNone(after("mobile_digits", text, noted).claim, text)

    def test_74_77_an_earlier_run_is_kept(self):
        out = self.tmp / "74"
        for _ in range(2):
            done = run("74", "dry_run.py", "answer_claim_calls.py", "answer", "--no-llm", "--out", out)
            self.assertEqual(done.returncode, 0, done.stderr[-800:])
            if not (out / "earlier_1").exists():
                (out / "calls.json").write_text("my notes", encoding="utf-8")
        self.assertEqual((out / "earlier_1" / "calls.json").read_text(encoding="utf-8"), "my notes")
        self.assertNotEqual((out / "calls.json").read_text(encoding="utf-8"), "my notes")
        m = load("77/spot_churn_risk.py")
        (self.tmp / "report.md").write_text("my notes", encoding="utf-8")
        for n in (1, 2):
            quiet(m.keep_earlier, self.tmp, ["report.md", "flagged.csv"])
            self.assertEqual([p.name for p in (self.tmp / f"earlier_{n}").iterdir()], ["report.md"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
