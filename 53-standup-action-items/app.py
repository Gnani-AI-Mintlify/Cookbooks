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
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def mmss(seconds: float) -> str:
    s = int(seconds or 0)
    return f"{s // 60:02d}:{s % 60:02d}"


def due_date(text: str | None, today: date) -> str | None:
    if not text:
        return None
    t = str(text).lower()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", t):
        return t
    if "today" in t or "aaj" in t or "आज" in t:
        return today.isoformat()
    if "tomorrow" in t:
        return (today + timedelta(days=1)).isoformat()
    for i, d in enumerate(WEEKDAYS):
        if d in t:
            return (today + timedelta(days=(i - today.weekday()) % 7 or 7)).isoformat()
    return None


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
            f"• *{t.get('owner') or '?'}*: {t['title']}" + (f" (due {t['due']})" if t.get("due") else "")
            + (f" _({t['ts']})_" if t.get("ts") else "") for t in data["tasks"])))
    return blocks


def said_at(task: dict) -> str:
    """Where a ticket came from, so anyone can find it in the recording."""
    return f"From standup at {task.get('ts') or 'an unknown time'}. Owner: {task.get('owner') or 'not clear'}."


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
    for task in data.get("tasks", []):
        task["due"] = due_date(task.get("due"), today)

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
