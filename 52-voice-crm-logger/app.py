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
    # Two days, or a day this can't work out: "5 or 6 january", "friday in 2 weeks", "next month monday"
    if (re.search(r"\bor\b|(?<!\S)या(?!\S)|\d ?(?:to|-|–|से) ?\d|\bmonth|महीने|\bafter next\b", t)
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


def day_said(text: str | None, today: date) -> str | None:
    """A date worked out here in code. Evon's own arithmetic can be a day out, so a finished date from it is only a hint."""
    if isinstance(text, (dict, list)):  # now and then it wraps the day in an object
        text = " ".join(str(v) for v in (text.values() if isinstance(text, dict) else text) if v)
    text = None if str(text or "").strip().lower() in ("", "null", "none") else str(text).strip()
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
    contacts = list(csv.DictReader(open(contacts_path, encoding="utf-8-sig"))) if contacts_path.is_file() else []
    today = date.fromisoformat(args.today) if args.today else date.today()
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_extract)

    keyterms = [c["name"] for c in contacts if c.get("name")] + [c["company"] for c in contacts if c.get("company")]
    transcript = transcribe(client, memo, keyterms, args.mic)
    if not transcript:
        raise gnani.GnaniError("Error: no speech was heard in the memo.")
    print(f"Heard: {transcript}")

    known = "\n".join(f"- {c['name']} ({c.get('company', '')})" for c in contacts)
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
        item["due"] = day_said(item.get("due"), today)
    meeting = data.get("follow_up_meeting") or None
    if meeting:
        meeting["when"] = day_said(meeting.get("when"), today)
        if not TIME_SAID_RE.search(transcript):  # don't put an invented time in someone's calendar
            meeting["time"] = None

    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "crm"
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"memo_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    record = {"created": datetime.now().isoformat(timespec="seconds"), "transcript": transcript, **data}
    (out_dir / f"{stem}.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")

    # contacts sheet: add anyone new, keep everyone else
    by_name = {c["name"].lower(): c for c in contacts if c.get("name")}
    added = []
    for person in data.get("people", []):
        name = (person.get("name") or "").strip()
        if name and name.lower() not in by_name:
            by_name[name.lower()] = {"name": name, "company": person.get("company", ""), "email": "", "phone_last4": "",
                                     "notes": f"Met at {person.get('where_met') or 'unknown'} on {today.isoformat()}"}
            added.append(name)
    fields = ["name", "company", "email", "phone_last4", "notes"]
    with open(out_dir / "contacts.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(by_name.values())

    # follow-up email draft (.eml opens in Outlook and Apple Mail)
    email = data.get("email") or {}
    if email.get("body"):
        to = by_name.get((email.get("to") or "").lower(), {})
        msg = EmailMessage()
        msg["To"] = to.get("email") or email.get("to", "")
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
