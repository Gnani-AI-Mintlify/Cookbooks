# 54 · Voice-controlled SQL query runner (read-only)

Ask your database a question out loud in Hindi, English or both, and hear the answer. Gnani Prisma v3.0 hears it, Gnani Evon v3.5 writes safe read-only SQL, guardrails check it, and Gnani Timbre v3.0 speaks the result.

| | |
|---|---|
| Models | Gnani Prisma v3.0, Gnani Evon v3.5 (LLM) and Gnani Timbre v3.0 |
| You need | No coding. You copy and paste commands. |
| Time | 10 minutes |

> **You'll need a Gnani API key.** Get it at [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=54-voice-sql-runner). New accounts get free credits, and Step 1 shows you how.

## Contents

- [What you get](#what-you-get)
- [How it fits together](#how-it-fits-together)
- [Before you start](#before-you-start)
- [Step 1: Get your Gnani API key](#step-1-get-your-gnani-api-key)
- [Try Gnani in 30 seconds](#try-gnani-in-30-seconds)
- [Step 2: Install Python](#step-2-install-python)
- [Step 3: Open this folder in a terminal](#step-3-open-this-folder-in-a-terminal)
- [Step 4: Install and preview](#step-4-install-and-preview)
- [Step 5: Run it with your key](#step-5-run-it-with-your-key)
- [Step 6: Use your own database](#step-6-use-your-own-database)
- [Troubleshooting](#troubleshooting)
- [For developers](#for-developers)
- [Testing](#testing)
- [FAQ](#faq)

## What you get

Store managers and ops teams ask questions like "Pichle mahine Bengaluru mein kaunse SKU ka stock sabse kam tha?" and wait for someone to run a report. This answers it out loud:

- **Prisma** transcribes the question, Hinglish included.
- **Evon** writes one SQL query, with the values (city, month) passed as parameters, never pasted into the SQL.
- **Guardrails** check it before it runs: one statement, SELECT only, no write or admin keywords, the database opened read-only, SQLite's authorizer allowing reads only, at most 50 rows, and a 3-second time limit.
- **Evon** sums up the rows in the language of the question, and **Timbre** speaks it.

A demo database of made-up sales and stock (10 stores in 5 cities, the last six months) is built on first run. Point `--db` at your own SQLite file to use real data.

## How it fits together

```mermaid
flowchart LR
    Q[Spoken question<br/>Hinglish] --> P[Gnani Prisma v3.0]
    P -- text --> E[Gnani Evon v3.5<br/>SQL + parameters]
    S[(Schema)] --> E
    E --> G{Guardrails<br/>SELECT only, read-only,<br/>row and time limits}
    G -- refused --> X[Clear error]
    G -- safe --> DB[(SQLite<br/>read-only)]
    DB -- rows --> E2[Gnani Evon v3.5<br/>spoken summary]
    E2 --> T[Gnani Timbre v3.0]
    T --> A[answer.wav]
```

## Before you start

- A computer with Windows 10 or later, or macOS 12 or later.
- Your own Gnani API key (see Step 1).
- A microphone, to ask with `--mic`.

## Step 1: Get your Gnani API key

Everything this cookbook makes comes from Gnani's models, so you need your own key. It takes about two minutes, and new accounts get free credits.

1. Open [app.gnani.ai/voice](https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=54-voice-sql-runner) and sign up.
2. Open the **API keys** page and create a key.
3. Copy the key and keep it somewhere private, such as a note only you can see. You'll paste it in Step 5.

Treat the key like a password: don't share it or put it in code you upload.

## Try Gnani in 30 seconds

Before installing anything, hear Gnani speak and listen, with your key from Step 1 and the `curl` command that comes with Windows 10+ and every Mac. Open a terminal (Step 3.3 shows how) and run these one at a time, putting your key in place of `paste-your-key-here`.

**1. Remember your key for this terminal window**

**Windows**

```bat
set GNANI_API_KEY=paste-your-key-here
```

**Mac**

```bash
export GNANI_API_KEY=paste-your-key-here
```

**2. Make Gnani Timbre speak.** It saves and plays `hello.wav`.

**Windows**

```bat
curl -s https://api.vachana.ai/api/v1/tts/inference -H "X-API-Key-ID: %GNANI_API_KEY%" -H "Content-Type: application/json" -d "{\"text\":\"Namaste! Yeh Gnani Timbre ki awaaz hai.\",\"voice\":\"Shivani\",\"model\":\"timbre-v3.0\",\"language\":\"hi-IN\",\"audio_config\":{\"container\":\"wav\",\"sample_rate\":24000}}" -o hello.wav && start hello.wav
```

**Mac**

```bash
curl -s https://api.vachana.ai/api/v1/tts/inference -H "X-API-Key-ID: $GNANI_API_KEY" -H "Content-Type: application/json" -d '{"text":"Namaste! Yeh Gnani Timbre ki awaaz hai.","voice":"Shivani","model":"timbre-v3.0","language":"hi-IN","audio_config":{"container":"wav","sample_rate":24000}}' -o hello.wav && open hello.wav
```

**3. Make Gnani Prisma listen to that file.** It prints the transcript as JSON.

**Windows**

```bat
curl -s https://api.vachana.ai/stt/v3 -H "X-API-Key-ID: %GNANI_API_KEY%" -F audio_file=@hello.wav -F model=prisma-v3.0 -F language_code=indic-auto
```

**Mac**

```bash
curl -s https://api.vachana.ai/stt/v3 -H "X-API-Key-ID: $GNANI_API_KEY" -F audio_file=@hello.wav -F model=prisma-v3.0 -F language_code=indic-auto
```

If you hear the voice and see the words come back, your key works and you're ready for the full cookbook below.

## Step 2: Install Python

Python runs these scripts. You need version 3.9 or later. Not sure if you have it? Carry on to Step 3, and if a command in Step 4 says `command not found` or `not recognized`, come back here.

**Windows**

1. Go to [python.org/downloads](https://www.python.org/downloads/) and click the yellow **Download Python** button.
2. Run the installer. On the first screen, tick **Add python.exe to PATH**, then click **Install Now**.

**Mac**

1. Go to [python.org/downloads](https://www.python.org/downloads/) and click the yellow **Download Python** button.
2. Open the downloaded file and follow the installer.
3. When it finishes, a Finder window opens. Double-click **Install Certificates.command** in it. This lets Python make secure connections.

## Step 3: Open this folder in a terminal

A terminal is a window where you type commands. Each grey box below holds one command: copy it, paste it into the terminal, press **Enter**, and wait until the terminal is ready for the next one (the line ending in `>` or `%` comes back).

> If you're reading this file in a text editor rather than on GitHub, each box shows up as lines starting with three backticks (```). Copy only the command between them, never the backtick lines.

**3.1 Get the files.** On this repository's GitHub page, click the green **Code** button, then **Download ZIP**. Unzip it:

- **Windows:** right-click the ZIP, choose **Extract All**, then **Extract**. (Opening the ZIP without extracting won't work.)
- **Mac:** double-click the ZIP.

**3.2 Find this cookbook's folder.** Inside the unzipped folder, find the folder named `54-voice-sql-runner`.

**3.3 Open a terminal inside it.**

- **Windows:** open the `54-voice-sql-runner` folder in File Explorer. Click the address bar at the top, type `cmd` and press **Enter**. A Command Prompt opens, already inside the folder.
- **Mac:** open **Terminal** (press Cmd+Space, type Terminal, press Enter). Type `cd` followed by a space, but don't press Enter yet. Drag the `54-voice-sql-runner` folder from Finder into the Terminal window, then press **Enter**.

**3.4 Check you're in the right place.**

**Windows**

```bat
dir
```

**Mac**

```bash
ls
```

You should see `README.md` and `app.py` in the list. If not, go back to 3.3.

## Step 4: Install and preview

**4.1 Make a private space for this cookbook** (a virtual environment). This takes a few seconds.

**Windows**

```bat
python -m venv .venv
```

**Mac**

```bash
python3 -m venv .venv
```

**4.2 Turn it on.**

**Windows**

```bat
.venv\Scripts\activate
```

**Mac**

```bash
source .venv/bin/activate
```

You'll now see `(.venv)` at the start of the line. It stays on until you close the terminal.

<details>
<summary><b>Windows: using PowerShell instead of Command Prompt?</b></summary>

Command Prompt (Step 3.3) needs nothing extra. PowerShell blocks the activate command by default and says "running scripts is disabled on this system". Run **one** of these two, then do Step 4.2 again.

**Option A: allow scripts in this window only.** Nothing changes for good. Run it again in every new window.

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
```

**Option B: allow scripts in general.** You run it once and it covers every PowerShell window you open from now on, for your Windows account only. Unsigned scripts downloaded from the internet stay blocked. To undo it later, run `Set-ExecutionPolicy -Scope CurrentUser Undefined -Force`.

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force
```

</details>

**4.3 Install what it needs.** This takes up to a minute.

**Windows**

```bat
pip install -r requirements.txt
```

**Mac**

```bash
pip install -r requirements.txt
```

It ends with `Successfully installed ...`. If you also see `[notice] A new release of pip is available`, ignore it.

**4.4 Run the preview.** It goes through every step with the sample files but sends nothing to Gnani, so it needs no key. It builds the demo database, runs a real query on it, and simulates Prisma, Evon and Timbre.

**Windows**

```bat
python app.py --dry-run
```

**Mac**

```bash
python3 app.py --dry-run
```

You should see something like this (numbers can differ slightly):

```text
Built the demo database at /tmp/tmpueurq08b/54-voice-sql-runner/data/shop.db
Question: पिछले महीने Bengaluru में किस SKU का stock सबसे कम था?
          (pichhale maheene Bengaluru men kis SKU kaa stock sabase kam thaa?)
SQL: SELECT p.sku, p.name, SUM(i.closing_stock) AS stock FROM inventory i JOIN products p ON p.sku = i.sku JOIN stores s ON s.store_id = i.store_id WHERE s.city = ? AND i.month = ? GROUP BY p.sku, p.name ORDER BY stock ASC LIMIT 1
Params: ['Bengaluru', '2026-11']
sku | name | stock
SKU-301 | Wireless earbuds | 82
Answer: (preview) पिछले महीने बेंगलुरु में सबसे कम स्टॉक वाला SKU ऊपर दी गई तालिका में है।
        ((preview) pichhale maheene bengaluru men sabase kam stok vaalaa SKU oopar dee gaee taalikaa men hai.)
Spoken answer: out/dry-run/sql/answer.wav
[dry run] 2 request(s), 82 characters, 6.6 s of audio, 2 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice?utm_source=github&utm_medium=cookbook&utm_campaign=gnani-cookbooks&utm_content=54-voice-sql-runner , then run the same command without --dry-run.
```

## Step 5: Run it with your key

**5.1 Run it for real.**

**Windows**

```bat
python app.py
```

**Mac**

```bash
python3 app.py
```

The first time, it asks for your key. Paste the key from Step 1 and press **Enter**. Nothing shows while you paste, which is normal; on Windows, right-click to paste. It checks the key with Gnani and saves it in a file called `.env` in this folder, so you only do this once. Never share `.env` or upload it to GitHub.

It prints the question (with a romanised line), the SQL and its values, the rows, and the answer, then speaks it. The answer is also saved as `out/sql/answer.wav`.

Type a question instead: `python app.py --ask "Chennai mein last month top 3 products by revenue?"`. Ask out loud: `python app.py --mic`.

**5.2 Open the result.**

**Windows**

```bat
start out\sql\answer.wav
```

**Mac**

```bash
open out/sql/answer.wav
```

**If the key step doesn't work.** Press **Ctrl+C** to stop. Then put the key in the settings file yourself, with these two commands:

**Windows**

```bat
copy .env.example .env
```

**Mac**

```bash
cp .env.example .env
```

**Windows**

```bat
notepad .env
```

**Mac**

```bash
open -e .env
```

In the window that opens, paste your key straight after `GNANI_API_KEY=` with no spaces, so the line looks like `GNANI_API_KEY=abc123...`. Save, close the window, and run the Step 5.1 command again.

**Coming back later.** Open a terminal in this folder again (Step 3.3), turn the virtual environment back on (Step 4.2), then run the command you want. You don't need to repeat 4.1 or 4.3.

## Step 6: Use your own database

On a Mac, type `python3` wherever this section says `python`.

Run `python app.py --db path/to/your.db --mic`. Any SQLite file works; the schema and two example rows from each table are shown to Evon so it can write queries.

- Use clear table and column names (`sales.revenue`, `stores.city`); they help Evon more than anything else.
- For Postgres or MySQL, export a read-only copy to SQLite, or adapt `run_readonly` to use a read-only database user.

Try a question that should be refused, like "delete the sales table": it is blocked before it reaches the database.

## Troubleshooting

| If you see | Do this |
|---|---|
| `running scripts is disabled on this system` (Windows) | You're in PowerShell, which blocks the activate command by default. Type `cmd`, press **Enter**, and do Step 4.2 again, or use one of the two PowerShell options under Step 4.2. |
| `'python' is not recognized` (Windows) or `command not found: python3` (Mac) | Python isn't installed, or the terminal was open before you installed it. Redo Step 2 (on Windows, tick **Add python.exe to PATH**), then close the terminal and open a new one. |
| `A Mac pop-up asks to install command line developer tools` | Click **Install**, wait for it to finish, then run the command again. |
| `No such file or directory` or `The system cannot find the path specified` after `cd` | The folder isn't where the command expects. Use the drag-and-drop or address-bar method in Step 3.3 instead. |
| `can't open file ... No such file or directory` when running a `.py` command | The terminal isn't inside this cookbook's folder. Check with Step 3.4: you should see `README.md` in the list. |
| `No module named ...` | The virtual environment is off. Do Step 4.2 again (you should see `(.venv)`), then Step 4.3. |
| `error: externally-managed-environment` when installing | The virtual environment is off. Do Step 4.2 first, then run Step 4.3 again. |
| `[notice] A new release of pip is available` | Nothing is wrong. You can ignore it. |
| `SSL: CERTIFICATE_VERIFY_FAILED` (Mac) | Open Finder > Applications > the Python 3 folder, double-click **Install Certificates.command**, then run the command again. |
| `It asks for the key again, or says the key was not accepted` | Use the settings-file method under "If the key step doesn't work" in Step 5. |
| `Error: the model did not write a query` | Ask more specifically, naming the thing you want (stock, revenue, city, month). |
| `Error: blocked a query with more than one statement` | The guardrails refused a query that wasn't a single read. Rephrase the question as a question about data. |
| `Error: blocked a query that is not a SELECT` | The guardrails refused a query that wasn't a single read. Rephrase the question as a question about data. |
| `Error: blocked a query with a write or admin keyword` | The guardrails refused a query that wasn't a single read. Rephrase the question as a question about data. |
| `Error: the query was refused or failed (...)` | Rephrase the question; the printed SQL shows what Evon tried. |
| `Error: database not found` | Check the path passed with `--db`. |
| `Error: audio file not found` | Check the file name and that you are in this cookbook's folder (Step 3). |
| `Error: no question was heard` | Check the recording has speech, or type the question with `--ask`. |
| `Error: the query's placeholders didn't match its values` | Run it again or rephrase the question. |
| `Error: GNANI_API_KEY is not set` | Do Step 1 to get a key, then run the command again and paste it when asked. |
| `Error: the Gnani API returned 401` | The key is wrong or was deleted. Copy it again from app.gnani.ai into `.env`. |
| `Error: the Gnani API returned 403` | The message says which: the key is no longer active (copy a fresh one from app.gnani.ai into `.env`), or it has no access to this service (ask Gnani to turn it on). If neither helps, check your credits there. |
| `Error: the Gnani API returned 429` | Too many requests at once. The script already retries; wait a minute and run it again. |
| `Error: could not reach the Gnani API` | Check your internet connection, VPN or office proxy, then run it again. |
| `Error: microphone input needs the sounddevice package` | Run `pip install sounddevice` with the virtual environment turned on (Step 4.2). |
| `The microphone hears nothing` | On a Mac, open System Settings > Privacy & Security > Microphone and turn on Terminal, then close and reopen Terminal. On Windows, open Settings > Privacy > Microphone and allow desktop apps. Use headphones so it doesn't hear its own voice. |

## For developers

### How it works

1. The question is transcribed by `POST /stt/v3` (`model: prisma-v3.0`, `format: codemix`).
2. Evon (`evon-v3.5`) gets the schema (with example rows), today's date and what "last month" means, and returns JSON: `sql`, `params`, `meaning`.
3. `check_sql` refuses anything with more than one statement, anything not starting with SELECT or WITH, and write or admin keywords. Words inside quotes are data, so a product called 'Update Kit' is fine. The parameter count must match the `?` placeholders.
4. `run_readonly` opens the file with `mode=ro`, installs an authorizer that allows only SELECT, READ and FUNCTION, wraps the query in `SELECT * FROM (...) LIMIT 50`, and stops it after 3 seconds.
5. Evon writes a one- or two-sentence answer in the question's language; Timbre (`timbre-v3.0`) speaks it.

### Options

Run `python app.py --help` for the same list.

| Option | Default | What it does |
|---|---|---|
| `audio` | `public/sample.wav` | spoken question |
| `--ask` | - | type the question instead of speaking it |
| `--mic` | off | ask with your microphone |
| `--db` | `data/shop.db` | SQLite database (the demo one is built if missing) |
| `--voice` | `Kalpana` | Timbre voice for the answer |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

### How Gnani Evon v3.5 is used here

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon returns JSON with the SQL, its parameter values and a plain-English meaning. The SQL is then checked by code before it runs.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Change it

- **Charts.** Save the rows as CSV and draw a chart for questions about trends.
- **Business words.** Add a glossary to the Evon prompt ("stock" means `inventory.closing_stock`, "last quarter" means ...).
- **Phone access.** Put it behind cookbook 46's realtime loop so managers can ask by phone.
- **Audit log.** `out/sql/last_query.json` records every question, query and result; append them to a log instead.

### Production notes

- **Defence in depth.** Keep all the guardrails, and also give it a read-only database user or a read-only copy.
- **Sensitive tables.** Leave tables with personal data out of the database it can see.
- **Check answers.** The printed SQL and rows are there so a person can verify the spoken answer.

The shared client `gnani.py` paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is copied into cookbooks 46 to 57: if you fix it in one, copy the fix to the others.

## Testing

`TESTING.md` in this folder lists what to check by hand. To run the automatic check:

**Windows**

```bat
python tests/test_smoke.py
```

**Mac**

```bash
python3 tests/test_smoke.py
```

It runs the sample in preview mode. Add `--live` to run it for real with your key.

## FAQ

**Can it change or delete data?**
No. Only single SELECT queries pass the checks, and the database is opened read-only.

**Can I ask in Hinglish?**
Yes. Prisma hears Hindi-English code-mix and Evon understands it.

**Does it work with my database?**
Any SQLite file, with `--db`. For other databases, use a read-only copy.

**Can I type instead of speaking?**
Yes, with `--ask "your question"`.

**What does "last month" mean?**
The last full calendar month before today; the prompt tells Evon the exact month.

---

Last tested: 2026-12-21. Dry run, and a live run against the Gnani API on the sample recordings (Windows, Python 3.14).
