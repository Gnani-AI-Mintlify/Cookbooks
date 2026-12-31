# Voice memo to CRM logger

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Say a short voice memo after a client meeting and get a CRM record, a to-do list with real dates, a follow-up email draft and a calendar invite.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows a 13-second memo turned into two tasks, an introduction and a follow-up meeting.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Intermediate. No coding needed |
| **Language of the sample** | Hindi mixed with English (Hinglish). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. A microphone or your phone to record your own memos |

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

A **CRM** (customer relationship manager) is where a sales team keeps notes about clients. Nobody likes typing them up after a meeting, so say them instead:

> "आज HSR Layout में Nimbus Pay के Karthik Raman से मिला। उन्हें Thursday तक Prisma latency deck भेजना है, और Meera Iyer से intro करवाना है। अगले हफ्ते Tuesday को follow-up call रखनी है।"

("Met Karthik Raman of Nimbus Pay in HSR Layout today. I need to send him the Prisma latency deck by Thursday, and introduce him to Meera Iyer. Set up a follow-up call next Tuesday.")

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [public/sample.wav](public/sample.wav) | Your voice memo. | The memo above |
| [data/contacts.csv](data/contacts.csv) | People you know, so their names are spelled right. | `Karthik Raman,Nimbus Pay,karthik.raman@example.com` |

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | The memo becomes text, with your contacts' names as hints. | **Prisma**, Gnani's speech-to-text service |
| 2 | People, tasks, introductions and meetings are picked out, and an email is drafted. | **Evon**, Gnani's AI writing model |
| 3 | "Thursday" becomes a real date. | None. It happens on your computer |

**You get:**

| You get | What it is |
|---|---|
| `memo_....json` | The record for your CRM: who, where, a summary and the tasks. |
| `memo_..._followup.eml` | An email draft that opens in Outlook or Apple Mail. |
| `memo_..._invite.ics` | A calendar invite for the follow-up. |
| `contacts.csv` | Your contacts, plus anyone new from the memo. |

**Nothing is sent to your client.** The program only writes files, and you decide what to send.

## Which languages does this work with?

| What you say | What to expect |
|---|---|
| **Hindi mixed with English** | **Recommended.** This is what the sample uses and what was tested. |
| Only Hindi, or only English | Should work, but not tested. |
| Other Indian languages | Not supported: the program listens for Hindi and English. |

The record, the tasks and the email are written in English.

**Why is the sample in Hinglish?** That is how many Indian sales teams talk: Hindi sentences with English names, days and product words.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [app.py](app.py) | **The program itself.** You run this. | No |
| [data/contacts.csv](data/contacts.csv) | **The contacts.** Made-up people and companies. | **Yes**, to use your own ([how](#use-your-own-contacts)) |
| [public/sample.wav](public/sample.wav) | **The sample memo**, 13 seconds. A Timbre 3 voice, not a real person. | No |
| [public/sample.ref.txt](public/sample.ref.txt) | The memo's words, used by the test run. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. The record, email, invite and contacts are saved here. Test runs are kept apart, in `out/dry-run`. | No |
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

- **Windows:** open this folder (`052-voice-crm-logger`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

To record a memo straight into the program ([Step 7](#step-7-optional-record-your-own-memo)). You can also use a recording from your phone. **You don't need one for the first run.**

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

**You should see** what was heard, then the tasks and the meeting (the dates follow today's date):

```text
Heard: आज HSR Layout में Nimbus Pay के Karthik Raman से मिला। उन्हें Thursday तक Prisma latency deck भेजना है, और Meera Iyer से intro करवाना है। अगले हफ्ते Tuesday को follow-up call रखनी है।
Summary: (preview) Met Karthik Raman of Nimbus Pay at HSR Layout.
  [ ] Send the Prisma latency deck to Karthik Raman  (due 2026-12-31)
  [ ] Introduce Karthik Raman to Meera Iyer  (due no date)
  intro: Karthik Raman -> Meera Iyer
  meeting: Follow-up call with Karthik Raman on 2027-01-05 at 11:00 (no time was said, so check this)
Files in out\dry-run\crm: memo_20261229-183455.json, memo_20261229-183455_followup.eml, memo_20261229-183455_invite.ics, contacts.csv
[dry run] 1 request(s), 12.8 s of audio, 1 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) The answer is made up for the test, so it is marked `(preview)`.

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

It takes a few seconds. **You should see** the same layout, written by Evon from what Prisma heard. Evon's wording changes a little from run to run, and it can list the introduction as a task too.

A date with `(check this date)` or `no time was said, so check this` needs your eyes: the memo wasn't clear, and the program won't guess.

### Step 6: Open your files

Open the `out` folder inside this folder, then `crm`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **memo_DATE-TIME_followup.eml** | The email draft. | Double-click to open it in Outlook or Apple Mail. Read it before you send it. |
| **memo_DATE-TIME_invite.ics** | The calendar invite. | Double-click to add it to your calendar. |
| **memo_DATE-TIME.json** | The CRM record. | Open in any text editor, or give it to your developer. |
| **contacts.csv** | Your contacts, old and new. | Double-click to open in Excel or any spreadsheet. |
| **contacts_last_run.json** | The program's own notes about your contacts. | Leave it there. |

Open it from the terminal:

**Windows:**

```powershell
explorer out\crm
```

**Mac:**

```bash
open out/crm
```

### Step 7 (optional): Record your own memo

**Windows:**

```powershell
python app.py --mic
```

**Mac:**

```bash
python3 app.py --mic
```

Speak for up to 90 seconds, then stay quiet for two seconds so it knows you've finished.

## Make it your own

### Use a recording from your phone

Copy the recording into this folder, then run:

**Windows:**

```powershell
python app.py my_memo.m4a
```

**Mac:**

```bash
python3 app.py my_memo.m4a
```

M4A and MP3 files need [ffmpeg](https://ffmpeg.org/download.html), a free tool. WAV files work without it.

### Use your own contacts

1. **Export your contacts** from your CRM or phone as a CSV file, with the columns `name`, `company` and `email`. Common names such as `Full Name`, `Organisation` and `E-mail` work too.
2. **Save it** as `my_contacts.csv` in this folder. In Excel, use **Save As > CSV UTF-8**.
3. **Run it:**

**Windows:**

```powershell
python app.py --contacts my_contacts.csv
```

**Mac:**

```bash
python3 app.py --contacts my_contacts.csv
```

The email draft is addressed for you when the person has an email there, unless two people have the same name.

#### How the contacts sheet is kept up to date

The sheet is `out/crm/contacts.csv`. Each run brings it and your contacts file together:

- **People added by earlier memos stay**, and nobody is added twice. People are matched by name, so if a memo mentions a second "Rahul Jain", add that person yourself.
- **Your corrections are kept**, in either file. If you changed the same detail in both, the sheet wins and a `Note:` tells you.
- **Someone you delete stays deleted.** If you delete them from your contacts file, they leave the sheet too, and a `Note:` names them.
- **If you switch to another contacts file**, people who are only in the first one are set aside with your edits, and come back when you use that file again. People added by memos stay all the time.

### Put your name on the email

**Windows:**

```powershell
python app.py --me "Your Name"
```

**Mac:**

```bash
python3 app.py --me "Your Name"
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
| `Error: memo not found ...` | The file name is misspelled, or the file is in another folder. | Check the name and that the file is in this folder. |
| `Error: contacts file not found ...` | The file after `--contacts` doesn't exist. | Check the name. |
| `Error: ... has no 'name' column. ...` | The first line of your contacts file has no column for people's names. Nothing was sent. | Rename that column to `name`. If all the columns show as one name with `;` in it, save the file again as **CSV UTF-8**. |
| `Error: ... is not saved as UTF-8. In Excel, use Save As > CSV UTF-8.` | Excel saved a plain "CSV". | Save it again as **CSV UTF-8**. |
| `Error: ...contacts.csv is open in another program. ...` | Excel has the file open. | Close it in Excel and run again. |
| `Error: no speech was heard in the memo.` | The recording is silent, or the microphone is off. | Play the recording to check it. |
| `Error: microphone input needs the sounddevice package. ...` | One add-on is missing. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| The microphone hears nothing | The terminal isn't allowed to use the microphone. | **Windows:** open **Settings > Privacy & security > Microphone** and allow desktop apps. **Mac:** open **System Settings > Privacy & Security > Microphone**, turn on Terminal, then close and reopen it. |
| A message that mentions ffmpeg and "the README's Troubleshooting" (this section) | Your recording isn't a WAV file, and ffmpeg, the free tool that converts it, isn't installed. | **Windows:** run `winget install ffmpeg`. **Mac:** install [Homebrew](https://brew.sh), then run `brew install ffmpeg`. Then open a new terminal in this folder and run [Step 1b](#step-1-make-a-private-python-space). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
    M[Voice memo<br/>Hindi + English] --> P[Gnani Prisma v3.0<br/>contacts as keyterms]
    C[(contacts.csv)] -. names .-> P
    P -- transcript --> E[Gnani Evon v3.5<br/>people, actions,<br/>intros, meeting]
    E --> D[Dates resolved<br/>from today]
    D --> J[CRM record .json]
    D --> CSV[contacts.csv]
    D --> EML[Email draft .eml]
    D --> ICS[Invite .ics]
```

Reading it left to right:

1. **Voice memo** is a recording or your microphone.
2. **Prisma** turns it into text. Names from **contacts.csv** help it spell people and companies.
3. **Evon** picks out people, actions, introductions and meetings.
4. **Dates resolved from today** happens in the program, not in Evon, so "Thursday" is worked out the same way every time.
5. **CRM record, contacts.csv, email draft and invite** are your four results.

## For developers: how the code works

The program is [app.py](app.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `transcribe()` | Splits a long memo at its pauses and sends each piece with the text so far. |
| `resolve_date()` | Turns "Thursday" or "next week Tuesday" into a date, or leaves it with a note to check. |
| `read_contacts()`, `merge_contacts()` | Read your contacts and combine them with the sheet. |
| `main()` | Asks Evon for one JSON object and writes the files. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. The memo is cut at pauses into pieces under 25 seconds and sent to `POST /stt/v3` (`model: prisma-v3.0`, `format: codemix`, `language_code: hi-IN,en-IN`) with the names and companies from your contacts and the contacts sheet as `keyterms` (the first 200). Each piece carries the previous text as `previous_text`.
2. Evon (`evon-v3.5`) gets the transcript, today's date and your known contacts, and returns one JSON object.
3. Evon only copies the day as it was said. `resolve_date` turns weekdays and "next week" into real dates in code. A date that has just gone ("20 December" said on the 24th) or two days at once ("Monday and Wednesday") is left as it was said, with "(check this date)". If no time was said, the invite is set for 11:00 and the program tells you to check it.
4. The record, contacts sheet, `.eml` draft (marked unsent) and `.ics` invite (in UTC, so every calendar app agrees) are written.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon returns one JSON object with people, action items, intros, a follow-up meeting and an email draft. Dates are then resolved in code from today's date.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **Send to your CRM.** POST the record to HubSpot, Zoho or Salesforce at the end of `main()`. The JSON already has people, tasks and a summary.
- **WhatsApp memos.** Forward voice notes to cookbook 47's `whatsapp.py` and call this script's functions on them.
- **Your own fields.** Add keys to the Evon prompt (deal size, product interest) and to the record.
- **Reminders.** Turn each action item with a due date into its own `.ics` reminder.

### Before you use it for real

- **Proper nouns.** Keep `contacts.csv` current; keyterms are the biggest help for names.
- **Privacy.** Memos can include personal details about clients. Keep `out/crm/` private, and don't commit it.
- **Review before sending.** The email is a draft on purpose; read it before you send.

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
| `memo` | `public/sample.wav` | voice memo |
| `--mic` | off | record a memo with your microphone instead |
| `--contacts` | `data/contacts.csv` | your contacts CSV (name, company, email, ...) |
| `--me` | `Me` | your name, to sign the email draft |
| `--today` | - | pretend today is this date, YYYY-MM-DD (for testing) |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma and Evon |

`python app.py --help` prints the same list.

## Privacy

Memos can hold personal details about clients. The recording goes to Gnani's Prisma service, and the text and your contacts' names and companies go to Gnani too. Keep `out/crm` on your own systems and delete what you no longer need. The sample voices are Timbre 3 voices, not real people. The contacts are made up.

> **Last tested:** 21 Dec 2026 with `prisma-v3.0` and `evon-v3.5` on the sample files, Windows, Python 3.14. 

## Next steps

Other Gnani cookbooks that build on this one:

- **Standup to decisions, blockers and tickets**, for a whole team's meeting
- **Searchable voice-note archive**, to search through many voice notes
- **Hands-free data entry for field agents**, to fill in a form by voice and hear it read back

## Common questions

- **Does it understand Hinglish memos?** Yes. Prisma's code-mix output keeps English words in English letters inside Hindi speech.
- **How does it get dates right?** Evon reads the day mentioned, and the code works out the actual date from today.
- **Will names be spelled correctly?** Names and companies in your contacts file are sent as keyterms, which keeps them spelled as you have them.
- **Can I open the email in Outlook?** Yes. The `.eml` file opens as a draft in Outlook or Apple Mail.
- **Does it send anything automatically?** No. It writes files; you decide what to send.

<details>
<summary><strong>Full script</strong> (the whole of app.py, for reading on the web)</summary>

```python app.py
"""Voice-driven personal CRM: turn a 30-second voice memo after a meeting into CRM-ready records.

Say what happened after a client meeting, in Hindi, English or a mix:
  "आज HSR Layout में Nimbus Pay के Karthik Raman से मिला। उन्हें Thursday तक
   Prisma latency deck भेजना है, और Meera Iyer से intro करवाना है।"

  1. Gnani Prisma v3.0 transcribes it, with your contacts' names as keyterms so Indian
     names and company names come out spelled right.
  2. Gnani Evon v3.5 pulls out the people, action items with real due dates, intros to make,
     and a follow-up meeting.
  3. You get a CRM record (JSON), an updated contacts sheet (CSV), a follow-up email draft
     (.eml, opens in Outlook or Apple Mail) and a calendar invite (.ics).

    python app.py --dry-run            # preview with public/sample.wav
    python app.py                      # real run with public/sample.wav
    python app.py my-memo.m4a          # your own memo
    python app.py --mic                # record a memo now
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import json
import os
import re
import uuid
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path

import gnani

HERE = Path(__file__).resolve().parent
SAMPLE_RATE = 16000
WEEKDAYS = [("monday", "सोमवार"), ("tuesday", "मंगलवार"), ("wednesday", "बुधवार"),
            ("thursday", "गुरुवार", "गुरूवार", "वीरवार", "बृहस्पतिवार"), ("friday", "शुक्रवार"), ("saturday", "शनिवार"),
            ("sunday", "रविवार", "इतवार")]
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
MONTH = (r"\b(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|"
         r"nov(?:ember)?|dec(?:ember)?)\b")


def transcribe(client: gnani.Gnani, audio_path: Path | None, keyterms: list[str], mic: bool) -> str:
    """Memos can run past 30 s, so long ones are split at pauses with context carried across."""
    if mic:
        print("Speak your memo, then pause for two seconds.")
        audio = gnani.record_until_silence(SAMPLE_RATE, max_s=90, silence_s=2.0)
        mock = None
    else:
        audio, _ = gnani.load_audio(audio_path, SAMPLE_RATE)
        mock = gnani.ref_text_for(audio_path)
    text = ""
    for i, (a, b) in enumerate(gnani.split_on_silence(audio, SAMPLE_RATE, max_s=25)):
        r = client.stt(gnani.wav_bytes(audio[a:b], SAMPLE_RATE), language="hi-IN,en-IN", fmt="codemix",
                       keyterms=keyterms, previous_text=text or None,
                       mock_text=(mock if i == 0 else "") if mock is not None else None)
        text = f"{text} {r.get('transcript', '')}".strip()
    return text


def resolve_date(text: str | None, today: date) -> str | None:
    """The day as it was said -> a date, or None if it isn't clear.

    'thursday' is the coming Thursday. 'next week tuesday' and 'next tuesday' are in next Monday-to-Sunday's week."""
    t = " ".join(re.sub(r"[.,]", " ", (text or "").lower().replace("\u093c", "")).split())
    if not t:
        return None
    days = sum(any(name in t for name in names) for names in WEEKDAYS)
    near = len(re.findall(r"\btomorrow\b|\btoday\b|(?<!\S)(?:कल|परसों|आज)(?!\S)", t))
    if days > 1 or near + days > 1 and re.search(r"\band\b|&|(?<!\S)और(?!\S)", t):  # "monday and wednesday": one date would drop the other
        return None
    # Two days, or a day this can't work out: "5 or 6 january", "friday in 2 weeks", "next month monday"
    if (re.search(r"\bor\b|(?<!\S)या(?!\S)|\d ?(?:to|-|–|से) ?\d|\bmonth|महीने|\bafter next\b", t)
            or re.search(r"\d(?:st|nd|rd|th)? ?(?:and|&|और) ?\d", t)
            or re.search(r"\bweeks?\b", t) and re.search(r"\d", t) and re.search(r"day\b", t)):
        return None
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)? (?:of )?" + MONTH + r"(?: (\d{4}))?", t)
    day, month, year = m.groups() if m else (None, None, None)
    if not m and (m := re.search(MONTH + r" (\d{1,2})(?:st|nd|rd|th)?\b(?: (\d{4}))?", t)):
        month, day, year = m.groups()
    if m:
        for y in [int(year)] if year else [today.year, today.year + 1]:  # the next time that date comes round
            with contextlib.suppress(ValueError):
                found = date(y, MONTHS.index(month[:3]) + 1, int(day))
                if year or found >= today:
                    return found.isoformat()
                if (today - found).days <= 31:  # "20 december" said on the 24th: just gone, or a slip? Not next year without asking
                    return None
        return None
    if re.search(MONTH + r"|\b(?:not|last|previous|ago)\b|नहीं|पिछले|पिछली", t):  # "first monday of january", "last friday"
        return None
    if re.search(r"\bday after tomorrow\b|(?<!\S)परसों(?!\S)", t):
        return (today + timedelta(days=2)).isoformat()
    if re.search(r"\btomorrow\b|(?<!\S)कल(?!\S)", t):
        return (today + timedelta(days=1)).isoformat()
    if re.search(r"\btoday\b|\btonight\b|(?<!\S)आज(?!\S)", t):
        return today.isoformat()
    if m := re.search(r"in (\d{1,3}) (day|week)s?", t):
        return (today + timedelta(days=int(m[1]) * (7 if m[2] == "week" else 1))).isoformat()
    for i, names in enumerate(WEEKDAYS):
        if any(name in t for name in names):
            if re.search(r"\bnext\b|अगले|अगली", t):
                return (today + timedelta(days=7 - today.weekday() + i)).isoformat()
            return (today + timedelta(days=(i - today.weekday()) % 7 or 7)).isoformat()
    return None


def days_together(text: str, transcript: str) -> str | None:
    """'monday' -> 'monday and wednesday' when the memo named both days together. Evon can pass on only the first."""
    days = {name.replace("\u093c", ""): i for i, names in enumerate(WEEKDAYS) for name in names}
    memo, one = " ".join(transcript.lower().replace("\u093c", "").split()), text.lower().replace("\u093c", "")
    names = "|".join(sorted(map(re.escape, days), key=len, reverse=True))
    for m in re.finditer(rf"({names}),? (?:and|or|और|या|&) ({names})", memo):
        pair = {days[m[1]], days[m[2]]}
        if len(pair) == 2 and any(name in one and i in pair for name, i in days.items()):
            return m[0]
    return None


def day_said(text: str | None, today: date, transcript: str = "") -> str | None:
    """A date worked out here in code. Evon's own arithmetic can be a day out, so a finished date from it is only a hint."""
    if isinstance(text, (dict, list)):  # now and then it wraps the day in an object
        text = " ".join(str(v) for v in (text.values() if isinstance(text, dict) else text) if v)
    text = None if str(text or "").strip().lower() in ("", "null", "none") else str(text).strip()
    text = text and days_together(text, transcript) or text
    found = resolve_date(text, today)
    if found or not text:
        return found
    return f"{text} (check this date)"


# A clock time in the memo: "5 बजे", "five pm", "at 5", "half past four". Without one, a time from Evon is made up.
HOUR = r"(?:\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
TIME_SAID_RE = re.compile(r"बजे|बजकर|साढ़े|साढ़े|सवा|पौने|baje|\b\d{1,2}[:.]\d{2}\b|o['’]?clock|\bnoon\b|\b(?:half|quarter) (?:past|to)\b|"
                          r"\b" + HOUR + r"(?: thirty| fifteen)? ?(?:[ap]\.? ?m\b|in the (?:morning|afternoon|evening))|"
                          r"\b(?:at|around|after|before|by) (?:about )?" + HOUR + r"\b(?! ?(?:days?|weeks?|months?|"
                          r"minutes?|hours?|people|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec))|"
                          r"மணி|గంట|ಗಂಟೆ|മണി|টায়|টার|বাজে|वाजता|વાગ્યે|ਵਜੇ", re.I)


FIELDS = ["name", "company", "email", "phone_last4", "notes"]
HEADERS = {  # what a CRM or phone export may call a column -> our name for it
    "name": "name", "full name": "name", "contact name": "name", "customer name": "name", "client name": "name", "नाम": "name",
    "company": "company", "company name": "company", "organization": "company", "organisation": "company",
    "organization name": "company", "organisation name": "company", "account name": "company",
    "email": "email", "e mail": "email", "email address": "email", "e mail address": "email", "email id": "email",
    "e mail 1 value": "email", "phone last4": "phone_last4", "notes": "notes",
}


def read_contacts(path: Path) -> list[dict]:
    """A contacts CSV, whatever its columns are called. Columns this script doesn't use are kept as they are."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            header, *rows = list(csv.reader(f)) or [[]]
    except UnicodeDecodeError:
        raise gnani.GnaniError(f"Error: {path.name} is not saved as UTF-8. In Excel, use Save As > CSV UTF-8.") from None
    columns = []
    for title in header:
        ours = HEADERS.get(" ".join(re.sub(r"[\s_-]+", " ", title.lower()).split()))
        columns.append(ours if ours and ours not in columns else title.strip())
    contacts = [dict(zip(columns, (v.strip() for v in row))) for row in rows if any(v.strip() for v in row)]
    if "name" not in columns:  # phone and Outlook exports split it
        parts = [c for want in ("first name", "middle name", "last name") for c in columns if c.lower().replace("_", " ") == want]
        if contacts and not parts:
            raise gnani.GnaniError(f"Error: {path.name} has no 'name' column. It has: {', '.join(columns)}. Nothing was sent.")
        for c in contacts:
            c["name"] = " ".join(c[p] for p in parts if c.get(p))
    return contacts


def same(a: str | None, b: str | None) -> bool:
    """The same words, ignoring capitals and extra spaces."""
    return (a or "").casefold().split() == (b or "").casefold().split()


def pair_up(rows: list[dict], others: list[dict], sure: bool = False) -> dict[int, int]:
    """Which row is the same person in both lists. Two people can share a name, so name and company are tried first.
    sure: two different companies always mean two people. Otherwise, the company may have been corrected."""
    pairs = {}
    for with_company in (True, False):
        for i, row in enumerate(rows):
            if i not in pairs and row.get("name"):
                match = next((j for j, other in enumerate(others) if j not in pairs.values() and same(row["name"], other.get("name"))
                              and (same(row.get("company"), other.get("company")) or not with_company
                                   and not (sure and row.get("company") and other.get("company")))), None)
                if match is not None:
                    pairs[i] = match
    return pairs


def change_file(run: dict, name: str, contacts: list[dict], sheet: list[dict]) -> list[dict]:
    """Another contacts file than last time is not people being deleted. Rows of people who are only in the other file
    are set aside in `run`, with your edits, and come back when that file is used again. Returns the sheet to use."""
    if run["file"] != name:
        here, in_sheet = pair_up(run["contacts"], contacts, sure=True), pair_up(run["contacts"], sheet)
        away = [i for i in range(len(run["contacts"])) if i not in here]
        if away:
            earlier = run["set_aside"].get(run["file"], {"contacts": [], "sheet": []})  # there if a run was stopped halfway
            rows, people = [sheet[in_sheet[i]] for i in away if i in in_sheet], [run["contacts"][i] for i in away]
            run["set_aside"][run["file"]] = {"contacts": people + [c for c in earlier["contacts"] if c not in people],
                                             "sheet": rows + [r for r in earlier["sheet"] if r not in rows]}
            sheet = [row for j, row in enumerate(sheet) if j not in {in_sheet.get(i) for i in away}]
            run["contacts"] = [c for i, c in enumerate(run["contacts"]) if i in here]
            if rows:
                print(f"Note: this is another contacts file than last time. {', '.join(r['name'] for r in rows)} will be back "
                      f"in the contacts sheet, with your edits, when you use {Path(run['file']).name} again.")
    back = run["set_aside"].pop(name, None)
    if back:
        twice = pair_up(back["sheet"], sheet, sure=True)  # a memo may have added one of them again meanwhile
        for i, row in enumerate(back["sheet"]):
            newer = sheet[twice[i]] if i in twice else {}
            back["sheet"][i] = {**newer, **{k: v for k, v in row.items() if v or not newer.get(k)}}
        sheet = [row for j, row in enumerate(sheet) if j not in twice.values()] + back["sheet"]
        run["contacts"] = run["contacts"] + [c for c in back["contacts"] if c not in run["contacts"]]
    return sheet


def merge_contacts(contacts: list[dict], sheet: list[dict], last: list[dict] | None) -> list[dict]:
    """Your contacts file, plus what is only in the sheet from earlier runs: people added by memos, and your own edits.

    `last` is the contacts file as it was on the last run. It shows which of the two files a change was made in."""
    in_sheet, in_last = pair_up(contacts, sheet), pair_up(contacts, last or [])
    merged = []
    for i, mine in enumerate(contacts):
        if i not in in_sheet:
            if i not in in_last:  # new in your contacts file (if not new, you deleted it from the sheet)
                merged.append(dict(mine))
            continue
        old, was, row = sheet[in_sheet[i]], (last or [])[in_last[i]] if i in in_last else None, dict(mine)
        for field in dict.fromkeys([*mine, *old]):
            yours, theirs = mine.get(field) or "", old.get(field) or ""
            before = (was or {}).get(field) or ""
            if yours == theirs or (was and theirs == before):
                continue  # the same, or only the contacts file changed
            if (was and yours == before) or not yours:
                row[field] = theirs  # only the sheet changed
            elif theirs:
                row[field] = theirs if was or last is None else yours
                print(f"Note: {mine['name']} has two values for {field}: '{yours}' in your contacts file and '{theirs}' "
                      f"in the contacts sheet. Using '{row[field]}'.")
        merged.append(row)
    left = [row for j, row in enumerate(sheet) if j not in in_sheet.values() and row.get("name")]
    old_people = [row for j, row in enumerate(last or []) if j not in in_last.values()]
    gone = pair_up(left, old_people)
    if gone:
        print(f"Note: left out of the contacts sheet, because they are no longer in your contacts file: "
              f"{', '.join(left[i]['name'] for i in sorted(gone))}.")
    return merged + [row for i, row in enumerate(left) if i not in gone]


def mock_extract(messages: list[dict]) -> str:
    """Dry-run stand-in for Evon, matching the sample memo."""
    return json.dumps({
        "summary": "(preview) Met Karthik Raman of Nimbus Pay at HSR Layout.",
        "people": [{"name": "Karthik Raman", "company": "Nimbus Pay", "where_met": "HSR Layout"},
                   {"name": "Meera Iyer", "company": "", "where_met": ""}],
        "action_items": [{"task": "Send the Prisma latency deck to Karthik Raman", "owner": "me", "due": "thursday"},
                         {"task": "Introduce Karthik Raman to Meera Iyer", "owner": "me", "due": None}],
        "intros": [{"introduce": "Karthik Raman", "to": "Meera Iyer", "why": "(preview)"}],
        "follow_up_meeting": {"with": "Karthik Raman", "when": "next week tuesday", "time": None, "minutes": 30,
                              "title": "Follow-up call with Karthik Raman"},
        "email": {"to": "Karthik Raman", "subject": "(preview) Great meeting today",
                  "body": "(preview) Hi Karthik,\n\nThanks for meeting today. I'll send the Prisma latency deck by Thursday and introduce you to Meera.\n\nBest regards"},
    })


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Voice memo to CRM record, email draft and calendar invite with Gnani Prisma v3.0 and Evon v3.5.")
    p.add_argument("memo", nargs="?", default=str(HERE / "public" / "sample.wav"), help="voice memo (default public/sample.wav)")
    p.add_argument("--mic", action="store_true", help="record a memo with your microphone instead")
    p.add_argument("--contacts", default=str(HERE / "data" / "contacts.csv"), help="your contacts CSV (name, company, email, ...)")
    p.add_argument("--me", default="Me", help="your name, to sign the email draft (default Me)")
    p.add_argument("--today", help="pretend today is this date, YYYY-MM-DD (for testing)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma and Evon")
    return p


def main() -> None:
    args = build_parser().parse_args()
    memo = None if args.mic else Path(args.memo)
    if memo is not None and not memo.is_file():
        raise gnani.GnaniError(f"Error: memo not found: {memo}")
    contacts_path = Path(args.contacts)
    if not contacts_path.is_file() and args.contacts != build_parser().get_default("contacts"):
        raise gnani.GnaniError(f"Error: contacts file not found: {contacts_path}")
    contacts = read_contacts(contacts_path) if contacts_path.is_file() else []
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "crm"
    sheet, last_path = out_dir / "contacts.csv", out_dir / "contacts_last_run.json"
    using_sheet = sheet.is_file() and (not contacts_path.is_file() or sheet.samefile(contacts_path))
    if using_sheet and not contacts_path.is_file():  # a missing file is not everyone being deleted
        contacts = read_contacts(sheet)
    own_file = None if using_sheet else [dict(c) for c in contacts]
    file_name = os.path.normcase(contacts_path.resolve())
    last_run = json.loads(last_path.read_text(encoding="utf-8")) if last_path.is_file() else {}

    def save_last_run(run: dict) -> None:
        new = last_path.with_name(last_path.name + ".new")
        new.write_text(json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8")
        new.replace(last_path)
    if sheet.is_file():
        try:
            open(sheet, "a").close()
        except PermissionError:
            raise gnani.GnaniError(f"Error: {sheet} is open in another program. Close it and run again.") from None
        if own_file is not None:
            rows = read_contacts(sheet)
            if last_run:
                rows = change_file(last_run, file_name, own_file, rows)
            contacts = merge_contacts(own_file, rows, last_run.get("contacts"))
    today = date.fromisoformat(args.today) if args.today else date.today()
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_extract)

    keyterms = [c["name"] for c in contacts if c.get("name")] + [c["company"] for c in contacts if c.get("company")]
    transcript = transcribe(client, memo, keyterms, args.mic)
    if not transcript:
        raise gnani.GnaniError("Error: no speech was heard in the memo.")
    print(f"Heard: {transcript}")

    known = "\n".join(f"- {c['name']} ({c.get('company', '')})" for c in contacts if c.get("name"))
    data = llm.chat_json([
        {"role": "system", "content": (
            f"You turn a salesperson's voice memo into CRM data. Today is {today.isoformat()} ({today.strftime('%A')}), India. "
            "Keep Indian names and company names exactly as spoken; match them to the known contacts when they are clearly "
            "the same person. For every day, copy what was said in simple English words, such as 'thursday', 'tomorrow', "
            "'next week tuesday', '15 january' or 'in 3 days'. Never work out the date yourself; use null if no day was said. "
            "Return JSON with keys: "
            "summary (one sentence, English), people [{name, company, where_met}], action_items [{task, owner: me|other, due}], "
            "intros [{introduce, to, why}], follow_up_meeting {with, when (one string, the day in the same simple words), "
            "time (HH:MM, 24h, null if not said), "
            "minutes, title} or null, email {to, subject, body} (a short, warm follow-up email in English).")},
        {"role": "user", "content": f"Known contacts:\n{known or '(none)'}\n\nMemo:\n{transcript}"}], max_tokens=900, temperature=0.1)

    for item in data.get("action_items", []):
        item["due"] = day_said(item.get("due"), today, transcript)
    meeting = data.get("follow_up_meeting") or None
    if meeting:
        meeting["when"] = day_said(meeting.get("when"), today, transcript)
        if not TIME_SAID_RE.search(transcript):  # don't put an invented time in someone's calendar
            meeting["time"] = None

    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"memo_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    record = {"created": datetime.now().isoformat(timespec="seconds"), "transcript": transcript, **data}
    (out_dir / f"{stem}.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")

    # contacts sheet: add anyone new, keep everyone else, including people added by earlier memos
    added = []
    for person in data.get("people", []):
        name = (person.get("name") or "").strip()
        if name and not any(same(c.get("name"), name) for c in contacts):
            contacts.append({"name": name, "company": person.get("company") or "", "email": "", "phone_last4": "",
                             "notes": f"Met at {person.get('where_met') or 'unknown'} on {today.isoformat()}"})
            added.append(name)
    fields = FIELDS + [k for k in dict.fromkeys(k for c in contacts for k in c) if k not in FIELDS]
    if own_file is not None and last_run.get("set_aside"):  # before the sheet changes, so stopping here loses nobody
        old = json.loads(last_path.read_text(encoding="utf-8"))
        save_last_run({**old, "set_aside": {**old["set_aside"], **last_run["set_aside"]}})
    new_sheet = sheet.with_name("contacts.csv.new")  # written first, then swapped in: stopping halfway loses nobody
    with open(new_sheet, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, restval="")
        w.writeheader()
        w.writerows(contacts)
    new_sheet.replace(sheet)
    if own_file is not None:  # your contacts file as it is now, so the next run can tell which file you changed
        save_last_run({"file": file_name, "contacts": own_file, "set_aside": last_run.get("set_aside", {})})

    # follow-up email draft (.eml opens in Outlook and Apple Mail)
    email = data.get("email") or {}
    if email.get("body"):
        matches = [c for c in contacts if same(c.get("name"), email.get("to"))]
        msg = EmailMessage()  # two people with this name: leave the address for you to fill in
        msg["To"] = (matches[0].get("email") if len(matches) == 1 else "") or email.get("to") or ""
        msg["Subject"] = email.get("subject", "Following up")
        msg["X-Unsent"] = "1"                                   # opens as a draft you can edit and send
        msg.set_content(email["body"].replace("Best regards", f"Best regards,\n{args.me}"))
        (out_dir / f"{stem}_followup.eml").write_bytes(bytes(msg))

    # calendar invite (.ics)
    if meeting and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(meeting.get("when"))):
        ist = timezone(timedelta(hours=5, minutes=30))
        start = datetime.fromisoformat(f"{meeting['when']}T{meeting.get('time') or '11:00'}:00").replace(tzinfo=ist)
        start = start.astimezone(timezone.utc)                  # UTC, so every calendar app reads it the same way
        end = start + timedelta(minutes=int(meeting.get("minutes") or 30))
        fmt = "%Y%m%dT%H%M%S"
        ics = "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Gnani cookbooks//voice CRM//EN", "BEGIN:VEVENT",
                           f"UID:{uuid.uuid4()}@gnani-cookbooks", f"DTSTAMP:{datetime.now(timezone.utc).strftime(fmt)}Z",
                           f"DTSTART:{start.strftime(fmt)}Z", f"DTEND:{end.strftime(fmt)}Z",
                           f"SUMMARY:{meeting.get('title') or 'Follow-up call'}",
                           f"DESCRIPTION:{(data.get('summary') or '').replace(chr(10), ' ')}", "END:VEVENT", "END:VCALENDAR", ""])
        (out_dir / f"{stem}_invite.ics").write_text(ics, encoding="utf-8")

    print(f"Summary: {data.get('summary', '')}")
    for item in data.get("action_items", []):
        print(f"  [ ] {item.get('task')}  (due {item.get('due') or 'no date'})")
    for intro in data.get("intros", []):
        print(f"  intro: {intro.get('introduce')} -> {intro.get('to')}")
    if meeting:
        print(f"  meeting: {meeting.get('title')} on {meeting.get('when')} at "
              f"{meeting.get('time') or '11:00 (no time was said, so check this)'}")
    if added:
        print(f"  new contacts: {', '.join(added)}")
    made = sorted(p.name for p in out_dir.glob(f"{stem}*"))
    print(f"Files in {out_dir}: {', '.join(made)}, contacts.csv")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
