# Voice SQL runner

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Ask your database a question out loud in Hindi, English or both, and hear the answer. It can only read, never change, your data.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows a spoken question, the query it became, and the row it found.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Intermediate. No coding needed for the sample. For your own data you need an SQLite file |
| **Language of the sample** | Hindi mixed with English (Hinglish). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. A microphone to ask your own questions |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [If something goes wrong](#if-something-goes-wrong)
9. [How it works, in one picture](#how-it-works-in-one-picture)
10. [For developers: how the code works](#for-developers-how-the-code-works)
11. [Privacy](#privacy)
12. [Next steps](#next-steps)
13. [Common questions](#common-questions)

## What this does, in plain words

A **database** holds your sales or stock in tables. **SQL** is the language for asking it questions. Most store managers don't write SQL, so they wait for someone to run a report. With this program they just ask.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [public/sample.wav](public/sample.wav) | A spoken question. | `पिछले महीने Bengaluru में किस SKU का stock सबसे कम था?` ("Which SKU had the lowest stock in Bengaluru last month?") |
| A database | Your tables. The first run builds a made-up one: 10 stores in 5 cities, with six months of sales and stock. | `data/shop.db` |

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | The question becomes text. | **Prisma**, Gnani's speech-to-text service |
| 2 | The text becomes one SQL query. | **Evon**, Gnani's AI writing model |
| 3 | The query is checked, then run. | None. It happens on your computer |
| 4 | The rows become a short answer in the language of the question. | **Evon** |
| 5 | The answer is spoken. | **Timbre 3**, Gnani's text-to-speech service |

**It can't change your data.** The program allows one reading query at a time, opens the database as read-only, returns 50 rows at most and stops after 3 seconds.

**You get:**

| You get | What it is |
|---|---|
| `answer.wav` | The spoken answer. |
| `last_query.json` | The question, the SQL, the rows and the answer, so a person can check them. |

## Which languages does this work with?

| You ask in | What to expect |
|---|---|
| **Hindi mixed with English** | **Recommended.** This is what the sample uses and what was tested. |
| Only Hindi, or only English | Should work, but not tested. |
| Another Indian language | Not tested. |

You don't choose a language: the answer comes back in the language of the question. In the terminal, Hindi is also shown in English letters.

**Why is the sample in Hinglish?** That is how many store managers would ask: a Hindi sentence with words like "stock" and "SKU".

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [app.py](app.py) | **The program itself.** You run this. | No |
| [public/sample.wav](public/sample.wav) | **The sample question**, 5 seconds. A Timbre 3 voice, not a real person. | No |
| [public/sample.ref.txt](public/sample.ref.txt) | The question's words, used by the test run. | No |
| `data/shop.db` | Appears after your first run. The made-up shop database. | No. Use your own instead ([how](#use-your-own-database)) |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. The spoken answer and the last query are saved here. Test runs are kept apart, in `out/dry-run`. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key, with LLM access

This is a password that lets the program use Gnani's services through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

Your key needs **LLM access**, so it can use Evon. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The test run in [Step 4](#step-4-do-a-test-run) doesn't need a key at all.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`054-voice-sql-runner`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

**Check that Python works.** Type this into the terminal and press **Enter**:

**Windows:**

```powershell
python --version
```

**Mac:**

```bash
python3 --version
```

**You should see** something like `Python 3.14.0`. If you see an error instead, see [If something goes wrong](#if-something-goes-wrong).

### 4. Later: a microphone

To ask questions out loud ([Step 7](#step-7-optional-ask-your-own-question)). You can also type them. **You don't need one for the first run.**

## How to copy the commands in this guide

Every command is shown in a grey box. Here is how to use them:

1. **Use only the boxes for your computer.** Each step has a box under **Windows:** and a box under **Mac:**. Windows users type into PowerShell, Mac users into Terminal.
2. **One box is one command.** Copy it, paste it into the terminal, press **Enter**, and wait until it finishes before the next box.
3. **Copy only the command itself.** On GitHub, click the copy icon in the top-right corner of the box. That copies exactly the right text.
4. **Seeing the raw file?** Then each box looks like the example below. **Don't copy the first and last lines** (the ones with three backticks and words like `powershell`, `bash` or `text`). They only mark where the box starts and ends. Copy just the line in between.

   ````text
   ```powershell          <- don't copy this line
   python --version       <- copy only this line
   ```                    <- don't copy this line
   ````

5. **Boxes headed "You should see" are not commands.** They show what the terminal prints back, so you can check it worked. Don't type them.

## Run it, step by step

All steps happen in **the same terminal window** you opened in [Before you start](#3-a-terminal-open-in-this-folder).

### Step 1: Make a private Python space

This creates a folder called `.venv` that keeps this program's add-ons separate from the rest of your computer.

**1a. Create the space** (only once):

**Windows:**

```powershell
python -m venv .venv
```

**Mac:**

```bash
python3 -m venv .venv
```

**1b. Switch it on:**

**Windows:** PowerShell blocks this command by default, so first run **one** of these two. If you already chose Option B, skip this part.

**Option A: allow scripts in this window only.** Nothing changes for good. Run it again in every new window.

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
```

**Option B: allow scripts in general.** You run it once and it covers every PowerShell window you open from now on, for your Windows account only. Unsigned scripts downloaded from the internet stay blocked. To undo it later, run `Set-ExecutionPolicy -Scope CurrentUser Undefined -Force`.

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force
```

Then switch it on:

```powershell
.venv\Scripts\activate
```

**Mac:**

```bash
source .venv/bin/activate
```

**You should see** `(.venv)` at the start of the line. That means it worked.

> **Important:** every time you open a **new** terminal to use this cookbook, run **1b** again (on Windows, with Option A first, unless you chose Option B). You don't need to repeat 1a.
>
> **Windows:** if you still see "running scripts is disabled on this system", see [If something goes wrong](#if-something-goes-wrong).

### Step 2: Install the add-ons

Check the line still starts with `(.venv)`, then run:

**Windows:**

```powershell
python -m pip install -r requirements.txt
```

**Mac:**

```bash
python3 -m pip install -r requirements.txt
```

This reads [requirements.txt](requirements.txt) and downloads what's listed. It takes about a minute.

**You should see** a last line starting with `Successfully installed`.

### Step 3: Add your API key

**3a. Make your own copy of the key template:**

**Windows:**

```powershell
copy .env.example .env
```

**Mac:**

```bash
cp .env.example .env
```

**3b. Open it in a text editor:**

**Windows:**

```powershell
notepad .env
```

**Mac:**

```bash
open -e .env
```

**3c. Paste your key** right after the `=` sign, so the line looks like this (with your real key):

```text
GNANI_API_KEY=vach_abc123yourkeyhere
```

No quotes and no spaces. The lines that start with `#` are notes and advanced settings. **Leave them as they are.** Evon uses the same Gnani key, so there is nothing else to fill in. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.
>
> **Skipped this step?** The first real run asks for your key, checks it and saves it in `.env` for you. Nothing shows while you paste, which is normal.

### Step 4: Do a test run

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. It builds the sample database and runs a real query on it.

**Windows:**

```powershell
python app.py --dry-run
```

**Mac:**

```bash
python3 app.py --dry-run
```

**You should see** the question, the query, the row it found and the answer:

```text
Built the demo database at C:\...\054-voice-sql-runner\data\shop.db
Question: पिछले महीने Bengaluru में किस SKU का stock सबसे कम था?
          (pichhale maheene Bengaluru men kis SKU kaa stock sabase kam thaa?)
SQL: SELECT p.sku, p.name, SUM(i.closing_stock) AS stock FROM inventory i JOIN products p ON p.sku = i.sku JOIN stores s ON s.store_id = i.store_id WHERE s.city = ? AND i.month = ? GROUP BY p.sku, p.name ORDER BY stock ASC LIMIT 1
Params: ['Bengaluru', '2026-11']
sku | name | stock
SKU-301 | Wireless earbuds | 82
Answer: (preview) पिछले महीने बेंगलुरु में सबसे कम स्टॉक वाला SKU ऊपर दी गई तालिका में है।
        ((preview) pichhale maheene bengaluru men sabase kam stok vaalaa SKU oopar dee gaee taalikaa men hai.)
Spoken answer: out\dry-run\sql\answer.wav
[dry run] 2 request(s), 82 characters, 4.8 s of audio, 2 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) The query and the answer are ready-made for the test. The row (`SKU-301`, 82 left) really comes from the sample database.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python app.py
```

**Mac:**

```bash
python3 app.py
```

It takes a few seconds, then speaks the answer. **You should see** these lines:

| Line | What it means |
|---|---|
| `Question:` | What Prisma heard, and the same in English letters. |
| `SQL:` | The query Evon wrote. |
| `Params:` | The values it uses, such as the city and the month. |
| The rows | What the database returned. |
| `Answer:` | What is spoken. |

Evon may write the query a little differently each time. **Compare the answer with the rows:** the rows are the facts.

### Step 6: Listen to the answer

Open the `out` folder inside this folder, then `sql`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **answer.wav** | The spoken answer. | Double-click to play. |
| **last_query.json** | The question, query, rows and answer. | Open in any text editor. |

Open it from the terminal:

**Windows:**

```powershell
explorer out\sql
```

**Mac:**

```bash
open out/sql
```

The next question replaces both files.

### Step 7 (optional): Ask your own question

**Type it:**

**Windows:**

```powershell
python app.py --ask "Chennai mein last month top 3 products by revenue?"
```

**Mac:**

```bash
python3 app.py --ask "Chennai mein last month top 3 products by revenue?"
```

**Or say it** into your microphone, then pause:

**Windows:**

```powershell
python app.py --mic
```

**Mac:**

```bash
python3 app.py --mic
```

Then try one it should refuse, such as "delete the sales table". It never reaches the database.

## Make it your own

### Use your own database

It works with any **SQLite** file, a database kept in a single file.

1. **Copy your file into this folder** as `my_shop.db`.
2. **Ask it something:**

**Windows:**

```powershell
python app.py --db my_shop.db --ask "your question"
```

**Mac:**

```bash
python3 app.py --db my_shop.db --ask "your question"
```

- **The table and column names, and two example rows from each table, are sent to Evon** so it can write the query. Leave out tables with personal data.
- **Clear names help the most:** `sales.revenue` and `stores.city`, not `t1.c4`.
- **For Postgres or MySQL,** export a copy to SQLite, or ask a developer to adapt `run_readonly()`.

### Change the voice

Add `--voice` and a name, for example `--voice Avinash`.

#### The 13 voices

Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Pick one that says numbers clearly.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'numpy'`, `No module named 'requests'` or another `No module named ...` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `error: externally-managed-environment` (Mac) | `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `can't open file ... No such file or directory` | The terminal is in a different folder. | Open the terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) again. |
| `[notice] A new release of pip is available` | Nothing is wrong. | Ignore it. |
| `SSL: CERTIFICATE_VERIFY_FAILED` (Mac) | Python can't make secure connections yet. | Open **Finder > Applications**, then the Python folder, and double-click **Install Certificates.command**. Then run the command again. |
| `Error: GNANI_API_KEY is not set. ...` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Paste your key here and press Enter` | There is no key in `.env` yet, so the program is asking for it. | Paste your key and press **Enter**. Nothing shows as you paste. Or press **Ctrl + C** and do [Step 3](#step-3-add-your-api-key). |
| `Sorry, Gnani says this key is not valid ...` | The key was mistyped, or only part of it was copied. | Copy the whole key again from [app.gnani.ai](https://app.gnani.ai). |
| `Error: the Gnani API returned 401 ...` or `403` | The key is wrong or no longer active, or it has no access to this service. The rest of the line says which. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`, or ask Gnani to turn the service on. |
| `Error: the Gnani API returned 429 ...` | Too many requests at once. The program already tried again by itself. | Wait a minute and run the same command. |
| `Error: Evon returned 403. ...` (or `401`) | Your key has no access to Evon, or is no longer active. The rest of the line says which. | Ask Gnani to turn on LLM access for your key, or copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: the LLM call failed (...)` | Evon could not answer, or an advanced `LLM_` line in `.env` is wrong. | Wait a minute and run it again. If you changed an `LLM_` line, put it back as in [.env.example](.env.example). |
| `Error: the LLM did not return valid JSON. ...` | Evon's answer was cut short or badly formed. | Run the same command again. |
| A message that you could not reach the Gnani API | Your internet is off, or a company network is blocking the connection. | Check your connection, VPN or office proxy, then run it again. |
| `Error: the model did not write a query. ...` | The question was too vague. | Name what you want: stock, revenue, a city, a month. |
| `Error: blocked a query with more than one statement.`, `... that is not a SELECT.` or `... with a write or admin keyword.` | The safety checks stopped it, because it wasn't a single reading query. Nothing was changed. | Ask it as a question about your data. |
| `Error: the query was refused or failed (...)` | The database didn't accept the query. | Say it another way. The printed SQL shows what Evon tried. |
| `Error: the query's placeholders didn't match its values. ...` | Evon's query was badly formed. | Run it again. |
| `Error: database not found ...` | The file after `--db` doesn't exist. | Check the name. |
| `Error: audio file not found ...` | The recording's name is misspelled, or it is in another folder. | Check the name. |
| `Error: no question was heard.` | The recording is silent, or the microphone is off. | Play the recording, or type the question with `--ask`. |
| `error: argument --voice: invalid choice: ...` | The voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: microphone input needs the sounddevice package. ...` | One add-on is missing. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| The microphone hears nothing | The terminal isn't allowed to use the microphone. | **Windows:** open **Settings > Privacy & security > Microphone** and allow desktop apps. **Mac:** open **System Settings > Privacy & Security > Microphone**, turn on Terminal, then close and reopen it. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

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

Reading it left to right:

1. **Spoken question** is a recording, your microphone or typed text.
2. **Prisma** turns it into text.
3. **Evon** writes the SQL, helped by the **schema** (the names of your tables and columns).
4. **Guardrails** check the query. Anything but a single reading query is refused.
5. **SQLite, read-only** runs it and returns the rows.
6. **Evon** sums up the rows, and **Timbre** speaks the answer.

## For developers: how the code works

The program is [app.py](app.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `build_demo_db()` | Makes the sample shop database. |
| `schema_text()` | Lists the tables, columns and example rows for Evon. |
| `check_sql()` | Refuses anything that isn't one SELECT. |
| `run_readonly()` | Opens the file read-only, with a row limit and a time limit. |
| `main()` | Connects the steps and saves the result. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. The question is transcribed by `POST /stt/v3` (`model: prisma-v3.0`, `format: codemix`).
2. Evon (`evon-v3.5`) gets the schema (with example rows), today's date and what "last month" means, and returns JSON: `sql`, `params`, `meaning`.
3. `check_sql` refuses anything with more than one statement, anything not starting with SELECT or WITH, and write or admin keywords. Words inside quotes are data, so a product called 'Update Kit' is fine. The parameter count must match the `?` placeholders.
4. `run_readonly` opens the file with `mode=ro`, installs an authorizer that allows only SELECT, READ and FUNCTION, wraps the query in `SELECT * FROM (...) LIMIT 50`, and stops it after 3 seconds.
5. Evon writes a one- or two-sentence answer in the question's language; Timbre (`timbre-v3.0`) speaks it.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon returns JSON with the SQL, its parameter values and a plain-English meaning. The SQL is then checked by code before it runs.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **Charts.** Save the rows as CSV and draw a chart for questions about trends.
- **Business words.** Add a glossary to the Evon prompt ("stock" means `inventory.closing_stock`, "last quarter" means ...).
- **Phone access.** Put it behind cookbook 46's realtime loop so managers can ask by phone.
- **Audit log.** `out/sql/last_query.json` records every question, query and result; append them to a log instead.

### Before you use it for real

- **Defence in depth.** Keep all the guardrails, and also give it a read-only database user or a read-only copy.
- **Sensitive tables.** Leave tables with personal data out of the database it can see.
- **Check answers.** The printed SQL and rows are there so a person can verify the spoken answer.

### Test your changes

This copies the folder to a temporary place, runs the sample there as a test run, and prints `PASS` or `FAIL`. Nothing is sent to Gnani:

**Windows:**

```powershell
python tests/test_smoke.py
```

**Mac:**

```bash
python3 tests/test_smoke.py
```

Add `--live` to run it for real with your key. [TESTING.md](TESTING.md) lists what to check by hand.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `audio` | `public/sample.wav` | spoken question |
| `--ask` | - | type the question instead of speaking it |
| `--mic` | off | ask with your microphone |
| `--db` | `data/shop.db` | SQLite database (the demo one is built if missing) |
| `--voice` | `Kalpana` | Timbre voice for the answer |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

`python app.py --help` prints the same list.

## Privacy

Your question, the names of your tables and columns, two example rows from each table, and the rows found are all sent to Evon. **Don't point it at tables with personal data.** The database file itself stays on your computer. The sample voices are Timbre 3 voices, not real people. The shop data is made up.

> **Last tested:** 21 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` on the sample files, Windows, Python 3.14. 

## Next steps

Other Gnani cookbooks that build on this one:

- **Realtime voice agent with interruption handling**, to let people ask by phone
- **Voice search for a product catalogue**, to find products by voice without a database
- **Support agent grounded in your docs**, for questions about documents instead of numbers

## Common questions

- **Can it change or delete data?** No. Only single SELECT queries pass the checks, and the database is opened read-only.
- **Can I ask in Hinglish?** Yes. Prisma hears Hindi-English code-mix and Evon understands it.
- **Does it work with my database?** Any SQLite file, with `--db`. For other databases, use a read-only copy.
- **Can I type instead of speaking?** Yes, with `--ask "your question"`.
- **What does "last month" mean?** The last full calendar month before today; the prompt tells Evon the exact month.

<details>
<summary><strong>Full script</strong> (the whole of app.py, for reading on the web)</summary>

```python app.py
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

    python app.py --dry-run                           # preview with public/sample.wav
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
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre")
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
```

</details>
