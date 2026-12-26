"""Carry out voice_notes_scenario.json on this computer, the way Make would, with real Prisma and Evon.

It reads the same file you import into Make: its formulas, filters, routes and web requests. A CSV file stands in for
Google Sheets, and Slack messages are printed. It is a copy of Make's behaviour written for this cookbook, not Make itself.

Usage:
    python3 run_scenario.py                         # the sample notes
    python3 run_scenario.py my_note.ogg --sender Asha
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import socket
import sys
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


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


HERE = Path(__file__).resolve().parent
SCENARIO = HERE / "voice_notes_scenario.json"
GNANI_URL = "https://api.vachana.ai"
COLUMNS = ["received_at", "sent_by", "file_name", "status", "language", "transcript", "summary", "next_step", "note_id"]
FREE_BOXES = ("builtin:BasicRouter", "builtin:Resume", "builtin:Ignore")  # Make does not charge for these
EMPTY_IS_NOTHING = True  # Make stores empty text as nothing. dry_run.py also tries it the other way round
MAX_FILE = 5 * 1024 * 1024  # the largest file on Make's free plan


class FormulaError(ValueError):
    """A formula that Make would refuse, or a mistake in the scenario file."""


class BoxError(RuntimeError):
    """A box (module) failed while running. Its error handler, if it has one, takes over."""


# ---------------------------------------------------------------------------
# 1. Make's formulas: the text between {{ and }}
# ---------------------------------------------------------------------------
TOKEN = re.compile(r'\s*(?:("[^"]*")|(\d+(?:\.\d+)?(?![\w.`]))|((?:\d+|[A-Za-z_]\w*)(?:\.(?:`[^`]*`|\w+)|\[\d*\])*)|(>=|<=|!=|[-+*/=<>&|();]))')
OPERATORS = [["|"], ["&"], ["=", "!="], [">=", "<=", ">", "<"], ["+", "-"], ["*", "/"]]  # loosest first


def as_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    if isinstance(value, list):
        return ",\u00a0".join(as_text(v) for v in value)
    return json.dumps(value, ensure_ascii=False) if isinstance(value, dict) else str(value)


def as_number(value) -> float | None:
    try:
        return float(value) if value not in (None, "") and not isinstance(value, (bytes, dict, list)) else None
    except ValueError:
        return None


def to_regex(pattern: str) -> tuple[re.Pattern, int] | None:
    """Make reads "/.../" and "/.../g" as a pattern. Anything else is plain text."""
    found = re.fullmatch(r"/(.*)/([a-z]*)", pattern, re.S)
    if not found:
        return None
    if found[2] not in ("", "g"):
        raise FormulaError(f"the pattern flag '{found[2]}' does nothing in Make. Use only g.")
    # In Python, $ also matches before a last line break. In Make it does not.
    source = re.sub(r"(\\.)|(\[(?:\\.|[^\]\\])*\])|\$", lambda m: m[1] or m[2] or r"\Z", found[1])
    return re.compile(source), 0 if found[2] == "g" else 1


PATTERNS: dict[str, tuple[re.Pattern, int] | None] = {}


def replace(text, old, new) -> str:
    text, old, new = as_text(text), as_text(old), as_text(new)
    if old not in PATTERNS:
        PATTERNS[old] = to_regex(old)
    if PATTERNS[old] is None:
        return text.replace(old, new)
    regex, count = PATTERNS[old]
    return regex.sub(lambda m: re.sub(r"\$(\d)", lambda n: m[int(n[1])] or "", new), text, count=count)


def contains(where, what) -> bool:
    if where is not None and not isinstance(where, (str, list)):
        raise FormulaError("contains() needs text or a list.")
    return what in where if isinstance(where, list) else as_text(what) in as_text(where)


def format_date(moment: datetime, shape: str, zone: str) -> str:
    zone = as_text(zone)
    try:  # Windows has no list of time zones for Python, so India's is written out here
        local = moment.astimezone(timezone(timedelta(hours=5, minutes=30)) if zone == "Asia/Kolkata" else ZoneInfo(zone))
    except (ZoneInfoNotFoundError, ValueError, OSError):
        raise FormulaError(f"time_zone '{zone}' is not a time zone this computer knows. Write it like Asia/Kolkata. "
                           "On Windows, other zones need: python -m pip install tzdata") from None
    for make, python in (("YYYY", "%Y"), ("MM", "%m"), ("DD", "%d"), ("HH", "%H"), ("mm", "%M")):
        shape = shape.replace(make, python)
    return local.strftime(shape)


FUNCTIONS = {
    "replace": replace,
    "contains": contains,
    "lower": lambda x: as_text(x).lower(),
    "trim": lambda x: as_text(x).strip(),
    # Make counts text the way JavaScript does, and files in bytes
    "length": lambda x: len(x) if isinstance(x, (bytes, list)) else len(as_text(x).encode("utf-16-le")) // 2,
    "split": lambda x, by: as_text(x).split(by),
    "last": lambda x: x[-1] if x else None,
    "toString": as_text,
    "sha256": lambda x: hashlib.sha256(as_text(x).encode()).hexdigest(),
    "escapeJSON": lambda x: json.dumps(as_text(x), ensure_ascii=False)[1:-1],
    "formatDate": format_date,
}
LAZY = ("if", "ifempty", "switch")
WORDS = {"now": lambda: datetime.now(timezone.utc), "newline": lambda: "\n", "true": lambda: True, "false": lambda: False}


class Formula:
    """Reads one formula into a tree, once, and works it out for each note."""

    def __init__(self, source: str):
        self.source, self.tokens, at = source, [], 0
        while source[at:].strip():
            found = TOKEN.match(source, at)
            if not found:
                raise FormulaError(f"cannot read this part of a formula: {source[at:at + 40]}")
            kind = next(i for i in range(1, 5) if found[i] is not None)
            self.tokens.append((kind, found[kind]))
            at = found.end()
        self.at = 0
        self.tree = self.level(0)
        if self.at != len(self.tokens):
            raise FormulaError(f"a formula has something extra after: {source[:60]}")

    def peek(self) -> str | None:
        return self.tokens[self.at][1] if self.at < len(self.tokens) and self.tokens[self.at][0] == 4 else None

    def take(self, sign: str) -> None:
        if self.peek() != sign:
            raise FormulaError(f"a '{sign}' is missing in: {self.source[:80]}")
        self.at += 1

    def level(self, n: int):
        if n == len(OPERATORS):
            return self.single()
        left = self.level(n + 1)
        while (sign := self.peek()) in OPERATORS[n]:
            self.at += 1
            left = ("sum", sign, left, self.level(n + 1))
        return left

    def single(self):
        if self.at >= len(self.tokens):
            raise FormulaError(f"a formula stops too early: {self.source[:80]}")
        kind, text = self.tokens[self.at]
        if text == "(" and kind == 4:
            self.at += 1
            inside = self.level(0)
            self.take(")")
            return inside
        self.at += 1
        if kind == 1:
            return ("value", text[1:-1])
        if kind == 2:
            return ("value", float(text) if "." in text else int(text))
        if kind != 3:
            raise FormulaError(f"'{text}' is in the wrong place in: {self.source[:80]}")
        if self.peek() == "(":
            if text not in FUNCTIONS and text not in LAZY:
                raise FormulaError(f"this copy of Make does not know the function {text}().")
            self.at += 1
            parts = []
            while self.peek() != ")":
                parts.append(self.level(0))
                if self.peek() == ";":
                    self.at += 1
            self.take(")")
            return ("call", text, parts)
        if text in WORDS:
            return ("word", text)
        steps = [s[1] or s[2] or s[3] for s in re.finditer(r"`([^`]*)`|(\w+)|(\[\d*\])", text)]
        if not steps[0].isdigit():
            raise FormulaError(f"'{text}' is not a box number, a function or a word Make knows. Text needs quotes.")
        return ("path", int(steps[0]), steps[1:])

    def boxes(self, node=None) -> set[int]:
        """The numbers of the boxes this formula reads from."""
        node = node or self.tree
        if node[0] == "path":
            return {node[1]}
        inner = node[2] if node[0] == "call" else node[2:] if node[0] == "sum" else []
        return set().union(*(self.boxes(n) for n in inner)) if inner else set()

    def work_out(self, data: dict, node=None):
        node = node or self.tree
        kind = node[0]
        if kind == "value":
            return node[1]
        if kind == "word":
            return WORDS[node[1]]()
        if kind == "path":
            value = data.get(node[1])
            for step in node[2]:
                if step.startswith("["):  # lists count from 1, and [] means the first
                    at = int(step[1:-1] or 1) - 1
                    value = value[at] if isinstance(value, list) and 0 <= at < len(value) else None
                else:
                    value = value.get(step) if isinstance(value, dict) else None
            return value
        if kind == "sum":
            return self.sum(node[1], self.work_out(data, node[2]), self.work_out(data, node[3]))
        name, parts = node[1], node[2]
        if name == "if":
            return self.work_out(data, parts[1 if truthy(self.work_out(data, parts[0])) else 2])
        if name == "ifempty":
            first = self.work_out(data, parts[0])
            return self.work_out(data, parts[1]) if first in (None, "") else first
        if name == "switch":
            value = self.work_out(data, parts[0])
            for i in range(1, len(parts) - 1, 2):
                if same(value, self.work_out(data, parts[i])):
                    return self.work_out(data, parts[i + 1])
            return self.work_out(data, parts[-1]) if len(parts) % 2 == 0 else None
        return FUNCTIONS[name](*(self.work_out(data, p) for p in parts))

    @staticmethod
    def sum(sign: str, a, b):
        if sign in ("=", "!="):
            return same(a, b) == (sign == "=")
        if sign in "&|":
            return truthy(a) and truthy(b) if sign == "&" else truthy(a) or truthy(b)
        x, y = as_number(a), as_number(b)
        if sign == "+" and (isinstance(a, str) or isinstance(b, str) or x is None or y is None):
            return as_text(a) + as_text(b)
        if x is None or y is None:
            return False if sign in (">", "<", ">=", "<=") else None
        return {"+": x + y, "-": x - y, "*": x * y, "/": x / y if y else None,
                ">": x > y, "<": x < y, ">=": x >= y, "<=": x <= y}[sign]


def truthy(value) -> bool:
    return value not in (None, "", False, 0)


def same(a, b) -> bool:
    x, y = as_number(a), as_number(b)
    return x == y if x is not None and y is not None else as_text(a) == as_text(b)


FORMULAS: dict[str, Formula] = {}


def pieces(text: str) -> list:
    """Split a field into plain text and formulas. A quoted text may hold any sign, so quotes are respected."""
    parts, at = [], 0
    for found in re.finditer(r'\{\{((?:"[^"]*"|[^"}]|\}(?!\}))*)\}\}', text):
        if found.start() > at:
            parts.append(text[at:found.start()])
        source = found[1]
        if source not in FORMULAS:
            FORMULAS[source] = Formula(source)
        parts.append(FORMULAS[source])
        at = found.end()
    if at < len(text):
        parts.append(text[at:])
    if any("{{" in p for p in parts if isinstance(p, str)):
        raise FormulaError(f"a formula is not closed: {text[:80]}")
    return parts


def fill(value, data: dict):
    """Work out a field. Lists and groups of fields are filled one by one."""
    if isinstance(value, dict):
        return {k: fill(v, data) for k, v in value.items()}
    if isinstance(value, list):
        return [fill(v, data) for v in value]
    if not isinstance(value, str):
        return value
    parts = pieces(value)
    if len(parts) == 1 and isinstance(parts[0], Formula):
        result = parts[0].work_out(data)
    else:
        result = "".join(p if isinstance(p, str) else as_text(p.work_out(data)) for p in parts)
    return None if result == "" and EMPTY_IS_NOTHING else result


# ---------------------------------------------------------------------------
# 2. Filters
# ---------------------------------------------------------------------------
def passes(box: dict, data: dict) -> bool:
    groups = (box.get("filter") or {}).get("conditions")
    return not groups or any(all(holds(rule, data) for rule in group) for group in groups)


def holds(rule: dict, data: dict) -> bool:
    a, b, how = fill(rule["a"], data), fill(rule.get("b", ""), data), rule["o"]
    if how in ("exist", "notexist"):
        return (a is not None) == (how == "exist")
    if how in ("number:greater", "number:equal"):
        x, y = as_number(a), as_number(b)
        return x is not None and y is not None and (x > y if how == "number:greater" else x == y)
    if how == "text:equal":
        return as_text(a) == as_text(b)
    if how == "text:notequal":
        return as_text(a) != as_text(b)
    if how == "text:contain":
        return as_text(b) in as_text(a)
    raise FormulaError(f"this copy of Make does not know the filter '{how}'.")


# ---------------------------------------------------------------------------
# 3. What stands in for Google Sheets
# ---------------------------------------------------------------------------
class Sheet:
    """A CSV file with the same nine columns. It is saved after every row, so a stopped run loses nothing."""

    def __init__(self, path: Path | None):
        self.path, self.rows = path, []
        if path and path.exists():
            try:
                with path.open(encoding="utf-8-sig", newline="") as f:
                    lines = list(csv.reader(f))
            except (UnicodeDecodeError, csv.Error):
                raise ValueError(f"{path.name} is not a CSV file this program can read. Save it as 'CSV UTF-8', or pass "
                                 "--out with a new name.") from None
            if lines and lines[0] != COLUMNS:
                raise ValueError(f"The first row of {path.name} should be: {', '.join(COLUMNS)}. Pass --out with a new name.")
            self.rows = [(line + [""] * 9)[:9] for line in lines[1:]]
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            self.save()  # a file that is open in Excel is found out here, before anything is charged

    def save(self) -> None:
        if self.path:
            try:
                with self.path.open("w", encoding="utf-8-sig", newline="") as f:
                    csv.writer(f).writerows([COLUMNS, *self.rows])
            except PermissionError:
                raise ValueError(f"{self.path.name} is open in another program, such as Excel. Close it and try again.") from None

    def dicts(self) -> list[dict]:
        return [dict(zip(COLUMNS, row)) for row in self.rows]


# ---------------------------------------------------------------------------
# 4. The boxes
# ---------------------------------------------------------------------------
class Runner:
    def __init__(self, scenario: dict, sheet: Sheet, key: str, gnani_url: str = GNANI_URL):
        self.flow, self.sheet, self.key, self.gnani_url = scenario["flow"], sheet, key, gnani_url.rstrip("/")
        self.slack: list[str] = []
        self.slack_works = True
        self.credits = 0
        self.asked: list[str] = []      # which Gnani address each request went to
        self.tokens = 0
        self.kept: dict = {}            # what Set and Get multiple variables share during one run

    def run(self, mail: dict) -> None:
        """One email arrives."""
        self.kept = {}
        self.follow(self.flow, {}, mail)

    def follow(self, flow: list[dict], data: dict, mail: dict) -> None:
        """Run the boxes in a line. A box that gives several bundles finishes the whole line for each before the next."""
        if not flow:
            return
        box, rest = flow[0], flow[1:]
        if not passes(box, data):
            return
        kind = box["module"]
        if kind == "builtin:BasicRouter":
            for route in box["routes"]:
                self.follow(route["flow"], dict(data), mail)
            return
        self.credits += kind not in FREE_BOXES
        try:
            bundles = self.do(kind, box, data, mail)
        except BoxError as err:
            handler = (box.get("onerror") or [None])[0]
            if handler is None:
                raise BoxError(f"{box['metadata']['designer']['name']}: {err}") from None
            if handler["module"] == "builtin:Ignore":
                return
            bundles = [fill(handler["mapper"], data)]
        for bundle in bundles:
            self.follow(rest, {**data, box["id"]: bundle}, mail)

    def do(self, kind: str, box: dict, data: dict, mail: dict) -> list[dict]:
        try:
            fields = fill(box.get("mapper") or {}, data)
        except FormulaError as err:
            raise BoxError(str(err)) from None
        if kind == "gateway:CustomMailHook":
            return [mail]
        if kind == "builtin:BasicFeeder":
            items = fields["array"] or []
            return [{**item, "__IMTINDEX__": i, "__IMTLENGTH__": len(items)} for i, item in enumerate(items, 1)]
        if kind == "util:SetVariables":
            values = {v["name"]: v["value"] for v in fields["variables"]}
            self.kept.update(values)
            return [values]
        if kind == "util:GetVariables":
            return [{name: self.kept.get(name) for name in fields["variables"]}]
        if kind == "json:ParseJSON":
            try:
                return [json.loads(fields["json"] or "")]
            except ValueError as err:
                raise BoxError(f"not JSON: {err}") from None
        if kind == "http:ActionSendDataAPIKeyAuth":
            return [self.request(fields)]
        if kind == "google-sheets:filterRows":
            return self.search(box["mapper"]["filter"], data)
        if kind in ("google-sheets:addRow", "google-sheets:updateRow"):
            row = [as_text(fields["values"][str(i)]) for i in range(len(COLUMNS))]
            if kind.endswith("addRow"):
                self.sheet.rows.append(row)
            else:
                self.sheet.rows[int(fields["rowNumber"]) - 2] = row  # row 1 holds the column names
            self.sheet.save()
            return [{}]
        if kind == "slack:CreateMessage":
            if not self.slack_works:
                raise BoxError("Slack refused the message")
            self.slack.append(fields["text"])
            return [{}]
        raise FormulaError(f"this copy of Make does not know the box '{kind}'.")

    def search(self, groups: list, data: dict) -> list[dict]:
        rule = groups[0][0]
        column, wanted = "ABCDEFGHI".index(rule["a"]), as_text(fill(rule["b"], data))
        for number, row in enumerate(self.sheet.rows, 2):
            if row[column] == wanted:
                return [{**{str(i): cell or (None if EMPTY_IS_NOTHING else "") for i, cell in enumerate(row)}, "__ROW_NUMBER__": number, "__IMTLENGTH__": 1}]
        return [{"__IMTLENGTH__": 0}]  # Make's Search Rows carries on with an empty answer when it finds nothing

    def request(self, fields: dict) -> dict:
        address = fields["url"].replace(GNANI_URL, self.gnani_url)
        self.asked.append("Evon" if address.endswith("completions") else "Prisma")
        if fields["bodyType"] == "raw":
            body, content_type = fields["data"].encode(), fields["contentType"]
            json.loads(body)  # a body that is not JSON would be a mistake in the scenario, not in the note
        else:
            mark = uuid.uuid4().hex
            body, content_type = b"", f"multipart/form-data; boundary={mark}"
            for field in fields["formDataFields"]:
                is_file = field["fieldType"] == "file"
                named = f'; filename="{field["fileName"]}"\r\nContent-Type: application/octet-stream' if is_file else ""
                body += f'--{mark}\r\nContent-Disposition: form-data; name="{field["key"]}"{named}\r\n\r\n'.encode()
                body += (field["data"] if is_file else as_text(field["value"]).encode()) + b"\r\n"
            body += f"--{mark}--\r\n".encode()
        request = urllib.request.Request(address, body, {
            "X-API-Key-ID": self.key, "Content-Type": content_type, "User-Agent": "voice-notes-cookbook"})
        try:
            with urllib.request.urlopen(request, timeout=int(fields["timeout"])) as reply:
                status, kind, raw = reply.status, reply.headers.get("Content-Type", ""), reply.read()
        except urllib.error.HTTPError as err:  # "Evaluate all states as errors" is off, so these are answers too
            status, kind, raw = err.code, err.headers.get("Content-Type", ""), err.read()
        except (OSError, socket.timeout) as err:
            raise BoxError(f"no answer: {err}") from None
        answer = raw.decode("utf-8", errors="replace")
        if "json" in kind:
            try:
                answer = json.loads(answer)
            except ValueError:
                raise BoxError("the answer was not JSON") from None
        if isinstance(answer, dict):
            self.tokens += (answer.get("usage") or {}).get("total_tokens", 0)
        return {"statusCode": status, "data": answer}


# ---------------------------------------------------------------------------
# 5. The program
# ---------------------------------------------------------------------------
def read_scenario(path: Path = SCENARIO) -> dict:
    try:
        scenario = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} has a punctuation mistake near line {err.lineno}: {err.msg}.") from None
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8 text. Download a fresh copy.") from None
    if not isinstance(scenario, dict) or not isinstance(scenario.get("flow"), list):
        raise ValueError(f"{path.name} is not a Make scenario. Download a fresh copy.")
    return scenario


def make_mail(files: list[Path], sender: str = "", address: str = "") -> dict:
    """The parts of an email that the scenario reads."""
    return {"from": {"name": sender, "address": address}, "subject": "Voice notes",
            "attachments": [{"fileName": f.name, "data": f.read_bytes()} for f in files]}


def find_notes(places: list[Path]) -> list[Path]:
    files = []
    for place in places:
        if place.is_dir():
            files += sorted(f for f in place.iterdir() if f.is_file() and not f.name.startswith("."))
        elif place.is_file():
            files.append(place)
        else:
            raise ValueError(f"There is no file or folder called {place}.")
    if not files:
        raise ValueError(f"No files found in {', '.join(map(str, places))}.")
    for file in files:
        if file.stat().st_size > MAX_FILE:
            raise ValueError(f"{file.name} is over 5 MB, the largest file Make's free plan takes. Cut it into shorter pieces.")
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("notes", nargs="*", type=Path, default=[HERE / "sample_notes"], help="voice notes, or folders of them")
    parser.add_argument("--sender", default="", help="the name to put in sent_by")
    parser.add_argument("--out", type=Path, default=HERE / "out" / "voice_notes.csv", help="the CSV that stands in for Google Sheets")
    args = parser.parse_args()
    scenario = read_scenario()
    files = find_notes(args.notes)
    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in a .env file in this folder. Copy .env.example to .env first.")
    if not key.startswith("vach_") or any(c.isspace() for c in key):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    runner = Runner(scenario, Sheet(args.out), key)
    runner.run(make_mail(files, args.sender))
    for message in runner.slack:
        print(message, end="\n\n")
    print(f"{len(files)} file(s) sent, {len(runner.slack)} Slack message(s), {len(runner.sheet.rows)} row(s) in {args.out.name}.")
    print(f"Prisma was asked {runner.asked.count('Prisma')} time(s) and Evon {runner.asked.count('Evon')} time(s) "
          f"({runner.tokens:,} tokens). In Make this email would use {runner.credits} credits.")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Hindi prints on Windows too, even into a file
    try:
        load_key()
        main()
    except ModuleNotFoundError as err:
        sys.exit(f"Error: the add-on '{err.name}' is not installed. Run: python -m pip install -r requirements.txt")
    except (ValueError, OSError, KeyError, BoxError) as err:
        sys.exit(f"Error: {err}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")
