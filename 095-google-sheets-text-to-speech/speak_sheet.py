"""Run Code.gs, the Google Sheets text to speech script, on a CSV file on this computer. No Google account needed.

See what would be sent, without sending anything:
    python3 speak_sheet.py count
Make the audio for real (Gnani Timbre 3 speaks, a pretend Google Drive saves the files in out/audio):
    python3 speak_sheet.py speak --sheet sample_sheet.csv --out out

This file has no text to speech logic of its own. It starts a small JavaScript engine, loads pretend_google.js and
then Code.gs exactly as you paste it into Google, so there is one copy of the logic to look after.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import time
from pathlib import Path

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent
LINK_RE = re.compile(r"https://drive\.google\.com/file/d/(local-\w+)/view")
WRITTEN = ("Voice status", "Audio link", "Audio ID")
RUN_LIMIT = 360  # Google ends a script after 6 minutes


# --- gnani-key:start ---
def load_key() -> None:
    """Read .env from this folder, or the main folder. An empty GNANI_API_KEY there doesn't hide the key in the
    main folder's .env. A key already set in the terminal is used first, and a note says so if .env has another."""
    import sys

    from dotenv import dotenv_values, load_dotenv

    terminal = os.getenv("GNANI_API_KEY", "").strip()
    files = [folder / ".env" for folder in Path(__file__).resolve().parents if (folder / ".env").is_file()]
    if files:
        load_dotenv(files[0])  # the nearest .env gives every setting; only the key can come from one further up
    saved = next((key for f in files if (key := (dotenv_values(f).get("GNANI_API_KEY") or "").strip())), "")
    if saved and not terminal:
        os.environ["GNANI_API_KEY"] = saved
    elif saved and saved != terminal and not os.getenv("TIMBRE_DRY_RUN"):
        print("Note: using the GNANI_API_KEY set in this terminal, not the one in .env. To use .env instead, run "
              "Remove-Item Env:GNANI_API_KEY (Windows) or unset GNANI_API_KEY (Mac), then try again.", file=sys.stderr)
# --- gnani-key:end ---


# --- keep-edits:start ---
def save_text(path: Path, text: str, newline: str | None = None, encoding: str = "utf-8") -> None:
    """Write a file that people may edit by hand. If someone changed it since this program wrote it, their version is
    first kept under a new name. .written.json, in the same folder, remembers a fingerprint of what was written."""
    import datetime
    import hashlib

    record = path.parent / ".written.json"
    written = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    old = path.read_bytes() if path.exists() else b""
    same = old.replace(b"\r\n", b"\n") == text.encode(encoding).replace(b"\r\n", b"\n")
    if old and not same and hashlib.sha256(old).hexdigest() != written.get(path.name):
        stamp, n = f"{datetime.datetime.now():%Y%m%d-%H%M%S}", 1
        kept = path.with_name(f"{path.stem}_{stamp}{path.suffix}")
        while kept.exists():
            n += 1
            kept = path.with_name(f"{path.stem}_{stamp}_{n}{path.suffix}")
        kept.write_bytes(old)
        print(f"Note: {path.name} was edited after the last run, so that version is kept as {kept.name}.")
    path.write_text(text, encoding=encoding, newline=newline)
    written[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    record.write_text(json.dumps(written, indent=2) + "\n", encoding="utf-8")
# --- keep-edits:end ---


def run(main) -> None:
    """Run main(). A failure prints one clear line instead of a traceback."""
    import sys

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        main()
    except UnicodeDecodeError:
        sys.exit("Error: The sheet file is not UTF-8 text. Download it again from Google Sheets as a CSV.")
    except FileNotFoundError as err:
        sys.exit(f"Error: File not found: {err.filename}")
    except (ValueError, OSError) as err:
        sys.exit(f"Error: {err}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")


def mp3_seconds(data: bytes) -> float:
    """Length of an MP3 made of plain frames, as Timbre sends it."""
    rates = {0b11: (44100, 48000, 32000), 0b10: (22050, 24000, 16000)}
    kbps = {0b11: (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320),
            0b10: (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)}
    at, seconds = 0, 0.0
    while at + 4 <= len(data):
        version, layer = data[at + 1] >> 3 & 3, data[at + 1] >> 1 & 3
        bitrate, rate, pad = data[at + 2] >> 4, data[at + 2] >> 2 & 3, data[at + 2] >> 1 & 1
        if data[at] != 0xFF or data[at + 1] < 0xE0 or version not in rates or layer != 1 or bitrate in (0, 15) or rate == 3:
            at += 1  # not the start of a frame
            continue
        samples = 1152 if version == 3 else 576
        at += samples // 8 * kbps[version][bitrate] * 1000 // rates[version][rate] + pad
        seconds += samples / rates[version][rate]
    return seconds


class PretendGoogle:
    """The Python side of pretend_google.js: requests, files, the clock and the questions the script asks."""

    def __init__(self, cells: list[list[str]], out: Path, name: str = "Sheet", ask=None, quiet: bool = False):
        try:
            import quickjs
        except ImportError:
            raise ValueError("The JavaScript engine is missing. Run: python -m pip install -r requirements.txt") from None

        self.out, self.name, self.ask, self.quiet = out, name, ask, quiet
        self.save_csv = lambda cells: None
        self.notes = out / ".files.json"  # which file has which ID, so a later run knows them
        self.files: dict[str, str] = json.loads(self.notes.read_text(encoding="utf-8")) if self.notes.exists() else {}
        self.files = {i: name for i, name in self.files.items() if (out / name).exists()}
        self.clock_skip = 0.0  # tests move the clock instead of waiting
        self.started = time.time()
        self.interrupted = self.declined = False
        self.js = quickjs.Context()
        self.js.set_max_stack_size(8 * 1024 * 1024)
        self.js.add_callable("host", self.host)
        self.js.eval((HERE / "pretend_google.js").read_text(encoding="utf-8"))
        self.js.eval((HERE / "Code.gs").read_text(encoding="utf-8"))
        self.eval(f"world.files = {json.dumps({i: {'id': i, 'trashed': False} for i in self.files})}")
        cells = [[self.from_local(cell) for cell in row] for row in cells]
        tab = {"cells": cells, "maxColumns": max(26, *(len(row) for row in cells))}
        self.eval(f"world.tabs = [{json.dumps(tab)}]")

    def eval(self, code: str):
        """Run some JavaScript and return its value."""
        value = self.js.eval(f"JSON.stringify(({code}))")
        return None if value is None else json.loads(value)

    def choose(self, function: str) -> None:
        """Pick a menu item. The clock for Google's 6 minutes starts here."""
        self.started = self.now()
        self.js.eval("world.stopped = false")
        try:
            self.js.eval(f"{function}()")
        except Exception:
            if not self.eval("world.stopped"):
                raise
            if self.interrupted:
                raise KeyboardInterrupt from None
            self.on_say("Google would have ended the script here, after 6 minutes. Run it again to go on.")

    def host(self, name: str, args: str) -> str:
        try:
            return json.dumps({"value": getattr(self, "on_" + name)(*json.loads(args))})
        except (RuntimeError, ValueError, OSError) as err:  # handed over as a JavaScript error, so Code.gs can catch it
            return json.dumps({"error": str(err)})
        except KeyboardInterrupt:  # Ctrl+C ends the script at once, like Google's time limit
            self.interrupted = True
            return json.dumps({"error": "stopped"})

    def now(self) -> float:
        return time.time() + self.clock_skip

    def on_now(self) -> int:
        return int(self.now() * 1000)

    def on_outOfTime(self) -> bool:
        return self.interrupted or self.now() - self.started > RUN_LIMIT

    def on_sleep(self, ms: int) -> None:
        if os.getenv("TIMBRE_DRY_RUN"):
            self.clock_skip += ms / 1000
        else:
            time.sleep(ms / 1000)

    def on_digest(self, text: str) -> list[int]:
        # A test run gives other IDs, so its silent files can never pass as finished audio in a real run.
        if os.getenv("TIMBRE_DRY_RUN"):
            text = "test run " + text
        return [b - 256 if b > 127 else b for b in hashlib.sha256(text.encode()).digest()]  # signed, like Google's

    def on_fetch(self, url: str, headers: dict, payload: str, timeout: int) -> dict:
        import requests

        try:
            answer = requests.post(url, headers={**headers, "Content-Type": "application/json"}, json=json.loads(payload),
                                   timeout=timeout)
        except requests.RequestException as err:
            raise RuntimeError(f"No answer: {type(err).__name__}") from None
        ok = answer.status_code == 200
        return {"code": answer.status_code, "text": "" if ok else answer.text,
                "bytes": [b - 256 if b > 127 else b for b in answer.content] if ok else []}

    def on_driveSave(self, name: str, data: list[int] | None) -> str:
        if data is None:
            return "folder"
        content = bytes(b & 255 for b in data)
        file_id = "local-" + hashlib.sha256(name.encode() + content).hexdigest()[:12]
        self.out.mkdir(parents=True, exist_ok=True)
        (self.out / name).write_bytes(content)
        self.files[file_id] = name
        self.notes.write_text(json.dumps(self.files, ensure_ascii=False, indent=2), encoding="utf-8")
        if not self.quiet:
            print(f"  {mp3_seconds(content):5.1f}s  {name}")
        return file_id

    def on_driveTrash(self, file_id: str) -> None:
        old = self.out.parent / "old_audio"
        old.mkdir(exist_ok=True)
        name = self.files.pop(file_id)
        (self.out / name).replace(old / name)
        self.notes.write_text(json.dumps(self.files, ensure_ascii=False, indent=2), encoding="utf-8")

    def on_saveSheet(self, cells: list) -> None:
        self.save_csv(cells)

    def on_bookName(self) -> str:
        return self.name

    def to_local(self, cell: str) -> str:
        """https://drive.google.com/file/d/local-1a2b/view -> audio/name-of-the-file.mp3"""
        found = LINK_RE.fullmatch(cell)
        return f"{self.out.name}/{self.files[found[1]]}" if found and found[1] in self.files else cell

    def from_local(self, cell: str) -> str:
        file_id = next((i for i, name in self.files.items() if cell == f"{self.out.name}/{name}"), None)
        return f"https://drive.google.com/file/d/{file_id}/view" if file_id else cell

    def on_say(self, message: str) -> None:
        if not self.quiet:
            print(message)

    def on_dialog(self, title: str, message: str, buttons: str) -> str:
        self.declined = False
        if not self.quiet and title != "Gnani voice":  # that title is an error, and main() prints those
            print(f"[{title}]\n{message}")
        if buttons != "OK_CANCEL" or self.ask is None:
            return "OK"
        self.declined = not self.ask()
        return "CANCEL" if self.declined else "OK"


def read_csv(path: Path) -> list[list[str]]:
    if path.is_dir():
        raise ValueError(f"{path} is a folder. After --sheet, give the name of a .csv file.")
    if path.suffix.lower() in (".xlsx", ".xls", ".ods", ".numbers"):
        raise ValueError(f"{path.name} is a spreadsheet file. Save it as CSV UTF-8 first.")
    with path.open(encoding="utf-8-sig", newline="") as f:
        first = f.readline()
        f.seek(0)
        cells = list(csv.reader(f, delimiter=max(",;\t", key=first.count)))  # Excel writes ; in some countries
    if not cells:
        raise ValueError(f"{path.name} is empty.")
    return cells


def add_earlier_results(cells: list[list[str]], earlier: list[list[str]], audio: Path) -> list[list[str]]:
    """Give rows the audio an earlier run made for the same words, language and voice, wherever they are now.

    A sheet downloaded from Google has links to Drive. Those files are not on this computer, so such a row
    gets the audio of an earlier run here, or else counts as a new row.
    """
    def named(header: list[str], row: list[str]) -> dict[str, str]:
        return dict(zip([h.strip().lower() for h in header], [cell.strip() for cell in row]))

    def row_key(values: dict[str, str]) -> tuple:
        return tuple(values.get(name, "") for name in ("text", "language", "voice"))

    def result_of(values: dict[str, str]) -> list[str] | None:
        found = [values.get(name.lower(), "") for name in WRITTEN]
        return found if found[1] and (audio.parent / found[1]).is_file() else None

    made = {row_key(values): found for values in (named(earlier[0], row) for row in earlier[1:]) if (found := result_of(values))}
    header = cells[0] + [""] * (max(map(len, cells)) - len(cells[0]))
    header += [name for name in WRITTEN if name.lower() not in [h.strip().lower() for h in header]]
    at = [[h.strip().lower() for h in header].index(name.lower()) for name in WRITTEN]
    rows, elsewhere = [header], 0
    for row in cells[1:]:
        row = row + [""] * (len(header) - len(row))
        values = named(header, row)
        result = result_of(values) or made.get(row_key(values))
        elsewhere += bool(values["audio link"] and not result)
        for i, value in zip(at, result or ("", "", "")):
            row[i] = value
        rows.append(row)
    if elsewhere:
        print(f"Note: the audio of {elsewhere} row(s) is not on this computer, so they count as new rows.")
    return rows


def ask_in_terminal() -> bool:
    try:
        return input("Type yes and press Enter to go on: ").strip().lower() in ("y", "yes")
    except EOFError:
        raise ValueError("Nobody answered the question, so nothing was sent. Add --yes to answer it in advance.") from None


def stop_on_error(google: PretendGoogle) -> None:
    """Code.gs shows its errors in a box titled "Gnani voice". Here they end the program with that message."""
    errors = [d for d in google.eval("world.dialogs") if d.startswith("Gnani voice\n")]
    if errors:
        raise ValueError(errors[-1].split("\n", 1)[1])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("count", "speak"), help="count sends nothing; speak makes the audio")
    parser.add_argument("--sheet", type=Path, default=HERE / "sample_sheet.csv", help="a CSV with a Text column")
    parser.add_argument("--out", type=Path, default=HERE / "out", help="where to save sheet.csv and the audio folder")
    parser.add_argument("--yes", action="store_true", help="don't ask before sending")
    args = parser.parse_args()
    load_key()

    if args.out.is_file():
        raise ValueError(f"--out must be a folder, but {args.out} is a file. Choose another name.")
    result = args.out / "sheet.csv"
    cells = read_csv(args.sheet)
    own_result = result.exists() and args.sheet.resolve() == result.resolve()
    cells = add_earlier_results(cells, read_csv(result) if result.exists() else [[]], args.out / "audio")
    test = bool(os.getenv("TIMBRE_DRY_RUN"))
    google = PretendGoogle(cells, args.out / "audio", args.sheet.stem, None if args.yes or test else ask_in_terminal)
    if args.command == "count":
        google.choose("countCharacters")
        stop_on_error(google)
        return

    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not re.fullmatch(r"vach_\S+", key):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    google.js.eval(f"saveKey({json.dumps(key)})")

    def save_csv(rows: list[list[str]]) -> None:
        nonlocal own_result
        args.out.mkdir(parents=True, exist_ok=True)
        text = io.StringIO(newline="")
        csv.writer(text).writerows([google.to_local(cell) for cell in row] for row in rows)
        if own_result:  # this file was the input, so there is no edited version to keep
            result.write_text(text.getvalue(), encoding="utf-8-sig", newline="")
        else:
            save_text(result, text.getvalue(), newline="", encoding="utf-8-sig")  # utf-8-sig makes Excel show Hindi correctly

    google.save_csv = save_csv
    google.choose("makeAudio")
    stop_on_error(google)
    if google.declined:
        print("Nothing was sent.")
        return
    if result.exists():
        in_use = result.read_text(encoding="utf-8-sig")
        for file_id, name in list(google.files.items()):
            if name not in in_use:  # audio of an earlier run that no row uses any more
                google.on_driveTrash(file_id)
        print(f"Saved {result} and the audio in {args.out / 'audio'}")


if __name__ == "__main__":
    run(main)
