"""Pronunciation and shadowing coach for Hindi, Tamil and Kannada learners.

  1. Gnani Timbre v3.0 speaks the practice phrase the way a native speaker would.
  2. You say it back (or use the sample attempt in public/sample.wav).
  3. Gnani Prisma v3.0 transcribes what you said, and it is lined up with the phrase word by
     word: each word is marked said, missed, or heard as something else.
  4. Gnani Evon v3.5 gives short coaching tips for the words that need work.
  5. Timbre makes a slow shadowing clip of just those words, so you can repeat after it.

You get a report page (report.html) with the words coloured and all three audio clips.

What this measures: whether a listener (here, a speech recogniser) understood each word.
It is a good practice signal; it is not a phonetic score from a speech therapist.

    python app.py --dry-run                     # free preview with phrase hi-01 and public/sample.wav
    python app.py                               # real run
    python app.py --phrase ta-02 --mic          # practise a Tamil phrase out loud
    python app.py --list                        # see all phrases
"""
from __future__ import annotations

import argparse
import difflib
import html
import json
from pathlib import Path

import numpy as np

import gnani

HERE = Path(__file__).resolve().parent
SAMPLE_RATE = 16000


def align(target: str, heard: str) -> list[dict]:
    """Word-by-word comparison. status: ok, missed, wrong (with what was heard), extra."""
    t_words, h_words = target.split(), heard.split()
    t_norm, h_norm = [gnani.normalize(w) for w in t_words], [gnani.normalize(w) for w in h_words]
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, t_norm, h_norm, autojunk=False).get_opcodes():
        if op == "equal":
            out += [{"word": t_words[i], "status": "ok"} for i in range(i1, i2)]
        elif op == "delete":
            out += [{"word": t_words[i], "status": "missed"} for i in range(i1, i2)]
        elif op == "insert":
            out += [{"word": h_words[j], "status": "extra"} for j in range(j1, j2)]
        else:                                                      # replace: pair them up
            for k in range(max(i2 - i1, j2 - j1)):
                tw = t_words[i1 + k] if i1 + k < i2 else None
                hw = h_words[j1 + k] if j1 + k < j2 else None
                if tw and hw:
                    close = difflib.SequenceMatcher(None, gnani.normalize(tw), gnani.normalize(hw)).ratio() >= 0.8
                    out.append({"word": tw, "status": "ok" if close else "wrong", "heard": hw})
                elif tw:
                    out.append({"word": tw, "status": "missed"})
                else:
                    out.append({"word": hw, "status": "extra"})
    return out


def mock_tips(messages: list[dict]) -> str:
    return json.dumps({"summary": "(preview) Good attempt. One word was skipped.",
                       "tips": [{"word": "जाने", "tip": "(preview) Say it as 'jaa-ne', with a long 'aa'. It means 'to go'."}],
                       "encouragement": "(preview) Try once more along with the slow clip."})


REPORT = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Pronunciation report</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{{font:18px/1.6 system-ui,"Noto Sans Devanagari","Noto Sans Tamil","Noto Sans Kannada",sans-serif;max-width:44rem;margin:2rem auto;padding:0 1rem}}
.w{{display:inline-block;margin:.15rem;padding:.15rem .45rem;border-radius:8px;font-size:1.5rem}}
.ok{{background:#e3f7e8}}.missed{{background:#ffe3e3;text-decoration:line-through}}.wrong{{background:#fff1cc}}.extra{{background:#eee;color:#777}}
small{{display:block;font-size:.7rem;color:#555}} audio{{width:100%}} h2{{margin-top:1.6rem}}</style></head><body>
<h1>{text}</h1><p><i>{roman}</i></p><p>{meaning}</p>
<h2>Score: {score}% of words understood</h2>
<p>{words}</p>
<p>Green: said clearly. Red: missed. Yellow: heard as something else. Grey: extra word.</p>
<h2>Listen</h2>
<p>Native speaker (Timbre)</p><audio controls src="{ref}"></audio>
<p>Your attempt</p><audio controls src="{attempt}"></audio>
{shadow}
<h2>Tips</h2><p>{summary}</p><ul>{tips}</ul><p>{encouragement}</p>
<p>You said: “{heard}” <i>{heard_roman}</i></p>
</body></html>"""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Pronunciation and shadowing coach with Gnani Timbre v3.0, Prisma v3.0 and Evon v3.5.")
    p.add_argument("attempt", nargs="?", default=str(HERE / "public" / "sample.wav"), help="your recorded attempt (default public/sample.wav)")
    p.add_argument("--phrase", default="hi-01", help="phrase id from data/phrases.json (default hi-01)")
    p.add_argument("--list", action="store_true", help="list the practice phrases and stop")
    p.add_argument("--mic", action="store_true", help="say the phrase into your microphone")
    p.add_argument("--voice", default="Lakshmi", choices=gnani.ALL_VOICES, help="native-speaker voice (default Lakshmi)")
    p.add_argument("--slow", action="store_true", help="play the reference at the slower speed (0.8)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Timbre, Prisma and Evon; spend nothing")
    return p


def main() -> None:
    args = build_parser().parse_args()
    phrases = gnani.load_json(HERE / "data" / "phrases.json")
    if args.list:
        for pid, p in phrases.items():
            print(f"  {pid}  [{p['language']}]  {p['text']}  {gnani.romanise(p['text'])}  ({p['meaning']})")
        return
    if args.phrase not in phrases:
        raise gnani.GnaniError(f"Error: unknown phrase '{args.phrase}'. Run with --list to see them.")
    phrase = phrases[args.phrase]
    lang = phrase["language"]
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_tips)
    play = gnani.player() if args.mic else None
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "coach" / args.phrase
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Phrase: {phrase['text']}  ({phrase['meaning']})")
    print(f"        {gnani.romanise(phrase['text'])}")
    speed = 0.8 if args.slow else 1.0
    # The voice and the words are part of the name, so changing either makes a new clip.
    ref_path = out_dir / f"reference_{args.voice}_{speed}_{gnani.file_hash(phrase['text'])[:6]}.wav"
    if ref_path.is_file() and not args.dry_run:
        reference, _ = gnani.load_audio(ref_path, 24000)
    else:
        reference = client.tts_pcm(phrase["text"], args.voice, lang, speed, 24000)
        gnani.write_wav(ref_path, reference, 24000)
    if play:
        print("Listen...")
        play(reference, 24000)

    if args.mic:
        print("Now say it. Pause when you're done.")
        attempt = gnani.record_until_silence(SAMPLE_RATE, max_s=12)
        mock = None
    else:
        if not Path(args.attempt).is_file():
            raise gnani.GnaniError(f"Error: recording not found: {args.attempt}")
        attempt, _ = gnani.load_audio(args.attempt, SAMPLE_RATE)
        mock = gnani.ref_text_for(args.attempt)
    gnani.write_wav(out_dir / "attempt.wav", attempt, SAMPLE_RATE)
    # No keyterms here on purpose: they would nudge the recogniser towards the right words and hide mistakes.
    heard = client.stt(gnani.wav_bytes(attempt, SAMPLE_RATE), language=lang, fmt="verbatim", mock_text=mock).get("transcript", "")
    print(f"Heard: {heard or '(nothing)'}")
    if heard:
        print(f"       {gnani.romanise(heard)}")

    words = align(phrase["text"], heard)
    target_count = sum(1 for w in words if w["status"] != "extra")
    score = round(100 * sum(1 for w in words if w["status"] == "ok") / max(1, target_count))
    for w in words:
        mark = {"ok": "ok   ", "missed": "MISSED", "wrong": "HEARD ", "extra": "extra "}[w["status"]]
        print(f"  {mark} {w['word']}  {gnani.romanise(w['word'])}"
              + (f"  (heard: {w['heard']}  {gnani.romanise(w['heard'])})" if w.get("heard") else ""))
    print(f"Score: {score}% of words understood")

    work = [w["word"] for w in words if w["status"] in ("missed", "wrong")]
    tips = {"summary": "Every word came through clearly.", "tips": [], "encouragement": "Try the next phrase."}
    shadow_html = ""
    if work:
        tips = llm.chat_json([
            {"role": "system", "content": (
                "You are a friendly spoken-language coach for adult learners. The learner tried to say a phrase; some words "
                "were missed or heard as other words. In simple English, give one short, practical tip per problem word "
                "(syllables, long vs short vowels, which sound to stress), with a romanised spelling. Return JSON: "
                '{"summary": "...", "tips": [{"word": "...", "tip": "..."}], "encouragement": "..."}')},
            {"role": "user", "content": f"Phrase ({lang}): {phrase['text']}\nMeaning: {phrase['meaning']}\n"
                                        f"Learner said: {heard}\nProblem words: {work}"}], max_tokens=400)
        # Shadowing clip: each problem word slowly, then the whole phrase slowly
        clips = []
        for w in work:
            clips += [client.tts_pcm(f"<slow> {w}", args.voice, lang, 0.8, 24000), gnani.silence(0.8, 24000)]
        clips.append(client.tts_pcm(phrase["text"], args.voice, lang, 0.8, 24000))
        gnani.write_wav(out_dir / "shadow.wav", np.concatenate(clips), 24000)
        shadow_html = '<p>Repeat after this slow clip</p><audio controls src="shadow.wav"></audio>'
        if play:
            print("Repeat after the slow clip...")
            play(np.concatenate(clips), 24000)
    for t in tips.get("tips", []):
        print(f"  tip for {t.get('word')}: {t.get('tip')}")

    word_html = "".join(f'<span class="w {w["status"]}">{html.escape(w["word"])}'
                        f'<small>{html.escape(gnani.romanise(w["word"]))}</small>'
                        + (f'<small>heard: {html.escape(w["heard"])} ({html.escape(gnani.romanise(w["heard"]))})</small>' if w.get("heard") else "") + "</span>" for w in words)
    page = REPORT.format(text=html.escape(phrase["text"]), roman=html.escape(gnani.romanise(phrase["text"])),
                         heard_roman=html.escape(gnani.romanise(heard)), meaning=html.escape(phrase["meaning"]), score=score, words=word_html,
                         ref=ref_path.name, attempt="attempt.wav", shadow=shadow_html,
                         summary=html.escape(tips.get("summary", "")), encouragement=html.escape(tips.get("encouragement", "")),
                         tips="".join(f"<li><b>{html.escape(str(t.get('word', '')))}</b>: {html.escape(str(t.get('tip', '')))}</li>"
                                      for t in tips.get("tips", [])), heard=html.escape(heard))
    (out_dir / "report.html").write_text(page, encoding="utf-8")
    (out_dir / "result.json").write_text(json.dumps({"phrase": phrase, "heard": heard, "score": score, "words": words, **tips},
                                                    ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Report: {out_dir / 'report.html'}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
