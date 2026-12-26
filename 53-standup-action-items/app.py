"""Code-switched standup to tickets: decisions, blockers and owner-assigned tasks from a Hinglish meeting.

  1. Gnani Prisma v3.0 Batch transcribes the standup with speaker labels and timestamps,
     using your team's jargon (or the team's names) to get technical words right.
  2. Gnani Evon v3.5 sorts what was said into decisions, blockers and tasks with owners,
     each with the timestamp where it was said, plus a per-person update.
  3. You get a Slack digest, Slack Block Kit JSON, Linear and Jira issue payloads, and with
     --post (and the right keys in .env) it sends them for you.

"API latency spike ho rahi hai, Thursday tak fix push kar denge" becomes a task for the
speaker, due Thursday, with a link back to 00:14 in the recording.

    python app.py --dry-run               # free preview with public/sample.wav
    python app.py                         # real run
    python app.py standup.m4a --names "Rahul,Priya,Arjun"
    python app.py --post                  # also post to Slack / Linear / Jira (see .env.example)
"""
from __future__ import annotations

import argparse
import json
import os
import re
from datetime import date, datetime, timedelta
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
WEEKDAYS = [("monday", "सोमवार", "somvar", "somwar"), ("tuesday", "मंगलवार", "mangalvar", "mangalwar"),
            ("wednesday", "बुधवार", "budhvar", "budhwar"), ("thursday", "गुरुवार", "गुरूवार", "guruvar", "guruwar"),
            ("friday", "शुक्रवार", "shukravar", "shukrawar"), ("saturday", "शनिवार", "shanivar", "shaniwar"),
            ("sunday", "रविवार", "ravivar", "raviwar")]
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
MONTH = (r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|"
         r"nov(?:ember)?|dec(?:ember)?)")


def mmss(seconds: float) -> str:
    s = int(seconds or 0)
    return f"{s // 60:02d}:{s % 60:02d}"


def due_date(text: str | None, today: date) -> str | None:
    """The day as it was said ("Thursday तक", "kal", "28 December") -> a date, or None if it isn't clear.

    'thursday' is the coming Thursday. 'next monday' is the Monday of next week. A finished date such as
    2026-12-31 is refused here: nobody says that aloud, so Evon worked it out itself. See checked_due."""
    t = " ".join(re.sub(r"[.,।?!]", " ", str(text or "").lower()).split())
    def said(*words: str) -> bool:
        return any(re.search(rf"(?<!\S){w}(?!\S)", t) for w in words)
    if re.search(r"\d{4}-\d", t) or said("or", "ya", "या", "not", "last", "previous", "ago", "नहीं", "पिछले", "nahi", "pichle"):
        return None
    if m := re.search(rf"\b(?:(\d{{1,2}})(?:st|nd|rd|th)? (?:of )?{MONTH}|{MONTH} (\d{{1,2}})(?:st|nd|rd|th)?)\b", t):
        day, month = int(m[1] or m[4]), MONTHS.index((m[2] or m[3])[:3]) + 1
        for year in (today.year, today.year + 1):  # the next time that date comes round
            try:
                found = date(year, month, day)
            except ValueError:
                continue
            if 0 <= (found - today).days < 183:  # further off than that, it is more likely a slip
                return found.isoformat()
        return None
    days = [i for i, names in enumerate(WEEKDAYS) if any(name in t for name in names)]
    after = said("day after tomorrow", "परसों", "parso", "parson")
    near = [n for n, hit in ((0, said("today", "tonight", "aaj", "आज")), (2, after),
                             (1, not after and said("tomorrow", "kal", "कल"))) if hit]
    if len(days) + len(near) != 1 or re.search(r"\d|\bweeks\b|month|महीन|mahin|after next", t) and days:
        return None  # no day, two days, or something like "Friday in 2 weeks"
    if near:
        return (today + timedelta(days=near[0])).isoformat()
    if said("next", "agle", "agli", "अगले", "अगली"):
        return (today + timedelta(days=7 - today.weekday() + days[0])).isoformat()
    return (today + timedelta(days=(days[0] - today.weekday()) % 7 or 7)).isoformat()


def days_in(line: str, today: date) -> dict[str, str]:
    """Every day named in a line of the transcript: {date: the words}."""
    words, found, i = line.split(), {}, 0
    while i < len(words):
        for n in range(1, 5):  # "Thursday", "next Monday", "day after tomorrow"
            said = " ".join(words[i:i + n])
            if (day := due_date(said, today)) and (i == 0 or due_date(f"{words[i - 1]} {said}", today)):  # not "last Friday"
                found.setdefault(day, said)
                i += n - 1
                break
        i += 1
    return found


def checked_due(due: str | None, ts: str | None, transcript: str, today: date) -> str | None:
    """Evon can send a finished date it worked out itself, days wrong, or a day nobody said. So its day counts only
    if it was really said. If the task's line names one other day, that day is used instead."""
    due = str(due or "").strip()
    due = due if re.fullmatch(r"\d{4}-\d{2}-\d{2}", due) else due_date(due, today)
    if not due:
        return None
    at = (re.search(r"\d+:\d{2}", str(ts or "")) or [""])[0].zfill(7)
    rows = [(line[1:line.index("]")], line.split(": ", 1)[-1]) for line in transcript.splitlines() if line.startswith("[")]
    line = next((text for start, text in reversed(rows) if start.zfill(7) <= at), "")
    here = days_in(line, today)
    if due in here:
        return due
    if here:  # "कल" can also mean yesterday, so it never replaces a date
        sure = [day for day, words in here.items() if not re.search(r"कल|\bkal\b", words.lower())]
        return sure[0] if len(sure) == len(here) == 1 else None
    return due if any(due in days_in(text, today) for _, text in rows) else None


def mock_extract(messages: list[dict]) -> str:
    return json.dumps({
        "decisions": [{"text": "(preview) Bring back the Redis cache instead of a Postgres read replica", "owner": "Arjun", "ts": "00:27"},
                      {"text": "(preview) Release stays next Monday; code freeze on Friday", "owner": "Rahul", "ts": "00:38"}],
        "blockers": [{"text": "(preview) No access to the staging database", "owner": "Priya", "ts": "00:12", "unblocker": "Arjun"}],
        "tasks": [{"title": "(preview) Fix API latency spike (p95 at 800 ms)", "owner": "Priya", "due": "thursday", "priority": "high", "ts": "00:12"},
                  {"title": "(preview) Get Priya access to the staging database", "owner": "Arjun", "due": "today", "priority": "high", "ts": "00:27"},
                  {"title": "(preview) Run load test on payment webhook retries", "owner": "Rahul", "due": "today", "priority": "medium", "ts": "00:00"}],
        "people": [{"name": "Rahul", "done": "Merged webhook retry logic", "today": "Load test", "blocked": ""},
                   {"name": "Priya", "done": "", "today": "Latency fix", "blocked": "Staging DB access"},
                   {"name": "Arjun", "done": "", "today": "Redis decision, access for Priya", "blocked": ""}],
    })


def ask_decisions(llm: gnani.LLM, transcript: str, people: list) -> list[dict]:
    """A second, smaller question, asked only when the first answer listed no decisions. Evon sometimes leaves them out."""
    names = ", ".join(str(p["name"]) for p in people if isinstance(p, dict) and p.get("name"))
    try:
        reply = llm.chat_json([
            {"role": "system", "content": (
                "List the decisions in this engineering standup transcript (Hindi-English code-mixed). A decision is something "
                "the team settled: choosing one option over another, or when a release or freeze happens. Work someone "
                "plans to do is not a decision. Never invent one. Write in clear English, translating the Hindi. "
                f"The people are: {names or 'not known'}. If speakers are labelled 'Speaker N', use the name the person says. "
                "Return JSON: decisions [{text, owner (who decided), ts ([mm:ss] where it was said)}], an empty list if there are none.")},
            {"role": "user", "content": transcript}], max_tokens=600, temperature=0.1)
    except gnani.GnaniError as exc:  # the rest of the notes are ready and paid for: keep them
        print(f"Note: could not check for decisions again. {exc}")
        return []
    found = reply.get("decisions") if isinstance(reply, dict) else None
    return [{"text": str(d["text"]), "owner": str(d.get("owner") or ""),
             "ts": (re.search(r"\d+:\d{2}", str(d.get("ts") or "")) or [""])[0]}
            for d in found if isinstance(d, dict) and d.get("text")] if isinstance(found, list) else []


def slack_blocks(data: dict, title: str, today: date) -> list[dict]:
    def section(text):
        return {"type": "section", "text": {"type": "mrkdwn", "text": text[:2900]}}
    blocks = [{"type": "header", "text": {"type": "plain_text", "text": f"{title} · {today.strftime('%a %d %b')}"}}]
    if data.get("decisions"):
        blocks.append(section("*Decisions*\n" + "\n".join(f"• {d['text']} _({d.get('owner', '')}, {d.get('ts', '')})_" for d in data["decisions"])))
    if data.get("blockers"):
        blocks.append(section("*Blockers*\n" + "\n".join(f"• {b['text']} _({b.get('owner', '')}, {b.get('ts', '')})_" for b in data["blockers"])))
    if data.get("tasks"):
        blocks.append(section("*Tasks*\n" + "\n".join(
            f"• *{t.get('owner') or '?'}*: {t['title']}" + (f" (due {t['due']})" if t.get("due") else f" (due \"{t['due_said']}\", check the date)" if t.get("due_said") else "")
            + (f" _({t['ts']})_" if t.get("ts") else "") for t in data["tasks"])))
    return blocks


def said_at(task: dict) -> str:
    """Where a ticket came from, so anyone can find it in the recording."""
    unclear = f" Due \"{task['due_said']}\": check the date." if task.get("due_said") else ""
    return f"From standup at {task.get('ts') or 'an unknown time'}. Owner: {task.get('owner') or 'not clear'}.{unclear}"


def linear_issues(data: dict) -> list[dict]:
    """What is saved in linear_issues.json, and exactly what --post sends."""
    return [{"title": t["title"], "description": f"{t.get('description') or ''}\n\n{said_at(t)}".strip(),
             "priority": {"high": 2, "medium": 3, "low": 4}.get(t.get("priority"), 0),
             **({"dueDate": t["due"]} if t.get("due") else {})} for t in data.get("tasks", [])]


def post_all(data: dict, blocks: list[dict], title: str) -> list[str]:
    """Send to Slack, Linear and Jira when their keys are set in .env. Returns what was posted."""
    import requests
    done = []
    if os.environ.get("SLACK_WEBHOOK_URL"):
        r = requests.post(os.environ["SLACK_WEBHOOK_URL"], json={"text": title, "blocks": blocks}, timeout=15)
        done.append(f"Slack: {r.status_code}")
    if os.environ.get("LINEAR_API_KEY") and os.environ.get("LINEAR_TEAM_ID"):
        for issue in linear_issues(data):
            q = {"query": "mutation($i: IssueCreateInput!){issueCreate(input:$i){success issue{identifier}}}",
                 "variables": {"i": {"teamId": os.environ["LINEAR_TEAM_ID"], **issue}}}
            r = requests.post("https://api.linear.app/graphql", json=q, headers={"Authorization": os.environ["LINEAR_API_KEY"]}, timeout=15)
            refused = '"errors"' in r.text  # Linear can answer 200 and still refuse the issue
            done.append(f"Linear '{issue['title'][:30]}': " + (f"NOT created: {r.text[:200]}" if refused else str(r.status_code)))
    if all(os.environ.get(k) for k in ("JIRA_BASE_URL", "JIRA_EMAIL", "JIRA_API_TOKEN")):
        for body in jira_issues(data):
            r = requests.post(os.environ["JIRA_BASE_URL"].rstrip("/") + "/rest/api/3/issue", json=body,
                              auth=(os.environ["JIRA_EMAIL"], os.environ["JIRA_API_TOKEN"]), timeout=15)
            done.append(f"Jira '{body['fields']['summary'][:30]}': {r.status_code}")
    return done


def jira_issues(data: dict) -> list[dict]:
    key = os.environ.get("JIRA_PROJECT_KEY", "ENG")
    out = []
    for t in data.get("tasks", []):
        desc = f"{said_at(t)} {t.get('description') or ''}".strip()
        fields = {"project": {"key": key}, "summary": t["title"], "issuetype": {"name": "Task"},
                  "description": {"type": "doc", "version": 1, "content": [{"type": "paragraph", "content": [{"type": "text", "text": desc}]}]}}
        if t.get("due"):
            fields["duedate"] = t["due"]
        out.append({"fields": fields})
    return out


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Standup audio to decisions, blockers and tickets with Gnani Prisma v3.0 and Evon v3.5.")
    p.add_argument("audio", nargs="?", default=str(HERE / "public" / "sample.wav"), help="standup recording (default public/sample.wav)")
    p.add_argument("--names", help="comma-separated names of up to 4 speakers, e.g. \"Rahul,Priya,Arjun\"")
    p.add_argument("--glossary", default=str(HERE / "data" / "glossary.txt"), help="team jargon, one term per line (used when --names is not given)")
    p.add_argument("--speakers", type=int, default=4, help="most people in the meeting (default 4)")
    p.add_argument("--title", default="Engineering standup", help="title for the Slack digest")
    p.add_argument("--today", help="pretend today is this date, YYYY-MM-DD (for testing)")
    p.add_argument("--post", action="store_true", help="post to Slack, Linear and Jira using the keys in .env")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma and Evon; spend nothing")
    return p


def keep_earlier(out: Path, names: list[str]) -> None:
    """Results already in this folder were paid for, and you may have edited them. Move them to a folder of their own."""
    old = [out / n for n in names if (out / n).exists()]
    if not old:
        return
    when, n = datetime.fromtimestamp(max(p.stat().st_mtime for p in old)), 1
    kept = out / f"earlier_{when:%Y%m%d-%H%M%S}"
    while kept.exists():
        n += 1
        kept = out / f"earlier_{when:%Y%m%d-%H%M%S}_{n}"
    kept.mkdir()
    for path in old:
        path.replace(kept / path.name)
    print(f"Note: the earlier {', '.join(p.name for p in old)} moved to {kept}.")


def main() -> None:
    args = build_parser().parse_args()
    audio = Path(args.audio)
    if not audio.is_file():
        raise gnani.GnaniError(f"Error: recording not found: {audio}")
    if not Path(args.glossary).is_file() and args.glossary != build_parser().get_default("glossary"):
        raise gnani.GnaniError(f"Error: glossary file not found: {args.glossary}")
    today = date.fromisoformat(args.today) if args.today else date.today()
    names = [n.strip() for n in (args.names or "").split(",") if n.strip()][:4]
    glossary = [g.strip() for g in Path(args.glossary).read_text(encoding="utf-8").splitlines() if g.strip()] \
        if Path(args.glossary).is_file() and not names else []
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_extract)

    cfg = client.batch_config(language="hi-IN,en-IN", fmt="codemix", diarize=True, num_speakers=args.speakers,
                              keyterms=glossary, speaker_names=names or None)
    job = client.batch_submit(files=[audio], config=cfg)
    client.batch_wait(job, on_progress=lambda s: print(f"  transcribing: {s.get('status')}"))
    results, failed = client.batch_results(job)
    if not results:
        raise gnani.GnaniError(f"Error: the recording could not be transcribed ({failed[0].get('error_message') if failed else 'no detail'}).")
    t = results[0]
    labels = t.get("speaker_labels") or names
    lines = []
    for seg in t.get("segments", []):
        sid = gnani.speaker_index(seg)              # Prisma counts speakers from 1; None = silence
        if sid is None:
            continue
        who = labels[sid] if labels and sid < len(labels) and labels[sid] else f"Speaker {sid + 1}"
        lines.append(f"[{mmss(seg.get('start_time'))}] {who}: {seg.get('text', '').strip()}")
    transcript = "\n".join(lines)
    print(transcript)

    data = llm.chat_json([
        {"role": "system", "content": (
            f"You turn an engineering standup transcript (Hindi-English code-mixed) into structured notes. Today is "
            f"{today.isoformat()} ({today.strftime('%A')}). If speakers are labelled 'Speaker N', work out their names from "
            "what is said (people say their own name or address others). Write everything in clear English. Every item "
            "must have the [mm:ss] timestamp where it was said. Return JSON: decisions [{text, owner, ts}], blockers "
            "[{text, owner, ts, unblocker}], tasks [{title (imperative, under 70 chars), description, owner, due "
            "(weekday, 'today' or YYYY-MM-DD, null if none), priority: high|medium|low, ts}], people [{name, done, today, blocked}].")},
        {"role": "user", "content": transcript}], max_tokens=1500, temperature=0.1)
    if not data.get("decisions") and not args.dry_run:
        data["decisions"] = ask_decisions(llm, transcript, data.get("people") or [])
    for task in data.get("tasks", []):
        said = task.get("due")
        task["due"] = checked_due(said, task.get("ts"), transcript, today)
        if said and not task["due"] and str(said).strip().lower() not in ("null", "none"):
            task["due_said"] = str(said)  # no clear date: show the words and let a person decide

    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "standup"
    out_dir.mkdir(parents=True, exist_ok=True)
    blocks = slack_blocks(data, args.title, today)
    digest = "\n\n".join(b["text"]["text"] if b["type"] == "section" else f"*{b['text']['text']}*" for b in blocks)
    keep_earlier(out_dir, ["transcript.txt", "notes.json", "slack_digest.md", "slack_payload.json", "linear_issues.json", "jira_issues.json"])
    (out_dir / "transcript.txt").write_text(transcript + "\n", encoding="utf-8")
    (out_dir / "notes.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "slack_digest.md").write_text(digest + "\n", encoding="utf-8")
    (out_dir / "slack_payload.json").write_text(json.dumps({"text": args.title, "blocks": blocks}, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "linear_issues.json").write_text(json.dumps(linear_issues(data), ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "jira_issues.json").write_text(json.dumps(jira_issues(data), ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n" + digest)
    if args.post:
        if args.dry_run:
            print("\n(--post is skipped in a dry run)")
        else:
            sent = post_all(data, blocks, args.title)
            print("\nPosted: " + (", ".join(sent) if sent else "nothing. Add SLACK_WEBHOOK_URL, LINEAR_API_KEY or JIRA_* to .env."))
    print(f"\nFiles in {out_dir}: transcript.txt, notes.json, slack_digest.md, slack_payload.json, linear_issues.json, jira_issues.json")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
