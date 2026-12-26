"""Sort bank complaints into the RBI Ombudsman form's categories, show Evon's reasoning, and draft replies.

Usage:
    python3 triage_complaints.py                      # the sample complaints, with Evon
    python3 triage_complaints.py --no-llm             # replay the saved sample answers, free
    python3 triage_complaints.py --only TB-1044       # one complaint

Nothing is ever sent to a customer. The program writes a review pack for a person to read.
"""

from __future__ import annotations

import argparse
import csv
import difflib
import hashlib
import json
import os
import re
import sys
import time
from datetime import date, datetime, timedelta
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

TRIES = 4  # one Evon request plus up to 3 retries when it is busy
LAST_EVON = [float("-inf")]  # when the last Evon request started
MAX_TOKENS = 4000  # the most Evon may write for one request, thinking included
INPUT_RATE, OUTPUT_RATE = 14, 55  # rupees per 1 million Evon tokens, from app.gnani.ai

# Words a draft reply may not contain, because they can read as a promise. Checked in the reply
# and in its English version. Parts of words are enough: "refund" also catches "refunded".
PROMISE_WORDS = {
    "en-IN": ["refund", "compensat", "guarantee", "reimburse", "will be credited", "will be returned",
              "will be reversed", "will return your money", "will waive", "will cancel"],
    "hi-IN": ["रिफंड", "मुआवज", "गारंटी", "पैसे वापस", "पैसा वापस", "राशि वापस", "लौटा"],
    "ta-IN": ["இழப்பீடு", "உத்தரவாத", "திருப்பித் தர", "திரும்பப் பெற", "திரும்பக் கிடை", "ரீஃபண்ட்"],
    "mr-IN": ["रिफंड", "परतावा", "भरपाई", "हमी दे", "हमी आहे", "पैसे परत", "रक्कम परत"],
    "bn-IN": ["রিফান্ড", "ক্ষতিপূরণ", "গ্যারান্টি", "টাকা ফেরত", "ফেরত দেওয়া", "ফেরত পাবেন"],
}

# Words that show Evon has copied the customer ("I cannot enter") instead of speaking to them ("you cannot enter").
CUSTOMER_VOICE = {
    "en-IN": ["I", "my", "me"], "hi-IN": ["मैं", "मैंने", "मेरा", "मेरी", "मेरे", "मुझे"],
    "ta-IN": ["நான்", "எனக்கு", "என்", "என்னை", "எனது"], "mr-IN": ["मी", "मला", "माझा", "माझी", "माझे", "माझ्या"],
    "bn-IN": ["আমি", "আমার", "আমাকে"],
}

# The letters each language is written in, to catch a reply in the wrong language.
SCRIPTS = {"en": "a-zA-Z", "hi": "\u0900-\u097f", "mr": "\u0900-\u097f", "bn": "\u0980-\u09ff",
           "pa": "\u0a00-\u0a7f", "gu": "\u0a80-\u0aff", "or": "\u0b00-\u0b7f", "ta": "\u0b80-\u0bff",
           "te": "\u0c00-\u0c7f", "kn": "\u0c80-\u0cff", "ml": "\u0d00-\u0d7f"}

CATEGORIES_TEXT = """Categories (number: name on the RBI form [our hint]):
{categories}

Choose by the main problem the customer wants fixed. 0 means no category fits."""

# First read, with thinking: only the category and the reason, so the thinking stays on that one question.
THINK_PROMPT = """You sort customer complaints at a bank in India. A person checks your answer.

""" + CATEGORIES_TEXT + """

Compare the closest categories in a few lines, decide once, and stop. Answer with one JSON object. Write "why" in English, whatever language the complaint is in:
{{"why": "one or two short sentences: why this category fits best, and what the closest other one misses", "category": number}}"""

# Second read, without thinking and without seeing the first: its own category, and the facts.
FACTS_PROMPT = """You read customer complaints at a bank in India and note the facts. A person checks your answer.

""" + CATEGORIES_TEXT + """

Flags (only when the customer says it clearly):
{flags}

The complaint's sentences are numbered. Answer with one JSON object, in English:
{{"summary": "the complaint in one short sentence",
 "category": the number of the best category,
 "second": the number of the next closest category, or 0,
 "evidence": the number of the sentence that best shows the main problem,
 "urgent": "money_leaving" if someone may be taking money from the account right now, "cannot_pay" if the customer says they lack money for food, medicine or rent, otherwise "no",
 "flags": [flag ids, or empty]}}"""

REPLY_PROMPT = """You write one sentence of a bank's reply to a customer who complained. The rest of the reply is fixed text. A person checks it all.

The main problem: {summary}

Write one polite sentence in simple, everyday {language}, in that language's own script. The bank is speaking to the customer, so turn the complaint around: the customer's "I" and "my" become "you" and "your". Say the main problem, with the details they gave. If it happened to a relative, say so.

Copy the form of this example, including its "you have told us", but take every fact from this customer's complaint and none from the example: {example}

Rules: only say what the customer said, as something they told us. Promise nothing. Do not mention refund, compensation or returning money. No apology and no greeting: those are added later.

Answer with one JSON object with two text values: {{"reply": "the sentence in {language}", "english": "the same sentence in English"}}"""

URGENT_WORDS = {"no": "no", "money_leaving": "YES, money may be leaving", "cannot_pay": "YES, cannot pay for basics"}
FRAME_LINES = ("opening", "sorry", "example", "told_us", "recorded", *URGENT_WORDS, "closing")  # the fixed lines each language needs in reply_frame.json


# ---------------------------------------------------------------------------
# Evon
# ---------------------------------------------------------------------------

def is_gnani(host: str) -> bool:
    return any(host == d or host.endswith("." + d) for d in ("vachana.ai", "gnani.ai"))


def llm_host() -> str:
    from urllib.parse import urlparse

    return urlparse(os.getenv("LLM_BASE_URL", "").strip()).hostname or ""


def llm_api_key() -> str:
    """LLM_API_KEY if set. Otherwise your Gnani key, but only for a Gnani endpoint, so it never goes to another provider."""
    if key := os.getenv("LLM_API_KEY", "").strip():
        return key
    host = llm_host()
    if host in ("localhost", "127.0.0.1", "::1"):
        return "not-needed"  # a local server such as Ollama takes no key
    if host and not is_gnani(host):
        raise ValueError(f"Set LLM_API_KEY in your .env file to your key for {host}. "
                         "The Gnani key is only sent to Gnani's own endpoint.")
    key = os.getenv("GNANI_API_KEY", "").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file, or pass --no-llm.")
    if not key.startswith("vach_") or any(c.isspace() for c in key):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    return key


def thinking_off() -> dict:
    """Evon thinks before it answers unless this is sent, so leaving it out is what switches thinking on. Other LLMs
    may reject reasoning_effort: set LLM_REASONING_EFFORT= (empty) in .env to leave it out."""
    effort = os.getenv("LLM_REASONING_EFFORT", "none").strip()
    return {"reasoning_effort": effort} if effort else {}


def ask_evon(llm, usage: dict, messages: list[dict], **options) -> tuple[str, str]:
    """One Evon request, retried when it is busy. Returns (answer, reasoning)."""
    import openai

    for attempt in range(1, TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                max_tokens=MAX_TOKENS,  # too low, and thinking uses it all up and the answer comes back empty
                response_format={"type": "json_object"},
                messages=messages,
                **options,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {TRIES} tries. Try again in a minute. "
                                 "If it keeps happening, you may have used up today's tokens.") from None
            print(f"  Retrying ({attempt} of {TRIES - 1}): Evon is busy")
            time.sleep(3 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["input"] += getattr(response.usage, "prompt_tokens", 0) or 0
    usage["output"] += getattr(response.usage, "completion_tokens", 0) or 0
    message = response.choices[0].message
    # The reasoning comes back in its own field, next to the answer. It is not a standard OpenAI field.
    return message.content or "", (getattr(message, "reasoning", None) or "").strip()


def parse_json(text: str) -> dict:
    """Evon's JSON, even with a code fence or a lead-in line around it."""
    match = re.search(r"\{.*\}", text, re.S)
    data = json.loads(match.group(0)) if match else None
    if not isinstance(data, dict):
        raise ValueError("no JSON object")
    return data


def ask_until_ok(llm, usage: dict, messages: list[dict], check, **options) -> tuple[dict, str, str]:
    """Ask, check the answer, and ask once more saying what to fix. Returns (answer, reasoning, problem)."""
    answer, reasoning, problem = {}, "", ""
    for attempt in (1, 2):
        content, reasoning = ask_evon(llm, usage, messages, **options)
        try:
            answer = parse_json(content)
            problem = check(answer)
        except ValueError:
            answer, problem = {}, "the answer was not one JSON object"
        if not problem or attempt == 2:
            break
        print(f"  Asked again: {problem}")
        messages = messages + [{"role": "assistant", "content": content or "{}"},
                               {"role": "user", "content": f"Problem: {problem}. Send the whole corrected JSON object."}]
    return answer, reasoning, problem


# ---------------------------------------------------------------------------
# Checks: the program, not Evon, decides whether an answer can be used
# ---------------------------------------------------------------------------

def sentences(text: str) -> list[str]:
    """Evon points to a sentence by number and the program quotes it, so the customer's words are always exact."""
    return [s for s in re.split(r"(?<=[.।?!])\s+", text.strip()) if s]


def numbers(text: str) -> set[int]:
    """Every number in the text. 24500, 24,500 and ২৪৫০০ count as the same number."""
    return {int(n) for n in re.findall(r"\d+", re.sub(r"(?<=\d),(?=\d)", "", text))}


def check_category(answer: dict, rules: dict) -> str:
    """Why the first read can't be used, or '' if it is fine."""
    if type(answer.get("category")) is not int or answer["category"] not in {c["id"] for c in rules["categories"]} | {0}:
        return "category must be a number from the list, or 0"
    return "" if isinstance(answer.get("why"), str) and answer["why"].strip() else "why is empty"


def check_facts(answer: dict, text: str, rules: dict) -> str:
    """Why the second read can't be used, or '' if it is fine."""
    ids = {c["id"] for c in rules["categories"]} | {0}
    for field in ("category", "second"):
        if type(answer.get(field)) is not int or answer[field] not in ids:
            return f"{field} must be a number from the list, or 0"
    if not isinstance(answer.get("summary"), str) or not answer["summary"].strip():
        return "summary is empty"
    if type(answer.get("evidence")) is not int or not 1 <= answer["evidence"] <= len(sentences(text)):
        return "evidence must be the number of one sentence in the complaint"
    if answer.get("urgent") not in URGENT_WORDS:
        return f"urgent must be one of: {', '.join(URGENT_WORDS)}"
    known = {f["id"] for f in rules["flags"]}
    if not isinstance(answer.get("flags"), list) or not all(isinstance(f, str) and f in known for f in answer["flags"]):
        return f"flags must be a list with only these: {', '.join(sorted(known))}"
    return ""


def check_reply(answer: dict, text: str, language: str, frames: dict) -> str:
    """Why a draft reply needs fixing, or '' if it passes. Passing is not approval: a person still reads it."""
    reply, english = answer.get("reply"), answer.get("english")
    if not all(isinstance(t, str) and t.strip() for t in (reply, english)):
        return "was not one piece of text in each language"
    for body, words in ((reply, PROMISE_WORDS.get(language, [])), (english, PROMISE_WORDS["en-IN"])):
        found = [w for w in words if w in body.lower()]
        if found:
            return f"may read as a promise: '{found[0]}'"
    for body, code in ((reply, language), (english, "en-IN")):  # Evon can send the example back as if it were the answer
        if difflib.SequenceMatcher(None, body.strip(), frames[code]["example"], autojunk=False).ratio() > 0.75:
            return "repeats the example instead of this customer's problem"
    for body, words in ((reply, CUSTOMER_VOICE.get(language, [])), (english, CUSTOMER_VOICE["en-IN"])):
        found = [w for w in re.split(r"[\s,.;:।?!'’\"]+", body) if w in words]
        if found:
            return f"speaks as the customer ('{found[0]}'), not to the customer"
    if "the customer" in english.lower():  # Evon can repeat its instructions here instead of translating the reply
        return "has an English version that is not a translation of the reply"
    new = sorted((numbers(reply) | numbers(english)) - numbers(text))
    if new:
        return f"has a number that is not in the complaint: {', '.join(map(str, new))}"
    letters = [c for c in reply if c.isalpha()]
    script = SCRIPTS.get(language.split("-")[0])
    if script and len(re.findall(f"[{script}]", "".join(letters))) < 0.8 * len(letters):
        return f"is not written in the script of {language}"
    return ""


def said_words(flag: dict, text: str) -> list[str]:
    """Which of a flag's words are in the complaint. English words must match whole, so 'courteous' is not 'court'."""
    ends = lambda w: r"(?!\w)" if w.isascii() else ""  # Indian-language words take endings, so only their start must match
    return [w for w in flag["our_words"] if re.search(r"(?<!\w)" + re.escape(w) + ends(w), text, re.I)]


# "OTP 482913", "मेरा पिन 4829 है", but not "OTP के बाद 24500 रुपये"
SECRET_RE = re.compile(r"((?:\b(?:otp|pin|mpin|cvv)\b|ओटीपी|पिन|सीवीवी|ওটিপি|পিন|ஓடிபி|பின்)(?:[\s:,-]|is\b|was\b|number\b|no\.|code\b|नंबर|है|था){1,8})"
                       r"\d{3,8}(?![\d,.]*\d)(?!\s*(?:रुप|रूप|rs\b|rupee|/-|₹|টাকা|ரூபா))", re.I)


def mask(text: str) -> str:
    """Hide account, card and phone numbers (9 digits or more, spaces and hyphens allowed), email addresses, UPI IDs, PANs, OTPs and PINs."""
    text = re.sub(r"\S+@\S+\.\w+", "[email hidden]", text)
    text = re.sub(r"(?<![\w@])[\w.+-]{2,}@[A-Za-z][A-Za-z0-9]+(?![\w@])", "[UPI ID hidden]", text)  # a UPI ID, such as ramesh@okaxis
    text = re.sub(r"\b[A-Za-z]{5}\d{4}[A-Za-z]\b", "[PAN hidden]", text)
    text = SECRET_RE.sub(lambda m: f"{m[1]}[code hidden]", text)
    return re.sub(r"\d(?:[ -]?\d){8,}", "[number hidden]", text)


# ---------------------------------------------------------------------------
# Dates: worked out here, never by Evon
# ---------------------------------------------------------------------------

def day(value: str, where: str) -> date:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"{where} must be a date like 2026-12-22, not {value!r}.") from None


def nice(d: date) -> str:
    return f"{d.day} {d:%b %Y}"


def work_out_dates(item: dict, clock: dict, today: date) -> dict:
    """When a customer may go to the Ombudsman, clauses 10(1)(f) and (g). The scheme sets no reply date for the bank."""
    received = day(item["received_on"], f"{item['id']}: received_on")
    # "Whichever is higher": a longer limit from RBI, NPCI or a card network counts only if a person has entered it.
    days = item.get("longer_limit_days", clock["no_reply_days"])
    if type(days) is not int or days < clock["no_reply_days"]:
        raise ValueError(f"{item['id']}: longer_limit_days must be a whole number of at least {clock['no_reply_days']}.")
    ends = received + timedelta(days=days)
    replied = day(item["replied_on"], f"{item['id']}: replied_on") if item.get("replied_on") else None
    if received > today or (replied and not received <= replied <= today):
        raise ValueError(f"{item['id']}: received_on, replied_on and as_of are not in order. Check the dates.")
    left = (ends - today).days
    status = "replied" if replied else f"day {days} PASSED" if left < 0 else f"{left} of {days} left"
    last = max(ends, replied or ends) + timedelta(days=clock["ombudsman_window_days"])
    return {"received_on": received.isoformat(), "limit_days": days, "limit_entered_by_hand": "longer_limit_days" in item,
            "no_reply_until": ends.isoformat(), "status": status, "ombudsman_last_day": last.isoformat()}


# ---------------------------------------------------------------------------
# Input files
# ---------------------------------------------------------------------------

def read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} is not valid JSON: {err}") from None
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8 text. Save it again and choose UTF-8.") from None
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}.")
    return data


def load_inputs(args) -> tuple[dict, dict, dict, date]:
    rules, frames, data = read_json(args.categories), read_json(args.frame), read_json(args.complaints)
    ids = [c["id"] for c in rules["categories"]]
    if not ids or len(set(ids)) != len(ids) or any(type(i) is not int or i < 1 for i in ids):
        raise ValueError(f"{args.categories.name}: every category needs its own whole number as id, starting from 1.")
    for c in rules["categories"]:
        c["name"], c["our_hint"]
    for f in rules["flags"]:
        f["id"], f["clause"], f["rbi_words"], f["our_meaning"]
    for field in ("scheme", "url", "read_on"):
        rules["source"][field]
    for field in ("no_reply_days", "ombudsman_window_days"):
        if type(rules["clock"][field]) is not int or rules["clock"][field] < 1:
            raise ValueError(f"{args.categories.name}: {field} must be a whole number of days.")

    if "en-IN" not in frames:
        raise ValueError(f"{args.frame.name}: keep en-IN. The English version for the reviewer uses it.")
    today = day(data["as_of"], "as_of") if data.get("as_of") else date.today()
    seen = set()
    if not data["complaints"]:
        raise ValueError(f"{args.complaints.name} has no complaints in it.")
    for item in data["complaints"]:
        if item["id"] in seen:
            raise ValueError(f"Two complaints have the id {item['id']}. Give each its own id.")
        seen.add(item["id"])
        if not item["text"].strip():
            raise ValueError(f"{item['id']}: text is empty.")
        item["name"]
        if item["language"] not in frames or item["language"].startswith("_"):
            known = ", ".join(k for k in frames if not k.startswith("_"))
            raise ValueError(f"{item['id']}: language {item['language']} is not in {args.frame.name}. "
                             f"Use one of: {known}, or add it there.")
        frame = frames[item["language"]]
        try:
            frame["language"], "".join(frame[line] for line in FRAME_LINES).format(name="", id="", bank=""), frame["told_us_words"][0]
        except (ValueError, IndexError, KeyError):
            raise ValueError(f"{args.frame.name}: {item['language']} needs language, {', '.join(FRAME_LINES)} and told_us_words, "
                             "and may only use {name}, {id} and {bank}.") from None
        work_out_dates(item, rules["clock"], today)
    if args.only:
        unknown = [i for i in args.only if i not in seen]
        if unknown:
            raise ValueError(f"No complaint has the id {', '.join(unknown)}. Use one of: {', '.join(sorted(seen))}.")
    return rules, frames, data, today


# ---------------------------------------------------------------------------
# One complaint
# ---------------------------------------------------------------------------

def prompt_lists(rules: dict) -> dict:
    return {"categories": "\n".join(f"{c['id']}: {c['name']} [{c['our_hint']}]" for c in rules["categories"]),
            "flags": "\n".join(f"{f['id']}: {f['our_meaning']}" for f in rules["flags"])}


def question_id(item: dict, rules: dict, frames: dict) -> str:
    """Changes when anything Evon is told changes: the complaint, the categories, the prompts or the model."""
    frame = frames[item["language"]]
    told = [mask(item["text"]), prompt_lists(rules), frame["language"], frame["example"], THINK_PROMPT, FACTS_PROMPT,
            REPLY_PROMPT, os.getenv("LLM_MODEL", "").strip()]
    return hashlib.sha256(json.dumps(told, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def still_good(answer: dict | None, item: dict, rules: dict, frames: dict) -> bool:
    """True if a saved answer is for this exact complaint and these exact instructions. An answer saved by an older
    version of this program has no asked_with, so nobody can tell what Evon was told: ask again."""
    return bool(answer) and answer.get("text") == mask(item["text"]) and answer.get("asked_with") == question_id(item, rules, frames)


def ask_about(llm, usage: dict, item: dict, text: str, rules: dict, frames: dict) -> dict:
    """Three Evon requests: a category with thinking, a second read without it, and one sentence for the reply."""
    lists = prompt_lists(rules)
    numbered = "\n".join(f"[{n}] {s}" for n, s in enumerate(sentences(text), start=1))
    ask = lambda prompt, body: [{"role": "system", "content": prompt}, {"role": "user", "content": body}]
    first, reasoning, _ = ask_until_ok(llm, usage, ask(THINK_PROMPT.format(**lists), text),
                                       lambda a: check_category(a, rules), temperature=0)
    facts, _, _ = ask_until_ok(llm, usage, ask(FACTS_PROMPT.format(**lists), numbered),
                               lambda a: check_facts(a, text, rules), temperature=0, **thinking_off())
    frame = frames[item["language"]]
    system = REPLY_PROMPT.format(language=frame["language"], example=frame["example"],
                                 summary=facts.get("summary") or "see the complaint")
    reply, _, _ = ask_until_ok(llm, usage, ask(system, text), lambda a: check_reply(a, text, item["language"], frames),
                               temperature=0.2, **thinking_off())
    return {"text": text, "first_read": first, "second_read": facts, "reasoning": reasoning, "reply": reply}


def whole_reply(frame: dict, evon_lines, urgent: str, fill: dict) -> str:
    """Evon's sentence between the fixed lines. Which fixed line follows depends on the urgency."""
    middle = evon_lines.strip() if isinstance(evon_lines, str) else ""
    if middle and not any(word in middle for word in frame["told_us_words"]):
        # The sentence must report what the customer said, never state it as a fact the bank accepts.
        middle = frame["told_us"] + (middle[0].lower() + middle[1:] if middle.startswith("You") else middle)
    fixed = {line: frame[line].format(**fill) for line in ("opening", "sorry", "recorded", urgent, "closing")}
    return "\n\n".join((fixed["opening"], f"{fixed['sorry']} {middle}".strip(), f"{fixed['recorded']} {fixed[urgent]}", fixed["closing"]))


def build_result(item: dict, saved: dict, rules: dict, frames: dict, bank: str, today: date) -> dict:
    """Everything the reviewer sees. Evon's answers are checked again here, so a replayed file gets the same checks."""
    text, first, facts, reply = mask(item["text"]), saved["first_read"], saved["second_read"], saved["reply"]
    names = {c["id"]: c["name"] for c in rules["categories"]}
    notes = []
    if problem := check_category(first, rules):
        notes.append(f"Evon gave no usable category ({problem}). Choose one yourself.")
        first = {}
    if problem := check_facts(facts, text, rules):
        notes.append(f"The second read could not be used ({problem}). Check yourself whether this is urgent, and look for flags.")
        facts = {}
    category = first.get("category", 0)
    if first and not category:
        notes.append("Evon found no category that fits. Choose one yourself.")
    # Two separate reads are compared, because Evon calls itself sure even when a complaint could go either way.
    agree = "" if not first or not facts else "agree" if facts["category"] == category else "DIFFER"
    if agree == "DIFFER":
        notes.append(f"The two reads differ: {category}. {names.get(category, 'none')}, or {facts['category']}. "
                     f"{names.get(facts['category'], 'none')}. Decide between them.")
    other = facts.get("category") if agree == "DIFFER" else facts.get("second")
    dates = work_out_dates(item, rules["clock"], today)
    if category in rules["clock"]["ask_about_longer_limit"] and not dates["limit_entered_by_hand"]:
        notes.append(f"A limit longer than {dates['limit_days']} days may apply (clause 10(1)(f)). "
                     "If Compliance says so, add longer_limit_days to this complaint.")
    flags = []
    for f in rules["flags"]:
        # A flag with a word list is decided by those words alone: Evon both misses and invents these two.
        words = said_words(f, text) if f.get("our_words") else []
        if words or (not f.get("our_words") and f["id"] in facts.get("flags", [])):
            flags.append(f["id"])
            notes.append(f"Possible '{f['id']}' point, clause {f['clause']}: \"{f['rbi_words']}\"."
                         + (f" The complaint says: {', '.join(words)}." if words else ""))
    problem = check_reply(reply, text, item["language"], frames)
    if problem:
        notes.append(f"Evon's sentence for the reply was left out, because it {problem}. Add your own.")
        reply = {}
    urgent = facts.get("urgent", "no")
    fill = {"name": item["name"], "id": item["id"], "bank": bank}
    return {"id": item["id"], "language": item["language"], "complaint": text,
            "category_id": category, "category": names.get(category, "None: a person must choose"),
            "other_category": names.get(other, "") if other != category else "", "two_reads": agree,
            "summary": facts.get("summary", ""), "why": first.get("why", ""),
            "evidence": sentences(text)[facts["evidence"] - 1] if facts else "",
            "urgent": urgent, "flags": flags,
            **dates, "check": notes, "reasoning": saved["reasoning"],
            "draft_reply": whole_reply(frames[item["language"]], reply.get("reply"), urgent, fill),
            "reply_in_english": whole_reply(frames["en-IN"], reply.get("english"), urgent, fill), "status_of_reply": "DRAFT, NOT SENT"}


# ---------------------------------------------------------------------------
# Output files
# ---------------------------------------------------------------------------

def quote(text: str) -> str:
    return "\n".join(f"> {line}".rstrip() for line in text.strip().splitlines())


def ombudsman_line(r: dict) -> str:
    ends, last = (nice(date.fromisoformat(r[k])) for k in ("no_reply_until", "ombudsman_last_day"))
    start = ("the bank has replied, so they can go now if they are not satisfied" if r["status"] == "replied" else
             f"they can go if there is no reply by {ends} (day {r['limit_days']}), or sooner if the bank replies and they are not satisfied")
    end = f"The last day would be {last}, or later if the bank writes to them again."
    limit = ("The longer limit was entered by hand." if r["limit_entered_by_hand"] else
             f"Both dates move later if RBI, NPCI or a card network sets more than {r['limit_days']} days for this kind of case.")
    return f"{start}. {end} {limit} (Clauses 10(1)(f) and 10(1)(g).)"


def write_pack(path: Path, results: list[dict], rules: dict, bank: str, today: date) -> None:
    source, review = rules["source"], rules["compliance_review"]
    reviewed = (f"Checked by {review['reviewed_by']} on {review['reviewed_on']}."
                if review.get("reviewed_by") and review.get("reviewed_on") else "Check RBI's site for a newer version.")
    lines = [f"# Complaint review pack: {bank}, {nice(today)}", "",
             "Everything here is a draft for a person to check. Nothing has been sent to any customer.", "",
             f"Category list: {source['scheme']}, read on {nice(day(source['read_on'], 'read_on'))} "
             f"([source]({source['url']})). {reviewed}", "",
             "| Complaint | Category | Two reads | Urgent | Time without a reply | To check |", "|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r['id']} | {r['category_id']}. {r['category']} | {r['two_reads'] or '-'} | {URGENT_WORDS[r['urgent']]} "
                     f"| {r['status']} | {len(r['check'])} |")
    for r in results:
        lines += ["", f"## {r['id']}{' (URGENT)' if r['urgent'] != 'no' else ''}", "",
                  f"**In one line:** {r['summary'] or 'no summary'}", "", "**The complaint:**", "", quote(r["complaint"]), "",
                  f"**Suggested category:** {r['category_id']}. {r['category']}", "",
                  f"- **Why:** {r['why'] or '-'}", f"- **The customer's words:** \"{r['evidence'] or '-'}\"",
                  f"- **Other category to think about:** {r['other_category'] or 'nothing else'}",
                  f"- **Two reads:** {r['two_reads'] or 'not compared'}. Agreement is a hint, not proof.",
                  "- **If the customer goes to the RBI Ombudsman:** " + ombudsman_line(r)]
        if r["check"]:
            lines += ["", "**Check these points:**", "", *[f"- [ ] {n}" for n in r["check"]]]
        lines += ["", "<details class='reasoning'><summary class='reasoning'><b>How Evon reasoned</b> "
                  "(its working notes, not a decision; click to open)</summary>", "",
                  quote(r["reasoning"] or "This AI model returned no reasoning."), "", "</details>", "",
                  "**Draft reply (not sent):**", "", quote(r["draft_reply"]), "",
                  "**The same reply in English** (Evon's own translation of its sentence):", "", quote(r["reply_in_english"]), "",
                  "**Reviewer:** category [ ] right [ ] changed to ____ | reply [ ] use [ ] edit | name ____ | date ____"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_csv(path: Path, results: list[dict]) -> None:
    fields = ["id", "language", "category_id", "category", "two_reads", "other_category", "urgent", "received_on", "no_reply_until", "status",
              "ombudsman_last_day", "summary", "flags"]
    with path.open("w", encoding="utf-8-sig", newline="") as f:  # -sig so Excel shows Indian scripts properly
        rows = csv.writer(f)
        rows.writerow(fields)
        for r in results:
            cells = [", ".join(r[k]) if isinstance(r[k], list) else str(r[k]) for k in fields]
            rows.writerow([f"'{c}" if c[:1] in "=+-@" and c else c for c in cells])  # a cell must never run as a formula


def keep_edited(path: Path, write, *args) -> None:
    """Write a file. If one with other words in it is already there, a reviewer may have filled it in: keep it, renamed."""
    try:
        if path.exists():
            path.open("r+b").close()
    except PermissionError:
        raise ValueError(f"Permission denied: {path}. It is open in another program, such as Excel. Close it and run again.") from None
    old = path.read_bytes() if path.exists() else None
    new = path.with_name(path.name + ".new")
    write(new, *args)
    if old is not None and old != new.read_bytes():
        kept = path.with_name(f"{path.stem}_{datetime.now():%Y%m%d-%H%M%S-%f}{path.suffix}")
        path.replace(kept)
        print(f"Note: the {path.name} already there was different. It is kept as {kept.name}, with anything a reviewer wrote in it.")
    new.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--complaints", type=Path, default=HERE / "complaints.json")
    parser.add_argument("--categories", type=Path, default=HERE / "categories.json")
    parser.add_argument("--frame", type=Path, default=HERE / "reply_frame.json", help="first and last lines of the replies")
    parser.add_argument("--only", nargs="+", metavar="ID", help="ask Evon about these complaints only")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    parser.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-llm replays --replay instead of asking Evon (free)")
    parser.add_argument("--replay", type=Path, default=HERE / "sample_evon_triage.json")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    rules, frames, data, today = load_inputs(args)
    everyone = data["complaints"]
    items = [i for i in everyone if not args.only or i["id"] in args.only]
    saved_path = args.out / "evon_triage.json"
    llm, saved, usage = None, {}, {"calls": 0, "input": 0, "output": 0}
    if args.llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        key = llm_api_key()
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=key, max_retries=0, timeout=90)
        # Answers from an earlier run stay in the file and in the pack. Only --only pays for one again.
        saved = read_json(saved_path) if saved_path.exists() else {}
        ask = {i["id"] for i in items if args.only or not still_good(saved.get(i["id"]), i, rules, frames)}
        items = [i for i in everyone if i["id"] in ask or still_good(saved.get(i["id"]), i, rules, frames)]
        if reused := [i["id"] for i in items if i["id"] not in ask]:
            print(f"Using the answers already saved for {', '.join(reused)}. To ask Evon again, name them after --only.")
        if again := [i for i in saved if i in ask and not args.only]:
            print(f"Asking Evon again about {', '.join(again)}: the complaint, the categories, the prompts or the model changed, "
                  "or the answer was saved by an older version of this program.")
        if left := [i["id"] for i in everyone if i not in items]:
            print(f"Not in this pack yet: {', '.join(left)}. Run again without --only to add them.")
    else:
        saved = read_json(args.replay)
        lost = [i["id"] for i in items if i["id"] not in saved]
        if lost:
            raise ValueError(f"{args.replay.name} has no saved answer for {', '.join(lost)}.")
        changed = [i["id"] for i in items if saved[i["id"]]["text"] != mask(i["text"])]
        if changed:
            raise ValueError(f"The text of {', '.join(changed)} has changed since {args.replay.name} was saved. "
                             "Run without --no-llm to ask Evon again.")

    args.out.mkdir(parents=True, exist_ok=True)
    if not (rules["compliance_review"].get("reviewed_by") and rules["compliance_review"].get("reviewed_on")):
        print(f"Note: {args.categories.name} follows RBI's scheme as read on {nice(day(rules['source']['read_on'], 'read_on'))}. "
              "Check RBI's site for a newer version.")
    results = []
    for item in items:
        if llm and item["id"] in ask:
            saved[item["id"]] = ask_about(llm, usage, item, mask(item["text"]), rules, frames)
            saved[item["id"]]["asked_with"] = question_id(item, rules, frames)
            # Saved after every complaint, so a stopped run keeps what was already paid for. Written to a new file
            # that is then swapped in, so stopping halfway can't break the saved answers.
            new = saved_path.with_name("evon_triage.json.new")
            new.write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")
            new.replace(saved_path)
        r = build_result(item, saved[item["id"]], rules, frames, data["bank"], today)
        results.append(r)
        print(f"  {r['id']:<9} {r['category_id']:>2}. {r['category'][:44]:<44}  {r['two_reads'] or '-':<6}  "
              f"{r['status']:<14}  {'URGENT ' if r['urgent'] != 'no' else ''}{'check: ' + str(len(r['check'])) if r['check'] else 'ok'}")
    keep_edited(args.out / "review_pack.md", write_pack, results, rules, data["bank"], today)
    keep_edited(args.out / "triage.csv", write_csv, results)
    (args.out / "triage.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    cost = (usage["input"] * INPUT_RATE + usage["output"] * OUTPUT_RATE) / 1_000_000
    print(f"Saved review_pack.md, triage.csv and triage.json to {args.out}. Evon: {usage['calls']} call(s), "
          f"{usage['input']} tokens in, {usage['output']} out, about ₹{cost:.2f}. Nothing was sent to any customer.")


def run(main) -> None:
    """Run main(). A failure prints one clear line instead of a traceback."""
    try:
        main()
    except KeyError as err:
        sys.exit(f"Error: Missing field {err} in an input file. Check that file for a missing or misspelled name.")
    except FileNotFoundError as err:
        sys.exit(f"Error: File not found: {err.filename}")
    except (ValueError, OSError) as err:
        sys.exit(f"Error: {err}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")


if __name__ == "__main__":
    run(main)
