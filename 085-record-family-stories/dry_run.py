"""Test record_stories.py against a pretend Prisma and Timbre service. No network.

    python dry_run.py record_stories.py questions --out out/test/questions
    python dry_run.py record_stories.py book --no-names --out out/test
    python dry_run.py selftest

For the practice recordings, the pretend Prisma returns what Prisma heard on a real run, saved in sample_prisma.json.
Your own recordings are "heard" as a fixed Hindi sentence ("this is a sample dry-run transcript"). The pretend Timbre
sends back a quiet beep whose length grows with the text (about 0.08 s per character). Evon is not pretended, so add
--no-names to the book command. Finding the pauses, marking the numbers, copying the recordings and making the page are real.

selftest checks, in under a minute, that recordings and corrections are never changed, that an unusable recording is
reported, and that a test run is never mixed with a real one.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last line printed says how many
characters a real run would use.
"""

from __future__ import annotations

import contextlib
import io
import json
import math
import os
import runpy
import struct
import sys
import tempfile
import wave
from pathlib import Path

import requests

SECONDS_PER_CHAR = 0.08  # measured on live Timbre 3 audio (Hindi)
DRY_RUN_TRANSCRIPT = "यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।"  # what fake Prisma (speech-to-text) returns
HERE = Path(__file__).resolve().parent
SAVED = HERE / "sample_prisma.json"
HEARD: dict[str, str] = {}  # filled only for the practice recordings
LOG: list[dict] = []


class FakeResponse:
    status_code = 200
    text = ""

    def __init__(self, content: bytes, payload: dict | None = None):
        self.content = content
        self.payload = payload

    def json(self) -> dict:
        if self.payload is None:
            raise ValueError("not JSON")
        return self.payload


def fake_wav(text: str, cfg: dict, speed: float) -> bytes:
    """A beep as long as the line would take to say, in the format the script asked for."""
    rate = cfg.get("sample_rate", 48000)
    n = int(rate * max(0.3, len(text) * SECONDS_PER_CHAR / speed))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(cfg.get("num_channels", 1))
        w.setsampwidth(cfg.get("sample_width", 2))
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(800 * math.sin(i / 20))) for i in range(n)))
    data = bytearray(buf.getvalue())
    # The real API writes an "unknown length" header; copy that so the header fix gets tested too.
    data[4:8] = data[40:44] = struct.pack("<I", 0xFFFFFFFF)
    return bytes(data)


def fake_post(url, headers=None, json=None, timeout=None, data=None, files=None, **_):
    if "/stt/" in url:  # Prisma speech-to-text
        name = files["audio_file"][0]
        LOG.append({"url": url, "form": dict(data or {}), "file": name})
        return FakeResponse(b"", {"success": True, "transcript": HEARD.get(name, DRY_RUN_TRANSCRIPT)})
    body = json or {}  # Timbre 3 text-to-speech: a beep instead of a voice
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {}), body.get("speed", 1.0)))


# ---------------------------------------------------------------------------
# selftest: each check below gets the program as rs, and an empty folder
# ---------------------------------------------------------------------------

RATE = 16000


class Stopped(BaseException):
    """Stands in for Ctrl+C."""


def talk(seconds: float, seed: int = 1):  # noise that rises and falls like speech
    import numpy as np

    t = np.arange(round(seconds * RATE)) / RATE
    return np.random.default_rng(seed).normal(0, 3000, len(t)) * (0.15 + np.abs(np.sin(2 * np.pi * 1.5 * t)))


def quiet(seconds: float):
    import numpy as np

    return np.random.default_rng(9).normal(0, 8, round(seconds * RATE))


def save(path: Path, sound) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(sound.astype("<i2").tobytes())


def encode(path: Path, sound, codec: str) -> None:
    """An M4A or MP3 of the sound, as a phone would save it."""
    import av
    import numpy as np

    with av.open(str(path), "w") as f:
        stream = f.add_stream(codec, rate=RATE, layout="mono", bit_rate=64000)
        frame = av.AudioFrame.from_ndarray(sound.astype(np.int16)[None], format="s16", layout="mono")
        frame.sample_rate = RATE
        for packet in [*stream.encode(frame), *stream.encode(None)]:
            f.mux(packet)


def go(rs, root: Path, *more: str, command: str = "book", error: str = "") -> int:
    """Run the program on root/in with root/family.json. Returns how many requests it sent."""
    family = root / "family.json"
    if not family.exists():
        settings = json.loads((HERE / "family.json").read_text(encoding="utf-8")) | {"agreed": "31 December 2026"}
        family.write_text(json.dumps(settings), encoding="utf-8")
    options = {"book": ["--no-names", "--family", str(family), "--recordings", str(root / "in"), "--out", str(root / "out")],
               "questions": ["--family", str(family), "--out", str(root / "out")], "make-sample": []}
    sys.argv = ["record_stories.py", command, *options[command], *more]  # a repeated option replaces the one before it
    before, printed = len(LOG), io.StringIO()
    try:
        with contextlib.redirect_stdout(printed):
            rs.main()
    except (ValueError, OSError, rs.TimbreError) as err:
        assert error and error in str(err), f"stopped with {err!r}, expected {error!r}"
    else:
        assert not error, f"this should stop: {error}"
    go.printed = printed.getvalue()
    return len(LOG) - before


def check_marks(rs, root: Path) -> None:
    """numbers, years and names are marked, and no word is changed"""
    for text, names, want in (
        ("शादी उन्नीस सौ बासठ में हुई", [], "शादी {उन्नीस सौ बासठ?} में हुई"),
        ("नहीं नहीं, तिरसठ में", [], "नहीं नहीं, {तिरसठ?} में"),
        ("एक दिन आठवीं कक्षा में", [], "एक दिन {आठवीं?} कक्षा में"),  # "one day" is not a number to check
        ("१९६२ या 1963", [], "{१९६२?} या {1963?}"),
        ("सन बासट में", [], "सन {बासट?} में"),  # a misspelled year
        ("नाइनटीन सिक्सटी टू में", [], "{नाइनटीन सिक्सटी टू?} में"),
        ("कमला और कमलापुर", ["कमला"], "{कमला?} और कमलापुर"),  # not inside a longer word
        ("राम और रामू", ["राम", "रामू"], "{राम?} और {रामू?}"),
        ("सेक्टर 14 में", ["सेक्टर 14"], "सेक्टर {14?} में"),
        *((f"{w} में", [], f"{{{w}?}} में") for w in "पंचानबे पचानबे छियानबे इक्यानबे सत्तानबे अट्ठानबे निन्यानबे पिचहत्तर पिचासी".split()),
    ):
        assert rs.mark(text, names) == want, f"{rs.mark(text, names)!r}, not {want!r}"
        assert rs.MARK_RE.sub(r"\1", rs.mark(text, names)) == text, "marking changed a word"


def check_pauses(rs, root: Path) -> None:
    """a 9-minute recording is cut into short lines, silences are left out, and a little speech is found"""
    import numpy as np

    sound = np.concatenate([p for n in range(12) for p in (talk(40, n), quiet(9 if n % 2 else 1.5))])
    lines, problem = rs.find_lines(sound)
    assert not problem and all(b - a <= 29 for a, b in lines), "a line is too long for Prisma"
    covered = sum(b - a for a, b in lines)
    assert 480 <= covered <= 480 + 12 * 1.5, f"8 minutes of talk, but {covered:.0f} s would be sent"
    assert all(a[1] <= b[0] + 1e-6 for a, b in zip(lines, lines[1:])), "lines overlap"
    lines, problem = rs.find_lines(np.concatenate([quiet(400), talk(3), quiet(10), talk(3), quiet(200)]))
    assert not problem and sum(b - a for a, b in lines) < 12, f"6 s of speech in 10 minutes: {problem or lines}"
    steady = np.random.default_rng(2).normal(0, 2000, 600 * RATE)
    for noise, why in ((quiet(5) * 0, "silent"), (steady[:5 * RATE], "steady"), (steady, "steady"), (talk(0.4), "shorter")):
        assert why in rs.find_lines(noise)[1], why


def check_nothing_changes(rs, root: Path) -> None:
    """recordings are never changed, corrections stay, nothing is sent twice, and text is escaped"""
    import numpy as np

    settings = json.loads((HERE / "family.json").read_text(encoding="utf-8"))
    settings |= {"title": '<script src=x>alert("x")</script>', "agreed": "31 December 2026"}
    (root / "family.json").write_text(json.dumps(settings), encoding="utf-8")
    save(root / "in/1 home & garden.wav", talk(6))
    save(root / "in/2.wav", np.random.default_rng(3).normal(0, 2000, 5 * RATE))
    before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in (root / "in").iterdir()}
    assert go(rs, root) == 1, "the recording with only noise must not be sent"
    words, page = root / "out/words.txt", root / "out/book/index.html"
    assert "लिखे नहीं जा सके" in words.read_text(encoding="utf-8"), "an unusable recording must be reported"
    words.write_text(words.read_text(encoding="utf-8").replace("नमूना", "<b>सुधारा</b> & {1962?}"), encoding="utf-8")
    save(root / "in/3.wav", talk(6, 3))
    assert go(rs, root) == 1, "only the new recording is sent"
    text = page.read_text(encoding="utf-8")
    assert '&lt;b&gt;सुधारा&lt;/b&gt; &amp; <mark class="check">1962</mark>' in text, "a correction was lost or not escaped"
    assert "<b>" not in text and "<script src" not in text and "alert(&quot;x" in text and "http" not in text
    assert go(rs, root) == 0, "nothing is sent twice"
    for name, (data, changed) in before.items():
        assert (root / "in" / name).read_bytes() == data == (root / "out/book/recordings" / name).read_bytes()
        assert (root / "in" / name).stat().st_mtime_ns == changed, "a recording was touched"


def check_words_match(rs, root: Path) -> None:
    """a run stopped halfway, or a recording replaced during it, never puts old words beside a new recording"""
    save(root / "in/1.wav", talk(6))
    save(root / "in/2.wav", talk(6, 2))
    real = rs.transcribe

    def stop_at_2(name, *rest):
        if name.startswith("2"):
            raise Stopped
        return real(name, *rest)

    rs.transcribe = stop_at_2
    try:
        go(rs, root)
        raise AssertionError("not stopped")
    except Stopped:
        pass
    finally:
        rs.transcribe = real
    save(root / "in/1.wav", talk(6, 5))
    go(rs, root, error="different recording called 1.wav")
    save(root / "in/1.wav", talk(6))

    def replace_3(name, *rest):
        if name.startswith("3"):
            save(root / "in/3.wav", talk(5, 7))
        return real(name, *rest)

    save(root / "in/3.wav", talk(6, 3))
    rs.transcribe = replace_3
    try:
        go(rs, root, error="3.wav changed while")
    finally:
        rs.transcribe = real
    assert "3.wav" not in (root / "out/words.txt").read_text(encoding="utf-8")


def check_bad_copy(rs, root: Path) -> None:
    """a copy that fails leaves nothing broken in the book, and the next run works"""
    save(root / "in/1.wav", talk(6))
    real = rs.shutil.copy2

    def half(source, target, **_):
        Path(target).write_bytes(Path(source).read_bytes()[:1000])

    rs.shutil.copy2 = half
    try:
        assert go(rs, root, error="was not copied correctly") == 0, "sent before the copy was safe"
    finally:
        rs.shutil.copy2 = real
    assert not list((root / "out/book/recordings").iterdir())
    go(rs, root)
    assert (root / "out/book/recordings/1.wav").read_bytes() == (root / "in/1.wav").read_bytes()


def check_consent(rs, root: Path) -> None:
    """the made-up yes of the sample counts only for the practice recordings"""
    save(root / "in/1.wav", talk(6))
    sample = ("--family", str(HERE / "family.json"))
    assert go(rs, root, *sample, error="made-up") == 0
    copy = root / "copy.json"
    copy.write_text((HERE / "family.json").read_text(encoding="utf-8"), encoding="utf-8")
    assert go(rs, root, "--family", str(copy), error="first. When they say yes") == 0
    copy.write_text(json.dumps(json.loads(copy.read_text(encoding="utf-8")) | {"agreed": " "}), encoding="utf-8")
    assert go(rs, root, "--family", str(copy), error="first. When they say yes") == 0
    real_home, rs.HERE = rs.HERE, root.resolve() / "home"  # someone puts their own recording into the sample folder
    save(rs.HERE / "sample_recordings/1 nani.wav", talk(6))
    try:
        for name in ("family.json", "sample_script.json", "page_template.html"):
            (rs.HERE / name).write_bytes((HERE / name).read_bytes())
        assert go(rs, root, "--family", str(rs.HERE / "family.json"), "--recordings", str(rs.HERE / "sample_recordings"), error="made-up") == 0
    finally:
        rs.HERE = real_home
    assert go(rs, root, *sample, "--recordings", str(HERE / "sample_recordings"), "--out", str(root / "out2")) == 7


def check_heard_safe(rs, root: Path) -> None:
    """stopping while heard.json is written breaks nothing, and a damaged one is named"""
    save(root / "in/1.wav", talk(6))
    go(rs, root)
    heard = root / "out/heard.json"
    good, real = heard.read_bytes(), Path.write_bytes
    save(root / "in/2.wav", talk(6, 2))

    def cut_off(self, data):
        if "heard" in self.name:
            real(self, data[:20])
            raise Stopped
        return real(self, data)

    real_text = Path.write_text
    Path.write_bytes, Path.write_text = cut_off, lambda self, data, **_: cut_off(self, data.encode())
    try:
        go(rs, root)
        raise AssertionError("not stopped")
    except Stopped:
        pass
    finally:
        Path.write_bytes, Path.write_text = real, real_text
    assert heard.read_bytes() == good, "heard.json was cut off"
    go(rs, root)
    heard.write_bytes(b'{"test": tr')
    go(rs, root, error="heard.json is damaged")


def check_no_overwrite(rs, root: Path) -> None:
    """make-sample and test runs never replace files that are already there"""
    mine = root / "in/1 home.m4a"
    save(mine, talk(2))
    before = mine.read_bytes()
    assert go(rs, root, "--out", str(root / "in"), command="make-sample", error="1 home.m4a") == 0
    assert go(rs, root, "--out", str(root / "in"), "--force", command="make-sample", error="1 home.m4a") == 0  # a test run: beeps
    assert mine.read_bytes() == before
    (root / "out").mkdir()
    real = root / "out/question_1.wav"
    real.write_bytes(b"a real voice")
    go(rs, root, command="questions")
    assert real.read_bytes() == b"a real voice", "a beep replaced a real question"


def check_bad_answers(rs, root: Path) -> None:
    """an answer from Prisma or Evon that can't be used is asked for again, and never saved as "no words" """
    import types

    import openai

    answers, slept = [], rs.time.sleep
    real_post, real_llm = requests.post, openai.OpenAI
    usage = {"calls": 0, "tokens": 0}

    class Body(FakeResponse):
        def json(self):
            return json.loads(self.content)

    def reply(content):
        return types.SimpleNamespace(usage=None, choices=content if isinstance(content, list) or content is None else
                                     [types.SimpleNamespace(message=types.SimpleNamespace(content=content))])

    llm = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=lambda **_: reply(answers.pop(0)))))
    rs.time.sleep, requests.post, openai.OpenAI = lambda s: None, lambda *a, **k: Body(answers.pop(0)), lambda **_: llm
    old = {k: os.environ.get(k) for k in ("LLM_BASE_URL", "LLM_MODEL")}
    os.environ.update(LLM_BASE_URL="http://localhost:9/v1", LLM_MODEL="pretend")
    good = '{"success": true, "transcript": "हाँ"}'.encode()
    bad = (b"", b"null", b"[]", b"Bad gateway", b'{"success": false}', b'{"success": false, "transcript": ""}', b'{"transcript": null}', b'{"success": true}')
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for body in bad:
                answers[:] = [body, good]
                assert rs.transcribe("1-001.wav", talk(1), "hi-IN", "k") == "हाँ", body
                answers[:] = [body] * 4
                try:
                    rs.transcribe("1-001.wav", talk(1), "hi-IN", "k")
                    raise AssertionError(f"accepted {body!r}")
                except ValueError as err:
                    assert "Prisma sent an answer" in str(err), err
            answers[:] = [b'{"success": true, "transcript": ""}']
            assert rs.transcribe("1-001.wav", talk(1), "hi-IN", "k") == "", "no speech is a real answer"
            names = '{"lines": [{"line": 1, "names": [{"name": "कमला", "kind": "person"}, {"name": "विमला", "kind": "person"}]}]}'
            for body in ([], None, "null", "[]", '{"lines": [null]}', "{}", "not JSON"):
                answers[:] = [body, names]
                assert rs.find_names("कमला आई", usage) == ["कमला"], body
    finally:
        rs.time.sleep, requests.post, openai.OpenAI = slept, real_post, real_llm
        for k, v in old.items():
            os.environ.pop(k) if v is None else os.environ.update({k: v})


def check_names_saved(rs, root: Path) -> None:
    """names from Evon are saved, so a run that stopped doesn't ask for them again"""
    import numpy as np

    save(root / "in/1.wav", np.concatenate([talk(6), quiet(3), talk(6, 2)]))
    asked, reals = [], (rs.find_names, rs.check_evon_settings, rs.transcribe)

    def evon(text, usage):
        asked.append(text)
        if len(asked) == 2:
            raise Stopped
        return ["कमला"]

    rs.find_names, rs.check_evon_settings, rs.transcribe = evon, lambda: None, lambda name, *_: f"कमला {name[2:5]}"
    os.environ["LLM_MODEL"], old = "pretend", os.environ.get("LLM_MODEL")
    try:
        try:
            go(rs, root, "--names")
            raise AssertionError("not stopped")
        except Stopped:
            pass
        go(rs, root, "--names")
    finally:
        rs.find_names, rs.check_evon_settings, rs.transcribe = reals
        os.environ.pop("LLM_MODEL") if old is None else os.environ.update(LLM_MODEL=old)
    assert asked == ["कमला 001", "कमला 002", "कमला 002"], f"asked twice: {asked}"
    assert (root / "out/words.txt").read_text(encoding="utf-8").count("{कमला?}") == 2


def check_test_words(rs, root: Path) -> None:
    """a test run and a real book are never mixed, even without heard.json"""
    save(root / "in/1.wav", talk(6))
    go(rs, root)
    words, heard = root / "out/words.txt", root / "out/heard.json"
    os.environ.pop("TIMBRE_DRY_RUN")
    try:
        go(rs, root, error="came from a test run")
        heard.unlink()
        go(rs, root, error="came from a test run")
    finally:
        os.environ["TIMBRE_DRY_RUN"] = "1"
    words.write_text("=== 1.wav ===\n[00:00] मेरे अपने शब्द\n", encoding="utf-8")
    go(rs, root, error="holds a real book")


def check_damaged(rs, root: Path) -> None:
    """a damaged spot is skipped, the times after it stay right, and the program says how much is missing"""
    import av
    import numpy as np

    sound = np.concatenate([talk(10), quiet(4), talk(6, 2), quiet(4), talk(6, 3)])
    path = root / "1.m4a"
    encode(path, sound, "aac")
    whole = rs.find_lines(rs.read_sound(path))[0]
    with av.open(str(path)) as f:
        spots = [(p.pos, p.size) for p in f.demux(audio=0) if p.pos and 3 < float(p.pts * p.time_base) < 6]
    data = bytearray(path.read_bytes())
    for at, size in spots:
        data[at:at + size] = b"\xff" * size
    path.write_bytes(data)
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        lines = rs.find_lines(rs.read_sound(path))[0]
    assert abs(lines[-1][0] - whole[-1][0]) < 0.3, f"the last line starts at {lines[-1][0]:.1f} s, not {whole[-1][0]:.1f} s"
    assert "about 3 s" in printed.getvalue(), printed.getvalue()
    path = root / "2.mp3"
    encode(path, sound, "mp3")
    path.write_bytes(path.read_bytes()[:path.stat().st_size // 2])
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        rs.read_sound(path)
    assert "about 15 s" in printed.getvalue(), f"a half-copied MP3 gave no warning: {printed.getvalue()!r}"


def check_mistakes(rs, root: Path) -> None:
    """other mistakes stop the program before anything is sent"""
    for name in ("1.wav", "3.wav"):
        save(root / "in" / name, talk(6))
    go(rs, root)
    words = root / "out/words.txt"
    good = words.read_text(encoding="utf-8")
    for text, error in ((good.replace("[00:00]", "00:00", 1), "has no [time]"), (good + "[00:09] {आधा\n", "is left over")):
        words.write_text(text, encoding="utf-8")
        assert go(rs, root, error=error) == 0
    words.write_text(good, encoding="utf-8")
    (root / "in/3.wav").rename(root / "in/holiday.wav")
    assert go(rs, root, error="must start with the number") == 0
    (root / "in/holiday.wav").rename(root / "in/4.amr")
    assert go(rs, root, error="is not a kind of recording") == 0
    (root / "in/4.amr").unlink()
    assert go(rs, root, error="is in words.txt but not in") == 0
    settings = json.loads((root / "family.json").read_text(encoding="utf-8"))
    settings["chapters"][0]["ask_next"] = None  # no follow-up question
    (root / "family.json").write_text(json.dumps(settings), encoding="utf-8")
    go(rs, root, "--out", str(root / "q"), command="questions")
    settings["chapters"][0]["question"] = None
    (root / "family.json").write_text(json.dumps(settings), encoding="utf-8")
    assert go(rs, root, "--out", str(root / "q"), command="questions", error="needs words") == 0


def check_progress(rs, root: Path) -> None:
    """a long recording shows how far it is"""
    import numpy as np

    save(root / "in/1.wav", np.concatenate([p for n in range(25) for p in (talk(5.5, n), quiet(1.5))]))
    go(rs, root)
    assert "20 of 25 lines" in go.printed, go.printed


def selftest() -> None:
    sys.path.insert(0, str(HERE))
    import record_stories as rs

    for check in [f for name, f in globals().items() if name.startswith("check_")]:
        with tempfile.TemporaryDirectory() as folder:
            check(rs, Path(folder))
        print(f"  ok  {check.__doc__.strip()}")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every request goes to the pretend service instead of Gnani
    if sys.argv[1] == "selftest":
        selftest()
        return
    if SAVED.exists() and not any(a.startswith("--rec") for a in sys.argv):
        HEARD.update(json.loads(SAVED.read_text(encoding="utf-8"))["heard"])
    script = Path(sys.argv[1]).resolve()
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(0, str(script.parent))
    try:
        runpy.run_path(str(script), run_name="__main__")
    finally:
        out = Path("out")
        out.mkdir(exist_ok=True)
        (out / "dry_run_requests.json").write_text(json.dumps(LOG, ensure_ascii=False, indent=2), encoding="utf-8")
        chars = sum(len(r.get("body", {}).get("text", "")) for r in LOG)
        print(f"[dry run] {len(LOG)} request(s), {chars} characters")


if __name__ == "__main__":
    main()
