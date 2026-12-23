# Radio and audio ad variant generator

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn one short ad script into five spoken versions, from warm to urgent, each checked against the 15 or 30 second slot it has to fit.

> **Hear the result first:** open [sample.mp3](sample.mp3). It plays all five versions in order (warm, energetic, calm premium, conversational, urgent offer), 76 seconds in all, made from the script in [ad.json](ad.json).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹1.54 to run the sample (855 characters) |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). English should work too, but was not tested. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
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

When you buy radio or audio ad time, you buy a **slot**: usually 15 or 30 seconds. Your ad must fit inside it.

**You give it one small file** ([ad.json](ad.json)) with your ad script in three parts, plus a few settings:

| Part | What it is | Example from the sample |
|---|---|---|
| **The hook** | The opening line that grabs attention. | `सुबह की पहली चुस्की, और दिन बन गया!` ("The first sip of the morning, and the day is made!") |
| **The body** | The message, like what's on offer. | A free steel cup with every pack this Diwali |
| **The call to action** | What you want the listener to do. | `आज ही लाइए।` ("Bring it home today.") |
| **The settings** | The voice, the language and the slot length. | Voice **Avinash**, Hindi, 15 seconds |

It sends each part to Gnani's text-to-speech service (called **Timbre 3**) in five different **deliveries**, or styles: warm, energetic, calm premium, conversational and urgent offer. Each delivery uses small **audio tags** like `<giggle>` or `<excited>`, and its own speaking speed.

**You get:**

| You get | What it is |
|---|---|
| **One audio file per delivery** | Five WAV files, so you can test which one works best with listeners (an **A/B test**). |
| **A slot check** | Each version is measured against your slot. If it runs too long, it is made once more, spoken a little faster. |
| **summary.csv** | A small table that says which versions fit and are ready to send to the radio station. It opens in Excel or Google Sheets. |

## Why is the sample in Hindi?

**Why Hindi?** Radio and audio ads in India reach the most listeners in Hindi, and Timbre 3 is built for Indian languages. So the sample is a 15-second Hindi ad for a Diwali offer from a made-up tea brand, *सुनहरी चाय* (Sunehri Chai, "golden tea").

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("aaj hi laiye") can be read in more than one way, so the voice may guess wrong.

**This cookbook does not translate.** It voices your words exactly as written. To make an ad in another language, write the script in that language.

**What you can write, and what to expect:**

| What you write | Example | Set `language` in [ad.json](ad.json) to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `"cta": "आज ही लाइए। सुनहरी चाय, हर घूँट में घर।"` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **English** | `"cta": "Get yours today. Sunehri Chai, home in every sip."` | `en-IN` (Indian English) | Should work, but **not tested** with this cookbook. Run the [free test](#step-4-test-it-for-free), then one real run, and listen. |
| **Hindi, typed in English letters** ("Hinglish" typing) | `"cta": "Aaj hi laiye."` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype it in Hindi script instead (tip below). |
| **Hindi with a brand name or English word** | `"सुनहरी चाय"` instead of `"Sunehri Chai"` | `hi-IN` | Write the brand name in Hindi script too, like the sample does, so the whole line is read in one smooth voice. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `aaj` in English letters and it turns into `आज` as you go. Paste the result into your file.

Other Indian languages, such as Tamil (`ta-IN`), Bengali (`bn-IN`) or Marathi (`mr-IN`), are written the same way: in that language's own script, with the matching code in `language`. These have **not been tested** with this cookbook either, so listen to one real run before you send anything to a station.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [ad_variants.py](ad_variants.py) | **The program itself.** You run this. It also holds the five deliveries. | No, unless you want a new delivery ([how](#add-your-own-delivery)) |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [ad.json](ad.json) | **The ad:** a 15-second Hindi ad for a Diwali offer from a made-up tea brand, plus the voice, language and slot length. | Yes, to make your own ad ([how](#write-your-own-ad)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the five versions sound like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your ad versions and summary are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`06-ad-variants`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

No quotes and no spaces. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Where to type this:** in the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python dry_run.py ad_variants.py --out out/test_ad_variants
```

**Mac:**

```bash
python3 dry_run.py ad_variants.py --out out/test_ad_variants
```

**You should see** one line per version, then a summary:

```text
  warm             14.1s / 15s  speed 1.0   fits
  energetic        14.7s / 15s  speed 1.0   fits
  calm_premium     14.5s / 15s  speed 1.0   fits
  ...
Saved 5 variants to out\test_ad_variants. Billable characters: 855
[dry run] 15 request(s), 855 billable characters
```

The files in `out/test_ad_variants` are just beeps, because nothing was really sent. That's expected. The lengths are a guess, so the real run can show different speeds and a slightly different character count. (On a Mac the folder is shown with `/` instead of `\`.)

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python ad_variants.py
```

**Mac:**

```bash
python3 ad_variants.py
```

This takes about a minute and costs about ₹1.54. **You should see** one line per version as it's made:

```text
  warm             13.2s / 15s  speed 1.0   fits
  energetic        13.4s / 15s  speed 1.0   fits
  calm_premium     14.2s / 15s  speed 1.0   fits
  conversational   14.1s / 15s  speed 1.0   fits
  urgent_offer     12.1s / 15s  speed 1.2   fits
Saved 5 variants to out/ad_variants. Billable characters: 855
```

Each line shows the version, its length against the slot, the speed it was spoken at (`1.0` is normal), and its status. A version that comes out too long is made once more, faster, and that second take is billed too.

### Step 6: Listen to your result

Open the `out` folder inside this folder, then `ad_variants`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **Five WAV files**, like `sunehri_chai_diwali_warm.wav` | One file per version. The name is the ad's `id` plus the delivery. | Double-click to play. Together they should sound like [sample.mp3](sample.mp3). |
| **summary.csv** | One row per version: file, length in seconds, slot, speed and status. | Double-click to open in Excel, or upload it to Google Sheets. |

The `status` column tells you what to do:

| Status | Meaning |
|---|---|
| `fits` | Within 3 seconds of the slot. Ready to send to the station. |
| `short, room for a music tail` | More than 3 seconds spare. Add a jingle or a sound at the end. |
| `over slot` | Still too long, even at the fastest speed. Cut words from the body. |

## Make it your own

### Write your own ad

Open [ad.json](ad.json) in any text editor (Notepad, TextEdit, VS Code) and replace the values with your own.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The fields in ad.json

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the ad. | No spaces. Every file name starts with it, like `sunehri_chai_diwali_warm.wav`. |
| `language` | The language the script is written in. | `hi-IN` means Hindi. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) for other codes. |
| `voice` | The voice that reads every version. | One of the [13 voices](#the-13-voices). Spelling and capital letters matter. |
| `slot_seconds` | The length of your slot. | A number like `15` or `30`, with no quotes. |
| `deliveries` | Which of the five styles to make. | Any of `warm`, `energetic`, `calm_premium`, `conversational`, `urgent_offer`, in quotes, separated by commas. If you leave this line out, all five are made. |
| `script` | Your ad, in three parts. | Must have `hook`, `body` and `cta` (call to action). **Don't add tags here.** Each delivery adds its own. |

#### Example: what the sample file means

The left side is exactly what's in [ad.json](ad.json) (the Hindi is shortened with `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{                                                   -> the file starts with {
  "id": "sunehri_chai_diwali",                      -> files are called sunehri_chai_diwali_warm.wav and so on
  "language": "hi-IN",                              -> the script is in Hindi
  "voice": "Avinash",                               -> every version is read by Avinash
  "slot_seconds": 15,                               -> each version must fit in 15 seconds (no quotes)
  "deliveries": ["warm", "energetic", ...],         -> make these styles
  "script": {                                       -> the ad itself starts
    "hook": "सुबह की पहली चुस्की, और दिन बन गया!",       -> spoken first
    "body": "असम के बागानों की सुनहरी चाय। ...",          -> 0.35 s pause, then the offer
    "cta": "आज ही लाइए। सुनहरी चाय, हर घूँट में घर।"      -> 0.35 s pause, then the call to action (no comma: last part)
  }                                                 -> the ad ends
}                                                   -> the file ends
```

Sunehri Chai is a made-up brand used for this example.

#### A blank template to start from

Copy this into a new file called, say, `my_ad.json`, then replace each part. This one is in English, so `language` is `en-IN` (English was not tested with this cookbook, so listen before you use it). It makes only three of the five deliveries, for a 30-second slot.

```json
{
  "id": "green_cycle_launch",
  "language": "en-IN",
  "voice": "Shivani",
  "slot_seconds": 30,
  "deliveries": ["warm", "energetic", "urgent_offer"],
  "script": {
    "hook": "Stuck in traffic again?",
    "body": "Green Cycle electric bikes get you across town in half the time, and charge from any plug at home.",
    "cta": "Book a free test ride today. Green Cycle, the easy way to work."
  }
}
```

Keep the quotes, commas and brackets exactly as they are.

#### Run your own ad

To keep the sample and use a new file instead, save your ad as, say, `my_ad.json` in this folder and run:

**Windows:**

```powershell
python ad_variants.py --ad my_ad.json --out out/my_ad
```

**Mac:**

```bash
python3 ad_variants.py --ad my_ad.json --out out/my_ad
```

Your versions and `summary.csv` are saved in `out/my_ad`.

To test your ad for free first, put `dry_run.py` before `ad_variants.py`, the same way as in [Step 4](#step-4-test-it-for-free):

**Windows:**

```powershell
python dry_run.py ad_variants.py --ad my_ad.json --out out/test_my_ad
```

**Mac:**

```bash
python3 dry_run.py ad_variants.py --ad my_ad.json --out out/test_my_ad
```

### Going regional

Swap `language` and `voice` to reach listeners in their own language. Write the script in the target language, in its own script. This cookbook voices your words and **does not translate them**. Other languages were not tested with this cookbook, so listen to one real run first.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own script before you pick one.

### Add your own delivery

The five deliveries live near the bottom of [ad_variants.py](ad_variants.py), in a part called `DELIVERIES`:

```python
DELIVERIES = {
    "warm":           {"hook": "<giggle>", "body": "<whispers>", "cta": "", "speed": 1.0},
    "energetic":      {"hook": "<laugh>", "body": "<excited>", "cta": "<excited>", "speed": 1.0},
    "calm_premium":   {"hook": "<slow>", "body": "<whispers>", "cta": "<slow>", "speed": 1.0},
    "conversational": {"hook": "<giggle>", "body": "", "cta": "<pauses>", "speed": 1.0},
    "urgent_offer":   {"hook": "<excited>", "body": "<excited>", "cta": "<pauses>", "speed": 1.2},
}
```

| Part | What it means | Rules |
|---|---|---|
| The name (`"warm"`) | What you put in `deliveries` in [ad.json](ad.json). | Small letters and `_`, no spaces. |
| `hook`, `body`, `cta` | The tag put in front of that part of the script. | One of the [13 tags](#add-feelings-with-audio-tags), or `""` for no tag. |
| `speed` | How fast it is spoken. `1.0` is normal. | `0.8` (slower), `1.0` or `1.2` (faster). Timbre 3 has no speeds in between. |

To add one, copy a line, give it a new name, and change the tags and speed. Then add the new name to `deliveries` in your ad file. This means editing the program, so **make a copy of the file first**.

### Add feelings with audio tags

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

Each part of the ad is sent separately, so a tag only affects its own part. An `<excited>` body never spills into a calm call to action.

### Audio tag tips for ads

- **The hook sets the delivery,** so put your strongest tag there.
- **`<pauses>` right before the call to action** makes the brand name land. It adds roughly 0.4 to 0.7 seconds, so budget for it in a 15 second slot.
- **Keep `<excited>` for offers with a deadline.** On a premium brand it can sound pushy.
- **Make every version with the same voice** so your A/B test measures the delivery and nothing else.

### Save as MP3

The program saves WAV files. To make an MP3, install the free tool [ffmpeg](https://ffmpeg.org/download.html), then run (the same command on Windows and Mac):

```bash
ffmpeg -i out/ad_variants/sunehri_chai_diwali_warm.wav -b:a 128k out/ad_variants/sunehri_chai_diwali_warm.mp3
```
## If something goes wrong

The program checks your file before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Missing field 'cta' in an input file.` | A field is missing from your ad file, or a name in `deliveries` isn't one of the five (then the message shows that name, like `'loud'`). | Add the field named in the message, or fix the delivery name. See [The fields in ad.json](#the-fields-in-adjson). |
| `Error: could not convert string to float: 'fifteen'` | `slot_seconds` is not a number. | Write a number like `15`, with no words. |
| `Error: Expecting ',' delimiter: line 5 column 3 ...`, `Illegal trailing comma ...` or `Expecting property name enclosed in double quotes` | The ad file has a missing or extra comma, quote or bracket. The line number tells you where to look. | Check that line and the one before it. Every line inside `{...}` except the last needs a comma, and every name and text needs straight double quotes (`"`). |
| `Error: File not found: my_ad.json` | The file name after `--ad` is wrong, or the file isn't in this folder. | Check the spelling, and that the file is saved in this folder (not as `my_ad.json.txt`). |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in your script or in a delivery is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `'Avinash ' is not a voice this cookbook uses` | The voice name in your ad file is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `over slot` at the end of a line | Not an error. That version is still too long, even spoken at the fastest speed. | Cut words from the body, or use a longer slot. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice sounds wrong or reads Hindi words like English | The script is Hindi typed in English letters, or `language` doesn't match the script. | Write Hindi in Hindi script and check `language` in your ad file. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[ad.json<br/>hook, body, call to action] --> B[Add each delivery's<br/>tags and speed]
  B --> C[Send each part<br/>to Timbre 3]
  C --> D[Join the three parts<br/>with a short gap]
  D --> E{Fits the slot?}
  E -- no --> F[Make it once more<br/>a little faster]
  E -- yes --> G[out/ad_variants/<br/>one WAV per delivery]
  F --> G
  G --> H[summary.csv]
```

Reading it left to right:

1. **ad.json** holds your script in three parts, the voice and the slot length.
2. **Add each delivery's tags and speed.** For each delivery, the program puts that delivery's tag in front of each part, and checks every tag before spending anything.
3. **Send each part to Timbre 3.** The hook, body and call to action go to Gnani's service as three separate requests, so a tag never spills into the next part.
4. **Join the three parts with a short gap** of 0.35 seconds. This gap is added on your computer, so it's free.
5. **Fits the slot?** The program measures the joined version against `slot_seconds`.
6. **Make it once more, a little faster.** If it's too long, the whole version is made again at the next faster speed (`1.0` or `1.2`). This second take is billed too.
7. **One WAV per delivery** lands in the `out/ad_variants` folder.
8. **summary.csv** lists every version with its length, speed and status.

## For developers: how the code works

Everything is in one file, [ad_variants.py](ad_variants.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. (REST means one request in, one finished audio file back.) It retries empty audio and fixes the WAV header. `SPEEDS` (0.8, 1.0 and 1.2, the only speeds Timbre 3 supports) is set here. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text (shorter at a faster speed), runs `ad_variants.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `AUDIO`, `PART_GAP_MS`, `PARTS` | The output format (44.1 kHz WAV), the 350 ms gap between parts, and the three part names. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `read_wav()`, `silence()`, `seconds()`, `write_wav()` | Small helpers to read a clip, make silence, measure length and save a WAV. |
| `DELIVERIES` | The five deliveries: a tag per part plus a speed. |
| `main()` | Checks tags, renders each delivery, retakes it faster if it overruns, and writes the WAVs and `summary.csv`. |

### How a delivery works

A delivery is a tag for each part of the script plus a speaking speed. Each part is sent as its own request, so a `<excited>` body never leaks into a calm call to action. The parts are joined with a short gap. If the take runs over the slot, it is rendered once more at a faster speed.

### Step 1: Write the script in three parts

```json ad.json
{
  "id": "sunehri_chai_diwali",
  "language": "hi-IN",
  "voice": "Avinash",
  "slot_seconds": 15,
  "deliveries": ["warm", "energetic", "calm_premium", "conversational", "urgent_offer"],
  "script": {
    "hook": "सुबह की पहली चुस्की, और दिन बन गया!",
    "body": "असम के बागानों की सुनहरी चाय। इस दिवाली हर पैक के साथ स्टील का कप मुफ़्त।",
    "cta": "आज ही लाइए। सुनहरी चाय, हर घूँट में घर।"
  }
}
```

Sunehri Chai is a fictional brand used for this example.

### Step 2: Define the deliveries

```python
DELIVERIES = {
    "warm":           {"hook": "<giggle>", "body": "<whispers>", "cta": "", "speed": 1.0},
    "energetic":      {"hook": "<laugh>", "body": "<excited>", "cta": "<excited>", "speed": 1.0},
    "calm_premium":   {"hook": "<slow>", "body": "<whispers>", "cta": "<slow>", "speed": 1.0},
    "conversational": {"hook": "<giggle>", "body": "", "cta": "<pauses>", "speed": 1.0},
    "urgent_offer":   {"hook": "<excited>", "body": "<excited>", "cta": "<pauses>", "speed": 1.2},
}
```

Add your own. A delivery is just three tags and a number.

### Step 3: Render and fit the slot

Every request names the Timbre 3 model, set once as `MODEL` at the top of the script.

```python
params, frames, length = render(name, speed)
if length > target and speed < SPEEDS[-1]:  # over the slot: one more take, at the next speed that should fit
    need = speed * length / target * 1.02
    speed = next((s for s in SPEEDS if s >= need), SPEEDS[-1])
    params, frames, length = render(name, speed)
```

Each take gets one of three statuses:

| Status | Meaning |
|---|---|
| `fits` | Within 3 seconds of the slot. Ready to traffic |
| `short, room for a music tail` | More than 3 seconds spare. Add a jingle or a sting |
| `over slot` | Still too long at max speed. Cut words from the body |

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--ad` | `ad.json` | The ad file |
| `--out` | `out/ad_variants` | The folder to save the WAVs and `summary.csv` in |

Defaults are found next to the script, so it runs from any folder.

## Before it airs

Ad claims such as "free with every pack" need sign-off from the brand and should follow ASCI guidelines in India (ASCI is the Advertising Standards Council of India). If the ad uses a synthetic voice in a context where listeners could mistake it for a real person, follow your platform's disclosure rules.

## Cost

Gnani charges ₹18 per 10,000 characters, and tags count as characters (angle brackets included). Each version costs the script's length plus its tags, and a faster retake is billed again. The sample run was 855 characters, so it costs about ₹1.54. Five versions of a 15 second spot come to roughly 850 to 1,050 characters, depending on how many need a retake: about ₹1.53 to ₹1.89. [Step 4](#step-4-test-it-for-free) gives you a close count before you spend anything.

| Service | What it does here | Price |
|---|---|---|
| Timbre 3 (`timbre-v3.0`) | Speaks each part of each version | ₹18 per 10,000 characters (₹1.80 per 1,000) |

The 0.35 second gaps between parts are added on your computer, so they're free.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Create an audio host for a quiz app**, for sponsor reads inside a game
- **Indic character bot**, for a branded character on Telegram
- **Brand pronunciation management**, so the brand name sounds the same in every ad and language

<details>
<summary><strong>Full script</strong> (the whole of ad_variants.py, for reading on the web)</summary>

```python ad_variants.py
"""Render one radio or audio ad script in several deliveries and check each against the slot length.

Usage:
    python3 ad_variants.py --ad ad.json --out out/ad_variants
"""

from __future__ import annotations

import argparse
import csv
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

AUDIO = AudioConfig(sample_rate=44100)
PART_GAP_MS = 350
PARTS = ("hook", "body", "cta")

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


def read_wav(data: bytes):
    with wave.open(io.BytesIO(data)) as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    if not frames and len(data) > 44:  # some streamed WAVs carry a zero data size
        frames = data[44:]
    return params, frames


def silence(params, ms: int) -> bytes:
    return b"\x00" * int(params.framerate * ms / 1000) * params.sampwidth * params.nchannels


def seconds(params, frames: bytes) -> float:
    return len(frames) / (params.framerate * params.sampwidth * params.nchannels)


def write_wav(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames)


# A delivery is a tag for each part of the script plus a speaking speed.
# Each part is its own request, so a tag never leaks into the next part.
DELIVERIES = {
    "warm":           {"hook": "<giggle>", "body": "<whispers>", "cta": "", "speed": 1.0},
    "energetic":      {"hook": "<laugh>", "body": "<excited>", "cta": "<excited>", "speed": 1.0},
    "calm_premium":   {"hook": "<slow>", "body": "<whispers>", "cta": "<slow>", "speed": 1.0},
    "conversational": {"hook": "<giggle>", "body": "", "cta": "<pauses>", "speed": 1.0},
    "urgent_offer":   {"hook": "<excited>", "body": "<excited>", "cta": "<pauses>", "speed": 1.2},
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ad", type=Path, default=HERE / "ad.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/ad_variants")
    args = parser.parse_args()

    ad = json.loads(args.ad.read_text(encoding="utf-8"))
    target = float(ad["slot_seconds"])
    chosen = ad.get("deliveries", list(DELIVERIES))
    for name in chosen:
        for part in PARTS:
            check_tags(f"{DELIVERIES[name][part]} {ad['script'][part]}")

    client = TimbreClient()
    billable = 0

    def render(name: str, speed: float):
        nonlocal billable
        params, frames = None, []
        for part in PARTS:
            text = f"{DELIVERIES[name][part]} {ad['script'][part]}".strip()
            audio = client.synthesize(text, voice=ad["voice"], model=MODEL, language=ad["language"],
                                      speed=speed, audio_config=AUDIO)
            billable += len(text)
            p, f = read_wav(audio)
            if params is None:
                params = p
            else:
                frames.append(silence(params, PART_GAP_MS))
            frames.append(f)
        joined = b"".join(frames)
        return params, joined, seconds(params, joined)

    summary = []
    for name in chosen:
        speed = DELIVERIES[name]["speed"]
        params, frames, length = render(name, speed)
        if length > target and speed < SPEEDS[-1]:  # over the slot: one more take, at the next speed that should fit
            need = speed * length / target * 1.02
            speed = next((s for s in SPEEDS if s >= need), SPEEDS[-1])
            params, frames, length = render(name, speed)
        status = "over slot" if length > target else ("fits" if target - length <= 3 else "short, room for a music tail")
        path = args.out / f"{ad['id']}_{name}.wav"
        write_wav(path, params, frames)
        summary.append({"variant": name, "file": path.name, "seconds": round(length, 2),
                        "slot": target, "speed": speed, "status": status})
        print(f"  {name:<15} {length:>5.1f}s / {target:.0f}s  speed {speed:<4}  {status}")

    with open(args.out / "summary.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    print(f"Saved {len(summary)} variants to {args.out}. Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
```

</details>
