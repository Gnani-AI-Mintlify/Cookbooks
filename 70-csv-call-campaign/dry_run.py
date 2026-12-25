"""Test run_campaign.py for free, against a pretend Campaign Manager on this computer. No calls, no key, no internet.

    python dry_run.py run_campaign.py check --out out/test
    python dry_run.py run_campaign.py create --out out/test
    python dry_run.py run_campaign.py launch --really-call --out out/test
    python dry_run.py skip-to-start --out out/test
    python dry_run.py run_campaign.py pause --out out/test

The pretend service follows the rules on https://docs.gnani.ai (states, limits, error messages). It was written
from those pages, not copied from the real service, so the real one can behave differently where they are silent.
It remembers its campaigns in standin.json in the --out folder. skip-to-start moves its clock to the start of the calls.

See the program refuse a bad do-not-call list, or a service in trouble (the names are in BREAKS below):
    python dry_run.py --break dnd-fails run_campaign.py create --out out/test_bad

Run every check at once, as GitHub does:
    python dry_run.py selftest
"""

from __future__ import annotations

import csv
import io
import json
import os
import re
import runpy
import shutil
import socket
import subprocess
import sys
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from socketserver import TCPServer
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
IST = timezone(timedelta(hours=5, minutes=30))
KEY = "dry-run-key"
BREAKS = ("dnd-fails", "dnd-rejects-one", "dnd-not-attached", "busy", "no-launch-answer", "no-pause")
AGENTS = [{"agentId": "bot-42", "name": "Collections Bot", "iconId": "icon-1", "agentType": "voice",
           "voicePersonas": [], "queueName": None}]
OUTCOMES = ["Promise to Pay", "Already Paid", "Do Not Call", "No Answer", "Call Back Later"]


class Refused(Exception):
    def __init__(self, status: int, message, code: str = ""):
        self.status, self.message, self.code = status, message, code


def need(ok, message: str, status: int = 400, code: str = "invalid_request") -> None:
    if not ok:
        raise Refused(status, message, code)


# ---------------------------------------------------------------------------
# The pretend Campaign Manager
# ---------------------------------------------------------------------------

class StandIn:
    """Campaigns and lists, kept in a file so the next command finds them."""

    def __init__(self, path: Path, broken: str = ""):
        self.path, self.broken, self.busy_left = path, broken, 2
        self.data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {
            "clock": None, "campaigns": {}, "contact-lists": {}, "exclusion-lists": {}, "requests": []}

    def save(self) -> None:
        if not (self.data["contact-lists"] or self.data["exclusion-lists"]):
            return  # nothing to remember yet
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def now(self) -> datetime:
        return datetime.fromisoformat(self.data["clock"]) if self.data["clock"] else datetime.now(IST)

    def handle(self, method: str, path: str, query: dict, key: str, body: bytes, content_type: str):
        need(key == KEY, "Invalid API key", 401, "unauthorized")
        if self.broken == "busy" and self.busy_left:
            self.busy_left -= 1
            raise Refused(429, "Rate limit exceeded. Allowed 1 request(s) per 1 seconds. Retry in 1 seconds.")
        parts = path.strip("/").split("/")
        need(parts[0] == "v1", "Not Found", 404)
        parts = parts[1:]
        for c in self.data["campaigns"].values():  # a scheduled campaign starts by itself
            if c["state"] == "scheduled" and self.now() >= datetime.fromisoformat(c["startDate"]):
                c.update(state="ongoing", isDialing=True)
        if method == "GET" and parts == ["agents"]:
            return {"data": AGENTS, "pageNo": 1, "pageSize": int(query["pageSize"][0]), "totalCount": 1, "totalPages": 1}
        if method == "GET" and parts == ["dispositions"]:
            return [{"label": o, "isDefault": True} for o in OUTCOMES]
        if parts[0] in ("contact-lists", "exclusion-lists"):
            if method == "POST" and len(parts) == 1:
                return self.upload(parts[0], body, content_type)
            if method == "GET" and len(parts) == 2:
                return self.list_status(parts[0], parts[1])
        if parts[0] == "campaigns":
            if method == "POST" and len(parts) == 1:
                return self.wrap(self.create(json.loads(body)))
            campaign = self.data["campaigns"].get(parts[1]) if len(parts) > 1 else None
            need(campaign, "Campaign not found", 404, "not_found")
            if method == "GET" and len(parts) == 2:
                return self.wrap({**campaign, "suppressionListIds": []} if self.broken == "dnd-not-attached" else campaign)
            if method == "PUT" and len(parts) == 4 and parts[2] == "exclusion-lists":
                return self.wrap(self.attach(campaign, parts[3]))
            if method == "POST" and len(parts) == 3:
                return self.change_state(campaign, parts[2])
        raise Refused(404, "Not Found")

    @staticmethod
    def wrap(campaign: dict) -> dict:
        return {"status": "success", "message": "ok", "response": campaign, "requestId": str(uuid.uuid4())}

    def upload(self, kind: str, body: bytes, content_type: str) -> dict:
        form = BytesParser(policy=default).parsebytes(f"Content-Type: {content_type}\r\n\r\n".encode() + body)
        fields = {p.get_param("name", header="content-disposition"): p for p in form.iter_parts()}
        need("name" in fields and "file" in fields, "name and file are required", 422)
        need(fields["file"].get_filename().endswith((".csv", ".xlsx")), "Unsupported file type")
        name = fields["name"].get_payload(decode=True).decode()
        text = fields["file"].get_payload(decode=True).decode("utf-8")
        reader = csv.DictReader(io.StringIO(text))
        headers = [re.sub(r"[^a-z0-9]+", "_", h.lower()).strip("_") for h in reader.fieldnames or []]
        need("phone_number" in headers, "The file must have a phone_number column")
        need(not {"_id", "id", "org_id", "status", "dont_call"} & set(headers), "Reserved column name")
        for other in self.data[kind].values():
            need(other["name"] != name and other["text"] != text, "A list with this name or content already exists",
                 409, "conflict")
        rows = list(reader)
        rejected = sum(not all(r.values()) for r in rows)
        if kind == "exclusion-lists" and self.broken == "dnd-rejects-one":
            rejected = 1
        list_id = str(uuid.uuid4())
        self.data[kind][list_id] = {"name": name, "text": text, "status": "validating", "rows": len(rows),
                                    "rejected": rejected}
        field = "contactList" if kind == "contact-lists" else "exclusionList"
        return {f"{field}Id": list_id, "uploadId": list_id, f"{field}Status": "validating", "uploadStatus": "validating"}

    def list_status(self, kind: str, list_id: str) -> dict:
        found = self.data[kind].get(list_id)
        need(found, "List not found", 404, "not_found")
        steps = ["validating", "validated", "processing", "ready"]
        if found["status"] in steps[:-1]:  # one step further each time it is asked
            found["status"] = steps[steps.index(found["status"]) + 1]
        if kind == "exclusion-lists" and self.broken == "dnd-fails":
            found["status"] = "failed"
        if kind == "contact-lists":
            return {"listId": list_id, "name": found["name"], "status": found["status"], "sftpConnectionId": None}
        counts = found["status"] == "ready"
        return {"listId": list_id, "status": found["status"], "warnings": [], "batchId": list_id,
                "batchStatus": found["status"], "totalRows": found["rows"] if counts else None,
                "validRows": found["rows"] - found["rejected"] if counts else None,
                "rejectedRows": found["rejected"] if counts else None, "duplicateRows": 0 if counts else None,
                "sftpConnectionId": None}

    def create(self, body: dict) -> dict:
        allowed = {"name", "description", "audienceSource", "contactListId", "dbName", "collectionName", "filterFields",
                   "suppressionListIds", "contactRules", "schedule", "retryRules", "segments", "contactRulesMode"}
        need(set(body) <= allowed, [{"loc": ["body", k], "msg": "Extra inputs are not permitted", "type": "extra"}
                                    for k in set(body) - allowed], 422)
        need(1 <= len(body["name"].strip()) <= 40, "name must have 1 to 40 characters")
        campaigns = self.data["campaigns"].values()
        need(all(c["name"] != body["name"] for c in campaigns), "A campaign with this name exists", 409, "conflict")
        contacts = self.data["contact-lists"].get(body.get("contactListId"))
        need(contacts and contacts["status"] == "ready", "The contact list is not ready")
        need(all(c["contactListId"] != body["contactListId"] for c in campaigns), "The contact list is already assigned",
             409, "conflict")
        self.check_schedule(body["schedule"])
        self.check_segments(body["segments"])
        stamp = self.now().isoformat()
        campaign = {"campaignId": str(uuid.uuid4()), "name": body["name"], "description": None,
                    "audienceSource": "audienceList", "contactListId": body["contactListId"], "vbDetails": None,
                    "contactListName": contacts["name"], "suppressionListIds": [], "suppressionListNames": [],
                    "state": "draft", **{k: body["schedule"].get(k) for k in ("startDate", "endDate", "timezone")},
                    "isDialing": False, "totalAudience": contacts["rows"], "excludedAudience": 0,
                    "segments": body["segments"], "createdAt": stamp, "updatedAt": stamp, "completedAt": None}
        self.data["campaigns"][campaign["campaignId"]] = campaign
        return campaign

    def check_schedule(self, schedule: dict) -> None:
        start, end = (datetime.fromisoformat(schedule[k]).astimezone(IST) for k in ("startDate", "endDate"))
        need(start >= self.now() + timedelta(minutes=30), "startDate must be at least 30 minutes in the future")
        need(end >= start, "endDate must be on or after startDate")
        need(all("07:00" <= f"{t:%H:%M}" <= "21:00" for t in (start, end)), "Times must be between 07:00 and 21:00 IST")

    @staticmethod
    def check_segments(segments: list) -> None:
        need(1 <= len(segments) <= 10, "1 to 10 segments are needed")
        for s in segments:
            need(any(a["agentId"] == s["agentId"] for a in AGENTS), "Unknown agent")
            need(s["callingNumber"]["trunk"].strip(), "A calling number is needed")
            retry, seen = s["retryRules"], []
            need(1 <= retry["maxRetriesPerDay"] <= min(20, retry["maxRetriesPerContact"]), "Bad retry limits")
            need(1 <= len(retry["dispositionRules"]) <= 20, "At least one disposition rule is needed")
            for rule in retry["dispositionRules"]:
                need(rule["dispositions"] and rule["action"] in ("retry", "exit_campaign"), "Bad disposition rule")
                if rule["action"] == "retry":
                    need(rule["retryAfterS"] >= 900 and rule["maxRetries"] <= retry["maxRetriesPerContact"], "Bad retry rule")
                seen += rule["dispositions"]
            need(len(seen) == len(set(seen)), "A disposition is in two rules")

    def attach(self, campaign: dict, list_id: str) -> dict:
        found = self.data["exclusion-lists"].get(list_id)
        need(found and found["status"] == "ready", "The exclusion list is not found or not ready")
        need(campaign["state"] not in ("stopped", "completed"), "The campaign has ended", 409, "conflict")
        if list_id not in campaign["suppressionListIds"]:
            campaign["suppressionListIds"].append(list_id)
            campaign["suppressionListNames"].append(found["name"])
        return campaign

    def change_state(self, campaign: dict, action: str) -> dict:
        old = campaign["state"]
        allowed = {"start": ("draft",), "pause": ("ongoing",), "resume": ("paused",),
                   "cancel": ("ongoing", "paused", "scheduled")}
        need(action in allowed, "Not Found", 404)
        need(not (action == "pause" and self.broken == "no-pause"), "Unexpected error", 500, "internal_error")
        need(old in allowed[action], f"Cannot {action} a campaign in the {old} state", 409, "conflict")
        if action == "start":
            self.check_schedule(campaign)
            self.check_segments(campaign["segments"])
        ended = self.now() > datetime.fromisoformat(campaign["endDate"])
        new = {"start": "scheduled", "pause": "paused", "resume": "completed" if ended else "ongoing",
               "cancel": "stopped"}[action]
        campaign.update(state=new, isDialing=new == "ongoing", updatedAt=self.now().isoformat())
        need(not (action == "start" and self.broken == "no-launch-answer"), "Unexpected error", 500, "internal_error")
        return campaign if action == "cancel" else self.wrap(campaign)  # the docs say stop has no wrapper


def serve(standin: StandIn) -> TCPServer:
    class Handler(BaseHTTPRequestHandler):
        def answer(self) -> None:
            url = urlparse(self.path)
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            try:
                status, reply = 200, standin.handle(self.command, url.path, parse_qs(url.query),
                                                    self.headers.get("x-api-key", ""), body,
                                                    self.headers.get("Content-Type", ""))
            except Refused as err:
                status = err.status
                plain = status in (422, 429) or not err.code
                reply = {"detail": err.message} if plain else {"status": "failure", "message": err.message,
                                                               "errorCode": err.code}
            standin.data["requests"].append(f"{self.command} {url.path} -> {status}")
            standin.save()
            content = json.dumps(reply).encode()
            self.send_response(status)
            if status == 429:
                self.send_header("Retry-After", "1")
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        do_GET = do_POST = do_PUT = answer

        def log_message(self, *args) -> None:
            pass

    server = TCPServer(("127.0.0.1", 0), Handler)  # 0: any free port
    threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
    return server


# ---------------------------------------------------------------------------
# Run the program against it
# ---------------------------------------------------------------------------

def only_this_computer() -> None:
    """Block every connection except to the pretend service."""
    real = socket.socket.connect

    def connect(self, address):
        if address[0] != "127.0.0.1":
            raise OSError("the free test tried to use the internet, which is switched off")
        return real(self, address)

    socket.socket.connect = connect


def out_folder(args: list[str]) -> Path:
    for i, arg in enumerate(args):
        if arg == "--out" and i + 1 < len(args):
            return Path(args[i + 1])
        if arg.startswith("--out="):
            return Path(arg[6:])
    return HERE / "out"


def run_script(args: list[str], broken: str) -> int:
    standin = StandIn(out_folder(args) / "standin.json", broken)
    before = len(standin.data["requests"])
    server = serve(standin)
    os.environ.update(CAMPAIGN_API_URL=f"http://127.0.0.1:{server.server_address[1]}", GNANI_CAMPAIGN_KEY=KEY,
                      CAMPAIGN_TEST_NOW=standin.data["clock"] or "", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
    only_this_computer()
    sys.argv = args
    code = 0
    try:
        runpy.run_path(args[0], run_name="__main__")
    except SystemExit as stop:
        code = stop.code if isinstance(stop.code, int) else 1 if stop.code else 0
        if isinstance(stop.code, str):
            sys.stdout.flush()
            print(stop.code, file=sys.stderr, flush=True)
    server.shutdown()
    print(f"[dry run] Pretend service: {len(standin.data['requests']) - before} request(s). "
          "Nothing left this computer and no phone rang.")
    return code


def skip_to_start(args: list[str]) -> int:
    standin = StandIn(out_folder(args) / "standin.json")
    starts = [c["startDate"] for c in standin.data["campaigns"].values() if c["state"] == "scheduled"]
    if not starts:
        sys.exit("Error: no launched campaign is waiting to start in this folder. Run create and launch first.")
    standin.data["clock"] = (datetime.fromisoformat(max(starts)) + timedelta(minutes=1)).isoformat()
    standin.save()
    print(f"[dry run] The pretend clock now says {datetime.fromisoformat(standin.data['clock']):%a %d %b %Y, %H:%M}.")
    return 0


# ---------------------------------------------------------------------------
# selftest: every step and every way a launch must be refused
# ---------------------------------------------------------------------------

GO = "CALL 4 PEOPLE\n"


def scenarios(work: Path) -> dict[str, list[tuple]]:
    """Each step: arguments, what is typed, words that must appear, and whether it must succeed."""
    extra = work / "files"
    extra.mkdir(parents=True)
    contacts, dnd = ((HERE / n).read_text(encoding="utf-8") for n in ("contacts.csv", "dnd.csv"))
    settings = json.loads((HERE / "campaign.json").read_text(encoding="utf-8"))
    files = {"dnd_plus.csv": dnd.rstrip("\n") + "\n0000000109,Asked today\n", "dnd_bad.csv": dnd + "12345,Typo\n",
             "dnd_empty.csv": "phone_number,reason\n",
             "excel.csv": contacts.replace("+910000000113", "9.1E+11").replace("00000-00102", "+65 9876 5432"),
             "late.json": json.dumps({**settings, "call_until": "20:30"}),
             "past.json": json.dumps({**settings, "call_day": "2020-01-06"}),
             "few.json": json.dumps({**settings, "max_people": 3}),
             "day.json": json.dumps({**settings, "call_day": "today"}),
             "typo.json": json.dumps({**settings, "persona": "p1"}),
             "outcome.json": json.dumps({**settings, "try_again_after": ["Busy"]})}
    head, yes = contacts.splitlines()[0], "yes,2025-04-12,Loan agreement,"

    def table(*rows: str) -> str:
        return "\n".join([head, *rows]) + "\n"

    def person(ref: str, name: str, last: int, amount: str = "500", rest: str = yes) -> str:
        return f"{ref},{name},0000000{last},{amount},{rest}"

    amounts = ["1234567", '"12,345.67"', '"₹1,25,430.50"', "0.10", "4250.5", "99999999999999.99", "0050"]
    not_amounts = ["nan", "inf", "-500", "0", "10.555", "1e5", '"4,5"', "1.250.50", "", "५००"]
    no, hold = "no,,,", yes + "Complaint"
    files |= {
        "amounts.csv": table(*(person(f"A{i}", f"Payer {i}", 200 + i, a) for i, a in enumerate(amounts))),
        "not_amounts.csv": table(person("A1", "Payer One", 200),
                                 *(person(f"B{i}", f"Payer {i}", 210 + i, a) for i, a in enumerate(not_amounts))),
        # Everyone here has a row that would be called if the program looked at that row alone.
        "one_no.csv": table(
            person("A1", "Only Yes", 200), person("B3", "Said No", 201), person("b3 ", "Said No", 202, "500", '"no, complaint",,,'),
            person("B4", "On Hold", 203, "500", hold), person("B 4", "On Hold", 204),
            person("B5", "On List", 103), person("B5", "On List", 205),
            person("B6", "Bad Number", 20, "500", no), person("B6", "Bad Number", 206),
            person("B7", "Two Refs", 207, "500", no), person("B7", "Two Refs", 208), person("B8", "Two Refs", 208),
            person("B8", "Two Refs", 209), person("B9", "First Name", 210), person("B9", "Second Name", 211)),
        "one_call.csv": table(person("A1", "Two Phones", 200), person("a1", "two phones", 201), person("A2", "Two Phones", 201)),
        "short.csv": table(person("A1", "Payer One", 200), f"A2,Payer Two,+91 98765432,500,{yes}",
                           f"A3,Payer Three,९८७६५४३२१०,500,{yes}"),
        "notes.csv": table(person("A1", "Payer One", 200) + ",asked us to stop").replace("hold", "hold,remarks", 1),
        "semicolons.csv": contacts.replace(",", ";"), "tabs.csv": contacts.replace(",", "\t"),
        "twice.csv": table(person("A1", "Payer One", 200) + ",no").replace("hold", "hold,consent", 1),
        "dnd_quote.csv": 'phone_number,reason\n0000000103,"Asked\n0000000114,Asked\n0000000990,"Wrong"\n',
        "dnd_quote2.csv": 'phone_number,reason\n0000000103,"Asked\n0000000114,Asked"\n',
        "dnd_semicolons.csv": dnd.replace(",", ";")}
    for name, text in files.items():
        (extra / name).write_text(text, encoding="utf-8")
    f = {name: str(extra / name) for name in files}
    make, launch = (["create"], "", "Do-not-call list attached", True), (["launch", "--really-call"], GO, "now scheduled", True)
    sent = "0000000200,Payer 0,A0,1234567,|0000000201,Payer 1,A1,12345.67,|0000000202,Payer 2,A2,125430.50,|"
    sent += "0000000203,Payer 3,A3,0.10,|0000000204,Payer 4,A4,4250.50,|0000000205,Payer 5,A5,99999999999999.99,|"
    return {
        "exact amounts": [
            (["check", "--contacts", f["amounts.csv"]], "", "₹1,25,430.50 due", True),
            (["create", "--contacts", f["amounts.csv"]], "", "Draft campaign made", True),
            (["uploaded"], "", sent + "0000000206,Payer 6,A6,50,", True),
            (["check", "--contacts", f["not_amounts.csv"]], "", "Will be called (1)", True)],
        "one no covers the customer": [
            (["check", "--contacts", f["one_no.csv"]], "", "Will be called (1):\n  A1 ", True),
            (["check", "--contacts", f["one_no.csv"]], "", "another row for this customer", True),
            (["check", "--contacts", f["one_no.csv"]], "", "two names have this customer_ref", True),
            (["check", "--contacts", f["one_call.csv"]], "", "Will be called (1):\n  A1 ", True),
            (["check", "--contacts", f["one_call.csv"]], "", "one call per customer, already on line 2", True)],
        "day changed after upload": [make, (["launch", "--settings", f["day.json"]], "", "have changed since the upload", False),
                                     (["launch", "--really-call", "--settings", f["day.json"]], GO,
                                      "have changed since the upload", False)],
        "unclear files": [
            (["check", "--contacts", f["semicolons.csv"]], "", "has semicolons or tabs", False),
            (["check", "--contacts", f["tabs.csv"]], "", "has semicolons or tabs", False),
            (["check", "--dnd", f["dnd_semicolons.csv"]], "", "has semicolons or tabs", False),
            (["check", "--dnd", f["dnd_quote.csv"]], "", "double quote is missing", False),
            (["check", "--dnd", f["dnd_quote2.csv"]], "", "missing double quote", False),
            (["check", "--contacts", f["twice.csv"]], "", "two columns called 'consent'", False),
            (["check", "--contacts", f["short.csv"]], "", "Will be called (1)", True),
            (["check", "--contacts", f["notes.csv"]], "", "the column 'remarks'", True),
            (["check", "--settings", f["typo.json"]], "", "doesn't know: 'persona'", False)],
        "make and launch": [
            (["check"], "", "Will be called (4)", True), make, (["agents"], "", "outcomes: Promise to Pay", True),
            (["create"], "", "already has a campaign (draft)", False),
            (["launch"], "", "Nobody has been called", True),
            (["launch", "--really-call"], "yes\n", "did not match", False),
            (["launch", "--really-call"], "", "did not match", False), launch,
            (["pause"], "", "has not started yet", False), (["create", "--again"], "", "Stop it first", False)],
        "pause, resume, stop": [
            make, launch, "skip-to-start", (["status"], "", "ongoing, calling now", True), (["pause"], "", "campaign is paused", True),
            (["pause"], "", "campaign is paused", True), (["resume"], "", "Nobody has been called", True),
            (["resume", "--really-call"], GO, "now ongoing", True),
            (["stop"], "no\n", "Not stopped", False), (["stop"], "STOP\n", "campaign is stopped", True),
            (["create", "--again"], "", "Draft campaign made", True)],
        "list changed after upload": [make, (["launch", "--really-call", "--dnd", f["dnd_plus.csv"]], GO,
                                             "have changed since the upload", False)],
        "new opt-out while paused": [make, launch, "skip-to-start", (["pause"], "", "is paused", True),
                                     (["resume", "--really-call", "--dnd", f["dnd_plus.csv"]], GO, "Run stop", False)],
        "stop before the start": [make, launch, (["stop", "--yes"], "", "campaign is stopped", True)],
        "launch without a draft": [(["launch", "--really-call"], GO, "Run create first", False)],
        "dnd-fails": [(["create"], "", "do-not-call list is 'failed'", False), (["launch", "--really-call"], GO, "Run create first", False)],
        "dnd-rejects-one": [(["create"], "", "not fully accepted", False), (["launch", "--really-call"], GO, "Run create first", False)],
        "dnd-not-attached": [(["create"], "", "not attached", False), (["launch", "--really-call"], GO, "Run create first", False)],
        "list lost before the launch": [make, (["--break", "dnd-not-attached", "launch", "--really-call"], GO, "not attached", False),
                                        (["--break", "dnd-fails", "launch", "--really-call"], GO, "not fully accepted", False)],
        "busy": [(["create"], "", "Draft campaign made", True)],
        "no-launch-answer": [make, (["launch", "--really-call"], GO, "MAY BE RUNNING", False), (["status"], "", "scheduled", True)],
        "sample data on the real service": [(["direct", "create"], "", "made-up sample contacts", False),
                                            (["direct", "launch", "--really-call"], GO, "A person has to type", False)],
        "no-pause": [make, launch, "skip-to-start", (["pause"], "", "MAY STILL BE CALLING", False)],
        "file checks": [
            (["check", "--dnd", f["dnd_bad.csv"]], "", "line 5: '12345' is not", False),
            (["check", "--dnd", f["dnd_empty.csv"]], "", "has no numbers", False),
            (["check", "--contacts", f["excel.csv"]], "", "Will be called (2)", True),
            (["check", "--settings", f["late.json"]], "", "Stay between 08:00 and 19:00", False),
            (["check", "--settings", f["past.json"]], "", "past or too soon", False),
            (["check", "--settings", f["few.json"]], "", "max_people", False),
            (["create", "--settings", f["outcome.json"]], "", "no call outcome 'Busy'", False)],
    }


def selftest(args: list[str]) -> int:
    work = out_folder(args) / "selftest"
    shutil.rmtree(work, ignore_errors=True)  # only this tester's own folder

    def play(item: tuple) -> list[str]:
        name, steps = item
        results, out = [], work / name.replace(" ", "_")
        broken = ["--break", name] if name in BREAKS else []
        for step in steps:
            words, typed, expect, succeeds = (["skip-to-start"], "", "clock", True) if step == "skip-to-start" else step
            if words == ["uploaded"]:  # what the pretend service really received
                lists = json.loads((out / "standin.json").read_text(encoding="utf-8"))["contact-lists"].values()
                got = "|".join(re.sub(r"[^,]*$", "", line) for text in lists for line in text["text"].splitlines()[1:])
                same = got.replace("+91", "") == expect
                results.append(f"  {'ok  ' if same else 'FAIL'}  {name}: uploaded rows equal the file" + ("" if same else f"\n{got}"))
                continue
            script, words = [*broken, str(HERE / "run_campaign.py")], list(words)
            if words[0] == "--break":
                script, words = [*words[:2], *script], words[2:]
            if step == "skip-to-start":
                script = []
            command = [__file__, *script, *words]
            if words[0] == "direct":  # no pretend service. With an empty key nothing could be sent anyway
                command = [str(HERE / "run_campaign.py"), *words[1:]]
            command += [] if words[0] == "agents" else ["--out", str(out)]
            done = subprocess.run([sys.executable, *command], input=typed, text=True, capture_output=True, encoding="utf-8",
                                  env={**os.environ, "PYTHONIOENCODING": "utf-8", "GNANI_CAMPAIGN_KEY": ""})
            ok = expect in done.stdout + done.stderr and (done.returncode == 0) == succeeds
            results.append(f"  {'ok  ' if ok else 'FAIL'}  {name}: {' '.join(w for w in words if not Path(w).is_absolute())} -> {' '.join(expect.split())}"
                           + ("" if ok else f"\n{done.stdout}{done.stderr}"))
        return results

    with ThreadPoolExecutor(6) as pool:
        lines = [line for result in pool.map(play, scenarios(work).items()) for line in result]
    print("\n".join(lines))
    failed = sum(line.startswith("  FAIL") for line in lines)
    print(f"[dry run] {len(lines) - failed} of {len(lines)} checks passed. No phone rang.")
    return 1 if failed else 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    args, broken = sys.argv[1:], ""
    if args[:1] == ["--break"]:
        broken, args = (args[1] if len(args) > 1 else ""), args[2:]
        if broken not in BREAKS:
            sys.exit(f"Error: --break needs one of: {', '.join(BREAKS)}.")
    if not args:
        sys.exit("Usage: python dry_run.py run_campaign.py check --out out/test")
    if args[0] == "skip-to-start":
        return skip_to_start(args)
    if args[0] == "selftest":
        return selftest(args)
    return run_script(args, broken)


if __name__ == "__main__":
    sys.exit(main())
