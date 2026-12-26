"""Ask your database a question out loud, in Hindi or English, and hear the answer.

"Pichle mahine Bengaluru mein kaunse SKU ka stock sabse kam tha?"
  1. Gnani Prisma v3.0 transcribes the question (Hindi-English code-mixed is fine).
  2. Gnani Evon v3.5 writes one parameterized, read-only SQL query for the schema.
  3. Guardrails check it before it runs: one SELECT statement only, the database is opened
     read-only, SQLite's authorizer refuses anything that isn't a read, rows are capped,
     and slow queries are stopped.
  4. Evon sums up the rows in the language of the question, and Gnani Timbre v3.0 speaks it.

A small sales and inventory database (data/shop.db) is built on first run, with the
last six months of made-up data for 10 stores in 5 cities.

    python app.py --dry-run                           # free preview with public/sample.wav
    python app.py                                     # real run
    python app.py --ask "Chennai mein last month top 3 products by revenue?"
    python app.py --mic
    python app.py --db my.db                          # your own SQLite database
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sqlite3
import time
from datetime import date
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
SAMPLE_RATE = 16000
MAX_ROWS = 50
MAX_SECONDS = 3.0
ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}


def months_back(today: date, n: int) -> list[str]:
    y, m, out = today.year, today.month, []
    for _ in range(n):
        m -= 1
        if m == 0:
            y, m = y - 1, 12
        out.append(f"{y}-{m:02d}")
    return list(reversed(out))


def build_demo_db(path: Path, today: date) -> None:
    """Made-up data for the last six full months, the same every time for a given month."""
    rng = random.Random(42)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript("""
        CREATE TABLE stores   (store_id TEXT PRIMARY KEY, city TEXT, area TEXT);
        CREATE TABLE products (sku TEXT PRIMARY KEY, name TEXT, category TEXT, unit_price REAL);
        CREATE TABLE inventory(month TEXT, store_id TEXT, sku TEXT, closing_stock INTEGER);
        CREATE TABLE sales    (month TEXT, store_id TEXT, sku TEXT, units INTEGER, revenue REAL);
    """)
    stores = [("BLR-1", "Bengaluru", "Koramangala"), ("BLR-2", "Bengaluru", "Whitefield"), ("CHN-1", "Chennai", "T Nagar"),
              ("CHN-2", "Chennai", "Velachery"), ("MUM-1", "Mumbai", "Andheri"), ("MUM-2", "Mumbai", "Dadar"),
              ("DEL-1", "Delhi", "Lajpat Nagar"), ("DEL-2", "Delhi", "Dwarka"), ("HYD-1", "Hyderabad", "Kondapur"),
              ("HYD-2", "Hyderabad", "Ameerpet")]
    products = [("SKU-101", "Basmati rice 5 kg", "grocery", 649), ("SKU-102", "Sunflower oil 1 L", "grocery", 165),
                ("SKU-103", "Toor dal 1 kg", "grocery", 189), ("SKU-104", "Assam tea 500 g", "grocery", 349),
                ("SKU-201", "Pressure cooker 5 L", "kitchen", 1899), ("SKU-202", "Non-stick tawa", "kitchen", 799),
                ("SKU-301", "Wireless earbuds", "electronics", 1299), ("SKU-302", "Power bank 10000 mAh", "electronics", 999),
                ("SKU-303", "USB-C charger", "electronics", 549), ("SKU-401", "Cotton kurta", "apparel", 1299),
                ("SKU-402", "Running shoes", "apparel", 2999), ("SKU-403", "Rain jacket", "apparel", 1499)]
    db.executemany("INSERT INTO stores VALUES (?,?,?)", stores)
    db.executemany("INSERT INTO products VALUES (?,?,?,?)", products)
    for month in months_back(today, 6):
        for store, _, _ in stores:
            for sku, _, _, price in products:
                units = rng.randint(5, 120)
                db.execute("INSERT INTO sales VALUES (?,?,?,?,?)", (month, store, sku, units, units * price))
                db.execute("INSERT INTO inventory VALUES (?,?,?,?)", (month, store, sku, rng.randint(0, 200)))
    db.commit()
    db.close()


def schema_text(db_path: Path) -> str:
    db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    lines = []
    for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        cols = ", ".join(f"{c[1]} {c[2]}" for c in db.execute(f"PRAGMA table_info('{name}')"))
        sample = db.execute(f"SELECT * FROM '{name}' LIMIT 2").fetchall()
        lines.append(f"{name}({cols})  -- e.g. {sample}")
    db.close()
    return "\n".join(lines)


def check_sql(sql: str) -> str:
    """Reject anything but a single SELECT (or WITH ... SELECT). Returns the cleaned SQL."""
    s = sql.strip().rstrip(";").strip()
    if not s:
        raise gnani.GnaniError("Error: the model did not write a query. Try asking more specifically.")
    # Quoted text is data, not commands: a product can be called 'Update Kit'. A comment could hide a quote, so then check it all.
    code = s if "--" in s or "/*" in s else re.sub(r"'(?:[^']|'')*'", "''", s)
    if ";" in code:
        raise gnani.GnaniError("Error: blocked a query with more than one statement.")
    if not re.match(r"(?is)^\s*(select|with)\b", s):
        raise gnani.GnaniError("Error: blocked a query that is not a SELECT.")
    if re.search(r"(?i)\b(attach|detach|pragma|vacuum|insert|update|delete|drop|alter|create|replace)\b", code):
        raise gnani.GnaniError("Error: blocked a query with a write or admin keyword.")
    return s


def run_readonly(db_path: Path, sql: str, params: list) -> tuple[list[str], list[tuple]]:
    """Read-only connection + authorizer + row cap + time limit."""
    db = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    db.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY)
    deadline = time.monotonic() + MAX_SECONDS
    db.set_progress_handler(lambda: 1 if time.monotonic() > deadline else 0, 10_000)
    try:
        cur = db.execute(f"SELECT * FROM ({sql}) LIMIT {MAX_ROWS}", params)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
    except sqlite3.DatabaseError as exc:
        raise gnani.GnaniError(f"Error: the query was refused or failed ({exc}). Try rephrasing the question.") from None
    finally:
        db.close()
    return cols, rows


def mock_llm(messages: list[dict]) -> str:
    system = messages[0]["content"]
    if "Write ONE SQLite query" in system:
        return json.dumps({"sql": "SELECT p.sku, p.name, SUM(i.closing_stock) AS stock FROM inventory i "
                                  "JOIN products p ON p.sku = i.sku JOIN stores s ON s.store_id = i.store_id "
                                  "WHERE s.city = ? AND i.month = ? GROUP BY p.sku, p.name ORDER BY stock ASC LIMIT 1",
                           "params": ["Bengaluru", months_back(date.today(), 1)[0]],
                           "meaning": "SKU with the lowest closing stock in Bengaluru last month"})
    return "(preview) पिछले महीने बेंगलुरु में सबसे कम स्टॉक वाला SKU ऊपर दी गई तालिका में है।"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Ask a SQLite database questions by voice: Prisma v3.0 -> Evon v3.5 -> safe SQL -> Timbre v3.0.")
    p.add_argument("audio", nargs="?", default=str(HERE / "public" / "sample.wav"), help="spoken question (default public/sample.wav)")
    p.add_argument("--ask", help="type the question instead of speaking it")
    p.add_argument("--mic", action="store_true", help="ask with your microphone")
    p.add_argument("--db", default=str(HERE / "data" / "shop.db"), help="SQLite database (the demo one is built if missing)")
    p.add_argument("--voice", default="Kalpana", choices=gnani.ALL_VOICES, help="Timbre voice for the answer (default Kalpana)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre; spend nothing")
    return p


def main() -> None:
    args = build_parser().parse_args()
    db_path = Path(args.db)
    if not db_path.is_file():
        if db_path.resolve() != (HERE / "data" / "shop.db").resolve():
            raise gnani.GnaniError(f"Error: database not found: {db_path}")
        build_demo_db(db_path, date.today())
        print(f"Built the demo database at {db_path}")
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_llm)

    if args.ask:
        question = args.ask
    else:
        if args.mic:
            print("Ask your question, then pause.")
            audio = gnani.wav_bytes(gnani.record_until_silence(SAMPLE_RATE), SAMPLE_RATE)
            question = client.stt(audio, language="hi-IN,en-IN", fmt="codemix").get("transcript", "")
        else:
            if not Path(args.audio).is_file():
                raise gnani.GnaniError(f"Error: audio file not found: {args.audio}")
            question = client.stt(args.audio, language="hi-IN,en-IN", fmt="codemix").get("transcript", "")
    if not question.strip():
        raise gnani.GnaniError("Error: no question was heard.")
    print(f"Question: {question}")
    if gnani.romanise(question) != question:
        print(f"          ({gnani.romanise(question)})")

    today = date.today()
    plan = llm.chat_json([
        {"role": "system", "content": (
            f"Write ONE SQLite query that answers the user's question. Today is {today.isoformat()}; 'last month' means "
            f"{months_back(today, 1)[0]}. Use ? placeholders for every value taken from the question (city, month, SKU) and "
            "put the values in params, in order. Only SELECT. City names are in English, e.g. Bengaluru. "
            'Return JSON: {"sql": "...", "params": [...], "meaning": "what the query returns, in English"}')},
        {"role": "user", "content": f"Schema:\n{schema_text(db_path)}\n\nQuestion: {question}"}], max_tokens=500, temperature=0)
    sql = check_sql(str(plan.get("sql", "")))
    params = plan.get("params") or []
    if not isinstance(params, list) or sql.count("?") != len(params):
        raise gnani.GnaniError("Error: the query's placeholders didn't match its values. Try rephrasing the question.")
    print(f"SQL: {sql}\nParams: {params}")
    cols, rows = run_readonly(db_path, sql, params)
    print(" | ".join(cols))
    for r in rows[:10]:
        print(" | ".join(str(v) for v in r))
    if len(rows) > 10:
        print(f"... {len(rows)} rows")

    answer = llm.chat([
        {"role": "system", "content": "Answer the question from the query result in one or two short spoken sentences, in the "
                                      "same language and style as the question (Hindi-English mix is fine). Say numbers plainly. "
                                      "If there are no rows, say no data was found."},
        {"role": "user", "content": f"Question: {question}\nWhat the query returns: {plan.get('meaning', '')}\n"
                                    f"Columns: {cols}\nRows: {rows[:20]}"}], max_tokens=200)
    print(f"Answer: {answer}")
    if gnani.romanise(answer) != answer:
        print(f"        ({gnani.romanise(answer)})")
    lang = gnani.script_language(answer)
    audio = client.tts_pcm(answer, args.voice, lang if lang in gnani.LANGUAGES else "hi-IN", 1.0, 24000)
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "sql"
    out_dir.mkdir(parents=True, exist_ok=True)
    gnani.write_wav(out_dir / "answer.wav", audio, 24000)
    (out_dir / "last_query.json").write_text(json.dumps({"question": question, "sql": sql, "params": params,
                                                         "columns": cols, "rows": rows, "answer": answer},
                                                        ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    if not args.dry_run and (play := gnani.player()):
        play(audio, 24000)
    print(f"Spoken answer: {out_dir / 'answer.wav'}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
