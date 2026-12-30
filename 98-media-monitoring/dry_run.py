"""Test monitor_media.py against a pretend Prisma and Timbre service. No network.

    python dry_run.py monitor_media.py monitor --out out/test
    python dry_run.py selftest

The first line looks for the names in the practice programmes. The second checks the parts that need no recording
of words: reading names, cutting a programme into pieces, never sending a piece twice, and removing old clips.

The pretend Prisma service returns what Prisma heard in each piece of the practice programmes on a real run, saved in
sample_prisma.json. Any other sound is "heard" as a fixed Hindi sentence ("this is a sample dry-run transcript").
The splitting, the search, the clips and the report are the real ones.

For make-sample, the pretend Timbre service sends back a quiet beep whose length grows with the text
(about 0.08 s per character, like a real voice). Evon is not pretended, so a test run can't use --tone.

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last line printed says
how many characters a real run would use.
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
HEARD: dict[str, str] = json.loads(SAVED.read_text(encoding="utf-8"))["heard"] if SAVED.exists() else {}
LOG: list[dict] = []
UNKNOWN: list[str] = []  # pieces of sound with no saved answer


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
    if "/stt/" in url:  # Prisma speech-to-text: the saved answer for this piece of sound
        name = files["audio_file"][0]
        LOG.append({"url": url, "form": dict(data or {}), "file": name})
        if name.removeprefix("test-").removesuffix(".wav") not in HEARD:
            UNKNOWN.append(name)
        return FakeResponse(b"", {"success": True, "transcript": HEARD.get(name.removeprefix("test-").removesuffix(".wav"), DRY_RUN_TRANSCRIPT)})
    body = json or {}  # Timbre 3 text-to-speech: a beep instead of a voice
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {}), body.get("speed", 1.0)))


def selftest() -> None:
    """Checks that need no key and no saved answers."""
    import numpy as np

    sys.path.insert(0, str(HERE))
    import monitor_media as mm

    def names_from(text: str) -> list[dict]:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "names.txt"
            path.write_text(text, encoding="utf-8")
            return mm.read_names(path)

    def found(text: str, names: str) -> list[str]:
        return [m["name"] for m in mm.find_names([w for w, _, _ in mm.words_of(text)], names_from(names))]

    for text, names, want in (
        ("ज़ोर्विका।", "ज़ोर्विका", ["ज़ोर्विका"]),  # a Hindi full stop right after the name
        ("यह ज़ोर्\u200dविका है", "ज़ोर्विका", ["ज़ोर्विका"]),  # an invisible joiner inside it
        ("Café Mélange opened", "Cafe Melange", ["Cafe Melange"]),  # accents
        ("चैनल १२ देखिए", "चैनल 12", ["चैनल 12"]),  # Hindi digits
        ("चैनल 125 देखिए", "चैनल 12", []),  # part of a longer number
        ("झूलों और झूले", "झूला", ["झूला", "झूला"]),  # Hindi endings
        ("இன்று தரங்கம் வந்தது", "தரங்கம்", ["தரங்கம்"]),  # a script the search by sound can't read: exact spelling only
        ("இன்று தரங்கன் வந்தது", "தரங்கம்", []),
        ("Tejaswini came", "Tejas", []),  # part of a longer word
        ("Zorvika’s launch", "Zorvika", ["Zorvika"]),
        ("Chai तरंग अच्छी है", "Chai Tarang, चाय तरंग", ["Chai Tarang"]),  # half of the name in each script
        ("चाय Tarang अच्छी है", "Chai Tarang, चाय तरंग", ["Chai Tarang"]),
        ("Chai Tarang opened", '1. "Chai Tarang"', ["Chai Tarang"]),  # a numbered list with quotes
        ("तारा मंडल देखने गए, तारा आई", "exact: Tara, तारा\nnot: Tara Mandal, तारा मंडल", ["Tara"]),
    ):
        assert found(text, names) == want, f"{names!r} in {text!r}: {found(text, names)}, not {want}"
    text = "यह ज़ोर्\u200dविका है"
    assert [text[a:b] for _, a, b in mm.words_of(text)] == text.split(), "positions don't fit the original text"
    print("  ok  Hindi full stops, joiners, digits, accents and endings; no hits inside longer words")

    broken = ("", "# only a note", "not: Tara", "Tara\nTara, तारा", "Tara\n,,", "exact:", "Zorvika; ज़ोर्विका", "Zorvika: ज़ोर्विका",
              "Zorvika - ज़ोर्विका", "exact Tara", "Zorvika\nज़ोर्विका")
    for bad in broken:
        try:
            names_from(bad)
        except ValueError:
            continue
        raise AssertionError(f"This list should be refused: {bad!r}")
    print(f"  ok  {len(broken)} kinds of broken name list are refused")

    text = "नमस्ते। ज़ोर्विका की मरम्मत धीमी है। फिर भी लोग लेते हैं। अब मौसम।"
    asked = [{"excerpt": mm.excerpt(text, text.index("ज़ो"), text.index(" की"))}] * 4
    assert asked[0]["excerpt"] == "ज़ोर्विका की मरम्मत धीमी है। फिर भी लोग लेते हैं।", asked[0]
    answer = {"items": [{"id": 1, "tone": "negative", "quote": "मरम्मत धीमी है"}, {"id": 2, "tone": "critical", "quote": "बहुत खराब है"},
                        {"id": 3, "tone": "angry", "quote": "मरम्मत धीमी है"}]}
    assert [x["tone"] for x in mm.read_tones(json.dumps(answer), asked)] == ["critical"] + ["not labelled"] * 3
    assert mm.read_tones("not JSON", asked[:1]) == [{"tone": "not labelled", "quote": ""}]
    print("  ok  a label from Evon is dropped if its quote is not in the transcript")

    rate, rng = 16000, np.random.default_rng(1)

    def talk(seconds: float) -> np.ndarray:
        return rng.normal(0, 3000, round(seconds * rate))

    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "in").mkdir()

        def save(name: str, sound: np.ndarray, channels: int = 1) -> None:
            with wave.open(str(root / "in" / name), "wb") as w:
                w.setnchannels(channels)
                w.setsampwidth(2)
                w.setframerate(rate)
                w.writeframes(np.repeat(sound.astype("<i2"), channels).tobytes())

        quiet = np.zeros(round(0.5 * rate))
        save("pauses.wav", np.concatenate([talk(9), quiet, talk(8), quiet, talk(9)]), channels=2)
        save("no_pauses.wav", talk(40))
        save("silent.wav", np.zeros(20 * rate))
        by_name = {p.label: p.split() for p in mm.open_programmes(root / "in", root)}
        cuts = [p["upto"] for p in by_name["pauses.wav"]]
        assert len(cuts) == 3 and 9 < cuts[0] < 9.5 and 17.5 < cuts[1] < 18.1, f"cuts are not in the pauses: {cuts}"
        steady = by_name["no_pauses.wav"]
        assert all(p["upto"] - p["at"] <= mm.LONGEST_S + mm.OVERLAP_S for p in steady) and abs(steady[-1]["upto"] - 40) < 0.05
        assert all(abs(a["upto"] - b["at"] - mm.OVERLAP_S) < 0.03 for a, b in zip(steady, steady[1:])), "pieces should overlap"
        assert by_name["silent.wav"] == [], "silence should not be sent"
        print("  ok  cuts fall in pauses; without pauses the pieces overlap; silence is not sent")

        def go(command: str = "monitor", names: str = "नमूना") -> int:
            (root / "names.txt").write_text(names, encoding="utf-8")
            sys.argv = ["monitor_media.py", command, "--programmes", str(root / "in"), "--names", str(root / "names.txt"), "--out", str(root / "out")]
            before = len(LOG)
            with contextlib.redirect_stdout(io.StringIO()):
                mm.main()
            return len(LOG) - before

        assert go("count") == 0 and not (root / "out").exists(), "count must send nothing"
        first = go()
        clips = set((root / "out/clips").iterdir())
        assert first == 3 + len(steady) and clips
        assert go() == 0, "a second run must send nothing"
        (root / "in/pauses.wav").rename(root / "in/renamed.wav")
        assert go() == 0, "a renamed file must not be sent again"
        assert clips.isdisjoint((root / "out/clips").glob("pauses*")) or not list((root / "out/clips").glob("pauses*")), "old clips stay"
        save("new.wav", talk(5))
        assert go() == 1, "only the new recording is sent"
        mine = root / "out/clips/my own notes.txt"
        mine.write_text("keep", encoding="utf-8")
        assert go(names="कुछ नहीं") == 0 and list((root / "out/clips").iterdir()) == [mine], "old clips go, your own files stay"
        go()
        (root / "out").rename(root / "in/report")  # a report kept among the recordings: its clips are not programmes
        assert list((root / "in/report/clips").glob("*.wav")) and go("count") == 0
        with contextlib.redirect_stdout(io.StringIO()):
            labels = [p.label for p in mm.open_programmes(root / "in", root)]
        assert not [label for label in labels if "clips" in label], "own clips are read as programmes"
        (root / "in/report").rename(root / "out")
        saved = json.loads((root / "out/heard.json").read_text(encoding="utf-8"))
        assert all(k.startswith("test-") for k in saved), "pretend answers must be marked"
        os.environ.pop("TIMBRE_DRY_RUN")
        real = mm.Heard(root / "out", "indic-auto")
        assert not any(real.key(p.read(x["at"], x["upto"]), p.rate) in real.saved for p in mm.open_programmes(root / "in", root) for x in p.split())
        os.environ["TIMBRE_DRY_RUN"] = "1"
    print("  ok  nothing is sent twice; pretend answers are never used in a real run; old clips are removed")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    os.environ.setdefault("GNANI_API_KEY", "vach_dry_run_key")
    os.environ["TIMBRE_DRY_RUN"] = "1"
    requests.post = fake_post  # every request goes to the pretend service instead of Gnani
    if sys.argv[1] == "selftest":
        selftest()
        return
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
        if UNKNOWN:
            print(f"[dry run] {len(UNKNOWN)} piece(s) of sound have no saved answer, so a made-up sentence was used for them. "
                  "The mentions above mean nothing for your own recordings or another --language: run it for real.")
        print(f"[dry run] {len(LOG)} request(s), {chars} characters")


if __name__ == "__main__":
    main()
