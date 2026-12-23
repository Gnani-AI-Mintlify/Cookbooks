# Guided workout and meditation audio with Gnani Timbre 3 text to speech

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a workout or meditation plan into one spoken session with Gnani Timbre 3 text-to-speech, where every instruction, countdown number and breath cue starts on its exact second.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 43 seconds, cut from the 2.5-minute sample session: the coach's welcome, the first exercise with "तीन, दो, एक" one second apart and "शुरू करें!" on the next second, the countdown into a ten-second rest, one full breathing round (breathe in for 4 seconds, hold for 2, breathe out for 6), and the closing line. All of it is made from [session.json](session.json).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹0.96 to voice the sample session (532 characters). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Beginner, no coding needed. You write the cues and their times in a text file, [session.json](session.json). |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing extra |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [What are the limits?](#what-are-the-limits)
9. [Use it in your app](#use-it-in-your-app)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Health and safety](#health-and-safety)
14. [Cost](#cost)
15. [Next steps](#next-steps)
16. [FAQ](#faq)

## What this does, in plain words

This program turns a written workout or meditation plan into one finished audio session, voiced by **Gnani Timbre 3** (Gnani's text-to-speech service: it turns written text into speech). Every cue starts on the second you wrote for it. The sample is for Surya Studio, a yoga and fitness studio in Jaipur (made up for this cookbook). Its trainer writes what the coach says and at which second, and the audio goes into the studio's members app.

### How do you make Gnani Timbre 3 speech start on an exact second?

Gnani Timbre 3 returns clips (short audio files) of uneven length, with a little silence before the first word. Played one after another, they drift, and by the end every cue is late. This program cuts that silence away and places each clip on a silent track so its first sound lands on its timestamp: in the sample, all 31 lines start within 0.02 seconds of their second. If a line is too long for the gap before the next cue, it asks Timbre 3 once more for a slightly faster reading.

**You give it one file:**

| File | What's in it | Example |
|---|---|---|
| **The session** ([session.json](session.json)) | The voice, the session length, the words for numbers and breathing, and a list of cues, each with the time it starts. | `{"at": "0:16", "countdown": 3}` and `{"at": "1:46", "breathe": {"in": 4, "hold": 2, "out": 6, "rounds": 3}}` |

| Kind of cue | What you write | What you hear |
|---|---|---|
| **say** | `{"at": "0:34", "say": "शाबाश, आधा हो गया!"}` | That line, starting at 0:34. |
| **countdown** | `{"at": "0:16", "countdown": 3}` | "तीन" at 0:16, "दो" at 0:17, "एक" at 0:18. |
| **breathe** | `{"at": "1:46", "breathe": {"in": 4, "hold": 2, "out": 6, "rounds": 3}}` | "साँस अंदर लीजिए" (breathe in) at 1:46, "रोकिए" (hold) at 1:50, "धीरे-धीरे छोड़िए" (breathe out slowly) at 1:52, then again at 1:58 and 2:10. The breathing ends at 2:22. |

**You get:**

| You get | What it is |
|---|---|
| **The session** (`session.wav`) | The whole session as one audio file, 2 minutes 30 seconds, with silence between the cues for the member to exercise or breathe. |
| **The cue sheet** (`cues.json`) | Every line with the second it starts, the second its speech ends and the words. Your app can show the instruction on screen at the right moment. |
| **Captions** (`cues.vtt`) | The same lines as subtitles, for a workout video. |

Repeated cues (countdown numbers, breathing words) are voiced once and reused, so the sample's 31 lines need only 16 different phrases. You make the session once and ship it in the app, so it plays without the internet.

## Which languages does this work with?

**Hindi in Hindi script is tested; every other language is untested.** All the words come from your session file (the cues, the number words and the breathing words), so any language Gnani Timbre 3 speaks can be used: Hindi (`hi-IN`), English (`en-IN`), Bengali (`bn-IN`), Gujarati (`gu-IN`), Kannada (`kn-IN`), Malayalam (`ml-IN`), Marathi (`mr-IN`), Punjabi (`pa-IN`), Tamil (`ta-IN`) and Telugu (`te-IN`). The current list is in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The sample is in Hindi because counting "तीन, दो, एक" in the member's own language is easier to follow with your eyes closed or in the middle of a squat.

| Set `"language"` in [session.json](session.json) to | Write the cues and `"say"` words in | What to expect |
|---|---|---|
| `"hi-IN"` | **Hindi in Hindi script** | **Recommended.** This is what the sample uses and what was tested. |
| `"en-IN"` or another code above | That language **in its own script**, with its own number words (`"numbers": ["one", "two", ...]` for English) | Should work the same way. **Not tested.** Check the timing of the first session by ear. |

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("saans andar lijiye") can be read in more than one way, so the voice may guess wrong. **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `saans` in English letters and it turns into `साँस` as you go. Paste the result into your session file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_session.py](make_session.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [session.json](session.json) | **The session:** a 2.5-minute morning routine for Surya Studio, with a warm-up, a squat set and a breathing round. The studio and its routine are made up for this cookbook. | **Yes**, to use your own ([how](#write-your-own-session)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The session audio, the cue sheet, the captions and the voiced clips are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **Steps 1 to 4 work without a real key**, so you can try the free test first.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands. On Windows it is called **PowerShell**; on a Mac it is called **Terminal**.

- **Windows:** open this folder (`39-guided-workout-timelines`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This creates a folder called `.venv` that keeps this program's add-ons (ready-made Python code it uses, listed in [requirements.txt](requirements.txt)) separate from the rest of your computer.

**1a. Create the space** (only once; it prints nothing when it works):

**Windows:**

```powershell
python -m venv .venv
```

**Mac:**

```bash
python3 -m venv .venv
```

**1b. Switch it on** (this is called "activating" it):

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
> **Windows:** if you see "running scripts is disabled on this system", run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run 1b again. This only affects the window you have open.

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

This reads [requirements.txt](requirements.txt) and downloads what's listed. It takes under a minute.

**You should see** a line starting with `Successfully installed`. A `[notice] A new release of pip is available` line after it is safe to ignore.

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

**3c. Paste your key** right after the `=` sign. The file already has a line `GNANI_API_KEY=`; when you're done it looks like this (with your real key):

```text
GNANI_API_KEY=vach_abc123yourkeyhere
```

No quotes and no spaces. No key yet? Leave it empty for now and add it before Step 5. **Save the file and close the editor**, then go back to the terminal.

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Windows:**

```powershell
python dry_run.py make_session.py --out out/test_session
```

**Mac:**

```bash
python3 dry_run.py make_session.py --out out/test_session
```

**You should see** one line per spoken line of the session (its start time, kind of cue, how long the speech lasts and the words), then a summary. In this box, `...` stands for lines left out to keep it short; your terminal shows all 31:

```text
    0:00  say        8.4s       नमस्ते! सूर्या स्टूडियो के सुबह के सेशन में 
    0:12  say        2.9s       पहली कसरत: जगह पर कदम-ताल, तीस सेकंड।
    ...
    2:22  say        4.7s       बहुत बढ़िया। धीरे से आँखें खोलिए। आपका दिन अ
Saved session.wav (2:30), cues.json and cues.vtt to out\test_session. 31 lines from 16 different phrases, 0 overrun(s). Billable characters: 532
[dry run] 16 request(s), 532 billable characters
```

`0 overrun(s)` means no line runs into the next one. The session in `out/test_session` is just beeps on the right seconds, because nothing was really sent. That's expected. (On a Mac the folder is shown as `out/test_session`.) A real run can bill a few more characters than the test, if the real voice needs a second, faster take of a tight line ([Step 5](#step-5-run-it-for-real) explains it).

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first. This step uses the real key you saved in [Step 3](#step-3-add-your-api-key) and bills your Gnani account.

**Windows:**

```powershell
python make_session.py
```

**Mac:**

```bash
python3 make_session.py
```

This takes about 25 seconds and costs about ₹0.96. **You should see** (`...` again stands for lines left out here):

```text
    0:00  say        7.6s       नमस्ते! सूर्या स्टूडियो के सुबह के सेशन में 
    0:12  say        3.7s       पहली कसरत: जगह पर कदम-ताल, तीस सेकंड।
    0:16  countdown  0.5s       तीन
    0:17  countdown  0.4s       दो
    0:18  countdown  0.4s       एक
    0:19  say        0.8s       शुरू करें!
    ...
    1:46  breathe    1.5s       साँस अंदर लीजिए
    1:50  breathe    0.6s       रोकिए
    1:52  breathe    2.4s       धीरे-धीरे छोड़िए
    ...
    2:22  say        4.6s       बहुत बढ़िया। धीरे से आँखें खोलिए। आपका दिन अ
Saved session.wav (2:30), cues.json and cues.vtt to out\session. 31 lines from 16 different phrases, 0 overrun(s). Billable characters: 532
```

**How to read a line:** the second its speech starts in `session.wav` (`0:12`), the kind of cue, how long the speech lasts (`3.7s`) and the words. The words are cut short to fit on one line and shown without the audio tags (the words in angle brackets, like `<slow>`, that tell the voice how to speak). `x1.2 ` after the length means the line was too long for its gap and a faster take was used. `runs 0.4s into the next line` at the end means it is still too long at the fastest speed, and the summary counts it as an overrun: shorten it ([how](#timing-tips-for-a-guided-session)).

The line at 0:12 ("first exercise: march on the spot, thirty seconds") took 3.7 seconds, just under the 3.8 seconds it has before the countdown. Every take varies a little, so in your run it may come out over 3.8 seconds. The program then voices it once more at speed 1.2 and keeps the shorter take, and the run bills 569 characters instead of 532. Running it again without changing the session costs nothing: every phrase already voiced is reused.

### Step 6: Listen to your session

Open the `out` folder inside this folder, then the `session` folder. If you only did the free test in Step 4, open `test_session` instead: it has the same files, with beeps in place of the voice. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **session.wav** | The whole session, 2 minutes 30 seconds. | Double-click to play. Try following along: the countdown numbers fall exactly one second apart. |
| **cues.json** | The cue sheet: every line's start, end and words. Give it to your app developer with `session.wav`. | Any text editor. It looks best in VS Code. |
| **cues.vtt** | The lines as captions, for a video player. | Any text editor, or load it as subtitles next to a workout video. |
| **clips** (folder) | Each phrase as Timbre 3 sent it, and a list of what was voiced. The program keeps these so a re-run doesn't pay again. | You don't need to open it. |

Part of the second line in `cues.json` (times are in seconds from the start of `session.wav`):

```text
{
  "n": 2,
  "at": 12.0,
  "text": "पहली कसरत: जगह पर कदम-ताल, तीस सेकंड।",
  "speech_ends": 15.86,
  "next_at": 16.0,
  ...
}
```

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

## Make it your own

### Write your own session

Open [session.json](session.json) in any text editor (Notepad, TextEdit, VS Code) and replace the cues with your own. The file is in **JSON**, a plain-text format with a strict layout of quotes, commas and brackets; [the template below](#a-blank-template-to-start-from) shows it.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `title` | Optional. The session's name. Saved in `cues.json`, not spoken. | `"सुबह का ढाई मिनट का सेशन"` |
| `voice` | **Needed.** The coach's voice. One of the [13 voices](#which-gnani-timbre-3-voices-are-male-and-which-are-female). | `"Kalpana"` |
| `language` | **Needed.** The language code. | `"hi-IN"` |
| `length` | **Needed.** How long the session is, in minutes and seconds. The last cue must finish before it. | `"2:30"` |
| `speed` | Optional. How fast the coach speaks ([range](#what-are-the-limits)). Leave it out for normal speed. A line that doesn't fit its gap is still sped up. | not in the sample |
| `say` | **Needed.** The words for countdowns and breathing (below). | |
| `cues` | **Needed.** The cues, in time order, inside `[` and `]`. | One `{ ... }` block per cue |

Inside `say`:

| Field | What it means | Example from the sample |
|---|---|---|
| `numbers` | The number words a countdown uses, **starting from one**. A countdown can go as high as the list is long. | `["एक", "दो", "तीन", ...]` up to `"दस"` |
| `breathe_in` | Said at the start of every breath in. | `"<slow> साँस अंदर लीजिए"` |
| `hold` | Said when the breath is held. Only used when `hold` is more than 0. | `"रोकिए"` |
| `breathe_out` | Said at the start of every breath out. | `"<exhales> धीरे-धीरे छोड़िए"` |

Every cue has `at`, the time its speech starts, in minutes and seconds (`"1:05"`, or `"0:12.5"` for half a second), and **exactly one** of these:

| Field | What it means | Rules |
|---|---|---|
| `say` | The words to say. | Must fit before the next cue. Plan for about 0.08 seconds per Hindi character: 50 characters is about 4 seconds. |
| `countdown` | Count down from this number to one, one number per second. | A whole number. Optional `"every": 2` puts the numbers 2 seconds apart. |
| `breathe` | Breathing rounds. `in`, `hold` and `out` are seconds; `rounds` is how many times. | `in` and `out` are needed; `hold` and `rounds` are optional (leave `hold` out for no hold). One round of the sample is 4 + 2 + 6 = 12 seconds, so 3 rounds take 36 seconds, and the next cue can't start before they finish. |

The allowed range of every number is in [What are the limits?](#what-are-the-limits)

#### A blank template to start from

Copy this into a new file, then replace each part in capitals.

```json
{
  "title": "YOUR SESSION NAME",
  "voice": "Kalpana",
  "language": "hi-IN",
  "length": "5:00",
  "say": {
    "numbers": ["एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ", "दस"],
    "breathe_in": "<slow> साँस अंदर लीजिए",
    "hold": "रोकिए",
    "breathe_out": "<exhales> धीरे-धीरे छोड़िए"
  },
  "cues": [
    {"at": "0:00", "say": "YOUR WELCOME LINE"},
    {"at": "0:10", "countdown": 3},
    {"at": "0:13", "say": "YOUR FIRST INSTRUCTION"},
    {"at": "1:00", "breathe": {"in": 4, "hold": 4, "out": 6, "rounds": 5}},
    {"at": "2:10", "say": "YOUR CLOSING LINE"}
  ]
}
```

To add a cue, copy one whole `{ ... }` line, put a comma after the line above it, and change the values. **Keep the punctuation exactly like the example:** quotes around every time and every text, a comma between cues, and no comma after the last one. Numbers like `3` and `4` have no quotes. **A missing comma is the most common mistake.**

#### Check your session for free

Save your session as, say, `my_session.json` in this folder. Then test it, the same way as in [Step 4](#step-4-test-it-for-free):

**Windows:**

```powershell
python dry_run.py make_session.py --session my_session.json --out out/test_my_session
```

**Mac:**

```bash
python3 dry_run.py make_session.py --session my_session.json --out out/test_my_session
```

The program checks every time, gap and word before anything else, so a cue in the wrong place or a line too long for its gap stops the test with a clear message. The last line tells you how many characters a real run would bill.

#### Run your own session

**Windows:**

```powershell
python make_session.py --session my_session.json --out out/my_session
```

**Mac:**

```bash
python3 make_session.py --session my_session.json --out out/my_session
```

Your session is saved in `out/my_session`. Listen to the whole thing once before it goes into the app. If you change a few cues and run again into the same `--out` folder, only the new or changed phrases are paid for.

### Change the voice

Change `voice` in [session.json](session.json) to another name from this list. A new voice voices every phrase again, so it is paid for again.

#### Which Gnani Timbre 3 voices are male and which are female?

This cookbook uses 13 of Gnani Timbre 3's 34 voices: 7 female (Shivani, Lakshmi, Kalpana, Chetana, Vasudha, Riyaa, Tarika) and 6 male (Avinash, Shubham, Prakash, Yashraj, Harshad, Devansh). The sample's coach is Kalpana. Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). For meditation, pick a calm voice and try it on your breathing words first; for a fast workout, a brighter voice carries better over music.

### Add feelings with audio tags

The sample uses tags for breath and pace: `<slow> साँस अंदर लीजिए` slows the breathe-in cue down, `<exhales>` puts a real out-breath before "धीरे-धीरे छोड़िए", `<sigh>` makes the rest cue sound relieved, and `<excited>` lifts "शुरू करें!". The effect lasts until the next tag or the end of the line.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<exhale>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Timing tips for a guided session

- **Leave room after every line.** Plan about 0.08 seconds per Hindi character, then add a second. The sample's tightest line, "पहली कसरत: जगह पर कदम-ताल, तीस सेकंड।" (37 characters in a 4-second gap), takes 3.9 seconds and ends just 0.1 seconds before the countdown.
- **A line that clearly can't fit stops the run before you pay.** The program estimates each line's length from its characters. If, even at the fastest speed (1.2), the estimate runs more than half a second past the next cue, it stops and names the line. A line closer to the limit is voiced and measured, so it is paid for; if it still runs over after the faster take, the line shows `runs 0.4s into the next line` (with its own number); shorten it.
- **Start the instruction before the countdown, not on top of it.** In the sample, the exercise is named at 0:12, the countdown runs at 0:16, 0:17 and 0:18, and "शुरू करें!" comes at 0:19, exactly when the 30 seconds begin.
- **Keep the breathing words short.** "रोकिए" takes 0.6 seconds and "साँस अंदर लीजिए" 1.7 seconds, so the member hears the cue and then has the rest of the breath in silence.
- **`<exhales>` takes time before the words.** In "धीरे-धीरे छोड़िए" the out-breath comes first, and the whole line lasts 2.4 seconds. The breath sound starts on the second, so the member breathes out with the voice.
- **Repeat words on purpose.** Each different phrase is voiced once, however many times it is said. The 9 countdown numbers and 9 breathing cues in the sample cost 6 requests.

## What are the limits?

Every limit of this program and of Gnani Timbre 3 that matters here, in one place. The program checks all of the session limits before it sends anything, so breaking one costs nothing.

| What | Limit |
|---|---|
| **Voices** | The 13 Gnani Timbre 3 voices in [the voice list](#which-gnani-timbre-3-voices-are-male-and-which-are-female), spelled exactly. |
| **Language** | A code like `"hi-IN"`. Hindi in Hindi script is tested; the other languages are not ([details](#which-languages-does-this-work-with)). |
| **Speed** (`speed`) | `0.8` (slower), `1.0` (normal) or `1.2` (faster). Timbre 3 has nothing in between. |
| **Times** (`at`, `length`) | Minutes and seconds, like `"1:05"` or `"0:12.5"`. The seconds part is 00 to 59. Cues must be in time order, each at a different time. |
| **Countdown** (`countdown`) | A whole number from 1 to the number of words in `numbers` (10 in the sample, so 1 to 10). `every` is 0.5 to 5 seconds; 1 if left out. |
| **Breathing** (`breathe`) | Whole seconds: `in` and `out` from 1 to 20, `hold` from 0 to 20. `rounds` from 1 to 20. |
| **Audio tags** | Only the [13 tags](#add-feelings-with-audio-tags). They count as billed characters, angle brackets included. |
| **Characters per line** | Each different line is one request to Gnani Timbre 3. A line can only be as long as its gap allows: about 12 Hindi characters per second of gap at normal speed (0.08 seconds per character). |
| **Requests** | Gnani Timbre 3 allows 60 requests a minute. The sample sends 16 in the test and 17 in a real run. |
| **Session length** (`length`) | No maximum in the program. The last cue must finish before `length`. The file is about 2.9 MB per minute of session (the 2.5-minute sample is about 7 MB). |
| **Output** | `session.wav` is always a 16-bit mono WAV at 24,000 Hz (24 kHz), plus `cues.json` and `cues.vtt`. For MP3 or AAC, convert the WAV afterwards ([how](#use-it-in-your-app)). |

## Use it in your app

This part is for whoever builds the app. The simplest way is to play `session.wav` and nothing else: every cue is already in it at the right second. To also show the instruction on screen, read `cues.json` and show the line whose `at` has passed:

```javascript
const cues = sheet.cues;                    // sheet = the contents of cues.json
audio.src = "session.wav";

audio.ontimeupdate = () => {
  const t = audio.currentTime;
  const now = cues.filter((c) => c.at <= t).pop();
  caption.textContent = now ? now.text : "";
  timer.textContent = now ? Math.ceil(now.next_at - t) + " s" : "";
};
```

`cues.vtt` does the same in any video player that takes subtitles. If the member pauses the workout, pause the audio: the cues stay in step because they are part of one file. The WAV is 24 kHz mono, about 7 MB for 2.5 minutes; convert it to MP3 or AAC to make it smaller, and the times stay the same. With ffmpeg (free), the same command on Windows and Mac:

```bash
ffmpeg -i out/session/session.wav -b:a 64k out/session/session.mp3
```

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Missing field 'length' in an input file.` | A setting or cue field is missing. Nothing was charged. | Add the field named in the message. See [the settings](#the-settings-at-the-top). Every cue needs `at`; a `breathe` cue needs `in` and `out`. |
| `Error: Expecting ',' delimiter: line 5 column 3` | Your session has a missing or extra comma, or a missing quote. The message gives the line number. | Compare that line with [the template](#a-blank-template-to-start-from). |
| `Error: 'utf-8' codec can't decode byte` | The file was saved in a format other than plain text UTF-8. | Save it again as plain text, UTF-8 (in TextEdit, choose **Format > Make Plain Text** first). |
| `Error: File not found: my_session.json` | The program can't find your session file. | Check the file is in this folder and the name after `--session` matches it exactly. |
| `Error: 'Kalpna' (voice) is not a voice this cookbook uses.` | The voice name is misspelled. Nothing was charged. | Use a name from the [voice list](#which-gnani-timbre-3-voices-are-male-and-which-are-female), exactly as written. |
| `Error: Unknown audio tag(s) ['sighs']` | A tag is misspelled or not supported. Nothing was charged. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: Cue 10: "at" must be a time in minutes and seconds, like "1:05" or "0:12.5", not '1.14'.` | A time is written with a dot, or without quotes. | Write it as `"1:14"`, in quotes, with a colon. |
| `Error: Cue 10 at 0:58 is not after the cue above it at 0:59.` | The cues are out of order, or two start at the same time. | List the cues in time order, each at a different time. |
| `Error: The line at 0:12 ('पहली कसरत: ...') needs about 5.8 s even at the fastest speed, but the next line starts 4.0 s later.` | A line is too long for its gap (here the 0:12 line, made about twice as long). Nothing was charged. | Shorten the words, or move the next cue later. See [Timing tips](#timing-tips-for-a-guided-session). |
| `Error: The countdown before cue 7 runs to 0:49, past cue 7 at 0:49.` | A countdown's last number lands on (or after) the next cue. A countdown of 4 at 0:46 says its numbers at 0:46, 0:47, 0:48 and 0:49. | Use a smaller countdown, or move the next cue later. |
| `Error: The breathing before cue 15 runs to 2:22, past cue 15 at 2:20.` | The breathing rounds take longer than the gap before the next cue. | Use fewer rounds or shorter breaths, or move the next cue later. Each round is `in` + `hold` + `out` seconds. |
| `Error: Cue 14 at 1:46 runs to 2:34, past the end of the session ("length": "2:30").` | A cue doesn't finish before `length`. Here the breathing has 4 rounds instead of 3. | Make `length` longer, or move or shorten the cue. |
| `Error: Cue 11 (at 1:26): "countdown" must be a whole number from 1 to 10, without quotes.` | The countdown is too big for your `numbers` list, or is in quotes. | Use a smaller number, or add more number words to `numbers`. |
| `Error: Cue 14 (at 1:46): "breathe" "in" must be a whole number from 1 to 20, without quotes.` | A breathing time is in quotes, has a decimal point, or is out of range. The same message names `hold`, `out` or `rounds`. | Write whole seconds without quotes, like `"in": 4`. |
| `Error: Cue 3 (at 0:16): "every" must be a number of seconds from 0.5 to 5.` | The gap between countdown numbers is out of range. | Use a number like `1` or `2`, or leave `every` out. |
| `Error: Cue 3 (at 0:16) needs exactly one of "say", "countdown" or "breathe".` | A cue has none of the three, or two of them. | Split it into two cues, each with its own `at`. |
| `Error: Cue 4 (at 0:19) has no words to say.` | A `say` is empty, or has only a tag. | Put words after the tag: `"<excited> शुरू करें!"`. |
| `Error: "hold" in "say" can't be empty.` | A breathing word is missing. The same message names `breathe_in` or `breathe_out`. | Fill it in, even if you don't use holds. |
| `Error: "numbers" in "say" must be a list of number words, starting from one` | `numbers` isn't a list of words. | Copy it from [the template](#a-blank-template-to-start-from). |
| `Error: "speed" in session.json must be 0.8, 1.0 or 1.2` | `speed` is another number or in quotes. | Use one of the three, without quotes, or remove the line. |
| `Error: "language" in session.json must be a language code like "hi-IN".` | The language is written as a word. | Write `"hi-IN"`, `"en-IN"` and so on. |
| `Error: session.json has no cues.` | The `cues` list is empty. | Add at least one cue inside `[` and `]`. |
| `Error: 9e139841d4.wav is not 16-bit mono 24000 Hz. Delete ...clips and run again.` | A file in the `clips` folder was changed or replaced by hand. | Delete the `clips` folder inside your `--out` folder and run again. Those phrases are voiced again and paid for again. |
| `runs 0.4s into the next line` at the end of a line | Not an error. That line is still too long at the fastest speed, so it overlaps the next one. | Shorten the line or move the next cue later, then run again. Only the changed line is paid for. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice reads Hindi words like English | The cue is Hindi typed in English letters. | Write Hindi in Hindi script. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  A[session.json] --> B[Check every cue,<br/>turn countdowns and<br/>breathing into lines]
  B --> C[Timbre 3 voices<br/>each different phrase once]
  C --> D[Cut each clip<br/>to its speech]
  D --> E{Fits before<br/>the next line?}
  E -- no --> C
  E -- yes --> F[Place every line<br/>on its second]
  F --> G[session.wav]
  F --> H[cues.json<br/>and cues.vtt]
```

Reading it left to right:

1. **session.json** is your plan.
2. **Check every cue** and turn it into lines: a countdown of 3 becomes three lines a second apart. Every time and gap is checked before anything is paid for.
3. **Timbre 3 voices each different phrase once** ("तीन" once, however many countdowns use it).
4. **Cut each clip to its speech**, dropping the silence around it.
5. **Fits before the next line?** If not, the phrase is voiced once more, at the next faster speed (usually 1.2).
6. **Place every line on its second** on a silent track, giving **session.wav**, **cues.json** and **cues.vtt**.

## For developers: how the code works

Everything is in one file, [make_session.py](make_session.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. (REST means one request in, one finished audio file back.) It sends a request up to `TRIES` (4) times when the API answers with empty audio, a 429 or a 5xx, waiting 2, 4 and 6 s between tries; any other error stops at once. It also fixes the WAV header. `keep_sample()` in the block is used by other cookbooks, not this one. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the line's text, runs `make_session.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| Settings block (after the tags) | Every number you might tune, with a comment each. `RATE` is the one audio knob (24000; set 16000 for smaller files): it feeds `AUDIO`, the reader and the writer, and is part of each clip's cache key, so changing it voices every phrase again. Timing: `SECONDS_PER_CHAR`, `PAUSE_SECONDS`, `ESTIMATE_SLACK`, `SPEED_MARGIN`, `GUARD` (0.2 s of quiet before the next line), `EDGE` (0.03 s kept around each clip's speech). Cutting and loudness: `QUIET`, `SHORT_WORDS`, `REPEAT_GAP`, `LEVEL`, `VOICED`, `PEAK`. The voice, language and default speed are not in the code: they are `voice`, `language` and `speed` in `session.json`. |
| `to_seconds()`, `clock()`, `vtt_time()` | `"1:05"` to 65.0 seconds and back, and the `00:01:05.000` form captions use. |
| `spoken_seconds()`, `whole_number()` | The length estimate from the characters, and the range check behind every "must be a whole number" message. |
| `expand()` | One cue to its timed lines: a `say` is one line, a `countdown` one line per number, a `breathe` two or three lines per round. |
| `load_session()` | Reads `session.json`, expands every cue, and checks order, overlaps, the session length, and that no line's estimate (at `SECONDS_PER_CHAR`, at speed 1.2) runs more than `ESTIMATE_SLACK` past its gap. |
| `read_samples()`, `write_wav()`, `energies()` | Read and write 16-bit mono WAV at `RATE`, and the energy of each 10 ms window. Both expect 16-bit mono, so keep `AudioConfig` at its default encoding and change only `RATE`. |
| `voice_phrase()` | One Timbre request per text and speed, skipped when the same text, voice, language, speed and `RATE` is already in `clips/manifest.json`. |
| `trim()`, `level()` | Cut a clip to its speech, and set it to the same loudness as the others. |
| `fit_phrases()` | Voices every different phrase, measures it against its shortest gap, and if it doesn't fit, voices it once more, faster, and keeps the shorter take. |
| `build()` | Mixes every line onto a silent track at its exact sample, and writes `session.wav`, `cues.json` and `cues.vtt`. |
| `main()` | Runs the three steps and prints one line per spoken line. |

### The session format

The format is described for beginners in [the settings tables](#the-settings-at-the-top), and [session.json](session.json) is the full example. Times are absolute, not durations, so moving one cue never shifts the others. `expand()` turns the sample's 15 cues into 31 lines; each line's gap (`slot`) is the time to the next line, or to `length` for the last. The last line of a `breathe` block carries `block_end`, so the next cue can't start before the final breath out has finished. All validation runs before `TimbreClient()` is created.

To read cues from another format, such as a CSV or a spreadsheet, build the same dict in `load_session()` and keep the checks below the `cues` line. A simple two-column CSV (time, words) can only carry `say` cues; `countdown` and `breathe` need their own columns. `voice`, `language`, `length` and the `say` words must still come from somewhere: keep them in a small JSON file or add command-line options for them. Error messages use the input file's name, so they stay correct.

### Speech on the second

Timbre returns a clip with no timing data, a little quiet before the first sound and up to a second of quiet after the last. `trim()` finds the speech by energy in 10 ms windows, relative to the clip's own peak (below `QUIET`, about 24 dB under it, counts as quiet), and keeps `EDGE` on each side. `build()` then places the clip so its first sound falls on `at`:

```python
start = round(line["at"] * RATE) - int(EDGE * RATE)  # the EDGE of quiet goes just before the second
samples = clip["samples"][max(0, -start):]
start = max(0, start)
for j, s in enumerate(samples):
    track[start + j] += s
```

- Measured on the sample: the speech of all 31 lines starts within 0.02 s of its second.
- The track is a 32-bit array while mixing, so an overlap (a line that still runs over) adds up instead of wrapping round, then it is clipped to 16 bits once.
- A one- or two-word request can come back with the word said twice, about 1.5 s apart. For untagged lines of up to `SHORT_WORDS` words, `trim()` drops anything after `REPEAT_GAP` (0.8 s) of silence. Tagged lines are never cut like that: `<exhales>` leaves a real gap between the breath and the words.

### Fitting a line to its gap

```python
room = slot - GUARD
if len(samples) / RATE > room and (base or 1.0) < SPEEDS[-1]:
    need = (base or 1.0) * len(samples) / RATE / room * SPEED_MARGIN
    faster = next((s for s in SPEEDS if s >= need), SPEEDS[-1])
    new_path, chars, client = voice_phrase(client, manifest, clips, text, session, faster)
    billable += chars  # the faster take is billed too
    new = level(trim(read_samples(new_path), short))
    if len(new) < len(samples):
        path, samples, speed = new_path, new, faster
```

- A phrase used in several places is fitted to its **shortest** gap, and that take is used everywhere.
- Takes vary: the 0:12 line of the sample came out at 3.89 s in one run and 3.7 s in another, with 3.80 s of room. The code compares the two takes and keeps the shorter one; the faster take is billed either way.
- The estimate in `load_session()` (`SECONDS_PER_CHAR` 0.08 s per character, tags free, `<pauses>` `PAUSE_SECONDS`) stops a line before any request only when it runs more than `ESTIMATE_SLACK` (0.5 s) past its gap at the fastest speed, so nothing is paid for a hopeless plan. Anything closer is voiced, and the real check is the measured clip. `SPEED_MARGIN` (1.03) asks for a little more speed than the exact ratio, since a new take's length varies.

### Clips made once

`out/<session>/clips/manifest.json` maps each clip file (a short hash of text, voice, language, speed and `RATE`) to what was voiced. Re-runs voice only new or changed phrases, and every phrase is voiced once however often it is said. Trimming, levelling and placing are recomputed on every run, so changing `LEVEL` is free. Changing `GUARD` or `EDGE` changes each line's measured room, so a tight line can need a new faster take, which is billed. The `clip` in `cues.json` is that raw Timbre take; `session.wav` has it trimmed and levelled. `cues.json` also has `time`, `kind`, `spoken` (with tags), `speed` and `overruns_by` per line; `session.wav` is exactly `length` long unless the last line runs past it.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--session` | `session.json` | The session file |
| `--out` | `out/session` | The folder to save the session in |

Defaults are found next to the script, so it runs from any folder.

## Health and safety

- **Have every session checked by a qualified trainer or yoga teacher** before it reaches members. The program says exactly what is written, at the times written, and doesn't judge whether an exercise or a breath hold suits a beginner.
- **Keep breath holds gentle.** Long holds are not right for everyone, for example during pregnancy or with heart or blood-pressure conditions. Say in the app that members should stop if they feel dizzy, and should ask a doctor first if they have a condition.
- **No member's voice or data is involved.** The program only voices your text. The coach is a Timbre 3 voice, not a real person, and the studio and trainer in the sample are made up.

## Cost

Gnani Timbre 3 text to speech costs **₹18 per 10,000 characters (₹1.80 per 1,000)**, and audio tags count as characters (angle brackets included). The sample session is 532 characters of different phrases; so a real run costs about ₹0.96 for 2.5 minutes of session. If one line needs a second, faster take to fit its gap, that line is billed again (37 characters in the sample). Repeated words are free after the first time: the 9 countdown numbers and 9 breathing cues cost only 6 phrases. Silence costs nothing, so a 20-minute meditation with a cue every minute and breathing words reused might be around 1,500 characters, about ₹2.70. You pay once per session, not each time a member plays it, and re-running with nothing changed costs nothing. [Step 4](#step-4-test-it-for-free) tells you the count for your own session before you spend anything.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 3 Dec 2026 with `timbre-v3.0`, Python 3.14. The coach is a Timbre 3 voice, and the studio and its routine are made up.

## Next steps

Other Timbre cookbooks that build on this one:

- **SRT to timed voiceover**, to fit narration into the time slots of a video's subtitles
- **Training modules for frontline staff**, to narrate a slide deck for staff training
- **Smart-home announcements in Indian languages**, to play spoken reminders at set times through a home speaker

## FAQ

- **How much does it cost?** The 2.5-minute sample costs about ₹0.96 (532 characters). Gnani Timbre 3 charges ₹18 per 10,000 characters; silence and repeated words are free.
- **Do I need to code?** No. You write the cues and their times in `session.json` with a text editor and paste the commands.
- **How exact is the timing?** Each line's speech starts within a few hundredths of a second of its time. The program cuts the silence Timbre 3 puts before the first word and places the speech itself on the second.
- **What if a line is too long for its gap?** It is voiced once more, faster (usually at speed 1.2). If the program's estimate says it would still run more than half a second over, it stops before you pay and names the line.
- **What are the limits?** Speed 0.8, 1.0 or 1.2, countdowns up to the length of your `numbers` list (10 in the sample), breaths of 1 to 20 seconds, the 13 audio tags, and a 16-bit mono 24 kHz WAV out. The full list is in [What are the limits?](#what-are-the-limits)
- **Which languages work?** Hindi in Hindi script is tested. English and other Indian languages should work with their own number and breathing words, but are not tested.

<details>
<summary><strong>Full script</strong> (the whole of make_session.py, for reading on the web)</summary>

```python make_session.py
"""Voice a guided workout or meditation session with Timbre 3, with every cue, countdown and breath starting on its exact second.

Run it on the sample session:
    python3 make_session.py --session session.json --out out/session
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import wave
from array import array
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
TAG_RE = re.compile(r"<([^<>\n]+)>")
TIME_RE = re.compile(r"^(\d+):([0-5]\d(?:\.\d+)?)$")

# ---------------------------------------------------------------------------
# Settings. The voice, language and default speed are in session.json, not here.
# ---------------------------------------------------------------------------

# The one audio setting to change: 24 kHz is clear speech, and small enough for a phone app to ship
# many sessions. Use 16000 for smaller files. Clips are cached per rate, so a change voices them again.
# The output is always 16-bit mono WAV: read_samples() and write_wav() expect it.
RATE = 24000
AUDIO = AudioConfig(sample_rate=RATE)

# Timing
SECONDS_PER_CHAR = 0.08  # Hindi speech, about; used to catch a cue that can't fit before anything is paid
PAUSE_SECONDS = 0.5  # what one <pauses> adds to that estimate
ESTIMATE_SLACK = 0.5  # stop before paying only if the estimate runs this many seconds past the gap
SPEED_MARGIN = 1.03  # a faster take must be 3% faster than the exact ratio, since takes vary in length
GUARD = 0.2  # seconds of quiet a cue leaves before the next one starts
EDGE = 0.03  # seconds of quiet kept before and after the speech, so no sound is clipped

# Cutting and loudness
QUIET = 0.004  # a 10 ms window below this share of the clip's peak energy is quiet (about 24 dB below)
SHORT_WORDS = 2  # untagged lines of up to this many words get the REPEAT_GAP cut (see trim)
REPEAT_GAP = 0.8  # in those short lines, speech after this much silence is dropped
LEVEL = 3500  # every cue is set to the same loudness, so a countdown is as clear as a long instruction
VOICED = 0.1  # windows above this share of the peak energy count as speech when measuring loudness
PEAK = 30000  # no sample goes above this after levelling (16-bit audio tops out at 32767)


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


# ---------------------------------------------------------------------------
# Reading the session: every cue becomes one or more timed lines
# ---------------------------------------------------------------------------

def to_seconds(value, where: str) -> float:
    """'1:05' or '0:12.5' -> seconds."""
    match = TIME_RE.match(value.strip()) if isinstance(value, str) else None
    if not match:
        raise ValueError(f'{where}: "at" must be a time in minutes and seconds, like "1:05" or "0:12.5", '
                         f"not {value!r}.")
    return int(match[1]) * 60 + float(match[2])


def clock(seconds: float) -> str:
    """75.0 -> '1:15', 75.5 -> '1:15.5'."""
    m, s = divmod(round(seconds, 1), 60)
    return f"{int(m)}:{int(s):02d}" + (f".{round(s % 1 * 10)}" if s % 1 else "")


def spoken_seconds(text: str) -> float:
    """A rough length of the speech, from the characters (tags take no time, except <pauses>)."""
    words = TAG_RE.sub("", text)
    return len(" ".join(words.split())) * SECONDS_PER_CHAR + text.count("<pauses>") * PAUSE_SECONDS


def whole_number(value, low: int, high: int, what: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{what} must be a whole number from {low} to {high}, without quotes.")
    return value


def expand(cue: dict, n: int, at: float, say: dict) -> list[dict]:
    """One cue from the file -> the lines it speaks, each with its own start time."""
    kinds = [k for k in ("say", "countdown", "breathe") if k in cue]
    if len(kinds) != 1:
        raise ValueError(f'Cue {n} (at {clock(at)}) needs exactly one of "say", "countdown" or "breathe".')
    kind = kinds[0]
    if kind == "say":
        text = cue["say"]
        if not isinstance(text, str) or not TAG_RE.sub("", text).strip():
            raise ValueError(f'Cue {n} (at {clock(at)}) has no words to say.')
        return [{"at": at, "kind": "say", "text": text.strip()}]
    if kind == "countdown":
        numbers = say["numbers"]
        count = whole_number(cue["countdown"], 1, len(numbers), f'Cue {n} (at {clock(at)}): "countdown"')
        every = cue.get("every", 1)
        if isinstance(every, bool) or not isinstance(every, (int, float)) or not 0.5 <= every <= 5:
            raise ValueError(f'Cue {n} (at {clock(at)}): "every" must be a number of seconds from 0.5 to 5.')
        return [{"at": at + i * every, "kind": "countdown", "text": numbers[count - 1 - i]} for i in range(count)]
    b = cue["breathe"]
    where = f'Cue {n} (at {clock(at)}): "breathe"'
    breath_in = whole_number(b["in"], 1, 20, f'{where} "in"')
    hold = whole_number(b.get("hold", 0), 0, 20, f'{where} "hold"')
    breath_out = whole_number(b["out"], 1, 20, f'{where} "out"')
    rounds = whole_number(b.get("rounds", 1), 1, 20, f'{where} "rounds"')
    lines, t = [], at
    for _ in range(rounds):
        lines.append({"at": t, "kind": "breathe", "text": say["breathe_in"]})
        if hold:
            lines.append({"at": t + breath_in, "kind": "breathe", "text": say["hold"]})
        lines.append({"at": t + breath_in + hold, "kind": "breathe", "text": say["breathe_out"]})
        t += breath_in + hold + breath_out
    lines[-1]["block_end"] = t  # the breathing needs the whole last "out", not just the words
    return lines


def load_session(path: Path) -> dict:
    """Read session.json, expand it into timed lines and check everything before the first paid request."""
    session = json.loads(path.read_text(encoding="utf-8-sig"))  # -sig: Notepad can add a BOM
    check_voice(session["voice"], "voice")
    if not isinstance(session["language"], str) or not re.match(r"^[a-z]{2}-[A-Z]{2}$", session["language"]):
        raise ValueError(f'"language" in {path.name} must be a language code like "hi-IN".')
    length = to_seconds(session["length"], f'"length" in {path.name}')
    speed = session.get("speed")
    if speed is not None and (isinstance(speed, bool) or not isinstance(speed, (int, float))
                              or speed not in SPEEDS):
        raise ValueError(f'"speed" in {path.name} must be 0.8, 1.0 or 1.2, without quotes, '
                         "or left out for normal speed.")
    say = session["say"]
    if not isinstance(say["numbers"], list) or not say["numbers"] or \
            not all(isinstance(x, str) and x.strip() for x in say["numbers"]):
        raise ValueError(f'"numbers" in "say" must be a list of number words, starting from one, like ["एक", "दो"].')
    for key in ("breathe_in", "hold", "breathe_out"):
        if not isinstance(say[key], str) or not TAG_RE.sub("", say[key]).strip():
            raise ValueError(f'"{key}" in "say" can\'t be empty.')
    cues = session["cues"]
    if not isinstance(cues, list) or not cues:
        raise ValueError(f"{path.name} has no cues.")

    lines, previous = [], None
    for n, cue in enumerate(cues, start=1):
        at = to_seconds(cue["at"], f"Cue {n}")
        if previous is not None and at <= previous:
            raise ValueError(f"Cue {n} at {clock(at)} is not after the cue above it at {clock(previous)}. "
                             "List the cues in time order, each at a different time.")
        new = expand(cue, n, at, say)
        last = new[-1].get("block_end", new[-1]["at"])
        if lines and lines[-1].get("block_end", 0) > at:
            raise ValueError(f"The breathing before cue {n} runs to {clock(lines[-1]['block_end'])}, "
                             f"past cue {n} at {clock(at)}. Use fewer rounds or move cue {n} later.")
        if lines and lines[-1]["kind"] == "countdown" and lines[-1]["at"] >= at:
            raise ValueError(f"The countdown before cue {n} runs to {clock(lines[-1]['at'])}, "
                             f"past cue {n} at {clock(at)}. Move cue {n} later.")
        if (last > length) if "block_end" in new[-1] else (last >= length):
            raise ValueError(f"Cue {n} at {clock(at)} runs to {clock(last)}, past the end of the session "
                             f'("length": "{session["length"]}"). Make "length" longer.')
        lines += new
        previous = at

    for i, line in enumerate(lines):
        check_tags(line["text"])
        # Always > 0: the order, countdown, breathing and length checks above rule out two lines at once.
        line["slot"] = (lines[i + 1]["at"] if i + 1 < len(lines) else length) - line["at"]
        need = spoken_seconds(line["text"]) / SPEEDS[-1]
        if need > line["slot"] + ESTIMATE_SLACK:
            raise ValueError(f"The line at {clock(line['at'])} ({TAG_RE.sub('', line['text']).strip()[:40]!r}) "
                             f"needs about {need:.1f} s even at the fastest speed, but the next line starts "
                             f"{line['slot']:.1f} s later. Shorten the words or move the next cue later.")
    session["lines"], session["length_s"] = lines, length
    return session


# ---------------------------------------------------------------------------
# Audio: cut each clip to its speech, so the speech (not the clip) starts on time
# ---------------------------------------------------------------------------

def read_samples(path: Path) -> array:
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1 or w.getframerate() != RATE:
            raise ValueError(f"{path.name} is not 16-bit mono {RATE} Hz. Delete {path.parent} and run again.")
        frames = w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames[:len(frames) - len(frames) % 2])
    return samples


def write_wav(path: Path, samples: array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples.tobytes())


def energies(samples: array) -> list[float]:
    win = RATE // 100  # 10 ms windows
    return [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]


def trim(samples: array, short: bool) -> array:
    """Keep just the speech, with EDGE of quiet on each side.

    Timbre puts some silence before the first word, so a clip placed at 0:16 would be heard a
    little after 0:16. Cutting it makes the first sound land on the second. A one- or two-word
    request (a countdown number, "रोकिए") can also come back with the words said twice, about
    1.5 s apart, so for those (short=True) speech after REPEAT_GAP of silence is dropped. Other
    lines keep everything: an <exhales> or <sigh> leaves a real gap before the words.
    "Quiet" is relative to the clip's own loudest moment.
    """
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples
    floor = max(energy) * QUIET
    loud = [k for k, e in enumerate(energy) if e > floor]
    end = loud[-1]
    if short:
        end = loud[0]
        for k in loud[1:]:
            if k - end > REPEAT_GAP * 100:
                break
            end = k
    win, keep = RATE // 100, int(EDGE * RATE)
    return samples[max(0, loud[0] * win - keep):min(len(samples), (end + 1) * win + keep)]


def level(samples: array) -> array:
    """Scale to LEVEL, measured on the voiced part only, without clipping."""
    energy = energies(samples)
    if not energy or max(energy) == 0:
        return samples
    voiced = [e for e in energy if e > max(energy) * VOICED]
    gain = LEVEL / (sum(voiced) / len(voiced)) ** 0.5
    gain = min(gain, PEAK / (max(abs(s) for s in samples) or 1))
    return array("h", (max(-32767, min(32767, int(s * gain))) for s in samples))


# ---------------------------------------------------------------------------
# Timbre: one request per different phrase, reused wherever it is said again
# ---------------------------------------------------------------------------

def voice_phrase(client: TimbreClient | None, manifest: dict, clips: Path, text: str, session: dict,
                 speed: float | None) -> tuple[Path, int, TimbreClient | None]:
    """The clip for this text at this speed. Returns (file, billable characters, client)."""
    entry = {"text": text, "voice": session["voice"], "language": session["language"], "speed": speed,
             "rate": RATE}  # a new RATE, voice, language or speed is a new clip
    name = hashlib.sha1(json.dumps(entry, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:10] + ".wav"
    path = clips / name
    if manifest.get(name) == entry and path.exists():
        return path, 0, client  # voiced on an earlier run: free
    client = client or TimbreClient()
    client.synthesize(text, voice=session["voice"], model=MODEL, language=session["language"], speed=speed,
                      audio_config=AUDIO, output_file=path)
    manifest[name] = entry
    return path, len(text), client


def fit_phrases(session: dict, out: Path) -> tuple[dict, int]:
    """Voice every different phrase once; if it is too long for its shortest gap, voice it once more, faster."""
    clips, base = out / "clips", session.get("speed")
    manifest_path = clips / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    slots: dict[str, float] = {}
    for line in session["lines"]:
        slots[line["text"]] = min(slots.get(line["text"], 1e9), line["slot"])
    phrases, billable, client = {}, 0, None
    try:
        for text, slot in slots.items():
            # A tag like <exhales> is a sound with a gap after it, so a tagged line is never cut short.
            short = len(text.split()) <= SHORT_WORDS and not TAG_RE.search(text)
            path, chars, client = voice_phrase(client, manifest, clips, text, session, base)
            billable += chars
            samples, speed = level(trim(read_samples(path), short)), base
            room = slot - GUARD
            if len(samples) / RATE > room and (base or 1.0) < SPEEDS[-1]:
                need = (base or 1.0) * len(samples) / RATE / room * SPEED_MARGIN
                faster = next((s for s in SPEEDS if s >= need), SPEEDS[-1])
                new_path, chars, client = voice_phrase(client, manifest, clips, text, session, faster)
                billable += chars  # the faster take is billed too
                new = level(trim(read_samples(new_path), short))
                # Every take varies a little, so a slightly faster one isn't always shorter: keep the shorter.
                if len(new) < len(samples):
                    path, samples, speed = new_path, new, faster
            phrases[text] = {"samples": samples, "speed": speed or 1.0, "file": f"clips/{path.name}"}
    finally:  # keep what was voiced, so a re-run after an error doesn't pay again
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return phrases, billable


# ---------------------------------------------------------------------------
# The timeline: silence for the whole session, each line placed at its sample
# ---------------------------------------------------------------------------

def vtt_time(seconds: float) -> str:
    m, s = divmod(seconds, 60)
    return f"{int(m // 60):02d}:{int(m % 60):02d}:{s:06.3f}"


def build(session: dict, phrases: dict, out: Path) -> list[dict]:
    lines = session["lines"]
    ends = [line["at"] + len(phrases[line["text"]]["samples"]) / RATE - EDGE for line in lines]
    total = max(session["length_s"], max(ends) + EDGE)
    track = array("i", bytes(4 * int(total * RATE + 1)))  # 32-bit while mixing, so an overlap can't wrap round
    sheet = []
    for i, line in enumerate(lines):
        clip = phrases[line["text"]]
        start = round(line["at"] * RATE) - int(EDGE * RATE)  # the EDGE of quiet goes just before the second
        samples = clip["samples"][max(0, -start):]
        start = max(0, start)
        for j, s in enumerate(samples):
            track[start + j] += s
        over = ends[i] - (line["at"] + line["slot"])
        sheet.append({"n": i + 1, "at": round(line["at"], 2), "time": clock(line["at"]), "kind": line["kind"],
                      "text": " ".join(TAG_RE.sub("", line["text"]).split()), "spoken": line["text"],
                      "speech_ends": round(ends[i], 2), "next_at": round(line["at"] + line["slot"], 2),
                      "speed": clip["speed"], "clip": clip["file"], "overruns_by": round(max(0.0, over), 2)})
    mixed = array("h", (max(-32767, min(32767, s)) for s in track))
    write_wav(out / "session.wav", mixed)

    cue_file = {"title": session.get("title", ""), "voice": session["voice"], "language": session["language"],
                "length": round(total, 2), "audio": "session.wav",
                "note": "Times are seconds from the start of session.wav. Each line's speech starts at 'at'.",
                "cues": sheet}
    (out / "cues.json").write_text(json.dumps(cue_file, ensure_ascii=False, indent=2), encoding="utf-8")
    vtt = ["WEBVTT", ""]
    for c in sheet:  # on-screen text for a video player, shown until the next line starts
        vtt += [f"{vtt_time(c['at'])} --> {vtt_time(max(c['next_at'], c['speech_ends']))}", c["text"], ""]
    (out / "cues.vtt").write_text("\n".join(vtt), encoding="utf-8")
    return sheet


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--session", type=Path, default=HERE / "session.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/session")
    args = parser.parse_args()

    session = load_session(args.session)
    phrases, billable = fit_phrases(session, args.out)
    sheet = build(session, phrases, args.out)
    for c in sheet:
        flag = f"  runs {c['overruns_by']:.1f}s into the next line" if c["overruns_by"] else ""
        speed = f"x{c['speed']:<4}" if c["speed"] != 1.0 else "     "
        print(f"  {c['time']:>6}  {c['kind']:<9} {c['speech_ends'] - c['at']:>4.1f}s {speed} {c['text'][:44]}{flag}")
    try:
        shown = os.path.relpath(args.out)  # short and readable when the folder is under this one
    except ValueError:  # on another drive (Windows)
        shown = str(args.out)
    if shown.startswith(".."):
        shown = str(args.out)
    overruns = sum(1 for c in sheet if c["overruns_by"])
    length = clock(json.loads((args.out / "cues.json").read_text(encoding="utf-8"))["length"])
    print(f"Saved session.wav ({length}), cues.json and cues.vtt to {shown}. {len(sheet)} lines from "
          f"{len(phrases)} different phrases, {overruns} overrun(s). Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
```

</details>
