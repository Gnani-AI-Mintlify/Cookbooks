"""Remake the sample recordings of cookbooks 46 to 57 with natural Gnani Timbre voices.

The first samples were made with a free robot voice (espeak-ng), which Prisma could not
understand, so real runs looked broken. This script speaks each sample's script with Timbre
and keeps the same layout:

  * Calls (48, 51): stereo, 8 kHz phone quality, agent on the left channel, customer on the right.
    Agent and customer get voices of clearly different pitch, so they are told apart.
  * 46's caller: mono, 16 kHz, each sentence starting at the same second as before, so the
    agent still has room to answer between them.
  * Everything else: mono, 16 kHz, half a second of quiet before and after. The stand-up (53)
    has three people, each with their own voice. 47's WhatsApp note is OGG Opus, as WhatsApp
    sends it (needs ffmpeg).

Each .ref.txt (what Prisma should write down) stays as it is. Where it has digits or English
words, the recording says them the way a person would ("ऑर्डर चार आठ दो एक").

Maintainers only. All of it costs about 4,000 characters of Timbre. From the repo root:

    python tools/make_timbre_samples.py            # everything
    python tools/make_timbre_samples.py 52 53      # only those cookbooks
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "046-realtime-voice-agent"))
import gnani  # noqa: E402  (the shared client; every copy in 46-57 is the same)

TTS_RATE = 24000
CALLS = ROOT / "048-post-call-qa-scorecards" / "samples" / "calls"
CALL_VOICES = {                          # (agent, customer); the scripts' Hindi verbs fix each speaker's gender
    "call_001": ("Shivani", "Avinash"),  # Priya (f) calls Ramesh (m)
    "call_002": ("Shivani", "Kalpana"),  # agent (f) and Anita (f): two clearly different female voices
    "sales_call": ("Harshad", "Riyaa"),  # Vikas (m) and a customer whose lines don't fix a gender
}
CALLER = ROOT / "046-realtime-voice-agent" / "samples" / "caller.wav"
CALLER_VOICE = "Avinash"


def speak(client: gnani.Gnani, text: str, voice: str, rate: int, language: str = "hi-IN") -> np.ndarray:
    clip = client.tts_pcm(text, voice, language, 1.0, TTS_RATE)
    return gnani.resample(np.asarray(clip, dtype=np.int16), TTS_RATE, rate)


def make_call(client: gnani.Gnani, name: str, gap: float = 0.6, rate: int = 8000, folder: Path = CALLS) -> None:
    wav = folder / f"{name}.wav"
    lines = gnani.parse_speaker_lines(gnani.ref_text_for(wav))
    agent_voice, customer_voice = CALL_VOICES[name]
    left = right = np.zeros(0, dtype=np.int16)
    t = 0.5
    for who, text in lines:
        clip = speak(client, text, agent_voice if who == "Agent" else customer_voice, rate)
        if who == "Agent":
            left = gnani.mix_at(left, clip, t, rate)
        else:
            right = gnani.mix_at(right, clip, t, rate)
        t += len(clip) / rate + gap
    n = int((t + 0.5) * rate)
    stereo = np.stack([np.pad(left, (0, n - len(left)))[:n], np.pad(right, (0, n - len(right)))[:n]], axis=1)
    gnani.write_wav(wav, stereo, rate)
    print(f"  {wav.relative_to(ROOT)}  {n / rate:.1f} s, agent {agent_voice}, customer {customer_voice}")


def make_caller(client: gnani.Gnani, rate: int = 16000) -> None:
    old, _ = gnani.load_audio(CALLER, rate)
    starts = [a for a, _ in gnani.speech_regions(old, rate)]
    lines = [t for _, t in gnani.parse_speaker_lines(gnani.ref_text_for(CALLER))]
    if len(starts) != len(lines):           # fall back to even spacing if the old file can't be read
        starts = [1.0 + 8.0 * i for i in range(len(lines))]
    out = np.zeros(len(old), dtype=np.int16)
    for at, text in zip(starts, lines):
        out = gnani.mix_at(out, speak(client, text, CALLER_VOICE, rate), at, rate)
    gnani.write_wav(CALLER, out, rate)
    print(f"  {CALLER.relative_to(ROOT)}  {len(out) / rate:.1f} s, voice {CALLER_VOICE}, sentences at {[round(s, 1) for s in starts]} s")


F, M = "Shivani", "Avinash"
# path: [(voice, what is said)], language. One line: one speaker. Several: a conversation, 0.6 s apart.
MONO: dict[str, tuple[list[tuple[str, str]], str]] = {
    "047-docs-support-agent/samples/questions/q1.wav": ([(M, "मेरा रिफंड कब तक आएगा? मैंने UPI से पेमेंट किया था।")], "hi-IN"),
    "047-docs-support-agent/samples/questions/q2.wav": ([("Kalpana", "UPI से एक दिन में कितने पैसे भेज सकते हैं?")], "hi-IN"),
    "047-docs-support-agent/samples/questions/q3.wav": ([("Harshad", "क्या आप लोन भी देते हैं?")], "hi-IN"),
    "047-docs-support-agent/samples/whatsapp/voice_note.ogg": (
        [("Lakshmi", "என் ரீஃபண்ட் எப்போது வரும்? நான் யூபிஐ மூலம் பணம் செலுத்தினேன்.")], "ta-IN"),
    "049-mock-interview-coach/samples/answers/q1.wav": ([("Riyaa", None)], "en-IN"),   # None: say the .ref.txt
    "049-mock-interview-coach/samples/answers/q2.wav": ([("Riyaa", None)], "en-IN"),
    "049-mock-interview-coach/samples/answers/q3.wav": ([("Riyaa", None)], "en-IN"),
    "050-cross-language-dubbing/samples/explainer.wav": ([(F, None)], "hi-IN"),    # a teacher, line by line
    "052-voice-crm-logger/public/sample.wav": ([(M, "आज HSR लेआउट में निंबस पे के कार्तिक रमन से मिला। उन्हें गुरुवार तक "
                                                 "प्रिज़्मा लेटेंसी डेक भेजना है, और मीरा अय्यर से इंट्रो करवाना है। अगले हफ्ते "
                                                 "मंगलवार को फॉलो अप कॉल रखनी है।")], "hi-IN"),
    "053-standup-action-items/public/sample.wav": ([
        (M, "ठीक है, स्टैंडअप शुरू करते हैं। मैं राहुल। कल मैंने पेमेंट वेबहुक का रिट्राई लॉजिक मर्ज किया। आज लोड टेस्ट चलाऊँगा।"),
        (F, "प्रिया हियर। एपीआई लेटेंसी स्पाइक हो रही है, पी नाइंटी फाइव अब आठ सौ मिलीसेकंड तक जा रहा है। गुरुवार तक फिक्स पुश "
            "कर देंगे। ब्लॉकर यह है कि स्टेजिंग डेटाबेस का एक्सेस नहीं है।"),
        ("Harshad", "अर्जुन। मैंने तय किया है कि हम रेडिस कैश वापस लाएँगे, पोस्टग्रेस रीड रेप्लिका नहीं। प्रिया का एक्सेस मैं आज "
                    "शाम तक दिलवा दूँगा।"),
        (M, "ठीक है। और रिलीज़ अगले सोमवार ही रहेगी, फ्रीज़ शुक्रवार को।")], "hi-IN"),
    "054-voice-sql-runner/public/sample.wav": ([(M, "पिछले महीने बेंगलुरु में किस एसकेयू का स्टॉक सबसे कम था?")], "hi-IN"),
    "055-pronunciation-coach/public/sample.wav": ([(F, "मुझे स्टेशन का रास्ता बताइए")], "hi-IN"),  # skips "जाने" on purpose
    "056-delivery-pod-logger/public/sample.wav": ([(M, "ऑर्डर चार आठ दो एक कोरमंगला गेट पे डिलीवर हो गया, कस्टमर ने कैश आठ सौ "
                                                    "पचास दिया।")], "hi-IN"),
    "056-delivery-pod-logger/public/update_2.wav": ([(M, "ऑर्डर चार आठ तीन शून्य, इंदिरानगर। कस्टमर घर पे नहीं है, फ़ोन भी नहीं "
                                                      "उठा रहे। कल ट्राई करूँगा।")], "hi-IN"),
    "056-delivery-pod-logger/public/update_3.wav": ([(M, "ऑर्डर चार आठ चार चार डिलीवर्ड, जयनगर। यूपीआई से आठ सौ रुपये आए।")], "hi-IN"),
    "057-accessibility-widget/public/sample.wav": ([(F, "अगला सेक्शन पढ़ो")], "hi-IN"),
}


def make_mono(client: gnani.Gnani, rel: str, rate: int = 16000, gap: float = 0.6) -> None:
    lines, language = MONO[rel]
    path = ROOT / rel
    ref = path.with_name(path.stem + ".ref.txt")
    if lines[0][1] is None:                       # say the script itself, one sentence or line at a time
        lines = [(lines[0][0], t) for _, t in gnani.parse_speaker_lines(ref.read_text(encoding="utf-8"))]
        gap = 0.9
    out, t = np.zeros(0, dtype=np.int16), 0.5
    for voice, text in lines:
        clip = speak(client, text, voice, rate, language)
        out = gnani.mix_at(out, clip, t, rate)
        t += len(clip) / rate + gap
    out = np.pad(out, (0, int((t - gap + 0.5) * rate) - len(out)))
    if path.suffix == ".ogg":                     # WhatsApp sends OGG Opus
        if not shutil.which("ffmpeg"):
            raise gnani.GnaniError("Error: ffmpeg is needed to write the WhatsApp voice note (.ogg).")
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "note.wav"
            gnani.write_wav(wav, out, rate)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-c:a", "libopus", "-b:a", "24k", str(path)],
                           check=True)
    else:
        gnani.write_wav(path, out, rate)
    print(f"  {rel}  {len(out) / rate:.1f} s, {language}, voice {', '.join(dict.fromkeys(v for v, _ in lines))}")


def main() -> None:
    only = set(sys.argv[1:])                     # cookbook numbers, like 52 53; none: everything
    want = lambda number: not only or number in only  # noqa: E731
    client = gnani.Gnani()
    if want("48"):
        for name in ("call_001", "call_002", "sales_call"):
            make_call(client, name)
    if want("51"):
        make_call(client, "call_002", folder=ROOT / "051-live-agent-assist" / "samples")
    if want("46"):
        make_caller(client)
    for rel in MONO:
        if want(rel[:2]):
            make_mono(client, rel)
    gnani.print_usage(client.usage, False)


if __name__ == "__main__":
    gnani.run_main(main)
