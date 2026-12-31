# Post-call QA scorecards

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Score every recorded call against your own checklist, with the exact line that proves each score, and give the manager a short spoken summary.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows the scorecards of three calls: two pass, and one fails because the agent never said the call was recorded.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Advanced. No coding needed to run it |
| **Language of the sample** | Hindi calls and a Hindi summary, with an English checklist. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. For your own calls: recordings under 10 MB each |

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

**QA** (quality assurance) means checking how well agents handle calls. Managers can listen to only a tiny share, so most problems are missed. This program scores them all.

**You give it three things:**

| What | What's in it | Example |
|---|---|---|
| [samples/calls/](samples/calls) | Call recordings, with the agent on one channel and the customer on the other. | `call_001.wav` |
| [samples/rubric.json](samples/rubric.json) | Your checklist (a **rubric**): what a good call includes, and how much each point counts. | "Agent says the call is being recorded, near the start." |
| [samples/names.txt](samples/names.txt) | Customer names to hide before scoring. | `Ramesh Kumar` |

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | The calls become text, with the agent and customer labelled. | **Prisma**, Gnani's speech-to-text service |
| 2 | Phone, account and card numbers, OTPs, emails and the names you listed are hidden. | None. It happens on your computer |
| 3 | Each point gets 0 (not done), 1 (partly) or 2 (fully), with the line and the time that prove it, and the call gets one coaching tip. | **Evon**, Gnani's AI writing model |
| 4 | A short summary is written and spoken in the manager's language. | **Evon**, then **Timbre 3**, Gnani's text-to-speech service |

**A call passes with 70% or more and no critical miss.** A **critical** point is a must-have, such as saying the call is recorded. Missing one fails the call, whatever the score.

**You get:**

| You get | What it is |
|---|---|
| `scorecards.csv` | One row per call, for Excel or a dashboard. |
| `scorecards.json` and `scorecards/` | The full scorecards, with the quoted lines. |
| `manager_digest.wav` | The spoken summary. The same words are in `manager_digest.txt`. |

## Which languages does this work with?

| What | Which languages | What to expect |
|---|---|---|
| The calls | Prisma works out the Indian language by itself, mixed with English or not. | **Tested with Hindi calls.** Other languages are not tested. |
| The checklist | Write it in English. | Tested. |
| The spoken summary | Hindi, or add `--manager-language` with `hi-IN`, `en-IN`, `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `pa-IN`, `bn-IN` or `gu-IN`. | **Tested in Hindi.** Others are not tested. |

Personal details are found best in Hindi and English. See [Privacy](#privacy) for what can slip through.

**Why is the sample in Hindi?** Many collections and service calls in India are in Hindi, with English words mixed in.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [qa_scorecards.py](qa_scorecards.py) | **The program itself.** You run this. | No |
| [samples/rubric.json](samples/rubric.json) | **The checklist:** five points for a service call. | **Yes**, to use your own ([how](#write-your-own-checklist)) |
| [samples/calls/](samples/calls) | **Three sample calls**, about 30 seconds each, and their words as text for the test run. Scripted, and spoken by Timbre 3 voices. | No. Use your own instead ([how](#score-your-own-calls)) |
| [samples/names.txt](samples/names.txt) | **Names to hide**, one per line. | **Yes**, for your own calls |
| [pii.py](pii.py) | Finds and hides personal details. You never run it yourself. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. The scorecards and the summary are saved here. Test runs are kept apart, in `out/dry-run`. | No |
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

- **Windows:** open this folder (`048-post-call-qa-scorecards`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. The scores come from simple word checks instead of Evon, so you can see the layout.

**Windows:**

```powershell
python qa_scorecards.py samples/calls --names samples/names.txt --dry-run
```

**Mac:**

```bash
python3 qa_scorecards.py samples/calls --names samples/names.txt --dry-run
```

**You should see** a scorecard for each call:

```text
  transcribing: COMPLETED
  call_001: PASS 100%
      pass greeting               [00:00] done
      pass recording_disclosure   [00:00] done
      pass identity_check         [00:08] done
      pass clear_next_step        [00:26] done
      pass courtesy               [00:26] done
  call_002: PASS 100%
      pass greeting               [00:00] done
      pass recording_disclosure   [00:00] done
      pass identity_check         [00:12] done
      pass clear_next_step        [00:22] done
      pass courtesy               [00:22] done
  sales_call: FAIL 12%  CRITICAL MISS: recording_disclosure
      pass greeting               [00:00] done
      MISS recording_disclosure   not found in the call
      MISS identity_check         not found in the call
      MISS clear_next_step        not found in the call
      MISS courtesy               not found in the call
Average 71%, 1 call(s) with a critical miss.
Digest: आज 3 कॉल की जाँच हुई। औसत स्कोर 71 प्रतिशत रहा। 1 कॉल में ज़रूरी बात छूट गई। सबसे कमज़ोर हिस्सा: recording_disclosure।
Files in out\dry-run\qa: scorecards.csv, scorecards.json, manager_digest.wav
[dry run] 3 request(s), 118 characters, 100.3 s of audio, 4 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) `CRITICAL MISS` on `sales_call` is right: that call was written without the recording notice. The summary is silent in a test run.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python qa_scorecards.py samples/calls --names samples/names.txt
```

**Mac:**

```bash
python3 qa_scorecards.py samples/calls --names samples/names.txt
```

The calls go to Prisma as one job. **It can wait in Gnani's queue for a few minutes before it starts.** The program keeps checking, so leave it running.

**You should see** the same layout, scored by Evon. Expect `call_001` and `call_002` to pass, and `sales_call` to fail for the missing recording notice. On our run they scored 100%, 88% and 19%. Yours can differ a little.

### Step 6: Read the scorecards and listen to the summary

Open the `out` folder inside this folder, then `qa`. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **manager_digest.wav** | The spoken summary. | Double-click to play. |
| **manager_digest.txt** | The same words. | Any text editor. |
| **scorecards.csv** | One row per call. | Double-click to open in Excel or any spreadsheet. |
| **scorecards.json** | Every score with the quoted line and its time. | Any text editor. |
| **scorecards/** (folder) | One file per call. | Any text editor. |

Open it from the terminal:

**Windows:**

```powershell
explorer out\qa
```

**Mac:**

```bash
open out/qa
```

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

## Make it your own

### Write your own checklist

Copy [samples/rubric.json](samples/rubric.json) to `my_rubric.json` in this folder and open it in any text editor.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the point. | Needed. No spaces, such as `identity_check`. |
| `weight` | How much it counts. | Needed. `2` counts twice as much as `1`. |
| `description` | What the agent should do. | Needed. Write it the way you'd explain it to a new colleague. |
| `critical` | Marks a must-have. | Optional. `true` fails the call if the point scores 0. |
| `look_for` | Example words. | Optional. |

**A missing comma is the most common mistake.** Every line in the list ends with a comma, except the last one.

### Score your own calls

1. **Put the recordings in a folder** called `my_calls` inside this folder. Each must be under 10 MB.
2. **List customers' names** in `my_names.txt`, one per line, in both scripts (`रमेश` and `Ramesh`), because Prisma can write a name either way.
3. **Run it:**

**Windows:**

```powershell
python qa_scorecards.py my_calls --rubric my_rubric.json --names my_names.txt
```

**Mac:**

```bash
python3 qa_scorecards.py my_calls --rubric my_rubric.json --names my_names.txt
```

**If both people are on one channel**, add `--mono`.

**If a recording is over 10 MB**, make a smaller copy with [ffmpeg](https://ffmpeg.org/download.html), then move the big file out of the folder (the same command on Windows and Mac):

```bash
ffmpeg -i call.wav -ar 16000 -b:a 32k call.mp3
```

**Before you trust the scores**, have a person score 10 calls and compare. Where they disagree with Evon, make the `description` clearer.

### Change the pass mark, the summary's language and the voice

| Add | What it does | Example |
|---|---|---|
| `--pass-mark` | The percentage needed to pass. | `--pass-mark 80` |
| `--manager-language` | The language of the summary. | `--manager-language ta-IN` |
| `--voice` | The voice that reads it. | `--voice Shivani` |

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The summary is under a minute, so any clear voice works.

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
| `Error: folder not found ...` | The folder of calls doesn't exist. | Check its name and that it is inside this folder. |
| `Error: no recordings in ...` | The folder has no audio files. | Put your recordings in it. |
| `Error: rubric not found ...` | The file after `--rubric` doesn't exist. | Check the file name. |
| `Error: names file not found ...` | The file after `--names` doesn't exist. | Check the file name, or leave `--names` out. |
| `Error: my_rubric.json has a typing mistake at or just before line ...` | A comma, quote or bracket is missing or extra near that line. | Compare that line with the sample file. |
| `Error: ... is over 10 MB. ...` | The recording is too big to send. | Make a smaller copy ([how](#score-your-own-calls)). |
| `Error: no calls could be scored ...` | No call could be turned into text. | Read the lines above it for the reason. Often the file is silent or damaged. |
| `Error: job ... is still running after ... minutes. ...` | Gnani's queue is very busy. | Run the same command later. |
| `error: argument --voice: invalid choice: ...` | The voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
    C[Call recordings] --> B[Gnani Prisma v3.0 Batch<br/>agent and customer]
    B -- turns --> M[Mask PII]
    M --> E[Gnani Evon v3.5<br/>score vs rubric<br/>quote evidence]
    RB[rubric.json] --> E
    E --> CSV[scorecards.csv]
    E -- averages --> D[Gnani Evon v3.5<br/>90-word digest]
    D --> T[Gnani Timbre v3.0<br/>manager's language]
    T --> W[manager_digest.wav]
```

Reading it left to right:

1. **Call recordings** go to **Prisma** as one job, and come back as text with the agent and customer labelled.
2. **Mask PII** (personal details) happens on your computer, before anything goes to Evon.
3. **Evon** scores each point of **rubric.json** and quotes its evidence.
4. **scorecards.csv** has one row per call.
5. **Evon** writes a summary of under 90 words from the averages.
6. **Timbre** speaks it as **manager_digest.wav**.

## For developers: how the code works

The program is [qa_scorecards.py](qa_scorecards.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `score_call()` | Sends one hidden-details transcript and the rubric to Evon, then checks and weights the scores. |
| [pii.py](pii.py) | `redact` hides personal details. `last_ask` finds the question a bare number was answering. |
| `main()` | Transcribes, scores, works out pass or fail, and writes the files. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. All calls are sent as one Prisma v3.0 Batch job (`with_diarization`, `is_multi_channel` for stereo, `format: codemix`).
2. Each turn is labelled Agent or Customer and masked with `pii.redact`. `pii.last_ask` finds the turn it answers, looking back past short ones like "एक मिनट", so "4719" after "OTP बताइए" becomes `[OTP]`.
3. `score_call` sends the masked transcript and the rubric to Evon (`evon-v3.5`, temperature 0, JSON output). Scores are clamped to 0 to 2 and weighted into a percentage. A critical criterion scored 0 flags the call.
4. Averages per criterion go back to Evon, which writes a digest under 90 words in the manager's language. Timbre (`timbre-v3.0`) speaks it. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Scores come back as JSON with a score, timestamp, quoted evidence and comment per criterion; the code clamps scores to 0 to 2 and works out pass or fail itself.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **Agent names.** Add an `agent` column by reading it from your call file names or CRM, then group the averages by agent.
- **Daily run.** Schedule it every morning on yesterday's calls and email `manager_digest.wav`.
- **Sentiment.** Add a criterion such as "customer ended the call satisfied" and let Evon score it from the customer's turns.
- **Calibration set.** Keep 20 hand-scored calls with their scores and rerun them whenever you change the rubric.

### Before you use it for real

- **Evidence.** Every score comes with a quoted line in `scorecards.json`, so an agent can see why they lost a point.
- **Consistency.** Scoring runs at temperature 0. Re-scoring the same call should give the same result.
- **Data.** Only masked text goes to the LLM, but masking is by patterns and can miss an unusual format: a number given one digit per turn, English tens written in Hindi script ("फोर्टी सेवन"), an email spelled letter by letter, a card number read in many small pieces, an email split over two turns with only the name in the first, an email said with a plain "at" that looks like a website ("anita at company.co.in"), a code asked for in a language other than Hindi or English, or a name, address or date of birth you didn't list. IFSC codes, passport, voter ID, licence and vehicle numbers and passwords are masked when the caller names them, so one said without its name, or a password that is one plain word, can stay. After a question about an OTP or account, it can also mask a harmless number. Keep `scorecards.json` under the same access controls as the recordings.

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
| `calls` | required | a call recording, or a folder of them (each under 10 MB) |
| `--pass-mark` | `70` | percent needed to pass, with no critical miss |
| `--rubric` | `samples/rubric.json` | QA rubric JSON |
| `--names` | - | text file of customer names to mask before scoring |
| `--mono` | off | recordings are mono (both speakers on one channel) |
| `--manager-language` | `hi-IN` | language of the spoken digest |
| `--voice` | `Avinash` | digest voice |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

`python qa_scorecards.py --help` prints the same list.

## Privacy

Call recordings are personal data under India's Digital Personal Data Protection Act, and RBI rules apply to banks. Customers must have agreed to being recorded. Only text with personal details hidden goes to Evon, but the recordings themselves go to Prisma as they are.

**Hiding is by patterns and can miss things.** The full list is in [Before you use it for real](#before-you-use-it-for-real). Check a few transcripts yourself, and keep `scorecards.json` as safe as the recordings. Don't use the scores alone to reward or punish anyone. The sample voices are Timbre 3 voices, not real people.

> **Last tested:** 21 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` on the sample files, Windows, Python 3.14. The calls are scripted.

## Next steps

Other Gnani cookbooks that build on this one:

- **Real-time compliance monitor for calls**, to catch a missed notice during the call
- **Multilingual call-archive pipeline for banks and call centres**, to make the same calls searchable
- **Live agent assist**, to help the agent while the customer is still talking

## Common questions

- **How is each call scored?** Evon scores the agent 0, 1 or 2 on each rubric point and quotes the transcript line behind the score.
- **Is personal data sent to the LLM?** Not in the common formats: phone, account, card and other numbers, emails, and the names you list, are masked first. No pattern catches everything, so check a few masked transcripts yourself.
- **What is a critical miss?** A rubric point marked critical that scored 0. It flags the whole call.
- **Which language is the digest in?** Any of the 10 Timbre languages, set with `--manager-language`.
- **Can I use my own rubric?** Yes. Write it as JSON with an id, weight and description for each point.

<details>
<summary><strong>Full script</strong> (the whole of qa_scorecards.py, for reading on the web)</summary>

```python qa_scorecards.py
"""Post-call QA scorecards for every call, plus a spoken digest for the manager.

  1. Gnani Prisma v3.0 Batch transcribes a folder of calls with speaker labels.
  2. Personal data is masked before anything is sent to the LLM.
  3. Gnani Evon v3.5 scores each call against your rubric (rubric.json), quoting the
     line that shows each point was or wasn't met.
  4. Scores go into scorecards.csv, with critical misses flagged.
  5. Evon writes a one-minute summary for the manager, and Gnani Timbre v3.0 speaks it
     in the manager's language, ready to play on the morning commute.

    python qa_scorecards.py samples/calls --dry-run
    python qa_scorecards.py samples/calls --manager-language ta-IN
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import gnani
import pii

HERE = Path(__file__).resolve().parent
AUDIO_EXT = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac"}
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}


def make_mock(rubric: dict):
    """Dry-run stand-in for Evon: scores by looking for each criterion's example phrases."""
    def mock(messages):
        user = messages[-1]["content"]
        if "Write the digest" in messages[0]["content"]:
            st = json.loads(user)
            weakest = min(st["average_by_criterion_out_of_2"], key=st["average_by_criterion_out_of_2"].get)
            return (f"आज {st['calls']} कॉल की जाँच हुई। औसत स्कोर {st['average_percent']} प्रतिशत रहा। "
                    f"{st['critical_misses']} कॉल में ज़रूरी बात छूट गई। सबसे कमज़ोर हिस्सा: {weakest}।")
        agent_lines = " ".join(l for l in user.splitlines() if "] Agent:" in l or l.startswith("Agent:"))
        scores = {}
        for c in rubric["criteria"]:
            hit = next((p for p in c.get("look_for", []) if p in agent_lines), None)
            quote = next((l for l in user.splitlines() if hit and hit in l), "")
            stamp = quote[1:6] if quote.startswith("[") else ""
            scores[c["id"]] = {"score": 2 if hit else 0, "evidence": quote[8:128] if stamp else quote[:120], "at": stamp,
                               "comment": "done" if hit else "not found in the call"}
        return json.dumps({"scores": scores, "summary": "Preview scoring.", "coaching_tip": "Preview tip."}, ensure_ascii=False)
    return mock


def score_call(llm: gnani.LLM, rubric: dict, transcript: str, pass_mark: int = 70) -> dict:
    criteria = "\n".join(f"- {c['id']} (weight {c['weight']}{', critical' if c.get('critical') else ''}): {c['description']}"
                         for c in rubric["criteria"])
    reply = llm.chat_json([
        {"role": "system", "content": (
            "You are a strict call-centre QA reviewer. Score the AGENT's behaviour in the transcript against each "
            f"criterion on this scale: {rubric.get('scale', '0 to 2')}. For each, quote the exact transcript line "
            "that is your evidence (empty if there is none) and its [mm:ss] timestamp. Personal data is masked as "
            "[PHONE], [ACCOUNT] and so on. "
            'Return JSON: {"scores": {"<criterion id>": {"score": n, "at": "mm:ss", "evidence": "...", "comment": "..."}}, '
            '"summary": "one sentence", "coaching_tip": "one sentence for the agent"}')},
        {"role": "user", "content": f"Criteria:\n{criteria}\n\nTranscript:\n{transcript}"}], max_tokens=900, temperature=0)
    scores = reply.get("scores") or {}
    total = weight = 0
    critical_miss = []
    for c in rubric["criteria"]:
        s = scores.get(c["id"], {})
        try:
            value = max(0, min(2, int(s.get("score", 0))))
        except (TypeError, ValueError):
            value = 0
        s["score"] = value
        s["passed"] = value == 2
        if s.get("evidence"):
            s["evidence_romanised"] = gnani.romanise(s["evidence"])     # for reviewers who don't read the script
        scores[c["id"]] = s
        total += value * c["weight"]
        weight += 2 * c["weight"]
        if c.get("critical") and value == 0:
            critical_miss.append(c["id"])
    percent = round(100 * total / max(1, weight))
    return {"scores": scores, "percent": percent, "critical_miss": critical_miss,
            "result": "PASS" if percent >= pass_mark and not critical_miss else "FAIL",
            "summary": reply.get("summary", ""), "coaching_tip": reply.get("coaching_tip", "")}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Score calls against a QA rubric with Gnani Prisma v3.0 and Evon v3.5, with a spoken digest.")
    p.add_argument("calls", help="a call recording, or a folder of them (each under 10 MB)")
    p.add_argument("--pass-mark", type=int, default=70, help="percent needed to pass, with no critical miss (default 70)")
    p.add_argument("--rubric", default=str(HERE / "samples" / "rubric.json"), help="QA rubric JSON")
    p.add_argument("--names", help="text file of customer names to mask before scoring")
    p.add_argument("--mono", action="store_true", help="recordings are mono (both speakers on one channel)")
    p.add_argument("--manager-language", default="hi-IN", choices=gnani.LANGUAGES, help="language of the spoken digest (default hi-IN)")
    p.add_argument("--voice", default="Avinash", choices=gnani.ALL_VOICES, help="digest voice (default Avinash)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre")
    return p


def main() -> None:
    args = build_parser().parse_args()
    folder = Path(args.calls)
    if not folder.exists():
        raise gnani.GnaniError(f"Error: folder not found: {folder}")
    files = sorted(f for f in folder.iterdir() if f.suffix.lower() in AUDIO_EXT) if folder.is_dir() else [folder]
    if not files:
        raise gnani.GnaniError(f"Error: no recordings in {folder}.")
    rubric_path = Path(args.rubric)
    if not rubric_path.is_file():
        raise gnani.GnaniError(f"Error: rubric not found: {rubric_path}")
    rubric = gnani.load_json(rubric_path)
    if args.names and not Path(args.names).is_file():
        raise gnani.GnaniError(f"Error: names file not found: {args.names}")
    names = [n.strip() for n in Path(args.names).read_text(encoding="utf-8").splitlines() if n.strip()] if args.names else []
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "qa"
    out_dir.mkdir(parents=True, exist_ok=True)
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=make_mock(rubric))

    cfg = client.batch_config(fmt="codemix", diarize=True, num_speakers=2, multi_channel=not args.mono)
    job = client.batch_submit(files=files, config=cfg)
    client.batch_wait(job, on_progress=lambda s: print(f"  transcribing: {s.get('status')}"))
    transcripts, failed = client.batch_results(job)
    for f in failed:
        print(f"  could not transcribe {f.get('original_path')}: {f.get('error_message')}")

    rows, results = [], []
    for t in transcripts:
        call_id = Path(t.get("original_path", "call")).stem
        labels = t.get("speaker_labels") or (["Agent", "Customer"] if not args.mono else ["Speaker 1", "Speaker 2"])
        lines, said = [], []
        for seg in t.get("segments", []):
            sid = gnani.speaker_index(seg)          # Prisma counts speakers from 1; None = silence
            if sid is None:
                continue
            who = labels[sid] if sid < len(labels) and labels[sid] else f"Speaker {sid + 1}"
            ts = int(seg.get("start_time") or 0)
            text = seg.get("text") or ""
            masked = pii.redact(text, names, pii.last_ask(said))[0]     # a bare "4719" is an OTP if the agent just asked for one
            said.append(text)
            lines.append(f"[{ts // 60:02d}:{ts % 60:02d}] {who}: {masked}")
        result = score_call(llm, rubric, "\n".join(lines), args.pass_mark)
        result["call_id"] = call_id
        results.append(result)
        row = {"call_id": call_id, "result": result["result"], "percent": result["percent"],
               "critical_miss": ";".join(result["critical_miss"])}
        row.update({c["id"]: result["scores"][c["id"]]["score"] for c in rubric["criteria"]})
        row["coaching_tip"] = result["coaching_tip"]
        rows.append(row)
        flag = f"  CRITICAL MISS: {', '.join(result['critical_miss'])}" if result["critical_miss"] else ""
        print(f"  {call_id}: {result['result']} {result['percent']}%" + flag)
        for cid, sc in result["scores"].items():
            mark = "pass" if sc.get("passed") else "MISS"
            print(f"      {mark} {cid:<22} {('[' + sc['at'] + '] ') if sc.get('at') else ''}{sc.get('comment', '')}")
        (out_dir / "scorecards").mkdir(exist_ok=True)
        (out_dir / "scorecards" / f"{call_id}.json").write_text(json.dumps({**result, "transcript": lines}, ensure_ascii=False, indent=2), encoding="utf-8")

    if not rows:
        raise gnani.GnaniError("Error: no calls could be scored.")
    fields = ["call_id", "result", "percent", "critical_miss"] + [c["id"] for c in rubric["criteria"]] + ["coaching_tip"]
    with open(out_dir / "scorecards.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    (out_dir / "scorecards.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")

    averages = {c["id"]: round(sum(r[c["id"]] for r in rows) / len(rows), 2) for c in rubric["criteria"]}
    stats = {"calls": len(rows), "average_percent": round(sum(r["percent"] for r in rows) / len(rows)),
             "critical_misses": sum(1 for r in rows if r["critical_miss"]), "average_by_criterion_out_of_2": averages}
    digest = llm.chat([
        {"role": "system", "content": (
            f"Write the digest a call-centre manager will hear as audio, in {LANG_NAMES[args.manager_language]}, "
            "in under 90 words, as plain spoken sentences with no lists or symbols. Say how many calls were checked, "
            "the average score, any critical misses, the weakest area and one thing to coach this week.")},
        {"role": "user", "content": json.dumps(stats, ensure_ascii=False)}], max_tokens=300)
    digest = gnani.ensure_language(llm, digest, args.manager_language)
    audio = client.tts_pcm(digest, args.voice, args.manager_language, 1.0, 24000)
    gnani.write_wav(out_dir / "manager_digest.wav", audio, 24000)
    (out_dir / "manager_digest.txt").write_text(digest + "\n", encoding="utf-8")
    print(f"Average {stats['average_percent']}%, {stats['critical_misses']} call(s) with a critical miss.")
    print(f"Digest: {digest}")
    print(f"Files in {out_dir}: scorecards.csv, scorecards.json, manager_digest.wav")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
