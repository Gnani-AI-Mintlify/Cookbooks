# Hourly news bulletin from a wire feed

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a list of English news stories into a three-minute Hindi radio bulletin, read by an anchor and reporters, that ends exactly on time.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the first 50 seconds of the 6 pm bulletin: the headlines, then the Pune story with the anchor's lead and the reporter's piece. It was made from the stories in [wire_feed.json](wire_feed.json).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹4.34 at most for one fresh bulletin (₹4.05 for the voices, under ₹0.29 for the rewriting). Later hours cost less, because most unchanged stories are reused. |
| **Difficulty** | Intermediate. One command does everything, but you should read the scripts before they go on air. |
| **Language of the sample** | The stories go in as **English**. The bulletin comes out in **Hindi**, written in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |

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
11. [Before it airs](#before-it-airs)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

A news agency (a "wire") sends radio stations a steady stream of short stories. This cookbook turns those stories into a ready-to-play bulletin, so a station has a fresh one every hour with no presenter in the booth.

**You give it one file:**

| File | What's in it | Example |
|---|---|---|
| **The wire feed** ([wire_feed.json](wire_feed.json)) | The station name, the slot length (180 seconds), which voice is the anchor and which are reporters, and a list of English stories, each with a priority (1 is the top story). | `"headline": "Pune opens its largest electric bus depot"` |

**The program then does four things:**

| Step | What happens |
|---|---|
| **1. Picks the stories** | It chooses the stories that fit in three minutes, most important first. The rest are held for later. |
| **2. Rewrites each story for the ear** | **Evon**, Gnani's AI writing model, turns each English wire story into short, spoken Hindi sentences that are easy to understand when heard once. |
| **3. Voices it** | Gnani's text-to-speech service (called **Timbre 3**) turns the Hindi into speech. The anchor reads the opening headlines, each story's lead and the close. A reporter voice reads the detail of the bigger stories. |
| **4. Fits it to the second** | If the bulletin is short, it adds another story. If it is long, it reads a piece a little faster, or drops the least important story. Then it spreads the spare time across the pauses, so the bulletin is exactly 180.00 seconds. |

**You get:**

| You get | What it is |
|---|---|
| **The bulletin** (`bulletin_1800.wav` for the 6 pm bulletin) | One audio file, exactly as long as the slot, ready for playout. |
| **A cue sheet** (`cue_sheet_1800.csv`) | A table of what plays when, for the playout desk. It opens in Excel or Google Sheets. |
| **A running order** (`running_order_1800.json`) | Which stories made it, and which were held for the next hour. |
| **The scripts** (`scripts.json`) | Evon's Hindi for every story, so an editor can read and fix it before air. |

Stories that carry over from the last hour are reused, not paid for again, unless a new story changes how long they must be or which reporter reads them. That saved store of earlier work is called a **cache**.

## Which languages does this work with?

**The stories go in as English.** Most Indian news wires send English copy, so the sample feed is nine made-up English stories.

**The bulletin comes out in Hindi.** The instructions to Evon, the opening line ("नमस्कार, शाम के छह बजे हैं...") and the closing line are written in Hindi inside the program. So the bulletin is always in Hindi (`hi-IN`).

**Why Hindi script?** Evon writes the Hindi in Hindi script (देवनागरी), and the voice reads exactly what is written. In Hindi script every letter tells the voice how the word should sound. The same words typed in English letters can be read in more than one way, so the voice may guess wrong. When you fix a line in `scripts.json`, keep it in Hindi script too.

| What you put in | Where | What to expect |
|---|---|---|
| **English stories** | `headline` and `body` in the wire feed | **Recommended.** This is what the sample uses and what was tested. |
| **Hindi stories, in Hindi script** | `headline` and `body` in the wire feed | **Not tested.** Evon may well handle it, but check the scripts carefully. |
| **Hindi fixes, in Hindi script** | `scripts.json` ([Step 6](#step-6-check-and-fix-the-scripts)) | **Recommended.** This is how the onion story was fixed in testing. |
| **Hindi typed in English letters** ("Hinglish" typing) | `scripts.json` | **Not recommended, and not tested.** Words may be read like English and sound wrong. |
| **Numbers** | `scripts.json` | Write them as digits (`150`, `1850`), the way Evon does. That's what was tested. |
| **A bulletin in another language** (Tamil, Marathi, English...) | Changing `language` in the feed | **Doesn't work on its own.** The Hindi instructions and opening and closing lines are in the program, so it needs a developer to change the code. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `samachar` in English letters and it turns into `समाचार` as you go.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_bulletin.py](make_bulletin.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani voice service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [wire_feed.json](wire_feed.json) | **The sample wire feed:** nine made-up English stories for a made-up station, Nagar Radio. | Only to use your own stories ([how](#use-your-own-wire-feed)) |
| [sample_scripts.json](sample_scripts.json) | **Evon's Hindi scripts from the live run**, so the free test can run without Evon. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the finished bulletin sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. `out/bulletin/` holds the bulletin, the cue sheet, the running order, Evon's scripts (`scripts.json`) and every voiced piece (`audio/`). | You may edit `out/bulletin/scripts.json` ([Step 6](#step-6-check-and-fix-the-scripts)) |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **Your key also needs Evon access**, for the rewriting step. The same key is used for both.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`15-hourly-news-bulletin`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This reads [requirements.txt](requirements.txt) and downloads what's listed. It takes under a minute.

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

No quotes and no spaces. **Leave the Evon lines** (`LLM_BASE_URL` and `LLM_MODEL`) as they are: the same Gnani key works for Evon. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's voice service. It uses Evon's saved scripts from [sample_scripts.json](sample_scripts.json), so Evon isn't called either. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Windows:**

```powershell
python dry_run.py make_bulletin.py --scripts sample_scripts.json --time 18:00 --out out/test_bulletin
```

**Mac:**

```bash
python3 dry_run.py make_bulletin.py --scripts sample_scripts.json --time 18:00 --out out/test_bulletin
```

> **Keep `--scripts sample_scripts.json` in the command.** Without it, the program would try to reach Evon instead of using the saved scripts.

**You should see** one line per piece, then a summary:

```text
   1 open                   Avinash   15.9s  नमस्कार, शाम के छह बजे हैं, आप सुन
   2 pune-ebus-depot        Avinash    8.6s  पुणे में रविवार को हिंजेवाड़ी में 
   3 pune-ebus-depot        Shivani   23.8s  यह डिपो एक साथ 150 बसों को चार्ज क
  ...
  11 close                  Avinash    6.3s  ये थे अब तक के समाचार। अगला बुलेटि
  7 stories on air, held: guwahati-ferry, chennai-beach-cleanup
  180.00s / 180s  gaps 1.20s  back-time pad 5.76s  fits
Saved bulletin_1800.wav and its cue sheet to out\test_bulletin. Billable characters: 2043 (retakes: 0). Evon: 0 calls, 0 tokens
[dry run] 11 request(s), 2043 billable characters
```

`out/test_bulletin/bulletin_1800.wav` is just beeps, because nothing was really sent. That's expected.

The test counts 2,043 characters, not 2,250. With saved scripts, the program can't add a fill story it has no script for, so the real run in Step 5 can cost a little more.

### Step 5: Make the bulletin for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python make_bulletin.py --time 18:00
```

**Mac:**

```bash
python3 make_bulletin.py --time 18:00
```

`--time 18:00` names the bulletin's hour (6 pm). It is used in the opening line ("शाम के छह बजे") and in the file names. Write it as `HH:00` in 24-hour time, like `09:00` or `21:00`.

It takes about 40 seconds and costs about ₹4. You'll see one line per piece as it is voiced. A `+` line is a fill story added to use spare time. **You should see** something like this real output:

```text
   1 open                   Avinash   16.6s  नमस्कार, शाम के छह बजे हैं, आप सुन
   2 pune-ebus-depot        Avinash    7.0s  पुणे में रविवार को हिंजेवाड़ी में
   3 pune-ebus-depot        Shivani   25.0s  यह डिपो एक साथ 150 बसों को चार्ज क
  ...
  11 close                  Avinash    7.1s  ये थे अब तक के समाचार। अगला बुलेटि
   + guwahati-ferry         Avinash   15.6s  गुवाहाटी में राज्य जल परिवहन विभाग
     filled 15.8s with guwahati-ferry
  8 stories on air, held: chennai-beach-cleanup
  180.00s / 180s  gaps 1.00s  back-time pad 0.40s  fits
Saved bulletin_1800.wav and its cue sheet to out/bulletin. Billable characters: 2250 (retakes: 0). Evon: 12 calls, 5341 tokens
```

**How to read the last three lines:**

| Line | What it means |
|---|---|
| `8 stories on air, held: ...` | How many stories made it, and which were kept for the next hour. |
| `180.00s / 180s` | The bulletin's exact length, and the slot it had to fit. |
| `gaps 1.00s` | The pause between pieces. |
| `back-time pad 0.40s` | The extra silence just before the close, so the close ends exactly on time. |
| `fits` | It ended on time. |

The live test ran in two passes on the same day. The first rendered the 11 planned pieces (2,043 characters) and left 15 s of pad, because the sample feed then had no held story. The second added two stories to the feed, reused the 11 cached pieces, and paid only for the fill story (207 characters). The output above combines the two.

### Step 6: Check and fix the scripts

**6a. Open Evon's scripts** in a text editor:

**Windows:**

```powershell
notepad out\bulletin\scripts.json
```

**Mac:**

```bash
open -e out/bulletin/scripts.json
```

It holds Evon's Hindi for every story. One story looks like this:

```json
"nashik-onion-prices:b936e1a456": {
  "place": "नाशिक",
  "headline": "लासलगांव में प्याज की थोक कीमतें गिरीं",
  "lead": "लासलगांव में प्याज की थोक कीमतें 2600 से घटकर 1850 रुपये प्रति क्विंटल हो गई हैं।",
  "voicer": "यह गिरावट सिर्फ़ एक हफ़्ते में आई है। नई खरीफ फसल के आने से आवक बढ़कर 28000 क्विंटल प्रतिदिन हो गई है। ..."
}
```

| Field | What it is | Can you change it? |
|---|---|---|
| The name before the colon (`nashik-onion-prices:b936e1a456`) | The story's `id` from the feed, plus a code made from its wire copy. | **No.** Change it and the program can't find the script, so it asks Evon again. |
| `place` | The city, in Hindi. | Yes |
| `headline` | The one line read in the opening headlines. | Yes |
| `lead` | What the anchor reads. For a story without a reporter, this is the whole story. | Yes |
| `voicer` | What the reporter reads. Empty (`""`) for a story the anchor reads alone. | Yes |

**6b. Read every story against the English** in [wire_feed.json](wire_feed.json), especially the numbers. In testing, one draft of the onion story turned "prices below Rs 2,000 do not cover the cost of growing" into "farmers do not get prices below Rs 2,000", which says the opposite. Changing the instructions to Evon fixed that, but a human check is still the rule. The first sentence of the `voicer` above was also a hand edit: Evon's draft repeated the price the lead had just given.

**6c. To fix a line,** change the Hindi between the quotes. Keep the quotes and the comma at the end of the line. If the same story is in the file more than once, change the last one: that is the one in use. **Save the file**, then run [Step 5](#step-5-make-the-bulletin-for-real) again. Only the edited piece is voiced again. If the new line is much longer or shorter, the fill story at the end may no longer fit; Evon then writes it again, so check it.

### Step 7: Listen to your result

Open the `out` folder inside this folder, then the `bulletin` folder. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **bulletin_1800.wav** | The bulletin: 180.00 seconds, 48 kHz mono. | Double-click to play. The start should sound like [sample.mp3](sample.mp3). |
| **cue_sheet_1800.csv** | Start, end, story, role, voice, speed and text for every piece. | Double-click to open in Excel, or upload it to Google Sheets. |
| **running_order_1800.json** | The stories on air, the stories held for the next hour, the gap and the pad. | Open in any text editor. |
| **scripts.json** | Evon's scripts. | Edit to fix a line ([Step 6](#step-6-check-and-fix-the-scripts)). |
| **audio** (folder) | Every voiced piece. | Nothing. They are reused next hour, so don't delete them. |

A few rows of the cue sheet look like this (times are seconds from the start of the bulletin):

| start | end | story | role | voice | speed | text |
|---|---|---|---|---|---|---|
| 0.0 | 16.56 | open | anchor | Avinash | 1.0 | नमस्कार, शाम के छह बजे हैं... |
| 17.56 | 24.6 | pune-ebus-depot | anchor | Avinash | 1.0 | पुणे में रविवार को... पुणे से ये रिपोर्ट। |
| 25.6 | 50.64 | pune-ebus-depot | reporter | Shivani | 1.0 | यह डिपो एक साथ 150 बसों को... |
| 172.48 | 172.88 | back-time pad | music bed | | | |
| 172.88 | 180.0 | close | anchor | Avinash | 1.0 | ये थे अब तक के समाचार... |

> If the Hindi text in the cue sheet looks like strange symbols in Excel, open the file in Notepad or Google Sheets instead. The file itself is fine.

**To make an MP3** like the sample, install the free tool [ffmpeg](https://ffmpeg.org/download.html) (on a Mac you can use `brew install ffmpeg`), then run (the same command on Windows and Mac):

```bash
ffmpeg -i out/bulletin/bulletin_1800.wav -t 50.64 -b:a 64k out/bulletin/bulletin_1800.mp3
```

`-t 50.64` keeps only the first 50.64 seconds. Leave it out for the whole bulletin.

### Step 8: Run it every hour

Run it at **five to the hour**. Without `--time`, the program names the next top of the hour, so the 17:55 run makes `bulletin_1800.wav`.

**Windows:** use **Task Scheduler** (not tested with this cookbook):

1. Open **Task Scheduler** from the Start menu and click **Create Task**.
2. On the **Triggers** tab, add a daily trigger starting at 00:55, then tick **Repeat task every 1 hour** for a duration of **Indefinitely**.
3. On the **Actions** tab, add **Start a program**. In **Program/script**, put the full path to `.venv\Scripts\python.exe` inside this folder. In **Add arguments**, put `make_bulletin.py --out out/bulletin`. In **Start in**, put the full path to this folder.

**Mac or a Linux server:** use cron, the built-in scheduler.

**8a. Open the schedule:**

```bash
crontab -e
```

**8b. Add one line** like this, changing the folder and the feed path to yours. Then save and close the editor.

```text
55 * * * * cd ~/Projects/15-hourly-news-bulletin && .venv/bin/python3 make_bulletin.py --feed /data/wire/latest.json --out out/bulletin >> out/cron.log 2>&1
```

| Part of the line | What it means |
|---|---|
| `55 * * * *` | At 55 minutes past every hour. |
| `cd ~/Projects/15-hourly-news-bulletin` | Go to this folder. Change it to where your folder is. |
| `.venv/bin/python3 make_bulletin.py` | Run the program with the add-ons from Step 2. |
| `--feed /data/wire/latest.json` | Where your wire system saves the latest feed. Change it to yours. |
| `>> out/cron.log 2>&1` | Save everything it prints to `out/cron.log`, so you can check it later. |

**Good to know:**

- **Keep `--out` the same every hour,** so the script and audio caches carry over.
- **Files are named by hour,** so each hour overwrites the same hour from the day before. Have your playout system pick up `bulletin_HH00.wav` at the top of the hour.
- **A failed run leaves no file behind.** Each run first deletes the files for its own hour, even before it reads the feed, so a failed run prints one `Error:` line and yesterday's bulletin never goes to air by mistake. Keep a standby bulletin or a recorded filler in the playout log for that case.

## Make it your own

### Use your own wire feed

Open [wire_feed.json](wire_feed.json) in any text editor (Notepad, TextEdit, VS Code). Change the station details and replace the stories with your own.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The settings at the top

| Setting | What it means | Rules |
|---|---|---|
| `station` | Your station's name, as it should be spoken. | Write it the way the anchor should say it, in Hindi script. |
| `language` | The bulletin's language. | Keep `hi-IN` (Hindi). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `slot_seconds` | How long the bulletin must be, in seconds. | A number with no quotes, like `180`. |
| `anchor` | The voice that reads the headlines, leads and close. | One of [the 13 voices](#the-13-voices), spelled exactly. |
| `reporters` | The voices that take turns reading the bigger stories. | A list in square brackets, like `["Shivani", "Prakash"]`. At least one. |
| `items` | The stories. | A list in square brackets, one `{ ... }` block per story, with a comma between blocks. |

#### The fields of each story

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the story. It appears in the output and the cue sheet. | No spaces. Use `-` between words, like `pune-ebus-depot`. Every story needs a different one. |
| `priority` | How important the story is. | A number with no quotes. `1` is the top story. Higher numbers are dropped or held first. |
| `category` | A label for you. | Anything, like `city` or `sport`. The program doesn't use it. |
| `dateline` | The city the story comes from. | In English, like `Pune`. |
| `voicer` | Whether the story is worth a reporter. | `true` for a reporter piece, `false` if the anchor reads it alone. No quotes. |
| `headline` | The English headline from the wire. | |
| `body` | The English story from the wire. | One line, in quotes. If the story itself contains a `"`, write it as `\"`. |

#### Example: the top of the sample feed, explained

The left side is the real start of [wire_feed.json](wire_feed.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{                                                 -> the file starts with {
  "station": "नगर रेडियो 90.8",                    -> spoken in the open and the sign-offs
  "language": "hi-IN",                            -> Hindi
  "slot_seconds": 180,                            -> a three-minute bulletin
  "anchor": "Avinash",                            -> reads the headlines, leads and close
  "reporters": ["Shivani", "Prakash"],            -> take turns on reporter stories
  "items": [                                      -> the list of stories starts here
    {                                             -> first story
      "id": "pune-ebus-depot",                    -> its short name
      "priority": 1,                              -> a top story
      "category": "city",                         -> a label for you
      "dateline": "Pune",                         -> where it happened
      "voicer": true,                             -> the anchor leads, then a reporter reads the detail
      "headline": "Pune opens its largest ...",   -> English headline
      "body": "PUNE, Nov 23: The city ..."        -> English story (shortened here)
    },                                            -> comma: another story follows
    ...                                           -> eight more stories
  ]                                               -> the list of stories ends
}                                                 -> the file ends with }
```

#### A blank template to start from

Copy this into a new file, then replace each part. It has two stories: one with a reporter and one the anchor reads alone. Add more `{ ... }` blocks for more stories, with a comma between them and no comma after the last one.

```json
{
  "station": "मेरा रेडियो 91.1",
  "language": "hi-IN",
  "slot_seconds": 180,
  "anchor": "Avinash",
  "reporters": ["Shivani", "Prakash"],
  "items": [
    {
      "id": "first-story",
      "priority": 1,
      "category": "city",
      "dateline": "Lucknow",
      "voicer": true,
      "headline": "The English headline of your top story",
      "body": "LUCKNOW, Nov 25: The English text of the story, as the wire sent it."
    },
    {
      "id": "second-story",
      "priority": 2,
      "category": "sport",
      "dateline": "Patna",
      "voicer": false,
      "headline": "The English headline of a shorter story",
      "body": "PATNA, Nov 25: The English text of the story, as the wire sent it."
    }
  ]
}
```

A three-minute bulletin fits about **seven stories** (more if few of them have a reporter), so give it at least that many, plus one or two spare ones that can be used to fill spare time. With only a few, the program still makes the bulletin, but prints `short: ... s of pad, add a story or a promo`.

The sample has nine stories in English, the way most Indian wires send them. Nagar Radio and every story in the sample feed are fictional. If your wire uses other field names, map them to these first. Nothing else depends on the feed's shape.

#### Run your own feed

Save your feed as, say, `my_feed.json` in this folder and run:

**Windows:**

```powershell
python make_bulletin.py --feed my_feed.json --time 18:00
```

**Mac:**

```bash
python3 make_bulletin.py --feed my_feed.json --time 18:00
```

**Test your own feed cheaply first.** For your own feed, Evon has to write new scripts, so this test isn't completely free: Evon uses your real key from `.env` (a few paise), but the voices are still pretended and free. It needs [Step 3](#step-3-add-your-api-key) done.

**Windows:**

```powershell
python dry_run.py make_bulletin.py --feed my_feed.json --time 18:00 --out out/test_my_feed
```

**Mac:**

```bash
python3 dry_run.py make_bulletin.py --feed my_feed.json --time 18:00 --out out/test_my_feed
```

A full real run of a fresh feed costs about ₹4.34 at most.

### Change the voices

Set `anchor` and `reporters` in your feed to any of these.

#### The 13 voices

Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops when it reaches that voice and shows you the list. Pieces already voiced are saved, so you don't pay for them again when you run it next.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few before you pick one.

### Audio tag tips for news

An **audio tag** is a word in angle brackets, like `<slow>`, that changes how the voice speaks. For news, use almost none:

- **Keep tags out of the stories.** An anchor who sighs at a price fall or sounds excited about a win is giving an opinion. This program tells Evon to write no tags at all.
- **The one `<pauses>` in the open** separates the station name from the headlines. It adds about half a second and makes the switch to news audible.
- **Let gaps be silence added by the program, not tags.** Silence is free, it's exact, and the fit step can flex it.
- **`<slow>` is the one tag worth adding by hand,** on a figure people must catch, like a helpline number or an exam date. Add it in `scripts.json` and run it again. Only that piece is voiced again.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is voiced**. Tags count as characters you pay for, angle brackets included.

## If something goes wrong

The program checks every piece before it sends anything for voicing, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `'requests'` or `'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --scripts to reuse saved scripts.` | The Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into your `.env`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another company's AI, and your Gnani key is never sent there. | Put that company's key after `LLM_API_KEY=`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error: Evon request for pune-ebus-depot failed: ...` | Evon couldn't be reached, or refused the request. | Check your internet and that your key has Evon access. Run it again. |
| `Error: Evon could not write pune-ebus-depot: ... Edit it in scripts.json by hand.` | Evon's reply failed the checks twice (a missing part, a repeated lead, or angle brackets). | Write that story's `place`, `headline`, `lead` and `voicer` in `out/bulletin/scripts.json` yourself, then run again. |
| `Error: pune-ebus-depot is not in sample_scripts.json. Run without --scripts to write it.` | You used `--scripts`, but your feed has a story the saved file doesn't, or a story's text was changed. | Run without `--scripts`, so Evon writes it. See [Run your own feed](#run-your-own-feed). |
| `Error: No story fits a 30 s slot. Raise slot_seconds.` | `slot_seconds` is too short for even one story. | Raise `slot_seconds` in your feed. |
| `Error: The bulletin is 12.3 s over even at max speed. Raise slot_seconds or cut the wire copy.` | Even with faster reading and dropped stories, it doesn't fit. | Raise `slot_seconds`, or shorten the stories in `scripts.json`. |
| `short: 20 s of pad, add a story or a promo` | The bulletin fits, but has more than 8 seconds of silence before the close. | Add more stories to the feed, or put a promo there. |
| `Error: Missing field 'priority' in an input file.` | A story or the feed is missing a field. | Add the field named in the message. Compare with [the fields of each story](#the-fields-of-each-story). |
| `Error: Expecting ',' delimiter: line 12 column 7 ...` (or another `Expecting ...` message) | The feed or `scripts.json` is not valid JSON. Common causes: a missing comma between two stories or fields, a comma after the last one, or a missing quote. | Look at the line number in the message, and the line just before it. Compare with [the blank template](#a-blank-template-to-start-from). |
| `Error: invalid literal for int() with base 10: '6pm'` | `--time` was not written as `HH:00`. | Use 24-hour time, like `--time 18:00`. |
| `Error: File not found: my_feed.json` | There is no file with that name in this folder. | Check the spelling, and that the file is saved in this folder. Windows may have hidden a `.txt` on the end. |
| `'Avinash ' is not a voice this cookbook uses` | A voice name in your feed is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag you added in `scripts.json` is misspelled. | Fix it using the [list of 13 tags](#audio-tag-tips-for-news). |
| The voice reads a Hindi word like English | A fix in `scripts.json` was typed in English letters. | Retype it in Hindi script. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  A[wire_feed.json<br/>English wire copy] --> B[running order<br/>by priority, sized to the slot]
  B --> C[Evon rewrites each story<br/>as spoken Hindi]
  C --> D[scripts.json<br/>editor can fix a line]
  D --> E[Timbre 3 voices anchor<br/>and reporters]
  E --> F{fits 180 s?}
  F -- short --> G[fill with the next<br/>held story]
  F -- over --> H[faster retake,<br/>then drop a story]
  F -- yes --> I[flex the gaps, pad<br/>before the close]
  G --> F
  H --> F
  I --> J[bulletin_1800.wav<br/>cue sheet, running order]
```

Reading it left to right:

1. **wire_feed.json** is the list of English stories.
2. **Running order.** Before anything is sent, the program picks stories by priority until the slot is full, and gives each one a target length.
3. **Evon rewrites each story as spoken Hindi**, close to the target length. Stories already rewritten in an earlier hour are reused.
4. **scripts.json** keeps Evon's Hindi, so an editor can read and fix it.
5. **Timbre 3 voices anchor and reporters.** Each piece is voiced once and saved. A piece already voiced in an earlier hour is reused for free.
6. **Fits 180 s?** The program adds up the lengths.
7. **Short:** it asks Evon for the next held story, written to fit the spare time, and adds it before the close.
8. **Over:** it re-reads the longest piece a little faster. After 3 tries, it drops the least important story. The three headline stories are never dropped.
9. **Yes:** it spreads the spare time across the pauses between pieces, and puts the rest just before the close, so the close ends exactly on time.
10. **bulletin_1800.wav, cue sheet, running order** are the finished files.

The bulletin has three parts: an open with the time, the station name and three headlines, then the stories, then a close that names the next bulletin. A story either has a reporter (the anchor reads a one-line lead and hands over, and the reporter reads the detail) or is a copy story the anchor reads alone.

## For developers: how the code works

Everything is in one file, [make_bulletin.py](make_bulletin.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API (a plain web request per clip), shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text (shorter for a faster retake), runs `make_bulletin.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. It does not fake Evon, so pass `--scripts sample_scripts.json`. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| Timing plan constants, `SHAPES` | Seconds per character, open and close length, gap limits, safety margin, retake limit, story shapes. |
| `spoken_time()` | Says the hour the way a Hindi presenter does. |
| `plan_running_order()` | Picks stories by priority and gives each part a character target. |
| `PROMPT`, `VOICER_RULE`, `COPY_RULE`, `write_story()` | The instructions to Evon and the checks on each reply. |
| `wire_key()` | The cache key for a story's script: wire copy plus length target. |
| `thinking_off()`, `llm_api_key()` | Evon settings, without sending the Gnani key to any other provider. |
| `main()` | Plans, writes scripts, builds the pieces, renders, fills or trims, back-times, and writes the WAV, cue sheet and running order. |

### Step 1: Point it at your wire feed

```json wire_feed.json
{
  "station": "नगर रेडियो 90.8",
  "language": "hi-IN",
  "slot_seconds": 180,
  "anchor": "Avinash",
  "reporters": ["Shivani", "Prakash"],
  "items": [
    {
      "id": "pune-ebus-depot",
      "priority": 1,
      "category": "city",
      "dateline": "Pune",
      "voicer": true,
      "headline": "Pune opens its largest electric bus depot",
      "body": "PUNE, Nov 23: The city transport body opened a new electric bus depot at Hinjewadi on Sunday, ..."
    }
  ]
}
```

The sample has nine stories in English, the way most Indian wires send them. Priority 1 is the top story. `voicer: true` marks a story worth a reporter. Nagar Radio and every story in the sample feed are fictional.

If your wire uses other field names, map them to these in a few lines before calling the script. Nothing else depends on the feed's shape.

### Step 2: Plan the running order

Before any request, the script picks stories by priority until the slot is full and gives each part a length target in characters:

```python
SHAPES = {                       # seconds a story of each kind takes on air
    True: {"lead": 8, "voicer": 24},   # anchor lead-in, then the reporter's piece
    False: {"lead": 15},               # copy story: the anchor reads it alone
}
```

```python
budget = feed["slot_seconds"] * (1 - SAFETY) - OPEN_SECONDS - CLOSE_SECONDS
...
stretch = budget / used  # share the spare seconds across the stories we kept
for story in chosen:
    story["targets"] = {part: round(sec * stretch / SECONDS_PER_CHAR) for part, sec in story["shape"].items()}
```

It plans at 0.08 seconds per character. The live run read Hindi news a little faster, at about 0.075, so the plan comes in short on purpose. Step 6 fills the gap with a real story.

On the sample feed, 7 stories fit the plan and 2 are held for later.

### Step 3: Rewrite wire copy for the ear with Evon

Wire copy is written to be read. A bulletin has to be heard once and understood. Evon rewrites each story in spoken Hindi and returns JSON:

```python
PROMPT = (
    "You write the hourly Hindi news bulletin for an Indian FM station. Rewrite the English wire story "
    "below as spoken Hindi for radio: short sentences, everyday Hindustani words, numbers as digits, "
    "the most important fact first. Use only facts in the wire story; never add a name, number or quote. "
    ...
    '"place": the dateline city written in Hindi;\n'
    '"headline": one line for the top-of-bulletin headlines, at most 70 characters;\n'
    '"lead": what the anchor reads, about {lead_words} words ({lead} characters){voicer_rule}'
)
```

Each reply is checked before it is used:

- **Every part is there**, and a reporter story has a voicer.
- **No angle brackets.** Evon writes no audio tags, so a made-up `<tag>` can't slip into the audio.
- **The voicer doesn't repeat the lead.** Early drafts read the same sentence twice.
- **Length is within 20% of the target.** Asking for a word count as well as a character count keeps the length close. A length miss is a soft rule: after one retry the script keeps the closer reply and lets Step 6 absorb it.

Replies are cached in `out/bulletin/scripts.json`, keyed by the wire copy and the length target. The next hour pays Evon for new or changed stories, and sometimes for a few old ones. A new story in the line-up changes every other story's length target, so `reuse_scripts()` keeps the saved scripts as long as each is within 20% of its new target and all of them together are within 5%. The ones furthest off are written again until that holds. If a story has more than one saved script, only the last one in the file is used, so a line an editor fixed isn't replaced by an older script. A script that is written again doesn't have the editor's fix in it, so check it. In a test with a pretend Evon, adding one top story to the sample feed had 3 stories written, not all of them. Scripts saved by an older version of this program are written again once if their target changes.

### Step 4: Check the scripts before air

`scripts.json` is where an editor checks the bulletin. In testing, one draft of the onion story turned "prices below Rs 2,000 do not cover the cost of growing" into "farmers do not get prices below Rs 2,000", which says the opposite. Tightening the prompt ("keep every number's meaning exactly as the wire states it") fixed that. A human check is still the rule. To fix a line, edit it in `scripts.json` and run the script again. The edited text is voiced and nothing else changes:

```json out/bulletin/scripts.json
"nashik-onion-prices:b936e1a456": {
  "place": "नाशिक",
  "headline": "लासलगांव में प्याज की थोक कीमतें गिरीं",
  "lead": "लासलगांव में प्याज की थोक कीमतें 2600 से घटकर 1850 रुपये प्रति क्विंटल हो गई हैं।",
  "voicer": "यह गिरावट सिर्फ़ एक हफ़्ते में आई है। नई खरीफ फसल के आने से आवक बढ़कर 28000 क्विंटल प्रतिदिन हो गई है। ..."
}
```

That first voicer sentence was a hand edit: Evon's draft repeated the price the lead had just given.

### Step 5: Voice the anchor and reporters

The anchor reads the open, every lead and the close. Reporter stories rotate through the `reporters` list, so two stories in a row don't sound like the same person. The script adds the hand-over and the sign-off itself, so they are the same every hour:

```python
lead = script["lead"] + (f" {place} से ये रिपोर्ट।" if story.get("voicer") else "")  # the hand-over
...
"text": f"{script['voicer']} {station}, {place}।"})  # the sign-off
```

The open says the time the way a presenter does ("शाम के छह बजे"). It carries the bulletin's only audio tag, a `<pauses>` between the station name and "मुख्य समाचार". Every piece goes through `check_tags()` before the first request.

Each piece is a separate request, saved in `out/bulletin/audio/` under a hash of its text, voice and speed. Re-running an hour, or carrying a story into the next hour, reuses the file and bills nothing.

### Step 6: Fit the slot to the frame

The rendered pieces almost never add up to exactly 180 seconds. The script fixes that in this order:

1. **Short:** if there's room for at least 6 seconds of story, Evon writes the next held story to fit the spare time and it goes in before the close.
2. **Over:** the longest piece is re-rendered faster (`speed` 1.2). After 3 retakes, the lowest-priority story is dropped. The three headline stories are never dropped.
3. **Back-time:** spare seconds go into the gaps between pieces (0.4 to 1.2 s), and the rest into a pad just before the close. The close always ends exactly on the slot, the way a presenter back-times to the news jingle.

```python
target_frames = round(slot * rate)
speech_frames = sum(len(p["frames"]) // fb for p in pieces)
gaps = len(pieces) - 2  # every join except the one before the close
gap = min(MAX_GAP, max(MIN_GAP, (slot - speech_frames / rate - MIN_GAP) / gaps))
gap_frames = round(gap * rate)
pad_frames = target_frames - speech_frames - gap_frames * gaps
```

Everything is counted in frames, not seconds, so the WAV is 8,640,000 frames at 48 kHz: 180.00 s, every time.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--feed` | `wire_feed.json` | The wire feed |
| `--time` | the next top of the hour | Bulletin hour as `HH:00`, like `18:00` |
| `--scripts` | none | Reuse saved Evon scripts from this file and skip Evon |
| `--out` | `out/bulletin` | Where the bulletin, cue sheet, running order and caches go |

Defaults are found next to the script, so it runs from any folder.

## Before it airs

- **Editorial check.** Evon can mistranslate a number, as [Step 6](#step-6-check-and-fix-the-scripts) shows. Until your desk trusts the output, have an editor read `scripts.json` before each bulletin, or at least for every new story.
- **Disclose the synthetic voices.** Listeners should know the presenters are AI voices. Say so in the station's on-air and online disclosures, and follow your broadcaster's rules and any guidelines from the Ministry of Information and Broadcasting.
- **Reporter names.** Sign-offs use the station and the place, not a person's name, so a synthetic voice is never passed off as a real journalist.
- **Wire rights.** Rewriting and broadcasting agency copy needs a licence that covers audio use. Check your wire contract.
- **Keep keys safe.** Keep keys in `.env` or a secret manager and never share or upload them.

## Cost

You pay for Timbre characters (the voices) and Evon tokens (the rewriting) on each run, but only for what changed:

| | Fresh run (sample feed) | Typical next hour |
|---|---|---|
| Timbre 3 | 2,250 characters | Open and close (about 280) plus new stories only |
| Evon | 12 calls, about 5,300 tokens (about 670 per story, retries included) | New stories only |

Gnani charges ₹18 per 10,000 Timbre characters, and tags count as characters. 24 fresh bulletins a day would be about 54,000 characters. In practice most stories run for several hours, so a station that changes three of eight stories an hour pays roughly a third of that. A fresh sample run is about ₹4.34 at most (₹4.05 Timbre, under ₹0.29 Evon), and 54,000 characters is ₹97.20 a day. [Step 4](#step-4-test-it-for-free) gives you a free Timbre count for the planned stories of the sample feed.

| Service | What it does | Price | Limit |
|---|---|---|---|
| Timbre (`timbre-v3.0`) | Text to speech (the voices) | ₹18 per 10,000 characters (₹1.80 per 1,000) | 60 requests a minute |
| Evon (`evon-v3.5`) | AI writing (the rewriting) | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input | 1 request a second, 60 a minute |

A **token** is roughly a short word or part of a word.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0` and `evon-v3.5`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Listen-to-article for publishers**, to give each story's full text an audio version on your site
- **Radio and audio ad variant generator**, for the sponsor read that runs before the bulletin

<details>
<summary><strong>Full script</strong> (the whole of make_bulletin.py, for reading on the web)</summary>

```python make_bulletin.py
"""Turn a news wire JSON feed into an hourly Hindi radio bulletin that fits its slot to the frame.

Usage:
    python3 make_bulletin.py --feed wire_feed.json --time 18:00 --out out/bulletin
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import wave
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

AUDIO = AudioConfig(sample_rate=48000)  # broadcast playout runs at 48 kHz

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


# --- Timing plan -------------------------------------------------------------------------------
SECONDS_PER_CHAR = 0.08          # plans a little long (live Hindi ran 0.075); the fill step uses the spare
CHARS_PER_WORD = 5.5             # Hindi news copy, spaces included
OPEN_SECONDS, CLOSE_SECONDS = 18, 7
MIN_GAP, MAX_GAP = 0.4, 1.2      # silence between pieces, flexed to fill the slot
SAFETY = 0.06                    # plan 6% short so the read lands under the slot, not over
MAX_RETAKES = 3                  # faster re-renders before a story is dropped
SHAPES = {                       # seconds a story of each kind takes on air
    True: {"lead": 8, "voicer": 24},   # anchor lead-in, then the reporter's piece
    False: {"lead": 15},               # copy story: the anchor reads it alone
}

HOURS = ["बारह", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ", "दस", "ग्यारह"]


def spoken_time(hour: int) -> str:
    """18 -> 'शाम के छह बजे', the way a Hindi presenter says the hour."""
    part = "रात" if hour < 4 else "सुबह" if hour < 12 else "दोपहर" if hour < 16 else "शाम" if hour < 20 else "रात"
    return f"{part} के {HOURS[hour % 12]} बजे"


def plan_running_order(feed: dict) -> tuple[list[dict], list[dict]]:
    """Pick stories by wire priority until the slot is full; give each a character target."""
    budget = feed["slot_seconds"] * (1 - SAFETY) - OPEN_SECONDS - CLOSE_SECONDS
    items = sorted(feed["items"], key=lambda i: i["priority"])  # stable: feed order breaks ties
    chosen, held, used = [], [], 0.0
    for item in items:
        shape = SHAPES[bool(item.get("voicer"))]
        cost = sum(shape.values()) + MIN_GAP * len(shape)
        if used + cost <= budget:
            chosen.append({**item, "shape": dict(shape)})
            used += cost
        else:
            held.append(item)
    if not chosen:
        raise ValueError(f"No story fits a {feed['slot_seconds']} s slot. Raise slot_seconds.")
    stretch = budget / used  # share the spare seconds across the stories we kept
    for story in chosen:
        story["targets"] = {part: round(sec * stretch / SECONDS_PER_CHAR) for part, sec in story["shape"].items()}
    return chosen, held


# --- Evon: rewrite wire copy for the ear ---------------------------------------------------------
PROMPT = (
    "You write the hourly Hindi news bulletin for an Indian FM station. Rewrite the English wire story "
    "below as spoken Hindi for radio: short sentences, everyday Hindustani words, numbers as digits, "
    "the most important fact first. Use only facts in the wire story; never add a name, number or quote. "
    "Do not read out the wire dateline or date line; name the place naturally inside a sentence. "
    "Hit the character counts closely, because the bulletin must fit its slot. "
    "Keep every number's meaning exactly as the wire states it. "
    "Do not use angle brackets, emoji or a sign-off. Reply with JSON only, with these keys:\n"
    '"place": the dateline city written in Hindi;\n'
    '"headline": one line for the top-of-bulletin headlines, at most 70 characters;\n'
    '"lead": what the anchor reads, about {lead_words} words ({lead} characters){voicer_rule}'
)
VOICER_RULE = (
    ' (the top line only);\n'
    '"voicer": what the reporter in {city} reads next, about {voicer_words} words ({voicer} characters). It must not repeat '
    'any sentence or phrase from the lead; it adds the detail the lead left out.'
)
COPY_RULE = ' (the whole story; the anchor reads it alone);\n"voicer": "".'


def wire_key(story: dict) -> str:
    """Cache key: changes when the wire copy or the length target changes."""
    raw = json.dumps([story["body"], story["targets"], bool(story.get("voicer"))], ensure_ascii=False)
    return f"{story['id']}:{hashlib.sha256(raw.encode()).hexdigest()[:10]}"


def wire_copy(story: dict) -> str:
    """Saved with each script. Changes when the wire copy changes, but not when only the length target does."""
    raw = json.dumps([story["body"], bool(story.get("voicer"))], ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:10]


def last_saved(story: dict, scripts: dict) -> tuple[str, dict]:
    """The newest saved script for this wire copy, whatever its length target was, and its key. An editor's correction
    is in the newest one, so an older script never comes back in its place."""
    saved = [(key, s) for key, s in scripts.items() if key == wire_key(story)
             or key.startswith(f"{story['id']}:") and s.get("wire") == wire_copy(story)]
    return saved[-1] if saved else ("", {})


def fits_as_fill(story: dict, scripts: dict) -> dict | None:
    """The newest saved script of a fill story, with any correction made to it, if it still fits the spare time."""
    script, want = last_saved(story, scripts)[1], sum(story["targets"].values())
    same_shape = script and bool(script["voicer"]) == bool(story["voicer"])
    return script if same_shape and 0.8 * want <= len(script["lead"]) + len(script["voicer"]) <= 1.2 * want else None


def reuse_scripts(stories: list[dict], scripts: dict) -> dict[str, dict]:
    """A new story in the feed changes the length target of every other story. Their saved scripts are kept when all
    the stories together still come within 5% of the target, so Evon isn't paid to write them again."""
    def size(script: dict) -> int:
        return len(script["lead"]) + len(script["voicer"])

    def off(story: dict) -> int:
        return abs(size(reuse[story["id"]]) - sum(story["targets"].values()))

    reuse, exact = {}, 0
    for story in stories:
        want = sum(story["targets"].values())
        key, script = last_saved(story, scripts)
        if key == wire_key(story):
            exact += size(script) - want
        elif script and 0.8 * want <= size(script) <= 1.2 * want:  # the same rule as a new script (see write_story)
            reuse[story["id"]] = script
    room = 0.05 * sum(sum(s["targets"].values()) for s in stories)
    while reuse:
        ours = [s for s in stories if s["id"] in reuse]
        if abs(exact + sum(size(reuse[s["id"]]) - sum(s["targets"].values()) for s in ours)) <= room:
            break
        del reuse[max(ours, key=off)["id"]]  # the one furthest from its target is written again
    return reuse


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


def write_story(llm, story: dict, usage: dict) -> dict:
    """Ask Evon for headline, lead and voicer. Checks shape and length, retries once."""
    targets = story["targets"]
    words = {f"{part}_words": round(chars / CHARS_PER_WORD) for part, chars in targets.items()}  # LLMs count words better
    rule = VOICER_RULE.format(city=story["dateline"], **targets, **words) if story.get("voicer") else COPY_RULE
    system = PROMPT.format(lead=targets["lead"], lead_words=words["lead_words"], voicer_rule=rule)
    want = sum(targets.values())
    note, problem, best = "", "", None
    for _ in range(2):
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.3,
                **thinking_off(),  # Evon thinks by default; rewriting one story does not need it
                response_format={"type": "json_object"},  # without it Evon sometimes ends the JSON early
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": story["body"] + note}],
            )
        except Exception as err:  # openai errors: print one Error: line, not a traceback
            if type(err).__module__.startswith("openai"):
                raise ValueError(f"Evon request for {story['id']} failed: {err}") from None
            raise
        usage["calls"] += 1
        usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
        reply = response.choices[0].message.content or ""
        match = re.search(r"\{.*\}", reply, re.S)
        try:
            script = json.loads(match.group(0)) if match else {}
        except json.JSONDecodeError:
            script = {}
        script = {k: str(script.get(k, "")).strip() for k in ("place", "headline", "lead", "voicer")}
        got = len(script["lead"]) + len(script["voicer"])
        if not script["place"] or not script["headline"] or not script["lead"] or (story.get("voicer") and not script["voicer"]):
            problem = "reply was missing a part"
        elif script["voicer"] and script["lead"][:25] in script["voicer"]:
            problem = "the voicer repeated the lead"
        elif "<" in "".join(script.values()) or ">" in "".join(script.values()):
            problem = "reply contained angle brackets"  # a made-up tag would be read out or dropped
        elif not 0.8 * want <= got <= 1.2 * want:
            problem = f"reply was {got} characters, wanted about {want}"
            # Length is a soft rule: the fit step absorbs it, so keep the closer of the two replies.
            if best is None or abs(got - want) < abs(len(best["lead"]) + len(best["voicer"]) - want):
                best = script
        else:
            return script
        note = f"\n\n(Your last reply was rejected: {problem}. Follow the rules exactly.)"
    if best is not None:
        return best
    raise ValueError(f"Evon could not write {story['id']}: {problem}. Edit it in scripts.json by hand.")


# --- Audio helpers --------------------------------------------------------------------------------
def read_wav(data: bytes):
    with wave.open(io.BytesIO(data)) as w:
        return w.getparams(), w.readframes(w.getnframes())


def frame_bytes(params) -> int:
    return params.sampwidth * params.nchannels


def seconds_of(params, frames: bytes) -> float:
    return len(frames) / frame_bytes(params) / params.framerate


def write_wav(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--feed", type=Path, default=HERE / "wire_feed.json")
    parser.add_argument("--time", help="bulletin hour as HH:00 (default: the next top of the hour)")
    parser.add_argument("--scripts", type=Path, help="reuse saved Evon scripts from this file, skip the LLM")
    parser.add_argument("--out", type=Path, default=HERE / "out/bulletin")
    args = parser.parse_args()

    hour = int(args.time.split(":")[0]) if args.time else (dt.datetime.now() + dt.timedelta(hours=1)).hour
    stamp = f"{hour:02d}00"
    for old in (f"bulletin_{stamp}.wav", f"cue_sheet_{stamp}.csv", f"running_order_{stamp}.json"):
        (args.out / old).unlink(missing_ok=True)  # never leave yesterday's bulletin for this hour on air
    feed = json.loads(args.feed.read_text(encoding="utf-8"))  # after the delete, so a broken feed can't keep the old one
    station, slot = feed["station"], float(feed["slot_seconds"])
    stories, held = plan_running_order(feed)
    reporters, voicers = feed["reporters"], 0

    # 1. Scripts: from the cache, a saved file (--scripts), or Evon.
    cache_path = args.out / "scripts.json"
    source = args.scripts or cache_path
    scripts = json.loads(source.read_text(encoding="utf-8")) if source.exists() else {}
    usage = {"calls": 0, "tokens": 0}
    llm = None

    def script_for(story: dict, required: bool = True) -> dict | None:
        nonlocal llm
        key = wire_key(story)
        if key in scripts and (args.scripts or last_saved(story, scripts)[0] == key):
            return scripts[key]
        if args.scripts:
            if required:
                raise ValueError(f"{story['id']} is not in {args.scripts}. Run without --scripts to write it.")
            return None
        if llm is None:
            TimbreClient()  # if GNANI_API_KEY is missing, say so first: every step needs it
            llm_key = llm_api_key()
            missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if llm_key else ["LLM_API_KEY"])
            if missing:
                raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --scripts to reuse saved scripts.")
            import logging

            from openai import OpenAI  # any OpenAI-compatible endpoint serving Evon

            logging.getLogger("httpx").setLevel(logging.WARNING)  # keep request URLs out of the log
            llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key,
                     max_retries=6)  # backs off and retries 429 "one request at a time" and 5xx
        new = {**write_story(llm, story, usage), "wire": wire_copy(story)}
        scripts.pop(key, None)  # so the new script goes to the end of the file: the last one is the one in use
        scripts[key] = new
        args.out.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(scripts, ensure_ascii=False, indent=2), encoding="utf-8")
        return scripts[key]

    def story_pieces(story: dict) -> list[dict]:
        """Anchor lead, plus the reporter's voicer with a sign-off. Tags checked before any request."""
        nonlocal voicers
        script, place = story["script"], story["script"]["place"]
        lead = script["lead"] + (f" {place} से ये रिपोर्ट।" if story.get("voicer") else "")  # the hand-over
        pieces = [{"story": story["id"], "role": "anchor", "voice": feed["anchor"], "text": lead}]
        if story.get("voicer"):
            reporter = reporters[voicers % len(reporters)]
            voicers += 1
            pieces.append({"story": story["id"], "role": "reporter", "voice": reporter,
                           "text": f"{script['voicer']} {station}, {place}।"})  # the sign-off
        for piece in pieces:
            check_tags(piece["text"])
        return pieces

    reuse = reuse_scripts(stories, scripts)
    for story in stories:
        story["script"] = reuse.get(story["id"]) or script_for(story)

    # 2. Build the pieces in running order: headlines, stories, close.
    top = stories[:3]
    pieces = [{"story": "open", "role": "anchor", "voice": feed["anchor"], "text":
               f"नमस्कार, {spoken_time(hour)} हैं, आप सुन रहे हैं {station}। <pauses> मुख्य समाचार। "
               + " ".join(s["script"]["headline"].rstrip("।.") + "।" for s in top)}]
    for story in stories:
        pieces += story_pieces(story)
    close = {"story": "close", "role": "anchor", "voice": feed["anchor"], "text":
             f"ये थे अब तक के समाचार। अगला बुलेटिन {spoken_time((hour + 1) % 24)}। सुनते रहिए {station}।"}
    check_tags(pieces[0]["text"])
    check_tags(close["text"])
    pieces.append(close)

    # 3. Render every piece once at normal speed.
    client = TimbreClient()
    billable, retakes, params = 0, 0, None

    def render(piece: dict, speed: float | None = None) -> None:
        """Render one piece, or reuse it from out/audio if the same text was voiced in an earlier hour."""
        nonlocal billable, params
        raw = json.dumps([piece["text"], piece["voice"], feed["language"], speed or 1.0, MODEL, AUDIO], ensure_ascii=False)
        cached = args.out / "audio" / f"{hashlib.sha256(raw.encode()).hexdigest()[:16]}.wav"
        if cached.exists():
            audio, piece["cached"] = cached.read_bytes(), True
        else:
            audio = client.synthesize(piece["text"], voice=piece["voice"], model=MODEL, language=feed["language"],
                                      speed=speed, audio_config=AUDIO, output_file=cached)
            billable += len(piece["text"])
            piece["cached"] = False
        p, frames = read_wav(audio)
        params = params or p
        piece.update(frames=frames, seconds=seconds_of(p, frames), speed=speed or 1.0)

    def render_all(new: list[dict], fill: bool = False) -> None:
        for piece in new:
            render(piece)
            print(f"  {'+' if fill else pieces.index(piece) + 1:>2} {piece['story']:<22} {piece['voice']:<8} "
                  f"{piece['seconds']:>5.1f}s{' (reused)' if piece['cached'] else ''}  {piece['text'][:34]}")

    def spoken() -> float:
        return sum(p["seconds"] for p in pieces) + MIN_GAP * (len(pieces) - 1)

    render_all(pieces)

    # 4. Under: fill the spare time with the next held story, written to fit what is left.
    while held:
        spare = slot * (1 - SAFETY / 2) - spoken() - MIN_GAP * 2
        story = held[0]
        shape = SHAPES[bool(story.get("voicer"))] if spare >= sum(SHAPES[True].values()) + 4 else {"lead": min(15, spare)}
        if shape["lead"] < 6:  # not enough room for a story worth hearing
            break
        story = {**story, "voicer": "voicer" in shape, "shape": shape,
                 "targets": {part: round(sec / SECONDS_PER_CHAR) for part, sec in shape.items()}}
        story["script"] = (None if args.scripts else fits_as_fill(story, scripts)) or script_for(story, required=False)
        if story["script"] is None:  # --scripts file has no fill story: keep the pad
            break
        held.pop(0)
        stories.append(story)
        new = story_pieces(story)
        pieces[-1:-1] = new  # just before the close
        render_all(new, fill=True)
        print(f"     filled {spare:.1f}s with {story['id']}")

    # 5. Over: speed up the longest pieces, then drop the lowest-priority story.
    while spoken() > slot:
        over = spoken() - slot
        candidates = [p for p in pieces if p["story"] not in ("open", "close") and p["speed"] < SPEEDS[-1]]
        if retakes < MAX_RETAKES and candidates:
            piece = max(candidates, key=lambda p: p["seconds"])
            render(piece, SPEEDS[-1])
            retakes += 1
            print(f"     retake {piece['story']:<15} speed {piece['speed']:<4} -> {piece['seconds']:.1f}s")
        else:
            droppable = stories[3:]  # the top three are already in the headlines
            if not droppable:
                raise ValueError(f"The bulletin is {over:.1f} s over even at max speed. Raise slot_seconds or cut the wire copy.")
            drop = max(reversed(droppable), key=lambda s: s["priority"])  # lowest priority, latest in the feed
            stories.remove(drop)
            held.insert(0, drop)
            pieces = [p for p in pieces if p["story"] != drop["id"]]
            print(f"     dropped {drop['id']} to fit the slot")

    # 6. Back-time: spare time goes into the gaps first, then into a pad before the close,
    # so the close always ends exactly on the slot.
    rate, fb = params.framerate, frame_bytes(params)
    target_frames = round(slot * rate)
    speech_frames = sum(len(p["frames"]) // fb for p in pieces)
    gaps = len(pieces) - 2  # every join except the one before the close
    gap = min(MAX_GAP, max(MIN_GAP, (slot - speech_frames / rate - MIN_GAP) / gaps))
    gap_frames = round(gap * rate)
    pad_frames = target_frames - speech_frames - gap_frames * gaps

    cue, chunks, at = [], [], 0
    for n, piece in enumerate(pieces):
        if n == len(pieces) - 1:
            cue.append({"start": round(at / rate, 2), "end": round((at + pad_frames) / rate, 2), "story": "back-time pad",
                        "role": "music bed", "voice": "", "speed": "", "text": ""})
            chunks.append(b"\x00" * pad_frames * fb)
            at += pad_frames
        elif n:
            chunks.append(b"\x00" * gap_frames * fb)
            at += gap_frames
        length = len(piece["frames"]) // fb
        cue.append({"start": round(at / rate, 2), "end": round((at + length) / rate, 2), "story": piece["story"],
                    "role": piece["role"], "voice": piece["voice"], "speed": piece["speed"], "text": piece["text"]})
        chunks.append(piece["frames"])
        at += length
    assert at == target_frames

    args.out.mkdir(parents=True, exist_ok=True)
    write_wav(args.out / f"bulletin_{stamp}.wav", params, b"".join(chunks))
    with open(args.out / f"cue_sheet_{stamp}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(cue[0]))
        writer.writeheader()
        writer.writerows(cue)
    pad = pad_frames / rate
    status = "fits" if pad <= 8 else f"short: {pad:.0f} s of pad, add a story or a promo"
    (args.out / f"running_order_{stamp}.json").write_text(json.dumps({
        "station": station, "hour": f"{hour:02d}:00", "slot_seconds": slot, "seconds": at / rate,
        "gap_seconds": round(gap_frames / rate, 2), "back_time_pad_seconds": round(pad, 2), "status": status,
        "stories": [s["id"] for s in stories], "held_for_next_hour": [s["id"] for s in held],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"  {len(stories)} stories on air, held: {', '.join(s['id'] for s in held) or 'none'}")
    print(f"  {at / rate:.2f}s / {slot:.0f}s  gaps {gap_frames / rate:.2f}s  back-time pad {pad:.2f}s  {status}")
    print(f"Saved bulletin_{stamp}.wav and its cue sheet to {args.out}. Billable characters: {billable}"
          f" (retakes: {retakes}). Evon: {usage['calls']} calls, {usage['tokens']} tokens")


if __name__ == "__main__":
    run(main)
```

</details>
