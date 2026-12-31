# Mock interview coach

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Practise a job interview out loud: an AI interviewer asks the questions, listens to your answers, and gives you a score, a spoken tip and a stronger sample answer.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows a whole practice interview with three questions, answers and scores.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Intermediate. No coding needed |
| **Language of the sample** | English (Indian English). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. A microphone to practise for real |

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

Most people never rehearse an interview out loud or hear honest feedback before the real one. This coach asks the questions, listens and tells you what to improve. It says at the start that it is an AI.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [samples/support_executive.json](samples/support_executive.json) | The questions, and what a good answer to each one covers. | "A customer is angry because money was debited twice. How do you handle the call?" |
| Your answers | Spoken into a microphone, or recorded. The sample has three recordings. | [samples/answers/](samples/answers) |

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | The question is asked out loud. | **Timbre 3**, Gnani's text-to-speech service |
| 2 | Your answer becomes text, however long it is. | **Prisma**, Gnani's speech-to-text service |
| 3 | It is compared with what a good answer covers, and scored from 1 to 5. | **Evon**, Gnani's AI writing model |
| 4 | You hear the score and the most useful tip. | **Timbre 3** |

**You get:**

| You get | What it is |
|---|---|
| Spoken feedback | The score and one tip, straight after each answer (when you use a microphone). |
| A written report | For every question: what went well, what to improve and a stronger answer. |

The report is saved after each question, so a practice that stops halfway keeps what you've done.

## Which languages does this work with?

Set `language` in the interview file, and write the questions in that language:

| Set `language` to | Write the questions in | What to expect |
|---|---|---|
| **`en-IN`** | English | **Recommended.** This is what the sample uses and what was tested. |
| `hi-IN` | Hindi, in Hindi script (देवनागरी) | Not tested. |
| `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `pa-IN`, `bn-IN` or `gu-IN` | That language's own script | Not tested. |

**Why is the sample in English?** It is a bank customer-support interview, and many such interviews in India are held in English.

**Writing Hindi questions?** Use Hindi script, not English letters. "Apne baare mein bataiye" can be read in more than one way, and अपने बारे में बताइए can't.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [interview_coach.py](interview_coach.py) | **The program itself.** You run this. | No |
| [samples/support_executive.json](samples/support_executive.json) | **The interview:** three questions for a bank support job. | **Yes**, to practise for your own ([how](#write-your-own-interview)) |
| [samples/answers/](samples/answers) | **Three recorded answers**, and their words as text for the test run. A Timbre 3 voice, not a real person. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. Your written feedback is saved here. Test runs are kept apart, in `out/dry-run`. | No |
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

- **Windows:** open this folder (`049-mock-interview-coach`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

To answer out loud yourself ([Step 7](#step-7-optional-practise-out-loud)). **You don't need one for the first run.**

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

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. It uses the sample answers.

**Windows:**

```powershell
python interview_coach.py samples/support_executive.json --answers samples/answers --dry-run
```

**Mac:**

```bash
python3 interview_coach.py samples/support_executive.json --answers samples/answers --dry-run
```

**You should see** the questions, the answers and a score for each:

```text
Written feedback is saved after each question, in out\dry-run\interviews
  coach: Hello, I'm your practice interviewer. I'm an AI, so treat this as rehearsal. I'll ask three questions. Take your time with each answer.
  coach: Tell me about yourself and why you want this role.
  you: Hi, I am Kavya. I worked for two years in a telecom call centre handling billing questions. I want to move to banking because I like solving money problems for people.
  coach: (preview) That answer scores 4 out of 5. Add one specific example next time.
  coach: A customer is angry because money was debited twice. How do you handle the call?
  you: First I would let the customer speak and say sorry for the trouble. Then I would check the transactions and tell them the extra amount will come back in five to seven days.
  coach: (preview) That answer scores 4 out of 5. Add one specific example next time.
  coach: A caller asks you to share their OTP over the phone to speed things up. What do you do?
  you: I would tell them I cannot take the OTP and that the bank never asks for it.
  coach: (preview) That answer scores 2 out of 5. Add one specific example next time.
  coach: That's the end of the practice. Your overall score is 10 out of 15. Your written feedback is saved.
Overall 10/15. Written feedback: out\dry-run\interviews\support_executive_20261229-183418.md
[dry run] 11 request(s), 679 characters, 27.1 s of audio, 3 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) The scores and tips are made up for the test, so they are marked `(preview)`. Nothing is played or spoken.

### Step 5: Run the sample interview for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python interview_coach.py samples/support_executive.json --answers samples/answers
```

**Mac:**

```bash
python3 interview_coach.py samples/support_executive.json --answers samples/answers
```

The coach goes through the three questions using the sample answers. **You should see** the same layout with real scores and tips. With recorded answers the coach's voice isn't played: you read what it says, and hear it when you practise with a microphone ([Step 7](#step-7-optional-practise-out-loud)). On our run the three answers got 9 out of 15. Yours can differ a little, because Evon does the scoring.

### Step 6: Read your feedback

Open the `out` folder inside this folder, then `interviews`. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **support_executive_DATE-TIME.md** | The written feedback, one file for each practice. | Any text editor. It looks best in VS Code (press **Ctrl + Shift + V**, or **Cmd + Shift + V** on a Mac, to see it formatted). |

Open it from the terminal:

**Windows:**

```powershell
explorer out\interviews
```

**Mac:**

```bash
open out/interviews
```

If a practice stopped early, the file says "Not finished" and has no overall score.

### Step 7 (optional): Practise out loud

**Windows:**

```powershell
python interview_coach.py samples/support_executive.json --mic
```

**Mac:**

```bash
python3 interview_coach.py samples/support_executive.json --mic
```

1. **Listen** to the question.
2. **Answer out loud.** You have up to two minutes.
3. **Stay quiet for two seconds** when you've finished, so the coach knows.
4. **Listen** to your score and tip.

Press **Ctrl + C** to stop early. The feedback so far is kept.

## Make it your own

### Write your own interview

Copy [samples/support_executive.json](samples/support_executive.json) to `my_interview.json` in this folder and open it in any text editor.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

| Field | What it means | Rules |
|---|---|---|
| `role` | The job. | Needed. |
| `language` | The language of the interview. | See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `voice` | The interviewer's voice. | One of [the 13 voices](#the-13-voices). |
| `intro` | What the coach says first. | Keep the part that says it is an AI. |
| `id` | A short name for each question. | A different one for each, such as `q1`. |
| `ask` | The question. | Needed. |
| `good_answer` | What a good answer covers. **The coach compares your answer with this**, so make it specific. | Needed. |

#### A blank template to start from

```json
{
  "role": "Data analyst (fintech)",
  "language": "en-IN",
  "voice": "Harshad",
  "intro": "Hello, I'm your practice interviewer. I'm an AI, so treat this as rehearsal.",
  "questions": [
    {"id": "q1", "ask": "Walk me through a dashboard you built.",
     "good_answer": "Business question, data sources, key metric, one decision it changed."},
    {"id": "q2", "ask": "YOUR QUESTION",
     "good_answer": "WHAT A GOOD ANSWER COVERS"}
  ]
}
```

**A missing comma is the most common mistake.** Put one after every `}` in the list, except the last.

#### Practise with it

**Windows:**

```powershell
python interview_coach.py my_interview.json --mic
```

**Mac:**

```bash
python3 interview_coach.py my_interview.json --mic
```

### Change the voice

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). An interviewer should sound calm and serious.

### Use recorded answers

Save each answer as a WAV file named after its question, such as `q1.wav`, in a folder called `my_answers`. Then run it with `--answers my_answers` instead of `--mic`.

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
| `Error: use --mic to answer out loud, or --answers with a folder of recordings ...` | The command doesn't say where your answers come from. | Add `--mic`, or `--answers samples/answers`. |
| `Error: interview file not found ...` | The file name is misspelled, or the file is in another folder. | Check the name. Windows can hide the ending, so `my_interview.json` may really be `my_interview.json.txt`. |
| `Error: no answers found in ...` | The folder after `--answers` has no recording named after a question. | Name each file after its question's `id`, such as `q1.wav`. |
| `Error: my_interview.json has a typing mistake at or just before line ...` | A comma, quote or bracket is missing or extra near that line. | Compare that line with the sample file. |
| `Error: '...' is not a voice this cookbook uses. ...` | The `voice` in the interview file is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| Your answer is cut off early | You paused for more than two seconds. | Keep talking, or use recorded answers. |
| `Error: microphone input needs the sounddevice package. ...` | One add-on is missing. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| The microphone hears nothing | The terminal isn't allowed to use the microphone. | **Windows:** open **Settings > Privacy & security > Microphone** and allow desktop apps. **Mac:** open **System Settings > Privacy & Security > Microphone**, turn on Terminal, then close and reopen it. |
| A message that mentions ffmpeg and "the README's Troubleshooting" (this section) | Your recording isn't a WAV file, and ffmpeg, the free tool that converts it, isn't installed. | **Windows:** run `winget install ffmpeg`. **Mac:** install [Homebrew](https://brew.sh), then run `brew install ffmpeg`. Then open a new terminal in this folder and run [Step 1b](#step-1-make-a-private-python-space). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
    J[interview.json<br/>questions + what a<br/>good answer covers] --> T1[Gnani Timbre v3.0<br/>asks]
    T1 --> U[You answer<br/>out loud]
    U --> P[Gnani Prisma v3.0<br/>split at pauses]
    P -- your answer --> E[Gnani Evon v3.5<br/>score 1-5, tips,<br/>stronger answer]
    E -- 2 sentences --> T2[Gnani Timbre v3.0<br/>spoken feedback]
    E --> R[report.md]
```

Reading it left to right:

1. **interview.json** holds the questions and what a good answer covers.
2. **Timbre** asks the question.
3. **You answer out loud**, or a recording is used.
4. **Prisma** turns it into text. A long answer is split where you pause.
5. **Evon** gives a score, tips and a stronger answer.
6. **Spoken feedback** is two sentences. Everything else goes into **report.md**.

## For developers: how the code works

The program is [interview_coach.py](interview_coach.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `transcribe()` | Cuts a long answer at its pauses and sends each piece with the text so far. |
| `main()` | Asks, listens, scores, speaks the feedback and saves the report after every question. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. Each question is spoken with Timbre (`POST /api/v1/tts/inference`, `model: timbre-v3.0`).
2. Your answer is recorded until you pause for two seconds, then cut at pauses into pieces under 25 seconds. Each piece goes to Prisma (`POST /stt/v3`, `model: prisma-v3.0`) with the previous text as `previous_text`.
3. Evon (`evon-v3.5`) gets the question, what a good answer covers and your answer, and returns JSON with a score, what went well, what to improve, a stronger answer and two spoken sentences.
4. The spoken sentences go back through Timbre; everything else goes into the report. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Feedback comes back as JSON with a score, tips, a stronger answer and two spoken sentences.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **Follow-up questions.** After each answer, ask Evon for one follow-up question based on what you said, and speak it before moving on.
- **Delivery feedback.** Count filler words ("um", "matlab", "basically") and words per minute from the transcript and add them to the report.
- **Campus programmes.** Load question banks per role and share the reports with placement cells.
- **Harder interviewer.** Change the system prompt in `main()` from "encouraging but honest" to "strict panel interviewer".

### Before you use it for real

- **Long answers.** There's no 30-second limit on answers; they are split at pauses automatically.
- **Privacy.** Answers can include personal details. Reports stay on the candidate's computer.
- **Fairness.** Scores are guidance from an AI, not a hiring decision. Say so if you offer it to candidates.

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
| `interview` | required | interview JSON: role, questions and what good answers cover |
| `--answers` | - | folder of recorded answers named <question id>.wav, instead of a microphone |
| `--mic` | off | answer out loud through your microphone |
| `--max-answer` | `120` | longest answer in seconds with --mic |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

`python interview_coach.py --help` prints the same list.

## Privacy

Answers can include personal details. The recordings go to Gnani's Prisma service and the text to Evon; the report stays on your computer, in `out/interviews`. **The scores are practice guidance from an AI, not a hiring decision.** Don't use them to rank or reject candidates. The sample voices are Timbre 3 voices, not real people.

> **Last tested:** 21 Dec 2026 with `timbre-v3.0`, `prisma-v3.0` and `evon-v3.5` on the sample files, Windows, Python 3.14. It used the recorded sample answers.

## Next steps

Other Gnani cookbooks that build on this one:

- **Voice tutor for viva practice**, for spoken exam questions with hints
- **Spoken English coach**, to work on grammar and pronunciation
- **Insurance agent pitch practice**, for a practice call with a difficult customer

## Common questions

- **Can I answer for more than 30 seconds?** Yes. Answers up to two minutes are split at pauses and transcribed with context carried across.
- **What does the feedback include?** A 1 to 5 score, what went well, what to improve and a stronger sample answer.
- **Can I practise in Hindi?** Yes. Set the interview's language to `hi-IN` and write the questions in Hindi.
- **Does the coach say it is an AI?** Yes, in its introduction.
- **Where is the written feedback?** In a Markdown file in `out/interviews/`, one per practice session. It is updated after every question. If the practice stopped early, the file says "Not finished" and has no overall score.

<details>
<summary><strong>Full script</strong> (the whole of interview_coach.py, for reading on the web)</summary>

```python interview_coach.py
"""A mock interview coach that asks questions out loud and gives spoken and written feedback.

Gnani Timbre v3.0 asks each question. You answer out loud. Gnani Prisma v3.0 transcribes
the answer (long answers are split at pauses, with context carried across). Gnani Evon
v3.5 compares it with what a good answer covers and gives a score, what went well, what
to improve and a stronger sample answer. The short feedback is spoken back to you, and
everything is saved as a Markdown report.

    python interview_coach.py samples/support_executive.json --answers samples/answers --dry-run
    python interview_coach.py samples/support_executive.json --mic
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

import gnani

SAMPLE_RATE = 16000
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}


def transcribe(client: gnani.Gnani, audio: np.ndarray, language: str, mock: str | None) -> str:
    """Answers can run past 30 s, so split at pauses and carry context (see cookbook 41)."""
    pieces = gnani.split_on_silence(audio, SAMPLE_RATE, max_s=25)
    text = ""
    for i, (a, b) in enumerate(pieces):
        result = client.stt(gnani.wav_bytes(audio[a:b], SAMPLE_RATE), language=language, previous_text=text or None,
                            mock_text=(mock if i == 0 else "") if mock is not None else None)
        text = f"{text} {result.get('transcript', '')}".strip()
    return text


def mock_feedback(messages: list[dict]) -> str:
    answer = messages[-1]["content"].split("Answer:", 1)[-1].strip()
    words = len(answer.split())
    score = 4 if words > 25 else 2
    return json.dumps({
        "score": score,
        "went_well": "You answered the question directly." if words else "",
        "improve": "Add a specific example and a clear next step." if score < 4 else "Close with a one-line summary.",
        "better_answer": "(preview) A stronger answer would name the steps in order and end with what the customer can expect.",
        "spoken_feedback": f"(preview) That answer scores {score} out of 5. Add one specific example next time.",
    })


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Practise interviews by voice with Gnani Timbre v3.0, Prisma v3.0 and Evon v3.5.")
    p.add_argument("interview", help="interview JSON: role, questions and what good answers cover")
    p.add_argument("--answers", help="folder of recorded answers named <question id>.wav, instead of a microphone")
    p.add_argument("--mic", action="store_true", help="answer out loud through your microphone")
    p.add_argument("--max-answer", type=float, default=120, help="longest answer in seconds with --mic (default 120)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre")
    return p


def main() -> None:
    args = build_parser().parse_args()
    if not args.mic and not args.answers:
        raise gnani.GnaniError("Error: use --mic to answer out loud, or --answers with a folder of recordings.")
    path = Path(args.interview)
    if not path.is_file():
        raise gnani.GnaniError(f"Error: interview file not found: {path}")
    iv = gnani.load_json(path)
    if not args.mic and not any((Path(args.answers) / f"{q['id']}.wav").is_file() for q in iv["questions"]):
        raise gnani.GnaniError(f"Error: no answers found in {args.answers}. It needs a recording for each question, named "
                               f"{', '.join(q['id'] + '.wav' for q in iv['questions'])}.")
    language, voice = iv.get("language", "en-IN"), iv.get("voice", "Harshad")
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_feedback)
    play = gnani.player() if args.mic else None
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "interviews"
    out_dir.mkdir(parents=True, exist_ok=True)

    def say(text: str) -> None:
        print(f"  coach: {text}")
        audio = client.tts_pcm(text, voice, language, 1.0, 24000)
        if play:
            play(audio, 24000)

    print(f"Written feedback is saved after each question, in {out_dir}")
    say(iv.get("intro", "Hello, I'm an AI practice interviewer."))
    report = [f"# Mock interview: {iv.get('role', path.stem)}", "", f"Date: {time.strftime('%Y-%m-%d %H:%M')}", ""]
    asked = len(iv["questions"])
    report_path = out_dir / f"{path.stem}_{time.strftime('%Y%m%d-%H%M%S')}.md"
    total = 0

    def save(result: str) -> None:
        """Save after every question, so a run that stops halfway keeps the feedback you already have."""
        report_path.write_text("\n".join(report[:3] + [f"**{result}**\n"] + report[3:]), encoding="utf-8")

    for n, q in enumerate(iv["questions"], 1):
        say(q["ask"])
        if args.mic:
            print("  (answer now; pause for two seconds when you're done)")
            audio = gnani.record_until_silence(SAMPLE_RATE, max_s=args.max_answer, silence_s=2.0)
            mock = None
        else:
            f = Path(args.answers) / f"{q['id']}.wav"
            if not f.is_file():
                print(f"  (no recording {f.name}, skipped)")
                continue
            audio, _ = gnani.load_audio(f, SAMPLE_RATE)
            mock = gnani.ref_text_for(f)
        answer = transcribe(client, audio, language, mock)
        print(f"  you: {answer}")
        report += [f"## {n}. {q['ask']}", "", f"**Your answer:** {answer or '(nothing heard)'}", ""]
        save(f"Not finished: stopped at question {n} of {asked}")
        fb = llm.chat_json([
            {"role": "system", "content": (
                f"You are an encouraging but honest interview coach for the role: {iv.get('role')}. "
                f"Reply in {LANG_NAMES.get(language, 'English')}. Score the answer from 1 to 5 against what a good answer covers. "
                'Return JSON: {"score": n, "went_well": "...", "improve": "...", '
                '"better_answer": "a strong answer in under 80 words", '
                '"spoken_feedback": "two short spoken sentences with the score and the one most useful tip"}')},
            {"role": "user", "content": f"Question: {q['ask']}\nA good answer covers: {q.get('good_answer', '')}\nAnswer: {answer}"}],
            max_tokens=500)
        try:
            score = max(1, min(5, int(fb.get("score", 1))))
        except (TypeError, ValueError):
            score = 1
        total += score
        report += [f"**Score:** {score}/5", "", f"**What went well:** {fb.get('went_well', '')}", "",
                   f"**To improve:** {fb.get('improve', '')}", "", f"**A stronger answer:** {fb.get('better_answer', '')}", ""]
        save(f"Not finished: stopped after question {n} of {asked}")
        say(gnani.ensure_language(llm, fb.get("spoken_feedback") or f"That answer scores {score} out of 5.", language))
    save(f"Overall: {total}/{5 * asked}")
    say(f"That's the end of the practice. Your overall score is {total} out of {5 * asked}. Your written feedback is saved.")
    print(f"Overall {total}/{5 * asked}. Written feedback: {report_path}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
