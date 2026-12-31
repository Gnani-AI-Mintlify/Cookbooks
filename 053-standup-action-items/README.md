# Standup to decisions, blockers and tickets

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn the recording of a Hinglish team standup into decisions, blockers and tasks with owners and dates, ready for Slack, Linear or Jira.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows a 36-second standup and the notes made from it.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Intermediate. No coding needed |
| **Language of the sample** | Hindi mixed with English (Hinglish). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. For your own standup: a recording under 10 MB. Slack, Linear or Jira only if you want to post there |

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

A **standup** is a short daily meeting where each person says what they did, what they'll do and what is in their way. In many Indian teams it sounds like "API latency spike ho rahi hai, Thursday tak fix push kar denge". This program writes the notes.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [public/sample.wav](public/sample.wav) | The recording. | Rahul, Priya and Arjun, a made-up team |
| [data/glossary.txt](data/glossary.txt) | Your team's jargon, so it is spelled right. | `webhook`, `p95` |

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | The recording becomes text, with who spoke and when. | **Prisma**, Gnani's speech-to-text service |
| 2 | Decisions, blockers and tasks are picked out. | **Evon**, Gnani's AI writing model |
| 3 | "Thursday tak" becomes a real date and is checked against what was said. | None. It happens on your computer |

**You get:**

| You get | What it is |
|---|---|
| `slack_digest.md` | The notes to read: decisions, blockers and tasks, each with the minute it was said. |
| `transcript.txt` | Everything that was said. |
| `notes.json` | The same notes for a program, plus what each person did and is doing. |
| `slack_payload.json`, `linear_issues.json`, `jira_issues.json` | The notes in the form Slack, Linear and Jira expect. |

**Nothing is posted anywhere** unless you add your keys and `--post`.

## Which languages does this work with?

| The team speaks | What to expect |
|---|---|
| **Hindi mixed with English** | **Recommended.** This is what the sample uses and what was tested. |
| Only Hindi, or only English | Should work, but not tested. |
| Other Indian languages | Not supported: the program listens for Hindi and English. |

The notes are always written in English.

**Why is the sample in Hinglish?** That is how many Indian engineering teams talk: Hindi sentences full of English technical words.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [app.py](app.py) | **The program itself.** You run this. | No |
| [data/glossary.txt](data/glossary.txt) | **Your team's jargon**, one term per line. | **Yes**, for your own team ([how](#add-names-or-jargon)) |
| [public/sample.wav](public/sample.wav) | **The sample standup**, 36 seconds. Timbre 3 voices, not real people. | No |
| [public/sample.ref.txt](public/sample.ref.txt) | The words of the standup, used by the test run. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. The transcript, notes and issue files are saved here. Test runs are kept apart, in `out/dry-run`. | No |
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

- **Windows:** open this folder (`053-standup-action-items`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. Every file is really made, so you can open them.

**Windows:**

```powershell
python app.py --dry-run
```

**Mac:**

```bash
python3 app.py --dry-run
```

**You should see** the transcript, then the notes (the dates follow today's date):

```text
  transcribing: COMPLETED
[00:00] Rahul: ठीक है, standup शुरू करते हैं। मैं Rahul। कल मैंने payment webhook का retry logic merge किया। आज load test चलाऊँगा।
[00:09] Priya: Priya here। API latency spike हो रही है, p95 अब 800 ms तक जा रहा है। Thursday तक fix push कर देंगे। Blocker यह है कि staging database का access नहीं है।
[00:21] Arjun: Arjun। मैंने तय किया है कि हम Redis cache वापस लाएँगे, Postgres read replica नहीं। Priya का access मैं आज शाम तक दिलवा दूँगा।
[00:30] Rahul: ठीक है। और release अगले Monday ही रहेगी, freeze Friday को।

*Engineering standup · Tue 29 Dec*

*Decisions*
• (preview) Bring back the Redis cache instead of a Postgres read replica _(Arjun, 00:27)_
• (preview) Release stays next Monday; code freeze on Friday _(Rahul, 00:38)_

*Blockers*
• (preview) No access to the staging database _(Priya, 00:12)_

*Tasks*
• *Priya*: (preview) Fix API latency spike (p95 at 800 ms) (due 2026-12-31) _(00:12)_
• *Arjun*: (preview) Get Priya access to the staging database (due 2026-12-29) _(00:27)_
• *Rahul*: (preview) Run load test on payment webhook retries (due 2026-12-29) _(00:00)_

Files in out\dry-run\standup: transcript.txt, notes.json, slack_digest.md, slack_payload.json, linear_issues.json, jira_issues.json
[dry run] 2 request(s), 35.5 s of audio, 1 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) The notes are made up for the test, so they are marked `(preview)`.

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

The recording goes to Prisma as a job. It usually takes under a minute, but can wait in Gnani's queue for a few, so leave it running. **You should see** the transcript, then the notes written by Evon. On our run it told the three people apart and found the blocker and five tasks.

**Read the dates before you rely on them.** Evon can mix up two days said close together. If the day isn't clear, the note says "check the date" instead of guessing.

### Step 6: Read the notes

Open the `out` folder inside this folder, then `standup`. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **slack_digest.md** | The notes. | Any text editor. |
| **transcript.txt** | Everything that was said, with names and times. | Any text editor. |
| **notes.json** | The notes for a program. | Any text editor. |
| **slack_payload.json**, **linear_issues.json**, **jira_issues.json** | What `--post` would send. | Any text editor. |

Open it from the terminal:

**Windows:**

```powershell
explorer out\standup
```

**Mac:**

```bash
open out/standup
```

When you run it again, the earlier files move to a folder called `earlier_DATE-TIME`, with any changes you made.

## Make it your own

### Use your own standup

1. **Record the meeting** with any app, and tell everyone you're recording.
2. **Copy the recording into this folder** as `my_standup.m4a`.
3. **Run it:**

**Windows:**

```powershell
python app.py my_standup.m4a --names "Rahul,Priya,Arjun"
```

**Mac:**

```bash
python3 app.py my_standup.m4a --names "Rahul,Priya,Arjun"
```

**The file must be under 10 MB.** A phone recording can pass that in 10 minutes. [ffmpeg](https://ffmpeg.org/download.html), a free tool, makes a smaller copy that fits about 40 minutes (the same command on Windows and Mac):

```bash
ffmpeg -i my_standup.m4a -vn -ac 1 -ar 16000 -b:a 32k my_standup.mp3
```

Change `32k` to `16k` for up to 80 minutes.

### Add names or jargon

You can give one or the other, not both:

| Give it | How | Best when |
|---|---|---|
| **Names**, up to 4 people | `--names "Rahul,Priya,Arjun"` | You want the right owner on every task. |
| **Jargon** | One term per line in [data/glossary.txt](data/glossary.txt) | Technical words come out wrong. |

### Post the notes to Slack, Linear or Jira

1. **Add your keys to `.env`.** You only need the lines for the tools you use:

| Tool | Lines to add |
|---|---|
| Slack | `SLACK_WEBHOOK_URL` (from a Slack incoming webhook) |
| Linear | `LINEAR_API_KEY` and `LINEAR_TEAM_ID` |
| Jira | `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` and `JIRA_PROJECT_KEY` |

2. **Run it once without `--post`** and read the notes.
3. **Run it again with `--post`.** This makes real messages and tickets that your team will see:

**Windows:**

```powershell
python app.py my_standup.m4a --post
```

**Mac:**

```bash
python3 app.py my_standup.m4a --post
```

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
| `Error: recording not found ...` | The file name is misspelled, or the file is in another folder. | Check the name and that the file is in this folder. |
| `Error: glossary file not found ...` | The file after `--glossary` doesn't exist. | Check the name. |
| `Error: ... is over 10 MB. ...` | The recording is too big to send. | Make a smaller copy ([how](#use-your-own-standup)). |
| `Error: the recording could not be transcribed (...)` | Prisma could not read it. It is usually silent or not an audio file. | Play the file to check it. |
| People are called `Speaker 1`, `Speaker 2` | Nobody said their name, so the program can't tell who is who. | Add `--names`. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
    A[Standup recording<br/>Hinglish] --> B[Gnani Prisma v3.0 Batch<br/>speakers + timestamps<br/>team jargon]
    B -- "[00:11] Priya: ..." --> E[Gnani Evon v3.5<br/>decisions, blockers,<br/>tasks, owners]
    E --> D[Due dates<br/>resolved in code]
    D --> S[Slack digest<br/>+ Block Kit JSON]
    D --> L[Linear issues]
    D --> J[Jira issues]
    S -. --post .-> SL[(Slack)]
    L -. --post .-> LI[(Linear)]
    J -. --post .-> JI[(Jira)]
```

Reading it left to right:

1. **Standup recording** is your audio file.
2. **Prisma** returns what was said, by whom and when. Your jargon helps it spell technical words.
3. **Evon** picks out decisions, blockers, tasks and owners.
4. **Due dates resolved in code** turns "Thursday" into a date and checks it against that part of the recording.
5. **Slack digest, Linear issues and Jira issues** are made from the same notes.
6. **The dotted lines** happen only with `--post`.

## For developers: how the code works

The program is [app.py](app.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `checked_due()`, `due_date()` | Work out each date and check it against the words said at that time. |
| `ask_decisions()` | A second, shorter question when Evon lists no decisions. |
| `slack_blocks()`, `linear_issues()`, `jira_issues()` | Turn the notes into what each tool expects. |
| `post_all()` | Sends them, only with `--post`. |
| `keep_earlier()` | Moves the last run's files aside. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. The recording goes to Prisma v3.0 Batch (`POST /stt/v3/batch/jobs`) with `with_diarization`, `format: codemix`, `language_code: hi-IN,en-IN`, and either `speaker_names` or your glossary as `keyterms`.
2. Segments become lines like `[00:11] Priya: ...`. If speakers are only numbered, Evon works out names from what is said.
3. Evon (`evon-v3.5`) returns decisions, blockers, tasks and people as JSON. Decisions, blockers and tasks each have a timestamp. If it lists no decisions, one more short question asks for just those, so some runs make two Evon calls.
4. Due dates are worked out in code. The code checks each one against the day said in that part of the recording, because Evon can send a day nobody said, or a date that is days wrong. "Next Monday" means the Monday of next week. If the day isn't clear, there is no due date: the digest and the ticket show the words and say "check the date". The Slack Block Kit message, Linear `issueCreate` inputs and Jira REST v3 issue bodies are built from the same data. Each ticket's description ends or starts with where it came from: "From standup at 00:12. Owner: Priya." `linear_issues.json` and `jira_issues.json` hold exactly what `--post` sends (Linear also gets your team ID).
5. With `--post`, each is sent with the keys in `.env`; without them, nothing leaves your computer except the Gnani calls.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon returns JSON lists of decisions, blockers, tasks and per-person updates. All but the per-person updates have a timestamp from the transcript.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **GitHub issues instead.** Map each task to `POST /repos/{owner}/{repo}/issues` with a token.
- **A daily digest.** Run it on a schedule against the latest recording and `--post` to the team channel.
- **Owner matching.** Map spoken names to Slack user IDs so the digest can @mention owners.
- **Longer meetings.** It already handles long recordings; for planning meetings, add "risks" to the Evon prompt.

### Before you use it for real

- **Accuracy on names.** Pass `--names` when you can; it gives Prisma the speakers' names.
- **Review before posting.** Run without `--post` first and check `notes.json`.
- **Secrets.** Slack, Linear and Jira keys live in `.env`, which is never committed.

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
| `audio` | `public/sample.wav` | standup recording |
| `--names` | - | comma-separated names of up to 4 speakers, e.g. "Rahul,Priya,Arjun" |
| `--glossary` | `data/glossary.txt` | team jargon, one term per line (used when --names is not given) |
| `--speakers` | `4` | most people in the meeting |
| `--title` | `Engineering standup` | title for the Slack digest |
| `--today` | - | pretend today is this date, YYYY-MM-DD (for testing) |
| `--post` | off | post to Slack, Linear and Jira using the keys in .env |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma and Evon |

`python app.py --help` prints the same list.

## Privacy

A meeting recording is personal data, so ask everyone before you record. The recording goes to Gnani's Prisma service and the text to Evon. With `--post`, the notes also go to the tools you set up. Keep `.env` private: it holds those keys. The sample voices are Timbre 3 voices, not real people.

> **Last tested:** 21 Dec 2026 with `prisma-v3.0` and `evon-v3.5` on the sample files, Windows, Python 3.14. Posting to Slack, Linear and Jira was not part of that run.

## Next steps

Other Gnani cookbooks that build on this one:

- **Meeting minutes for code-mixed teams**, for longer meetings with full minutes
- **Transcripts for hour-long hybrid meetings**, for long calls with chapters and captions
- **Voice memo to CRM logger**, for one person's notes after a client meeting

## Common questions

- **Does it understand Hinglish standups?** Yes. Prisma's code-mix output keeps technical English words in English letters.
- **How are owners assigned?** From who said it or who was asked to do it, worked out by Evon from the transcript.
- **Can it post to Slack, Linear or Jira?** Yes, with `--post` and the matching keys in `.env`.
- **Does every item link back to the recording?** Each decision, blocker and task has the `[mm:ss]` timestamp where it was said, so you can find it in the recording. It is a time, not a clickable link. If Evon gives no time for a task, the ticket says "an unknown time".
- **How long can the recording be?** The file must be under 10 MB: about 40 minutes at 32 kbps, or 80 minutes at 16 kbps. [Use your own standup](#use-your-own-standup) has the command that makes a smaller copy.

<details>
<summary><strong>Full script</strong> (the whole of app.py, for reading on the web)</summary>

```python app.py
"""Code-switched standup to tickets: decisions, blockers and owner-assigned tasks from a Hinglish meeting.

  1. Gnani Prisma v3.0 Batch transcribes the standup with speaker labels and timestamps,
     using your team's jargon (or the team's names) to get technical words right.
  2. Gnani Evon v3.5 sorts what was said into decisions, blockers and tasks with owners,
     each with the timestamp where it was said, plus a per-person update.
  3. You get a Slack digest, Slack Block Kit JSON, Linear and Jira issue payloads, and with
     --post (and the right keys in .env) it sends them for you.

"API latency spike ho rahi hai, Thursday tak fix push kar denge" becomes a task for the
speaker, due Thursday, with a link back to 00:14 in the recording.

    python app.py --dry-run               # preview with public/sample.wav
    python app.py                         # real run
    python app.py standup.m4a --names "Rahul,Priya,Arjun"
    python app.py --post                  # also post to Slack / Linear / Jira (see .env.example)
"""
from __future__ import annotations

import argparse
import json
import os
import re
from datetime import date, datetime, timedelta
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
WEEKDAYS = [("monday", "सोमवार", "somvar", "somwar"), ("tuesday", "मंगलवार", "mangalvar", "mangalwar"),
            ("wednesday", "बुधवार", "budhvar", "budhwar"), ("thursday", "गुरुवार", "गुरूवार", "guruvar", "guruwar"),
            ("friday", "शुक्रवार", "shukravar", "shukrawar"), ("saturday", "शनिवार", "shanivar", "shaniwar"),
            ("sunday", "रविवार", "ravivar", "raviwar")]
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
MONTH = (r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|"
         r"nov(?:ember)?|dec(?:ember)?)")


def mmss(seconds: float) -> str:
    s = int(seconds or 0)
    return f"{s // 60:02d}:{s % 60:02d}"


def due_date(text: str | None, today: date) -> str | None:
    """The day as it was said ("Thursday तक", "kal", "28 December") -> a date, or None if it isn't clear.

    'thursday' is the coming Thursday. 'next monday' is the Monday of next week. A finished date such as
    2026-12-31 is refused here: nobody says that aloud, so Evon worked it out itself. See checked_due."""
    t = " ".join(re.sub(r"[.,।?!]", " ", str(text or "").lower()).split())
    def said(*words: str) -> bool:
        return any(re.search(rf"(?<!\S){w}(?!\S)", t) for w in words)
    if re.search(r"\d{4}-\d", t) or said("or", "ya", "या", "not", "last", "previous", "ago", "नहीं", "पिछले", "nahi", "pichle"):
        return None
    if m := re.search(rf"\b(?:(\d{{1,2}})(?:st|nd|rd|th)? (?:of )?{MONTH}|{MONTH} (\d{{1,2}})(?:st|nd|rd|th)?)\b", t):
        day, month = int(m[1] or m[4]), MONTHS.index((m[2] or m[3])[:3]) + 1
        for year in (today.year, today.year + 1):  # the next time that date comes round
            try:
                found = date(year, month, day)
            except ValueError:
                continue
            if 0 <= (found - today).days < 183:  # further off than that, it is more likely a slip
                return found.isoformat()
        return None
    days = [i for i, names in enumerate(WEEKDAYS) if any(name in t for name in names)]
    after = said("day after tomorrow", "परसों", "parso", "parson")
    near = [n for n, hit in ((0, said("today", "tonight", "aaj", "आज")), (2, after),
                             (1, not after and said("tomorrow", "kal", "कल"))) if hit]
    if len(days) + len(near) != 1 or re.search(r"\d|\bweeks\b|month|महीन|mahin|after next", t) and days:
        return None  # no day, two days, or something like "Friday in 2 weeks"
    if near:
        return (today + timedelta(days=near[0])).isoformat()
    if said("next", "agle", "agli", "अगले", "अगली"):
        return (today + timedelta(days=7 - today.weekday() + days[0])).isoformat()
    return (today + timedelta(days=(days[0] - today.weekday()) % 7 or 7)).isoformat()


def days_in(line: str, today: date) -> dict[str, str]:
    """Every day named in a line of the transcript: {date: the words}."""
    words, found, i = line.split(), {}, 0
    while i < len(words):
        for n in range(1, 5):  # "Thursday", "next Monday", "day after tomorrow"
            said = " ".join(words[i:i + n])
            if (day := due_date(said, today)) and (i == 0 or due_date(f"{words[i - 1]} {said}", today)):  # not "last Friday"
                found.setdefault(day, said)
                i += n - 1
                break
        i += 1
    return found


def checked_due(due: str | None, ts: str | None, transcript: str, today: date) -> str | None:
    """Evon can send a finished date it worked out itself, days wrong, or a day nobody said. So its day counts only
    if it was really said. If the task's line names one other day, that day is used instead."""
    due = str(due or "").strip()
    due = due if re.fullmatch(r"\d{4}-\d{2}-\d{2}", due) else due_date(due, today)
    if not due:
        return None
    at = (re.search(r"\d+:\d{2}", str(ts or "")) or [""])[0].zfill(7)
    rows = [(line[1:line.index("]")], line.split(": ", 1)[-1]) for line in transcript.splitlines() if line.startswith("[")]
    line = next((text for start, text in reversed(rows) if start.zfill(7) <= at), "")
    here = days_in(line, today)
    if due in here:
        return due
    if here:  # "कल" can also mean yesterday, so it never replaces a date
        sure = [day for day, words in here.items() if not re.search(r"कल|\bkal\b", words.lower())]
        return sure[0] if len(sure) == len(here) == 1 else None
    return due if any(due in days_in(text, today) for _, text in rows) else None


def mock_extract(messages: list[dict]) -> str:
    return json.dumps({
        "decisions": [{"text": "(preview) Bring back the Redis cache instead of a Postgres read replica", "owner": "Arjun", "ts": "00:27"},
                      {"text": "(preview) Release stays next Monday; code freeze on Friday", "owner": "Rahul", "ts": "00:38"}],
        "blockers": [{"text": "(preview) No access to the staging database", "owner": "Priya", "ts": "00:12", "unblocker": "Arjun"}],
        "tasks": [{"title": "(preview) Fix API latency spike (p95 at 800 ms)", "owner": "Priya", "due": "thursday", "priority": "high", "ts": "00:12"},
                  {"title": "(preview) Get Priya access to the staging database", "owner": "Arjun", "due": "today", "priority": "high", "ts": "00:27"},
                  {"title": "(preview) Run load test on payment webhook retries", "owner": "Rahul", "due": "today", "priority": "medium", "ts": "00:00"}],
        "people": [{"name": "Rahul", "done": "Merged webhook retry logic", "today": "Load test", "blocked": ""},
                   {"name": "Priya", "done": "", "today": "Latency fix", "blocked": "Staging DB access"},
                   {"name": "Arjun", "done": "", "today": "Redis decision, access for Priya", "blocked": ""}],
    })


def ask_decisions(llm: gnani.LLM, transcript: str, people: list) -> list[dict]:
    """A second, smaller question, asked only when the first answer listed no decisions. Evon sometimes leaves them out."""
    names = ", ".join(str(p["name"]) for p in people if isinstance(p, dict) and p.get("name"))
    try:
        reply = llm.chat_json([
            {"role": "system", "content": (
                "List the decisions in this engineering standup transcript (Hindi-English code-mixed). A decision is something "
                "the team settled: choosing one option over another, or when a release or freeze happens. Work someone "
                "plans to do is not a decision. Never invent one. Write in clear English, translating the Hindi. "
                f"The people are: {names or 'not known'}. If speakers are labelled 'Speaker N', use the name the person says. "
                "Return JSON: decisions [{text, owner (who decided), ts ([mm:ss] where it was said)}], an empty list if there are none.")},
            {"role": "user", "content": transcript}], max_tokens=600, temperature=0.1)
    except gnani.GnaniError as exc:  # the rest of the notes are ready: keep them
        print(f"Note: could not check for decisions again. {exc}")
        return []
    found = reply.get("decisions") if isinstance(reply, dict) else None
    return [{"text": str(d["text"]), "owner": str(d.get("owner") or ""),
             "ts": (re.search(r"\d+:\d{2}", str(d.get("ts") or "")) or [""])[0]}
            for d in found if isinstance(d, dict) and d.get("text")] if isinstance(found, list) else []


def slack_blocks(data: dict, title: str, today: date) -> list[dict]:
    def section(text):
        return {"type": "section", "text": {"type": "mrkdwn", "text": text[:2900]}}
    blocks = [{"type": "header", "text": {"type": "plain_text", "text": f"{title} · {today.strftime('%a %d %b')}"}}]
    if data.get("decisions"):
        blocks.append(section("*Decisions*\n" + "\n".join(f"• {d['text']} _({d.get('owner', '')}, {d.get('ts', '')})_" for d in data["decisions"])))
    if data.get("blockers"):
        blocks.append(section("*Blockers*\n" + "\n".join(f"• {b['text']} _({b.get('owner', '')}, {b.get('ts', '')})_" for b in data["blockers"])))
    if data.get("tasks"):
        blocks.append(section("*Tasks*\n" + "\n".join(
            f"• *{t.get('owner') or '?'}*: {t['title']}" + (f" (due {t['due']})" if t.get("due") else f" (due \"{t['due_said']}\", check the date)" if t.get("due_said") else "")
            + (f" _({t['ts']})_" if t.get("ts") else "") for t in data["tasks"])))
    return blocks


def said_at(task: dict) -> str:
    """Where a ticket came from, so anyone can find it in the recording."""
    unclear = f" Due \"{task['due_said']}\": check the date." if task.get("due_said") else ""
    return f"From standup at {task.get('ts') or 'an unknown time'}. Owner: {task.get('owner') or 'not clear'}.{unclear}"


def linear_issues(data: dict) -> list[dict]:
    """What is saved in linear_issues.json, and exactly what --post sends."""
    return [{"title": t["title"], "description": f"{t.get('description') or ''}\n\n{said_at(t)}".strip(),
             "priority": {"high": 2, "medium": 3, "low": 4}.get(t.get("priority"), 0),
             **({"dueDate": t["due"]} if t.get("due") else {})} for t in data.get("tasks", [])]


def post_all(data: dict, blocks: list[dict], title: str) -> list[str]:
    """Send to Slack, Linear and Jira when their keys are set in .env. Returns what was posted."""
    import requests
    done = []
    if os.environ.get("SLACK_WEBHOOK_URL"):
        r = requests.post(os.environ["SLACK_WEBHOOK_URL"], json={"text": title, "blocks": blocks}, timeout=15)
        done.append(f"Slack: {r.status_code}")
    if os.environ.get("LINEAR_API_KEY") and os.environ.get("LINEAR_TEAM_ID"):
        for issue in linear_issues(data):
            q = {"query": "mutation($i: IssueCreateInput!){issueCreate(input:$i){success issue{identifier}}}",
                 "variables": {"i": {"teamId": os.environ["LINEAR_TEAM_ID"], **issue}}}
            r = requests.post("https://api.linear.app/graphql", json=q, headers={"Authorization": os.environ["LINEAR_API_KEY"]}, timeout=15)
            refused = '"errors"' in r.text  # Linear can answer 200 and still refuse the issue
            done.append(f"Linear '{issue['title'][:30]}': " + (f"NOT created: {r.text[:200]}" if refused else str(r.status_code)))
    if all(os.environ.get(k) for k in ("JIRA_BASE_URL", "JIRA_EMAIL", "JIRA_API_TOKEN")):
        for body in jira_issues(data):
            r = requests.post(os.environ["JIRA_BASE_URL"].rstrip("/") + "/rest/api/3/issue", json=body,
                              auth=(os.environ["JIRA_EMAIL"], os.environ["JIRA_API_TOKEN"]), timeout=15)
            done.append(f"Jira '{body['fields']['summary'][:30]}': {r.status_code}")
    return done


def jira_issues(data: dict) -> list[dict]:
    key = os.environ.get("JIRA_PROJECT_KEY", "ENG")
    out = []
    for t in data.get("tasks", []):
        desc = f"{said_at(t)} {t.get('description') or ''}".strip()
        fields = {"project": {"key": key}, "summary": t["title"], "issuetype": {"name": "Task"},
                  "description": {"type": "doc", "version": 1, "content": [{"type": "paragraph", "content": [{"type": "text", "text": desc}]}]}}
        if t.get("due"):
            fields["duedate"] = t["due"]
        out.append({"fields": fields})
    return out


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Standup audio to decisions, blockers and tickets with Gnani Prisma v3.0 and Evon v3.5.")
    p.add_argument("audio", nargs="?", default=str(HERE / "public" / "sample.wav"), help="standup recording (default public/sample.wav)")
    p.add_argument("--names", help="comma-separated names of up to 4 speakers, e.g. \"Rahul,Priya,Arjun\"")
    p.add_argument("--glossary", default=str(HERE / "data" / "glossary.txt"), help="team jargon, one term per line (used when --names is not given)")
    p.add_argument("--speakers", type=int, default=4, help="most people in the meeting (default 4)")
    p.add_argument("--title", default="Engineering standup", help="title for the Slack digest")
    p.add_argument("--today", help="pretend today is this date, YYYY-MM-DD (for testing)")
    p.add_argument("--post", action="store_true", help="post to Slack, Linear and Jira using the keys in .env")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma and Evon")
    return p


def keep_earlier(out: Path, names: list[str]) -> None:
    """Results already in this folder may be worth keeping, and you may have edited them. Move them to a folder of their own."""
    old = [out / n for n in names if (out / n).exists()]
    if not old:
        return
    when, n = datetime.fromtimestamp(max(p.stat().st_mtime for p in old)), 1
    kept = out / f"earlier_{when:%Y%m%d-%H%M%S}"
    while kept.exists():
        n += 1
        kept = out / f"earlier_{when:%Y%m%d-%H%M%S}_{n}"
    kept.mkdir()
    for path in old:
        path.replace(kept / path.name)
    print(f"Note: the earlier {', '.join(p.name for p in old)} moved to {kept}.")


def main() -> None:
    args = build_parser().parse_args()
    audio = Path(args.audio)
    if not audio.is_file():
        raise gnani.GnaniError(f"Error: recording not found: {audio}")
    if not Path(args.glossary).is_file() and args.glossary != build_parser().get_default("glossary"):
        raise gnani.GnaniError(f"Error: glossary file not found: {args.glossary}")
    today = date.fromisoformat(args.today) if args.today else date.today()
    names = [n.strip() for n in (args.names or "").split(",") if n.strip()][:4]
    glossary = [g.strip() for g in Path(args.glossary).read_text(encoding="utf-8").splitlines() if g.strip()] \
        if Path(args.glossary).is_file() and not names else []
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_extract)

    cfg = client.batch_config(language="hi-IN,en-IN", fmt="codemix", diarize=True, num_speakers=args.speakers,
                              keyterms=glossary, speaker_names=names or None)
    job = client.batch_submit(files=[audio], config=cfg)
    client.batch_wait(job, on_progress=lambda s: print(f"  transcribing: {s.get('status')}"))
    results, failed = client.batch_results(job)
    if not results:
        raise gnani.GnaniError(f"Error: the recording could not be transcribed ({failed[0].get('error_message') if failed else 'no detail'}).")
    t = results[0]
    labels = t.get("speaker_labels") or names
    lines = []
    for seg in t.get("segments", []):
        sid = gnani.speaker_index(seg)              # Prisma counts speakers from 1; None = silence
        if sid is None:
            continue
        who = labels[sid] if labels and sid < len(labels) and labels[sid] else f"Speaker {sid + 1}"
        lines.append(f"[{mmss(seg.get('start_time'))}] {who}: {seg.get('text', '').strip()}")
    transcript = "\n".join(lines)
    print(transcript)

    data = llm.chat_json([
        {"role": "system", "content": (
            f"You turn an engineering standup transcript (Hindi-English code-mixed) into structured notes. Today is "
            f"{today.isoformat()} ({today.strftime('%A')}). If speakers are labelled 'Speaker N', work out their names from "
            "what is said (people say their own name or address others). Write everything in clear English. Every item "
            "must have the [mm:ss] timestamp where it was said. Return JSON: decisions [{text, owner, ts}], blockers "
            "[{text, owner, ts, unblocker}], tasks [{title (imperative, under 70 chars), description, owner, due "
            "(weekday, 'today' or YYYY-MM-DD, null if none), priority: high|medium|low, ts}], people [{name, done, today, blocked}].")},
        {"role": "user", "content": transcript}], max_tokens=1500, temperature=0.1)
    if not data.get("decisions") and not args.dry_run:
        data["decisions"] = ask_decisions(llm, transcript, data.get("people") or [])
    for task in data.get("tasks", []):
        said = task.get("due")
        task["due"] = checked_due(said, task.get("ts"), transcript, today)
        if said and not task["due"] and str(said).strip().lower() not in ("null", "none"):
            task["due_said"] = str(said)  # no clear date: show the words and let a person decide

    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "standup"
    out_dir.mkdir(parents=True, exist_ok=True)
    blocks = slack_blocks(data, args.title, today)
    digest = "\n\n".join(b["text"]["text"] if b["type"] == "section" else f"*{b['text']['text']}*" for b in blocks)
    keep_earlier(out_dir, ["transcript.txt", "notes.json", "slack_digest.md", "slack_payload.json", "linear_issues.json", "jira_issues.json"])
    (out_dir / "transcript.txt").write_text(transcript + "\n", encoding="utf-8")
    (out_dir / "notes.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "slack_digest.md").write_text(digest + "\n", encoding="utf-8")
    (out_dir / "slack_payload.json").write_text(json.dumps({"text": args.title, "blocks": blocks}, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "linear_issues.json").write_text(json.dumps(linear_issues(data), ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "jira_issues.json").write_text(json.dumps(jira_issues(data), ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n" + digest)
    if args.post:
        if args.dry_run:
            print("\n(--post is skipped in a dry run)")
        else:
            sent = post_all(data, blocks, args.title)
            print("\nPosted: " + (", ".join(sent) if sent else "nothing. Add SLACK_WEBHOOK_URL, LINEAR_API_KEY or JIRA_* to .env."))
    print(f"\nFiles in {out_dir}: transcript.txt, notes.json, slack_digest.md, slack_payload.json, linear_issues.json, jira_issues.json")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
