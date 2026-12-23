"""Offline payment soundbox: render phrase clips and common sentences once, then announce any UPI amount with no internet.

Render everything once (Timbre 3, about 7,700 billable characters, about 9 minutes):
    python3 make_soundbox.py prerender --shop shop.json --out out/soundbox
Announce payments from those clips, with no network and no cost:
    python3 make_soundbox.py announce --payments payments.json --out out/soundbox
    python3 make_soundbox.py announce --amount 1250.50
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
import wave
from array import array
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

# A shop speaker is small and the shop is noisy: 16 kHz speech is clear on it,
# and the clip set stays small enough for a cheap device's memory.
RATE = 16000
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


def check_voice(voice: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


# ---------------------------------------------------------------------------
# Number words. Hindi has its own word for every number from 1 to 99.
# ---------------------------------------------------------------------------
NUMBERS = {
    "hi-IN": {
        "words": [
            "", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ",
            "दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस",
            "बीस", "इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस",
            "तीस", "इकतीस", "बत्तीस", "तैंतीस", "चौंतीस", "पैंतीस", "छत्तीस", "सैंतीस", "अड़तीस", "उनतालीस",
            "चालीस", "इकतालीस", "बयालीस", "तैंतालीस", "चवालीस", "पैंतालीस", "छियालीस", "सैंतालीस", "अड़तालीस", "उनचास",
            "पचास", "इक्यावन", "बावन", "तिरपन", "चौवन", "पचपन", "छप्पन", "सत्तावन", "अट्ठावन", "उनसठ",
            "साठ", "इकसठ", "बासठ", "तिरसठ", "चौंसठ", "पैंसठ", "छियासठ", "सड़सठ", "अड़सठ", "उनहत्तर",
            "सत्तर", "इकहत्तर", "बहत्तर", "तिहत्तर", "चौहत्तर", "पचहत्तर", "छिहत्तर", "सतहत्तर", "अठहत्तर", "उनासी",
            "अस्सी", "इक्यासी", "बयासी", "तिरासी", "चौरासी", "पचासी", "छियासी", "सत्तासी", "अट्ठासी", "नवासी",
            "नब्बे", "इक्यानवे", "बानवे", "तिरानवे", "चौरानवे", "पचानवे", "छियानवे", "सत्तानवे", "अट्ठानवे", "निन्यानवे",
        ],
        "hundred": "सौ",
        "thousand": "हज़ार",
        "lakh": "लाख",
    },
}
SAY_KEYS = ("before", "rupee", "rupees", "and", "paise", "after", "after_one")
MAX_PAISE = 99_99_999_99  # ₹99,99,999.99, the largest amount without "crore"


def to_paise(amount, where: str) -> int:
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise ValueError(f"{where}: \"amount\" must be a number without quotes or commas, like 1250 or 99.50.")
    paise = round(amount * 100)
    if abs(amount * 100 - paise) > 1e-6:
        raise ValueError(f"{where}: {amount} has more than two digits after the decimal point.")
    if not 1 <= paise <= MAX_PAISE:
        raise ValueError(f"{where}: the amount must be between 0.01 and 9999999.99 rupees.")
    return paise


def load_shop(path: Path) -> dict:
    shop = json.loads(path.read_text(encoding="utf-8"))
    for key in ("voice", "language", "say", "common"):
        if key not in shop:
            raise ValueError(f"{path.name} needs a '{key}' field.")
    check_voice(shop["voice"])
    if shop["language"] not in NUMBERS:
        raise ValueError(f"Add number words for {shop['language']} to NUMBERS first.")
    for key in SAY_KEYS:
        if not isinstance(shop["say"].get(key), str):
            raise ValueError(f"{path.name} has no '{key}' line in \"say\". Use \"\" to leave it out.")
    for key in ("rupee", "rupees", "after", "after_one"):
        if not shop["say"][key].strip():
            raise ValueError(f"The '{key}' line in {path.name} can't be empty.")
    if not isinstance(shop["common"], list):
        raise ValueError(f"\"common\" in {path.name} must be a list of amounts, like [10, 20, 50].")
    shop["common_paise"] = sorted({to_paise(a, f"{path.name} \"common\"") for a in shop["common"]})
    return shop


def phrase(*parts: str) -> str:
    return " ".join(p.strip() for p in parts if p.strip())


def sentence(paise: int, shop: dict) -> str:
    """The whole announcement as one sentence: 'यूपीआई से बारह हज़ार पचास रुपये और पचास पैसे प्राप्त हुए।'"""
    nums, say = NUMBERS[shop["language"]], shop["say"]
    rupees, p = divmod(paise, 100)
    parts = [say["before"]]
    if rupees:
        parts += number_words(rupees, nums) + [say["rupee"] if rupees == 1 else say["rupees"]]
        if p:
            parts.append(say["and"])
    if p:
        parts += [nums["words"][p], say["paise"]]
    parts.append(say["after_one"] if paise == 100 else say["after"])
    return phrase(*parts)


def number_words(n: int, nums: dict) -> list[str]:
    """1,25,050 -> ['एक', 'लाख', 'पच्चीस', 'हज़ार', 'पचास'], Indian style: lakh, thousand, hundred, rest."""
    w = nums["words"]
    lakh, thousand, hundred, rest = n // 100000, n // 1000 % 100, n // 100 % 10, n % 100
    out = []
    for count, scale in ((lakh, "lakh"), (thousand, "thousand"), (hundred, "hundred")):
        if count:
            out += [w[count], nums[scale]]
    if rest:
        out.append(w[rest])
    return out


# ---------------------------------------------------------------------------
# Phrase clips. A number is never recorded alone: it carries its scale word
# ("बारह हज़ार"), or the words that follow it to the end ("पचास रुपये प्राप्त हुए।"),
# so each clip is spoken in the position it is played in.
# ---------------------------------------------------------------------------
def clip_texts(shop: dict) -> dict[str, str]:
    """Every clip the soundbox needs: {clip_id: text}."""
    nums, say = NUMBERS[shop["language"]], shop["say"]
    w = nums["words"]
    texts = {"before": say["before"].strip()} if say["before"].strip() else {}
    for n in range(1, 100):
        texts[f"L{n}"] = phrase(w[n], nums["lakh"])
        texts[f"T{n}"] = phrase(w[n], nums["thousand"])
        if n < 10:
            texts[f"H{n}"] = phrase(w[n], nums["hundred"])
        texts[f"R{n}"] = phrase(w[n], say["rupees"], say["after"])  # the amount ends here
        texts[f"RA{n}"] = phrase(w[n], say["rupees"], say["and"])  # paise follow
        texts[f"P{n}"] = phrase(w[n], say["paise"], say["after"])
    texts["one_end"] = phrase(w[1], say["rupee"], say["after_one"])  # exactly ₹1
    texts["one_and"] = phrase(w[1], say["rupee"], say["and"])  # ₹1 and some paise
    texts["rupees_end"] = phrase(say["rupees"], say["after"])  # after "दो सौ", "एक लाख" ...
    texts["rupees_and"] = phrase(say["rupees"], say["and"])
    for paise in shop["common_paise"]:
        texts[f"whole_{paise}"] = sentence(paise, shop)
    for text in texts.values():
        check_tags(text)
    return texts


def stitched(paise: int, has: set[str]) -> list[str]:
    """Clip ids for one announcement built from phrases, in order."""
    rupees, p = divmod(paise, 100)
    ids = ["before"] if "before" in has else []
    if rupees:
        lakh, thousand, hundred, rest = rupees // 100000, rupees // 1000 % 100, rupees // 100 % 10, rupees % 100
        ids += [f"L{lakh}"] * bool(lakh) + [f"T{thousand}"] * bool(thousand) + [f"H{hundred}"] * bool(hundred)
        if rupees == 1:
            ids.append("one_and" if p else "one_end")
        elif rest:
            ids.append(f"RA{rest}" if p else f"R{rest}")
        else:
            ids.append("rupees_and" if p else "rupees_end")
    if p:
        ids.append(f"P{p}")
    return ids


def rupees_label(paise: int) -> str:
    """₹12,050.50 in the Indian grouping, for the console."""
    rupees, p = divmod(paise, 100)
    s = str(rupees)
    head, tail = s[:-3], s[-3:]
    head = ",".join([head[max(0, i - 2):i] for i in range(len(head), 0, -2)][::-1]) if head else ""
    return f"₹{head + ',' if head else ''}{tail}.{p:02d}"


# ---------------------------------------------------------------------------
# Audio: trim, level and join
# ---------------------------------------------------------------------------
PAUSE = 0.25  # after "यूपीआई से", so the amount stands out
XFADE = 0.015  # crossfade between phrases inside the amount, so the joins don't click or gap
EDGE = 0.03  # silence kept at each end of a trimmed clip, so word endings aren't clipped
REPEAT_GAP = 0.8  # a phrase never has this much silence inside it
LEVEL = 3500  # every clip is set to the same loudness, so phrases match when joined


def read_wav(path: Path) -> array:
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1 or w.getframerate() != RATE:
            raise ValueError(f"{path.name} is not 16-bit mono {RATE} Hz. Run prerender again.")
        samples = array("h")
        samples.frombytes(w.readframes(w.getnframes()))
    return samples


def write_wav(path: Path, samples: array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples.tobytes())


def energies(samples: array) -> list[float]:
    win = RATE // 100  # 10 ms windows
    return [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]


def trim(samples: array) -> tuple[array, bool]:
    """Keep just the speech: cut the quiet start and end, and anything after a long gap.

    A short request can come back with its words said twice, about 1.5 s apart, so speech
    after REPEAT_GAP of silence is dropped. Returns (samples, True if loud speech was dropped).
    "Quiet" is relative to the clip's own loudest moment, so soft breath at the end goes too.
    """
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples, False
    floor = max(energy) * 0.004  # about 24 dB below the peak
    loud = [k for k, e in enumerate(energy) if e > floor]
    end, gap_limit = loud[0], int(REPEAT_GAP * 100)
    for k in loud[1:]:
        if k - end > gap_limit:
            break
        end = k
    win, keep = RATE // 100, int(EDGE * RATE)
    dropped = energy[end + 1:]
    repeated = bool(dropped) and max(dropped) > max(energy) * 0.25  # speech, not a faint breath
    return samples[max(0, loud[0] * win - keep):min(len(samples), (end + 1) * win + keep)], repeated


def level(samples: array) -> array:
    """Scale to LEVEL, measured on the voiced part only, without clipping."""
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples
    voiced = [e for e in energy if e > max(energy) * 0.1]
    gain = LEVEL / (sum(voiced) / len(voiced)) ** 0.5
    gain = min(gain, 30000 / (max(abs(s) for s in samples) or 1))
    return array("h", (max(-32767, min(32767, int(s * gain))) for s in samples))


def crossfade(a: array, b: array) -> array:
    n = min(int(XFADE * RATE), len(a), len(b))
    mid = array("h", (int(a[len(a) - n + i] * (1 - i / n) + b[i] * (i / n)) for i in range(n)))
    return a[:len(a) - n] + mid + b[n:]


def silence(seconds: float) -> array:
    return array("h", bytes(2 * int(seconds * RATE)))


# ---------------------------------------------------------------------------
# prerender: one Timbre request per clip, skipping clips that haven't changed
# ---------------------------------------------------------------------------
NET_TRIES = 4  # a 9-minute run can meet a dropped connection; wait and send the same clip again


def synthesize_patiently(client: TimbreClient, text: str, shop: dict, path: Path) -> None:
    for attempt in range(1, NET_TRIES + 1):
        try:
            client.synthesize(text, voice=shop["voice"], language=shop["language"], model=MODEL,
                              audio_config=AUDIO, output_file=path)
            return
        except TimbreError as err:
            if not str(err).startswith("Could not reach") or attempt == NET_TRIES:
                raise
            print(f"  Retrying ({attempt} of {NET_TRIES - 1}): the connection dropped. "
                  f"Sending the same clip again in {5 * attempt}s.")
            time.sleep(5 * attempt)
def prerender(args) -> None:
    shop = load_shop(args.shop)
    texts = clip_texts(shop)
    clips_dir = args.out / "clips"
    manifest_path = args.out / "manifest.json"
    old = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    same_voice = old.get("voice") == shop["voice"] and old.get("language") == shop["language"]
    manifest = {"voice": shop["voice"], "language": shop["language"], "sample_rate": RATE, "clips": {}}
    todo = [c for c, t in texts.items()
            if not (same_voice and old.get("clips", {}).get(c, {}).get("text") == t and (clips_dir / f"{c}.wav").exists())]
    if todo:
        minutes = len(todo) * 1.05 / 60
        print(f"Making {len(todo)} clip(s), about {sum(len(texts[c]) for c in todo)} characters. "
              f"This takes about {max(1, round(minutes))} minute(s).")

    for clip_id in texts:
        if clip_id not in todo:
            manifest["clips"][clip_id] = old["clips"][clip_id]  # unchanged: keep it, pay nothing

    client = TimbreClient()
    billable, repeats, last = 0, 0, 0.0
    for clip_id in todo:
        text, path = texts[clip_id], clips_dir / f"{clip_id}.wav"
        for attempt in (1, 2):  # a clip said twice is made once more before falling back to a cut
            wait = last + 1.05 - time.monotonic()  # Timbre takes 60 requests a minute per key
            if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
                time.sleep(wait)
            last = time.monotonic()
            synthesize_patiently(client, text, shop, path)
            billable += len(text)
            samples, repeated = trim(read_wav(path))
            if not repeated:
                break
        note = ("   (said twice; made again)" if attempt == 2 and not repeated
                else "   (said twice again; kept the first)" if repeated else "")
        repeats += attempt == 2
        samples = level(samples)
        write_wav(path, samples)  # saved trimmed and levelled, so a device can play the clips as they are
        seconds = len(samples) / RATE
        manifest["clips"][clip_id] = {"file": f"clips/{path.name}", "text": text, "seconds": round(seconds, 2)}
        # Saved after every clip, so if the run stops, running it again picks up where it left off.
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  {clip_id:<12} {seconds:>4.2f}s  {text}{note}")

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    mb = sum((clips_dir / f"{c}.wav").stat().st_size for c in manifest["clips"]) / 1024 / 1024
    print(f"Saved {len(manifest['clips'])} clips ({mb:.1f} MB) and manifest.json to {args.out}. "
          f"Made {len(todo)}, kept {len(texts) - len(todo)} unchanged, made {repeats} again. "
          f"Billable characters: {billable}")


# ---------------------------------------------------------------------------
# announce: offline, from the clips only
# ---------------------------------------------------------------------------
def announce(args) -> None:
    manifest_path = args.out / "manifest.json"
    if not manifest_path.exists():
        raise ValueError(f"No clips in {args.out}. Run prerender first.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    shop = load_shop(args.shop)
    stale = [c for c, t in clip_texts(shop).items() if manifest["clips"].get(c, {}).get("text") != t]
    if stale or manifest.get("voice") != shop["voice"]:
        raise ValueError(f"{args.shop.name} has changed since the clips were made "
                         f"({', '.join(stale[:5]) or 'voice'}). Run prerender again.")

    if args.amount is not None:
        label = f"{args.amount:.2f}".rstrip("0").rstrip(".")
        payments = [{"id": "amount_" + label.replace(".", "_"), "amount": args.amount}]
    else:
        payments = json.loads(args.payments.read_text(encoding="utf-8"))["payments"]
    seen = set()
    for p in payments:
        if p["id"] in seen:
            raise ValueError(f"Two payments have the id {p['id']!r}. Give every payment a different id.")
        seen.add(p["id"])
        p["paise"] = to_paise(p["amount"], f"Payment {p['id']}")

    has = set(manifest["clips"])
    out_dir = args.out / "announcements"
    counts = {"whole": 0, "stitched": 0}
    for p in payments:
        whole = f"whole_{p['paise']}"
        if whole in has:
            how, audio = "whole", read_wav(args.out / manifest["clips"][whole]["file"])
        else:
            how, ids = "stitched", stitched(p["paise"], has)
            audio = read_wav(args.out / manifest["clips"][ids[0]]["file"])
            for i, clip_id in enumerate(ids[1:], start=1):
                clip = read_wav(args.out / manifest["clips"][clip_id]["file"])
                audio = audio + silence(PAUSE) + clip if ids[i - 1] == "before" else crossfade(audio, clip)
        counts[how] += 1
        write_wav(out_dir / f"{p['id']}.wav", audio)
        print(f"  {p['id']:<6} {rupees_label(p['paise']):>15}  {how:<8}  {len(audio) / RATE:>4.1f}s  "
              f"{sentence(p['paise'], shop)}")
    print(f"Saved {len(payments)} announcement(s) to {out_dir}: {counts['whole']} whole, {counts['stitched']} stitched. "
          "No requests sent, nothing billed.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("prerender", help="render every clip once with Timbre 3 (paid)")
    r.add_argument("--shop", type=Path, default=HERE / "shop.json")
    r.add_argument("--out", type=Path, default=HERE / "out/soundbox")
    a = sub.add_parser("announce", help="build announcements from the clips (offline, free)")
    a.add_argument("--shop", type=Path, default=HERE / "shop.json")
    a.add_argument("--payments", type=Path, default=HERE / "payments.json")
    a.add_argument("--amount", type=float, help="announce one amount instead of the payments file")
    a.add_argument("--out", type=Path, default=HERE / "out/soundbox")
    args = parser.parse_args()
    if args.command == "prerender":
        prerender(args)
    else:
        announce(args)


if __name__ == "__main__":
    run(main)
