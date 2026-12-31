"""Check the awkward cases: too long, no gap, two descriptions that collide, no sound, and re-runs. No key, no network.

    python check_fitting.py

It makes a small test video with ffmpeg and runs the program on it with the pretend service from dry_run.py.
"""

from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import add_audio_description as ad  # noqa: E402

Result = tuple[int, str, list[dict]]


def run(folder: Path, video: Path, text: str, dialogue: str | None = None, *extra: str) -> Result:
    """One test run of the add command. Returns the exit code, everything printed, and the rows of report.csv."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "d.txt").write_text(text, encoding="utf-8")
    command = [sys.executable, str(HERE / "dry_run.py"), str(HERE / "add_audio_description.py"), "add", "--video", str(video),
               "--descriptions", str(folder / "d.txt"), "--out", str(folder / "out"), "--poll", "0", *extra]
    if dialogue:
        (folder / "d.srt").write_text(dialogue, encoding="utf-8")
        command += ["--dialogue", str(folder / "d.srt")]
    done = subprocess.run(command, cwd=folder, capture_output=True, text=True, encoding="utf-8",
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    report = folder / "out" / "report.csv"
    rows = []
    if report.exists():
        with open(report, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    return done.returncode, done.stdout + done.stderr, rows


def srt(*spans: tuple[float, float]) -> str:
    def t(s: float) -> str:
        return f"00:00:{int(s):02d},{round(s % 1 * 1000):03d}"
    return "\n".join(f"{n}\n{t(a)} --> {t(b)}\nHello\n" for n, (a, b) in enumerate(spans, 1))


def sound_of(video: Path, folder: Path, track: int = 0) -> np.ndarray:
    wav = folder / f"sound{track}.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(video), "-map", f"0:a:{track}", "-ac", "1",
                    "-ar", "48000", str(wav)], check=True)
    with wave.open(str(wav)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float)


def rms(sound: np.ndarray, start: float, end: float) -> float:
    return float(np.sqrt((sound[int(start * 48000):int(end * 48000)] ** 2).mean()))


def check_rules() -> None:
    """The fitting rules, without files."""
    free = ad.free_time([(2, 4), (3, 6), (9, 10)], 12, 0.2)  # lines that overlap count as one
    assert np.allclose(free, [(0, 1.8), (6.2, 8.8), (10.2, 12)]), free
    assert ad.free_time([], 5, 0.2) == [(0.0, 5)] and ad.free_time([(0, 5)], 5, 0.2) == []
    assert ad.free_time([(15, 17)], 10, 0.2) == [(0.0, 10)]  # a gap never goes past the end of the video
    assert ad.best_start(free, 7.0, 1.5, 2) == 7.0  # fits where it was written
    assert abs(ad.best_start(free, 7.0, 2.4, 2) - 6.4) < 1e-6  # moves earlier, to end before the next line
    assert ad.best_start(free, 7.0, 2.7, 2) is None  # longer than the gap
    assert ad.best_start(free, 3.0, 1.0, 1) is None and ad.best_start(free, 3.0, 1.0, 2.5) is not None
    late = ad.why_not({"want": 28.0, "text": "x" * 50}, [(20.0, 30.0)], 5.0, 2.0, [])
    assert "0:25.0 or earlier" in late, late
    short = [(0.0, 5.0), (9.0, 9.7)]
    assert "only 0.7s long" in ad.why_not({"want": 9.3, "text": "x"}, short, 0.0, 0.5, [])
    assert "someone is speaking" in ad.why_not({"want": 7.0, "text": "x"}, short, 0.0, 0.5, [])
    assert "only 0.4s are left" in ad.why_not({"want": 4.6, "text": "x"}, short, 0.0, 0.0, [])
    rng = np.random.default_rng(92)
    for _ in range(3000):  # whatever the numbers, a description never touches dialogue or another description
        busy = [(s, s + rng.uniform(0.2, 6)) for s in rng.uniform(0, 60, 8)]
        free, taken = ad.free_time(busy, 60, ad.BREATH), []
        for want in np.sort(rng.uniform(0, 60, 6)):
            length = rng.uniform(0.5, 6)
            at = ad.best_start(free, want, length, 2)
            if at is None:
                continue
            assert abs(at - want) <= 2.001 and at >= 0 and at + length <= 60.001
            assert all(at + length <= a - ad.BREATH + 1e-6 or at >= b + ad.BREATH - 1e-6 for a, b in busy)
            assert all(at + length <= a - ad.APART + 1e-6 or at >= b + ad.APART - 1e-6 for a, b in taken)
            taken.append((at, at + length))
            free = ad.cut_out(free, at, at + length)
    print("  ok  3,000 random films: no description touches dialogue or another description")


def check_too_long(video: Path, folder: Path) -> None:
    text = "0:06 Short words.\n0:11 " + "This one goes on and on. " * 4
    code, said, rows = run(folder, video, text, srt((1, 5), (10, 10.8), (14, 19)))
    assert code == 0 and [r["added"] for r in rows] == ["yes", "NO"], said
    assert "Shorten it to about" in said and "1 of 2" in said, said
    print("  ok  a description too long for its gap is left out, and the message says how much to cut")


def check_no_gap(video: Path, folder: Path) -> None:
    code, said, rows = run(folder, video, "0:06 A door opens.", srt((0.2, 19.9)))
    assert code != 0 and "None of the 1 description(s) fits" in said and "0 characters" in said, said
    assert not (folder / "out" / "described.mp4").exists() and rows[0]["added"] == "NO"
    print("  ok  no gap at all: no video is made, and nothing is sent to Timbre")


def check_collision(video: Path, folder: Path) -> None:
    code, said, rows = run(folder, video, "0:06 A big red door opens slowly.\n0:06.5 A small dog runs in.", srt((1, 5), (9.4, 19)))
    assert code == 0 and [r["added"] for r in rows] == ["yes", "NO"] and "already in this gap" in said, said
    code, said, rows = run(folder, video, "0:06 A big red door opens slowly.\n0:07 A small dog runs in.", srt((1, 5), (13, 19)))
    assert code == 0 and [r["added"] for r in rows] == ["yes", "yes"] and rows[1]["start"] > rows[0]["end"], said
    print("  ok  two descriptions at the same time: the second moves if it can, and is left out if it can't")


def check_no_sound(video: Path, folder: Path) -> None:
    folder.mkdir()
    silent = folder / "silent.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(video), "-an", "-c:v", "copy", str(silent)], check=True)
    code, said, _ = run(folder, silent, "0:06 A door opens.")
    assert code == 0 and "no sound" in said and "[dry run] 1 request(s)" in said, said
    sound = sound_of(folder / "out" / "described.mp4", folder)
    assert rms(sound, 1, 5) < 5 and rms(sound, 6.2, 7) > 200
    print("  ok  a video without sound: Prisma is not asked, and the result has only the descriptions")


def check_mix(video: Path, folder: Path) -> None:
    code, said, _ = run(folder, video, "0:06 A door opens.", srt((1, 5), (12, 19)), "--keep-original")
    assert code == 0, said
    out = folder / "out" / "described.mp4"
    before, after, kept = sound_of(video, folder), sound_of(out, folder), sound_of(out, folder, 1)
    for a, b in ((1, 5), (12, 19)):  # the same loudness as before while people speak
        assert abs(rms(after, a, b) / rms(before, a, b) - 1) < 0.05
    assert abs(rms(kept, 6.2, 7) / rms(before, 6.2, 7) - 1) < 0.05
    assert abs(ad.look_at(out)["seconds"] - 20) < 0.1
    print("  ok  the dialogue keeps its loudness, the length stays the same, and --keep-original adds a second track")


def check_wrong_files(video: Path, folder: Path) -> None:
    """Mistakes that would put a description over dialogue, or waste a request, stop the program before anything is sent."""
    good = srt((1, 5), (10, 12))
    old_format = folder / "old.avi"
    folder.mkdir()
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(video), "-t", "2", "-c:v", "huffyuv", "-c:a", "pcm_s16le",
                    str(old_format)], check=True)
    for n, (film, text, dialogue, expected) in enumerate((
            (video, "0:06 A door opens.", good.replace("00:00:10,000 -->", "00:00:10,000 ->"), "can't read the time"),
            (video, "0:06 A door opens.", good.replace("00:00:10,000 -->", "00:00:10,000 \u2014>"), "can't read the time"),
            (video, "0:06 A door opens.", srt((1, 5), (30, 32)), "but the video ends at 0:20.0"),
            (video, "0:06 - 0:09 A door opens.", good, "has two times"),
            (old_format, "0:01 A door opens.", None, "Convert the video first"))):
        code, said, _ = run(folder / str(n), film, text, dialogue)
        assert code != 0 and expected in said and "[dry run] 0 request(s)" in said, said
    print("  ok  a mistyped time, subtitles of another video and a picture MP4 can't hold are caught before anything is sent")


def check_rerun(video: Path, folder: Path) -> None:
    lines, clips = srt((1, 5), (18, 19)), folder / "out" / "clips"
    run(folder, video, "0:06 A door opens.\n0:12 Rain falls.", lines)
    code, said, _ = run(folder, video, "0:06 A door opens.\n0:09 A dog barks.\n0:12 Rain falls.", lines)
    assert code == 0 and "[dry run] 1 request(s), 12 characters" in said, said  # only the new one is sent
    code, said, _ = run(folder, video, "0:12 Rain falls.", lines)
    names = [p.name for p in clips.iterdir()]
    assert "0 characters" in said and len(names) == 1, said
    assert names[0].startswith("test-")  # a beep can't be taken for a real clip
    (folder / "out" / "about.json").write_text(json.dumps({"test_run": False}), encoding="utf-8")
    code, said, _ = run(folder, video, "0:12 Rain falls.", lines)
    assert code != 0 and "holds the result of a real run" in said, said
    print("  ok  re-runs send only new text, old clips are cleaned up, and a test never replaces a real result")


def main() -> None:
    check_rules()
    if not shutil.which("ffmpeg"):
        print("Note: ffmpeg is not installed, so the 7 checks on a real video were skipped.")
        return
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as name:
        folder = Path(name)
        video = folder / "film.mp4"  # 20 seconds of a grey picture and a steady tone
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-f", "lavfi", "-i", "color=gray:s=160x90:r=10:d=20",
                        "-f", "lavfi", "-i", "sine=f=300:d=20:r=48000", "-pix_fmt", "yuv420p", "-c:a", "aac", str(video)], check=True)
        checks = (check_too_long, check_no_gap, check_collision, check_no_sound, check_mix, check_wrong_files, check_rerun)
        with ThreadPoolExecutor(3) as pool:
            for job in [pool.submit(check, video, folder / check.__name__) for check in checks]:
                job.result()
    print("All checks passed.")


if __name__ == "__main__":
    main()
