"""Voice-driven personal CRM: turn a 30-second voice memo after a meeting into CRM-ready records.

Say what happened after a client meeting, in Hindi, English or a mix:
  "आज HSR Layout में Nimbus Pay के Karthik Raman से मिला। उन्हें Thursday तक
   Prisma latency deck भेजना है, और Meera Iyer से intro करवाना है।"

  1. Gnani Prisma v3.0 transcribes it, with your contacts' names as keyterms so Indian
     names and company names come out spelled right.
  2. Gnani Evon v3.5 pulls out the people, action items with real due dates, intros to make,
     and a follow-up meeting.
  3. You get a CRM record (JSON), an updated contacts sheet (CSV), a follow-up email draft
     (.eml, opens in Outlook or Apple Mail) and a calendar invite (.ics).

    python app.py --dry-run            # free preview with public/sample.wav
    python app.py                      # real run with public/sample.wav
    python app.py my-memo.m4a          # your own memo
    python app.py --mic                # record a memo now
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import json
import os
import re
import uuid
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
SAMPLE_RATE = 16000
WEEKDAYS = [("monday", "सोमवार"), ("tuesday", "मंगलवार"), ("wednesday", "बुधवार"),
            ("thursday", "गुरुवार", "गुरूवार", "वीरवार", "बृहस्पतिवार"), ("friday", "शुक्रवार"), ("saturday", "शनिवार"),
            ("sunday", "रविवार", "इतवार")]
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
MONTH = (r"\b(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|"
         r"nov(?:ember)?|dec(?:ember)?)\b")


def transcribe(client: gnani.Gnani, audio_path: Path | None, keyterms: list[str], mic: bool) -> str:
    """Memos can run past 30 s, so long ones are split at pauses with context carried across."""
    if mic:
        print("Speak your memo, then pause for two seconds.")
        audio = gnani.record_until_silence(SAMPLE_RATE, max_s=90, silence_s=2.0)
        mock = None
    else:
        audio, _ = gnani.load_audio(audio_path, SAMPLE_RATE)
        mock = gnani.ref_text_for(audio_path)
    text = ""
    for i, (a, b) in enumerate(gnani.split_on_silence(audio, SAMPLE_RATE, max_s=25)):
        r = client.stt(gnani.wav_bytes(audio[a:b], SAMPLE_RATE), language="hi-IN,en-IN", fmt="codemix",
                       keyterms=keyterms, previous_text=text or None,
                       mock_text=(mock if i == 0 else "") if mock is not None else None)
        text = f"{text} {r.get('transcript', '')}".strip()
    return text


def resolve_date(text: str | None, today: date) -> str | None:
    """The day as it was said -> a date, or None if it isn't clear.

    'thursday' is the coming Thursday. 'next week tuesday' and 'next tuesday' are in next Monday-to-Sunday's week."""
    t = " ".join(re.sub(r"[.,]", " ", (text or "").lower().replace("\u093c", "")).split())
    if not t:
        return None
    days = sum(any(name in t for name in names) for names in WEEKDAYS)
    near = len(re.findall(r"\btomorrow\b|\btoday\b|(?<!\S)(?:कल|परसों|आज)(?!\S)", t))
    if days > 1 or near + days > 1 and re.search(r"\band\b|&|(?<!\S)और(?!\S)", t):  # "monday and wednesday": one date would drop the other
        return None
    # Two days, or a day this can't work out: "5 or 6 january", "friday in 2 weeks", "next month monday"
    if (re.search(r"\bor\b|(?<!\S)या(?!\S)|\d ?(?:to|-|–|से) ?\d|\bmonth|महीने|\bafter next\b", t)
            or re.search(r"\d(?:st|nd|rd|th)? ?(?:and|&|और) ?\d", t)
            or re.search(r"\bweeks?\b", t) and re.search(r"\d", t) and re.search(r"day\b", t)):
        return None
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)? (?:of )?" + MONTH + r"(?: (\d{4}))?", t)
    day, month, year = m.groups() if m else (None, None, None)
    if not m and (m := re.search(MONTH + r" (\d{1,2})(?:st|nd|rd|th)?\b(?: (\d{4}))?", t)):
        month, day, year = m.groups()
    if m:
        for y in [int(year)] if year else [today.year, today.year + 1]:  # the next time that date comes round
            with contextlib.suppress(ValueError):
                found = date(y, MONTHS.index(month[:3]) + 1, int(day))
                if year or found >= today:
                    return found.isoformat()
                if (today - found).days <= 31:  # "20 december" said on the 24th: just gone, or a slip? Not next year without asking
                    return None
        return None
    if re.search(MONTH + r"|\b(?:not|last|previous|ago)\b|नहीं|पिछले|पिछली", t):  # "first monday of january", "last friday"
        return None
    if re.search(r"\bday after tomorrow\b|(?<!\S)परसों(?!\S)", t):
        return (today + timedelta(days=2)).isoformat()
    if re.search(r"\btomorrow\b|(?<!\S)कल(?!\S)", t):
        return (today + timedelta(days=1)).isoformat()
    if re.search(r"\btoday\b|\btonight\b|(?<!\S)आज(?!\S)", t):
        return today.isoformat()
    if m := re.search(r"in (\d{1,3}) (day|week)s?", t):
        return (today + timedelta(days=int(m[1]) * (7 if m[2] == "week" else 1))).isoformat()
    for i, names in enumerate(WEEKDAYS):
        if any(name in t for name in names):
            if re.search(r"\bnext\b|अगले|अगली", t):
                return (today + timedelta(days=7 - today.weekday() + i)).isoformat()
            return (today + timedelta(days=(i - today.weekday()) % 7 or 7)).isoformat()
    return None


def days_together(text: str, transcript: str) -> str | None:
    """'monday' -> 'monday and wednesday' when the memo named both days together. Evon can pass on only the first."""
    days = {name.replace("\u093c", ""): i for i, names in enumerate(WEEKDAYS) for name in names}
    memo, one = " ".join(transcript.lower().replace("\u093c", "").split()), text.lower().replace("\u093c", "")
    names = "|".join(sorted(map(re.escape, days), key=len, reverse=True))
    for m in re.finditer(rf"({names}),? (?:and|or|और|या|&) ({names})", memo):
        pair = {days[m[1]], days[m[2]]}
        if len(pair) == 2 and any(name in one and i in pair for name, i in days.items()):
            return m[0]
    return None


def day_said(text: str | None, today: date, transcript: str = "") -> str | None:
    """A date worked out here in code. Evon's own arithmetic can be a day out, so a finished date from it is only a hint."""
    if isinstance(text, (dict, list)):  # now and then it wraps the day in an object
        text = " ".join(str(v) for v in (text.values() if isinstance(text, dict) else text) if v)
    text = None if str(text or "").strip().lower() in ("", "null", "none") else str(text).strip()
    text = text and days_together(text, transcript) or text
    found = resolve_date(text, today)
    if found or not text:
        return found
    return f"{text} (check this date)"


# A clock time in the memo: "5 बजे", "five pm", "at 5", "half past four". Without one, a time from Evon is made up.
HOUR = r"(?:\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
TIME_SAID_RE = re.compile(r"बजे|बजकर|साढ़े|साढ़े|सवा|पौने|baje|\b\d{1,2}[:.]\d{2}\b|o['’]?clock|\bnoon\b|\b(?:half|quarter) (?:past|to)\b|"
                          r"\b" + HOUR + r"(?: thirty| fifteen)? ?(?:[ap]\.? ?m\b|in the (?:morning|afternoon|evening))|"
                          r"\b(?:at|around|after|before|by) (?:about )?" + HOUR + r"\b(?! ?(?:days?|weeks?|months?|"
                          r"minutes?|hours?|people|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec))|"
                          r"மணி|గంట|ಗಂಟೆ|മണി|টায়|টার|বাজে|वाजता|વાગ્યે|ਵਜੇ", re.I)


FIELDS = ["name", "company", "email", "phone_last4", "notes"]
HEADERS = {  # what a CRM or phone export may call a column -> our name for it
    "name": "name", "full name": "name", "contact name": "name", "customer name": "name", "client name": "name", "नाम": "name",
    "company": "company", "company name": "company", "organization": "company", "organisation": "company",
    "organization name": "company", "organisation name": "company", "account name": "company",
    "email": "email", "e mail": "email", "email address": "email", "e mail address": "email", "email id": "email",
    "e mail 1 value": "email", "phone last4": "phone_last4", "notes": "notes",
}


def read_contacts(path: Path) -> list[dict]:
    """A contacts CSV, whatever its columns are called. Columns this script doesn't use are kept as they are."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            header, *rows = list(csv.reader(f)) or [[]]
    except UnicodeDecodeError:
        raise gnani.GnaniError(f"Error: {path.name} is not saved as UTF-8. In Excel, use Save As > CSV UTF-8.") from None
    columns = []
    for title in header:
        ours = HEADERS.get(" ".join(re.sub(r"[\s_-]+", " ", title.lower()).split()))
        columns.append(ours if ours and ours not in columns else title.strip())
    contacts = [dict(zip(columns, (v.strip() for v in row))) for row in rows if any(v.strip() for v in row)]
    if "name" not in columns:  # phone and Outlook exports split it
        parts = [c for want in ("first name", "middle name", "last name") for c in columns if c.lower().replace("_", " ") == want]
        if contacts and not parts:
            raise gnani.GnaniError(f"Error: {path.name} has no 'name' column. It has: {', '.join(columns)}. Nothing was sent.")
        for c in contacts:
            c["name"] = " ".join(c[p] for p in parts if c.get(p))
    return contacts


def same(a: str | None, b: str | None) -> bool:
    """The same words, ignoring capitals and extra spaces."""
    return (a or "").casefold().split() == (b or "").casefold().split()


def pair_up(rows: list[dict], others: list[dict], sure: bool = False) -> dict[int, int]:
    """Which row is the same person in both lists. Two people can share a name, so name and company are tried first.
    sure: two different companies always mean two people. Otherwise, the company may have been corrected."""
    pairs = {}
    for with_company in (True, False):
        for i, row in enumerate(rows):
            if i not in pairs and row.get("name"):
                match = next((j for j, other in enumerate(others) if j not in pairs.values() and same(row["name"], other.get("name"))
                              and (same(row.get("company"), other.get("company")) or not with_company
                                   and not (sure and row.get("company") and other.get("company")))), None)
                if match is not None:
                    pairs[i] = match
    return pairs


def change_file(run: dict, name: str, contacts: list[dict], sheet: list[dict]) -> list[dict]:
    """Another contacts file than last time is not people being deleted. Rows of people who are only in the other file
    are set aside in `run`, with your edits, and come back when that file is used again. Returns the sheet to use."""
    if run["file"] != name:
        here, in_sheet = pair_up(run["contacts"], contacts, sure=True), pair_up(run["contacts"], sheet)
        away = [i for i in range(len(run["contacts"])) if i not in here]
        if away:
            earlier = run["set_aside"].get(run["file"], {"contacts": [], "sheet": []})  # there if a run was stopped halfway
            rows, people = [sheet[in_sheet[i]] for i in away if i in in_sheet], [run["contacts"][i] for i in away]
            run["set_aside"][run["file"]] = {"contacts": people + [c for c in earlier["contacts"] if c not in people],
                                             "sheet": rows + [r for r in earlier["sheet"] if r not in rows]}
            sheet = [row for j, row in enumerate(sheet) if j not in {in_sheet.get(i) for i in away}]
            run["contacts"] = [c for i, c in enumerate(run["contacts"]) if i in here]
            if rows:
                print(f"Note: this is another contacts file than last time. {', '.join(r['name'] for r in rows)} will be back "
                      f"in the contacts sheet, with your edits, when you use {Path(run['file']).name} again.")
    back = run["set_aside"].pop(name, None)
    if back:
        twice = pair_up(back["sheet"], sheet, sure=True)  # a memo may have added one of them again meanwhile
        for i, row in enumerate(back["sheet"]):
            newer = sheet[twice[i]] if i in twice else {}
            back["sheet"][i] = {**newer, **{k: v for k, v in row.items() if v or not newer.get(k)}}
        sheet = [row for j, row in enumerate(sheet) if j not in twice.values()] + back["sheet"]
        run["contacts"] = run["contacts"] + [c for c in back["contacts"] if c not in run["contacts"]]
    return sheet


def merge_contacts(contacts: list[dict], sheet: list[dict], last: list[dict] | None) -> list[dict]:
    """Your contacts file, plus what is only in the sheet from earlier runs: people added by memos, and your own edits.

    `last` is the contacts file as it was on the last run. It shows which of the two files a change was made in."""
    in_sheet, in_last = pair_up(contacts, sheet), pair_up(contacts, last or [])
    merged = []
    for i, mine in enumerate(contacts):
        if i not in in_sheet:
            if i not in in_last:  # new in your contacts file (if not new, you deleted it from the sheet)
                merged.append(dict(mine))
            continue
        old, was, row = sheet[in_sheet[i]], (last or [])[in_last[i]] if i in in_last else None, dict(mine)
        for field in dict.fromkeys([*mine, *old]):
            yours, theirs = mine.get(field) or "", old.get(field) or ""
            before = (was or {}).get(field) or ""
            if yours == theirs or (was and theirs == before):
                continue  # the same, or only the contacts file changed
            if (was and yours == before) or not yours:
                row[field] = theirs  # only the sheet changed
            elif theirs:
                row[field] = theirs if was or last is None else yours
                print(f"Note: {mine['name']} has two values for {field}: '{yours}' in your contacts file and '{theirs}' "
                      f"in the contacts sheet. Using '{row[field]}'.")
        merged.append(row)
    left = [row for j, row in enumerate(sheet) if j not in in_sheet.values() and row.get("name")]
    old_people = [row for j, row in enumerate(last or []) if j not in in_last.values()]
    gone = pair_up(left, old_people)
    if gone:
        print(f"Note: left out of the contacts sheet, because they are no longer in your contacts file: "
              f"{', '.join(left[i]['name'] for i in sorted(gone))}.")
    return merged + [row for i, row in enumerate(left) if i not in gone]


def mock_extract(messages: list[dict]) -> str:
    """Dry-run stand-in for Evon, matching the sample memo."""
    return json.dumps({
        "summary": "(preview) Met Karthik Raman of Nimbus Pay at HSR Layout.",
        "people": [{"name": "Karthik Raman", "company": "Nimbus Pay", "where_met": "HSR Layout"},
                   {"name": "Meera Iyer", "company": "", "where_met": ""}],
        "action_items": [{"task": "Send the Prisma latency deck to Karthik Raman", "owner": "me", "due": "thursday"},
                         {"task": "Introduce Karthik Raman to Meera Iyer", "owner": "me", "due": None}],
        "intros": [{"introduce": "Karthik Raman", "to": "Meera Iyer", "why": "(preview)"}],
        "follow_up_meeting": {"with": "Karthik Raman", "when": "next week tuesday", "time": None, "minutes": 30,
                              "title": "Follow-up call with Karthik Raman"},
        "email": {"to": "Karthik Raman", "subject": "(preview) Great meeting today",
                  "body": "(preview) Hi Karthik,\n\nThanks for meeting today. I'll send the Prisma latency deck by Thursday and introduce you to Meera.\n\nBest regards"},
    })


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Voice memo to CRM record, email draft and calendar invite with Gnani Prisma v3.0 and Evon v3.5.")
    p.add_argument("memo", nargs="?", default=str(HERE / "public" / "sample.wav"), help="voice memo (default public/sample.wav)")
    p.add_argument("--mic", action="store_true", help="record a memo with your microphone instead")
    p.add_argument("--contacts", default=str(HERE / "data" / "contacts.csv"), help="your contacts CSV (name, company, email, ...)")
    p.add_argument("--me", default="Me", help="your name, to sign the email draft (default Me)")
    p.add_argument("--today", help="pretend today is this date, YYYY-MM-DD (for testing)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma and Evon; spend nothing")
    return p


def main() -> None:
    args = build_parser().parse_args()
    memo = None if args.mic else Path(args.memo)
    if memo is not None and not memo.is_file():
        raise gnani.GnaniError(f"Error: memo not found: {memo}")
    contacts_path = Path(args.contacts)
    if not contacts_path.is_file() and args.contacts != build_parser().get_default("contacts"):
        raise gnani.GnaniError(f"Error: contacts file not found: {contacts_path}")
    contacts = read_contacts(contacts_path) if contacts_path.is_file() else []
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "crm"
    sheet, last_path = out_dir / "contacts.csv", out_dir / "contacts_last_run.json"
    using_sheet = sheet.is_file() and (not contacts_path.is_file() or sheet.samefile(contacts_path))
    if using_sheet and not contacts_path.is_file():  # a missing file is not everyone being deleted
        contacts = read_contacts(sheet)
    own_file = None if using_sheet else [dict(c) for c in contacts]
    file_name = os.path.normcase(contacts_path.resolve())
    last_run = json.loads(last_path.read_text(encoding="utf-8")) if last_path.is_file() else {}

    def save_last_run(run: dict) -> None:
        new = last_path.with_name(last_path.name + ".new")
        new.write_text(json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8")
        new.replace(last_path)
    if sheet.is_file():
        try:
            open(sheet, "a").close()
        except PermissionError:
            raise gnani.GnaniError(f"Error: {sheet} is open in another program. Close it and run again.") from None
        if own_file is not None:
            rows = read_contacts(sheet)
            if last_run:
                rows = change_file(last_run, file_name, own_file, rows)
            contacts = merge_contacts(own_file, rows, last_run.get("contacts"))
    today = date.fromisoformat(args.today) if args.today else date.today()
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_extract)

    keyterms = [c["name"] for c in contacts if c.get("name")] + [c["company"] for c in contacts if c.get("company")]
    transcript = transcribe(client, memo, keyterms, args.mic)
    if not transcript:
        raise gnani.GnaniError("Error: no speech was heard in the memo.")
    print(f"Heard: {transcript}")

    known = "\n".join(f"- {c['name']} ({c.get('company', '')})" for c in contacts if c.get("name"))
    data = llm.chat_json([
        {"role": "system", "content": (
            f"You turn a salesperson's voice memo into CRM data. Today is {today.isoformat()} ({today.strftime('%A')}), India. "
            "Keep Indian names and company names exactly as spoken; match them to the known contacts when they are clearly "
            "the same person. For every day, copy what was said in simple English words, such as 'thursday', 'tomorrow', "
            "'next week tuesday', '15 january' or 'in 3 days'. Never work out the date yourself; use null if no day was said. "
            "Return JSON with keys: "
            "summary (one sentence, English), people [{name, company, where_met}], action_items [{task, owner: me|other, due}], "
            "intros [{introduce, to, why}], follow_up_meeting {with, when (one string, the day in the same simple words), "
            "time (HH:MM, 24h, null if not said), "
            "minutes, title} or null, email {to, subject, body} (a short, warm follow-up email in English).")},
        {"role": "user", "content": f"Known contacts:\n{known or '(none)'}\n\nMemo:\n{transcript}"}], max_tokens=900, temperature=0.1)

    for item in data.get("action_items", []):
        item["due"] = day_said(item.get("due"), today, transcript)
    meeting = data.get("follow_up_meeting") or None
    if meeting:
        meeting["when"] = day_said(meeting.get("when"), today, transcript)
        if not TIME_SAID_RE.search(transcript):  # don't put an invented time in someone's calendar
            meeting["time"] = None

    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"memo_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    record = {"created": datetime.now().isoformat(timespec="seconds"), "transcript": transcript, **data}
    (out_dir / f"{stem}.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")

    # contacts sheet: add anyone new, keep everyone else, including people added by earlier memos
    added = []
    for person in data.get("people", []):
        name = (person.get("name") or "").strip()
        if name and not any(same(c.get("name"), name) for c in contacts):
            contacts.append({"name": name, "company": person.get("company") or "", "email": "", "phone_last4": "",
                             "notes": f"Met at {person.get('where_met') or 'unknown'} on {today.isoformat()}"})
            added.append(name)
    fields = FIELDS + [k for k in dict.fromkeys(k for c in contacts for k in c) if k not in FIELDS]
    if own_file is not None and last_run.get("set_aside"):  # before the sheet changes, so stopping here loses nobody
        old = json.loads(last_path.read_text(encoding="utf-8"))
        save_last_run({**old, "set_aside": {**old["set_aside"], **last_run["set_aside"]}})
    new_sheet = sheet.with_name("contacts.csv.new")  # written first, then swapped in: stopping halfway loses nobody
    with open(new_sheet, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, restval="")
        w.writeheader()
        w.writerows(contacts)
    new_sheet.replace(sheet)
    if own_file is not None:  # your contacts file as it is now, so the next run can tell which file you changed
        save_last_run({"file": file_name, "contacts": own_file, "set_aside": last_run.get("set_aside", {})})

    # follow-up email draft (.eml opens in Outlook and Apple Mail)
    email = data.get("email") or {}
    if email.get("body"):
        matches = [c for c in contacts if same(c.get("name"), email.get("to"))]
        msg = EmailMessage()  # two people with this name: leave the address for you to fill in
        msg["To"] = (matches[0].get("email") if len(matches) == 1 else "") or email.get("to") or ""
        msg["Subject"] = email.get("subject", "Following up")
        msg["X-Unsent"] = "1"                                   # opens as a draft you can edit and send
        msg.set_content(email["body"].replace("Best regards", f"Best regards,\n{args.me}"))
        (out_dir / f"{stem}_followup.eml").write_bytes(bytes(msg))

    # calendar invite (.ics)
    if meeting and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(meeting.get("when"))):
        ist = timezone(timedelta(hours=5, minutes=30))
        start = datetime.fromisoformat(f"{meeting['when']}T{meeting.get('time') or '11:00'}:00").replace(tzinfo=ist)
        start = start.astimezone(timezone.utc)                  # UTC, so every calendar app reads it the same way
        end = start + timedelta(minutes=int(meeting.get("minutes") or 30))
        fmt = "%Y%m%dT%H%M%S"
        ics = "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Gnani cookbooks//voice CRM//EN", "BEGIN:VEVENT",
                           f"UID:{uuid.uuid4()}@gnani-cookbooks", f"DTSTAMP:{datetime.now(timezone.utc).strftime(fmt)}Z",
                           f"DTSTART:{start.strftime(fmt)}Z", f"DTEND:{end.strftime(fmt)}Z",
                           f"SUMMARY:{meeting.get('title') or 'Follow-up call'}",
                           f"DESCRIPTION:{(data.get('summary') or '').replace(chr(10), ' ')}", "END:VEVENT", "END:VCALENDAR", ""])
        (out_dir / f"{stem}_invite.ics").write_text(ics, encoding="utf-8")

    print(f"Summary: {data.get('summary', '')}")
    for item in data.get("action_items", []):
        print(f"  [ ] {item.get('task')}  (due {item.get('due') or 'no date'})")
    for intro in data.get("intros", []):
        print(f"  intro: {intro.get('introduce')} -> {intro.get('to')}")
    if meeting:
        print(f"  meeting: {meeting.get('title')} on {meeting.get('when')} at "
              f"{meeting.get('time') or '11:00 (no time was said, so check this)'}")
    if added:
        print(f"  new contacts: {', '.join(added)}")
    made = sorted(p.name for p in out_dir.glob(f"{stem}*"))
    print(f"Files in {out_dir}: {', '.join(made)}, contacts.csv")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
