# Meeting minutes for code-mixed teams

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a recording of a team meeting in Hindi and English into a transcript that says who said what, plus short minutes and a list of action items.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the sample meeting this cookbook works on: a 60-second daily standup with three people who switch between Hindi and English. The same meeting is in [standup.wav](standup.wav), and its written script is in [standup_script.txt](standup_script.txt).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹0.37 to run the sample meeting (60.2 seconds of audio and about 700 Evon tokens) |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi mixed with English, the way many Indian teams talk. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the sample. For your own meeting: a recording (an audio file under 10 MB, up to 4 people) and **everyone's consent** to record and transcribe it. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Tips for code-mixed meetings](#tips-for-code-mixed-meetings)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

**You give it two files:**

| File | What's in it | Example |
|---|---|---|
| **A meeting recording** | Any common audio file under 10 MB, with up to 4 people talking. | The sample is [standup.wav](standup.wav) |
| **A team list** | The names of the people in the meeting and what each one does. | `Rohit`, "Backend engineer, payments API", in [team.json](team.json) |

**It then:**

1. Sends the recording to Gnani's speech-to-text service (called **Prisma**), which writes down what was said. It uses **Prisma Batch**, the version of Prisma made for long recordings: you hand over a whole file, and it hands back the full text when it's done.
2. Prisma also does **diarization**: it works out where one voice stops and another starts, and labels them Speaker 1, Speaker 2 and so on. English words that people drop into Hindi sentences stay in English letters, like `PR raise हो गया है`.
3. The program works out **which speaker is which person**, from the way people call each other by name ("Rohit, तुमसे शुरू करते हैं").
4. It sends the named transcript to **Evon**, Gnani's AI writing model, which writes a short summary, the decisions, and the action items (who will do what, by when).

**You get four files:**

| You get | What it is |
|---|---|
| **The transcript** (`transcript.md`) | The whole meeting, with a time and a name on every turn. |
| **The minutes** (`minutes.md`) | The summary, the decisions, and a table of action items. |
| **The action items** (`action_items.csv`) | A spreadsheet: owner, task, due date, and when in the recording it was agreed. |
| **A data file** (`transcript.json`) | Every turn with its time and speaker, for loading into other apps. |

## Which languages does this work with?

**Why Hindi mixed with English?** In many Indian offices, people speak Hindi and drop English work words into the same sentence: "PR raise हो गया है", "staging access चाहिए". Most speech-to-text tools struggle with that. Prisma is built for it, so the sample is a made-up standup of a payments app team talking exactly this way.

**How the transcript is written:** Hindi words come out in Hindi script (देवनागरी) and English words in English letters, as people said them. That keeps tech words and ticket names easy to search. It isn't perfect: see [Tips for code-mixed meetings](#tips-for-code-mixed-meetings).

**What you can set, and what to expect:**

| Your meeting is in | Set `language_code` in [team.json](team.json) to | What to expect |
|---|---|---|
| **Hindi mixed with English** | `hi-IN,en-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **Another Indian language mixed with English**, for example Tamil | `ta-IN,en-IN` (main language first) | **Not tested** with this cookbook. Try a short recording first. |
| **Only Hindi, or only English** | `hi-IN` or `en-IN` | **Not tested** with this cookbook. |

You can give up to 4 language codes, separated by commas with no spaces, **main language first**.

**The minutes** are written in English by default. You can ask for another language with `--minutes-language` ([how](#get-the-minutes-in-hindi)). Only English minutes appear in the tested runs shown here; other languages are **not tested**. The transcript always stays as it was said.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [meeting_to_minutes.py](meeting_to_minutes.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [team.json](team.json) | **The team list:** the meeting name, the languages, and each person's name, role and other spellings of their name. | Yes, for your own meeting ([how](#describe-your-team)) |
| [standup.wav](standup.wav) | **The sample meeting recording.** A made-up standup voiced by Gnani's text-to-speech, so no real person's voice is in it. | No |
| [make_sample_meeting.py](make_sample_meeting.py) | **A helper** that voices the written script into a new meeting recording. You only need it to change the sample. | No |
| [standup_script.txt](standup_script.txt) | **The written script** of the sample meeting, one line per turn. | Only to change the sample meeting ([how](#change-the-sample-meeting)) |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | The sample meeting as an MP3, so you can listen to it in any player. | No |
| `out/` | Appears after your first run. Your transcript, minutes and action items are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

For the minutes, **your key also needs access to Evon** (Gnani's AI writing model). Without it you can still get the named transcript ([how](#get-the-transcript-only-no-evon)).

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`19-team-meeting-minutes`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**Windows:**

```powershell
.venv\Scripts\activate
```

**Mac:**

```bash
source .venv/bin/activate
```

**You should see** `(.venv)` at the start of the line. That means it worked.

> **Important:** every time you open a **new** terminal to use this cookbook, run **1b** again. You don't need to repeat 1a.
>
> **Windows:** if you see "running scripts is disabled on this system", see [If something goes wrong](#if-something-goes-wrong).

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

This reads [requirements.txt](requirements.txt) and downloads what's listed: `requests` and `python-dotenv` (to talk to Gnani and read your key) and `openai` (to talk to Evon). It takes under a minute.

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

No quotes and no spaces. **Leave the other lines (the ones starting `LLM_`) as they are:** they tell the program to use Evon, and Evon works with the same key. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

**Where to type this:** the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** `--no-llm` skips Evon (the free test can't pretend to be Evon), and `--poll 0` stops it waiting between checks, so the test finishes in a second.

**Windows:**

```powershell
python dry_run.py meeting_to_minutes.py --no-llm --poll 0 --out out/test_minutes
```

**Mac:**

```bash
python3 dry_run.py meeting_to_minutes.py --no-llm --poll 0 --out out/test_minutes
```

**You should see:**

```text
  Prisma job dry-run-job started
  Prisma job completed in 0s
  Speaker 1 = Ananya (the only team member left)
  Speaker 2 = Rohit (spoke right after being addressed by name (1x))
  Speaker 3 = Farhan (spoke right after being addressed by name (1x))
  00:00  Ananya     Good morning. Rohit, payment API का status बताओ।
  00:04  Rohit      PR raise हो गया है। Farhan, आज review कर दोगे?
  00:09  Farhan     हाँ, lunch के बाद review कर लूँगा।
Saved transcript.md, transcript.json to out\test_minutes. Prisma audio: 12.8 s. Evon: 0 call(s), 0 tokens. Billable characters: 0
[dry run] 4 request(s), 0 billable characters
```

The three short lines are a **fixed pretend transcript**, not your recording, because nothing was really sent. There is no `minutes.md` either, because Evon was skipped. That's expected.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python meeting_to_minutes.py
```

**Mac:**

```bash
python3 meeting_to_minutes.py
```

This sends [standup.wav](standup.wav) to Prisma, waits for the transcript, then asks Evon for the minutes. It takes about 35 seconds and costs about ₹0.37. **You should see:**

```text
  Prisma job 01a20760-dc95-795a-b592-6958176379af started
  Prisma job completed in 10s
  Speaker 1 = Ananya (spoke right after being addressed by name (1x))
  Speaker 2 = Rohit (spoke right after being addressed by name (2x))
  Speaker 3 = Farhan (spoke right after being addressed by name (1x))
  00:00  Ananya     Good morning सबको। चलो जल्दी से standup करते हैं। Rohit, तुमसे शुरू कर
  00:08  Rohit      कल UPI RETRY वाला bug fix कर दिया, PR raise हो गया है, बस review बाकी 
  ...
  00:55  Ananya     मैं आज ही एक्सेस दिलवा देती हूँ, थैंक्स एव्रीवन, कल मिलते हैं।
  3 decision(s), 2 action item(s)
Saved transcript.md, transcript.json, minutes.md, action_items.csv to out/standup. Prisma audio: 60.2 s. Evon: 1 call(s), 695 tokens. Billable characters: 0
```

**How to read it:**

| Line | Meaning |
|---|---|
| `Speaker 2 = Rohit (...)` | Which voice was given which name, and why. |
| `00:08  Rohit  ...` | The start of each turn: when it was said, who said it, and the first words. |
| `3 decision(s), 2 action item(s)` | What Evon found for the minutes. |
| `Prisma audio: 60.2 s` | How much audio you paid Prisma for. |

If Prisma is busy you may also see a `Retrying` line. The program waits and tries again by itself.

### Step 6: Read your results

Open the `out` folder inside this folder, then the `standup` folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **transcript.md** | The whole meeting, one turn per paragraph, each with a time and a name. | Any text editor (Notepad, TextEdit, VS Code) |
| **minutes.md** | The summary, the decisions, and a table of action items. | Any text editor |
| **action_items.csv** | The action items as a spreadsheet: owner, task, due date, and the time in the recording where it was agreed. | Excel, Numbers or Google Sheets |
| **transcript.json** | Every turn with its time, speaker, and the reason each name was given. For loading into a wiki, a search tool or a meeting app. | Any text editor |
| **prisma_transcript.json** | Prisma's raw answer. **Keep it:** it lets you redo the minutes without paying for Prisma again ([how](#redo-the-minutes-without-sending-the-audio-again)). | No need to open it |

The action items in `minutes.md` from the tested run:

```text
| Owner  | Task                   | Due               | Said at |
|--------|------------------------|-------------------|---------|
| Rohit  | write release notes    | Wednesday evening | 00:49   |
| Ananya | give QA staging access | today             | 00:55   |
```

This run missed Farhan's "iOS का fix मैं Thursday तक कर दूँगा". Two re-runs on the same transcript included it as a third item (`Farhan | fix iOS crash | Thursday | 00:33`). That's why **someone should read the minutes before they go out** (see [Tips](#tips-for-code-mixed-meetings)).

> If the Hindi text in `action_items.csv` looks like strange symbols in Excel, open the file in Notepad or Google Sheets instead. The file itself is fine.

### Step 7: Rebuild the sample recording (optional)

You only need this if you change the sample script in [standup_script.txt](standup_script.txt). It reads each line aloud with Gnani's text-to-speech service (called **Timbre 3**), in the voice listed for that person in [team.json](team.json), and joins the lines into one recording with half a second of silence between turns.

**Where to type this:** the same terminal, with `(.venv)` at the start of the line (if you closed it, reopen it and run [Step 1b](#step-1-make-a-private-python-space)).

**7a. Test it for free first:**

**Windows:**

```powershell
python dry_run.py make_sample_meeting.py --out out/test_standup.wav
```

**Mac:**

```bash
python3 dry_run.py make_sample_meeting.py --out out/test_standup.wav
```

**You should see** one line per turn, then the billable count:

```text
  ANANYA  Kalpana    8.6 s  Good morning सबको। चलो जल्दी से standup करते हैं। 
  ROHIT   Shubham    8.8 s  <sigh> कल UPI retry वाला bug fix कर दिया, PR raise
  ...
  ANANYA  Kalpana    5.0 s  मैं आज ही access दिलवा देती हूँ। Thanks everyone, 
Saved 65.2 s meeting to out\test_standup.wav. Billable characters: 765
[dry run] 8 request(s), 765 billable characters
```

`out/test_standup.wav` is just a beep, and the lengths are guesses, because nothing was really sent.

**7b. Make the new recording for real,** saving it under a new name. This costs 765 characters (about ₹1.38) for the sample script:

**Windows:**

```powershell
python make_sample_meeting.py --out out/my_standup.wav
```

**Mac:**

```bash
python3 make_sample_meeting.py --out out/my_standup.wav
```

**7c. Make minutes from your new recording:**

**Windows:**

```powershell
python meeting_to_minutes.py --audio out/my_standup.wav --out out/my_standup
```

**Mac:**

```bash
python3 meeting_to_minutes.py --audio out/my_standup.wav --out out/my_standup
```

> **The program keeps `standup.wav` safe.** If you leave out `--out` in 7b, it stops before sending anything and says `standup.wav is the sample that comes with this cookbook, so it was not replaced`. To really replace the sample, add `--force`.

## Make it your own

### Use your own meeting

**Get everyone's consent before you record or transcribe a meeting.** Then put your recording in this folder, say `my_meeting.mp3`.

**What the recording must be:**

| Rule | Details |
|---|---|
| **File type** | `.aac`, `.amr`, `.flac`, `.m4a`, `.mp3`, `.mp4`, `.ogg`, `.opus`, `.wav` or `.webm` |
| **Size** | Under 10 MB: about 20 minutes of an ordinary MP3 (64 kbps). For a longer meeting, make a smaller copy with the free tool [ffmpeg](https://ffmpeg.org/download.html), which gets an hour down to about 7 MB: `ffmpeg -i my_meeting.m4a -vn -ac 1 -ar 16000 -b:a 16k my_meeting.mp3` |
| **People** | Up to 4. List them all in [team.json](team.json) ([how](#describe-your-team)). |
| **Sound** | Clear speech works best: a mic per person, or a call recording. |

**Run your own file:**

**Windows:**

```powershell
python meeting_to_minutes.py --audio my_meeting.mp3 --out out/my_meeting
```

**Mac:**

```bash
python3 meeting_to_minutes.py --audio my_meeting.mp3 --out out/my_meeting
```

The results land in `out/my_meeting`.

To check your file and team list for free first, put `dry_run.py` before `meeting_to_minutes.py`, the same way as in [Step 4](#step-4-test-it-for-free). It checks the file type, size and team list, but shows the same pretend three-line transcript, not your meeting:

**Windows:**

```powershell
python dry_run.py meeting_to_minutes.py --audio my_meeting.mp3 --no-llm --poll 0 --out out/test_my_meeting
```

**Mac:**

```bash
python3 dry_run.py meeting_to_minutes.py --audio my_meeting.mp3 --no-llm --poll 0 --out out/test_my_meeting
```

### Describe your team

Open [team.json](team.json) in any text editor:

```json
{
  "meeting": "Daily standup, payments app team",
  "language_code": "hi-IN,en-IN",
  "members": [
    {"name": "Ananya", "role": "Product manager, runs the standup", "voice": "Kalpana", "aliases": ["अनन्या"]},
    {"name": "Rohit", "role": "Backend engineer, payments API", "voice": "Shubham", "aliases": ["रोहित"]},
    {"name": "Farhan", "role": "Mobile engineer, Android and iOS apps", "voice": "Devansh", "aliases": ["फ़रहान", "फरहान"]}
  ]
}
```

| Setting | What it means | Rules |
|---|---|---|
| `meeting` | The title at the top of the transcript and the minutes. | Any text. |
| `language_code` | The languages spoken, main language first. | `hi-IN,en-IN` means Hindi with English. Up to 4 codes, separated by commas. See [the language table](#which-languages-does-this-work-with). |
| `members` | The list of people. | **1 to 4 people.** One `{...}` block each, with a comma between blocks. |
| `name` | How the person is named in the transcript and minutes. Every action item owner must be one of these names. | A plain name on one line. |
| `role` | What they do. It helps Evon write better minutes. | Any short text. |
| `aliases` | Other spellings of the name. Prisma sometimes writes a name in Hindi letters (`अनन्या`) and sometimes in English letters (`Ananya`), so list both. | A list in square brackets: `["अनन्या"]`. Can be empty: `[]`. |
| `voice` | Only used by [make_sample_meeting.py](make_sample_meeting.py) to voice the sample. | One of the [13 voices](#the-13-voices). For your own meeting you can leave it as it is. |

> **Keep the shape exactly.** Every name and text goes in "double quotes", with a comma between items but not after the last one. A missing comma or quote stops the program with an `Expecting ...` message before anything is sent ([fix](#if-something-goes-wrong)). **In TextEdit (Mac), first choose Format > Make Plain Text.**

**A blank template for a team of two** (copy it over the whole file, then fill it in):

```json
{
  "meeting": "Weekly design review",
  "language_code": "hi-IN,en-IN",
  "members": [
    {"name": "Meera", "role": "Designer", "voice": "Shivani", "aliases": ["मीरा"]},
    {"name": "Kabir", "role": "Engineering lead", "voice": "Shubham", "aliases": ["कबीर"]}
  ]
}
```

#### The 13 voices

Only needed for `voice`, to rebuild the sample. Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai).

### Change the sample meeting

Open [standup_script.txt](standup_script.txt) in any text editor. Then rebuild the recording with [Step 7](#step-7-rebuild-the-sample-recording-optional).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.**

#### The rules for every line

| Kind of line | How to write it | Example |
|---|---|---|
| **A turn** | The speaker's name in CAPITALS (letters only), a colon, then the words. One turn per line. | `ROHIT: PR raise हो गया है।` |
| **Note to yourself** | Start the line with `#`. Skipped. | `# Rohit sounds tired here` |
| **Blank line** | Leave it empty. Skipped. | |

- **The name must match a `name` in [team.json](team.json)**, in capitals (`Rohit` becomes `ROHIT`).
- **Write Hindi words in Hindi script and English words in English letters,** the way the sample does, so each word is read the way people say it.
- **The first code in `language_code`** in [team.json](team.json) (here `hi-IN`) is the language the voices speak.
- You can add [audio tags](#audio-tags-for-the-sample-script) like `<sigh>`.

#### Example: the start of the sample script

The left side is from [standup_script.txt](standup_script.txt) (lines shortened with `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
# Original demo standup written for this cookbook. ...   -> a note, skipped
ANANYA: Good morning सबको। ... Rohit, तुमसे शुरू ...        -> Ananya (voice Kalpana); she names Rohit
ROHIT: <sigh> कल UPI retry वाला bug fix ...               -> 0.5 s gap, then Rohit sighs and speaks (voice Shubham)
FARHAN: हाँ, lunch के बाद देख लूँगा। ...                    -> 0.5 s gap, then Farhan (voice Devansh)
```

Calling each other by name, as Ananya does with "Rohit, ...", is what lets the program put names on the speakers later.

#### Audio tags for the sample script

Put a tag in angle brackets where the voice should change: `ROHIT: <sigh> कल UPI retry वाला bug fix कर दिया`. **Only these 12 work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

Tags count as characters you pay for. If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**.

### Get the minutes in Hindi

**Windows:**

```powershell
python meeting_to_minutes.py --minutes-language Hindi
```

**Mac:**

```bash
python3 meeting_to_minutes.py --minutes-language Hindi
```

The transcript stays as it was said. Only the minutes change language. (Not tested in the runs shown in this guide.)

### Redo the minutes without sending the audio again

If you changed `transcript.md`, `minutes.md` or `action_items.csv` by hand after the last run, your version isn't overwritten: it is kept beside the new one with the date and time in its name, such as `minutes_20260905-101500.md`. (`.written.json` in the same folder is how the program can tell. Leave it there.)

Every run saves Prisma's answer as `prisma_transcript.json`. To redo the names and minutes (for example after fixing `team.json`, or to try again when Evon missed an action item), reuse it:

**Windows:**

```powershell
python meeting_to_minutes.py --prisma-json out/standup/prisma_transcript.json
```

**Mac:**

```bash
python3 meeting_to_minutes.py --prisma-json out/standup/prisma_transcript.json
```

This costs only Evon tokens, not Prisma audio.

### Get the transcript only (no Evon)

**Windows:**

```powershell
python meeting_to_minutes.py --no-llm
```

**Mac:**

```bash
python3 meeting_to_minutes.py --no-llm
```

You get `transcript.md` and `transcript.json`, but no minutes or action items. Speakers that can't be named from the "who calls whom" rule stay as `Speaker 1`, `Speaker 2` and so on.

### Choose how English words are written

| Option | What it does |
|---|---|
| `--format codemix` (the default) | Keeps English words in English letters, as people said them: `PR raise हो गया है`, `staging access चाहिए`. Easy to search for ticket names and tech words. **Tested.** |
| `--format transcribe` | Another way Prisma can write the text. **Not tested** with this cookbook. |
| `--format verbatim` | Another way Prisma can write the text. **Not tested** with this cookbook. |

Add the option to the run command, for example `python meeting_to_minutes.py --format transcribe` (Mac: `python3 ...`).

### Use another AI model instead of Evon

The program talks to Evon the same way you'd talk to OpenAI, so any AI service with an "OpenAI-compatible" connection works too. No code changes: just change these lines in your `.env` file.

```text
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=sk-yourkeyforthatprovider
LLM_REASONING_EFFORT=
```

| Setting | What to put |
|---|---|
| `LLM_BASE_URL` | The provider's OpenAI-compatible address. Evon's is `https://api.vachana.ai/v1`. |
| `LLM_MODEL` | A model name that provider offers. Evon's is `evon-v3.5`. |
| `LLM_API_KEY` | Your key for that provider. Leave it empty for Evon (your Gnani key is used). |
| `LLM_REASONING_EFFORT` | Leave it empty if the model rejects this setting. |

- **Your Gnani key only goes to Gnani.** If `LLM_BASE_URL` isn't a Gnani address and `LLM_API_KEY` is empty, the program stops and asks for `LLM_API_KEY`. A model on your own computer (a `localhost` address, such as Ollama) needs no key.
- **The model must support JSON mode,** because the minutes are asked for as JSON.
- **The instructions were tuned on Evon.** Other models were not tested with this cookbook, so check the first minutes carefully.

## Tips for code-mixed meetings

- **Give 2 language hints, the main language first** (`hi-IN,en-IN`). For a Tamil-English team, use `ta-IN,en-IN` (not tested).
- **`codemix` kept most English in English letters, but not all:** in the tested run `crash release blocker` came out as `क्रैश रिलीज ब्लॉकर` and `Thanks everyone` as `थैंक्स एव्रीवन`. Search the transcript in both scripts. (`aliases` don't help here: they are only for people's names.)
- **Prisma split all 8 turns of the sample correctly,** with no turns merged across speakers. Real meetings with people talking over each other, a speakerphone, or one shared laptop mic will be harder. Use a mic per person, or a call recording, when you can.
- **Evon's action items can vary between runs** on the same transcript, especially for tasks that are only implied, like "Farhan reviews the PR after lunch". The speaker names never change, because they come from a fixed rule ([how](#put-names-on-the-speakers)), not from Evon. **Have the meeting owner check `minutes.md` before it goes out.**
- **If Evon names an owner who is not in [team.json](team.json),** the program adds `(check)` after the name, so you can spot it. It does the same when the owner is the person who said "तुम", "आप" or "you" where the task was agreed: Prisma can miss the name in "Rohit, release notes तुम लिखोगे", and the task may then be Rohit's.
- **Prisma and Evon each allow about 1 request per second.** The program spaces its Prisma calls and retries a `429` (busy) answer on its own.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Prisma returned 401` or `403` ... `Check GNANI_API_KEY.` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into your `.env`, or run with `--no-llm` for the transcript only. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key after `LLM_API_KEY=`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. See [Use another AI model instead of Evon](#use-another-ai-model-instead-of-evon). |
| `Error: Evon returned 403. Your key needs LLM access.` | Your Gnani key isn't set up for Evon. | Ask Gnani to turn on Evon for your account, or run with `--no-llm`. |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Error: Evon is busy (...) on all 4 tries. Try again in a minute.` | Evon was too busy, even after retries. | Wait a minute and run again. Add `--prisma-json out/standup/prisma_transcript.json` so you don't pay for Prisma twice. |
| `Error: Evon did not reply with JSON` | Evon's answer came back in the wrong shape. Prisma's answer is already saved. | Run again with `--prisma-json out/standup/prisma_transcript.json`. |
| `Error: Prisma takes 1 to 4 speaker_names. List at most 4 people in the team file.` | [team.json](team.json) has no people, or more than 4. | List 1 to 4 people under `members`. |
| `Error: Speaker names must be one line each, without '<\|' or '\|>'.` | A `name` in [team.json](team.json) has a line break or those symbols. | Use a plain name. |
| `Error: Missing field 'members' in an input file.` (or `'name'`) | A setting is missing or misspelled in [team.json](team.json). | Compare it with the example in [Describe your team](#describe-your-team). |
| `Error: Expecting ',' delimiter: line 5 column 5 ...` (or another `Expecting ...`) | [team.json](team.json) has a missing comma, quote or bracket at about that line, or an extra comma after the last item. | Open the file and compare it with the example in [Describe your team](#describe-your-team). |
| `Error: my_meeting.xyz: Prisma Batch takes .aac, .amr, ...` | The recording is a file type Prisma doesn't take. | Save or convert it to one of the [listed types](#use-your-own-meeting), such as `.mp3`. |
| `Error: my_meeting.wav is over 10 MB. Compress it to mp3 or ogg first.` | The recording is too big to upload. | Convert it to MP3 or OGG (WAV files are large). |
| `Error: File not found: ...` | The recording or team file isn't where the command says. | Check the file name, and that the file is in this folder. |
| `Retrying (1 of 3): Prisma returned 429. Waiting 10s.` | Prisma is busy for a moment. | Nothing. The program tries again by itself. |
| `Error: Prisma job ... is still ... after 900s. Check it later.` | Prisma took longer than 15 minutes. | Run again later, or add `--timeout 1800` to wait longer. |
| `Error: Prisma could not transcribe ...` | Prisma failed on this file, for example because it couldn't separate the voices. | Check the recording plays and has clear speech, then try again. |
| `Error: Prisma found no speech in the recording.` | The recording is silent or has no clear speech. | Check you picked the right file and that it plays. |
| `Error: Could not reach Prisma` | No internet connection, or it dropped. | Check your connection and run again. |
| `Speaker 2 = not named (no evidence)` | Nobody called that person by name, and Evon couldn't tell either. | Edit the names in `transcript.md` by hand, or add more `aliases` in [team.json](team.json) and [redo the minutes](#redo-the-minutes-without-sending-the-audio-again). |
| `Error: standup_script.txt line 3: expected 'NAME: text', ...` (Step 7) | A line in the script doesn't start with a name and a colon. Common causes: a lowercase name (`Rohit:`), a space or number in the name, or a space before the colon. | See [the rules for every line](#the-rules-for-every-line). Put `#` in front if it's a note. |
| `Error: standup_script.txt line 3: PRIYA is not in the team file.` (Step 7) | A speaker in the script isn't in [team.json](team.json). | Add them to `members`, or fix the spelling. |
| `Error: Unknown audio tag(s) ['wisper'] ...` (Step 7) | A tag in the script is misspelled or not supported. | Use one of the [13 tags](#audio-tags-for-the-sample-script). |
| `'Kalpna' is not a voice this cookbook uses` (Step 7) | A `voice` in [team.json](team.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: standup.wav is the sample that comes with this cookbook, so it was not replaced.` (Step 7) | You ran `make_sample_meeting.py` without `--out`. The program stopped before sending anything, so nothing was charged. | Add `--out out/my_standup.wav`, as in [Step 7](#step-7-rebuild-the-sample-recording-optional). Add `--force` only if you really want to replace the sample. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[standup.wav<br/>+ team.json] --> B[Prisma Batch<br/>writes it down]
  B --> C[Turns labelled<br/>Speaker 1, 2, 3]
  C --> D[Names from who<br/>calls whom]
  D --> E[Evon writes<br/>the minutes]
  E --> F[transcript.md<br/>minutes.md<br/>action_items.csv]
```

Reading it left to right:

1. **The recording and the team list** are the two files you give it. Before sending anything, the program checks the team has 1 to 4 people and the recording is a supported type under 10 MB.
2. **Prisma Batch writes it down.** The recording is uploaded as one job. The program checks every 10 seconds until it's done, then downloads the text.
3. **Turns labelled Speaker 1, 2, 3.** Prisma marks which voice said each part, but doesn't know names. Back-to-back parts from the same voice are joined into one turn.
4. **Names from who calls whom.** In a standup people hand over by name: "Rohit, तुमसे शुरू करते हैं". So the next voice is probably Rohit, and the person who said "Rohit" is probably not Rohit. This rule runs on your computer, is free, and gives the same answer every time. If someone is still unnamed, Evon is asked to guess, but only from the names still free.
5. **Evon writes the minutes.** It reads the named transcript and returns a summary, decisions, and action items with an owner and a time.
6. **The finished files** land in the `out` folder.

## For developers: how the code works

Everything is in [meeting_to_minutes.py](meeting_to_minutes.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | The shared Timbre 3 client. This script doesn't speak, but it keeps the block for `run()` and the same `GNANI_API_KEY` checks as every cookbook. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` and `requests.get` for fakes: a Prisma Batch job that finishes at once with a fixed three-speaker transcript (for `meeting_to_minutes.py`), and a Timbre beep as long as each line (for `make_sample_meeting.py`). Runs the script unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. It doesn't fake Evon, so pass `--no-llm`. |
| `prisma()` | One Prisma Batch call, spaced about 1 second apart and retried on `429` and `5xx`. |
| `transcribe_meeting()` | Creates the Batch job with the file and config, starts it, polls until done, and downloads the transcript. |
| `to_turns()` | Joins back-to-back segments from the same speaker into turns and drops no-speech segments. |
| `mentions()`, `name_by_mentions()` | Finds team names said in each turn and scores which speaker number is which person. |
| `WHO_PROMPT`, `name_with_evon()` | Asks Evon about speakers the rule couldn't place, and accepts only unused team names. |
| `MINUTES_PROMPT`, `ask_evon()` | Asks Evon for the minutes in JSON mode, retries when it's busy, and merges the JSON it returns. |
| `llm_api_key()`, `thinking_off()` | Picks the LLM key (your Gnani key only goes to Gnani) and turns Evon's thinking off. |
| `write_minutes()` | Writes `minutes.md`. |
| `main()` | Checks inputs, runs Prisma, names speakers, asks Evon, and writes every file. |

[make_sample_meeting.py](make_sample_meeting.py) is a small helper: `read_script()` reads `NAME: text` lines and checks tags, then `main()` voices each line with Timbre 3 at 24 kHz and joins them with 0.5 s of silence.

### Describe the team

List the people in the meeting, 1 to 4 of them, which is what Prisma's `speaker_names` takes. `role` helps Evon write the minutes. `aliases` are other spellings of the name, because Prisma sometimes writes a name in Devanagari (`अनन्या`) and sometimes in Latin letters. `voice` is only used to make the sample recording.

The sample recording, `standup.wav`, is a made-up standup voiced by Timbre 3 from [standup_script.txt](standup_script.txt) with `make_sample_meeting.py`, so no real person's voice is in the repo. Rebuilding it costs 765 billable characters.

### Send the recording to Prisma Batch

The REST endpoint takes clips up to 30 seconds. Meetings are longer, so the script uses the Batch API (up to 4 hours per file): create a job with the file and a config, start it, poll every 10 seconds, then download the transcript from a link that works for 1 hour.

```python
config = {
    "model": STT_MODEL,
    "language_code": team.get("language_code", "hi-IN,en-IN"),  # up to 4 hints
    "format": args.format,
    "with_diarization": True,  # fail the file if diarization fails, instead of one long speaker
    "num_speakers": max(len(members), 2),  # an upper bound, not a target
    "speaker_names": speaker_names,  # helps Prisma spell the names people say out loud
}
```

- `format: codemix` keeps English words in Latin script: `PR raise हो गया है`, `staging access चाहिए`. This makes the transcript easy to search for ticket names and tech terms.
- `speaker_names` is context for the recogniser: it helps Prisma spell the names people say. You can send it alone or with nothing; Prisma rejects it combined with `keyterms` or `topic`.
- Prisma returns segments with a `speaker_id` but not a name. The next section adds the names.

Each segment from the live run looks like this:

```json
{"segment_id": 1, "start_time": 8.56, "end_time": 18.73, "speaker_id": 2,
 "text": "कल UPI RETRY वाला bug fix कर दिया, PR raise हो गया है, बस review बाकी है, Farhan. आज review कर सकते हो?"}
```

### Put names on the speakers

In a standup, people hand over by name: "Rohit, तुमसे शुरू करते हैं". So the next voice is probably Rohit, and the person who said "Rohit" is probably not Rohit. The script scores each speaker number this way (+1 for speaking right after being named, -2 for saying the name), gives each name to the speaker with the strongest evidence, and writes down why:

```text
  Speaker 1 = Ananya (spoke right after being addressed by name (1x))
  Speaker 2 = Rohit (spoke right after being addressed by name (2x))
  Speaker 3 = Farhan (spoke right after being addressed by name (1x))
```

This rule needs no model call, so it gives the same answer every time. Only speakers it can't place go to Evon, and Evon may only pick names that are still free. We tried asking Evon first: it labelled the person who said "Rohit, ..." as Rohit, which is the mistake this rule is built to avoid. If nobody addresses anyone by name, the speakers stay `Speaker 1`, `Speaker 2` and so on until you rename them.

### Draft the minutes with Evon

Evon gets the named transcript and returns JSON with a summary, decisions and action items. Each action item has an owner, which must be a team name, and the time it was agreed, so you can jump to that point in the recording. The script asks for JSON mode (`response_format={"type": "json_object"}`). Without it, Evon sometimes closed the JSON object halfway through and the decisions were lost.

```python
"A decision is a choice the team made. Every task someone takes on, including 'I will fix X by Thursday', "
"is an action item for the person who said it; don't repeat action items under decisions. "
```

Pass `--minutes-language Hindi` to get the minutes in Hindi. Pass `--prisma-json out/standup/prisma_transcript.json` to redo the names and minutes without sending the audio again.

### Command-line options

`meeting_to_minutes.py`:

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `standup.wav` | The meeting recording |
| `--team` | `team.json` | The team list |
| `--out` | `out/standup` | The folder for the results |
| `--format` | `codemix` | How Prisma writes the text: `codemix`, `transcribe` or `verbatim` |
| `--minutes-language` | `English` | The language Evon writes the minutes in |
| `--prisma-json` | none | Reuse a saved `prisma_transcript.json` and skip Prisma |
| `--no-llm` | off | Skip Evon: no minutes, no name guesses |
| `--poll` | `10` | Seconds between status checks |
| `--timeout` | `900` | Give up waiting after this many seconds |

`make_sample_meeting.py`:

| Option | Default | Meaning |
|---|---|---|
| `--script` | `standup_script.txt` | The written script of the meeting |
| `--team` | `team.json` | The team list, for each person's voice and the language |
| `--out` | `standup.wav` | Where to save the recording. The program won't replace the sample unless you add `--force`. |
| `--force` | off | Replace the sample that comes with this cookbook |

Defaults are found next to the script, so it runs from any folder.

## Privacy

Meeting audio and transcripts can hold personal and confidential information. Tell people they are being recorded and transcribed, keep `out/` out of version control (for example, list it in a `.gitignore` file), and delete recordings you no longer need.

## Cost

You pay once per meeting: Prisma by the length of the audio, and Evon by tokens (the pieces of text it reads and writes). The program makes no Timbre requests.

- **The sample meeting:** 60.2 seconds of Prisma audio and about 700 Evon tokens, about ₹0.37 in all (₹0.33 Prisma, under ₹0.04 Evon).
- **An hour of audio:** about ₹20 of Prisma. Evon tokens grow with the length of the transcript.
- **Redoing the minutes with `--prisma-json`:** only Evon tokens.
- **Rebuilding the sample recording with `make_sample_meeting.py`:** 765 Timbre characters, about ₹1.38, once.

[Step 4](#step-4-test-it-for-free) is free.

| Service | What it does here | Price |
|---|---|---|
| Prisma Batch (`prisma-v3.0`) | Writes down the meeting | ₹20 per hour of audio (about ₹0.33 a minute) |
| Evon (`evon-v3.5`) | Names leftover speakers and writes the minutes | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |
| Timbre 3 (`timbre-v3.0`) | Only for rebuilding the sample recording | ₹18 per 10,000 characters (₹1.80 per 1,000) |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` (for the sample recording), Python 3.14.

## Next steps

Other Gnani cookbooks that build on this one:

- **Game localisation pipeline**, for more Evon prompting patterns, like checking and retrying its output
- **Transcripts for hour-long hybrid meetings**, for meetings up to about 1 h 45 min, with chapters, speaker-labelled captions and talk time
- **Build your own audio microdramas**, the reverse trip: a multi-speaker script turned into audio

<details>
<summary><strong>Full script</strong> (the whole of meeting_to_minutes.py, for reading on the web)</summary>

```python meeting_to_minutes.py
"""Turn a code-mixed team meeting recording into a named transcript, minutes and action items.

Usage:
    python3 meeting_to_minutes.py --audio standup.wav --team team.json --out out/standup
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import time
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

# --- timbre-client:start ---
MODEL = "timbre-v3.0"  # Timbre 3 model ID, kept in sync from tools/tags.json
API_URL = "https://api.vachana.ai/api/v1/tts/inference"
SPEEDS = (0.8, 1.0, 1.2)  # the only speeds Timbre 3 supports; anything between is rounded to one of these
TRIES = 4  # one request plus up to 3 retries when the API sends empty audio or a temporary error
VOICES = ("Avinash", "Shivani", "Lakshmi", "Kalpana", "Shubham", "Prakash", "Devansh", "Yashraj", "Chetana", "Vasudha", "Harshad", "Riyaa", "Tarika")  # kept in sync from tools/tags.json


class TimbreError(RuntimeError):
    """The Timbre API returned an error."""


def AudioConfig(sample_rate: int = 48000, encoding: str = "linear_pcm", container: str = "wav") -> dict:
    """Output format for a request. Defaults to 16-bit mono WAV."""
    return {"sample_rate": sample_rate, "encoding": encoding, "num_channels": 1,
            "sample_width": 2, "container": container}


def fix_wav_header(data: bytes) -> bytes:
    """Write the real length into a WAV header.

    The API streams WAVs whose header says the length is unknown (0xFFFFFFFF), so
    players and Python's wave module report about 25 hours. The audio is complete;
    only the header is wrong. Rewriting it makes every clip report its true length.
    """
    import struct

    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return data  # not a WAV (OGG and so on): leave it alone
    fmt, pcm, pos = None, None, 12
    while pos + 8 <= len(data):
        chunk_id, size = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        body = pos + 8
        if chunk_id == b"fmt ":
            fmt = data[body:body + size]
        elif chunk_id == b"data":
            end = body + size
            if size in (0, 0xFFFFFFFF) or end > len(data):  # unknown length: the data runs to the end
                end = len(data)
            pcm = data[body:end]
            break
        pos = body + size + (size & 1)
    if fmt is None or pcm is None or len(fmt) < 16:
        return data
    block_align = struct.unpack("<H", fmt[12:14])[0] or 1
    pcm = pcm[:len(pcm) - len(pcm) % block_align]  # whole frames only
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(pcm)) + pcm
    return b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks


def run(main) -> None:
    """Run a script's main(). A failure prints one clear line instead of a traceback."""
    import sys

    try:
        main()
    except (TimbreError, ValueError, OSError, EOFError, KeyError) as err:
        if isinstance(err, KeyError):
            message = f"Missing field {err} in an input file. Check that file for a missing or misspelled name."
        elif isinstance(err, FileNotFoundError) and err.filename:
            message = f"File not found: {err.filename}"
        else:
            message = str(err)
        sys.exit(f"Error: {message}")
    except KeyboardInterrupt:
        sys.exit("Stopped.")
    except Exception as err:  # errors from add-on libraries: one line instead of a traceback
        library = type(err).__module__.split(".")[0]
        if library == "openai":
            sys.exit(f"Error from the LLM (Evon or the model in LLM_BASE_URL): {err}. "
                     "Check GNANI_API_KEY, or LLM_API_KEY and LLM_BASE_URL in .env.")
        if library == "wave":
            sys.exit(f"Error: could not read a WAV file ({err}). Use a 16-bit PCM .wav file.")
        raise


def keep_sample(out, default, force: bool) -> None:
    """Refuse to replace a sample file or folder this cookbook ships with, unless --force is given."""
    out, default = Path(out), Path(default)
    if not force and out.exists() and out.resolve() == default.resolve():
        raise ValueError(f"{out.name} is the sample that comes with this cookbook, so it was not replaced. "
                         f"Pass --out with a new name (for example --out out/{out.name}), or add --force to replace it.")


class TimbreClient:
    """Minimal client for the Timbre 3 REST endpoint."""

    def __init__(self, api_key: str | None = None, timeout: int = 60):
        key = (api_key or os.getenv("GNANI_API_KEY", "")).strip().strip("\"'").strip()
        if not key:
            raise TimbreError("Set GNANI_API_KEY in your environment or in a .env file.")
        if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
            raise TimbreError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters. "
                              "Paste the key into .env exactly as shown at https://app.gnani.ai, with nothing around it.")
        self.api_key = key
        self.timeout = timeout

    def synthesize(self, text: str, *, voice: str, language: str, model: str = MODEL,
                   speed: float | None = None, audio_config: dict | None = None,
                   output_file: str | Path | None = None) -> bytes:
        import requests  # imported here so offline scripts (the Pi player) don't need it

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished paid run
            raise TimbreError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")

        if speed is not None and speed not in SPEEDS:
            raise TimbreError(f"Speed {speed} is not supported. Use {', '.join(map(str, SPEEDS))}.")

        config = audio_config or AudioConfig()
        body = {"text": text, "model": model, "voice": voice, "language": language, "audio_config": config}
        if speed is not None:
            body["speed"] = speed
        import sys
        import time

        is_wav = config.get("container", "wav") == "wav"
        for attempt in range(1, TRIES + 1):
            try:
                response = requests.post(
                    API_URL,
                    headers={"X-API-Key-ID": self.api_key, "Content-Type": "application/json"},
                    json=body,
                    timeout=self.timeout,
                )
            except requests.RequestException as err:
                raise TimbreError(f"Could not reach the Timbre API: {err}") from None
            if response.status_code != 200 and response.status_code != 429 and response.status_code < 500:
                try:
                    detail = response.json().get("message") or response.text
                except ValueError:
                    detail = response.text
                hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
                raise TimbreError(f"Timbre API returned {response.status_code}: {detail.strip()}{hint}")
            # The API sometimes answers 200 with an empty WAV (header only, no sound), or a
            # temporary 429/5xx. Both usually work on the next request, so ask again.
            if response.status_code != 200:
                problem = f"the API returned {response.status_code}"
            elif len(response.content) <= (44 if is_wav else 0):
                problem = "the API sent back empty audio"
            else:
                break
            if attempt == TRIES:
                raise TimbreError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries for: {text[:40]!r}. Try again in a minute.")
            wait = 2 * attempt
            print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Sending the same request again in {wait}s, "
                  f"so this line takes a little longer.", file=sys.stderr)
            time.sleep(wait)
        audio = response.content
        if is_wav:
            audio = fix_wav_header(audio)
        if output_file is not None:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            Path(output_file).write_bytes(audio)
        return audio
# --- timbre-client:end ---

# This script doesn't speak, but it keeps the shared blocks so sync_tags.py keeps run() and the
# key checks the same as every other cookbook.
# --- timbre-tags:start ---
ALLOWED_TAGS = {
    # Laughter
    "giggle", "laugh",
    # Breath
    "sigh", "exhales", "sniffles", "yawns", "coughs", "clears throat",
    # Vocal
    "whispers", "shouting", "excited",
    # Pacing
    "slow",
    # Silence
    "pauses",
}
# --- timbre-tags:end ---

BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
AUDIO_TYPES = {".aac", ".amr", ".flac", ".m4a", ".mp3", ".mp4", ".ogg", ".opus", ".wav", ".webm"}
MAX_UPLOAD_MB = 10  # direct upload limit per file; bigger files go through a presigned upload
LAST_CALL = [0.0]  # when the last Batch call went out
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}


# ---------- Prisma Batch: upload, start, wait, fetch ----------

def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Batch API call, retried on 429 and 5xx like the Timbre client."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_CALL[0] = time.monotonic()
        try:
            response = getattr(requests, method)(url, headers=headers, timeout=120, **kwargs)
        except requests.RequestException as err:
            raise ValueError(f"Could not reach Prisma: {err.__class__.__name__}") from None
        if response.status_code in (200, 201, 202):
            return response.json()
        if response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"Prisma returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        wait = 10 * attempt
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {wait}s.")
        time.sleep(wait)


def transcribe_meeting(audio: Path, config: dict, key: str, poll: float, timeout: float) -> dict:
    """Send one recording to Prisma Batch and return its transcript document."""
    with open(audio, "rb") as f:
        job = prisma("post", BATCH_URL, key, files=[
            ("config", (None, json.dumps(config), "application/json")),
            ("files", (audio.name, f.read())),  # the extension tells Prisma the format
        ])
    job_id = job["job_id"]
    prisma("post", f"{BATCH_URL}/{job_id}/start", key)  # a job does nothing until it is started
    print(f"  Prisma job {job_id} started")

    began, status = time.monotonic(), ""
    while True:
        status = prisma("get", f"{BATCH_URL}/{job_id}", key)["status"]
        if status in DONE:
            break
        if time.monotonic() - began > timeout:
            raise ValueError(f"Prisma job {job_id} is still {status} after {timeout:.0f}s. Check it later.")
        time.sleep(poll)  # the docs ask for 10 s or more between polls
    print(f"  Prisma job {status.lower()} in {time.monotonic() - began:.0f}s")

    files = prisma("get", f"{BATCH_URL}/{job_id}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        detail = files[0].get("error_message") if files else "no files in the job"
        raise ValueError(f"Prisma could not transcribe {audio.name} ({status}): {detail}")
    return prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour


def to_turns(segments: list[dict]) -> list[dict]:
    """Join back-to-back segments from the same speaker into one turn. Drops no-speech segments."""
    turns = []
    for seg in segments:
        text = (seg.get("text") or "").strip()
        if not text or seg.get("speaker_id", -1) < 0:
            continue
        if turns and turns[-1]["speaker_id"] == seg["speaker_id"]:
            turns[-1]["text"] += " " + text
            turns[-1]["end"] = seg["end_time"]
        else:
            turns.append({"speaker_id": seg["speaker_id"], "start": seg["start_time"],
                          "end": seg["end_time"], "text": text})
    return turns


def stamp(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{int(seconds % 60):02d}"


def numbered(turns: list[dict], label) -> str:
    return "\n".join(f"[{stamp(t['start'])}] {label(t)}: {t['text']}" for t in turns)


# ---------- Who is who: names people say out loud ----------

def mentions(text: str, members: list[dict]) -> list[str]:
    """Team names said in a turn. Aliases cover names Prisma writes in Devanagari (अनन्या)."""
    found = []
    for m in members:
        for spelling in [m["name"], *m.get("aliases", [])]:
            hit = (re.search(rf"\b{re.escape(spelling)}\b", text, re.I) if spelling.isascii()
                   else spelling in text)
            if hit:
                found.append(m["name"])
                break
    return found


def name_by_mentions(turns: list[dict], members: list[dict]) -> tuple[dict[int, str], dict[int, str]]:
    """Put names on Prisma's speaker numbers from how people talk to each other.

    In a standup people hand over by name: "Rohit, तुमसे शुरू करते हैं". So the next speaker
    is probably Rohit (+1), and the person who said "Rohit" is probably not Rohit (-2).
    """
    score: dict[int, dict[str, int]] = {t["speaker_id"]: {m["name"]: 0 for m in members} for t in turns}
    for i, turn in enumerate(turns):
        said = mentions(turn["text"], members)
        for name in said:
            score[turn["speaker_id"]][name] -= 2
        if len(said) == 1 and i + 1 < len(turns) and turns[i + 1]["speaker_id"] != turn["speaker_id"]:
            score[turns[i + 1]["speaker_id"]][said[0]] += 1
    names, why = {}, {}
    pairs = sorted(((s, spk, name) for spk, row in score.items() for name, s in row.items() if s > 0), reverse=True)
    for s, spk, name in pairs:  # strongest evidence first, each name used once
        if spk not in names and name not in names.values():
            names[spk], why[spk] = name, f"spoke right after being addressed by name ({s}x)"
    left_spk = [spk for spk in score if spk not in names]
    left_names = [m["name"] for m in members if m["name"] not in names.values()]
    if len(left_spk) == 1 and len(left_names) == 1 and score[left_spk[0]][left_names[0]] >= 0:
        names[left_spk[0]], why[left_spk[0]] = left_names[0], "the only team member left"
    return names, why


# ---------- Evon: fill gaps, then write the minutes ----------

WHO_PROMPT = (
    "You label speakers in a meeting transcript. Some speakers are already named; the ones called "
    "'Speaker N' are not. Work out which of these people each unnamed speaker is: {left}. "
    "Someone who says a name is usually talking TO that person, not about themselves.\n"
    "Team:\n{team}\n"
    'Reply with JSON only, for example {{"Speaker 2": "Rohit"}}. Use "Unknown" if you cannot tell.'
)

MINUTES_PROMPT = (
    "You write minutes for an Indian product team's meeting. The transcript mixes Hindi and English. "
    "Write the minutes in {language}, short and plain, keeping product and tech words as the team said them. "
    "Only include what was actually said. Reply with JSON only, in this shape:\n"
    '{{"summary": ["one line per topic"], '
    '"decisions": ["one line per decision"], '
    '"action_items": [{{"owner": "a team name", "task": "what they will do", '
    '"due": "when, as said, or empty", "said_at": "the [mm:ss] time where it was agreed"}}]}}\n'
    "A decision is a choice the team made. Every task someone takes on, including 'I will fix X by Thursday', "
    "is an action item for the person who said it; don't repeat action items under decisions. "
    "When someone gives a task to another person ('you will write it'), the owner is the person it is given to, "
    "never the speaker. If the transcript doesn't show who that is, write 'not clear' as the owner; don't guess. "
    "Otherwise owners must be one of: {names}."
)


MYSELF_RE = re.compile(r"\b(?:i|we)(?:['’]ll| will| can)\b|\blet me\b|[ूऊ][ँं]ग", re.I)  # "I'll do it", "कर दूँगा"
# "you" as the one doing it. Not "I'll send you", "thank you" or "आपको भेजता हूँ".
YOU_RE = re.compile(r"(?<!\S)(?:तुम|तू|आप|tum|aap)(?!\S)|(?:तुम्हारा|आपका) काम|\byour (?:job|task)\b|"
                    r"(?<!thank )(?<!as )(?<!send )(?<!give )(?<!tell )(?<!show )(?<!help )(?<!call )(?<!to )(?<!for )(?<!with )"
                    r"\byou\b(?! know)", re.I)


def owner_in_doubt(item: dict, turns: list[dict], speaker) -> bool:
    """True if the task may belong to someone else: its owner is the one who said "you do it" where it was agreed.

    When Prisma misses the name in "Rohit, you write the notes", Evon tends to give the task to the speaker."""
    at = next((i for i, t in enumerate(turns) if stamp(t["start"]) == item["said_at"]), None)
    if at is None:
        return False
    near = turns[max(0, at - 1):at + 1]  # the time given can be the turn that agreed, just after the one that asked
    for t in near:
        for sentence in re.split(r"[।.?!]", t["text"].replace(",", " ")):
            if speaker(t) == item.get("owner") and YOU_RE.search(sentence) and not MYSELF_RE.search(sentence):
                return True
    return False


def thinking_off() -> dict:
    """Evon thinks before it answers unless asked not to. Other LLMs may reject reasoning_effort:
    set LLM_REASONING_EFFORT= (empty) in .env to leave it out, or to low/medium/high to change it."""
    effort = os.getenv("LLM_REASONING_EFFORT", "none").strip()
    return {"reasoning_effort": effort} if effort else {}


def llm_api_key() -> str:
    """LLM_API_KEY if set. Otherwise your Gnani key, but only for a Gnani endpoint, so it never goes to another provider."""
    from urllib.parse import urlparse

    if key := os.getenv("LLM_API_KEY", "").strip():
        return key
    host = urlparse(os.getenv("LLM_BASE_URL", "").strip()).hostname or ""
    if host in ("localhost", "127.0.0.1", "::1"):
        return "not-needed"  # a local server such as Ollama takes no key
    if host and not any(host == d or host.endswith("." + d) for d in ("vachana.ai", "gnani.ai")):
        raise ValueError(f"Set LLM_API_KEY in your .env file to your key for {host}. "
                         "The Gnani key is only sent to Gnani's own endpoint.")
    return os.getenv("GNANI_API_KEY", "").strip()


def ask_evon(llm, usage: dict, system: str, user: str) -> dict:
    import openai

    for attempt in range(1, TRIES + 1):
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.1,
                **thinking_off(),  # Evon thinks by default; these short tasks don't need it
                response_format={"type": "json_object"},  # without it Evon sometimes closes the JSON early
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == TRIES:  # Evon allows about 1 request per second, so a quick retry usually works
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {TRIES} tries. Try again in a minute.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    reply = response.choices[0].message.content or ""
    # Skip a ```json fence or a lead-in line. Evon sometimes sends one JSON object per key, so merge them all.
    merged, pos, decoder = {}, reply.find("{"), json.JSONDecoder()
    while pos >= 0:
        try:
            part, end = decoder.raw_decode(reply, pos)
        except ValueError:
            break
        if isinstance(part, dict):
            merged.update(part)
        pos = reply.find("{", end)
    if not merged:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}")
    return merged


def name_with_evon(llm, usage: dict, turns: list[dict], members: list[dict], labels: dict, names: dict, why: dict) -> None:
    """Ask Evon about speakers the name rule could not place. Only accepts unused team names."""
    left = [m["name"] for m in members if m["name"] not in names.values()]
    if not left or len(names) == len(labels):
        return
    team = "\n".join(f"- {m['name']}: {m['role']}" for m in members)
    reply = ask_evon(llm, usage, WHO_PROMPT.format(left=", ".join(left), team=team),
                     numbered(turns, lambda t: names.get(t["speaker_id"], labels[t["speaker_id"]])))
    for spk, label in labels.items():
        name = str(reply.get(label, "")).strip()
        if spk not in names and name in left:
            names[spk], why[spk] = name, "suggested by Evon"
            left.remove(name)


# --- keep-edits:start ---
def save_text(path: Path, text: str, newline: str | None = None, encoding: str = "utf-8") -> None:
    """Write a file that people may edit by hand. If someone changed it since this program wrote it, their version is
    first kept under a new name. .written.json, in the same folder, remembers a fingerprint of what was written."""
    import datetime
    import hashlib

    record = path.parent / ".written.json"
    written = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    old = path.read_bytes() if path.exists() else b""
    same = old.replace(b"\r\n", b"\n") == text.encode(encoding).replace(b"\r\n", b"\n")
    if old and not same and hashlib.sha256(old).hexdigest() != written.get(path.name):
        stamp, n = f"{datetime.datetime.now():%Y%m%d-%H%M%S}", 1
        kept = path.with_name(f"{path.stem}_{stamp}{path.suffix}")
        while kept.exists():
            n += 1
            kept = path.with_name(f"{path.stem}_{stamp}_{n}{path.suffix}")
        kept.write_bytes(old)
        print(f"Note: {path.name} was edited after the last run, so that version is kept as {kept.name}.")
    path.write_text(text, encoding=encoding, newline=newline)
    written[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    record.write_text(json.dumps(written, indent=2) + "\n", encoding="utf-8")
# --- keep-edits:end ---


def write_minutes(path: Path, title: str, minutes: dict, duration: float) -> None:
    lines = [f"# {title}", "", f"Recording: {stamp(duration)} long. Transcribed by Prisma; minutes drafted by Evon. "
             "Check against the recording before you share.", "", "## Summary", ""]
    lines += [f"- {s}" for s in minutes.get("summary", [])] or ["- (none)"]
    lines += ["", "## Decisions", ""]
    lines += [f"- {d}" for d in minutes.get("decisions", [])] or ["- (none)"]
    lines += ["", "## Action items", "", "| Owner | Task | Due | Said at |", "|---|---|---|---|"]
    for item in minutes.get("action_items", []):
        lines.append(f"| {item.get('owner', '')} | {item.get('task', '')} | {item.get('due', '')} | {item.get('said_at', '')} |")
    save_text(path, "\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--audio", type=Path, default=HERE / "standup.wav")
    parser.add_argument("--team", type=Path, default=HERE / "team.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/standup")
    parser.add_argument("--format", default="codemix", choices=["codemix", "transcribe", "verbatim"],
                        help="codemix keeps English words in Latin script, as the team said them")
    parser.add_argument("--minutes-language", default="English")
    parser.add_argument("--prisma-json", type=Path, help="reuse a saved prisma_transcript.json, skip Prisma")
    parser.add_argument("--no-llm", action="store_true", help="skip Evon: no minutes, no name guesses")
    parser.add_argument("--poll", type=float, default=10, help="seconds between status checks")
    parser.add_argument("--timeout", type=float, default=900, help="give up waiting after this many seconds")
    args = parser.parse_args()

    # 1. Check everything before uploading, so a mistake costs nothing.
    team = json.loads(args.team.read_text(encoding="utf-8"))
    members = team["members"]
    speaker_names = [m["name"] for m in members]
    if not 1 <= len(speaker_names) <= 4:
        raise ValueError("Prisma takes 1 to 4 speaker_names. List at most 4 people in the team file.")
    if any("\n" in n or "<|" in n or "|>" in n for n in speaker_names):
        raise ValueError("Speaker names must be one line each, without '<|' or '|>'.")
    if not args.prisma_json:
        if args.audio.suffix.lower() not in AUDIO_TYPES:
            raise ValueError(f"{args.audio.name}: Prisma Batch takes {', '.join(sorted(AUDIO_TYPES))}.")
        if args.audio.stat().st_size > MAX_UPLOAD_MB * 1024 * 1024:
            raise ValueError(f"{args.audio.name} is over {MAX_UPLOAD_MB} MB. Compress it to mp3 or ogg first.")

    key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
    llm, usage = None, {"calls": 0, "tokens": 0}
    if not args.no_llm:
        llm_key = llm_api_key()
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI

        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    # 2. Prisma Batch: diarized, code-mixed transcript.
    config = {
        "model": STT_MODEL,
        "language_code": team.get("language_code", "hi-IN,en-IN"),  # up to 4 hints
        "format": args.format,
        "with_diarization": True,  # fail the file if diarization fails, instead of one long speaker
        "num_speakers": max(len(members), 2),  # an upper bound, not a target
        "speaker_names": speaker_names,  # helps Prisma spell the names people say out loud
    }
    if args.prisma_json:
        doc = json.loads(args.prisma_json.read_text(encoding="utf-8"))
        print(f"  Reusing {args.prisma_json.name}, no Prisma request")
    else:
        doc = transcribe_meeting(args.audio, config, key, args.poll, args.timeout)
    # Saved at once: if a later step fails, --prisma-json uses this file and Prisma isn't paid for twice.
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "prisma_transcript.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    turns = to_turns(doc.get("segments", []))
    if not turns:
        raise ValueError("Prisma found no speech in the recording.")
    duration = float(doc.get("duration_seconds") or turns[-1]["end"])

    # 3. Who is who. Prisma's speaker numbers become "Speaker 1, 2, 3" in order of first voice,
    #    then names from how people address each other, then Evon for anyone left.
    labels: dict[int, str] = {}
    for t in turns:
        labels.setdefault(t["speaker_id"], f"Speaker {len(labels) + 1}")
    names, why = name_by_mentions(turns, members)
    minutes = None
    if llm:
        name_with_evon(llm, usage, turns, members, labels, names, why)
        transcript = numbered(turns, lambda t: names.get(t["speaker_id"], labels[t["speaker_id"]]))
        system = MINUTES_PROMPT.format(language=args.minutes_language, names=", ".join(speaker_names))
        minutes = ask_evon(llm, usage, system, transcript)
        for item in minutes.get("action_items", []):
            item["said_at"] = str(item.get("said_at", "")).strip("[] ")
            if item.get("owner") not in speaker_names or owner_in_doubt(item, turns, lambda t: names.get(t["speaker_id"])):
                item["owner"] = f"{item.get('owner', '')} (check)".strip()

    # 4. Write the files.
    for spk, label in labels.items():
        print(f"  {label} = {names.get(spk, 'not named')} ({why.get(spk, 'no evidence')})")
    for t in turns:
        t["speaker"] = names.get(t["speaker_id"], labels[t["speaker_id"]])
        print(f"  {stamp(t['start'])}  {t['speaker']:<10} {t['text'][:70]}")
    speakers = [{"prisma_speaker_id": spk, "label": label, "name": names.get(spk), "why": why.get(spk)}
                for spk, label in labels.items()]
    (args.out / "transcript.json").write_text(json.dumps({"speakers": speakers, "turns": turns},
                                                         ensure_ascii=False, indent=2), encoding="utf-8")
    save_text(
        args.out / "transcript.md",
        f"# {team.get('meeting', 'Meeting')}: transcript\n\n"
        + "\n\n".join(f"**[{stamp(t['start'])}] {t['speaker']}:** {t['text']}" for t in turns) + "\n")
    made = ["transcript.md", "transcript.json"]
    if minutes is not None:
        write_minutes(args.out / "minutes.md", team.get("meeting", "Meeting"), minutes, duration)
        table = io.StringIO(newline="")
        writer = csv.DictWriter(table, fieldnames=["owner", "task", "due", "said_at"], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(minutes.get("action_items", []))
        save_text(args.out / "action_items.csv", table.getvalue(), newline="")
        made += ["minutes.md", "action_items.csv"]
        print(f"  {len(minutes.get('decisions', []))} decision(s), {len(minutes.get('action_items', []))} action item(s)")

    prisma_seconds = 0 if args.prisma_json else duration
    print(f"Saved {', '.join(made)} to {args.out}. Prisma audio: {prisma_seconds:.1f} s. "
          f"Evon: {usage['calls']} call(s), {usage['tokens']} tokens. Billable characters: 0")


if __name__ == "__main__":
    run(main)
```

</details>
