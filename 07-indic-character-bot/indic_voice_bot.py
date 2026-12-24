"""A Telegram bot that replies with voice notes in Indic character voices.

    /characters             list the characters
    /tags                   list the audio tags you can use
    /say dadi your message  get a voice note from that character

Usage:
    python3 indic_voice_bot.py
"""

from __future__ import annotations

import asyncio
import logging
import os
import re
import time
from pathlib import Path

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, filters


# --- gnani-key:start ---
def load_key() -> None:
    """Read .env from this folder, or the main folder. An empty GNANI_API_KEY there doesn't hide the key in the
    main folder's .env. A key already set in the terminal is used first, and a note says so if .env has another."""
    import sys

    from dotenv import dotenv_values, load_dotenv

    terminal = os.getenv("GNANI_API_KEY", "").strip()
    files = [folder / ".env" for folder in Path(__file__).resolve().parents if (folder / ".env").is_file()]
    if files:
        load_dotenv(files[0])  # the nearest .env gives every setting; only the key can come from one further up
    saved = next((key for f in files if (key := (dotenv_values(f).get("GNANI_API_KEY") or "").strip())), "")
    if saved and not terminal:
        os.environ["GNANI_API_KEY"] = saved
    elif saved and saved != terminal and not os.getenv("TIMBRE_DRY_RUN"):
        print("Note: using the GNANI_API_KEY set in this terminal, not the one in .env. To use .env instead, run "
              "Remove-Item Env:GNANI_API_KEY (Windows) or unset GNANI_API_KEY (Mac), then try again.", file=sys.stderr)
# --- gnani-key:end ---


load_key()

# --- timbre-client:start ---
MODEL = "timbre-v3.0"  # Timbre 3 model ID, kept in sync from tools/tags.json
API_URL = "https://api.vachana.ai/api/v1/tts/inference"
SPEEDS = (0.8, 1.0, 1.2)  # the only speeds Timbre 3 supports; anything between is rounded to one of these
TRIES = 4  # one request plus up to 3 retries when the API sends empty audio or a temporary error
VOICES = ("Avinash", "Shivani", "Lakshmi", "Kalpana", "Shubham", "Prakash", "Devansh", "Yashraj", "Chetana", "Vasudha", "Harshad", "Riyaa", "Tarika")  # kept in sync from tools/tags.json


class TimbreError(RuntimeError):
    """The Timbre API returned an error."""


def AudioConfig(sample_rate: int = 48000, encoding: str = "linear_pcm", container: str = "wav") -> dict:
    """Output format for a request. Defaults to 16-bit mono WAV."""
    return {"sample_rate": sample_rate, "encoding": encoding, "num_channels": 1,
            "sample_width": 2, "container": container}


def fix_wav_header(data: bytes) -> bytes:
    """Write the real length into a WAV header.

    The API streams WAVs whose header says the length is unknown (0xFFFFFFFF), so
    players and Python's wave module report about 25 hours. The audio is complete;
    only the header is wrong. Rewriting it makes every clip report its true length.
    """
    import struct

    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return data  # not a WAV (OGG and so on): leave it alone
    fmt, pcm, pos = None, None, 12
    while pos + 8 <= len(data):
        chunk_id, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        body = pos + 8
        if chunk_id == b"fmt ":
            fmt = data[body:body + size]
        elif chunk_id == b"data":
            end = body + size
            if size in (0, 0xFFFFFFFF) or end > len(data):  # unknown length: the data runs to the end
                end = len(data)
            pcm = data[body:end]
            break
        pos = body + size + (size & 1)
    if fmt is None or pcm is None or len(fmt) < 16:
        return data
    block_align = struct.unpack("<H", fmt[12:14])[0] or 1
    pcm = pcm[:len(pcm) - len(pcm) % block_align]  # whole frames only
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(pcm)) + pcm
    return b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks


def run(main) -> None:
    """Run a script's main(). A failure prints one clear line instead of a traceback."""
    import sys

    try:
        main()
    except (TimbreError, ValueError, OSError, EOFError, KeyError) as err:
        if isinstance(err, KeyError):
            message = f"Missing field {err} in an input file. Check that file for a missing or misspelled name."
        elif isinstance(err, FileNotFoundError) and err.filename:
            message = f"File not found: {err.filename}"
        else:
            message = str(err)
        sys.exit(f"Error: {message}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")
    except Exception as err:  # errors from add-on libraries: one line instead of a traceback
        library = type(err).__module__.split(".")[0]
        if library == "openai":
            sys.exit(f"Error from the LLM (Evon or the model in LLM_BASE_URL): {err}. "
                     "Check GNANI_API_KEY, or LLM_API_KEY and LLM_BASE_URL in .env.")
        if library == "wave":
            sys.exit(f"Error: could not read a WAV file ({err}). Use a 16-bit PCM .wav file.")
        raise


def keep_sample(out, default, force: bool) -> None:
    """Refuse to replace a sample file or folder this cookbook ships with, unless --force is given."""
    out, default = Path(out), Path(default)
    if not force and out.exists() and out.resolve() == default.resolve():
        raise ValueError(f"{out.name} is the sample that comes with this cookbook, so it was not replaced. "
                         f"Pass --out with a new name (for example --out out/{out.name}), or add --force to replace it.")


class TimbreClient:
    """Minimal client for the Timbre 3 REST endpoint."""

    def __init__(self, api_key: str | None = None, timeout: int = 60):
        key = (api_key or os.getenv("GNANI_API_KEY", "")).strip().strip("\"'").strip()
        if not key:
            raise TimbreError("Set GNANI_API_KEY in your environment or in a .env file.")
        if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
            raise TimbreError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters. "
                              "Paste the key into .env exactly as shown at https://app.gnani.ai, with nothing around it.")
        self.api_key = key
        self.timeout = timeout

    def synthesize(self, text: str, *, voice: str, language: str, model: str = MODEL,
                   speed: float | None = None, audio_config: dict | None = None,
                   output_file: str | Path | None = None) -> bytes:
        import requests  # imported here so offline scripts (the Pi player) don't need it

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished paid run
            raise TimbreError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")

        if speed is not None and speed not in SPEEDS:
            raise TimbreError(f"Speed {speed} is not supported. Use {', '.join(map(str, SPEEDS))}.")

        config = audio_config or AudioConfig()
        body = {"text": text, "model": model, "voice": voice, "language": language, "audio_config": config}
        if speed is not None:
            body["speed"] = speed
        import sys
        import time

        is_wav = config.get("container", "wav") == "wav"
        for attempt in range(1, TRIES + 1):
            try:
                response = requests.post(
                    API_URL,
                    headers={"X-API-Key-ID": self.api_key, "Content-Type": "application/json"},
                    json=body,
                    timeout=self.timeout,
                )
            except requests.RequestException as err:
                raise TimbreError(f"Could not reach the Timbre API: {err}") from None
            if response.status_code != 200 and response.status_code != 429 and response.status_code < 500:
                try:
                    detail = response.json().get("message") or response.text
                except ValueError:
                    detail = response.text
                hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
                raise TimbreError(f"Timbre API returned {response.status_code}: {detail.strip()}{hint}")
            # The API sometimes answers 200 with an empty WAV (header only, no sound), or a
            # temporary 429/5xx. Both usually work on the next request, so ask again.
            if response.status_code != 200:
                problem = f"the API returned {response.status_code}"
            elif len(response.content) <= (44 if is_wav else 0):
                problem = "the API sent back empty audio"
            else:
                break
            if attempt == TRIES:
                raise TimbreError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries for: {text[:40]!r}. Try again in a minute.")
            wait = 2 * attempt
            print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Sending the same request again in {wait}s, "
                  f"so this line takes a little longer.", file=sys.stderr)
            time.sleep(wait)
        audio = response.content
        if is_wav:
            audio = fix_wav_header(audio)
        if output_file is not None:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            Path(output_file).write_bytes(audio)
        return audio
# --- timbre-client:end ---
logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)  # its request lines include the bot token in the URL
log = logging.getLogger("indic-voice-bot")

VOICE_NOTE = AudioConfig(sample_rate=48000, encoding="oggopus", container="ogg")  # Telegram voice notes are OGG/Opus
MAX_CHARS = 300  # keeps each reply short and the bill predictable
COOLDOWN_S = 10  # per user

# --- timbre-tags:start ---
ALLOWED_TAGS = {
    # Laughter
    "giggle", "laugh",
    # Breath
    "sigh", "exhales", "sniffles", "yawns", "coughs", "clears throat",
    # Vocal
    "whispers", "shouting", "excited",
    # Pacing
    "slow",
    # Silence
    "pauses",
}
# --- timbre-tags:end ---
TAG_RE = re.compile(r"<([^<>\n]+)>")

# Each character is a voice, its language, and a default tag used when the message has none.
# Type the message in the character's language: the bot speaks it, it does not translate.
CHARACTERS = {
    "dadi":  {"voice": "Kalpana", "language": "hi-IN", "style": "<whispers>", "about": "Storyteller grandmother, Hindi"},
    "coach": {"voice": "Prakash", "language": "hi-IN", "style": "", "about": "Pep-talk coach, Hindi"},
    "akka":  {"voice": "Lakshmi", "language": "ta-IN", "style": "<giggle>", "about": "Cheerful elder sister, Tamil"},
    "anna":  {"voice": "Devansh", "language": "kn-IN", "style": "", "about": "Calm elder brother, Kannada"},
    "didi":  {"voice": "Chetana", "language": "bn-IN", "style": "<whispers>", "about": "Soft-spoken friend, Bengali"},
    "mitra": {"voice": "Riyaa", "language": "mr-IN", "style": "<laugh>", "about": "Energetic buddy, Marathi"},
}

tts: TimbreClient  # created in main(), so a missing key gives a clear message
last_request: dict[int, float] = {}


def prepare(character: dict, text: str) -> tuple[str, list[str]]:
    """Return the text to send and any unknown tags the user typed."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if character["style"] and not text.lstrip().startswith("<"):
        text = f"{character['style']} {text}"
    return text, unknown


def reason(err: Exception) -> str:
    """Why Timbre failed, for the log. The full error can quote the user's message, so it is never logged."""
    known = re.search(r"returned \d{3}|empty audio|Could not reach", str(err))
    return known[0] if known else "other error"


async def characters(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lines = [f"/say {name} ... : {c['about']}" for name, c in CHARACTERS.items()]
    await update.message.reply_text("\n".join(lines))


async def tags(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    listed = " ".join(f"<{t}>" for t in sorted(ALLOWED_TAGS))
    await update.message.reply_text(f"Put a tag where the delivery should change:\n{listed}")


async def say(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user.id
    if len(context.args) < 2 or context.args[0].lower() not in CHARACTERS:
        await update.message.reply_text("Try: /say dadi <whispers> एक बार की बात है...  (see /characters)")
        return
    wait = COOLDOWN_S - (time.monotonic() - last_request.get(user, float("-inf")))
    if wait > 0:
        await update.message.reply_text(f"One moment, try again in {int(wait) + 1}s.")
        return

    character = CHARACTERS[context.args[0].lower()]
    text = " ".join(context.args[1:])
    if len(text) > MAX_CHARS:
        await update.message.reply_text(f"Please keep it under {MAX_CHARS} characters.")
        return
    text, unknown = prepare(character, text)
    if unknown:
        await update.message.reply_text(f"I don't know {', '.join(unknown)}. Send /tags for the list.")
        return

    last_request[user] = time.monotonic()
    try:
        audio = await asyncio.to_thread(  # the HTTP call is blocking, so keep it off the event loop
            tts.synthesize, text, voice=character["voice"],
            language=character["language"], audio_config=VOICE_NOTE,
        )
    except TimbreError as err:
        log.warning("voice note failed | user=%s | chars=%d | Timbre: %s", user, len(text), reason(err))
        await update.message.reply_text(f"Sorry, I couldn't make that voice note.\n{err}")
        return
    await update.message.reply_voice(voice=audio)
    log.info("voice note sent | user=%s | chars=%d", user, len(text))  # log length only, never message text


def main() -> None:
    global tts
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise ValueError("Set TELEGRAM_BOT_TOKEN in your .env file (get one from @BotFather on Telegram).")
    tts = TimbreClient()
    for name, character in CHARACTERS.items():  # fail at startup, not in front of a user
        if character["voice"] not in VOICES:
            raise ValueError(f"Character '{name}' uses '{character['voice']}', which is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
        check_unknown = sorted({t for t in TAG_RE.findall(character["style"]) if t not in ALLOWED_TAGS})
        if check_unknown:
            raise ValueError(f"Character '{name}' has unknown tag(s) {check_unknown} in its style.")
    app = Application.builder().token(token).build()
    new = filters.UpdateType.MESSAGE  # new messages only: an edited /say would be billed again
    app.add_handler(CommandHandler(["start", "characters"], characters, filters=new))
    app.add_handler(CommandHandler("tags", tags, filters=new))
    app.add_handler(CommandHandler("say", say, filters=new))
    log.info("Bot running. Press Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    run(main)
