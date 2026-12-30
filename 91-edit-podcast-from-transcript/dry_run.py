"""Test edit_podcast.py against a pretend Prisma and Timbre service. No network.

    python dry_run.py edit_podcast.py transcribe --out out/test
    python dry_run.py edit_podcast.py cut --transcript sample_edit.txt --out out/test
    python dry_run.py selftest

The first two lines write the transcript of the practice recording and cut it. The third checks which edits
are accepted and refused, and that the sound you keep is not changed.

The pretend Prisma service returns what Prisma heard in each part of sample_podcast.wav on a real run, saved in
sample_prisma.json. Any other sound is "heard" as a fixed Hindi sentence ("this is a sample dry-run transcript").
The pauses, the cuts and the edited audio are the real ones.

For make-sample, the pretend Timbre service sends back a quiet beep whose length grows with the text
(about 0.08 s per character, like a real voice).

Every request a real run would have sent is saved to out/dry_run_requests.json, and the last line printed says
how many characters a real run would use.
"""

from __future__ import annotations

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
HEARD: dict[str, str] = json.loads((HERE / "sample_prisma.json").read_text(encoding="utf-8"))["heard"]
LOG: list[dict] = []


class FakeResponse:
    status_code = 200

    def __init__(self, content: bytes, payload: dict | None = None):
        self.content = content
        self.payload = payload
        self.text = ""

    def json(self) -> dict:
        if self.payload is None:
            raise ValueError("not JSON")
        return self.payload


def fake_wav(text: str, cfg: dict, speed: float) -> bytes:
    """A beep as long as the line would take to say, in the format the script asked for."""
    rate = cfg.get("sample_rate", 48000)
    seconds = max(0.3, len(text) * SECONDS_PER_CHAR / speed)
    n = int(rate * seconds)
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
    if "/stt/" in url:  # Prisma speech-to-text: the saved answer for this part of the recording
        name = files["audio_file"][0]
        LOG.append({"url": url, "form": dict(data or {}), "file": name})
        return FakeResponse(b"", {"success": True, "transcript": HEARD.get(name, DRY_RUN_TRANSCRIPT)})
    body = json or {}  # Timbre 3 text-to-speech: a beep instead of a voice
    LOG.append({"url": url, "body": body})
    return FakeResponse(fake_wav(body.get("text", ""), body.get("audio_config", {}), body.get("speed", 1.0)))


def selftest() -> None:
    """Checks that need no key and no saved answers."""
    import numpy as np

    sys.path.insert(0, str(HERE))
    import edit_podcast as ep

    def runs(old: str, new: str):
        return ep.deleted_runs(ep.split_words(old), ep.split_words(new))

    for old, new, want in (
        ("one oven and basically no customers", "one oven and no customers", [(3, 4)]),
        ("we learnt, we learnt to bake", "we learnt to bake", [(0, 2)]),  # a repeat: the first try goes
        ("so, um, we began.", "So we began", [(1, 2)]),  # commas and capitals don't count
        ("मेरी दुकान असल में पुरानी है।", "मेरी दुकान पुरानी है", [(2, 4)]),
        ("a b c", "", [(0, 3)]),
        ("one oven", "one big oven", None),
        ("one oven", "oven one", None),
        ("कि", "की", None),
    ):
        assert runs(old, new) == want, f"{old!r} -> {new!r}: {runs(old, new)}, not {want}"
    print("  ok  deleted words are found; added, moved and changed words are not taken for deletions")

    lines = [{"line": n, "text": text} for n, text in enumerate(("Hello there.", "", "We bake bread."), 1)]
    start = "[1 00:00] Hello there.\n[2 00:02] (no words heard)\n"
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "transcript.txt"

        def edits(text: str):
            path.write_text(text, encoding="utf-8")
            return ep.read_edits(path, lines)

        assert edits("# a note\n" + start) == {3: None}
        assert edits(start.replace(" (no words heard)", "") + "[3 00:04] We bake") == {2: None, 3: [(2, 3)]}
        for bad in (start + "[3 00:04] We bake bread.", "", start + "We bake", start + "[9 00:04] We", start + "[1 00:00] Hello",
                    start + "[3 00:04] We bake good bread.", start.replace("(no words heard)", "ha ha")):
            try:
                edits(bad)
            except ValueError:
                continue
            raise AssertionError(f"This edit should be refused: {bad!r}")
    print("  ok  7 kinds of edit it can't do are refused")

    path = HERE / "sample_podcast.wav"
    before = path.read_bytes()
    samples, rate = ep.read_recording(path)
    found = ep.find_lines(samples, rate, 0.35)
    parts = ep.parts_left([{"a": ln["from"], "b": ln["to"]} for ln in found[3::4]], 0, len(samples))
    out, at, fade = ep.join(samples, parts, rate), 0, round(ep.FADE_S * rate)
    for a, b in parts:
        assert (out[at + fade:at + b - a - fade] == samples[a + fade:b - fade]).all(), "a kept part was changed"
        assert not out[at] or a == 0, "a join doesn't start at silence, so it could click"
        at += b - a
    assert at == len(out) and path.read_bytes() == before
    print(f"  ok  {len(parts)} kept parts are the same as in the recording, apart from {ep.FADE_S * 1000:.0f} ms fades")

    for name, sound in (("silence", np.zeros((3 * rate, 1), "<i2")), ("nothing", np.zeros((0, 1), "<i2")),
                        ("steady noise", np.random.default_rng(1).normal(0, 2000, (5 * rate, 1)).astype("<i2"))):
        try:
            ep.find_lines(sound, rate, 0.35)
        except ValueError:
            continue
        raise AssertionError(f"{name} should be refused")
    print("  ok  silence, steady noise and an empty recording are refused")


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
        print(f"[dry run] {len(LOG)} request(s), {chars} characters")


if __name__ == "__main__":
    main()
