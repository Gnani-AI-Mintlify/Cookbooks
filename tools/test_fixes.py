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
        path = next(ROOT.glob(f"{number}-*/{name}"))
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
    return subprocess.run([sys.executable, *map(str, command)], cwd=cwd or next(ROOT.glob(f"{number}-*")), env=env,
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
        source = json.loads(next(ROOT.glob("05-*/characters.json")).read_text(encoding="utf-8"))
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
        self.sample = json.loads(next(ROOT.glob("13-*/sample_approved.json")).read_text(encoding="utf-8"))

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
        args = types.SimpleNamespace(draft=next(ROOT.glob("13-*/sample_approved.json")), out=out, speed=1.0,
                                     template=next(ROOT.glob("13-*/sheet_template.html")), audio_url=None)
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
        args = types.SimpleNamespace(draft=next(ROOT.glob("13-*/sample_approved.json")), out=self.tmp / "pack", speed=1.0,
                                     template=next(ROOT.glob("13-*/sheet_template.html")), audio_url=None)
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
        self.form = self.m.load_form(next(ROOT.glob("24-*/form.json")))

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
            quiet(self.m.fill, next(ROOT.glob("24-*/form.json")), self.tmp / "a", out, False, True)
        finally:
            for k, v in saved.items():
                setattr(self.m, k, v)
        record = json.loads((out / "record.json").read_text(encoding="utf-8"))
        self.assertFalse(record["complete"])
        self.assertEqual(len(record["fields"]), len(self.form["fields"]))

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
        clinic = m.load_clinic(next(ROOT.glob("28-*/clinic.json")))
        data = json.loads(next(ROOT.glob("28-*/calendar.json")).read_text(encoding="utf-8"))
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
        clinic = m.load_clinic(next(ROOT.glob("28-*/clinic.json")))
        data = json.loads(next(ROOT.glob("28-*/calendar.json")).read_text(encoding="utf-8"))
        look = types.SimpleNamespace(id="1", function=types.SimpleNamespace(name="my_appointments", arguments="{}"))
        def message(text, calls=None):
            return types.SimpleNamespace(content=text, tool_calls=calls, model_dump=lambda **k: {})
        said = iter([message("", [look]), message("आपका अपॉइंटमेंट रद्द हो गया है।"), message("आपका अपॉइंटमेंट रद्द हो गया है।")])
        real, m.ask_evon = m.ask_evon, lambda *a: next(said)
        try:
            made, reply = m.evon_turn(None, {}, [], [], m.Calendar(data, clinic, "+91 98300 77889"), "hi-IN", clinic)
        finally:
            m.ask_evon = real
        self.assertEqual((len(made), reply), (1, ""))  # an empty reply hands the call to a person
        for text in ("आपका अपॉइंटमेंट 26 नवंबर को शाम पाँच बजे है।", "कल 10:30 और 11:00 बजे के समय खाली हैं, कृपया एक चुन लीजिए।"):
            said = iter([message("", [look]), message(text), message(text)])  # true, and worth saying
            m.ask_evon = lambda *a: next(said)
            try:
                reply = m.evon_turn(None, {}, [], [], m.Calendar(data, clinic, "+91 98300 77889"), "hi-IN", clinic)[1]
            finally:
                m.ask_evon = real
            self.assertEqual(reply, text)
        for done in ("এটি সফলভাবে বাতিল করা হয়েছে।", "உங்கள் அப்பாயிண்ட்மென்ட் ரத்து செய்யப்பட்டது.", "Your appointment has been cancelled."):
            self.assertTrue(m.DONE_RE.search(done), done)

    def test_a_complete_reply_without_a_question_mark_is_spoken(self):
        m = load("28/book_appointments.py")
        clinic = m.load_clinic(next(ROOT.glob("28-*/clinic.json")))
        data = json.loads(next(ROOT.glob("28-*/calendar.json")).read_text(encoding="utf-8"))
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
        for said in ("मैंने 5000 रुपये 9822014567 पर भेजे थे।", "मेरा नंबर 98220-14567 है", "मेरा नंबर 982201। 4567 है",
                     "मेरा नंबर +91 9822014567 है", "मेरा नंबर +919822014567 है"):
            shown = self.text(said)
            self.assertIn("[PHONE]", shown, said)
            self.assertNotRegex(shown, r"4567|98220", said)
        for code in ("4821।", "0482।"):
            self.assertNotIn(code[:4], self.text(code, "कृपया OTP बताइए।"))

    def test_more_ways_to_say_a_number(self):
        for said in ("नंबर 98220 - 14567 है", "नंबर 98220... 14567 है", "पाँच हज़ार 98220 14567 पर भेजे"):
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
        survey = m.load_survey(next(ROOT.glob("40-*/survey.json")))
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
        survey = m.load_survey(next(ROOT.glob("40-*/survey.json")))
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
        settings = m.load_settings(next(ROOT.glob("45-*/calls.json")), next(ROOT.glob("45-*/sample_calls")))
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
        settings = m.load_settings(next(ROOT.glob("45-*/calls.json")), next(ROOT.glob("45-*/sample_calls")))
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
        settings = m.load_settings(next(ROOT.glob("45-*/calls.json")), next(ROOT.glob("45-*/sample_calls")))
        cls = next(c for c in vars(m).values() if isinstance(c, type) and hasattr(c, "add_name"))
        for said in ("मेरा नंबर +919876543210 है", "मेरा नंबर +91 9876543210 है"):
            shown, spoken = cls(settings, settings["calls"][0]).redact(said, 1)
            self.assertNotIn("9876543210", shown.replace(" ", ""))

    def test_old_copies_of_a_call_are_removed(self):
        source = next(ROOT.glob("45-*/anonymise_calls.py")).read_text(encoding="utf-8")
        body = source[source.index("def anonymise_call("):source.index("def anonymise(args)")]
        self.assertRegex(body, r'for place in \("shareable", "held_back"\)[\s\S]+unlink\(missing_ok=True\)')


class C48And51Masking(unittest.TestCase):
    def test_common_formats(self):
        for script in ("48/pii.py", "51/pii.py"):
            m = load(script)
            for said, kind in (("call 987 654 3210", "PHONE"), ("(98765) 43210", "PHONE"), ("982201। 4567", "PHONE"),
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
            email = [h["value"] for h in m.find("Write to a@b.com. Please call me")]
            self.assertEqual(email, ["a@b.com"])

    def test_the_two_copies_are_the_same(self):
        a, b = (next(ROOT.glob(f"{n}-*/pii.py")).read_bytes() for n in ("48", "51"))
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
        source = next(ROOT.glob("56-*"))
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
        shutil.copytree(next(ROOT.glob(f"{number}-*")), folder,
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
        book = m.load_phrasebook(next(ROOT.glob("26-*/phrasebook.json")))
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
        caller = next(ROOT.glob("46-*")) / "samples/caller.wav"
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
        notes = next(ROOT.glob("17-*/sample_notes.json"))
        for script, *args in (
                ("02/make_episode.py", "--cast", self.edited("02-*/cast.json", lambda d: last(d["voices"])), *out),
                ("12/announce_proxy.py", "prerender", "--cache", self.tmp / "cache", "--announcements",
                 self.edited("12-*/announcements.json", lambda d: last(d["voices"]))),
                ("17/produce_episode.py", "--show", self.edited("17-*/show.json", lambda d: last(d["hosts"])),
                 "--notes", notes, *out),
                ("05/localise_and_voice.py", "--characters", self.edited("05-*/characters.json", character),
                 "--translations", next(ROOT.glob("05-*/sample_translations.json")), *out)):
            with self.subTest(script):
                self.timbre.sent.clear()
                self.refused(script, *args, says="Shivanee")

    def test_17_missing_show_settings(self):
        for field in ("author", "feed", "show", "slug"):
            with self.subTest(field):
                self.timbre.sent.clear()
                self.refused("17/produce_episode.py", "--show", self.edited("17-*/show.json", lambda d: d.pop(field)),
                             "--notes", next(ROOT.glob("17-*/sample_notes.json")), "--out", self.tmp / "out", says=field)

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
        self.refused("27/reading_fluency.py", "assess", "--class-file", self.edited("27-*/class.json", students),
                     "--out", self.tmp / "out", says=".wav is not")

    def test_28_bad_recording(self):
        m = load("28/book_appointments.py")
        calls = json.loads(next(ROOT.glob("28-*/sample_calls.json")).read_text(encoding="utf-8"))["calls"]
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
        form = self.edited("24-*/form.json", lambda d: d.update(topic="फ़सल बीमा"))
        result = run("24", "dry_run.py", "voice_form_filler.py", "fill", "--form", form, "--out", self.tmp / "out", "--no-llm")
        self.assertIn("write it in English letters", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_a_missing_file_you_named_stops_the_run(self):
        for number, option, name in (("52", "--contacts", "nowhere.csv"), ("53", "--glossary", "nowhere.txt")):
            with self.subTest(number):
                sample = next(next(ROOT.glob(f"{number}-*")).rglob("*.wav"))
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
        self.assertEqual(len({p.read_bytes() for p in ROOT.glob("[45][0-9]-*/gnani.py")}), 1)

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
        cat = m.load_catalogue(next(ROOT.glob("42-*/catalogue.json")))
        sample = self.edited("42-*/sample_searches.json", lambda d: d["searches"][0].update(expect="not-in-this-shop"))
        searches = quiet(m.load_searches, sample, cat)["searches"]
        self.assertEqual(len(searches), 10)
        self.assertTrue(all(q.get("unchecked") for q in searches if q["expect"] is None))  # this shop may sell those

    def test_40_a_question_added_later_does_not_stop_the_run(self):
        m = load("40/fill_survey_forms.py")
        survey = m.load_survey(next(ROOT.glob("40-*/survey.json")))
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
        call = next(iter(sorted((next(ROOT.glob("51-*")) / "samples").glob("*.wav"))))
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
        for path in sorted(ROOT.glob("[0-9][0-9]-*/**/*")):
            if path.suffix not in (".py", ".json", ".md") or {"out", ".venv", "node_modules"} & set(path.parts) \
                    or path.parts[len(ROOT.parts)].startswith("61-"):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for found in re.finditer(r'(?:"speed": |\bspeed=|--speed |SPEED = |[Ss]peed )(\d\.\d+)', text):
                if float(found[1]) not in (0.8, 1.0, 1.2):
                    wrong.append(f"{path.relative_to(ROOT)}: {found[0]}")
            wrong += [f"{path.relative_to(ROOT)}: M??_SPEED"] * bool(re.search(r"\bM(?:IN|AX)_SPEED\b", text))
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
