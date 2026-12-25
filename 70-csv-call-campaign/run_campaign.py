"""Turn a CSV of contacts into an outbound call campaign with the Gnani Campaign Manager API.

Check the files (offline, nobody is called):
    python3 run_campaign.py check
Upload the contacts and the do-not-call list, and make a draft (nobody is called):
    python3 run_campaign.py create
Start calling, after you type a confirmation:
    python3 run_campaign.py launch --really-call
Pause it, straight away:
    python3 run_campaign.py pause
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import time
import unicodedata
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from urllib.parse import quote, urlparse

import requests
from dotenv import load_dotenv

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent
for folder in (HERE, HERE.parent):  # .env in this folder, or in the main cookbooks folder
    load_dotenv(folder / ".env")

API = "https://platform.inya.ai"
IST = timezone(timedelta(hours=5, minutes=30))  # India has one time zone and no summer time
# RBI's hours for loan recovery calls, checked on 24 Dec 2026 (sources in the README). Settings can only be narrower.
# Microfinance loans had shorter hours, 09:00 to 18:00, until 31 Dec 2026.
EARLIEST, LATEST = "08:00", "19:00"
NOTICE = timedelta(minutes=30)  # the API refuses a start time closer than this
WAIT_SECONDS = 150  # the API's own upload job gives up after 2 minutes
PHONE_STYLES = {"+91": "+91", "91": "91", "plain": ""}
CONTACT_COLUMNS = ("customer_ref", "customer_name", "phone_number", "amount_due",
                   "consent", "consent_date", "consent_source", "hold")
SETTINGS = ("name", "agent_id", "persona_id", "calling_number", "call_day", "call_from", "call_until", "max_people",
            "phone_style", "end_calls_after", "try_again_after", "try_again_minutes", "rules_checked_by")


class NoAnswer(ValueError):
    """No clear answer from the API, so the request may or may not have worked."""


def run(main) -> None:
    """Run a script's main(). A failure prints one clear line instead of a traceback."""
    try:
        main()
    except (ValueError, OSError, KeyError) as err:
        if isinstance(err, KeyError):
            message = f"Missing field {err} in an input file or in the API's answer."
        elif isinstance(err, FileNotFoundError) and err.filename:
            message = f"File not found: {err.filename}"
        else:
            message = str(err)
        sys.exit(f"Error: {message}")
    except KeyboardInterrupt:
        sys.exit("Stopped. If a campaign was already launched it is still running: use the pause command.")


# ---------------------------------------------------------------------------
# Input: the settings, the contacts and the do-not-call list
# ---------------------------------------------------------------------------

def on_test_server() -> bool:
    return urlparse(os.getenv("CAMPAIGN_API_URL", API)).hostname == "127.0.0.1"


def now() -> datetime:
    pretend = os.getenv("CAMPAIGN_TEST_NOW", "")  # the free tester can move the clock, a real run can't
    return datetime.fromisoformat(pretend) if pretend and on_test_server() else datetime.now(IST)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")  # Excel puts an invisible mark (BOM) at the start
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8. In Excel, use Save As and choose "
                         "'CSV UTF-8 (Comma delimited)'.") from None


def read_rows(path: Path, needed: tuple) -> list[dict]:
    """The rows of a CSV. Anything unclear stops the program: a row that is lost here could be a person who said no."""
    reader = csv.DictReader(io.StringIO(read_text(path)), strict=True)
    rows = []
    try:
        columns = reader.fieldnames or []
        if len(columns) == 1 and re.search(r"[;\t|]", columns[0]):
            raise ValueError(f"{path.name} has semicolons or tabs between its columns, not commas. In Excel, use Save As and "
                             "choose 'CSV UTF-8 (Comma delimited)'. If you still get semicolons, use Google Sheets: "
                             "File > Download > Comma-separated values.")
        missing = [c for c in needed if c not in columns]
        if missing:
            raise ValueError(f"{path.name} needs a column called '{missing[0]}'. The first line must hold the column names.")
        twice = [c for c in columns if c and columns.count(c) > 1]
        if twice:
            raise ValueError(f"{path.name} has two columns called '{twice[0]}'. Keep one of them.")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}, line {reader.line_num}: this row has a different number of columns from "
                                 "the first line. Put double quotes around text that has a comma in it.")
            if any("\n" in v for v in row.values()):  # one missing quote can swallow the rows below it
                raise ValueError(f"{path.name}, line {reader.line_num}: a cell runs over more than one line. Look for a "
                                 "missing double quote at or above this line.")
            row = {k: " ".join(v.split()) for k, v in row.items()}
            if any(row.values()):
                rows.append({**row, "line": reader.line_num})
    except csv.Error:
        raise ValueError(f"{path.name}, line {reader.line_num}: a double quote is missing or in the wrong place, at or "
                         "above this line.") from None
    return rows


def clean_phone(text: str) -> str:
    """The 10 digits of an Indian mobile number, or "" when it isn't one."""
    if re.search(r"[^0-9+()\s-]", text):  # letters, or 9.19E+11 when Excel has rounded the number
        return ""
    if "+" in text and not re.match(r"\s*\(?\+\s*91", text):  # +65 9876 5432 also has 10 digits
        return ""
    digits = re.sub(r"[^0-9]", "", text)
    if "+" in text and len(digits) != 12:  # +91 98765432 has 10 digits, but it is a number with 2 missing
        return ""
    for prefix in ("91", "0"):
        if len(digits) == 10 + len(prefix) and digits.startswith(prefix):
            digits = digits[len(prefix):]
    # Real mobile numbers start with 6 to 9. 00000 marks the made-up numbers in the sample files.
    return digits if re.fullmatch(r"[6-9][0-9]{9}|00000[0-9]{5}", digits) else ""


def clean_date(text: str) -> date | None:
    for pattern in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    return None


def clean_amount(text: str) -> Decimal | None:
    """The exact amount in rupees, or None when it isn't clear. Decimal, because a float changes some amounts."""
    match = re.fullmatch(r"₹? ?([0-9]+|[0-9]{1,3}(?:,[0-9]{2,3})*,[0-9]{3})(\.[0-9]{1,2})?", text)
    return Decimal(match[1].replace(",", "") + (match[2] or "")) if match else None


def plain_amount(amount: Decimal) -> str:
    """How the amount is uploaded: 4250 or 125430.50, never 1.2e+06."""
    return f"{amount:.0f}" if amount == amount.to_integral_value() else f"{amount:.2f}"


def show_amount(amount: Decimal) -> str:
    """₹1,25,430.50, with commas as in India."""
    rupees, dot, paise = plain_amount(amount).partition(".")
    return "₹" + re.sub(r"(?<=[0-9])(?=(?:[0-9]{2})*[0-9]{3}$)", ",", rupees) + dot + paise


def same_key(text: str) -> str:
    """'LN-1001', 'ln-1001 ' and 'LN- 1001' are the same customer."""
    text = unicodedata.normalize("NFKC", text)
    return "".join(c for c in text if not c.isspace() and unicodedata.category(c) != "Cf").casefold()


def load_settings(path: Path) -> dict:
    try:
        s = json.loads(read_text(path))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} has a punctuation mistake: {err}") from None
    if not isinstance(s, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}, like the sample.")
    unknown = sorted(set(s) - set(SETTINGS))
    if unknown:
        raise ValueError(f"{path.name} has a setting the program doesn't know: '{unknown[0]}'. Check the spelling.")
    for field in ("name", "agent_id", "calling_number", "call_day", "call_from", "call_until", "rules_checked_by"):
        if not isinstance(s.get(field), str) or not s[field].strip():
            raise ValueError(f"{path.name} needs a '{field}' in double quotes.")
    if len(s["name"]) > 24:
        raise ValueError(f"The name in {path.name} can have up to 24 characters. The program adds the date and time.")
    for field in ("call_from", "call_until"):
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", s[field]):
            raise ValueError(f"'{field}' in {path.name} must be a 24-hour time with 5 characters, like 09:30 or 18:00.")
    if not EARLIEST <= s["call_from"] < s["call_until"] <= LATEST:
        raise ValueError(f"Calling hours {s['call_from']} to {s['call_until']} are not allowed. Stay between {EARLIEST} "
                         f"and {LATEST} Indian time, with call_from before call_until.")
    if s.get("phone_style") not in PHONE_STYLES:
        raise ValueError(f"'phone_style' in {path.name} must be one of: {', '.join(PHONE_STYLES)}.")
    for field, low in (("max_people", 1), ("try_again_minutes", 15)):
        if type(s.get(field)) is not int or s[field] < low:
            raise ValueError(f"'{field}' in {path.name} must be a whole number, {low} or more, without quotes.")
    outcomes = []
    for field in ("end_calls_after", "try_again_after"):
        if not isinstance(s.get(field), list) or not all(isinstance(o, str) and o.strip() for o in s[field]):
            raise ValueError(f"'{field}' in {path.name} must be a list of call outcomes, like [\"No Answer\"].")
        outcomes += s[field]
    if not s["end_calls_after"] or len(set(outcomes)) != len(outcomes):
        raise ValueError(f"{path.name} needs at least one outcome in 'end_calls_after', and no outcome twice.")
    return s


def calling_window(settings: dict) -> tuple[datetime, datetime]:
    """One day only. The end time is then a hard stop, so no call can fall in the night between two days."""
    today = now().date()
    day = {"today": today, "tomorrow": today + timedelta(days=1)}.get(settings["call_day"].lower())
    day = day or clean_date(settings["call_day"])
    if not day:
        raise ValueError(f"call_day '{settings['call_day']}' is not a day. Use today, tomorrow or a date like 2027-01-15.")
    start, end = (datetime.fromisoformat(f"{day}T{settings[k]}:00+05:30") for k in ("call_from", "call_until"))
    if start < now() + NOTICE + timedelta(minutes=5):  # 5 minutes for the uploads
        raise ValueError(f"The calls would start at {show_time(start)}, which is past or too soon. The start must be at "
                         "least 35 minutes away. Change call_day or call_from.")
    return start, end


def show_time(t: datetime) -> str:
    return f"{t.astimezone(IST):%a %d %b %Y, %H:%M}"


def show_phone(digits: str) -> str:
    return f"+91 {digits[:5]} {digits[5:]}"


def load_dnd(path: Path) -> set[str]:
    rows = read_rows(path, ("phone_number",))
    for row in rows:  # skipping a bad row here could mean calling someone who said no
        if not clean_phone(row["phone_number"]):
            raise ValueError(f"{path.name}, line {row['line']}: '{row['phone_number']}' is not a 10-digit Indian mobile "
                             "number. Every number in the do-not-call list must be readable, so nothing was sent.")
    if not rows:
        raise ValueError(f"{path.name} has no numbers. A campaign never runs without a do-not-call list. If nobody has "
                         "opted out yet, put one of your own office numbers in it.")
    return {clean_phone(r["phone_number"]) for r in rows}


def why_not(row: dict, dnd: set[str]) -> tuple[str, bool]:
    """Why a row can't be called ("" if it can), and whether it also rules out this person's other rows."""
    given = clean_date(row["consent_date"])
    # These come first: a "no" counts for the person, even in a row with a bad phone number.
    if row["phone"] in dnd:
        return "on the do-not-call list", True
    if row["consent"].lower() != "yes":
        return "no consent recorded", True
    if not given or given > now().date() or not row["consent_source"]:
        return "consent has no valid date or source", True
    if row["hold"]:
        return f"on hold: {row['hold']}", True
    if not row["phone"]:
        return "phone number is not a 10-digit Indian mobile number", False
    if not same_key(row["customer_ref"]) or not same_key(row["customer_name"]):
        return "customer_ref or customer_name is empty", False
    amount = clean_amount(row["amount_due"])
    if amount is None:
        return "amount_due is not a clear amount in rupees", False
    return ("", False) if amount > 0 else ("nothing is due", False)


def sort_contacts(rows: list[dict], dnd: set[str]) -> tuple[list[dict], list[dict]]:
    """Split the rows into people to call and rows to leave out, each left-out row with a reason."""
    parent: dict[tuple, tuple] = {}

    def person(key: tuple) -> tuple:
        """Rows that share a customer_ref or a number, directly or through another row, end at the same key."""
        while parent.setdefault(key, key) != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    names: dict[tuple, set] = {}
    for row in rows:
        row["phone"] = clean_phone(row["phone_number"])
        row["reason"], row["blocks"] = why_not(row, dnd)
        ref, name = same_key(row["customer_ref"]), same_key(row["customer_name"])
        keys = [key for key in (("ref", ref), ("phone", row["phone"])) if key[1]] or [("line", row["line"])]
        parent[person(keys[-1])] = person(keys[0])
        row["key"] = keys[0]
        for key in keys:
            names.setdefault(key, set()).update({name} - {""})
    blocked = {person(row["key"]) for row in rows if row["blocks"]}
    chosen: dict[tuple, dict] = {}
    for row in rows:
        if row["reason"]:
            continue
        who = person(row["key"])
        first = chosen.get((who, same_key(row["customer_name"])))
        if len(names[("phone", row["phone"])]) > 1:  # calling the wrong person tells them someone else's business
            row["reason"] = "two customers share this number"
        elif len(names[row["key"]]) > 1:
            row["reason"] = "two names have this customer_ref"
        elif who in blocked:
            row["reason"] = "another row for this customer or number can't be called"
        elif first:
            row["reason"] = (f"same number as {first['customer_ref']}" if first["phone"] == row["phone"]
                             else f"one call per customer, already on line {first['line']}")
        else:
            chosen[who, same_key(row["customer_name"])] = row
    return [r for r in rows if not r["reason"]], [r for r in rows if r["reason"]]


def load_plan(contacts: Path, dnd_path: Path, settings_path: Path) -> dict:
    """Read and check all three files. Nothing is sent."""
    settings, dnd = load_settings(settings_path), load_dnd(dnd_path)
    rows = read_rows(contacts, CONTACT_COLUMNS)
    unused = [c for c in (rows[0] if rows else {}) if c not in CONTACT_COLUMNS and c != "line" and any(r[c] for r in rows)]
    call, skip = sort_contacts(rows, dnd)
    if not call:
        reasons = "; ".join(sorted({r["reason"] for r in skip})) or "the file has no rows"
        raise ValueError(f"Nobody in {contacts.name} can be called ({reasons}).")
    if len(call) > settings["max_people"]:
        raise ValueError(f"{len(call)} people would be called, but max_people in {settings_path.name} is "
                         f"{settings['max_people']}. Raise it only if you meant to call this many.")
    facts = [[[r["customer_ref"], r["customer_name"], r["phone"], r["amount_due"]] for r in call], sorted(dnd), settings]
    return {"settings": settings, "dnd": dnd, "call": call, "skip": skip, "unused": unused,
            "fingerprint": hashlib.sha256(json.dumps(facts, sort_keys=True).encode()).hexdigest()}


def refuse_sample_data(plan: dict) -> None:
    """The sample files work with the free tester only."""
    if on_test_server():
        return
    if any(r["phone"].startswith("00000") for r in plan["call"]):
        raise ValueError("These are the made-up sample contacts. Use your own contacts file for a real campaign.")
    if plan["settings"]["rules_checked_by"].upper().startswith("SAMPLE"):
        raise ValueError("Before a real campaign, a qualified person must check the latest calling rules for your case. "
                         "Then put their name in 'rules_checked_by' in your settings file.")


# ---------------------------------------------------------------------------
# What the user sees before anything happens
# ---------------------------------------------------------------------------

def print_people(plan: dict, start: datetime, end: datetime, reasons: bool = False) -> None:
    print(f"Will be called ({len(plan['call'])}):")
    for r in plan["call"]:
        print(f"  {r['customer_ref']:<9} {r['customer_name']:<16} {show_phone(r['phone'])}  "
              f"{show_amount(clean_amount(r['amount_due']))} due")
    print(f"Left out ({len(plan['skip'])})" + (":" if reasons else ". Run check to see why."))
    for r in plan["skip"] if reasons else []:
        print(f"  {r['customer_ref'] or 'line ' + str(r['line']):<9} {r['customer_name']:<16} {r['reason']}")
    for column in plan["unused"]:
        print(f"NOTE: the column '{column or '(no name)'}' in your contacts is not used. If it says why someone must not be "
              "called, put that in 'hold'.")
    print(f"Calls: {show_time(start)} to {end:%H:%M}, Indian time.")


def safe_cell(text: str) -> str:
    """A leading = + - or @ would make Excel run the text as a formula."""
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def save_plan(out: Path, plan: dict, start: datetime, end: datetime) -> None:
    out.mkdir(parents=True, exist_ok=True)
    s = plan["settings"]
    lines = ["# Call plan", "", f"**{len(plan['call'])} people would be called, {len(plan['skip'])} rows are left out.**",
             "", f"- Campaign: {s['name']}", f"- Calls: {show_time(start)} to {end:%H:%M}, Indian time",
             f"- Do-not-call list: {len(plan['dnd'])} numbers", f"- Calling rules checked by: {s['rules_checked_by']}",
             "", "## Will be called", "", "| Ref | Name | Number | Due |", "|---|---|---|---|"]
    lines += [f"| {r['customer_ref']} | {r['customer_name']} | {show_phone(r['phone'])} | "
              f"{show_amount(clean_amount(r['amount_due']))} |" for r in plan["call"]]
    lines += ["", "## Left out", "", "| Line | Ref | Name | Why |", "|---|---|---|---|"]
    lines += [f"| {r['line']} | {r['customer_ref']} | {r['customer_name']} | {r['reason']} |" for r in plan["skip"]]
    (out / "call_plan.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with (out / "left_out.csv").open("w", encoding="utf-8-sig", newline="") as f:  # -sig: Excel shows Hindi correctly
        writer = csv.writer(f)
        writer.writerow(["line", "customer_ref", "customer_name", "phone_number", "reason"])
        writer.writerows([r["line"], *(safe_cell(r[k]) for k in ("customer_ref", "customer_name", "phone_number", "reason"))]
                         for r in plan["skip"])


# ---------------------------------------------------------------------------
# The Campaign Manager API
# ---------------------------------------------------------------------------

def error_text(response) -> str:
    """The API documents several error shapes. Find the message in any of them."""
    try:
        body = response.json()
    except ValueError:
        return response.text[:200]
    if not isinstance(body, dict):
        return str(body)[:200]
    error = body.get("error")
    message = body.get("message") or (error.get("message") if isinstance(error, dict) else error) or body.get("detail")
    if isinstance(message, list):  # validation errors: one entry per field
        message = "; ".join(f"{'.'.join(map(str, d.get('loc', [])))}: {d.get('msg')}" for d in message)
    return str(message or body)[:300]


class CampaignApi:
    def __init__(self) -> None:
        self.url = os.getenv("CAMPAIGN_API_URL", API).rstrip("/")
        if self.url != API and not on_test_server():
            raise ValueError(f"CAMPAIGN_API_URL can only be {API}, so your key never goes anywhere else.")
        self.key = os.getenv("GNANI_CAMPAIGN_KEY", "").strip()
        if not self.key:
            raise ValueError("Set GNANI_CAMPAIGN_KEY in your environment or in a .env file.")
        if any(c.isspace() for c in self.key) or not self.key.isascii():
            raise ValueError("GNANI_CAMPAIGN_KEY has spaces or unusual characters in it. Paste it again.")

    def call(self, method: str, path: str, repeat: bool = False, longest_wait: int = 60, **kwargs) -> dict | list:
        """One request. Only repeat=True is sent again after a dropped connection, because the first one may have worked."""
        for attempt in range(1, 5):
            wait = 2 * attempt
            try:
                r = requests.request(method, self.url + path, headers={"x-api-key": self.key},
                                     timeout=(10, 60), allow_redirects=False, **kwargs)
            except requests.RequestException as err:
                problem, again = f"no answer ({err.__class__.__name__})", repeat
            else:
                if r.status_code < 300:
                    try:
                        body = r.json()
                    except ValueError:
                        raise NoAnswer("The Campaign Manager's answer could not be read.") from None
                    # Most answers wrap the data in "response". Some, such as stop, send it bare.
                    return body["response"] if isinstance(body, dict) and "response" in body else body
                if r.status_code == 401:
                    raise ValueError("The Campaign Manager refused the key (401). It needs its own key, set up by Gnani. "
                                     "The vach_ key for voices and speech may not work here.")
                if r.status_code == 403:
                    raise ValueError(f"The key is not allowed to do this (403): {error_text(r)}. It needs the permissions "
                                     "campaigns, contact_lists and suppression_lists, and an org_admin user.")
                if r.status_code != 429 and r.status_code < 500:
                    raise ValueError(f"The Campaign Manager returned {r.status_code}: {error_text(r)}")
                problem = f"returned {r.status_code}"
                again = repeat or r.status_code == 429  # 429 means it was not carried out
                if r.headers.get("Retry-After", "").isdigit():
                    wait = int(r.headers["Retry-After"])
            if not again or attempt == 4:
                raise NoAnswer(f"The Campaign Manager gave no clear answer: {problem}.")
            wait = min(wait, longest_wait)
            print(f"  Retrying ({attempt} of 3): {problem}. Trying again in {wait}s.", file=sys.stderr)
            time.sleep(wait)
        raise AssertionError("unreachable")

    def campaign(self, campaign_id: str) -> dict:
        return self.call("GET", f"/v1/campaigns/{quote(campaign_id, safe='')}", repeat=True)

    def agents(self) -> list[dict]:
        found, page = [], 1
        while True:
            answer = self.call("GET", "/v1/agents", repeat=True, params={"page": page, "pageSize": 100})
            found += answer["data"]
            if page >= answer.get("totalPages", 1):
                return found
            page += 1


def csv_text(columns: list[str], rows: list[list[str]]) -> str:
    text = io.StringIO(newline="")
    csv.writer(text).writerows([columns, *rows])
    return text.getvalue()


def check_contacts_text(text: str, plan: dict, prefix: str) -> None:
    """Read the finished upload back and compare it with your own file. The agent speaks these amounts."""
    sent = list(csv.DictReader(io.StringIO(text, newline="")))
    for row, ready in zip(plan["call"], sent, strict=True):
        original = Decimal(re.sub(r"[₹, ]", "", row["amount_due"]))
        if (not re.fullmatch(r"[0-9]+(\.[0-9]{2})?", ready["amount_due"]) or Decimal(ready["amount_due"]) != original
                or ready["phone_number"] != prefix + row["phone"] or ready["customer_ref"] != row["customer_ref"]
                or ready["customer_name"] != row["customer_name"]):
            raise ValueError(f"Line {row['line']} of your contacts would be uploaded wrongly, so nothing was sent.")


def upload(api: CampaignApi, kind: str, name: str, text: str) -> str:
    """Send a CSV as a new contact list or exclusion list. Returns its id."""
    field = {"contact-lists": "contactListId", "exclusion-lists": "exclusionListId"}[kind]
    return api.call("POST", f"/v1/{kind}", data={"name": name},
                    files={"file": (f"{kind}.csv", text.encode("utf-8"), "text/csv")})[field]


def wait_until_ready(api: CampaignApi, kind: str, list_id: str) -> dict:
    deadline = time.monotonic() + WAIT_SECONDS
    while True:
        details = api.call("GET", f"/v1/{kind}/{quote(list_id, safe='')}", repeat=True)
        if details["status"] == "ready":
            return details
        what = "do-not-call list" if kind == "exclusion-lists" else "contact list"
        if details["status"] == "failed" or time.monotonic() > deadline:
            raise ValueError(f"The {what} is '{details['status']}', not 'ready'. The campaign can't be launched. "
                             "Run create --again to upload it again.")
        time.sleep(0 if on_test_server() else 3)


def check_dnd_list(details: dict, expected: int) -> None:
    """Every number must have been accepted. One rejected row could be one person called against their wish."""
    if details["status"] != "ready" or details.get("validRows") != expected or details.get("rejectedRows") != 0:
        raise ValueError(f"The do-not-call list was not fully accepted: status {details['status']}, "
                         f"{details.get('validRows')} of {expected} numbers valid, {details.get('rejectedRows')} rejected. "
                         "The campaign can't be launched.")


def segment(settings: dict) -> dict:
    """Who calls, from which number, and what happens after each outcome."""
    rules = [{"dispositions": settings["end_calls_after"], "action": "exit_campaign"}]
    if settings["try_again_after"]:
        rules.append({"dispositions": settings["try_again_after"], "action": "retry",
                      "retryAfterS": settings["try_again_minutes"] * 60, "maxRetries": 1})
    result = {"name": "Everyone", "agentId": settings["agent_id"],
              "callingNumber": {"trunk": settings["calling_number"], "isRotationEnabled": False},
              "retryRules": {"maxRetriesPerContact": 1, "maxRetriesPerDay": 1, "dispositionRules": rules}}
    if settings.get("persona_id"):
        result["personaId"] = settings["persona_id"]
    return result


def check_agent(api: CampaignApi, settings: dict) -> None:
    agent = next((a for a in api.agents() if a["agentId"] == settings["agent_id"]), None)
    if not agent:
        raise ValueError(f"No agent has the id '{settings['agent_id']}'. Run the agents command to see yours.")
    if agent.get("voicePersonas") and not settings.get("persona_id"):
        raise ValueError(f"Agent '{agent['name']}' has more than one voice. Run the agents command and put the id of the "
                         "voice you want in 'persona_id'.")
    labels = [d["label"] for d in api.call("GET", "/v1/dispositions", repeat=True, params={"agentId": agent["agentId"]})]
    unknown = [o for o in settings["end_calls_after"] + settings["try_again_after"] if o not in labels]
    if unknown:
        raise ValueError(f"The agent has no call outcome '{unknown[0]}'. Its outcomes are: {', '.join(labels)}.")


# ---------------------------------------------------------------------------
# The commands
# ---------------------------------------------------------------------------

def state_path(out: Path) -> Path:
    return out / "campaign_state.json"


def load_state(out: Path) -> dict:
    path = state_path(out)
    return json.loads(read_text(path)) if path.exists() else {}


def save_state(out: Path, state: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    state_path(out).write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def next_command(args, command: str) -> str:
    """The exact command to type next, so nobody has to look it up while calls are going out."""
    python = "python" if os.name == "nt" else "python3"
    tester = "dry_run.py " if on_test_server() else ""
    folder = "" if args.out == HERE / "out" else f' --out "{args.out}"'
    return f"{python} {tester}run_campaign.py {command}{folder}"


def check(args) -> dict:
    plan = load_plan(args.contacts, args.dnd, args.settings)
    start, end = calling_window(plan["settings"])
    print_people(plan, start, end, reasons=args.command == "check")
    save_plan(args.out, plan, start, end)
    print(f"Saved call_plan.md and left_out.csv to {args.out}.")
    return {**plan, "start": start, "end": end}


def show_agents(args) -> None:
    api = CampaignApi()
    for a in api.agents():
        print(f"{a['agentId']}  {a['name']}")
        for persona in a.get("voicePersonas") or []:
            print(f"  voice: {json.dumps(persona, ensure_ascii=False)}")
        labels = api.call("GET", "/v1/dispositions", repeat=True, params={"agentId": a["agentId"]})
        print(f"  outcomes: {', '.join(d['label'] for d in labels) or 'none'}")


def create(args) -> None:
    """Upload both lists and make a draft. A draft never calls anyone."""
    plan = check(args)
    refuse_sample_data(plan)
    api, settings = CampaignApi(), plan["settings"]
    state = load_state(args.out)
    if state.get("ready"):
        old = api.campaign(state["campaign_id"])["state"]
        if old in ("scheduled", "ongoing", "paused"):
            raise ValueError(f"The campaign in this folder is {old}. Stop it first, or use another --out folder. "
                             "Its id is needed to pause it, so it is not replaced.")
        if not args.again:
            raise ValueError(f"This folder already has a campaign ({old}). Run launch, or run create --again to make "
                             "a new one from your current files.")
        state = {}
    same_run = state.get("fingerprint") == plan["fingerprint"] and state.get("start") == plan["start"].isoformat()
    if not same_run or args.again:  # otherwise carry on where a stopped create left off
        # The time makes every name and file different: the API refuses a list it has seen before.
        state = {"run": f"{now():%Y%m%d-%H%M%S}", "fingerprint": plan["fingerprint"], "people": len(plan["call"]),
                 "dnd_numbers": len(plan["dnd"]), "start": plan["start"].isoformat(), "end": plan["end"].isoformat()}
    run_id, prefix = state["run"], PHONE_STYLES[settings["phone_style"]]
    people = csv_text(["phone_number", "customer_name", "customer_ref", "amount_due", "run"],  # only what the agent needs
                      [[prefix + r["phone"], r["customer_name"], r["customer_ref"],
                        plain_amount(clean_amount(r["amount_due"])), run_id] for r in plan["call"]])
    check_contacts_text(people, plan, prefix)
    check_agent(api, settings)

    # The do-not-call list goes first. If it fails, no contact has left this computer.
    if "dnd_id" not in state:
        state["dnd_id"] = upload(api, "exclusion-lists", f"{settings['name']} DND {run_id}",
                                 csv_text(["phone_number", "run"], [[prefix + p, run_id] for p in sorted(plan["dnd"])]))
        save_state(args.out, state)
    check_dnd_list(wait_until_ready(api, "exclusion-lists", state["dnd_id"]), state["dnd_numbers"])
    print(f"Do-not-call list ready: {state['dnd_numbers']} numbers, none rejected.")

    if "contacts_id" not in state:
        state["contacts_id"] = upload(api, "contact-lists", f"{settings['name']} {run_id}", people)
        save_state(args.out, state)
    wait_until_ready(api, "contact-lists", state["contacts_id"])
    print(f"Contact list ready: {state['people']} people.")

    if "campaign_id" not in state:
        campaign = api.call("POST", "/v1/campaigns", json={
            "name": f"{settings['name']} {run_id}", "audienceSource": "audienceList",
            "contactListId": state["contacts_id"], "segments": [segment(settings)],
            "schedule": {"startDate": state["start"], "endDate": state["end"], "timezone": "Asia/Kolkata"}})
        state["campaign_id"] = campaign["campaignId"]
        save_state(args.out, state)
    api.call("PUT", f"/v1/campaigns/{state['campaign_id']}/exclusion-lists/{state['dnd_id']}", repeat=True)
    check_campaign(api, state, "draft", settings)
    state["ready"] = True
    save_state(args.out, state)
    print(f"Do-not-call list attached. Draft campaign made: {state['campaign_id']}")
    print(f"Nobody has been called. Next, see the final list: {next_command(args, 'launch')}")


def check_campaign(api: CampaignApi, state: dict, expected: str, settings: dict) -> None:
    """Ask the API what it really has. Anything unexpected blocks the launch."""
    campaign = api.campaign(state["campaign_id"])
    if campaign["state"] != expected:
        raise ValueError(f"The campaign is '{campaign['state']}', and this needs '{expected}'.")
    if state["dnd_id"] not in (campaign.get("suppressionListIds") or []):
        raise ValueError("The do-not-call list is not attached to the campaign, so it can't be launched. "
                         "Run create again.")
    if campaign.get("contactListId") != state["contacts_id"]:
        raise ValueError("The campaign has a different contact list from the one this program uploaded. "
                         "Run create --again.")
    if (campaign.get("totalAudience") or 0) > state["people"]:
        raise ValueError(f"The campaign says it has {campaign['totalAudience']} people, not {state['people']}. "
                         "Run create --again.")
    wanted = segment(settings)
    for got in campaign.get("segments") or []:
        trunk = (got.get("callingNumber") or wanted["callingNumber"]).get("trunk")
        if (got.get("agentId", wanted["agentId"]), trunk) != (wanted["agentId"], wanted["callingNumber"]["trunk"]):
            raise ValueError("The campaign has a different agent or calling number from your settings. Run create --again.")
    for field, wanted in (("startDate", state["start"]), ("endDate", state["end"])):
        got = campaign.get(field)
        if not got or datetime.fromisoformat(got.replace("Z", "+00:00")) != datetime.fromisoformat(wanted):
            raise ValueError(f"The campaign's {field} is {got}, not {wanted}. Run create --again.")
    check_dnd_list(api.call("GET", f"/v1/exclusion-lists/{state['dnd_id']}", repeat=True), state["dnd_numbers"])


def check_time(state: dict, resuming: bool) -> None:
    start, end = datetime.fromisoformat(state["start"]), datetime.fromisoformat(state["end"])
    if resuming and not now() < end:
        raise ValueError(f"The calling window ended at {show_time(end)}. Run create --again for another day.")
    if not resuming and start < now() + NOTICE:
        raise ValueError(f"The start, {show_time(start)}, is less than 30 minutes away or past. Run create --again.")


def start_calls(args) -> None:
    """launch and resume: the only two commands that make phones ring."""
    resuming = args.command == "resume"
    if args.really_call and not on_test_server() and not sys.stdin.isatty():
        raise ValueError("A person has to type the confirmation, so this can't run from a script or a schedule.")
    state = load_state(args.out)
    if not state.get("ready"):
        raise ValueError(f"There is no finished draft in {args.out}. Run create first.")
    plan = load_plan(args.contacts, args.dnd, args.settings)
    if plan["fingerprint"] != state["fingerprint"]:
        raise ValueError("Your contacts, do-not-call list or settings have changed since the upload, so the campaign is "
                         "out of date. " + ("Run stop, then create --again." if resuming else "Run create --again."))
    refuse_sample_data(plan)
    check_time(state, resuming)
    api = CampaignApi()
    expected = "paused" if resuming else "draft"
    check_campaign(api, state, expected, plan["settings"])
    start, end = datetime.fromisoformat(state["start"]), datetime.fromisoformat(state["end"])
    print_people(plan, start, end)
    save_plan(args.out, plan, start, end)  # a later check may have written another day into call_plan.md
    print(f"Do-not-call list: attached and ready, {state['dnd_numbers']} numbers.")
    if not args.really_call:
        print(f"Nobody has been called. To {args.command}, run the same command with --really-call at the end.")
        return
    phrase = f"CALL {state['people']} PEOPLE"
    try:
        typed = input(f"To {args.command}, type {phrase} and press Enter: ").strip()
    except EOFError:
        typed = ""
    if typed != phrase:
        raise ValueError("The text did not match, so nobody was called.")
    check_time(state, resuming)  # again: the question may have waited for an hour
    check_campaign(api, state, expected, plan["settings"])
    try:
        campaign = api.call("POST", f"/v1/campaigns/{state['campaign_id']}/{'resume' if resuming else 'start'}")
    except NoAnswer as err:
        raise ValueError(f"{err} THE CAMPAIGN MAY BE RUNNING. Run status now, and pause or stop if it is.") from None
    print(f"The campaign is now {campaign.get('state', 'in an unknown state: run status')}.")
    print(f"TO PAUSE ONCE IT IS CALLING:  {next_command(args, 'pause')}")
    print(f"To cancel it for good:        {next_command(args, 'stop')}")


def campaign_id(args) -> str:
    found = args.id or load_state(args.out).get("campaign_id")
    if not found:
        raise ValueError(f"No campaign is saved in {args.out}. Add --id and the campaign's id, or --out and its folder.")
    return quote(found, safe="")


def halt(args, action: str, done: str, already: tuple) -> None:
    """Pause or stop. No file checks and no questions: when calls must end, nothing may stand in the way."""
    api, found = CampaignApi(), campaign_id(args)
    help_text = "Try again now, or do it in the Gnani app (Deploy > Campaigns), or phone your Gnani contact."
    try:
        state = api.call("POST", f"/v1/campaigns/{found}/{action}", repeat=True, longest_wait=5).get("state")
    except NoAnswer as err:
        raise ValueError(f"{err} THE CAMPAIGN MAY STILL BE CALLING. {help_text}") from None
    except ValueError as err:
        try:
            state = api.campaign(found)["state"]  # a second try can find it already paused
        except (ValueError, KeyError):
            raise ValueError(f"NOT {done.upper()}. {err} {help_text}") from None
        if state == "scheduled":
            raise ValueError("The campaign has not started yet, and the API can only pause a running one. "
                             "To cancel it for good, run stop.") from None
        if state not in already:
            raise ValueError(f"NOT {done.upper()}, the campaign is '{state}'. {err}") from None
    if state not in already:
        raise ValueError(f"NOT {done.upper()}: the API answered, but the campaign is '{state}'. {help_text}")
    print(f"The campaign is {state}. A call already in progress may still finish.")


def pause(args) -> None:
    halt(args, "pause", "paused", ("paused", "stopped", "completed"))


def stop(args) -> None:
    if not args.yes:
        try:
            typed = input("Stopping is for good: this campaign can never be started again. Type STOP and press Enter: ")
        except EOFError:
            typed = ""
        if typed.strip().upper() != "STOP":
            raise ValueError("Not stopped. To halt calls for now, run pause.")
    halt(args, "cancel", "stopped", ("stopped", "completed"))


def status(args) -> None:
    c = CampaignApi().campaign(campaign_id(args))
    print(f"{c['name']}: {c['state']}, {'calling now' if c.get('isDialing') else 'not calling right now'}.")
    for label, field in (("Starts", "startDate"), ("Ends", "endDate")):
        if c.get(field):
            print(f"  {label:<18} {show_time(datetime.fromisoformat(c[field].replace('Z', '+00:00')))}")
    print(f"  {'People':<18} {c.get('totalAudience')}")
    print(f"  {'Do-not-call lists':<18} {len(c.get('suppressionListIds') or [])} attached")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    commands = {}
    for name, function, text in (
            ("check", check, "check the files and show who would be called (offline)"),
            ("agents", show_agents, "list your agents and their call outcomes"),
            ("create", create, "upload both lists and make a draft campaign (calls nobody)"),
            ("launch", start_calls, "show the final list, and start calling with --really-call"),
            ("pause", pause, "pause a running campaign straight away"),
            ("resume", start_calls, "carry on with a paused campaign, with --really-call"),
            ("stop", stop, "stop a campaign for good"),
            ("status", status, "show what the campaign is doing")):
        p = commands[name] = sub.add_parser(name, help=text)
        p.set_defaults(function=function)
        if name != "agents":
            p.add_argument("--out", type=Path, default=HERE / "out", help="where results and the campaign's id are saved")
        if name in ("check", "create", "launch", "resume"):
            p.add_argument("--contacts", type=Path, default=HERE / "contacts.csv")
            p.add_argument("--dnd", type=Path, default=HERE / "dnd.csv", help="the do-not-call list")
            p.add_argument("--settings", type=Path, default=HERE / "campaign.json")
        if name in ("launch", "resume"):
            p.add_argument("--really-call", action="store_true", help="ask for the confirmation, then start calling")
        if name in ("pause", "stop", "status"):
            p.add_argument("--id", help="a campaign's id, if it is not the one saved in --out")
    commands["create"].add_argument("--again", action="store_true", help="make a new campaign from the current files")
    commands["stop"].add_argument("--yes", action="store_true", help="don't ask, stop at once")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")  # so an old Windows terminal can't stop on ₹
    args.function(args)
    if args.command == "check":
        print("Nothing was uploaded and nobody was called.")


if __name__ == "__main__":
    run(main)
