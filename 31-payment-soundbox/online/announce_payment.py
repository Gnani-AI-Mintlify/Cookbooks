"""Online payment soundbox: speak each UPI payment as one whole sentence with Timbre 3, the moment it arrives.

Announce the sample payments (about 340 billable characters):
    python3 announce_payment.py --payments payments.json --out out/online
Announce one amount:
    python3 announce_payment.py --amount 1250.50
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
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
# and a smaller file comes back faster over a shop's mobile connection.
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
SAY_KEYS = ("before", "rupee", "rupees", "and", "paise", "after", "after_one", "fallback")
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
    for key in ("voice", "language", "say"):
        if key not in shop:
            raise ValueError(f"{path.name} needs a '{key}' field.")
    check_voice(shop["voice"])
    if shop["language"] not in NUMBERS:
        raise ValueError(f"Add number words for {shop['language']} to NUMBERS first.")
    for key in SAY_KEYS:
        if not isinstance(shop["say"].get(key), str):
            raise ValueError(f"{path.name} has no '{key}' line in \"say\". Use \"\" to leave it out.")
    for key in ("rupee", "rupees", "after", "after_one", "fallback"):
        if not shop["say"][key].strip():
            raise ValueError(f"The '{key}' line in {path.name} can't be empty.")
    for text in shop["say"].values():
        check_tags(text)
    return shop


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
    return " ".join(x.strip() for x in parts if x.strip())


def rupees_label(paise: int) -> str:
    """₹12,050.50 in the Indian grouping, for the console."""
    rupees, p = divmod(paise, 100)
    s = str(rupees)
    head, tail = s[:-3], s[-3:]
    head = ",".join([head[max(0, i - 2):i] for i in range(len(head), 0, -2)][::-1]) if head else ""
    return f"₹{head + ',' if head else ''}{tail}.{p:02d}"


# ---------------------------------------------------------------------------
# Audio: trim and level each sentence, so every announcement sounds the same size
# ---------------------------------------------------------------------------
EDGE = 0.03  # silence kept at each end, so word endings aren't clipped
LEVEL = 3500  # every announcement is set to the same loudness
REPEAT_GAP = 0.8  # a short sentence never has this much silence inside it


def read_wav(path: Path) -> array:
    with wave.open(str(path), "rb") as w:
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


def tidy(samples: array) -> array:
    """Cut the quiet start and end (relative to the loudest moment), then set the loudness.

    Anything after REPEAT_GAP of silence is cut too: a request can come back with its words
    said twice, or with a faint noise long after the sentence ends.
    """
    win = RATE // 100
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]
    if not energy or max(energy) == 0:
        return samples
    loud = [k for k, e in enumerate(energy) if e > max(energy) * 0.004]  # about 24 dB below the peak
    end = loud[0]
    for k in loud[1:]:
        if k - end > REPEAT_GAP * 100:
            break
        end = k
    keep = int(EDGE * RATE)
    samples = samples[max(0, loud[0] * win - keep):min(len(samples), (end + 1) * win + keep)]
    voiced = [e for e in energy if e > max(energy) * 0.1]
    gain = min(LEVEL / (sum(voiced) / len(voiced)) ** 0.5, 30000 / (max(abs(s) for s in samples) or 1))
    return array("h", (max(-32767, min(32767, int(s * gain))) for s in samples))


# ---------------------------------------------------------------------------
# Speak: from the cache if this sentence was said before, otherwise live
# ---------------------------------------------------------------------------
class Speaker:
    def __init__(self, shop: dict, out: Path):
        self.shop, self.dir = shop, out / "cache"
        self.index_path = self.dir / "index.json"
        self.index = json.loads(self.index_path.read_text(encoding="utf-8")) if self.index_path.exists() else {}
        self.client = TimbreClient()
        self.billable, self.waits = 0, []

    def path_for(self, text: str) -> Path:
        key = f"{self.shop['voice']}|{self.shop['language']}|{text}"
        return self.dir / (hashlib.sha1(key.encode("utf-8")).hexdigest()[:16] + ".wav")

    def cached(self, text: str) -> Path | None:
        path = self.path_for(text)
        return path if self.index.get(path.name) == text and path.exists() else None

    def live(self, text: str) -> Path:
        path = self.path_for(text)
        start = time.monotonic()
        self.client.synthesize(text, voice=self.shop["voice"], language=self.shop["language"],
                               model=MODEL, audio_config=AUDIO, output_file=path)
        self.waits.append(time.monotonic() - start)  # how long the shop waits before the speaker can talk
        self.billable += len(text)
        write_wav(path, tidy(read_wav(path)))
        self.index[path.name] = text
        self.save()
        return path

    def save(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        self.index_path.write_text(json.dumps(self.index, ensure_ascii=False, indent=2), encoding="utf-8")


def is_outage(err: TimbreError) -> bool:
    """Network trouble or a busy service: play the fallback. A wrong key or bad request: stop."""
    return not str(err).startswith("Timbre API returned 4")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--shop", type=Path, default=HERE / "shop.json")
    parser.add_argument("--payments", type=Path, default=HERE / "payments.json")
    parser.add_argument("--amount", type=float, help="announce one amount instead of the payments file")
    parser.add_argument("--out", type=Path, default=HERE / "out/online")
    args = parser.parse_args()

    shop = load_shop(args.shop)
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

    speaker = Speaker(shop, args.out)
    fallback_text = shop["say"]["fallback"].strip()
    if not speaker.cached(fallback_text):  # made once, so there's always something to say if the network drops
        speaker.live(fallback_text)
        speaker.waits.pop()
        print(f"  Saved the fallback line: {fallback_text}")

    counts = {"live": 0, "cached": 0, "fallback": 0}
    for p in payments:
        text = sentence(p["paise"], shop)
        path, wait = speaker.cached(text), 0.0
        how = "cached"
        if path is None:
            try:
                path = speaker.live(text)
                how, wait = "live", speaker.waits[-1]
            except TimbreError as err:
                if not is_outage(err):
                    raise
                how, path, text = "fallback", speaker.cached(fallback_text), fallback_text
                print(f"  ({err})")
        counts[how] += 1
        dest = args.out / "announcements" / f"{p['id']}.wav"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
        with wave.open(str(dest)) as w:
            seconds = w.getnframes() / w.getframerate()
        print(f"  {p['id']:<6} {rupees_label(p['paise']):>15}  {how:<8} {wait:>4.2f}s wait  {seconds:>4.1f}s  {text}")

    average = sum(speaker.waits) / len(speaker.waits) if speaker.waits else 0.0
    print(f"Announced {len(payments)} payment(s): {counts['live']} live, {counts['cached']} cached, "
          f"{counts['fallback']} fallback. Average wait for a live one: {average:.2f} s. "
          f"Saved to {args.out / 'announcements'}. Billable characters: {speaker.billable}")


if __name__ == "__main__":
    run(main)
