"""Hindi speech to text, chat and text to speech with the Gnani Python SDK.

    python quickstart.py                   # uses question.wav
    python quickstart.py my_question.wav   # uses your own recording, up to 30 seconds
"""
import logging
import os
import sys
from pathlib import Path

from dotenv import dotenv_values
from gnani.llm import GnaniLLMClient
from gnani.stt import GnaniSTTClient
from gnani.tts import AudioConfig, GnaniTTSClient

HERE = Path(__file__).resolve().parent
recording = sys.argv[1] if len(sys.argv) > 1 else HERE / "question.wav"

# Your key: from this terminal, else the .env file in this folder, else the one in the main folder
places = [os.environ, dotenv_values(HERE / ".env"), dotenv_values(HERE.parent / ".env")]
keys = [(place.get("GNANI_API_KEY") or "").strip("\"' \t\r\n") for place in places]
key = next(filter(None, keys), "")
if not key:
    sys.exit("Error: Set GNANI_API_KEY in your environment or in a .env file.")
if not (key.startswith("vach_") and key.isascii() and key.isprintable() and " " not in key):
    sys.exit("Error: GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
os.environ["GNANI_API_KEY"] = key  # where the SDK looks for it


def show_error(kind, err, trace):
    """Print one line instead of a traceback, and never the key."""
    message = str(err).replace(key, "[your key]")
    if "AUDIO_CONVERSION_ERROR" in message:  # Prisma adds about 40 lines of converter output to this one
        message = f"{recording} could not be read. It is damaged, or not really a sound file."
    print("Error:", message, file=sys.stderr)


sys.excepthook = show_error
logging.getLogger("gnani").setLevel("CRITICAL")  # hides the SDK's own progress lines

# 1. Transcribe: speech to text with Prisma
question = GnaniSTTClient().transcribe(recording, "hi-IN", model="prisma-v3.0")["transcript"]
if not question:
    sys.exit(f"Error: no speech was heard in {recording}")
print("Question:", question)

# 2. Chat: an answer from Evon
chat = GnaniLLMClient().chat.completions.create(
    model="evon-v3.5",
    messages=[{"role": "system", "content": "Answer in one short, simple Hindi sentence. Write numbers as words."},
              {"role": "user", "content": question}],
    reasoning_effort="none", temperature=0, max_tokens=200)
answer = chat.choices[0].message.content
print("Answer:  ", answer)

# 3. Speak: text to speech with Timbre 3
saved = HERE / "out" / "answer.mp3"
GnaniTTSClient().synthesize(answer, "Avinash", model="timbre-v3.0", language="hi-IN",
                            audio_config=AudioConfig(container="mp3"), output_file=saved)
print("Saved", saved)
