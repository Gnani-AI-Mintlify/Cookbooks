"""Post-call QA scorecards for every call, plus a spoken digest for the manager.

  1. Gnani Prisma v3.0 Batch transcribes a folder of calls with speaker labels.
  2. Personal data is masked before anything is sent to the LLM.
  3. Gnani Evon v3.5 scores each call against your rubric (rubric.json), quoting the
     line that shows each point was or wasn't met.
  4. Scores go into scorecards.csv, with critical misses flagged.
  5. Evon writes a one-minute summary for the manager, and Gnani Timbre v3.0 speaks it
     in the manager's language, ready to play on the morning commute.

    python qa_scorecards.py samples/calls --dry-run
    python qa_scorecards.py samples/calls --manager-language ta-IN
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import gnani
import pii

HERE = Path(__file__).resolve().parent
AUDIO_EXT = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac"}
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}


def make_mock(rubric: dict):
    """Dry-run stand-in for Evon: scores by looking for each criterion's example phrases."""
    def mock(messages):
        user = messages[-1]["content"]
        if "Write the digest" in messages[0]["content"]:
            st = json.loads(user)
            weakest = min(st["average_by_criterion_out_of_2"], key=st["average_by_criterion_out_of_2"].get)
            return (f"आज {st['calls']} कॉल की जाँच हुई। औसत स्कोर {st['average_percent']} प्रतिशत रहा। "
                    f"{st['critical_misses']} कॉल में ज़रूरी बात छूट गई। सबसे कमज़ोर हिस्सा: {weakest}।")
        agent_lines = " ".join(l for l in user.splitlines() if "] Agent:" in l or l.startswith("Agent:"))
        scores = {}
        for c in rubric["criteria"]:
            hit = next((p for p in c.get("look_for", []) if p in agent_lines), None)
            quote = next((l for l in user.splitlines() if hit and hit in l), "")
            stamp = quote[1:6] if quote.startswith("[") else ""
            scores[c["id"]] = {"score": 2 if hit else 0, "evidence": quote[8:128] if stamp else quote[:120], "at": stamp,
                               "comment": "done" if hit else "not found in the call"}
        return json.dumps({"scores": scores, "summary": "Preview scoring.", "coaching_tip": "Preview tip."}, ensure_ascii=False)
    return mock


def score_call(llm: gnani.LLM, rubric: dict, transcript: str, pass_mark: int = 70) -> dict:
    criteria = "\n".join(f"- {c['id']} (weight {c['weight']}{', critical' if c.get('critical') else ''}): {c['description']}"
                         for c in rubric["criteria"])
    reply = llm.chat_json([
        {"role": "system", "content": (
            "You are a strict call-centre QA reviewer. Score the AGENT's behaviour in the transcript against each "
            f"criterion on this scale: {rubric.get('scale', '0 to 2')}. For each, quote the exact transcript line "
            "that is your evidence (empty if there is none) and its [mm:ss] timestamp. Personal data is masked as "
            "[PHONE], [ACCOUNT] and so on. "
            'Return JSON: {"scores": {"<criterion id>": {"score": n, "at": "mm:ss", "evidence": "...", "comment": "..."}}, '
            '"summary": "one sentence", "coaching_tip": "one sentence for the agent"}')},
        {"role": "user", "content": f"Criteria:\n{criteria}\n\nTranscript:\n{transcript}"}], max_tokens=900, temperature=0)
    scores = reply.get("scores") or {}
    total = weight = 0
    critical_miss = []
    for c in rubric["criteria"]:
        s = scores.get(c["id"], {})
        try:
            value = max(0, min(2, int(s.get("score", 0))))
        except (TypeError, ValueError):
            value = 0
        s["score"] = value
        s["passed"] = value == 2
        if s.get("evidence"):
            s["evidence_romanised"] = gnani.romanise(s["evidence"])     # for reviewers who don't read the script
        scores[c["id"]] = s
        total += value * c["weight"]
        weight += 2 * c["weight"]
        if c.get("critical") and value == 0:
            critical_miss.append(c["id"])
    percent = round(100 * total / max(1, weight))
    return {"scores": scores, "percent": percent, "critical_miss": critical_miss,
            "result": "PASS" if percent >= pass_mark and not critical_miss else "FAIL",
            "summary": reply.get("summary", ""), "coaching_tip": reply.get("coaching_tip", "")}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Score calls against a QA rubric with Gnani Prisma v3.0 and Evon v3.5, with a spoken digest.")
    p.add_argument("calls", help="a call recording, or a folder of them (each under 10 MB)")
    p.add_argument("--pass-mark", type=int, default=70, help="percent needed to pass, with no critical miss (default 70)")
    p.add_argument("--rubric", default=str(HERE / "samples" / "rubric.json"), help="QA rubric JSON")
    p.add_argument("--names", help="text file of customer names to mask before scoring")
    p.add_argument("--mono", action="store_true", help="recordings are mono (both speakers on one channel)")
    p.add_argument("--manager-language", default="hi-IN", choices=gnani.LANGUAGES, help="language of the spoken digest (default hi-IN)")
    p.add_argument("--voice", default="Avinash", choices=gnani.ALL_VOICES, help="digest voice (default Avinash)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre; spend nothing")
    return p


def main() -> None:
    args = build_parser().parse_args()
    folder = Path(args.calls)
    if not folder.exists():
        raise gnani.GnaniError(f"Error: folder not found: {folder}")
    files = sorted(f for f in folder.iterdir() if f.suffix.lower() in AUDIO_EXT) if folder.is_dir() else [folder]
    if not files:
        raise gnani.GnaniError(f"Error: no recordings in {folder}.")
    rubric_path = Path(args.rubric)
    if not rubric_path.is_file():
        raise gnani.GnaniError(f"Error: rubric not found: {rubric_path}")
    rubric = gnani.load_json(rubric_path)
    if args.names and not Path(args.names).is_file():
        raise gnani.GnaniError(f"Error: names file not found: {args.names}")
    names = [n.strip() for n in Path(args.names).read_text(encoding="utf-8").splitlines() if n.strip()] if args.names else []
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "qa"
    out_dir.mkdir(parents=True, exist_ok=True)
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=make_mock(rubric))

    cfg = client.batch_config(fmt="codemix", diarize=True, num_speakers=2, multi_channel=not args.mono)
    job = client.batch_submit(files=files, config=cfg)
    client.batch_wait(job, on_progress=lambda s: print(f"  transcribing: {s.get('status')}"))
    transcripts, failed = client.batch_results(job)
    for f in failed:
        print(f"  could not transcribe {f.get('original_path')}: {f.get('error_message')}")

    rows, results = [], []
    for t in transcripts:
        call_id = Path(t.get("original_path", "call")).stem
        labels = t.get("speaker_labels") or (["Agent", "Customer"] if not args.mono else ["Speaker 1", "Speaker 2"])
        lines, said = [], []
        for seg in t.get("segments", []):
            sid = gnani.speaker_index(seg)          # Prisma counts speakers from 1; None = silence
            if sid is None:
                continue
            who = labels[sid] if sid < len(labels) and labels[sid] else f"Speaker {sid + 1}"
            ts = int(seg.get("start_time") or 0)
            text = seg.get("text") or ""
            masked = pii.redact(text, names, pii.last_ask(said))[0]     # a bare "4719" is an OTP if the agent just asked for one
            said.append(text)
            lines.append(f"[{ts // 60:02d}:{ts % 60:02d}] {who}: {masked}")
        result = score_call(llm, rubric, "\n".join(lines), args.pass_mark)
        result["call_id"] = call_id
        results.append(result)
        row = {"call_id": call_id, "result": result["result"], "percent": result["percent"],
               "critical_miss": ";".join(result["critical_miss"])}
        row.update({c["id"]: result["scores"][c["id"]]["score"] for c in rubric["criteria"]})
        row["coaching_tip"] = result["coaching_tip"]
        rows.append(row)
        flag = f"  CRITICAL MISS: {', '.join(result['critical_miss'])}" if result["critical_miss"] else ""
        print(f"  {call_id}: {result['result']} {result['percent']}%" + flag)
        for cid, sc in result["scores"].items():
            mark = "pass" if sc.get("passed") else "MISS"
            print(f"      {mark} {cid:<22} {('[' + sc['at'] + '] ') if sc.get('at') else ''}{sc.get('comment', '')}")
        (out_dir / "scorecards").mkdir(exist_ok=True)
        (out_dir / "scorecards" / f"{call_id}.json").write_text(json.dumps({**result, "transcript": lines}, ensure_ascii=False, indent=2), encoding="utf-8")

    if not rows:
        raise gnani.GnaniError("Error: no calls could be scored.")
    fields = ["call_id", "result", "percent", "critical_miss"] + [c["id"] for c in rubric["criteria"]] + ["coaching_tip"]
    with open(out_dir / "scorecards.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    (out_dir / "scorecards.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")

    averages = {c["id"]: round(sum(r[c["id"]] for r in rows) / len(rows), 2) for c in rubric["criteria"]}
    stats = {"calls": len(rows), "average_percent": round(sum(r["percent"] for r in rows) / len(rows)),
             "critical_misses": sum(1 for r in rows if r["critical_miss"]), "average_by_criterion_out_of_2": averages}
    digest = llm.chat([
        {"role": "system", "content": (
            f"Write the digest a call-centre manager will hear as audio, in {LANG_NAMES[args.manager_language]}, "
            "in under 90 words, as plain spoken sentences with no lists or symbols. Say how many calls were checked, "
            "the average score, any critical misses, the weakest area and one thing to coach this week.")},
        {"role": "user", "content": json.dumps(stats, ensure_ascii=False)}], max_tokens=300)
    digest = gnani.ensure_language(llm, digest, args.manager_language)
    audio = client.tts_pcm(digest, args.voice, args.manager_language, 1.0, 24000)
    gnani.write_wav(out_dir / "manager_digest.wav", audio, 24000)
    (out_dir / "manager_digest.txt").write_text(digest + "\n", encoding="utf-8")
    print(f"Average {stats['average_percent']}%, {stats['critical_misses']} call(s) with a critical miss.")
    print(f"Digest: {digest}")
    print(f"Files in {out_dir}: scorecards.csv, scorecards.json, manager_digest.wav")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
