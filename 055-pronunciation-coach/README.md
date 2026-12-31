# Pronunciation coach for Hindi, Tamil and Kannada

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Hear a phrase, say it back, and see word by word what came through, with a tip for each problem word and a slow clip to repeat.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows an attempt that skips one word, and how the coach points it out.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Intermediate. No coding needed |
| **Language of the sample** | Hindi, with every word also shown in English letters. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser, which you already have. A microphone to practise for real |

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

People learning a new Indian language rarely find out exactly which word went wrong. This coach shows them.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [data/phrases.json](data/phrases.json) | Phrases to practise: three each in Hindi, Tamil and Kannada. | `मुझे स्टेशन जाने का रास्ता बताइए` ("Please tell me the way to the station") |
| Your attempt | Spoken into a microphone, or recorded. The sample skips one word on purpose. | [public/sample.wav](public/sample.wav) |

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | The phrase is spoken naturally. | **Timbre 3**, Gnani's text-to-speech service |
| 2 | Your attempt becomes text, with no hints about the right answer. | **Prisma**, Gnani's speech-to-text service |
| 3 | The two are compared, word by word. | None. It happens on your computer |
| 4 | You get a tip for each problem word. | **Evon**, Gnani's AI writing model |
| 5 | The problem words, then the whole phrase, are spoken slowly for you to repeat. | **Timbre 3** |

**What the score means:** how many words a computer understood. It is a good practice signal, not a score from a language teacher.

**You get:**

| You get | What it is |
|---|---|
| `report.html` | A page with coloured words, the tips and all three clips to play. |
| `shadow.wav` | The slow clip to repeat after. |

## Which languages does this work with?

| Language | Phrases included | What to expect |
|---|---|---|
| **Hindi** | `hi-01` to `hi-03` | **Recommended.** `hi-01` is the sample and was tested. |
| Tamil | `ta-01` to `ta-03` | Not tested with real speech. |
| Kannada | `kn-01` to `kn-03` | Not tested with real speech. |
| `en-IN`, `te-IN`, `ml-IN`, `mr-IN`, `pa-IN`, `bn-IN` or `gu-IN` | None. Add your own ([how](#add-your-own-phrases)) | Not tested. |

**You don't need to read the script.** Every phrase and everything heard is also shown in English letters. The tips are in simple English.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [app.py](app.py) | **The program itself.** You run this. | No |
| [data/phrases.json](data/phrases.json) | **The phrases:** nine short ones. | **Yes**, to add your own ([how](#add-your-own-phrases)) |
| [public/sample.wav](public/sample.wav) | **The sample attempt**, 3 seconds. A Timbre 3 voice, not a real learner. | No |
| [public/sample.ref.txt](public/sample.ref.txt) | The words of the attempt, used by the test run. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. A report and clips for each phrase are saved here. Test runs are kept apart, in `out/dry-run`. | No |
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

- **Windows:** open this folder (`055-pronunciation-coach`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

To practise yourself ([Step 7](#step-7-optional-practise-out-loud)). **You don't need one for the first run.**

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

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. The word-by-word comparison is real.

**Windows:**

```powershell
python app.py --dry-run
```

**Mac:**

```bash
python3 app.py --dry-run
```

**You should see** the phrase, what was heard, and a mark for every word:

```text
Phrase: मुझे स्टेशन जाने का रास्ता बताइए  (Please tell me the way to the station)
        mujhe steshan jaane kaa raastaa bataaie
Heard: मुझे स्टेशन का रास्ता बताइए
       mujhe steshan kaa raastaa bataaie
  ok    मुझे  mujhe
  ok    स्टेशन  steshan
  MISSED जाने  jaane
  ok    का  kaa
  ok    रास्ता  raastaa
  ok    बताइए  bataaie
Score: 83% of words understood
  tip for जाने: (preview) Say it as 'jaa-ne', with a long 'aa'. It means 'to go'.
Report: out\dry-run\coach\hi-01\report.html
[dry run] 4 request(s), 75 characters, 2.8 s of audio, 1 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) `MISSED जाने` is right: the sample skips that word. The reference and slow clips are silent in a test run.

### Step 5: Run the sample for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python app.py
```

**Mac:**

```bash
python3 app.py
```

It takes a few seconds. **You should see** the same layout: the missed word जाने, a score of about 83%, and a tip from Evon. The tip's wording changes from run to run.

| Mark | What it means |
|---|---|
| `ok` | The word came through. |
| `MISSED` | The word wasn't heard. |
| `HEARD` | A different word was heard. It is shown beside it. |
| `extra` | A word that isn't in the phrase. |

### Step 6: Open the report

Open the `out` folder inside this folder, then `coach`, then `hi-01`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **report.html** | The full report. | Double-click to open it in your browser. |
| **shadow.wav** | Each problem word slowly, then the whole phrase slowly. | Double-click to play, and repeat after it. |
| **reference_....wav** | The phrase at normal speed. | Double-click to play. |
| **attempt.wav** | The attempt. | Double-click to play. |
| **result.json** | The same results for a program. | Leave it, or give it to your developer. |

Open it from the terminal:

**Windows:**

```powershell
explorer out\coach\hi-01
```

**Mac:**

```bash
open out/coach/hi-01
```

### Step 7 (optional): Practise out loud

**See all the phrases:**

**Windows:**

```powershell
python app.py --list
```

**Mac:**

```bash
python3 app.py --list
```

**Pick one and say it:**

**Windows:**

```powershell
python app.py --phrase hi-02 --mic
```

**Mac:**

```bash
python3 app.py --phrase hi-02 --mic
```

Listen, say it back, then stay quiet. If a word didn't come through, the slow clip plays for you to repeat. Add `--slow` to hear the phrase more slowly from the start.

## Make it your own

### Add your own phrases

Open [data/phrases.json](data/phrases.json) in any text editor and add a line like this one before the last `}`:

```json
"ta-04": {"language": "ta-IN", "text": "உங்கள் பெயர் என்ன", "meaning": "What is your name", "level": "beginner"}
```

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

| Field | What it means | Rules |
|---|---|---|
| `ta-04` | The phrase's own name. | Different for every phrase. |
| `language` | The language code. | See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `text` | The phrase. | In that language's own script. Keep it to 3 to 8 words. |
| `meaning` | What it means in English. | Shown to the learner. |
| `level` | How hard it is. | Any word, such as `beginner`. |

**A missing comma is the most common mistake.** Put one after the `}` of every phrase, except the last.

Then practise it with `--phrase ta-04 --mic`.

### Change the voice

Add `--voice` and a name, for example `--voice Avinash` for a man's voice.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Pick one that speaks clearly.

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
| `Error: unknown phrase '...'. Run with --list to see them.` | There is no phrase with that name. | Run `python app.py --list` and use a name from the list. |
| `Error: recording not found ...` | The file name is misspelled, or the file is in another folder. | Check the name. |
| `Error: phrases.json has a typing mistake at or just before line ...` | A comma, quote or bracket is missing or extra near that line. | Compare that line with the sample file. |
| `error: argument --voice: invalid choice: ...` | The voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| A word you said well is marked `MISSED` | There was noise, or you spoke very softly. | Try again somewhere quiet. |
| `Error: microphone input needs the sounddevice package. ...` | One add-on is missing. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| The microphone hears nothing | The terminal isn't allowed to use the microphone. | **Windows:** open **Settings > Privacy & security > Microphone** and allow desktop apps. **Mac:** open **System Settings > Privacy & Security > Microphone**, turn on Terminal, then close and reopen it. |
| A message that mentions ffmpeg and "the README's Troubleshooting" (this section) | Your recording isn't a WAV file, and ffmpeg, the free tool that converts it, isn't installed. | **Windows:** run `winget install ffmpeg`. **Mac:** install [Homebrew](https://brew.sh), then run `brew install ffmpeg`. Then open a new terminal in this folder and run [Step 1b](#step-1-make-a-private-python-space). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
    PH[phrases.json<br/>Hindi, Tamil, Kannada] --> TB[Gnani Timbre v3.0<br/>native reference]
    TB --> L[Learner listens<br/>and says it back]
    L --> P[Gnani Prisma v3.0<br/>no hints]
    P --> D[Word-by-word diff<br/>ok, missed, heard as]
    D --> E[Gnani Evon v3.5<br/>tips per word]
    D --> SH[Gnani Timbre v3.0<br/>slow shadowing clip]
    E --> R[report.html<br/>+ romanised text]
    SH --> R
```

Reading it left to right:

1. **phrases.json** holds the phrases.
2. **Timbre** speaks one.
3. **Learner** says it back.
4. **Prisma** writes down what it heard. It gets no hints, so mistakes aren't hidden.
5. **Word-by-word diff** (a comparison) marks each word.
6. **Evon** writes a tip for each problem word.
7. **Timbre** speaks the slow clip.
8. **report.html** puts it all on one page.

## For developers: how the code works

The program is [app.py](app.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `align()` | Compares the phrase with what was heard and marks each word. |
| `main()` | Speaks, listens, asks for tips, makes the slow clip and writes the report. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. The phrase is spoken by Timbre (`timbre-v3.0`, speed 1.0 or 0.8) and saved as the reference.
2. Your attempt goes to Prisma (`POST /stt/v3`, `model: prisma-v3.0`, `format: verbatim`, the phrase's language) with no keyterms, so the recogniser isn't nudged towards the right answer.
3. `align` lines up the phrase and what was heard with Python's `difflib`, after normalising both. Close spellings count as said.
4. Evon (`evon-v3.5`) writes one tip per problem word, as JSON.
5. Timbre speaks each problem word with the `<slow>` tag at speed 0.8, then the whole phrase, to make the shadowing clip. `gnani.romanise` adds romanised lines to the report.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** Evon only writes the coaching tips (JSON). The word-by-word comparison is plain code, so the score never depends on the model.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **A lesson plan.** Loop through all phrases of a level and keep a running score.
- **Spaced repetition.** Save scores per phrase and pick the weakest next time.
- **Kids' reading.** Pair with cookbook 35's read-along pages.
- **Another voice.** Pass `--voice` (for example Avinash) for a male reference.

### Before you use it for real

- **Fair scoring.** No keyterms are sent, so a mispronounced word is more likely to show up as a miss.
- **Noise.** Practise somewhere quiet; background noise can make a correct word look missed.
- **Learners' audio.** Attempts are saved locally in `out/`; delete them when no longer needed.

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
| `attempt` | `public/sample.wav` | your recorded attempt |
| `--phrase` | `hi-01` | phrase id from data/phrases.json |
| `--list` | off | list the practice phrases and stop |
| `--mic` | off | say the phrase into your microphone |
| `--voice` | `Lakshmi` | native-speaker voice |
| `--slow` | off | play the reference at the slower speed (0.8) |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Timbre, Prisma and Evon |

`python app.py --help` prints the same list.

## Privacy

A learner's attempts are recordings of their voice. They go to Gnani's Prisma service, and a copy stays in `out/coach`: delete it when it's no longer needed. For children, get a parent's consent first. Don't use the score to grade or rank anyone. The sample voices are Timbre 3 voices, not real people.

> **Last tested:** 21 Dec 2026 with `timbre-v3.0`, `prisma-v3.0` and `evon-v3.5` on the sample files, Windows, Python 3.14. It used the recorded sample attempt, in Hindi.

## Next steps

Other Gnani cookbooks that build on this one:

- **Reading fluency assessment for schools**, to measure how fast and how well a class reads
- **Spoken English coach**, for the same idea in English, with grammar
- **Bilingual read-along storybook**, for reading practice with a story

## Common questions

- **Which languages are included?** Three phrases each in Hindi, Tamil and Kannada. Add more for any Timbre language.
- **Can I read it if I don't know the script?** Yes. Every phrase and every transcript is also shown romanised.
- **Is this a phonetic score?** No. It shows which words a speech recogniser understood, which is a useful practice signal.
- **What is the shadowing clip?** Each problem word spoken slowly, then the whole phrase slowly, for you to repeat.
- **Can I slow the reference down?** Yes, with `--slow`.

<details>
<summary><strong>Full script</strong> (the whole of app.py, for reading on the web)</summary>

```python app.py
"""Pronunciation and shadowing coach for Hindi, Tamil and Kannada learners.

  1. Gnani Timbre v3.0 speaks the practice phrase the way a native speaker would.
  2. You say it back (or use the sample attempt in public/sample.wav).
  3. Gnani Prisma v3.0 transcribes what you said, and it is lined up with the phrase word by
     word: each word is marked said, missed, or heard as something else.
  4. Gnani Evon v3.5 gives short coaching tips for the words that need work.
  5. Timbre makes a slow shadowing clip of just those words, so you can repeat after it.

You get a report page (report.html) with the words coloured and all three audio clips.

What this measures: whether a listener (here, a speech recogniser) understood each word.
It is a good practice signal; it is not a phonetic score from a speech therapist.

    python app.py --dry-run                     # preview with phrase hi-01 and public/sample.wav
    python app.py                               # real run
    python app.py --phrase ta-02 --mic          # practise a Tamil phrase out loud
    python app.py --list                        # see all phrases
"""
from __future__ import annotations

import argparse
import difflib
import html
import json
from pathlib import Path

import numpy as np

import gnani

HERE = Path(__file__).resolve().parent
SAMPLE_RATE = 16000


def align(target: str, heard: str) -> list[dict]:
    """Word-by-word comparison. status: ok, missed, wrong (with what was heard), extra."""
    t_words, h_words = target.split(), heard.split()
    t_norm, h_norm = [gnani.normalize(w) for w in t_words], [gnani.normalize(w) for w in h_words]
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, t_norm, h_norm, autojunk=False).get_opcodes():
        if op == "equal":
            out += [{"word": t_words[i], "status": "ok"} for i in range(i1, i2)]
        elif op == "delete":
            out += [{"word": t_words[i], "status": "missed"} for i in range(i1, i2)]
        elif op == "insert":
            out += [{"word": h_words[j], "status": "extra"} for j in range(j1, j2)]
        else:                                                      # replace: pair them up
            for k in range(max(i2 - i1, j2 - j1)):
                tw = t_words[i1 + k] if i1 + k < i2 else None
                hw = h_words[j1 + k] if j1 + k < j2 else None
                if tw and hw:
                    close = difflib.SequenceMatcher(None, gnani.normalize(tw), gnani.normalize(hw)).ratio() >= 0.8
                    out.append({"word": tw, "status": "ok" if close else "wrong", "heard": hw})
                elif tw:
                    out.append({"word": tw, "status": "missed"})
                else:
                    out.append({"word": hw, "status": "extra"})
    return out


def mock_tips(messages: list[dict]) -> str:
    return json.dumps({"summary": "(preview) Good attempt. One word was skipped.",
                       "tips": [{"word": "जाने", "tip": "(preview) Say it as 'jaa-ne', with a long 'aa'. It means 'to go'."}],
                       "encouragement": "(preview) Try once more along with the slow clip."})


REPORT = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Pronunciation report</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{{font:18px/1.6 system-ui,"Noto Sans Devanagari","Noto Sans Tamil","Noto Sans Kannada",sans-serif;max-width:44rem;margin:2rem auto;padding:0 1rem}}
.w{{display:inline-block;margin:.15rem;padding:.15rem .45rem;border-radius:8px;font-size:1.5rem}}
.ok{{background:#e3f7e8}}.missed{{background:#ffe3e3;text-decoration:line-through}}.wrong{{background:#fff1cc}}.extra{{background:#eee;color:#777}}
small{{display:block;font-size:.7rem;color:#555}} audio{{width:100%}} h2{{margin-top:1.6rem}}</style></head><body>
<h1>{text}</h1><p><i>{roman}</i></p><p>{meaning}</p>
<h2>Score: {score}% of words understood</h2>
<p>{words}</p>
<p>Green: said clearly. Red: missed. Yellow: heard as something else. Grey: extra word.</p>
<h2>Listen</h2>
<p>Native speaker (Timbre)</p><audio controls src="{ref}"></audio>
<p>Your attempt</p><audio controls src="{attempt}"></audio>
{shadow}
<h2>Tips</h2><p>{summary}</p><ul>{tips}</ul><p>{encouragement}</p>
<p>You said: “{heard}” <i>{heard_roman}</i></p>
</body></html>"""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Pronunciation and shadowing coach with Gnani Timbre v3.0, Prisma v3.0 and Evon v3.5.")
    p.add_argument("attempt", nargs="?", default=str(HERE / "public" / "sample.wav"), help="your recorded attempt (default public/sample.wav)")
    p.add_argument("--phrase", default="hi-01", help="phrase id from data/phrases.json (default hi-01)")
    p.add_argument("--list", action="store_true", help="list the practice phrases and stop")
    p.add_argument("--mic", action="store_true", help="say the phrase into your microphone")
    p.add_argument("--voice", default="Lakshmi", choices=gnani.ALL_VOICES, help="native-speaker voice (default Lakshmi)")
    p.add_argument("--slow", action="store_true", help="play the reference at the slower speed (0.8)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Timbre, Prisma and Evon")
    return p


def main() -> None:
    args = build_parser().parse_args()
    phrases = gnani.load_json(HERE / "data" / "phrases.json")
    if args.list:
        for pid, p in phrases.items():
            print(f"  {pid}  [{p['language']}]  {p['text']}  {gnani.romanise(p['text'])}  ({p['meaning']})")
        return
    if args.phrase not in phrases:
        raise gnani.GnaniError(f"Error: unknown phrase '{args.phrase}'. Run with --list to see them.")
    phrase = phrases[args.phrase]
    lang = phrase["language"]
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_tips)
    play = gnani.player() if args.mic else None
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "coach" / args.phrase
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Phrase: {phrase['text']}  ({phrase['meaning']})")
    print(f"        {gnani.romanise(phrase['text'])}")
    speed = 0.8 if args.slow else 1.0
    # The voice and the words are part of the name, so changing either makes a new clip.
    ref_path = out_dir / f"reference_{args.voice}_{speed}_{gnani.file_hash(phrase['text'])[:6]}.wav"
    if ref_path.is_file() and not args.dry_run:
        reference, _ = gnani.load_audio(ref_path, 24000)
    else:
        reference = client.tts_pcm(phrase["text"], args.voice, lang, speed, 24000)
        gnani.write_wav(ref_path, reference, 24000)
    if play:
        print("Listen...")
        play(reference, 24000)

    if args.mic:
        print("Now say it. Pause when you're done.")
        attempt = gnani.record_until_silence(SAMPLE_RATE, max_s=12)
        mock = None
    else:
        if not Path(args.attempt).is_file():
            raise gnani.GnaniError(f"Error: recording not found: {args.attempt}")
        attempt, _ = gnani.load_audio(args.attempt, SAMPLE_RATE)
        mock = gnani.ref_text_for(args.attempt)
    gnani.write_wav(out_dir / "attempt.wav", attempt, SAMPLE_RATE)
    # No keyterms here on purpose: they would nudge the recogniser towards the right words and hide mistakes.
    heard = client.stt(gnani.wav_bytes(attempt, SAMPLE_RATE), language=lang, fmt="verbatim", mock_text=mock).get("transcript", "")
    print(f"Heard: {heard or '(nothing)'}")
    if heard:
        print(f"       {gnani.romanise(heard)}")

    words = align(phrase["text"], heard)
    target_count = sum(1 for w in words if w["status"] != "extra")
    score = round(100 * sum(1 for w in words if w["status"] == "ok") / max(1, target_count))
    for w in words:
        mark = {"ok": "ok   ", "missed": "MISSED", "wrong": "HEARD ", "extra": "extra "}[w["status"]]
        print(f"  {mark} {w['word']}  {gnani.romanise(w['word'])}"
              + (f"  (heard: {w['heard']}  {gnani.romanise(w['heard'])})" if w.get("heard") else ""))
    print(f"Score: {score}% of words understood")

    work = [w["word"] for w in words if w["status"] in ("missed", "wrong")]
    tips = {"summary": "Every word came through clearly.", "tips": [], "encouragement": "Try the next phrase."}
    shadow_html = ""
    if work:
        tips = llm.chat_json([
            {"role": "system", "content": (
                "You are a friendly spoken-language coach for adult learners. The learner tried to say a phrase; some words "
                "were missed or heard as other words. In simple English, give one short, practical tip per problem word "
                "(syllables, long vs short vowels, which sound to stress), with a romanised spelling. Return JSON: "
                '{"summary": "...", "tips": [{"word": "...", "tip": "..."}], "encouragement": "..."}')},
            {"role": "user", "content": f"Phrase ({lang}): {phrase['text']}\nMeaning: {phrase['meaning']}\n"
                                        f"Learner said: {heard}\nProblem words: {work}"}], max_tokens=400)
        # Shadowing clip: each problem word slowly, then the whole phrase slowly
        clips = []
        for w in work:
            clips += [client.tts_pcm(f"<slow> {w}", args.voice, lang, 0.8, 24000), gnani.silence(0.8, 24000)]
        clips.append(client.tts_pcm(phrase["text"], args.voice, lang, 0.8, 24000))
        gnani.write_wav(out_dir / "shadow.wav", np.concatenate(clips), 24000)
        shadow_html = '<p>Repeat after this slow clip</p><audio controls src="shadow.wav"></audio>'
        if play:
            print("Repeat after the slow clip...")
            play(np.concatenate(clips), 24000)
    for t in tips.get("tips", []):
        print(f"  tip for {t.get('word')}: {t.get('tip')}")

    word_html = "".join(f'<span class="w {w["status"]}">{html.escape(w["word"])}'
                        f'<small>{html.escape(gnani.romanise(w["word"]))}</small>'
                        + (f'<small>heard: {html.escape(w["heard"])} ({html.escape(gnani.romanise(w["heard"]))})</small>' if w.get("heard") else "") + "</span>" for w in words)
    page = REPORT.format(text=html.escape(phrase["text"]), roman=html.escape(gnani.romanise(phrase["text"])),
                         heard_roman=html.escape(gnani.romanise(heard)), meaning=html.escape(phrase["meaning"]), score=score, words=word_html,
                         ref=ref_path.name, attempt="attempt.wav", shadow=shadow_html,
                         summary=html.escape(tips.get("summary", "")), encouragement=html.escape(tips.get("encouragement", "")),
                         tips="".join(f"<li><b>{html.escape(str(t.get('word', '')))}</b>: {html.escape(str(t.get('tip', '')))}</li>"
                                      for t in tips.get("tips", [])), heard=html.escape(heard))
    (out_dir / "report.html").write_text(page, encoding="utf-8")
    (out_dir / "result.json").write_text(json.dumps({"phrase": phrase, "heard": heard, "score": score, "words": words, **tips},
                                                    ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Report: {out_dir / 'report.html'}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
