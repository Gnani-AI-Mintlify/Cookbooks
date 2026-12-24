"""Cross-language dubbing: turn a video or recording in one Indian language into another.

  1. Gnani Prisma v3.0 Batch transcribes the original into timed segments, with speakers.
  2. Gnani Evon v3.5 translates each segment under a length limit worked out from how long
     the segment is, so the dubbed line fits the same time. Lines that come back too long
     are sent back once to be shortened.
  3. Gnani Timbre v3.0 speaks each line (or a consented cloned voice, with --clone-voice),
     at a faster speed if needed, and it is placed at the original segment's time.
  4. The original audio stays underneath at low volume, and you get dubbed audio, subtitles
     in the new language and, for videos (with ffmpeg), a dubbed MP4.

    python dub.py samples/explainer.wav --to en-IN --dry-run
    python dub.py samples/explainer.wav --to en-IN
    python dub.py my-video.mp4 --to ta-IN
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

import gnani

SAMPLE_RATE = 24000
MAX_UPLOAD = int(9.5 * 1024 * 1024)            # Prisma takes files up to 10 MB; stay a little under
CHARS_PER_SECOND = {"en-IN": 15.0}            # rough speaking rate at speed 1.0; others use 13
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}
VOICES = ["Devansh", "Lakshmi", "Prakash", "Chetana"]


def budget(seconds: float, lang: str) -> int:
    return max(10, int(seconds * CHARS_PER_SECOND.get(lang, 13.0) * 1.1))


def mock_translate(messages: list[dict]) -> str:
    data = json.loads(messages[-1]["content"].split("\n", 1)[1])
    return json.dumps({"lines": [{"id": d["id"], "text": f"(preview line {d['id']}) " + " ".join(d["text"].split()[:4])}
                                 for d in data]}, ensure_ascii=False)


def in_target_script(text: str, target: str) -> bool:
    """True if a translated line is written in the target language's script (English: Latin letters)."""
    script = gnani.main_script(text)
    return script is None or script == gnani._LANG_SCRIPT.get(target, script)


def stray_words(text: str, target: str) -> list[str]:
    """Words left in another Indian script, such as Hindi letters in a Telugu line. English words are fine."""
    want = gnani._LANG_SCRIPT.get(target)

    def stray(word: str) -> bool:
        scripts = {gnani._brahmic(ch)[0] for ch in word if ch not in "।॥"}
        return bool(scripts - {None, want})
    return [w for w in text.split() if stray(w)]


def translate(llm: gnani.LLM, segments: list[dict], target: str, glossary: str) -> dict[int, str]:
    """One call for all lines (context helps), then a second pass for lines over budget or not translated."""
    name = LANG_NAMES[target]
    system = (f"You translate video dialogue from any language into natural spoken {name} for dubbing. "
              f"Every line you return must be in {name}, never in the original language. Each line has a character "
              "limit so it fits the same time on screen: stay under it, shortening if needed, but keep the meaning. "
              "Keep names and technical terms. Write numbers the way they are spoken. "
              f"{('Glossary: ' + glossary + '. ') if glossary else ''}"
              'Return JSON: {"lines": [{"id": n, "text": "..."}]}')

    def ask(lines: list[dict], extra: str = "") -> dict[int, str]:
        reply = llm.chat_json([{"role": "system", "content": system + extra},
                               {"role": "user", "content": f"Translate these lines into {name}:\n"
                                                           + json.dumps(lines, ensure_ascii=False)}],
                              max_tokens=4000, temperature=0.2)
        return {int(l["id"]): str(l.get("text", "")).strip() for l in reply.get("lines", []) if "id" in l}

    out = ask([{"id": s["id"], "text": s["text"], "max_chars": s["budget"]} for s in segments])
    redo = [s for s in segments if len(out.get(s["id"], "")) > s["budget"] * 1.15
            or (not llm.dry_run and (not in_target_script(out.get(s["id"], ""), target)
                                     or stray_words(out.get(s["id"], ""), target)))]
    if redo:  # from the original text, so a line Evon left untranslated gets translated this time
        out.update(ask([{"id": s["id"], "text": s["text"], "max_chars": s["budget"]} for s in redo],
                       f" Last time some lines came back too long or not in {name}. Translate each into {name} "
                       "and keep it under its limit."))
    for s in segments if not llm.dry_run else []:  # one line at a time, naming the words that were left behind
        words = stray_words(out.get(s["id"], ""), target)
        if words:
            try:
                fixed = ask([{"id": s["id"], "text": out[s["id"]], "max_chars": s["budget"]}],
                            f" This line is already in {name} except for these words: {', '.join(words)}. Replace each with the "
                            f"{name} word, or spell it in {name} letters. Change nothing else.").get(s["id"], "")
            except gnani.GnaniError:  # the line can be used as it is, so don't lose the whole dub over it
                fixed = ""
            if fixed and in_target_script(fixed, target) and len(stray_words(fixed, target)) < len(words):
                out[s["id"]] = fixed
            words = stray_words(out[s["id"]], target)
        if words:
            print(f"  CHECK line {s['id'] + 1}: Evon left {', '.join(words)} in another script. Correct it before you publish.")
    still = [s["id"] for s in segments if not llm.dry_run and not in_target_script(out.get(s["id"], ""), target)]
    if still:
        raise gnani.GnaniError(f"Error: Evon did not translate line(s) {still} into {name}. Run it again, "
                               "or check LLM_MODEL in .env.")
    return out


def srt_time(s: float) -> str:
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Dub a video or recording into another Indian language with Gnani Prisma, Evon and Timbre.")
    p.add_argument("media", help="video (MP4, needs ffmpeg) or audio file in the original language")
    p.add_argument("--to", required=True, choices=gnani.LANGUAGES, help="language to dub into, e.g. en-IN, ta-IN")
    p.add_argument("--from", dest="source", default="indic-auto", help="original language (default: detect)")
    p.add_argument("--voices", default=",".join(VOICES), help="Timbre voices for speaker 1, 2, ... (comma-separated)")
    p.add_argument("--clone-voice", help="5 to 30 s clean clip of the original speaker, to dub in their own voice")
    p.add_argument("--i-have-consent", action="store_true", help="confirm the speaker agreed to having their voice cloned")
    p.add_argument("--glossary", default="", help='terms to keep or translate a set way, e.g. "Gnani=Gnani, EMI=EMI"')
    p.add_argument("--original-volume", type=float, default=0.12, help="how loud the original stays underneath, 0 to 1 (default 0.12)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre; spend nothing")
    return p


def small_mp3(wav: Path) -> Path:
    """Prisma takes files up to 10 MB: about 5 minutes of 16 kHz WAV, or about 40 minutes of this MP3."""
    if not gnani.have_ffmpeg():
        raise gnani.GnaniError("Error: this recording is over about 5 minutes, too big to send to Prisma as a WAV. Install "
                               "ffmpeg (see the README's Troubleshooting) so dub.py can make it smaller, or cut it into "
                               "parts under 5 minutes.")
    mp3 = wav.with_suffix(".mp3")
    done = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-ac", "1", "-b:a", "32k", str(mp3)],
                          capture_output=True, text=True)
    if done.returncode:
        raise gnani.GnaniError(f"Error: ffmpeg could not make an MP3 of {wav.name}: {done.stderr.strip()[:200]}")
    if mp3.stat().st_size > MAX_UPLOAD:
        raise gnani.GnaniError("Error: this recording is over about 40 minutes, too long for one Prisma upload (10 MB). "
                               "Cut it into parts and dub each part.")
    return mp3


def main() -> None:
    args = build_parser().parse_args()
    media = Path(args.media)
    if not media.is_file():
        raise gnani.GnaniError(f"Error: file not found: {media}")
    if args.clone_voice and not args.i_have_consent:
        raise gnani.GnaniError("Error: cloning a voice needs the speaker's consent. Get it in writing, then add --i-have-consent.")
    voices = [v.strip() for v in args.voices.split(",") if v.strip()]
    if any(v not in gnani.ALL_VOICES for v in voices):
        raise gnani.GnaniError(f"Error: unknown voice in --voices. Choose from: {', '.join(gnani.ALL_VOICES)}.")
    is_video = media.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm")
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "dubbing"
    out_dir.mkdir(parents=True, exist_ok=True)
    original, _ = gnani.load_audio(media, SAMPLE_RATE)              # video audio is read with ffmpeg
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_translate)

    upload = media
    if is_video or media.stat().st_size > MAX_UPLOAD:       # send a small 16 kHz WAV, not the whole video
        upload = out_dir / f"{media.stem}_audio.wav"
        gnani.write_wav(upload, gnani.resample(original, SAMPLE_RATE, 16000), 16000)
        if upload.stat().st_size > MAX_UPLOAD:                     # over about 5 minutes: make an MP3 of it
            upload = small_mp3(upload)
        ref = gnani.ref_text_for(media)
        if ref:
            upload.with_name(upload.stem + ".ref.txt").write_text(ref, encoding="utf-8")
    job = client.batch_submit(files=[upload], config=client.batch_config(language=args.source, diarize=True, num_speakers=2))
    client.batch_wait(job, on_progress=lambda s: print(f"  transcribing: {s.get('status')}"))
    results, failed = client.batch_results(job)
    if not results:
        raise gnani.GnaniError(f"Error: transcription failed ({failed[0].get('error_message') if failed else 'no detail'}).")
    segments = []
    for i, seg in enumerate(sorted(results[0].get("segments", []), key=lambda s: s.get("start_time", 0))):
        start, end = float(seg.get("start_time", 0)), float(seg.get("end_time", 0))
        speaker = gnani.speaker_index(seg)          # Prisma counts speakers from 1; None = silence
        if speaker is not None and end > start:
            segments.append({"id": i, "start": start, "end": end, "speaker": speaker,
                             "text": seg["text"].strip(), "budget": budget(end - start, args.to)})
    print(f"  {len(segments)} segments from {results[0].get('language_code')} to {args.to}")
    lines = translate(llm, segments, args.to, args.glossary)

    embedding = client.clone_embedding(args.clone_voice) if args.clone_voice else None
    track = gnani.silence(len(original) / SAMPLE_RATE, SAMPLE_RATE)
    cursor, srt, fitted, overflow = 0.0, [], 0, 0
    for s in segments:
        text = lines.get(s["id"], "").strip()
        if not text:
            continue
        slot = s["end"] - s["start"]
        if embedding:
            clip = client.tts_cloned(text, embedding, SAMPLE_RATE)
        else:
            voice = voices[s["speaker"] % len(voices)]
            clip = client.tts_pcm(text, voice, args.to, 1.0, SAMPLE_RATE)
            if len(clip) / SAMPLE_RATE > slot * 1.05:
                clip = client.tts_pcm(text, voice, args.to, 1.2, SAMPLE_RATE)
        dur = len(clip) / SAMPLE_RATE
        if dur > slot * 1.05 and gnani.have_ffmpeg():
            clip = gnani.ffmpeg_tempo(clip, SAMPLE_RATE, min(1.25, dur / slot))
            dur = len(clip) / SAMPLE_RATE
        start = max(s["start"], cursor)
        fitted += dur <= slot * 1.05
        overflow += dur > slot * 1.05
        track = gnani.mix_at(track, clip, start, SAMPLE_RATE)
        cursor = start + dur + 0.05
        srt.append(f"{len(srt) + 1}\n{srt_time(start)} --> {srt_time(start + dur)}\n{text}\n")
        print(f"  [{s['start']:5.1f}s] {text}")

    bed = original.astype(np.float32) * args.original_volume
    n = max(len(track), len(bed))
    mix = np.pad(track.astype(np.float32), (0, n - len(track))) + np.pad(bed, (0, n - len(bed)))
    dubbed = np.clip(mix, -32768, 32767).astype(np.int16)
    stem = f"{media.stem}_{args.to}"
    gnani.write_wav(out_dir / f"{stem}.wav", dubbed, SAMPLE_RATE)
    (out_dir / f"{stem}.srt").write_text("\n".join(srt), encoding="utf-8")
    made = [f"{stem}.wav", f"{stem}.srt"]
    if is_video:
        if gnani.have_ffmpeg():
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(media.resolve()), "-i", f"{stem}.wav",
                                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", f"{stem}.mp4"],
                               cwd=out_dir, capture_output=True, text=True)
            made.append(f"{stem}.mp4" if r.returncode == 0 else "video skipped (ffmpeg error)")
        else:
            made.append("video skipped: ffmpeg not installed")
    print(f"Done: {fitted} of {fitted + overflow} lines fit their original time. Files in {out_dir}: {', '.join(made)}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
