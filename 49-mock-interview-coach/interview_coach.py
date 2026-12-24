"""A mock interview coach that asks questions out loud and gives spoken and written feedback.

Gnani Timbre v3.0 asks each question. You answer out loud. Gnani Prisma v3.0 transcribes
the answer (long answers are split at pauses, with context carried across). Gnani Evon
v3.5 compares it with what a good answer covers and gives a score, what went well, what
to improve and a stronger sample answer. The short feedback is spoken back to you, and
everything is saved as a Markdown report.

    python interview_coach.py samples/support_executive.json --answers samples/answers --dry-run
    python interview_coach.py samples/support_executive.json --mic
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

import gnani

SAMPLE_RATE = 16000
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}


def transcribe(client: gnani.Gnani, audio: np.ndarray, language: str, mock: str | None) -> str:
    """Answers can run past 30 s, so split at pauses and carry context (see cookbook 41)."""
    pieces = gnani.split_on_silence(audio, SAMPLE_RATE, max_s=25)
    text = ""
    for i, (a, b) in enumerate(pieces):
        result = client.stt(gnani.wav_bytes(audio[a:b], SAMPLE_RATE), language=language, previous_text=text or None,
                            mock_text=(mock if i == 0 else "") if mock is not None else None)
        text = f"{text} {result.get('transcript', '')}".strip()
    return text


def mock_feedback(messages: list[dict]) -> str:
    answer = messages[-1]["content"].split("Answer:", 1)[-1].strip()
    words = len(answer.split())
    score = 4 if words > 25 else 2
    return json.dumps({
        "score": score,
        "went_well": "You answered the question directly." if words else "",
        "improve": "Add a specific example and a clear next step." if score < 4 else "Close with a one-line summary.",
        "better_answer": "(preview) A stronger answer would name the steps in order and end with what the customer can expect.",
        "spoken_feedback": f"(preview) That answer scores {score} out of 5. Add one specific example next time.",
    })


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Practise interviews by voice with Gnani Timbre v3.0, Prisma v3.0 and Evon v3.5.")
    p.add_argument("interview", help="interview JSON: role, questions and what good answers cover")
    p.add_argument("--answers", help="folder of recorded answers named <question id>.wav, instead of a microphone")
    p.add_argument("--mic", action="store_true", help="answer out loud through your microphone")
    p.add_argument("--max-answer", type=float, default=120, help="longest answer in seconds with --mic (default 120)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre; spend nothing")
    return p


def main() -> None:
    args = build_parser().parse_args()
    if not args.mic and not args.answers:
        raise gnani.GnaniError("Error: use --mic to answer out loud, or --answers with a folder of recordings.")
    path = Path(args.interview)
    if not path.is_file():
        raise gnani.GnaniError(f"Error: interview file not found: {path}")
    iv = gnani.load_json(path)
    if not args.mic and not any((Path(args.answers) / f"{q['id']}.wav").is_file() for q in iv["questions"]):
        raise gnani.GnaniError(f"Error: no answers found in {args.answers}. It needs a recording for each question, named "
                               f"{', '.join(q['id'] + '.wav' for q in iv['questions'])}.")
    language, voice = iv.get("language", "en-IN"), iv.get("voice", "Harshad")
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_feedback)
    play = gnani.player() if args.mic else None
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "interviews"
    out_dir.mkdir(parents=True, exist_ok=True)

    def say(text: str) -> None:
        print(f"  coach: {text}")
        audio = client.tts_pcm(text, voice, language, 1.0, 24000)
        if play:
            play(audio, 24000)

    print(f"Written feedback is saved after each question, in {out_dir}")
    say(iv.get("intro", "Hello, I'm an AI practice interviewer."))
    report = [f"# Mock interview: {iv.get('role', path.stem)}", "", f"Date: {time.strftime('%Y-%m-%d %H:%M')}", ""]
    asked = len(iv["questions"])
    report_path = out_dir / f"{path.stem}_{time.strftime('%Y%m%d-%H%M%S')}.md"
    total = 0

    def save(result: str) -> None:
        """Save after every question, so a run that stops halfway keeps the feedback you already have."""
        report_path.write_text("\n".join(report[:3] + [f"**{result}**\n"] + report[3:]), encoding="utf-8")

    for n, q in enumerate(iv["questions"], 1):
        say(q["ask"])
        if args.mic:
            print("  (answer now; pause for two seconds when you're done)")
            audio = gnani.record_until_silence(SAMPLE_RATE, max_s=args.max_answer, silence_s=2.0)
            mock = None
        else:
            f = Path(args.answers) / f"{q['id']}.wav"
            if not f.is_file():
                print(f"  (no recording {f.name}, skipped)")
                continue
            audio, _ = gnani.load_audio(f, SAMPLE_RATE)
            mock = gnani.ref_text_for(f)
        answer = transcribe(client, audio, language, mock)
        print(f"  you: {answer}")
        report += [f"## {n}. {q['ask']}", "", f"**Your answer:** {answer or '(nothing heard)'}", ""]
        save(f"Not finished: stopped at question {n} of {asked}")
        fb = llm.chat_json([
            {"role": "system", "content": (
                f"You are an encouraging but honest interview coach for the role: {iv.get('role')}. "
                f"Reply in {LANG_NAMES.get(language, 'English')}. Score the answer from 1 to 5 against what a good answer covers. "
                'Return JSON: {"score": n, "went_well": "...", "improve": "...", '
                '"better_answer": "a strong answer in under 80 words", '
                '"spoken_feedback": "two short spoken sentences with the score and the one most useful tip"}')},
            {"role": "user", "content": f"Question: {q['ask']}\nA good answer covers: {q.get('good_answer', '')}\nAnswer: {answer}"}],
            max_tokens=500)
        try:
            score = max(1, min(5, int(fb.get("score", 1))))
        except (TypeError, ValueError):
            score = 1
        total += score
        report += [f"**Score:** {score}/5", "", f"**What went well:** {fb.get('went_well', '')}", "",
                   f"**To improve:** {fb.get('improve', '')}", "", f"**A stronger answer:** {fb.get('better_answer', '')}", ""]
        save(f"Not finished: stopped after question {n} of {asked}")
        say(gnani.ensure_language(llm, fb.get("spoken_feedback") or f"That answer scores {score} out of 5.", language))
    save(f"Overall: {total}/{5 * asked}")
    say(f"That's the end of the practice. Your overall score is {total} out of {5 * asked}. Your written feedback is saved.")
    print(f"Overall {total}/{5 * asked}. Written feedback: {report_path}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
