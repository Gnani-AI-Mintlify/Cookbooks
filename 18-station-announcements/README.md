# Railway and bus station announcements from a live feed

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a list of train updates into ready-to-play station announcements in Hindi, English and the local language, each starting with a chime, plus a plan of when to play each one.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the 39-second announcement for the Karnataka Express arriving on platform 5: a chime, then Hindi, English and Kannada. It comes from the first train in [train_status.json](train_status.json).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹2.60 to run the sample (1,399 characters, plus a little Evon) |
| **Difficulty** | Beginner, no coding needed. You only edit small settings files. |
| **Language of the sample** | Hindi, English and Kannada, each in its own script. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing extra to make the announcements. To play them on loudspeakers, a computer connected to the station's sound system ([see the sketch](#hook-it-to-your-live-feed), not tested). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Hook it to your live feed](#hook-it-to-your-live-feed)
9. [Before it goes on air](#before-it-goes-on-air)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

A railway station gets a fresh list of train updates every minute: this train is arriving, that one is late, another has moved platform. Recording each announcement by hand doesn't keep up. This program does it for you.

**You give it two small text files:**

| File | What's in it | Example |
|---|---|---|
| **The train updates** (the "live feed") | Which trains are arriving, late, cancelled or on a new platform, with their numbers, names and times. | Train **12628**, Karnataka Express, **arriving** on platform **5** at **14:30** |
| **The station settings** | The languages to announce in and in what order, which voice reads each language, a short opening line per language, and the English wording for each kind of announcement. | Hindi, then English, then Kannada |

**For each train, it:**

1. Fills in the English wording, like "Train number 1 2 6 2 8, Karnataka Express, ... is arriving on platform number 5."
2. Asks **Evon** (Gnani's AI writing model) to write the same announcement in Hindi and Kannada. The program then **checks that every number** (platform, time, train number) is the same as in the English, and that the words next to each number fit it, so the new platform and the old one haven't changed places. If a check fails or can't tell, that language is left out rather than announcing a wrong platform.
3. Sends each piece of text to Gnani's text-to-speech service (called **Timbre 3**), which turns it into spoken audio.
4. Joins a chime and the three languages into one audio file per train.
5. Writes a play plan that says at what time each announcement should play on the loudspeakers.

**You get:**

| You get | What it is |
|---|---|
| **One announcement per train** | An audio file: chime, then each language's opening line and announcement. |
| **A play plan** (`schedule.json`) | The time each announcement should play in the next hour, and anything a person should check. |
| **The translations** (`translations.json`) | The Hindi and Kannada text Evon wrote, so you can check it and reuse it. |

**Every spoken piece is saved and reused.** The opening lines are paid for once. If you run it again on the next update, anything already spoken costs nothing.

You don't have to use Evon. You can give it translations you've written or checked yourself instead ([how](#use-your-own-translations-instead-of-evon)).

## Which languages does this work with?

**Why Hindi, English and Kannada?** Indian railway stations usually announce in Hindi, English and the state's own language. The sample station is KSR Bengaluru in Karnataka, so the local language is Kannada.

**How the languages are made:**

| Language | Where the words come from | Script |
|---|---|---|
| **English** (`en-IN`) | Straight from the English wording in [station.json](station.json). Always correct, because nothing is translated. | English letters |
| **Hindi** (`hi-IN`) and **Kannada** (`kn-IN`) | Evon rewrites the English in the standard station wording for that language. Or you give your own translations. | Each language's own script: Hindi in देवनागरी, Kannada in ಕನ್ನಡ |
| **The opening lines** | Written by people, once, in [station.json](station.json). Never by Evon. | Each language's own script |

**Why each language in its own script?** The voice reads exactly what is written. A Hindi or Kannada line written in its own script tells the voice exactly how each word should sound. The same words typed in English letters can be read in more than one way. That's why the opening lines in [station.json](station.json) and the translations are written in Hindi and Kannada script, and why Evon is told to write train and station names in that script too.

**What was tested, and what wasn't:**

| Language | Code | Tested? |
|---|---|---|
| Hindi | `hi-IN` | **Yes**, in the sample |
| English (Indian) | `en-IN` | **Yes**, in the sample |
| Kannada | `kn-IN` | **Yes**, in the sample |
| Tamil, Telugu, Malayalam, Marathi, Bengali, Gujarati, Punjabi | `ta-IN`, `te-IN`, `ml-IN`, `mr-IN`, `bn-IN`, `gu-IN`, `pa-IN` | **Not tested.** The program knows these names and can ask Evon for them. Have a native speaker check the first results. |

For any other language code, the program can't ask Evon and stops with `Missing field` ([fix](#if-something-goes-wrong)).

**What you write yourself:**

| What you write | In which language | Example |
|---|---|---|
| Train details in [train_status.json](train_status.json) | English letters | `"train_name": "Karnataka Express"` |
| The wording (`templates`) in [station.json](station.json) | English | `"... is arriving on platform number {platform}."` |
| The opening lines (`intro`) in [station.json](station.json) | Each language, in its own script | `"hi-IN": "<slow> यात्रीगण कृपया ध्यान दें।"` |
| The words that show which number is which (`number_words`) | Each language except English, in its own script | `"old_platform": ["# नहीं", "# के बजाय"]` |
| The words for "train number" (`train_number_words`) | Each language except English, in its own script | `"kn-IN": "ರೈಲು ಸಂಖ್ಯೆ"` |

> **Tip: typing in Hindi or Kannada script without that keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the keyboard built into Windows, Mac or your phone. You type the sounds in English letters and it turns them into the right script as you go.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_announcements.py](make_announcements.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [train_status.json](train_status.json) | **The train updates** (the "live feed"). Three sample trains at KSR Bengaluru at 14:20. | Only to announce your own trains ([how](#change-the-train-updates)) |
| [station.json](station.json) | **The station settings:** languages, voices, opening lines, English wording and when to play each kind of announcement. | Only for your own station ([how](#set-up-your-own-station)) |
| [sample_translations.json](sample_translations.json) | **Hindi and Kannada versions** of the three sample announcements, checked by eye. Lets you run without Evon. | Only if you write your own translations ([how](#use-your-own-translations-instead-of-evon)) |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What a finished announcement sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your announcements, the play plan and the saved pieces of audio go here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and Evon, and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **The same key works for Evon.**

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`18-station-announcements`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

No quotes and no spaces. **Leave the `LLM_BASE_URL` and `LLM_MODEL` lines as they are:** they point at Evon, which uses the same key. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

**Where to type this:** the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** The free test can't pretend to be Evon, so it uses the ready-made translations in [sample_translations.json](sample_translations.json) instead. It tells you how many characters a real run would bill.

**Windows:**

```powershell
python dry_run.py make_announcements.py --translations sample_translations.json --out out/test_announcements
```

**Mac:**

```bash
python3 dry_run.py make_announcements.py --translations sample_translations.json --out out/test_announcements
```

**You should see** one line per train, the play plan, then a summary:

```text
  12628 arriving          44.0 s  ok
  12658 delayed           58.0 s  ok
  16526 platform_change   51.7 s  ok
  14:20:00  16526_platform_change.wav
  14:20:56  12628_arriving.wav
  ...
  15:20:00  12658_delayed.wav
Saved 3 announcements and a 11-play schedule to out\test_announcements. Phrases: 12 rendered, 6 from cache. Evon: 0 calls, 0 tokens. Billable characters: 1399
[dry run] 12 request(s), 1399 billable characters
```

The files in `out/test_announcements` are just a chime and beeps, because nothing was really sent. That's expected. If you run the free test a second time, it says `12 from cache ... Billable characters: 0` instead, because the beeps were saved and reused. You can delete the `out` folder afterwards.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**5a. With Evon writing the Hindi and Kannada:**

**Windows:**

```powershell
python make_announcements.py
```

**Mac:**

```bash
python3 make_announcements.py
```

This takes about a minute and costs about ₹2.60. **You should see** one line per train, then the time each announcement should play:

```text
  12628 arriving          41.1 s  ok
  12658 delayed           55.4 s  ok
  16526 platform_change   45.9 s  ok
  14:20:00  16526_platform_change.wav
  14:20:50  12628_arriving.wav
  14:21:37  12658_delayed.wav
  14:28:00  12628_arriving.wav
  ...
  15:20:00  12658_delayed.wav
Saved 3 announcements and a 11-play schedule to out/announcements. Phrases: 12 rendered, 6 from cache. Evon: 6 calls, 1409 tokens. Billable characters: 1399
```

| You see | What it means |
|---|---|
| `ok` | All three languages made it in. |
| `kn-IN skipped: numbers changed in translation, needs review` | A language was left out, and why. Check it ([how](#if-something-goes-wrong)). |
| `6 from cache` | The opening lines, spoken once and reused for the second and third train. |
| `14:20:56  12628_arriving.wav` | At 14:20:56, play this file. |

**5b. Or without Evon,** using the checked translations instead. Nothing is sent to Evon:

**Windows:**

```powershell
python make_announcements.py --translations sample_translations.json
```

**Mac:**

```bash
python3 make_announcements.py --translations sample_translations.json
```

### Step 6: Run it again (free)

**Where to type this:** the same terminal, with `(.venv)` at the start of the line.

Run the same command a second time:

**Windows:**

```powershell
python make_announcements.py
```

**Mac:**

```bash
python3 make_announcements.py
```

Nothing has changed in the train updates, so nothing new is spoken or translated. **You should see** the last line now end like this:

```text
Phrases: 0 rendered, 18 from cache. Evon: 0 calls, 0 tokens. Billable characters: 0
```

This is how it works at a real station: run it on every new update, and **you only pay for what changed**.

### Step 7: Listen to your result

Open the `out` folder inside this folder, then the `announcements` folder. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **12628_arriving.wav**, **12658_delayed.wav**, **16526_platform_change.wav** | One announcement per train. | Double-click to play. The first should sound like [sample.mp3](sample.mp3). |
| **schedule.json** | The play plan. | Open it in Notepad or TextEdit. Each entry under `plays` has a time (`play_at`) and the file to play. Anything under `needs_review` had a language left out and should be checked by a person. |
| **translations.json** | The Hindi and Kannada text Evon wrote. Saved as soon as each one arrives, so you never pay for the same translation twice. (Not made when you use `--translations`.) | Have a native speaker check it ([why](#before-it-goes-on-air)). |
| **phrase_cache** (folder) | Every spoken piece, saved so it's never paid for again. | Leave it alone. |

## Make it your own

All the files you edit are **JSON** files: plain text with a strict shape of quotes, commas and brackets. Open them in Notepad, TextEdit or VS Code.

> **Keep the shape exactly.** Every name and text goes in "double quotes". Put a comma between items, but **not** after the last one in a list or block. A missing comma or quote stops the program with an `Expecting ...` message before anything is charged ([fix](#if-something-goes-wrong)).
>
> **In TextEdit (Mac), first choose Format > Make Plain Text**, or the file can't be read.

### Change the train updates

Open [train_status.json](train_status.json). It looks like this:

```json
{
  "station": "SBC",
  "as_of": "2026-11-23T14:20:00+05:30",
  "trains": [
    {"train_no": "12628", "train_name": "Karnataka Express", "from": "New Delhi", "to": "KSR Bengaluru",
     "event": "arriving", "platform": "5", "expected": "14:30"},
    {"train_no": "12658", "train_name": "Bengaluru Mail", "from": "Chennai Central", "to": "KSR Bengaluru",
     "event": "delayed", "scheduled": "14:45", "expected": "15:25", "delay_min": 40},
    {"train_no": "16526", "train_name": "Island Express", "from": "KSR Bengaluru", "to": "Kanniyakumari",
     "event": "platform_change", "platform": "7", "old_platform": "3", "expected": "14:50"}
  ]
}
```

#### The fields for the whole update

| Field | What it means | Rules |
|---|---|---|
| `station` | A short code for the station. | Just a label. |
| `as_of` | The date and time of this update. The play plan starts from this moment. | Written like `2026-11-23T14:20:00+05:30` (date, `T`, time, then `+05:30` for India). |
| `trains` | The list of trains. | Each train is one `{...}` block, with a comma between blocks. |

#### The fields for each train

| Field | What it means | Rules |
|---|---|---|
| `train_no` | The train number. | Read **digit by digit** ("one two six two eight"), the way passengers hear it at Indian stations. |
| `train_name`, `from`, `to` | The train's name and its start and end stations. | Read out as written. Every train needs all three. |
| `event` | What's happening. | One of `arriving`, `delayed`, `platform_change` or `cancelled` (or a new one you add to [station.json](station.json)). |
| `platform`, `old_platform`, `expected`, `scheduled`, `delay_min` | The details the announcement needs. | Depends on the event (next table). Times are 24-hour clock, like `15:25`. |

**Which details each event needs** (with the sample wording and play rules):

| Event | It needs | Example |
|---|---|---|
| `arriving` | `platform` and `expected` (it plays 10 and 2 minutes before `expected`) | `"event": "arriving", "platform": "5", "expected": "14:30"` |
| `delayed` | `delay_min` and `expected` | `"event": "delayed", "delay_min": 40, "expected": "15:25"` |
| `platform_change` | `platform` and `old_platform`. Add `expected` so it stops repeating once the train leaves. | `"event": "platform_change", "platform": "7", "old_platform": "3", "expected": "14:50"` |
| `cancelled` | `scheduled` | `"event": "cancelled", "scheduled": "16:10"` |

#### Example: what one train becomes

The left side is the first train in [train_status.json](train_status.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{"train_no": "12628",                   -> spoken as "1 2 6 2 8"
 "train_name": "Karnataka Express",     -> spoken as written
 "from": "New Delhi",                   -> spoken as written
 "to": "KSR Bengaluru",                 -> spoken as written
 "event": "arriving",                   -> uses the "arriving" wording and play rule
 "platform": "5",                       -> fills {platform} in the wording
 "expected": "14:30"}                   -> plays at 14:20 and 14:28 (10 and 2 minutes before)
```

English result: *Train number 1 2 6 2 8, Karnataka Express, from New Delhi to KSR Bengaluru, is arriving on platform number 5.* Hindi and Kannada are made from that.

#### A blank template to start from

Copy this block into the `trains` list (with a comma after the block before it) and replace each value:

```json
{"train_no": "12345", "train_name": "Your Express", "from": "Start Station", "to": "End Station",
 "event": "cancelled", "scheduled": "16:10"}
```

#### Run your own file

To keep the sample and use a new file instead, save your updates as, say, `my_trains.json` in this folder and run:

**Windows:**

```powershell
python make_announcements.py --feed my_trains.json
```

**Mac:**

```bash
python3 make_announcements.py --feed my_trains.json
```

To test your file for free first, put `dry_run.py` before `make_announcements.py`, the same way as in [Step 4](#step-4-test-it-for-free). The sample translations only cover the sample trains, so for your own trains the free test plays English only and says `hi-IN skipped: no translation` and `kn-IN skipped: no translation`. That's expected:

**Windows:**

```powershell
python dry_run.py make_announcements.py --feed my_trains.json --translations sample_translations.json --out out/test_my_trains
```

**Mac:**

```bash
python3 dry_run.py make_announcements.py --feed my_trains.json --translations sample_translations.json --out out/test_my_trains
```

### Set up your own station

Open [station.json](station.json). This is what a station manager signs off on:

```json
{
  "name": "KSR Bengaluru",
  "order": ["hi-IN", "en-IN", "kn-IN"],
  "voices": {"hi-IN": "Shivani", "en-IN": "Shivani", "kn-IN": "Lakshmi"},
  "intro": {
    "hi-IN": "<slow> यात्रीगण कृपया ध्यान दें।",
    "en-IN": "<slow> May I have your attention, please.",
    "kn-IN": "<slow> ಪ್ರಯಾಣಿಕರೇ ದಯವಿಟ್ಟು ಗಮನಿಸಿ."
  },
  "train_number_words": {"hi-IN": "गाड़ी संख्या", "kn-IN": "ರೈಲು ಸಂಖ್ಯೆ"},
  "number_words": { ... },
  "event_words": { ... },
  "templates": {
    "arriving": "Train number {train_no}, {train_name}, from {from} to {to}, is arriving on platform number {platform}.",
    "delayed": "Train number {train_no}, {train_name}, from {from} to {to}, is running late by {delay_min} minutes and is now expected at {expected}. We regret the inconvenience.",
    "platform_change": "Train number {train_no}, {train_name}, from {from} to {to}, will now leave from platform number {platform}, not platform number {old_platform}.",
    "cancelled": "Train number {train_no}, {train_name}, from {from} to {to}, scheduled at {scheduled}, is cancelled today. We regret the inconvenience."
  },
  "schedule": { ... },
  "horizon_minutes": 60
}
```

| Setting | What it means | How to change it |
|---|---|---|
| `name` | The station's name. It is written into the play plan. | Any text. |
| `order` | The languages, in the order they play. | Use codes from [the language list](#which-languages-does-this-work-with). The wording is always written in English and the other languages are made from it, so if you take `en-IN` out, English simply isn't played. |
| `voices` | Which voice reads each language. | One line per language in `order`. Each name must be one of the [13 voices](#the-13-voices). Spelling and capital letters matter. |
| `intro` | The short opening line in each language. People write these, not Evon. They are spoken once and reused for every announcement. | One line per language in `order`, in that language's own script. |
| `train_number_words` | How "train number" is said in each language. If Evon leaves those words out, the program puts them back. | One line per language except English. Optional. |
| `number_words` | The words that stand next to each number, per language. `#` marks the number: `"# के बजाय"` ("instead of #") marks the old platform. The program uses them to see that two numbers haven't changed places. | See [Words that show which number is which](#words-that-show-which-number-is-which). |
| `event_words` | The words for "cancelled", "late" and "arriving", per language. A translation that says the wrong one, such as "arriving" for a cancelled train, is left out and marked for review. | One list per event. Optional, but a language without a list is not checked for this. |
| `templates` | The English wording for each kind of event. Words in curly brackets, like `{platform}`, are filled in from the train's details. | Any field name from the train can go in `{...}`, and every train with that event must then have that field. |
| `schedule` | When each kind of announcement plays. | See [Change when announcements play](#change-when-announcements-play). |
| `horizon_minutes` | How far ahead the play plan goes. `60` means one hour from the `as_of` time. | Any number of minutes. |

**For a station in Chennai or Kolkata,** change `order` to `["hi-IN", "en-IN", "ta-IN"]` or use `bn-IN`, and write that language's `voices`, `intro`, `train_number_words` and `number_words`. These languages are **not tested**, so have a native speaker listen first.

#### Words that show which number is which

"From platform 7, not platform 3" has two numbers that look alike, and word order changes between languages. So the program looks at the words beside each number, up to the next number, comma or full stop:

```json
"number_words": {
  "hi-IN": {
    "platform": ["प्लेटफॉर्म #", "# प्लेटफॉर्म"],
    "old_platform": ["# नहीं", "# के बजाय", "# की जगह", "न कि #"],
    "delay_min": ["# मिनट"]
  }
}
```

- The names on the left are the train's fields, as in `templates`. For a field called `X`, `old_X` holds the words for the value that no longer counts.
- **An announcement with two platforms is only played when these words show which is the new one.** Otherwise that language is skipped with `can't tell which number is which`. So a language without `number_words` never plays a platform change, but plays the other announcements.
- If a correct translation is skipped, add the words it uses to this list.

A platform with a letter may be written as `7A`, `7 A`, `7-A` or with the letter in the language's own script (`7ए`, `7 ಎ`), for the letters A to D.

**How each translation starts.** The English begins "Train number 1 2 6 2 8", so every translation must begin with the station's own words for it (`train_number_words`) and the number. A title that Evon puts first, such as "रेलवे की घोषणा हिंदी में:", is removed, because the voice would read it out. If something else comes first, such as "दिल्ली से आने वाली", Evon is asked once more, and then that language is left out.

This is a check on words, not on meaning. An unusual sentence can still get past it, so have a native speaker read the first translations.

#### The 13 voices

Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own announcement before you pick one.

### Change when announcements play

The `schedule` part of [station.json](station.json) has one rule per event:

```json
"schedule": {
  "platform_change": {"priority": 1, "repeat_every": 10},
  "cancelled": {"priority": 2, "repeat_every": 20, "max_plays": 3},
  "arriving": {"priority": 3, "before_expected": [10, 2]},
  "delayed": {"priority": 4, "repeat_every": 15}
}
```

| Rule | What it does | Example |
|---|---|---|
| `before_expected` | Plays it this many minutes before the train is due (`expected`). | `[10, 2]` means 10 minutes before and again 2 minutes before. |
| `repeat_every` | Plays it now, then every so many minutes until the train is due (or until the end of the plan). | `15` means every 15 minutes. |
| `max_plays` | Caps how many times it plays in total. | `3` means at most three times. |
| `priority` | Decides who goes first when two announcements want the same moment. A station has one set of loudspeakers, so the **lower number plays first** (platform changes before delays) and the next one waits until it ends, plus 5 seconds. | `1` plays before `4`. |

Every event in `templates` also needs a rule here, or the program stops and tells you.

### Use your own translations instead of Evon

Open [sample_translations.json](sample_translations.json). It has one section per language (`hi-IN`, `kn-IN`). Inside, each line pairs the exact English announcement (on the left) with its translation (on the right):

```json
{
  "hi-IN": {
    "Train number 1 2 6 2 8, Karnataka Express, from New Delhi to KSR Bengaluru, is arriving on platform number 5.": "गाड़ी संख्या 1 2 6 2 8, कर्नाटक एक्सप्रेस, नई दिल्ली से केएसआर बेंगलुरु के लिए, प्लेटफॉर्म नंबर 5 पर आ रही है।"
  },
  "kn-IN": {
    "Train number 1 2 6 2 8, Karnataka Express, ...": "ರೈಲು ಸಂಖ್ಯೆ 1 2 6 2 8, ಕರ್ನಾಟಕ ಎಕ್ಸ್‌ಪ್ರೆಸ್, ..."
  }
}
```

| Rule | Why |
|---|---|
| The English on the left must match the filled-in English wording **exactly**, including the spaced-out train number (`1 2 6 2 8`). | Otherwise the program can't find it and says `skipped: no translation`. |
| **Every number on the right must match the English.** | If it doesn't, that language is skipped for that train, so a changed platform number is not announced. |
| **The words next to two platforms must show which is new and which is old.** | Otherwise that language is skipped for that train. See [Words that show which number is which](#words-that-show-which-number-is-which). |
| A train with no translation in the file | That language is skipped and you'll see `skipped: no translation`. English still plays. |

**The easiest way to get it right:** run once with Evon, then copy `out/announcements/translations.json`, check it with a native speaker, and use that file. Then run with `--translations` and your file name:

**Windows:**

```powershell
python make_announcements.py --translations my_translations.json
```

**Mac:**

```bash
python3 make_announcements.py --translations my_translations.json
```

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
- **The instructions were tuned on Evon,** for Hindi and Kannada. Other models were not tested with this cookbook, so have the first translations checked. The number checks still catch changed and swapped platforms and times.

### Audio tags for station announcements

Audio tags are small instructions in angle brackets, like `<slow>`, that change how the voice speaks. The effect lasts until the next tag or the end of the text. **Only these 12 work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

Tags count as characters you pay for, angle brackets included. If you make a typo like `<slo>`, the program stops and tells you **before anything is charged**.

**Tips for a station loudspeaker:**

- **Use `<slow>` on the opening line only.** It gives "यात्रीगण कृपया ध्यान दें" the measured pace passengers expect. The opening lines came out at about 2.6 s each.
- **Keep tags out of the announcement wording.** Laughter, sighs and `<excited>` have no place on a station loudspeaker, and the wording passes through Evon, which can drop or translate tags (Kannada most often). If the platform is noisy, set `BODY_SPEED` to `0.8` for slower speech instead.
- **Let the program add the silence between languages,** not `<pauses>`. A `<pauses>` tag gives roughly 0.4 to 0.7 s. The program adds exactly 0.8 s, so every announcement sounds the same.
- **Keep the wording short.** It came out at 0.074 to 0.091 s per character across Hindi, English and Kannada, so a three-language arrival lasts about 40 s. A 60 s announcement repeated every 10 minutes fills the loudspeakers.

## Hook it to your live feed

Run the program every minute on the newest train update, into the same `--out` folder so the saved audio is shared. Then have the loudspeaker computer play whatever `schedule.json` says is due. A minimal player in Python (`afplay` on a Mac, `aplay` on Linux):

```python
import json, subprocess, time
from datetime import datetime

plan = json.load(open("out/announcements/schedule.json"))
for play in plan["plays"]:
    wait = (datetime.fromisoformat(play["play_at"]) - datetime.now().astimezone()).total_seconds()
    if wait > -60:  # skip anything more than a minute late
        time.sleep(max(0, wait))
        subprocess.run(["aplay", f"out/announcements/{play['file']}"])
```

This player is a sketch and was **not tested** on real station loudspeakers. A real setup should reload `schedule.json` after each run of the program, so a platform change replaces an out-of-date announcement.

## Before it goes on air

- **Have a native speaker check `translations.json`** once for every new kind of announcement and every new train name. In testing, Evon once translated the meaning of "Island Express" into Kannada (ದ್ವೀಪ ಎಕ್ಸ್‌ಪ್ರೆಸ್) before its instructions were tightened. The number checks catch changed and swapped numbers, not wrong names.
- **Read `needs_review` in `schedule.json` after every run.** A skipped language means passengers who rely on it hear only Hindi and English for that train.
- **Check the station's language order** with the railway or transport authority. Many states play the regional language first. Change `order` to suit.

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
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --translations to reuse saved translations.` | The Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into `.env`, or run with `--translations sample_translations.json` to skip Evon ([Step 5b](#step-5-run-it-for-real)). |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at a provider other than Gnani, and your Gnani key is never sent there. | Put that provider's key after `LLM_API_KEY=` in `.env`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. See [Use another AI model instead of Evon](#use-another-ai-model-instead-of-evon). |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon (or your other model) refused the request, for example because the key has no Evon access. | Check your key at [app.gnani.ai](https://app.gnani.ai), or run with `--translations` to skip Evon. |
| `Error: Train 12628: no template or schedule rule for event '...' in station.json.` | A train's `event` is misspelled, or has no wording or play rule. | Use `arriving`, `delayed`, `platform_change` or `cancelled`, or add the new event to both `templates` and `schedule` in [station.json](station.json). |
| `Error: Missing field 'platform' in an input file.` (or another name) | A train is missing a detail its wording or play rule needs (here, `platform`). Or a language in `order` isn't one the program knows. | Add the missing field to that train in [train_status.json](train_status.json) ([which fields](#the-fields-for-each-train)), or use a language from the [list](#which-languages-does-this-work-with). |
| `Error: station.json needs a voice and an intro for kn-IN.` | A language in `order` has no voice or no opening line. | Add it under both `voices` and `intro` in [station.json](station.json). |
| `Error: Expecting ',' delimiter: line 7 column 5 ...` (or another `Expecting ...`) | One of the JSON files has a missing comma, quote or bracket at about that line, or an extra comma after the last item. | Open the file and compare it with the examples in [Make it your own](#make-it-your-own). |
| `Error: invalid literal for int() ...` | A time (`expected` or `scheduled`) isn't written as a 24-hour clock time. | Write it like `15:25`, not `3:25 pm`. |
| `Error: Invalid isoformat string: ...` | The `as_of` time in the train updates is in the wrong shape. | Write it like `2026-11-23T14:20:00+05:30`. |
| `Error: File not found: my_trains.json` | The file name after `--feed`, `--station` or `--translations` is misspelled, or the file isn't in this folder. | Check the name (including `.json`) and that the file is saved in this folder. |
| `'Lakshmi ' is not a voice this cookbook uses` | A voice name in [station.json](station.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Unknown audio tag(s) ['slo']` | A tag is misspelled or not supported. | Fix it using the [list of 13 tags](#audio-tags-for-station-announcements). |
| `kn-IN skipped: no translation` (in the train's line) | You used `--translations` and that file has no translation for this announcement. | Add it to your translations file ([how](#use-your-own-translations-instead-of-evon)), or run without `--translations` so Evon writes it. |
| `kn-IN skipped: numbers changed in translation, needs review` | Evon got a number wrong twice, so that language was left out rather than announce a wrong platform or time. | Write that translation yourself in `out/announcements/translations.json`, with the numbers matching the English, and run again. |
| `kn-IN skipped: can't tell which number is which, needs review` | Two numbers, such as the new platform and the old one, may have changed places, or the translation uses words the program doesn't know. | Read the line in `out/announcements/translations.json`. If it is wrong, correct it. If it is right, add its words to `number_words` in station.json ([how](#words-that-show-which-number-is-which)). Then run again. |
| `hi-IN skipped: does not start with "गाड़ी संख्या" and the train number, needs review` | The translation has other words before the train number. | Read the line in `out/announcements/translations.json` and move the train number to the start. |
| `kn-IN skipped: unknown audio tag in translation, needs review` | The translation has a tag that isn't one of the 13. | Remove or correct it in the translations file, and run again. |
| `Error: 'xx-IN' in station.json is not a language this cookbook uses.` | A code in `order` is misspelled or not supported. | Use a code from the list in the message. |
| `Error: ... is not 24000 Hz 16-bit mono; delete the phrase cache and re-run.` | A saved audio piece in `phrase_cache` is in the wrong format. | Delete the `out/announcements/phrase_cache` folder and run again. It will re-speak (and re-bill) those pieces. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[train_status.json<br/>live feed] --> B[English wording<br/>per event]
  B --> C[Evon writes Hindi<br/>and Kannada]
  C --> D{same numbers, each<br/>in its own place?}
  D -- yes --> E[phrase cache<br/>Timbre 3 speaks new text only]
  D -- no, after one retry --> F[skip that language<br/>needs review]
  E --> G[chime + hi + en + kn<br/>one WAV per train]
  G --> H[schedule.json<br/>play times]
```

Reading it left to right:

1. **train_status.json** is the list of train updates you give it.
2. **English wording per event.** For each train, the program picks the English wording for its event from [station.json](station.json) and fills in the details. Before spending anything, it checks every train has wording and a play rule, every language has a voice and an opening line, and every tag is allowed.
3. **Evon writes Hindi and Kannada.** Each English announcement goes to Evon, which rewrites it in the standard wording used at Indian stations. With `--translations`, this step is skipped and your own translations are used.
4. **Same numbers, each in its own place?** The program compares every number in the translation with the English, and checks the words beside them, so a new and an old platform can't swap unnoticed. It also checks that the reply isn't still in English. If a check fails, it asks Evon once more.
5. **Skip that language.** If it still fails, that language is left out for that train and listed under `needs_review`. English always plays.
6. **Phrase cache.** Each opening line and each announcement in each language is sent to Timbre 3 only if it hasn't been spoken before. Anything already spoken comes from the saved copy, for free.
7. **One WAV per train.** A chime, a short silence, then each language's opening line and announcement, with 0.8 s between languages. The chime is made by the program, so there is no sound file to license.
8. **schedule.json** says when to play each announcement, using the play rules in [station.json](station.json).

## For developers: how the code works

Everything is in one file, [make_announcements.py](make_announcements.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. (REST means one request in, one finished audio file back.) It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text (longer at `speed` 0.8), runs `make_announcements.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. It doesn't fake Evon, so pass `--translations`. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `LANGUAGE_NAMES`, `PROMPT` | The languages Evon can write, and the instructions it gets. |
| `body_text()` | Fills an English template and spaces out the train number. |
| `join_letters()`, `numbers()`, `beside()`, `swapped()`, `problem()`, `tidy()` | The checks on numbers and on the words beside them, and the fix for Evon's two common slips. |
| `thinking_off()`, `llm_api_key()`, `translate()` | Evon settings and the translation request. |
| `PhraseCache` | Speaks each (voice, language, speed, text) once and keeps the WAV. |
| `chime()`, `silence()`, `read_pcm()`, `write_wav()` | Builds the audio for each announcement. |
| `at()`, `plan_times()` | Works out the play times from each event's rule. |
| `main()` | Validates everything, translates, speaks, joins, schedules and saves. |

### Step 1: Read the live feed

The sample is a snapshot of a status feed at KSR Bengaluru at 14:20. Each train has an `event` (`arriving`, `delayed`, `platform_change` or `cancelled`) and the fields its template needs. Point `--feed` at your own feed's latest file; any fields you add can be used in templates.

```json train_status.json
{
  "station": "SBC",
  "as_of": "2026-11-23T14:20:00+05:30",
  "trains": [
    {"train_no": "12628", "train_name": "Karnataka Express", "from": "New Delhi", "to": "KSR Bengaluru",
     "event": "arriving", "platform": "5", "expected": "14:30"},
    {"train_no": "12658", "train_name": "Bengaluru Mail", "from": "Chennai Central", "to": "KSR Bengaluru",
     "event": "delayed", "scheduled": "14:45", "expected": "15:25", "delay_min": 40},
    ...
  ]
}
```

### Step 2: Set up the station once

`station.json` holds everything a station manager signs off on: the language order (Hindi, then English, then the regional language), one voice per language, a short intro line per language, the English templates and the play rules. The intros are written by people, not Evon, and are rendered once and reused for every announcement.

```json station.json
{
  "name": "KSR Bengaluru",
  "order": ["hi-IN", "en-IN", "kn-IN"],
  "voices": {"hi-IN": "Shivani", "en-IN": "Shivani", "kn-IN": "Lakshmi"},
  "intro": {
    "hi-IN": "<slow> यात्रीगण कृपया ध्यान दें।",
    "en-IN": "<slow> May I have your attention, please.",
    "kn-IN": "<slow> ಪ್ರಯಾಣಿಕರೇ ದಯವಿಟ್ಟು ಗಮನಿಸಿ."
  },
  "train_number_words": {"hi-IN": "गाड़ी संख्या", "kn-IN": "ರೈಲು ಸಂಖ್ಯೆ"},
  "number_words": { ... },
  "event_words": { ... },
  "templates": {
    "arriving": "Train number {train_no}, {train_name}, from {from} to {to}, is arriving on platform number {platform}.",
    ...
  }
}
```

For a station in Chennai or Kolkata, change `order` to `["hi-IN", "en-IN", "ta-IN"]` or `bn-IN`, and write that language's intro, train-number words and `number_words`.

### Step 3: Fill the English template

The script fills the template from the feed and spaces out the train number, so `12628` is read "one two six two eight", the way passengers hear it at every Indian station, not "twelve thousand six hundred".

```python
fields["train_no"] = " ".join(str(train["train_no"]))
return template.format(**fields)
```

### Step 4: Write Hindi and Kannada with Evon, and check the numbers

Evon rewrites each English body in the standard wording for Hindi and Kannada announcements. A wrong platform or time is worse than no announcement, so the script compares every number in the reply with the English, and `swapped()` checks the words beside them against `number_words`. Each pair of values is tried both ways round: the right way must fit the words better than the swapped way when the values look alike (two platforms), and must not fit worse when they don't (a platform and a train number). If a check fails it asks once more, and if it fails again it skips that language for that train and lists it under `needs_review` in `schedule.json`. English always plays, because it comes straight from the template.

```python
if why := problem(text, body, template, train, number_words[language]):  # never announce a doubtful line
    notes.append(f"{language} skipped: {why}, needs review")
    continue
```

In testing, Evon made two slips often enough to fix in code instead of asking again. It wrote the train number as `12628`, and it dropped the words "train number" in both Hindi and Kannada. `tidy()` puts the spaces back and adds the station's own `train_number_words` in front. Translations are saved in `translations.json` as soon as they arrive, so a re-run never pays for them twice.

### Step 5: Render from the phrase cache

Every spoken piece (an intro, or one train's body in one language) is stored under a hash of its model, voice, language, speed and text. A piece already in the cache is never sent again. The intros are paid for once per station. A delayed train announced every 15 minutes is paid for once. When the feed changes only the expected time, only that train's three bodies are new.

```python
key = hashlib.sha1(json.dumps([MODEL, voice, language, speed, text], ensure_ascii=False).encode()).hexdigest()[:16]
path = self.folder / f"{key}.wav"
if path.exists():
    self.reused += 1
    return path
```

Bodies render at `BODY_SPEED`, normal speed (`1.0`). Set it to `0.8` for a noisy platform: Timbre 3 supports only 0.8, 1.0 and 1.2. Each announcement is then joined as: chime, 0.4 s of silence, then each language's intro and body, with 0.8 s between languages. The chime is a soft three-note tone made in Python, so there is no audio file to license.

### Step 6: Schedule the plays

Each event has a rule in `station.json`. `before_expected` plays it a set number of minutes before the train is due. `repeat_every` plays it now and then every N minutes until the train is due. `max_plays` caps the total. A station has one PA channel, so when two announcements want the same moment, the higher `priority` plays first (platform changes before delays) and the next waits until the previous one ends, plus 5 s.

```json
"schedule": {
  "platform_change": {"priority": 1, "repeat_every": 10},
  "cancelled": {"priority": 2, "repeat_every": 20, "max_plays": 3},
  "arriving": {"priority": 3, "before_expected": [10, 2]},
  "delayed": {"priority": 4, "repeat_every": 15}
}
```

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--feed` | `train_status.json` | The train updates |
| `--station` | `station.json` | The station settings |
| `--translations` | none | Reuse saved translations and skip Evon |
| `--out` | `out/announcements` | The folder for announcements, `schedule.json`, `translations.json` and the phrase cache |

Defaults are found next to the script, so it runs from any folder.

## Cost

You pay Timbre characters only for text that hasn't been spoken before, and Evon only for English announcements it hasn't translated before. The sample run billed 1,399 Timbre characters (12 pieces) and used 1,409 Evon tokens (6 calls). The 11 plays in the next hour cost nothing more, and a re-run on unchanged train updates costs nothing. At the rates below, the sample run is about ₹2.60 at most (₹2.52 Timbre, under ₹0.08 Evon).

At a busy station, the opening lines are paid for once. Each new update (a train arriving, a new delay) costs about 400 to 500 Timbre characters for three languages (₹0.72 to ₹0.90), and a repeat costs nothing. [Step 4](#step-4-test-it-for-free) tells you the exact Timbre count for your own files before you spend anything.

| Service | What it does here | Price |
|---|---|---|
| Timbre 3 (`timbre-v3.0`) | Speaks each new piece of text | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| Evon (`evon-v3.5`) | Writes the Hindi and Kannada | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input. A **token** is roughly a short word or part of a word. |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0` and `evon-v3.5`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Game localisation pipeline**, the same Evon translate-and-check pattern, with audio tags kept
- **Audio host for a quiz app**, to render a fixed set of clips once and ship them with a manifest

<details>
<summary><strong>Full script</strong> (the whole of make_announcements.py, for reading on the web)</summary>

```python make_announcements.py
"""Turn a live train-status feed into chimed Hindi, English and regional station announcements, with a play schedule.

Usage:
    python3 make_announcements.py --feed train_status.json --station station.json --out out/announcements

Add --translations translations.json to reuse saved translations and skip the LLM.
Re-run it on every new feed: phrases already rendered come from the cache and cost nothing.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import re
import struct
import unicodedata
import wave
from datetime import datetime, timedelta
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

AUDIO = AudioConfig(sample_rate=24000)  # 24 kHz WAV is plenty for a PA system and joins cleanly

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


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


LANGUAGE_NAMES = {
    "hi-IN": "Hindi", "en-IN": "Indian English", "ta-IN": "Tamil", "te-IN": "Telugu",
    "kn-IN": "Kannada", "ml-IN": "Malayalam", "mr-IN": "Marathi", "bn-IN": "Bengali",
    "gu-IN": "Gujarati", "pa-IN": "Punjabi",
}
SOURCE_LANGUAGE = "en-IN"  # templates are written in English; every other language comes from Evon
BODY_SPEED = 1.0  # 0.8, 1.0 or 1.2; try 0.8 if the platform is noisy
GAP_AFTER_CHIME, GAP_BETWEEN_LANGUAGES, GAP_BETWEEN_ANNOUNCEMENTS = 0.4, 0.8, 5.0  # seconds

PROMPT = (
    "Translate the railway announcement into {language}, in the {language} script. "
    "You write Indian Railways station announcements. Rewrite the announcement in {language}, "
    "using the standard wording Indian Railways uses for {language} announcements. "
    "Keep every part of it, starting with the words for 'train number'. "
    "Copy every number exactly as written, in the digits 0-9, with the train number spaced out digit by digit. "
    "Train and station names are names: write them in the {language} script as they sound, never translate their meaning. "
    "Do not add a greeting or anything else. Reply with the announcement only."
)
# One value in a line: a time (15:25), or a number such as 12628, 5 or platform 3A.
VALUE_RE = re.compile(r"(?<!\d)\d{1,2}[:.]\d{2}(?!\d)|\d+(?:[A-Z](?![A-Za-z]))?")


def join_digits(text: str) -> str:
    """Spaced digits are joined, so "1 2 6 2 8" and "12628" count as the same train number."""
    return re.sub(r"(?<=\d) +(?=\d)", "", text)


# How A, B, C and D are written in the scripts of LANGUAGE_NAMES, for platforms such as 7A ("7ए", "7 ಎ").
LETTERS = {"A": "ए ಎ ஏ ఎ ఏ എ এ એ ਏ", "B": "बी ಬಿ பி బి ബി বি બી ਬੀ", "C": "सी ಸಿ சி సి സി সি સી ਸੀ", "D": "डी ಡಿ டி డి ഡി ডি ડી ਡੀ"}


def join_letters(text: str, train: dict) -> str:
    """This train's platforms with a letter, always written as 7A: "7ए", "7 A" and "7-A" are the same platform."""
    for value in map(str, train.values()):
        if match := re.fullmatch(r"(\d+)[ -]?([A-Za-z])", value.strip()):
            number, letter = match[1], match[2].upper()
            ways = "|".join([letter, letter.lower(), *LETTERS.get(letter, "").split()])
            text = re.sub(rf"(?<!\d){number}[\s\u200c-]*(?:{ways})(?![^\W\d_]|[\u0900-\u0DFF])", number + letter, text)
    return text


def numbers(text: str) -> list[str]:
    """Every number in a line, sorted, so word order can change between languages but values cannot."""
    return sorted(value.replace(".", ":") for value in VALUE_RE.findall(join_digits(text)))


def plain(text: str) -> str:
    """Text for comparing words: without the Hindi dot (फ़ = फ) and the invisible joiners in Kannada and other scripts."""
    text = unicodedata.normalize("NFD", text).replace("\u093c", "").replace("\u200c", "").replace("\u200d", "")
    return unicodedata.normalize("NFC", text).lower()


def beside(text: str, value: str, words: list[str]) -> bool:
    """True if one of these words stands beside this number. "#" marks where the number goes: "# के बजाय", "platform #".

    Only the same part of the sentence counts: up to the next number, comma or full stop.
    """
    text = plain(join_digits(text))
    found = list(VALUE_RE.finditer(text.upper()))  # upper() finds the A in "3a"; it changes no Indian script
    for i, match in enumerate(found):
        if match.group().replace(".", ":") != value:
            continue
        before = re.split(r"[,;|।.!?]", text[found[i - 1].end() if i else 0:match.start()])[-1]
        after = re.split(r"[,;|।.!?]", text[match.end():found[i + 1].start() if i + 1 < len(found) else None])[0]
        for word in map(plain, words):
            if word.strip("# ") in (after if word.startswith("#") else before):
                return True
    return False


def swapped(text: str, template: str, train: dict, words: dict[str, list[str]]) -> bool:
    """True if two values may have changed places, such as the new platform and the old one.

    Word order differs between languages, so the order proves nothing. The words beside each number do:
    station.json lists them per language in "number_words". When they can't settle it, the answer is True.
    """
    fields = {name: join_letters(str(value).strip(), train) for name, value in train.items() if "{" + name + "}" in template}
    fields = {name: value for name, value in fields.items() if re.fullmatch(r"\d+[A-Z]?|\d{1,2}:\d{2}", value)}

    def shape(value: str) -> str:  # a time, a train number and a platform don't look alike
        return "time" if ":" in value else "long" if len(value) > 3 else "short"

    def fits(name: str, value: str) -> bool:
        if beside(text, value, words.get(f"old_{name}", [])):  # "platform 3 नहीं" is the old platform, not the new one
            return False
        return beside(text, value, words.get(name, []))

    for (a, value_a), (b, value_b) in itertools.combinations(fields.items(), 2):
        if value_a == value_b:
            continue
        right = fits(a, value_a) + fits(b, value_b)
        wrong = fits(a, value_b) + fits(b, value_a)
        if wrong > right or (wrong == right and shape(value_a) == shape(value_b)):
            return True
    return False


def in_script_of(text: str, language: str) -> bool:
    """False for a reply left in English. A name or two in English letters is fine."""
    script = "DEVANAGARI" if language in ("hi-IN", "mr-IN") else {"pa-IN": "GURMUKHI"}.get(language, LANGUAGE_NAMES[language].upper())
    letters = [unicodedata.name(c, "") for c in text if c.isalpha()]
    return language == "en-IN" or 2 * sum(name.startswith(script) for name in letters) > len(letters)


def wrong_event(text: str, event: str, words: dict[str, list[str]]) -> str:
    """Why a line may tell passengers the wrong thing, such as "arriving" for a cancelled train, or "".

    station.json lists the words for each event per language in "event_words". A language without a list is not checked."""
    said = {name for name, some in words.items() if any(plain(word) in plain(text) for word in some)}
    if "cancelled" in said and event != "cancelled":
        return "says the train is cancelled"
    if words.get(event) and event not in said and (said or event == "cancelled"):
        return f"does not say \"{event}\""
    return ""


def problem(text: str, body: str, template: str, train: dict, words: dict[str, list[str]],
            event_words: dict[str, list[str]] | None = None) -> str:
    """Why a translation must not be announced, or ""."""
    text, body = join_letters(text, train), join_letters(body, train)
    if numbers(text) != numbers(body):
        return "numbers changed in translation"
    if swapped(text, template, train, words):
        return "can't tell which number is which"
    if any(tag not in ALLOWED_TAGS for tag in TAG_RE.findall(text)):
        return "unknown audio tag in translation"
    if why := wrong_event(text, train.get("event", ""), event_words or {}):
        return why
    openings = [word.strip("# ") for word in words.get("train_no", [])]
    if openings and template.lower().startswith(OPENING) and not plain(join_digits(text)).startswith(
            tuple(plain(f"{opening} {train['train_no']}") for opening in openings)):
        return f"does not start with \"{openings[0]}\" and the train number"
    return ""


OPENING = "train number {train_no}"  # how the English templates start, so every translation starts the same way


def without_heading(text: str) -> str:
    """Evon sometimes puts a title first, such as "रेलवे की घोषणा हिंदी में:". It would be read out, so it is removed."""
    text = text.strip().strip("*\"“”").strip()
    while heading := re.match(r"[^\d\n:]{1,80}(?::[*\s]*|\n\s*)(?=\S)", text):
        text = text[heading.end():]
    return text


def tidy(text: str, train_no: str, words: str | None) -> str:
    """Fix the two slips Evon makes most in announcements, without asking it again.

    It sometimes writes "12628", which Timbre reads as a quantity, so the spaces go back in.
    It often drops the words "train number", or uses others ("प्रशिक्षण संख्या" means the number of a training course);
    the station's own phrase goes in front.
    """
    text = re.sub(r"(?<!\d)" + r" *".join(train_no) + r"(?!\d)", " ".join(train_no), text)
    if words:  # "train number 1 2 6 2 8, ..." with the rest in Kannada
        text = re.sub(r"^train (?:number|no\.?)(?= )", lambda found: words, text, flags=re.I)
    if words:  # up to two words before the number are "train number" in some form; longer openings are left for the check
        text = re.sub(rf"^(?:[^\s\d,.:।]+ ){{0,{len(words.split())}}}(?={' '.join(train_no)}(?!\d))", lambda found: f"{words} ", text)
    return text


def body_text(template: str, train: dict) -> str:
    """Fill an English template. The train number is spaced out so it is read digit by digit."""
    fields = dict(train)
    fields["train_no"] = " ".join(str(train["train_no"]))
    return template.format(**fields)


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


def translate(llm, text: str, language: str, note: str = "") -> tuple[str, int]:
    response = llm.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        temperature=0.2,
        **thinking_off(),  # Evon thinks by default; a two-sentence rewrite does not need it
        messages=[
            {"role": "system", "content": PROMPT.format(language=LANGUAGE_NAMES[language]) + note},
            {"role": "user", "content": f"Translate into {LANGUAGE_NAMES[language]}:\n{text}"},
        ],
    )
    tokens = response.usage.total_tokens if response.usage else 0
    return response.choices[0].message.content.strip(), tokens


class PhraseCache:
    """Render each (voice, language, speed, text) once and keep the WAV. Repeats and re-runs are free."""

    def __init__(self, folder: Path, tts: TimbreClient):
        self.folder, self.tts = folder, tts
        self.index_path = folder / "index.json"
        self.index = json.loads(self.index_path.read_text(encoding="utf-8")) if self.index_path.exists() else {}
        self.billable = self.rendered = self.reused = 0

    def get(self, text: str, voice: str, language: str, speed: float | None = None) -> Path:
        key = hashlib.sha1(json.dumps([MODEL, voice, language, speed, text], ensure_ascii=False).encode()).hexdigest()[:16]
        path = self.folder / f"{key}.wav"
        if path.exists():
            self.reused += 1
            return path
        self.tts.synthesize(text, voice=voice, model=MODEL, language=language, speed=speed,
                            audio_config=AUDIO, output_file=path)
        self.billable += len(text)
        self.rendered += 1
        self.index[key] = {"voice": voice, "language": language, "speed": speed, "text": text}
        self.index_path.write_text(json.dumps(self.index, ensure_ascii=False, indent=2), encoding="utf-8")
        return path


def chime(rate: int, seconds: float = 1.8) -> bytes:
    """A soft three-note chime (16-bit mono PCM) so passengers look up before the words start."""
    frames = []
    notes = [(659.3, 0.0), (523.3, 0.45), (784.0, 0.9)]  # E5, C5, G5
    for i in range(int(rate * seconds)):
        t = i / rate
        sample = 0.0
        for freq, start in notes:
            if t >= start:
                age = t - start
                sample += math.exp(-3.5 * age) * (math.sin(2 * math.pi * freq * age) + 0.3 * math.sin(4 * math.pi * freq * age))
        frames.append(struct.pack("<h", int(max(-1.0, min(1.0, sample * 0.35)) * 32767)))
    return b"".join(frames)


def silence(rate: int, seconds: float) -> bytes:
    return b"\x00\x00" * int(rate * seconds)


def read_pcm(path: Path, rate: int) -> bytes:
    with wave.open(str(path), "rb") as w:
        if w.getframerate() != rate or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError(f"{path.name} is not {rate} Hz 16-bit mono; delete the phrase cache and re-run.")
        return w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes, rate: int) -> float:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return len(pcm) / 2 / rate


def at(clock: str, as_of: datetime) -> datetime:
    """'15:25' on the feed's date; a time far in the past is taken as tomorrow, and 23:55 read at 00:05 as last night."""
    hour, minute = map(int, clock.split(":"))
    moment = as_of.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if moment > as_of + timedelta(hours=23):  # less than an hour ago, before midnight: the train is still due
        return moment - timedelta(days=1)
    return moment + timedelta(days=1) if moment < as_of - timedelta(hours=12) else moment


def plan_times(train: dict, rule: dict, as_of: datetime, horizon: datetime) -> list[datetime]:
    """When to play one announcement, from the station's rule for its event."""
    end = min(at(train["expected"], as_of), horizon) if train.get("expected") else horizon
    times = {max(as_of, at(train["expected"], as_of) - timedelta(minutes=m)) for m in rule.get("before_expected", [])}
    if "repeat_every" in rule:
        t = as_of
        while t <= end:
            times.add(t)
            t += timedelta(minutes=rule["repeat_every"])
    plays = sorted(t for t in times if as_of <= t <= horizon)
    return plays[: rule.get("max_plays", len(plays))]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--feed", type=Path, default=HERE / "train_status.json")
    parser.add_argument("--station", type=Path, default=HERE / "station.json")
    parser.add_argument("--translations", type=Path, help="reuse saved translations, skip the LLM")
    parser.add_argument("--out", type=Path, default=HERE / "out/announcements")
    args = parser.parse_args()

    feed = json.loads(args.feed.read_text(encoding="utf-8"))
    station = json.loads(args.station.read_text(encoding="utf-8"))
    order, voices = station["order"], station["voices"]
    words = station.get("train_number_words", {})
    number_words = {language: {**station.get("number_words", {}).get(language, {}),
                               **({"train_no": [f"{words[language]} #"]} if words.get(language) else {})}
                    for language in order}  # the words that show which number is which
    as_of = datetime.fromisoformat(feed["as_of"])
    horizon = as_of + timedelta(minutes=station.get("horizon_minutes", 60))

    # 1. Build the English body for each train and check every line before any paid request.
    jobs = []
    for train in feed["trains"]:
        event = train["event"]
        if event not in station["templates"] or event not in station["schedule"]:
            raise ValueError(f"Train {train['train_no']}: no template or schedule rule for event '{event}' in station.json.")
        jobs.append((train, body_text(station["templates"][event], train)))
    for language in order:
        if language not in voices or language not in station["intro"]:
            raise ValueError(f"station.json needs a voice and an intro for {language}.")
        if language not in LANGUAGE_NAMES:
            raise ValueError(f"'{language}' in station.json is not a language this cookbook uses. "
                             f"Choose from: {', '.join(LANGUAGE_NAMES)}.")
        if voices[language] not in VOICES:  # every voice now, so a typing mistake never stops a half-paid run
            raise ValueError(f"'{voices[language]}' ({language}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
        check_tags(station["intro"][language])
    if BODY_SPEED not in SPEEDS:
        raise ValueError(f"BODY_SPEED {BODY_SPEED} is not supported. Use {', '.join(map(str, SPEEDS))}.")
    for _, body in jobs:
        check_tags(body)

    # 2. Evon writes the Hindi and regional versions; translations are cached between runs.
    cache_path = args.out / "translations.json"
    needs_llm = [lang for lang in order if lang != SOURCE_LANGUAGE]
    llm, evon_tokens, evon_calls = None, 0, 0
    if args.translations:
        translations = json.loads(args.translations.read_text(encoding="utf-8"))
    else:
        translations = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
        missing_text = any(body not in translations.get(lang, {}) for lang in needs_llm for _, body in jobs)
        if missing_text:
            TimbreClient()  # if GNANI_API_KEY is missing, say so first: every step needs it
            llm_key = llm_api_key()
            missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if llm_key else ["LLM_API_KEY"])
            if missing:
                raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --translations to reuse saved translations.")
            import logging

            from openai import OpenAI  # any OpenAI-compatible endpoint serving Evon

            logging.getLogger("httpx").setLevel(logging.WARNING)  # keep request URLs out of the output
            llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    event_words = station.get("event_words", {})
    # 3. Voice each announcement from cached phrases: chime, then each language in station order.
    rate = AUDIO["sample_rate"]
    cache = PhraseCache(args.out / "phrase_cache", TimbreClient())
    ding = chime(rate)
    rendered = []
    for train, body in jobs:
        parts, notes = [ding, silence(rate, GAP_AFTER_CHIME)], []
        template = station["templates"][train["event"]]
        for language in order:
            if language == SOURCE_LANGUAGE:
                text = body
            else:
                starts_with_number = template.lower().startswith(OPENING)

                def tidied(line: str) -> str:
                    line = without_heading(line) if starts_with_number else line
                    return tidy(line, str(train["train_no"]), words.get(language) if starts_with_number else None)

                text = translations.get(language, {}).get(body)
                text = text and tidied(text)  # one saved by an earlier run can still have a heading
                if text is None and llm is not None:
                    text, used = translate(llm, body, language)
                    evon_calls, evon_tokens = evon_calls + 1, evon_tokens + used
                    text = tidied(text)
                    if not in_script_of(text, language) or problem(text, body, template, train, number_words[language], event_words.get(language)):
                        text, used = translate(llm, body, language, " Write the whole announcement in the "  # ask once more
                                               f"{LANGUAGE_NAMES[language]} script, not in English.")
                        evon_calls, evon_tokens = evon_calls + 1, evon_tokens + used
                    text = tidied(text)
                    translations.setdefault(language, {})[body] = text
                    cache_path.parent.mkdir(parents=True, exist_ok=True)  # saved now, so a failed run never pays twice
                    cache_path.write_text(json.dumps(translations, ensure_ascii=False, indent=2), encoding="utf-8")
                if text is None:
                    notes.append(f"{language} skipped: no translation")
                    continue
                if not in_script_of(text, language):
                    notes.append(f"{language} skipped: not translated, needs review")
                    continue
                if why := problem(text, body, template, train, number_words[language], event_words.get(language)):  # never announce a doubtful line
                    notes.append(f"{language} skipped: {why}, needs review")
                    continue
            intro = cache.get(station["intro"][language], voices[language], language)
            spoken = cache.get(text, voices[language], language, speed=BODY_SPEED)
            parts += [read_pcm(intro, rate), silence(rate, 0.2), read_pcm(spoken, rate),
                      silence(rate, GAP_BETWEEN_LANGUAGES)]
        name = f"{train['train_no']}_{train['event']}.wav"
        seconds = write_wav(args.out / name, b"".join(parts[:-1]), rate)
        rendered.append({"train": train, "file": name, "seconds": round(seconds, 1), "notes": notes})
        print(f"  {train['train_no']} {train['event']:<16} {seconds:5.1f} s  {'; '.join(notes) or 'ok'}")

    # 4. Schedule: each event's rule gives play times; one PA channel, so overlaps queue by priority.
    slots = []
    for item in rendered:
        rule = station["schedule"][item["train"]["event"]]
        for t in plan_times(item["train"], rule, as_of, horizon):
            slots.append((t, rule.get("priority", 9), item))
    slots.sort(key=lambda s: (s[0], s[1]))
    schedule, free_at = [], as_of
    for wanted, _, item in slots:
        start = max(wanted, free_at)
        free_at = start + timedelta(seconds=item["seconds"] + GAP_BETWEEN_ANNOUNCEMENTS)
        schedule.append({"play_at": start.isoformat(timespec="seconds"), "train_no": item["train"]["train_no"],
                         "event": item["train"]["event"], "file": item["file"], "seconds": item["seconds"]})
    review = [{"train_no": r["train"]["train_no"], "event": r["train"]["event"], "notes": r["notes"]}
              for r in rendered if r["notes"]]
    (args.out / "schedule.json").write_text(json.dumps(
        {"station": station["name"], "as_of": feed["as_of"], "plays": schedule, "needs_review": review},
        ensure_ascii=False, indent=2), encoding="utf-8")
    for slot in schedule:
        print(f"  {slot['play_at'][11:19]}  {slot['file']}")

    print(f"Saved {len(rendered)} announcements and a {len(schedule)}-play schedule to {args.out}. "
          f"Phrases: {cache.rendered} rendered, {cache.reused} from cache. "
          f"Evon: {evon_calls} calls, {evon_tokens} tokens. Billable characters: {cache.billable}")


if __name__ == "__main__":
    run(main)
```

</details>
