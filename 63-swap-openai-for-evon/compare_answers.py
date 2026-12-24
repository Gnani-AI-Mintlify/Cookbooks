"""Ask Evon the questions your OpenAI app gets, and put its answers next to your app's answers.

Ask Evon only (the other column says "not run"):
    python3 compare_answers.py
Add answers you saved from your own app:
    python3 compare_answers.py --old my_old_answers.csv
Or ask OpenAI now, with your own OpenAI key:
    python3 compare_answers.py --openai
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import time
import unicodedata
from collections import Counter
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
EVON_URL, EVON_MODEL = "https://api.vachana.ai/v1", "evon-v3.5"
TRIES = 4
LAST_CALL = [0.0]  # when the last request went out
NOT_RUN = "not run"

# The first word of each letter's Unicode name says which script it belongs to.
SCRIPTS = {"hindi": "DEVANAGARI", "marathi": "DEVANAGARI", "bengali": "BENGALI", "gujarati": "GUJARATI",
           "kannada": "KANNADA", "malayalam": "MALAYALAM", "odia": "ORIYA", "punjabi": "GURMUKHI",
           "tamil": "TAMIL", "telugu": "TELUGU", "english": "LATIN", "hinglish": "LATIN"}


def run(main) -> None:
    """Run a script's main(). A failure prints one clear line instead of a traceback."""
    try:
        main()
    except (ValueError, OSError, KeyError) as err:
        if isinstance(err, KeyError):
            message = f"Missing field {err} in an input file. Check that file for a missing or misspelled name."
        elif isinstance(err, FileNotFoundError) and err.filename:
            message = f"File not found: {err.filename}"
        else:
            message = str(err)
        sys.exit(f"Error: {message}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")


# ---------------------------------------------------------------------------
# Input: the instructions, the questions and your saved answers
# ---------------------------------------------------------------------------

def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")  # Excel puts an invisible mark (BOM) at the start
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8. In Excel, use Save As and choose "
                         "'CSV UTF-8 (Comma delimited)'.") from None


def read_rows(path: Path, needed: tuple[str, ...]) -> list[dict]:
    """The rows of a CSV, with every mistake named by file and line."""
    reader = csv.DictReader(io.StringIO(read_text(path)))
    missing = [c for c in needed if c not in (reader.fieldnames or [])]
    if missing:
        raise ValueError(f"{path.name} needs a column called '{missing[0]}'. The first line must hold the column names.")
    rows, seen = [], set()
    for row in reader:
        where = f"{path.name}, line {reader.line_num}"
        if None in row:
            raise ValueError(f"{where}: too many columns. Put double quotes around text that has a comma in it.")
        row = {k: (v or "").strip() for k, v in row.items()}
        if not any(row.values()):
            continue  # a blank line at the end of the file
        if not row["id"]:
            raise ValueError(f"{where}: the id is missing.")
        if row["id"] in seen:
            raise ValueError(f"{where}: the id {row['id']} is used twice.")
        seen.add(row["id"])
        rows.append({**row, "where": where})
    return rows


def load_prompts(path: Path) -> list[dict]:
    prompts = read_rows(path, ("id", "language", "prompt"))
    if not prompts:
        raise ValueError(f"{path.name} has no questions.")
    for p in prompts:
        if not p["prompt"]:
            raise ValueError(f"{p['where']}: the prompt is empty.")
    return prompts


def load_old_answers(path: Path, prompts: list[dict]) -> dict:
    """Answers you saved from your own app. An empty answer means that question was not run."""
    rows = read_rows(path, ("id", "answer"))
    unknown = [r["id"] for r in rows if r["id"] not in {p["id"] for p in prompts}]
    if unknown:
        raise ValueError(f"{path.name} has an answer for {unknown[0]}, but there is no such id in your questions file.")
    return {r["id"]: {"answer": r["answer"]} for r in rows if r["answer"]}


# ---------------------------------------------------------------------------
# Ask: the same function for Evon and for OpenAI
# ---------------------------------------------------------------------------

def evon_side() -> dict:
    key = os.getenv("GNANI_API_KEY", "").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not key.startswith("vach_") or any(c.isspace() for c in key):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    # Evon thinks before it answers unless told not to. Thinking is billed and counts towards the answer's limit.
    return {"name": "Evon", "model": EVON_MODEL, "key": key, "base_url": EVON_URL,
            "extra": {"reasoning_effort": "none"}}


def openai_side() -> dict:
    missing = [k for k in ("OPENAI_API_KEY", "OPENAI_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"--openai needs {' and '.join(missing)} in your .env file. "
                         "Without an OpenAI key, leave out --openai.")
    key = os.environ["OPENAI_API_KEY"].strip()
    if key.startswith("vach_"):
        raise ValueError("OPENAI_API_KEY holds a Gnani key. Put your OpenAI key there, or leave it empty.")
    return {"name": "OpenAI", "model": os.environ["OPENAI_MODEL"].strip(), "key": key,
            "base_url": os.getenv("OPENAI_BASE_URL", "").strip() or "https://api.openai.com/v1", "extra": {}}


def ask(side: dict, system: str, question: str, settings: dict) -> dict:
    """One question, sent again when the service is busy. Returns the answer and the facts about it."""
    import openai

    name = side["name"]
    if "client" not in side:
        # The library waits up to 10 minutes by default. A short answer takes seconds, so give up after 30.
        side["client"] = openai.OpenAI(base_url=side["base_url"], api_key=side["key"], max_retries=0, timeout=30)
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_CALL[0] = started = time.monotonic()
        try:
            reply = side["client"].chat.completions.create(
                model=side["model"], **settings, **side["extra"],
                messages=[{"role": "system", "content": system}, {"role": "user", "content": question}])
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            # The code is in the error's body: the openai library doesn't always put it in the message.
            if "quota" in f"{err} {getattr(err, 'body', '')}".lower():  # waiting a few seconds doesn't help
                raise ValueError(f"{name} says your quota is used up. Finished answers are saved, so run the same "
                                 "command again when you have quota. Evon's daily limit resets at midnight, "
                                 "Indian time.") from None
            if attempt == TRIES:
                raise ValueError(f"{name} is busy ({err.__class__.__name__}) on all {TRIES} tries. Finished answers "
                                 "are saved, so run the same command again in a minute.") from None
            print(f"  Retrying ({attempt} of {TRIES - 1}): {name} is busy ({err.__class__.__name__}). "
                  f"Trying again in {5 * attempt}s.", file=sys.stderr)
            time.sleep(5 * attempt)
        except openai.APIStatusError as err:
            hint = (" " + str(err)[:200] if err.status_code not in (401, 403)
                    else " Your key can't use this model." if err.status_code == 403 and "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one into .env.")
            raise ValueError(f"{name} returned {err.status_code}.{hint}") from None
    choice, usage = reply.choices[0], reply.usage
    return {"answer": (choice.message.content or "").strip(), "model": side["model"],
            "seconds": round(time.monotonic() - started, 1), "input_tokens": usage.prompt_tokens if usage else 0,
            "output_tokens": usage.completion_tokens if usage else 0, "cut_short": choice.finish_reason == "length"}


def ask_all(side: dict | None, path: Path, saved: dict, system: str, prompts: list[dict], settings: dict) -> Counter:
    """Fill `saved` with an answer for every question, and keep it on disk after each one."""
    usage = Counter()
    for p in prompts:
        if p["id"] in saved:
            continue
        saved[p["id"]] = {"key": p["key"], **ask(side, system, p["prompt"], settings)}
        usage.update(calls=1, input=saved[p["id"]]["input_tokens"], output=saved[p["id"]]["output_tokens"])
        write_json(path, saved)  # so a stopped run doesn't pay twice
    write_json(path, {p["id"]: saved[p["id"]] for p in prompts})
    return usage


# ---------------------------------------------------------------------------
# Check: things a program can see. Whether an answer is good is for a person to say
# ---------------------------------------------------------------------------

def plain(text: str) -> str:
    """Lower case, with Indian digits as 0-9 and no commas in numbers, so ৫০ and 1,000 match 50 and 1000."""
    text = "".join(str(unicodedata.digit(c)) if c.isdecimal() else c for c in unicodedata.normalize("NFC", text))
    return re.sub(r"(?<=\d),(?=\d)", "", text).casefold()


def right_script(text: str, language: str) -> bool | None:
    """Are most letters in this language's script? None when the language is not in the list."""
    script = SCRIPTS.get(language.lower())
    # Vowel signs (category M) count too, or one English word could outweigh a short Hindi answer.
    letters = [c for c in text if c.isalpha() or unicodedata.category(c)[0] == "M"]
    if not script or not letters:
        return None
    return sum(unicodedata.name(c, "").startswith(script) for c in letters) > len(letters) / 2


def has_words(text: str, words: str) -> bool | None:
    """Is one of the 'a|b|c' choices in the answer? None when the question lists none."""
    choices = [plain(c.strip()) for c in words.split("|") if c.strip()]
    if not choices:
        return None
    # A number has to stand alone: 5 must not match 15 or 50.
    return any(re.search(rf"(?<!\d){re.escape(c)}(?!\d)" if c[0].isdigit() else re.escape(c), plain(text))
               for c in choices)


def check(answer: dict | None, prompt: dict) -> dict | None:
    if answer is None:
        return None
    wrong = has_words(answer["answer"], prompt.get("must_not_include", ""))
    return {"script": right_script(answer["answer"], prompt["language"]),
            "words": has_words(answer["answer"], prompt.get("must_include", "")),
            "clean": None if wrong is None else not wrong,
            "whole": bool(answer["answer"]) and not answer.get("cut_short", False)}


def describe(answer: dict | None, checks: dict | None) -> str:
    """The checks for one answer, as a short line."""
    if checks is None:
        return NOT_RUN
    parts = {"script": ("right script", "WRONG SCRIPT"), "words": ("expected words found", "EXPECTED WORDS MISSING"),
             "clean": ("", "WRONG WORDS FOUND"),
             "whole": ("", "CUT SHORT OR EMPTY")}
    found = [parts[k][0] if v else parts[k][1] for k, v in checks.items() if v is not None]
    if "seconds" in answer:
        found.append(f"{answer['seconds']} s")
    return ", ".join(f for f in found if f)


# ---------------------------------------------------------------------------
# Output: the side-by-side report and the spreadsheet
# ---------------------------------------------------------------------------

def tally(rows: list[dict], side: str, name: str) -> str:
    marks = [r[side + "_checks"][name] for r in rows if r[side + "_checks"] and r[side + "_checks"][name] is not None]
    return f"{sum(marks)} of {len(marks)}" if marks else (NOT_RUN if not any(r[side] for r in rows) else "-")


def cell(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")  # a line break or | would break the table


def report_markdown(rows: list[dict], old_name: str) -> str:
    lines = ["# Side by side", "", f"| | Evon (`{EVON_MODEL}`) | {old_name} |", "|---|---|---|"]
    answered = {s: sum(1 for r in rows if r[s]) for s in ("evon", "old")}
    lines.append(f"| Questions answered | {answered['evon']} of {len(rows)} | "
                 + (f"{answered['old']} of {len(rows)} |" if answered["old"] else f"**{NOT_RUN}** |"))
    for name, label in (("script", "In the right script"), ("words", "Has the expected words"),
                        ("clean", "Has no wrong words"),
                        ("whole", "Not empty or cut short")):
        lines.append(f"| {label} | {tally(rows, 'evon', name)} | {tally(rows, 'old', name)} |")
    lines += ["", "These are simple checks, not a verdict. Ask someone who speaks the language which answer is better."]
    for r in rows:
        old = cell(r["old"]["answer"]) if r["old"] else f"*{NOT_RUN}*"
        lines += ["", f"## {r['id']} {r['language']}", "", f"**Question:** {cell(r['prompt'])}", "",
                  f"| Evon | {old_name} |", "|---|---|", f"| {cell(r['evon']['answer']) or '(empty)'} | {old} |",
                  f"| {describe(r['evon'], r['evon_checks'])} | {describe(r['old'], r['old_checks'])} |"]
    return "\n".join(lines) + "\n"


def safe_cell(text: str) -> str:
    """A leading = + - or @ would make Excel run the text as a formula."""
    return "'" + text if text[:1] in tuple("=+-@") else text


def save_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:  # -sig: Excel shows Indian scripts correctly
        writer = csv.writer(f)
        writer.writerow(["id", "language", "question", "evon_answer", "old_answer", "evon_checks", "old_checks",
                         "better", "notes"])  # the last two are for a person to fill in
        for r in rows:
            writer.writerow([safe_cell(v) for v in (
                r["id"], r["language"], r["prompt"], r["evon"]["answer"], r["old"]["answer"] if r["old"] else NOT_RUN,
                describe(r["evon"], r["evon_checks"]), describe(r["old"], r["old_checks"]), "", "")])


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_saved(path: Path, model: str, prompts: list[dict]) -> dict:
    """Answers from an earlier run that still match the question, the instructions, the settings and the model."""
    if not path.exists():
        return {}
    saved = json.loads(read_text(path))
    return {p["id"]: saved[p["id"]] for p in prompts
            if saved.get(p["id"], {}).get("key") == p["key"] and saved[p["id"]]["model"] == model}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--prompts", type=Path, default=HERE / "prompts.csv")
    parser.add_argument("--system", type=Path, default=HERE / "system_prompt.txt")
    parser.add_argument("--old", type=Path, help="CSV with the answers your own app gave (columns: id, answer)")
    parser.add_argument("--openai", action="store_true", help="ask OpenAI now, with your own OPENAI_API_KEY")
    parser.add_argument("--max-tokens", type=int, default=300, help="longest answer, in tokens (default 300)")
    parser.add_argument("--temperature", default="0.2",
                        help="0 to 2, lower is steadier (default 0.2); 'off' leaves it out, for models that refuse it")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    parser.add_argument("--fresh", action="store_true", help="ask again, even for questions already answered in --out")
    parser.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-llm uses the Evon answers saved in --replay instead of asking Evon (free)")
    parser.add_argument("--replay", type=Path, default=HERE / "sample_evon_answers.json")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # so an old Windows terminal can't stop on Hindi
    if args.old and args.openai:
        raise ValueError("Use --old or --openai, not both: there is one column for your current app.")
    if args.openai and not args.llm:
        raise ValueError("--no-llm sends nothing, so it can't be used with --openai. Use --old for saved answers.")
    if not 1 <= args.max_tokens <= 16000:
        raise ValueError("--max-tokens must be between 1 and 16000.")
    settings = {"max_completion_tokens": args.max_tokens}  # the same for both sides, or the comparison isn't fair
    if args.temperature != "off":
        if not re.fullmatch(r"[012](\.\d+)?", args.temperature) or float(args.temperature) > 2:
            raise ValueError("--temperature must be a number from 0 to 2, or the word off.")
        settings["temperature"] = float(args.temperature)

    system = read_text(args.system).strip()
    prompts = load_prompts(args.prompts)
    old = load_old_answers(args.old, prompts) if args.old else {}
    old_name = f"Your saved answers ({args.old.name})" if args.old else "OpenAI"
    # The key changes with the question, the instructions or the settings, so a stale answer is never reused.
    for p in prompts:
        p["key"] = hashlib.sha256(f"{system}\n{p['prompt']}\n{settings}".encode()).hexdigest()[:12]

    evon_path, openai_path = args.out / "evon_answers.json", args.out / "openai_answers.json"
    source = args.replay if not args.llm else evon_path
    if not args.llm and not source.exists():
        raise ValueError(f"File not found: {source}")
    evon = {} if args.llm and args.fresh else load_saved(source, EVON_MODEL, prompts)
    todo = [p["id"] for p in prompts if p["id"] not in evon]
    if todo and not args.llm:
        ids = ", ".join(todo[:5]) + (" and more" if len(todo) > 5 else "")
        raise ValueError(f"{args.replay.name} has no saved answer for {ids}. Your files passed every other check: "
                         f"a real run (without --no-llm) sends {len(todo)} Evon request(s).")
    # Check both keys before the first paid request.
    evon_to = evon_side() if todo else None
    openai_to = openai_side() if args.openai else None
    if openai_to:
        old_name = f"OpenAI (`{openai_to['model']}`)"
        old = {} if args.fresh else load_saved(openai_path, openai_to["model"], prompts)

    args.out.mkdir(parents=True, exist_ok=True)
    print(f"{len(prompts)} questions. "
          + (f"Asking Evon {len(todo)}." if todo else "Evon's answers are already saved."))
    evon_usage = ask_all(evon_to, evon_path, evon, system, prompts, settings)
    openai_usage = ask_all(openai_to, openai_path, old, system, prompts, settings) if openai_to else None

    rows = []
    for p in prompts:
        r = {**p, "evon": evon[p["id"]], "old": old.get(p["id"])}
        r.update(evon_checks=check(r["evon"], p), old_checks=check(r["old"], p))
        rows.append(r)
        print(f"  {r['id']:<4} {r['language']:<10} Evon: {describe(r['evon'], r['evon_checks'])}"
              f"  |  {'OpenAI' if not args.old else 'Saved'}: {describe(r['old'], r['old_checks'])}")
    (args.out / "comparison.md").write_text(report_markdown(rows, old_name), encoding="utf-8")
    save_csv(args.out / "comparison.csv", rows)

    if not old:
        print("The OpenAI column says 'not run'. Add your app's answers with --old, or ask OpenAI with --openai.")
    print(f"Saved comparison.md and comparison.csv to {args.out}. Evon: {evon_usage['calls']} call(s), "
          f"{evon_usage['input']} input + {evon_usage['output']} output tokens.")
    if openai_usage is not None:
        print(f"OpenAI: {openai_usage['calls']} call(s), {openai_usage['input']} input + "
              f"{openai_usage['output']} output tokens.")


if __name__ == "__main__":
    run(main)
