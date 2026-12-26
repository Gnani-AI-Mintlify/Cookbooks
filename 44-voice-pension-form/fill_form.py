"""Fill in a government form by voice, with no AI model: Timbre 3 asks, Prisma listens, plain rules check every answer.

Make the sample applicants (Timbre 3 voices two made-up people answering the pension form):
    python3 fill_form.py make-sample
Fill the form for each applicant: Timbre asks each question, Prisma hears the answer, rules turn
it into a value, Timbre repeats it back for a yes or no, and anything unclear twice goes to staff:
    python3 fill_form.py fill --form pension_form.json --out out
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import time
import unicodedata
import wave
from pathlib import Path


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

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent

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

RATE = 24000  # the applicant's recordings and the kiosk's voice share it, so a session joins into one file
AUDIO = AudioConfig(sample_rate=RATE)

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


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


# ---------------------------------------------------------------------------
# Reading Hindi answers with plain rules: numbers, phone numbers, yes or no, names, choices
# ---------------------------------------------------------------------------

def norm(text: str) -> str:
    """Spelling-proof form of Hindi text: no nukta, one kind of nasal mark, no punctuation, lowercase."""
    text = unicodedata.normalize("NFC", text).replace("\u093c", "").replace("\u0901", "\u0902")
    text = re.sub(r"[।॥,.?!;:\-–—'\"()₹/]", " ", text.lower())
    return " ".join(text.split())


# 0 to 99 in Hindi, in order. Hindi has a separate word for every number up to 100.
NUMBER_LIST = (
    "शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस "
    "बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस "
    "पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस "
    "सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ "
    "इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर "
    "पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी "
    "अट्ठासी नवासी नब्बे इक्यानबे बानबे तिरानबे चौरानबे पंचानबे छियानबे सत्तानबे अट्ठानबे निन्यानबे"
).split()
OTHER_SPELLINGS = {"छः": 6, "छे": 6, "छ": 6, "जीरो": 0, "सुन्न": 0, "तेइस": 23, "चौसठ": 64, "उन्नासी": 79,
                   "पचानबे": 95, "इक्कावन": 51, "चव्वन": 54, "बहात्तर": 72}
NUMBERS = {norm(w): n for n, w in enumerate(NUMBER_LIST)} | {norm(w): n for w, n in OTHER_SPELLINGS.items()}
HALVES = {norm("डेढ़"): 1.5, norm("ढाई"): 2.5}
BEFORE = {norm("साढ़े"): 0.5, norm("सवा"): 0.25, norm("पौने"): -0.25}  # "साढ़े तीन हज़ार" is 3,500
TIMES = {norm("सौ"): 100, norm("हज़ार"): 1000, norm("हजार"): 1000, norm("लाख"): 100000}
DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
DIGIT_WORDS = ["शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ"]


def tokens(text: str) -> list[str]:
    text = re.sub(r"(?<=\d)[,\s](?=\d{3}\b)", "", text.translate(DEVANAGARI_DIGITS))  # "2,500" -> "2500"
    return norm(text).split()


def word_value(tok: str) -> float | None:
    if tok.isdigit():
        return int(tok)
    return NUMBERS.get(tok, HALVES.get(tok))


def parse_number(text: str) -> float | None:
    """'अड़सठ' -> 68, 'ढाई हज़ार' -> 2500, 'दो हज़ार पाँच सौ' -> 2500, '3,000' -> 3000.

    None for two numbers, such as 'पाँच छह हज़ार' (five or six thousand): adding them up would give 11,000."""
    total, current, before, seen, smallest = 0.0, 0.0, 0.0, False, float("inf")
    for tok in tokens(text):
        if tok in BEFORE:
            before = BEFORE[tok]
            continue
        value = word_value(tok)
        if value is not None:
            if current and value == current:  # "अड़सठ, अड़सठ साल": said twice
                continue
            if current and (current % 100 or value >= 100):
                return None
            current, before, seen = current + value + before, 0.0, True
        elif tok in TIMES:
            seen = True
            if current >= 100 or TIMES[tok] >= smallest:  # "सौ दो सौ", "दो हज़ार तीन हज़ार"
                return None
            if TIMES[tok] == 100:
                current = (current or 1) * 100
            else:
                total, current, smallest = total + (current or 1) * TIMES[tok], 0.0, TIMES[tok]
    return total + current if seen else None


def parse_phone(text: str) -> str | None:
    """'नौ आठ सात छह पाँच...' or '98765 43210' -> '9876543210'. 'डबल सात' is 77."""
    digits, double = "", False
    for tok in tokens(text):
        if tok in (norm("डबल"), "double"):
            double = True
            continue
        value = word_value(tok)
        if value is None or value != int(value):
            continue
        part = str(int(value))
        digits += part * 2 if double else part
        double = False
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return digits if re.fullmatch(r"[6-9]\d{9}", digits) else None


YES = {norm(w) for w in ("हाँ", "हा", "हाँजी", "जीहाँ", "जी", "सही", "ठीक", "बिल्कुल", "बिलकुल", "yes", "ok", "हम्म", "haan", "ji")}
# नाहीं, नइखे and नाय are how people say it in Awadhi, Bhojpuri and Braj.
NO = {norm(w) for w in ("नहीं", "नही", "नहि", "नहिं", "ना", "न", "नाहीं", "नाही", "नाहि", "नाय", "नइखे", "नईखे", "नइखै", "नइखीं",
                        "ग़लत", "मत", "no", "nahi", "nahin", "naahi", "nahee", "na", "naa")}
CLEAR_YES = {norm(w) for w in ("हाँ", "हा", "हाँजी", "जीहाँ", "yes", "haan")}  # not जी, सही or ठीक: "जी नहीं" and "सही नहीं" are plain noes

NOT = f"(?:{'|'.join(sorted(NO - {norm('ग़लत'), norm('मत'), 'no'}, key=len, reverse=True))})"
KNOW = "(?:पता|मालूम|याद|ध्यान|pata|maloom|yaad)"
DONT_KNOW_RE = re.compile(rf"(?<!\S)(?:{KNOW}(?: (?:ही|भी|तो|कुछ|बिल्कुल))? {NOT}|{NOT} {KNOW}|का पता|क्या पता"
                          rf"|(?:कह|बता) {NOT} (?:सक|पा)\S*|{NOT} (?:कह|बता) (?:सक|पा)\S*|समझ(?: (?:में|ही|कुछ))? {NOT}|{NOT} समझ\S*"
                          r"|(?:don t|not|dont) (?:know|sure|remember)|no idea"
                          r"|शायद|maybe|हो सकता|क्यों)(?!\S)")
# "है ना" and "हाँ ना" end a yes, like "isn't it". Anywhere else "ना" is a no: "पेंशन ना मिलती है".
TAG_END_RE = re.compile(rf"(?<=\s)({norm('हाँ')}|हा|है|हैं|{norm('हूँ')}) ना((?: (?:जी|बेटा|बेटी|भैया|भाई|साहब|मैडम))*)$")
NOTHING_ELSE_RE = re.compile(rf"(?<!\S)(?:और|बाकी) (?:कुछ|कोई)(?: भी)? {NOT}(?: है)?$")
FILLERS = {norm(w) for w in ("जी", "हमें", "हमको", "हमका", "मुझे", "मुझको", "हमारे", "पास", "बेटा", "बेटी", "भैया", "भाई", "साहब",
                             "मैडम", "अभी", "तो", "अरे", "बस")}


def dont_know(text: str) -> bool:
    """'पता नहीं', 'मालूम नइखे', 'याद नहीं', 'शायद', "I don't know": not an answer, and not a no."""
    return bool(DONT_KNOW_RE.search(norm(text)))


# The person did not hear or understand the question: say it again. "नहीं, फिर से बोलती हूँ" is not that, it is a no.
SAY = r"(?:बोल|बता|कह|दोहरा|सुना|पूछ)(?:िए|िये|इए|इये|ो|ओ|ें|एं|ना)"
AGAIN = rf"(?:फिर से|फिर|दोबारा|दुबारा|{norm('एक बार')}(?: और| फिर| फिर से)?|ठीक से|{norm('ज़ोर')} से|जोर से|धीरे|साफ|साफ साफ)"
NOT_HEARD_RE = re.compile(
    rf"(?<!\S)(?:{AGAIN} (?:\S+ )?(?:{SAY}|(?:बोल|बता|कह|दोहरा|सुना|पूछ) (?:दीजिए|दीजिये|दो|दें|देना))|दोहरा\S*"
    rf"|(?:फिर से|दोबारा|दुबारा|{norm('एक बार')} (?:और|फिर))(?: (?:जी|बेटा|भैया))?$"
    r"|(?:क्या|का|के) (?:कह|बोल|पूछ)\S*|क्या (?:मतलब|बात)|मतलब क्या"
    rf"|(?:सुनाई|सुनात) (?:\S+ ){{0,2}}?(?:{NOT}|कम)|(?:{NOT}|कम) (?:सुनाई|सुनात)|{NOT} (?:\S+ )?(?:सुना|सुने|सुनी|सुन पा\S*|समझ\S*)|(?:सुन|समझ) (?:नहीं |नही |ना )?पा\S* {NOT}|सुन {NOT}"
    rf"|(?:सुना|सुने|सुनी)(?: (?:ही|कुछ|तो))? {NOT}(?: (?:है|जी|बेटा|भैया|हमने|{norm('मैंने')}))*$|समझ(?:ा|ी|े|त)(?: (?:ही|कुछ|तो))? {NOT}"
    rf"|{norm('आवाज़')} (?:\S+ ){{0,2}}?{NOT}|(?:can t|cannot|couldn t|didn t|did not) (?:hear|understand)|pardon|say (?:it |that )?again|repeat)(?!\S)")
# With no नहीं in the answer, these make it a question or an "I'm listening", not a yes: "जी क्या", "हाँ बोलिए".
ASKING_RE = re.compile(rf"(?<!\S)(?:क्या|कौन|किसका|किसकी|कैसा|कैसी|कैसे|{norm('कहाँ')}|काहे|what|which|{SAY}|सुनिए|रुकिए|रुको|रुकिये|एक मिनट)(?!\S)")
# "आपने ठीक नहीं सुना, बहत्तर" corrects us; the person did hear.
YOU_MISHEARD_RE = re.compile(rf"(?<!\S)(?:आप|आपने) (?:(?:ठीक|सही|गलत|से|कुछ|{NOT}) )*(?:सुन|समझ)\S*(?: {NOT})?(?!\S)")


def not_heard(text: str) -> bool:
    """'सुनाई नहीं दिया', 'मैं समझी नहीं', 'फिर से बोलिए', 'क्या कहा': the question has to be asked again."""
    return bool(NOT_HEARD_RE.search(YOU_MISHEARD_RE.sub(" ", norm(text))))


def asking(text: str) -> bool:
    """'जी क्या', 'हाँ बोलिए', and a yes said as a question: 'जी?'."""
    parts = [norm(p) for p in re.split(r"[,।.?!]", text)]
    if any(re.search(r"(?<!\S)(?:है|हैं)(?!\S)", p) and not ASKING_RE.search(p) for p in parts):
        return False  # "खाता है क्या, हाँ है": one part is a plain answer
    return any(ASKING_RE.search(re.sub(r"(?<!\S)आगे \S+", " ", p)) for p in parts) or bool(
        re.search(r"(?<!\S)(?:का|हैलो|हेलो)$", norm(text)) or text.strip().endswith("?") and set(tokens(text)) <= YES)


def without_tag(text: str) -> str:
    """The answer without an "isn't it" at its end: 'औरत हूँ ना' -> 'औरत हूँ'."""
    return TAG_END_RE.sub(r"\1\2", f" {norm(text)}").strip()


# "ठीक है" is a yes, but "ठीक कर दीजिए" and "correct it" ask for a change.
PLEASE_FIX_RE = re.compile(r"(?:ठीक|सही)(?: से)? (?:कर|करो|करें|करिए|करिये|करना|कीजिए|कीजिये|करवा\S*)(?!\S)|\b(?:correct|fix|change) (?:it|that|this|my)\b", re.I)


# "हाँ, पहले मिलती थी, अब बंद हो गई" starts with a yes, but it isn't so any more. "पहले से है" (since before) is a yes.
NO_LONGER_RE = re.compile(r"(?<!\S)(?:बंद|बन्द|रुक (?:गई|गयी|गया|गए)|कट (?:गई|गयी|गया|गए)|छूट (?:गई|गयी|गया|गए)|खत्म|समाप्त"
                          r"|(?:पहले|पहिले)(?! (?:से|ही से))|\S*[तन](?:ा|ी|े)? (?:था|थी|थे|रहल|रही|रहा|रहे|रहै)"
                          r"|used to|no longer|stopped|closed)(?!\S)")


def parse_yes_no(text: str) -> bool | None:
    """'जी नहीं' and 'पेंशन ना मिलती है' are no. None if the person doesn't know, said both yes and no, or says yes
    about something that has stopped."""
    if dont_know(text) or not_heard(text) or PLEASE_FIX_RE.search(" ".join(tokens(text))):
        return None
    said = without_tag(text)
    if re.search(r"(?<!\S)(?:बा|बाटे|हौ) ना$", said):  # Bhojpuri "is, isn't it?" or "is not": ask again
        return None
    if (rest := NOTHING_ELSE_RE.sub("", said)) != said:  # "और कुछ नहीं" at the end
        # On its own it is a no. After "a widow's pension", a person must read the answer.
        return None if set(rest.split()) - FILLERS - NO else False
    words = set(said.split())
    if words & NO:
        # "है ना" in the middle can be either: "मिलती है ना राशन", "खाता है ना कोई"
        doubt = words & CLEAR_YES or not words & NO - {"ना"} and re.search(r"(?<!\S)(?:है|हैं) ना (?!है)", said)
        return None if doubt else False
    return True if words & YES and not asking(text) and not NO_LONGER_RE.search(said) else None


NAME_FILLERS = {norm(w) for w in ("मेरा", "मेरी", "नाम", "है", "हैं", "हूँ", "जी", "मैं", "का", "की", "के", "तो",
                                   "जी", "उनका", "उनकी", "जी।", "बताइए", "पूरा")}


def parse_name(text: str) -> str | None:
    """'मेरा नाम रामवती देवी है' -> 'रामवती देवी'. One to four words in Hindi script, no digits."""
    words = [w for w in re.sub(r"[।॥,.?!;:\-'\"()]", " ", text).split() if norm(w) not in NAME_FILLERS]
    if not 1 <= len(words) <= 4 or any(not re.fullmatch(r"[\u0900-\u097F]+", w) for w in words):
        return None
    if all(norm(w) in YES | NO for w in words):  # "हाँ" is an answer, not a name
        return None
    return " ".join(words)


def parse_choice(text: str, field: dict) -> str | None:
    """The one option whose name (or a heard_as spelling) is in the answer. None if no option, or two, match."""
    said = f" {norm(text)} "
    hits = {o["value"] for o in field["options"]
            if any(f" {norm(term)} " in said for term in [o["spoken"], *o["heard_as"]] if term.strip())}
    return hits.pop() if len(hits) == 1 else None


def turned_down(text: str, field: dict) -> bool:
    """True for 'महिला नहीं' or 'ना महिला', where the option is named only to say it is wrong. 'नहीं, औरत हूँ' is an answer."""
    said, no = f" {without_tag(text)} ", "|".join(map(re.escape, NO))
    names = "|".join(re.escape(norm(t)) for o in field["options"] for t in [o["spoken"], *o["heard_as"]] if t.strip())
    return dont_know(text) or bool(re.search(rf" (?:{names}) (?:\S+ )*(?:{no}) | (?:ना|न) (?:{names}) ", said))


MONTHLY_RE = re.compile(r"(?<!\S)(?:महीने|माह|मासिक|month)")
OTHER_PERIOD_RE = re.compile(r"(?<!\S)(?:सालाना|वार्षिक|साल (?:में|भर|का|की|के)|रोज(?:ाना)?|दिहाड़ी|दिहाडी|दिन (?:में|का|की|के)|हफ्ते|हफ्ता|yearly|a year|per year|daily|a day|weekly)(?!\S)")


def parse(field: dict, text: str):
    """The answer as a value for this field, or None when the rules can't be sure."""
    kind = field["type"]
    if kind == "yes_no":
        return parse_yes_no(text)
    if not_heard(text) or kind == "name" and (dont_know(text) or asking(text)):  # "पता नहीं" and "क्या" are not names
        return None
    if kind == "name":
        return parse_name(text)
    if kind == "phone":
        return parse_phone(text)
    if kind == "choice":
        return parse_choice(text, field)
    if MONTHLY_RE.search(norm(field["question"])) and OTHER_PERIOD_RE.search(norm(text)):
        return None  # "बारह हज़ार सालाना" answers a question about a month: ask again
    value = parse_number(text)
    if value is None or value != int(value) or not field["min"] <= value <= field["max"]:
        return None  # out of range is treated like a mishearing: asked once more, then left for staff
    return int(value)


def spoken_value(field: dict, value) -> str:
    """How the kiosk repeats a value back: digits read one by one for a phone, the option's Hindi name for a choice."""
    if field["type"] == "phone":
        return f"{' '.join(DIGIT_WORDS[int(d)] for d in value[:5])}, {' '.join(DIGIT_WORDS[int(d)] for d in value[5:])}"
    if field["type"] == "choice":
        return next(o["spoken"] for o in field["options"] if o["value"] == value)
    if field["type"] == "number":
        return f"{value} {field['unit']}".strip()
    if field["type"] == "yes_no":
        return "हाँ" if value else "नहीं"
    return str(value)


# ---------------------------------------------------------------------------
# The form file: checked in full before anything is sent
# ---------------------------------------------------------------------------

TYPES = ("name", "number", "phone", "yes_no", "choice")
SAYINGS = {"welcome": {}, "confirm": {"value": "x"}, "again": {"hint": "x"}, "ask_again": {"question": "x"},
           "staff": {}, "done": {"name": "x", "ref": "x", "pending": "x"}, "pending_none": {},
           "pending_some": {"count": 1}}


def load_form(path: Path) -> dict:
    form = json.loads(path.read_text(encoding="utf-8"))
    check_voice(form["voice"], "voice")
    say = form["say"]
    for key, sample in SAYINGS.items():
        if not say.get(key, "").strip():  # an applicant must never get silence because one sentence is missing
            raise ValueError(f"\"say\" has no {key} sentence.")
        try:
            say[key].format(**sample)
        except (KeyError, IndexError) as err:
            raise ValueError(f"\"say\" -> {key} has an unknown placeholder {err}. "
                             f"It can use: {', '.join('{' + s + '}' for s in sample) or 'none'}.") from None
        check_tags(say[key])
    fields = form["fields"]
    if not fields:
        raise ValueError("The form has no fields. Add at least one under \"fields\".")
    seen: dict[str, dict] = {}
    for field in fields:
        fid = field["id"]
        if not re.fullmatch(r"[a-z0-9_]+", fid):
            raise ValueError(f"Field id '{fid}' must be lowercase letters, numbers and _ only.")
        if fid in seen:
            raise ValueError(f"Two fields share the id '{fid}'. Give every field its own id.")
        if field["type"] not in TYPES:
            raise ValueError(f"{fid}: type '{field['type']}' is not one of {', '.join(TYPES)}.")
        for key in ("question", "hint", "label"):
            if not str(field[key]).strip():
                raise ValueError(f"{fid}: \"{key}\" is empty.")
        check_tags(field["question"])
        check_tags(field["hint"])
        if field["type"] == "number":
            if not all(isinstance(field[k], int) for k in ("min", "max")) or field["min"] > field["max"]:
                raise ValueError(f"{fid}: min and max must be whole numbers, with min no bigger than max.")
            field["unit"] = str(field["unit"])
        if field["type"] == "choice":
            if not field["options"]:
                raise ValueError(f"{fid}: \"options\" is empty. List at least two answers to choose from.")
            for option in field["options"]:
                if not option["spoken"].strip() or not str(option["value"]).strip():
                    raise ValueError(f"{fid}: every option needs a \"value\" and a \"spoken\" name.")
                if not isinstance(option["heard_as"], list):
                    raise ValueError(f"{fid}: heard_as must be a list, like [\"औरत\"], or [] for none.")
        if "confirm" in field and not isinstance(field["confirm"], bool):
            raise ValueError(f"{fid}: confirm must be true or false, without quotes.")
        field.setdefault("confirm", field["type"] != "yes_no")  # a yes or no needs no second yes or no
        if "ask_if" in field:
            cond = field["ask_if"]
            earlier = seen.get(cond["field"])
            if earlier is None:
                raise ValueError(f"{fid}: ask_if names '{cond['field']}', which is not a field before it.")
            allowed = [True, False] if earlier["type"] == "yes_no" else \
                [o["value"] for o in earlier["options"]] if earlier["type"] == "choice" else None
            if allowed is None or cond["is"] not in allowed or (earlier["type"] == "yes_no") != isinstance(cond["is"], bool):
                answers = "true or false, without quotes" if earlier["type"] == "yes_no" else \
                    ", ".join(f'"{a}"' for a in allowed or [])
                raise ValueError(f"{fid}: ask_if must name a yes_no or choice field before it, with \"is\" "
                                 f"set to one of its answers: {answers or 'true or false'}.")
        seen[fid] = field
    if not isinstance(form["next_ref"], int) or form["next_ref"] < 1:
        raise ValueError("next_ref must be a whole number above 0.")
    form["form"], form["office"], form["office_code"], form["language"], form["topic"]  # read once: a typo stops here
    return form


# ---------------------------------------------------------------------------
# Prisma: one REST request per answer, with the words this question expects as keyterms
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def read_wav(path: Path) -> tuple[int, bytes]:
    with wave.open(str(path)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        return w.getframerate(), w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes, rate: int = RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def seconds_of(path: Path) -> float:
    rate, pcm = read_wav(path)
    return len(pcm) / 2 / rate


def keyterms_for(field: dict) -> list[str]:
    """What this question's answer is likely to contain: its options, or yes and no."""
    terms = ["हाँ", "नहीं"]
    if field["type"] == "choice":
        terms += [t for o in field["options"] for t in [o["spoken"], *o["heard_as"]] if re.search(r"[\u0900-\u097F]", t)]
    return terms + list(field.get("keyterms", []))


def transcribe(path: Path, form: dict, field: dict, key: str) -> str:
    """One answer, up to 30 s, sent with the words this question expects."""
    import requests

    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. Split the answer at a pause.")
    data = {
        "model": STT_MODEL,
        "language_code": form["language"],
        "format": "transcribe",
        "topic": form["topic"],
        "keyterms": json.dumps(keyterms_for(field), ensure_ascii=False),
    }
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=data, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the answer again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return response.json().get("transcript", "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


# ---------------------------------------------------------------------------
# The kiosk's voice: every sentence is made once and kept, so the questions cost nothing after the first person
# ---------------------------------------------------------------------------

def synthesize(client: TimbreClient, text: str, voice: str, language: str, path: Path) -> None:
    """client.synthesize, sent again when the connection drops (the client already retries empty audio and 5xx)."""
    for attempt in range(1, TRIES + 1):
        try:
            client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=path)
            return
        except TimbreError as err:
            if "Could not reach" not in str(err) or attempt == TRIES:
                raise
            print(f"  Retrying ({attempt} of {TRIES - 1}): the connection to Timbre dropped. Waiting {3 * attempt}s.")
            time.sleep(3 * attempt)


class Voice:
    def __init__(self, form: dict, cache: Path):
        self.client, self.form, self.cache = TimbreClient(), form, cache
        self.billable, self.reused = 0, 0

    def say(self, text: str) -> tuple[Path, bool]:
        check_tags(text)
        name = hashlib.sha1(f"{self.form['voice']}|{self.form['language']}|{MODEL}|{text}".encode()).hexdigest()[:16]
        path = self.cache / f"{name}.wav"
        if path.exists():
            self.reused += 1
            return path, True
        synthesize(self.client, text, self.form["voice"], self.form["language"], path)
        self.billable += len(text)
        return path, False


# ---------------------------------------------------------------------------
# One applicant at the kiosk: ask, hear, check, repeat back, and hand over what isn't clear
# ---------------------------------------------------------------------------

class OutOfTurns(Exception):
    """The recordings ran out before the form was finished (on a real kiosk: the applicant walked away)."""


def fill_one(form: dict, person: dict, audio_dir: Path, voice: Voice, key: str, ref: int, stats: dict) -> dict:
    say, turns, events = form["say"], iter(range(1, len(person["turns"]) + 1)), []
    gap = bytes(int(0.5 * RATE) * 2)
    session = b""

    def speak(text: str) -> None:
        nonlocal session
        path, reused = voice.say(text)
        session += read_wav(path)[1] + gap
        events.append({"who": "kiosk", "text": text, "file": path.name})
        print(f"  kiosk     {seconds_of(path):5.1f}s  {' '.join(TAG_RE.sub('', text).split())}"
              f"{'  (reused)' if reused else ''}")

    def listen(field: dict) -> str:
        nonlocal session
        n = next(turns, None)
        if n is None:
            raise OutOfTurns
        path = audio_dir / person["id"] / f"turn_{n}.wav"
        heard = transcribe(path, form, field, key)
        stats["prisma_seconds"] += seconds_of(path)
        rate, pcm = read_wav(path)
        if rate == RATE:
            session += pcm + gap
        events.append({"who": "applicant", "turn": n, "heard": heard})
        print(f"  applicant          {heard}")
        return heard

    def ask(field: dict, entry: dict) -> None:
        """Ask until the answer is clear and confirmed. Two misses (not understood, or a 'no') go to staff."""
        prompt, misses = field["question"], 0
        while misses < 2:
            speak(prompt)
            heard = listen(field)
            entry["heard"].append(heard)
            value = parse(field, heard)
            if field["type"] == "choice" and not field["confirm"] and turned_down(heard, field):
                value = None  # "महिला नहीं" is not "महिला", and nobody would hear it repeated
            if value is None:
                misses += 1
                prompt = say["again"].format(hint=field["hint"])
                continue
            while field["confirm"]:
                speak(say["confirm"].format(value=spoken_value(field, value)))
                reply = listen(field)
                entry["heard"].append(reply)
                yes = parse_yes_no(reply)
                if yes:
                    break
                misses += 1
                corrected = parse(field, reply) if yes is False else None  # "नहीं, बहत्तर साल" corrects it
                if misses < 2 and corrected is not None and corrected != value:
                    value = corrected
                    continue
                value = None
                break
            if value is not None:
                entry.update(status="ok", value=value)
                print(f"    = {field['id']}: {value}")
                return
            prompt = say["ask_again"].format(question=field["question"])
        entry["status"] = "for_staff"
        speak(say["staff"])
        print(f"    ! {field['id']}: for staff")

    answers: dict[str, dict] = {}
    speak(say["welcome"])
    try:
        for field in form["fields"]:
            fid, cond = field["id"], field.get("ask_if")
            if cond and answers.get(cond["field"], {}).get("value") != cond["is"]:
                answers[fid] = {"status": "skipped", "value": None, "heard": []}
                continue
            answers[fid] = {"status": "not_answered", "value": None, "heard": []}
            ask(field, answers[fid])
    except OutOfTurns:
        print("    ! the recordings ended before the form was finished")
    for field in form["fields"]:  # anything never reached is left for staff
        answers.setdefault(field["id"], {"status": "not_answered", "value": None, "heard": []})

    pending = [f for f in form["fields"] if answers[f["id"]]["status"] in ("for_staff", "not_answered")]
    name = answers.get("name", {}).get("value")
    done = say["done"].format(name=f" {name} जी" if name else "", ref=ref,
                              pending=say["pending_some"].format(count=len(pending)) if pending else say["pending_none"])
    speak(done)
    left = len(person["turns"]) - sum(1 for e in events if e["who"] == "applicant")
    if left:
        print(f"    ! {left} recorded answer(s) were not used: the questions went differently from the recordings")
    return {"answers": answers, "pending": [f["label"] for f in pending], "events": events, "session": session}


# ---------------------------------------------------------------------------
# make-sample: two applicants, voiced by Timbre 3
# ---------------------------------------------------------------------------

def load_applicants(path: Path) -> list[dict]:
    people = json.loads(path.read_text(encoding="utf-8"))["applicants"]
    ids = [p["id"] for p in people]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Two applicants share an id in {path.name}. Give every applicant their own id.")
    for person in people:
        if not re.fullmatch(r"[A-Za-z0-9_]+", person["id"]):
            raise ValueError(f"Applicant id '{person['id']}' must be letters, numbers and _ only.")
        if not person["turns"]:
            raise ValueError(f"Applicant {person['id']} has no turns.")
    return people


def make_sample(path: Path, out: Path) -> None:
    people = load_applicants(path)
    for person in people:
        check_voice(person["voice"], person["id"])
        for text in person["turns"]:
            check_tags(text)
    client, billable = TimbreClient(), 0
    for person in people:
        for n, text in enumerate(person["turns"], start=1):
            wav = out / person["id"] / f"turn_{n}.wav"
            synthesize(client, text, person["voice"], person["language"], wav)
            wav.with_suffix(".txt").write_text(text + "\n", encoding="utf-8")  # what the recording says
            billable += len(text)
            print(f"  {person['id']:<10} turn {n:>2}  {seconds_of(wav):4.1f}s  {text}")
    print(f"Saved {sum(len(p['turns']) for p in people)} recorded answers to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# fill: every applicant, then the spreadsheet, the saved forms and the receipts
# ---------------------------------------------------------------------------

def shown(field: dict, entry: dict) -> str:
    """The value as the back office reads it: English option names, yes or no, digits."""
    if entry["status"] == "skipped":
        return "-"
    if entry["status"] != "ok":
        return "TO CHECK"
    value = entry["value"]
    return ("Yes" if value else "No") if field["type"] == "yes_no" else str(value)


def receipt(form: dict, code: str, person: str, result: dict) -> str:
    """The slip the kiosk prints for the applicant to take to the counter."""
    today = datetime.date.today().strftime("%d %b %Y")
    lines = [form["office"].upper(), form["form"], f"Receipt {code}   {today}   ({person})", "-" * 40]
    for field in form["fields"]:
        entry = result["answers"][field["id"]]
        if entry["status"] != "skipped":
            lines.append(f"{field['label'][:24]:<26}{shown(field, entry)}")
    lines += ["-" * 40, f"To fill in with staff: {', '.join(result['pending']) or 'nothing'}"]
    return "\n".join(lines) + "\n"


def open_list(path: Path, columns: list[str]) -> None:
    """Get a list such as applications.csv ready before the first paid request. Rows from earlier runs stay in it.
    If someone changed its columns, that file is kept under a new name and a new list is started."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        try:
            with open(path, newline="", encoding="utf-8-sig") as f:
                same = next(csv.reader(f), None) == columns
        except UnicodeDecodeError:  # saved by a spreadsheet program in another encoding
            same = False
        if same:
            ends_well = path.read_bytes().endswith(b"\n")
            with open(path, "ab") as f:  # also fails here, before anything is paid for, if the file is locked
                f.write(b"" if ends_well else b"\r\n")
            return
        kept, n = path.with_name(f"{path.stem}_{datetime.datetime.now():%Y%m%d-%H%M%S}{path.suffix}"), 1
        while kept.exists():
            n += 1
            kept = path.with_name(f"{path.stem}_{datetime.datetime.now():%Y%m%d-%H%M%S}_{n}{path.suffix}")
        path.rename(kept)
        print(f"Note: the columns of {path.name} were changed, so it is kept as {kept.name} and a new {path.name} is started.")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Hindi
        csv.writer(f).writerow(columns)


def add_row(path: Path, columns: list[str], row: dict) -> None:
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=columns).writerow(row)


def first_column(paths) -> list[str]:
    """The first value of every row in these lists, to see which numbers earlier runs gave out."""
    found = []
    for path in paths:
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
            found += [row[0].strip() for row in csv.reader(f) if row]
    return found


def next_receipt(form: dict, out: Path) -> int:
    """The number after the highest receipt already in this folder, so two people never hold the same receipt."""
    used = [p.stem for p in [*(out / "applications").glob("*.json"), *(out / "receipts").glob("*.txt")]]
    used += first_column(out.glob("applications*.csv"))
    office = re.escape(form["office_code"])
    used = [int(m[1]) for code in used if (m := re.fullmatch(office + r"-([0-9]+)", code))]
    if not used or max(used) < form["next_ref"]:
        return form["next_ref"]
    print(f"Note: {out} already has receipts up to {form['office_code']}-{max(used)}. They are kept, and this run starts at "
          f"{form['office_code']}-{max(used) + 1}. To start a separate list, use another --out folder.")
    return max(used) + 1


def fill(args) -> None:
    form = load_form(args.form)
    people = load_applicants(args.applicants)
    for person in people:
        for n in range(1, len(person["turns"]) + 1):
            if not (args.audio / person["id"] / f"turn_{n}.wav").exists():
                raise ValueError(f"{args.audio / person['id'] / f'turn_{n}.wav'} is missing. Run make-sample first.")

    voice = Voice(form, args.out / "voice_cache")
    stats = {"prisma_seconds": 0.0}
    rows, log, everything, ref = [], [], b"", next_receipt(form, args.out)
    columns = ["receipt", "applicant", *[f["label"] for f in form["fields"]], "to_check"]
    open_list(args.out / "applications.csv", columns)
    for person in people:
        print(f"Applicant {person['id']} ({len(person['turns'])} recorded answers):")
        result = fill_one(form, person, args.audio, voice, voice.client.api_key, ref, stats)
        code = f"{form['office_code']}-{ref}"
        answers = result["answers"]
        saved = {"receipt": code, "applicant": person["id"], "form": form["form"], "office": form["office"],
                 "date": datetime.date.today().isoformat(), "to_check": result["pending"],
                 "fields": {f["id"]: {"label": f["label"], **answers[f["id"]]} for f in form["fields"]}}
        (args.out / "applications").mkdir(parents=True, exist_ok=True)
        (args.out / "applications" / f"{code}.json").write_text(
            json.dumps(saved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (args.out / "receipts").mkdir(parents=True, exist_ok=True)
        (args.out / "receipts" / f"{code}.txt").write_text(receipt(form, code, person["id"], result), encoding="utf-8")
        rows.append({"receipt": code, "applicant": person["id"],
                     **{f["label"]: shown(f, answers[f["id"]]) for f in form["fields"]},
                     "to_check": "; ".join(result["pending"])})
        add_row(args.out / "applications.csv", columns, rows[-1])  # saved one by one, so a later failure loses no form
        log.append({"applicant": person["id"], "receipt": code, "events": result["events"]})
        write_wav(args.out / "sessions" / f"{code}_{person['id']}.wav", result["session"])
        everything += result["session"] + bytes(RATE * 2)
        print(f"  -> receipt {code}, {len(result['pending'])} answer(s) for staff")
        ref += 1

    (args.out / "log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_wav(args.out / "all_sessions.wav", everything)
    staff = sum(len(r["to_check"].split("; ")) for r in rows if r["to_check"])
    print(f"Saved applications.csv, applications, receipts and sessions to {args.out}. {len(rows)} form(s), "
          f"{staff} answer(s) for staff. Billable characters: {voice.billable} ({voice.reused} sentence(s) reused). "
          f"Audio sent to Prisma: {stats['prisma_seconds']:.1f} s")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample applicants with Timbre 3")
    m.add_argument("--applicants", type=Path, default=HERE / "sample_applicants.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_applicants")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    f = sub.add_parser("fill", help="fill the form for every applicant: Timbre asks, Prisma hears, rules check")
    f.add_argument("--applicants", type=Path, default=HERE / "sample_applicants.json")
    f.add_argument("--audio", type=Path, default=HERE / "sample_applicants",
                   help="folder with APPLICANT_ID/turn_N.wav for every answer (16-bit mono, up to 30 s each)")
    f.add_argument("--form", type=Path, default=HERE / "pension_form.json")
    f.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_applicants", args.force)
        make_sample(args.applicants, args.out)
    else:
        fill(args)


if __name__ == "__main__":
    run(main)
