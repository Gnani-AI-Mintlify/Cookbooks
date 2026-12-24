# Manage brand pronunciation across languages

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Keep one list of how your brand names should be said in each language, approve each one by ear, and have every voice recording follow it.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 42 seconds: EMI and Flexipay heard as written and then with the approved spelling, followed by the six lines of [script.json](script.json), in Hindi and Tamil, read through the approved list.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time, plus the time to listen and decide |
| **Cost** | About ₹1.28 for the sample (₹1.26 for the voice, about 700 characters, and ₹0.02 for the spelling suggestions) |
| **Difficulty** | Intermediate. There are three separate commands, and you make decisions on a web page between them. No coding needed. |
| **Language of the sample** | Hindi and Tamil, each in its own script (देवनागरी and தமிழ்), with brand names in English letters. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser (Chrome, Edge, Firefox or Safari), for the audition page |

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
11. [Cost](#cost)
12. [Next steps](#next-steps)

## What this does, in plain words

A text-to-speech voice has to guess how to say a made-up brand name like "Kredilo" or an acronym like "KYC". It often guesses wrong, and differently in Hindi and Tamil. This cookbook fixes that once, in one place, for every recording.

The central idea is a **lexicon**: a list, one per language, of each brand name or acronym and how it should be spoken, written in that language's own script. For example, `KYC` is said `के वाई सी` (letter by letter) in Hindi.

Each entry in a lexicon has a **status**:

| Status | What it means | Used in recordings? |
|---|---|---|
| `pending` | Not checked by a person yet. | No. The name is read as written, and flagged. |
| `approved` | A person listened and said yes. | **Yes** |
| `rejected` | A person listened and said no. | No. The name is read as written, and flagged. |

**You give it two kinds of file:**

| File | What's in it | Example |
|---|---|---|
| **The lexicons** (one per language, in the `lexicon` folder) | Each brand name, how to say it, and its status. | `KYC` is said `के वाई सी`, approved |
| **The script** ([script.json](script.json)) | The lines to record, with brand names written the normal way, in English letters. | `Kredilo app में अपना KYC दो मिनट में पूरा करें।` |

**There are three steps, each one command:**

| Step | What happens | What you get |
|---|---|---|
| **1. Audition** | For every pending entry, Gnani's text-to-speech service (called **Timbre 3**, which turns written text into speech) reads a short sentence twice: once with the name as written, and once with the lexicon's spelling. If an entry has no spelling yet, **Evon**, Gnani's AI writing model, suggests one first. | A web page per language where you play both versions and choose. |
| **2. Apply** | You save your decisions from the page. The program writes them into the lexicon, with your name and the date, and raises its version number by one. | An updated lexicon file. |
| **3. Render** | Your script is voiced through the lexicon. Only approved spellings are used. Anything not approved is flagged, so you find it before a listener does. | One audio file per line, and a record (`manifest.json`) of exactly what was said. |

Copywriters never type phonetic spellings, and a fix made once reaches every future recording in that language.

## Which languages does this work with?

**Why Hindi and Tamil?** The sample brand, Kredilo, is a made-up payments app that advertises in more than one Indian language. Hindi and Tamil are written in different scripts, so they show why each language needs its own lexicon: the same name is spelled `क्रेडीलो` in Hindi and `க்ரெடீலோ` in Tamil.

**Why are the spellings in Hindi and Tamil script, not English letters?** The voice reads exactly what you write. In a language's own script, every letter tells the voice how the word should sound. That is the whole point of the lexicon: `Kredilo` in English letters leaves the voice to guess, while `क्रेडीलो` does not.

**What was tested:** Hindi (`hi-IN`) and Tamil (`ta-IN`), the two languages in the sample. The program also accepts these, but they have **not been tested** with this cookbook:

| Code | Language | Script for the spellings |
|---|---|---|
| `hi-IN` | Hindi | Devanagari (देवनागरी). **Tested.** |
| `ta-IN` | Tamil | Tamil (தமிழ்). **Tested.** |
| `mr-IN` | Marathi | Devanagari. Not tested. |
| `te-IN` | Telugu | Telugu. Not tested. |
| `kn-IN` | Kannada | Kannada. Not tested. |
| `ml-IN` | Malayalam | Malayalam. Not tested. |
| `bn-IN` | Bengali | Bengali. Not tested. |
| `gu-IN` | Gujarati | Gujarati. Not tested. |
| `pa-IN` | Punjabi | Gurmukhi. Not tested. |

English (`en-IN`) is not on the list: the audition step refuses it.

**What you can write in your script, and what to expect:**

| What you write | Example | What to expect |
|---|---|---|
| **The line in its own script, with brand names in English letters** | `Kredilo app में अपना KYC ...` | **Recommended.** This is what the sample does and what was tested. The lexicon finds `Kredilo` and `KYC` and swaps in the approved spellings. |
| **A brand name with different capital letters** | `kredilo` or `KREDILO` | **Not matched.** The lexicon only finds the name written exactly as in its `term`, with the same capitals. Write it the same way every time. |
| **A brand name already typed in Hindi or Tamil script** | `क्रेडीलो app में ...` | Read as written. The lexicon doesn't touch it, so it gets no check. Better to write `Kredilo` and let the lexicon do it. |
| **The whole line in English letters** ("Hinglish" typing) | `Kredilo app mein apna KYC ...` | **Not recommended, and not tested.** The Hindi words may be read like English. |
| **Everyday English words** | `app`, `UPI`, `EMI` | Lowercase words like `app` are read as written and not flagged. Words with a capital letter (`UPI`, `RBI`) are flagged until they are in the lexicon. |

> **Tip: typing in Hindi or Tamil script without that keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the keyboards built into Windows, Mac or your phone. You type in English letters and it turns into the language's script as you go.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [brand_lexicon.py](brand_lexicon.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| `lexicon/` | **The lexicons**, one file per language: [lexicon/hi-IN.json](lexicon/hi-IN.json) (Hindi) and [lexicon/ta-IN.json](lexicon/ta-IN.json) (Tamil). The `apply` step updates them. | Yes, to add your own brand names ([how](#add-your-own-brand-names)) |
| [script.json](script.json) | **The lines to voice:** six short ad lines in Hindi and Tamil for a made-up brand, Kredilo. | Yes, for your own lines ([how](#voice-your-own-lines)) |
| [audition_template.html](audition_template.html) | **The design of the audition page.** | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. `out/audition/` holds the audition pages and clips. `out/render/` holds the finished audio and `manifest.json`. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons), your API key and a web browser.

## Before you start (one time only)

You need four things. If you have already done the first three for another cookbook, skip to [4. A web browser](#4-a-web-browser).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. Evon access on that key is needed only for spelling suggestions. Without it, add `--no-suggest` to the audition command and write each spelling yourself.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`16-brand-pronunciation`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. A web browser

Chrome, Edge, Firefox or Safari, for the audition page in [Step 6](#step-6-listen-and-decide-on-the-audition-page). The page is a file on your computer, so no server is needed.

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

This runs the audition and render steps against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** The test doesn't change your lexicon files.

**4a. Test the audition.** `--no-suggest` skips Evon, because the pretend service can't write spellings. **Keep it in the command.**

**Windows:**

```powershell
python dry_run.py brand_lexicon.py audition --no-suggest --out out/test_audition
```

**Mac:**

```bash
python3 dry_run.py brand_lexicon.py audition --no-suggest --out out/test_audition
```

**You should see:**

```text
  hi-IN EMI            ई एम आई            from lexicon
  hi-IN NBFC           एन बी एफ सी        from lexicon
  hi-IN Flexipay       skipped: no spelling yet (add 'say' or let Evon suggest)
  ta-IN KYC            கே வை சி           from lexicon
  ta-IN Flexipay       skipped: no spelling yet (add 'say' or let Evon suggest)
Saved audition pages to out\test_audition/LANG/index.html. Billable characters: 174.
[dry run] 6 request(s), 174 billable characters
```

`Flexipay` is skipped here because it has no spelling yet and Evon was turned off. In the real run, Evon suggests one.

**4b. Test the render:**

**Windows:**

```powershell
python dry_run.py brand_lexicon.py render --out out/test_render
```

**Mac:**

```bash
python3 dry_run.py brand_lexicon.py render --out out/test_render
```

**You should see:**

```text
  hi-IN hi_kyc       v3  2 applied  ok
  hi-IN hi_flex      v3  1 applied  check: EMI pending
  hi-IN hi_flexipay  v3  1 applied  check: Flexipay pending
  hi-IN hi_nbfc      v3  1 applied  check: NBFC pending, RBI not in lexicon
  ta-IN ta_kyc       v2  1 applied  check: KYC pending
  ta-IN ta_flexipay  v2  1 applied  check: Flexipay pending
Saved 6 lines and manifest.json to out\test_render, 5 to check. Billable characters: 368
[dry run] 6 request(s), 368 billable characters
```

Most lines say `check`, because nothing has been approved yet. That changes after [Step 7](#step-7-apply-your-decisions). The audio files are just beeps, because nothing was really sent. That's expected. You can open `out/test_audition/hi-IN/index.html` in your browser to see what the audition page looks like.

### Step 5: Make the audition clips

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python brand_lexicon.py audition
```

**Mac:**

```bash
python3 brand_lexicon.py audition
```

This auditions every pending entry in Hindi and Tamil. Evon suggests a spelling for any entry that has none. To skip Evon, add `--no-suggest` to the end of the command. It costs well under ₹1. **You should see** something like this real output:

```text
  hi-IN EMI            ई एम आई            from lexicon
  hi-IN NBFC           एन बी एफ सी        from lexicon
  hi-IN Flexipay       फ्लेक्सी-पे        Evon suggestion
  ta-IN KYC            கே வை சி           from lexicon
  ta-IN Flexipay       ஃப்ளெக்ஸி-பே       Evon suggestion
Saved audition pages to out/audition/LANG/index.html. Billable characters: 309. Evon: 2 calls, 311 tokens.
```

`LANG` stands for each language, so you get one page per language: `out/audition/hi-IN/index.html` and `out/audition/ta-IN/index.html`.

If it stops partway, run the same command again. Clips already made are remembered and not paid for again.

### Step 6: Listen and decide on the audition page

**6a. Open the Hindi page** in your browser. You can double-click `index.html` in the `out` > `audition` > `hi-IN` folder, or run:

**Windows:**

```powershell
start out\audition\hi-IN\index.html
```

**Mac:**

```bash
open out/audition/hi-IN/index.html
```

**6b. Decide on each name:**

1. **Type your name** at the top, in **Your name**. The lexicon records who approved each entry.
2. **Play both clips** for each name. The left one is the name as written (`आज हम Flexipay की बात करेंगे।`). The right one uses the lexicon's spelling (`आज हम फ्लेक्सी-पे की बात करेंगे।`). Hearing it inside a sentence matters, because a word can sound right alone and wrong in context.
3. **Choose** **Approve lexicon spelling**, **Reject** or **Decide later**. An entry marked "spelling suggested by Evon" was not chosen by a person yet.
4. Optionally, add a comment.
5. **Click Download decisions.** Your browser saves a file called `decisions_hi-IN.json`, usually in your Downloads folder.

**6c. Do the same for the Tamil page:**

**Windows:**

```powershell
start out\audition\ta-IN\index.html
```

**Mac:**

```bash
open out/audition/ta-IN/index.html
```

That page saves `decisions_ta-IN.json`.

If you change a spelling in the **Spelling** box and approve it, it is saved as `pending`, not approved, because nobody has heard the new spelling yet. Run [Step 5](#step-5-make-the-audition-clips) again to hear it.

### Step 7: Apply your decisions

**Move the two downloaded files** (`decisions_hi-IN.json` and `decisions_ta-IN.json`) from your Downloads folder into this folder, using File Explorer or Finder. Then, in the same terminal:

**7a. Apply the Hindi decisions:**

**Windows:**

```powershell
python brand_lexicon.py apply --decisions decisions_hi-IN.json
```

**Mac:**

```bash
python3 brand_lexicon.py apply --decisions decisions_hi-IN.json
```

**7b. Apply the Tamil decisions:**

**Windows:**

```powershell
python brand_lexicon.py apply --decisions decisions_ta-IN.json
```

**Mac:**

```bash
python3 brand_lexicon.py apply --decisions decisions_ta-IN.json
```

This step is free: nothing is sent to Gnani. Each decision is written into the lexicon file with your name and the date. The version number goes up by one, and a line is added to the file's change history. **You should see** something like this real output (the program prints the full path to the file):

```text
  hi-IN approved EMI as ई एम आई
  hi-IN approved NBFC as एन बी एफ सी
  hi-IN approved Flexipay as फ्लेक्सी-पे
Saved C:\...\16-brand-pronunciation\lexicon\hi-IN.json as version 4. Commit it so the change is reviewed like code.

  ta-IN approved KYC as கே வை சி
  ta-IN approved Flexipay as ஃப்ளெக்ஸி-பே
Saved C:\...\16-brand-pronunciation\lexicon\ta-IN.json as version 3. Commit it so the change is reviewed like code.
```

"Commit it" refers to git, a tool that keeps the history of every change. If you don't use git, keep a backup copy of the `lexicon` folder instead.

### Step 8: Voice your script

**Windows:**

```powershell
python brand_lexicon.py render
```

**Mac:**

```bash
python3 brand_lexicon.py render
```

This voices every line of [script.json](script.json) through the approved lexicon. It costs under ₹1. **You should see** something like this real output:

```text
  hi-IN hi_kyc       v4  2 applied  ok
  hi-IN hi_flex      v4  2 applied  ok
  hi-IN hi_flexipay  v4  2 applied  ok
  hi-IN hi_nbfc      v4  2 applied  check: RBI not in lexicon
  ta-IN ta_kyc       v3  2 applied  ok
  ta-IN ta_flexipay  v3  2 applied  ok
Saved 6 lines and manifest.json to out/render, 1 to check. Billable characters: 391
```

**How to read each line:**

| Part | Example | What it means |
|---|---|---|
| Language | `hi-IN` | Which lexicon was used. |
| Line name | `hi_nbfc` | The `key` of the line in [script.json](script.json). |
| Version | `v4` | The lexicon version used. |
| Applied | `2 applied` | How many approved spellings were swapped in. |
| Result | `ok` or `check: ...` | `ok` means every brand-like word was approved. `check: RBI not in lexicon` means the line has a word with a capital letter that isn't in the lexicon yet. The line is still voiced, with that word as written. |

### Step 9: Listen to your result

Open the `out` folder inside this folder, then the `render` folder. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **hi-IN** and **ta-IN** (folders) | One audio file per line, like `hi_kyc.wav`. | Double-click to listen. They should sound like the end of [sample.mp3](sample.mp3). |
| **manifest.json** | For every line: the lexicon version, which entries were used, and the exact text that was spoken. | Open it in any text editor. |

## Make it your own

### Add your own brand names

Open [lexicon/hi-IN.json](lexicon/hi-IN.json) in any text editor (Notepad, TextEdit, VS Code).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The settings at the top of a lexicon

| Setting | What it means | Can you change it? |
|---|---|---|
| `language` | The language code. It must match the file name (`hi-IN` for `hi-IN.json`). | Only when you make a new language file. |
| `version` | The version number. | **No.** `apply` raises it. |
| `audition_voice` | The voice used on the audition page. | Yes. One of [the 13 voices](#the-13-voices). |
| `carrier` | The sentence each name is auditioned in. | Yes. Keep `{term}` where the name goes. |
| `entries` | The brand names, one per line. [Explained below.](#the-fields-of-each-entry) | Yes, add your own. |
| `changelog` | The history of changes. | **No.** `apply` adds to it. |

#### The fields of each entry

| Field | What it means | Rules |
|---|---|---|
| `term` | The name as written in your scripts. | Exactly as in your scripts, with the same capital letters, like `Kredilo` or `KYC`. Each term only once per file. |
| `say` | How it is spoken. | In the language's own script. Put a space between the letters of an acronym (`के वाई सी`). Leave it as `""` to let Evon suggest one. |
| `status` | Whether a person has approved it. | Write `"pending"` for a new entry. Only `apply` should set `"approved"`. The only allowed values are `pending`, `approved` and `rejected`. |
| `note` | How the brand team wants it said. Evon reads this too. | Optional, in any language. |
| `approved_by`, `approved_on` | Who approved it, and when. | Don't write these. `apply` fills them in. |

#### Example: two entries, explained

The left side is from [lexicon/hi-IN.json](lexicon/hi-IN.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{"term": "Kredilo",                 -> the name as the scripts write it
 "say": "क्रेडीलो",                    -> how to say it, in Hindi script
 "status": "approved",              -> a person approved it, so recordings use it
 "approved_by": "brand team",       -> filled in by apply
 "approved_on": "2026-10-14",       -> filled in by apply
 "note": "kreh-DEE-lo, stress on DEE"},  -> how the brand team says it
{"term": "Flexipay",                -> a new name
 "say": "",                         -> no spelling yet, so Evon suggests one
 "status": "pending",               -> not checked yet, so recordings read it as written
 "note": "new feature: FLEK-see-pay, sounds like flexi + pay"}
```

In the real file, each entry is written on one line, and entries are separated by commas.

#### A blank entry to copy

Copy this line into the `entries` list, change `term`, `say` and `note`, and put a comma after the line before it (and after this one, unless it is the last):

```json
{"term": "YourBrand", "say": "", "status": "pending", "note": "how your team says it"}
```

Then run [Step 5](#step-5-make-the-audition-clips) again. Only pending entries are auditioned.

#### Add another language

**Copy a lexicon file** and name it after the language. For example, for Marathi:

**Windows:**

```powershell
copy lexicon\hi-IN.json lexicon\mr-IN.json
```

**Mac:**

```bash
cp lexicon/hi-IN.json lexicon/mr-IN.json
```

Open the new file and change `language` (to `mr-IN`), `audition_voice`, `carrier` (write it in that language) and every `say` spelling. Set every entry's `status` to `pending` and remove `approved_by` and `approved_on`, so each spelling is heard again. See [the list of language codes](#which-languages-does-this-work-with). Then audition it:

**Windows:**

```powershell
python brand_lexicon.py audition --languages mr-IN
```

**Mac:**

```bash
python3 brand_lexicon.py audition --languages mr-IN
```

### Voice your own lines

Open [script.json](script.json) and replace the lines with your own.

#### The fields of each line

| Field | What it means | Rules |
|---|---|---|
| `key` | A short name for the line. It becomes the audio file name (`hi_kyc.wav`). | No spaces. Every line needs a different one. |
| `language` | Which lexicon to use. | There must be a matching file in the `lexicon` folder, like `hi-IN.json`. |
| `voice` | The voice that reads the line. | One of [the 13 voices](#the-13-voices), spelled exactly. |
| `text` | The line itself. | Brand names written the normal way in English letters, exactly as in the lexicon. [Audio tags](#add-feelings-with-audio-tags) like `<excited>` work as usual. |

#### Example: one line, explained

```text
{"key": "hi_flex",                                     -> saved as hi-IN/hi_flex.wav
 "language": "hi-IN",                                  -> uses lexicon/hi-IN.json
 "voice": "Shivani",                                   -> read by Shivani
 "text": "<excited> अब Kredilo Flex के साथ ... EMI में बदलें।"}  -> "Kredilo Flex" and "EMI" are looked up in the lexicon
```

#### A blank template to start from

Copy this into `script.json`, or into a new file such as `my_script.json`. Keep the commas between lines and none after the last one.

```json
{
  "lines": [
    {"key": "line_1", "language": "hi-IN", "voice": "Shivani", "text": "Kredilo app से आज ही शुरू करें।"},
    {"key": "line_2", "language": "ta-IN", "voice": "Kalpana", "text": "Kredilo app-இல் இன்றே தொடங்குங்கள்."}
  ]
}
```

#### Run your own script

If you saved your lines in a new file, say `my_script.json`, add `--script`. **To test it for free first:**

**Windows:**

```powershell
python dry_run.py brand_lexicon.py render --script my_script.json --out out/test_my_script
```

**Mac:**

```bash
python3 dry_run.py brand_lexicon.py render --script my_script.json --out out/test_my_script
```

**To voice it for real:**

**Windows:**

```powershell
python brand_lexicon.py render --script my_script.json --out out/my_script
```

**Mac:**

```bash
python3 brand_lexicon.py render --script my_script.json --out out/my_script
```

The free test shows every `check:` line, so you can add missing names to the lexicon before you pay for anything.

### Re-check approved names

Approved entries are not auditioned again unless you ask. To hear one again, name it with `--terms`. To hear it in another voice, add `--voice`:

**Windows:**

```powershell
python brand_lexicon.py audition --voice Yashraj --terms Kredilo
```

**Mac:**

```bash
python3 brand_lexicon.py audition --voice Yashraj --terms Kredilo
```

#### The 13 voices

Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending that line and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own lines before you pick one.

### Add feelings with audio tags

Put a tag in angle brackets in a script line where the voice should change: `<excited> अब Kredilo Flex के साथ ...`. The effect lasts until the next tag or the end of the line.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included. Don't put tags in a lexicon's `say` spellings.

### Pronunciation tips for brand names

- **Spell acronyms with spaces between the letters** (`के वाई सी`, `யூ பி ஐ`). Written as `KYC` in a Hindi or Tamil line, an acronym is left to the voice to guess, and the audition is where you hear whether it guessed right.
- **Split made-up brand names at the joins.** Evon spelled `Flexipay` as `फ्लेक्सी-पे`: the hyphen tells the voice where one part ends, which is usually how a brand team says it.
- **Audition in a sentence, with the voice you ship.** A spelling can sound right on its own and wrong inside a line. If your scripts use several voices, re-check key entries with `--voice Yashraj --terms Kredilo`.
- **Leave everyday English words alone.** The check only flags capitalised words (`Kredilo`, `RBI`), so lowercase loanwords like `app` are voiced as written. Add one to the lexicon only if you hear it go wrong.
- **Re-audition when the model changes.** The manifest records the Timbre model ID. When it changes, run `audition --terms` on your approved entries before the next big render.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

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
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-suggest and write the spellings yourself.` | The Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example), or add `--no-suggest`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another company's AI, and your Gnani key is never sent there. | Put that company's key after `LLM_API_KEY=`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` or `Error: Set LLM_BASE_URL, ...` during the free test | You left out `--no-suggest`, so the test tried to reach Evon. | Use the exact command in [Step 4](#step-4-test-it-for-free), with `--no-suggest`. |
| `Flexipay       skipped: no spelling yet (add 'say' or let Evon suggest)` | The entry has no spelling, and Evon was off or couldn't suggest one. | Write the spelling in `say` yourself, or run without `--no-suggest`. |
| `Error: Unknown language 'kn'. Use one of: hi-IN, mr-IN, ...` | The language after `--languages` isn't supported, or is written wrongly. | Use the full code, like `kn-IN`. |
| `Error: No lexicon for language 'kn-IN': ...lexicon\kn-IN.json is missing. Lexicons in lexicon: hi-IN, ta-IN.` | A line in your script file, or `--languages`, uses a language that has no lexicon file. The message lists the lexicons you do have. | Check the `language` codes in [script.json](script.json) for a typo. If the language is right, make a lexicon file for it ([how](#add-another-language)). |
| `Error: kn-IN.json says language 'hi-IN', expected 'kn-IN'.` | The `language` inside the file doesn't match its name. | Fix `language` in that file. |
| `Error: hi-IN.json lists EMI more than once. Keep one entry per term.` | The same name appears twice in a lexicon. | Delete one of them. |
| `Error: hi-IN.json: EMI has status 'done'; use approved, pending or rejected.` | A `status` is misspelled. | Use `pending` for new entries. |
| `Error: script.json uses the key 'hi_kyc' twice for hi-IN, ...` | Two lines of one language have the same `key`, which is also the file name. | Give every line its own `key`. |
| `Error: The carrier sentence in hi-IN.json needs a {term} placeholder.` | The `carrier` sentence is missing `{term}`. | Put `{term}` back where the name should go. |
| `Error: Missing field 'say' in an input file.` | An entry or line is missing a field. | Add the field named in the message. Compare with [the fields of each entry](#the-fields-of-each-entry) or [the fields of each line](#the-fields-of-each-line). |
| `Error: Expecting ',' delimiter: line 9 column 5 ...` (or another `Expecting ...` message) | A lexicon or script file is not valid JSON. Common causes: a missing comma between two entries, a comma after the last one, or a missing quote or `}`. | Look at the line number in the message, and the line just before it. Compare with [the blank entry](#a-blank-entry-to-copy) or [the blank template](#a-blank-template-to-start-from). |
| An approved brand name still sounds wrong, or the line says `check: KREDILO not in lexicon` | The script writes the name with different capitals from the lexicon's `term` (`KREDILO` or `kredilo` instead of `Kredilo`). An all-lowercase name is not even flagged. | Write it exactly the same way in both places. |
| `Add your name first, so the lexicon records who approved each entry.` (on the audition page) | You clicked Download without a name. | Type your name at the top of the page. |
| `Nothing to audition: no pending entries with a spelling.` (on the audition page) | Every entry is approved, or the pending ones have no spelling. | Add a pending entry, or use `--terms` to re-check approved ones. |
| `the following arguments are required: --decisions` | `apply` needs the decisions file. | Add `--decisions decisions_hi-IN.json`. |
| `Error: File not found: decisions_hi-IN.json` | The decisions file isn't in this folder. | Move it here from your Downloads folder, or give its full path. If you downloaded it twice, your browser may have named it `decisions_hi-IN (1).json`. |
| `Error: The decisions file has no reviewer name. Fill in your name on the audition page.` | The page was saved without a name. | Open the page again, add your name and download again. |
| `Error: These decisions were made on version 3 of hi-IN.json, but it is now version 4. Run the audition again.` | Someone changed the lexicon after the audition, or you applied the same file twice. `apply` refuses rather than overwrite their work. | Run [Step 5](#step-5-make-the-audition-clips) again and decide on the new page. |
| `Error: 'Flexipay' is not in hi-IN.json.` | A decision names an entry that is no longer in the lexicon. | Run the audition again. |
| `No decisions to apply. hi-IN.json stays at version 3.` | Every entry was left on "Decide later". | Open the page, choose Approve or Reject, and download again. |
| `check: NBFC pending` or `check: RBI not in lexicon` | A line uses a name that isn't approved, or isn't in the lexicon at all. | Add or audition it, then render again. The line is still voiced, with the name as written. |
| `Error: 5 line(s) use terms with no approved pronunciation: ... Audition and approve them, or run without --strict.` | You used `--strict`, and some lines have flagged names. | Approve those names first, or render without `--strict`. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in your script or lexicon is misspelled. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `'Shivani ' is not a voice this cookbook uses` | A voice name is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |

## How it works, in one picture

```mermaid
flowchart LR
  A[lexicon/hi-IN.json<br/>lexicon/ta-IN.json] --> B[audition<br/>Evon suggests missing spellings<br/>Timbre renders as written vs lexicon]
  B --> C[index.html<br/>reviewer listens and approves]
  C --> D[decisions_hi-IN.json]
  D --> E[apply<br/>lexicon version +1, changelog]
  E --> A
  A --> F[render<br/>approved entries only]
  G[script.json] --> F
  F --> H[audio + manifest.json<br/>lexicon version per clip]
```

Reading it left to right:

1. **lexicon/hi-IN.json, lexicon/ta-IN.json** are the lists of names and how to say them, one per language.
2. **audition.** For each pending name, Evon suggests a spelling if there is none, and Timbre 3 reads a short sentence twice: as written, and with the lexicon spelling.
3. **index.html** is the audition page, where a person listens and chooses.
4. **decisions_hi-IN.json** is the file the page saves with those choices.
5. **apply** writes the choices into the lexicon, raises its version by one, and adds a line to its change history. The arrow back to the lexicon shows the loop: new names go round again.
6. **script.json** is the lines you want voiced, with brand names written normally.
7. **render** swaps each approved name for its spelling and voices the line. Unapproved names are voiced as written and flagged.
8. **audio + manifest.json** are the finished files, and a record of which lexicon version each one used.

The lexicon is the single place a pronunciation lives. Scripts keep the brand written the normal way (`Kredilo`, `KYC`), so copywriters never type phonetic spellings, and a fix made once reaches every future render in that language.

## For developers: how the code works

Everything is in one file, [brand_lexicon.py](brand_lexicon.py), plus the page template [audition_template.html](audition_template.html). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API (a plain web request per clip), shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text, runs `brand_lexicon.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. It does not fake Evon, so pass `--no-suggest` to `audition`. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `LANGUAGE_NAMES`, `LATIN`, `BRANDLIKE` | Supported languages and scripts, and the patterns that spot English letters and brand-like words. |
| `load_lexicon()`, `save_lexicon()` | Read and check a lexicon file, and write it back. |
| `term_pattern()`, `apply_lexicon()` | Whole-word matching, and the swap of approved terms, longest first. |
| `SUGGEST_PROMPT`, `make_llm()`, `suggest()` | Ask Evon for a respelling and check the reply. |
| `thinking_off()`, `llm_api_key()` | Evon settings, without sending the Gnani key to any other provider. |
| `audition()` | Renders each pending entry two ways and writes the page, with a cache in `rendered.json`. |
| `apply()` | Writes the reviewer's decisions into the lexicon as a new version. |
| `render()` | Voices every line through approved entries and writes `manifest.json`. |
| `main()` | Reads the command line and runs `audition`, `apply` or `render`. |

### Step 1: Keep one lexicon file per language

Each file holds the entries, the voice and carrier sentence used for auditions, a `version` number and a changelog. Keep the folder in git, so every pronunciation change shows up in a diff and a pull request.

```json lexicon/hi-IN.json
{
  "language": "hi-IN",
  "version": 3,
  "audition_voice": "Shivani",
  "carrier": "आज हम {term} की बात करेंगे।",
  "entries": [
    {"term": "Kredilo Flex", "say": "क्रेडीलो फ्लेक्स", "status": "approved", "approved_by": "brand team", "approved_on": "2026-11-02", "note": "product name, two words"},
    {"term": "Kredilo", "say": "क्रेडीलो", "status": "approved", "approved_by": "brand team", "approved_on": "2026-10-14", "note": "kreh-DEE-lo, stress on DEE"},
    {"term": "EMI", "say": "ई एम आई", "status": "pending", "note": "letter by letter, never 'emmy'"},
    {"term": "Flexipay", "say": "", "status": "pending", "note": "new feature: FLEK-see-pay, sounds like flexi + pay"}
  ],
  "changelog": [ ... ]
}
```

- `say` is how the term is spoken, written in the language's own script. Acronyms get a space between letters (`के वाई सी`), which makes Timbre read them letter by letter.
- `status` is `pending` until someone approves it by ear, then `approved`. Only approved entries are ever used in a render.
- `note` is for people and for Evon: how the brand team wants it said.
- The sample brand, Kredilo, is made up. Each language has its own file because the same brand is spelled differently in Devanagari and Tamil script.

### Step 2: Let Evon suggest spellings for new terms

`Flexipay` has no spelling yet. During the audition Evon writes one from the term and its note, in the right script, and the page marks it "suggested by Evon" so the reviewer knows nobody chose it.

```python
SUGGEST_PROMPT = (
    "You write pronunciation respellings for a {language} text-to-speech voice. "
    "Given a brand name or acronym written in English letters, write how it should be spoken, "
    "in {script} script only. Spell acronyms letter by letter, with a space between letters, "
    "unless the note says it is said as a word. Follow the pronunciation note exactly. "
    "Reply with the respelling only: no English letters, no quotes, no explanation."
)
```

A reply that still has English letters, an audio tag, or runs far longer than the term is retried once and otherwise left blank, so a bad suggestion never gets rendered. A suggestion is only a starting point: it is still `pending` until someone hears it.

### Step 3: Audition each entry two ways

For every pending entry, Timbre renders the carrier sentence twice: once with the term as written (`आज हम Flexipay की बात करेंगे।`) and once with the lexicon spelling (`आज हम फ्लेक्सी-पे की बात करेंगे।`). Hearing the term inside a sentence matters, because a word can sound right alone and wrong in context.

```bash
python brand_lexicon.py audition --languages hi-IN ta-IN
```

Open `out/audition/hi-IN/index.html` in a browser. For each term, play both clips, choose **Approve** or **Reject**, add your name, and click **Download decisions**. That saves `decisions_hi-IN.json`.

If you edit a spelling on the page and approve it, the script saves the new spelling as `pending`, not approved, because nobody has heard it yet. Run the audition again to hear it. To re-check an entry that is already approved, pass `--terms Kredilo`.

### Step 4: Apply the decisions as a new version

```bash
python brand_lexicon.py apply --decisions ~/Downloads/decisions_hi-IN.json
```

Each decision is written into the lexicon with the reviewer's name and the date, the version goes up by one, and the changelog gets a line per change. The decisions file records the lexicon version it was made on, so if someone changed the lexicon in the meantime, `apply` refuses and asks for a new audition rather than overwriting their work.

### Step 5: Render scripts through the lexicon

Scripts are written the normal way, brands in English letters, with audio tags as usual.

```json script.json
{"key": "hi_kyc", "language": "hi-IN", "voice": "Shivani", "text": "Kredilo app में अपना KYC दो मिनट में पूरा करें।"}
```

`render` swaps each approved term for its spelling, longest term first, so `Kredilo Flex` is matched before `Kredilo`. Terms match as whole words only (`EMI` never matches inside `PREMIUM`), and a suffix after a hyphen still matches (`KYC-ஐ` in Tamil).

```bash
python brand_lexicon.py render --script script.json
```

Pending or rejected terms are voiced as written and flagged. So is any other capitalised English word that is not in the lexicon, such as `RBI`, so you find new brand names before a listener does. Add `--strict` in CI or before a release to stop instead.

`out/render/manifest.json` records, for every clip, the lexicon version, which entries were applied and the exact text sent:

```json
{"key": "hi_kyc", "lexicon_version": 4, "entries_used": ["Kredilo", "KYC"],
 "spoken_text": "क्रेडीलो app में अपना के वाई सी दो मिनट में पूरा करें।"}
```

When a pronunciation changes, search the manifests for clips made with an older version that used that entry, and re-render only those.

### Command-line options

`--lexicon` goes before the subcommand, like `python brand_lexicon.py --lexicon my_lexicons render`. The script has three subcommands: `audition`, `apply` and `render`.

| Subcommand | Option | Default | Meaning |
|---|---|---|---|
| (all) | `--lexicon` | `lexicon` | Folder of `LANG.json` files (`hi-IN.json`, ...) |
| `audition` | `--languages` | `hi-IN ta-IN` | Languages to audition |
| `audition` | `--terms` | none | Audition these terms, even if already approved |
| `audition` | `--voice` | the lexicon's `audition_voice` | Override the audition voice |
| `audition` | `--no-suggest` | off | Skip Evon; entries with no spelling are skipped |
| `audition` | `--out` | `out/audition` | Where the pages and clips go |
| `apply` | `--decisions` | (required) | The decisions file saved from the audition page |
| `render` | `--script` | `script.json` | The lines to voice |
| `render` | `--strict` | off | Stop if any line uses a term with no approved pronunciation |
| `render` | `--out` | `out/render` | Where the audio and `manifest.json` go |

Defaults are found next to the script, so it runs from any folder.

## Cost

The audition costs Timbre characters for two short clips per pending entry (about 30 to 40 characters each), and one small Evon call per entry without a spelling (about 150 tokens). Approved entries are not auditioned again unless you ask, so the lexicon costs almost nothing to keep once it settles. `render` costs the same as rendering the script without a lexicon, give or take a few characters, because respellings are about as long as the words they replace.

Gnani charges ₹18 per 10,000 characters, and tags count as characters. In the live run for this README, the audition used 309 Timbre characters and 2 Evon calls (311 tokens), and the render used 391 Timbre characters: 700 in total, about ₹1.28 (₹1.26 Timbre, ₹0.02 Evon). A lexicon of 50 terms in 4 languages costs roughly 50 × 4 × 2 clips × 35 characters, about 14,000 characters (₹25.20), to audition once, and then only new or changed entries after that. Re-running an audition after an error does not pay again for clips already made: `out/audition/LANG/rendered.json` remembers them, along with Evon's suggestions.

[Step 4](#step-4-test-it-for-free) gives you a free Timbre count before a live run.

| Service | What it does | Price | Limit |
|---|---|---|---|
| Timbre (`timbre-v3.0`) | Text to speech (the auditions and the render) | ₹18 per 10,000 characters (₹1.80 per 1,000) | 60 requests a minute |
| Evon (`evon-v3.5`) | AI writing (the spelling suggestions) | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input | 1 request a second, 60 a minute |

A **token** is roughly a short word or part of a word.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0` and `evon-v3.5`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Radio and audio ad variant generator**, to voice ad copy where the brand name has to land every time
- **Game localisation pipeline**, to translate lines with Evon, then pass them through this lexicon before voicing

<details>
<summary><strong>Full script</strong> (the whole of brand_lexicon.py, for reading on the web)</summary>

```python brand_lexicon.py
"""Keep a versioned pronunciation lexicon per language, approve each entry by ear, and voice every line through it.

Three steps, each a subcommand:
    python3 brand_lexicon.py audition --languages hi-IN ta-IN --out out/audition
        Renders each pending entry twice (as written, and with the lexicon spelling) and writes
        an audition page. Evon suggests a spelling for any entry that has none yet.
    python3 brand_lexicon.py apply --decisions decisions_hi-IN.json
        Applies the reviewer's choices from the audition page and bumps the lexicon version.
    python3 brand_lexicon.py render --script script.json --out out/render
        Voices every line through the approved entries only and writes a manifest that
        records the lexicon version and the entries each line used.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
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

AUDITION_AUDIO = AudioConfig(sample_rate=24000)  # small files for a review page
RENDER_AUDIO = AudioConfig(sample_rate=48000)    # production audio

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
    "hi-IN": ("Hindi", "Devanagari"), "mr-IN": ("Marathi", "Devanagari"), "ta-IN": ("Tamil", "Tamil"),
    "te-IN": ("Telugu", "Telugu"), "kn-IN": ("Kannada", "Kannada"), "ml-IN": ("Malayalam", "Malayalam"),
    "bn-IN": ("Bengali", "Bengali"), "gu-IN": ("Gujarati", "Gujarati"), "pa-IN": ("Punjabi", "Gurmukhi"),
}
LATIN = re.compile(r"[A-Za-z]")
# A Latin-script word with a capital letter (Kredilo, RBI, iPhone) is probably a brand or acronym.
BRANDLIKE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z0-9]*[A-Z][A-Za-z0-9]*(?![A-Za-z0-9])")


# --- The lexicon: one JSON file per language, kept in git so every change is reviewed ---

def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


def lexicon_path(folder: Path, language: str) -> Path:
    return folder / f"{language}.json"


def load_lexicon(folder: Path, language: str) -> dict:
    path = lexicon_path(folder, language)
    if not path.exists():
        have = sorted(p.stem for p in Path(folder).glob("*.json"))
        raise ValueError(f"No lexicon for language {language!r}: {path} is missing. "
                         f"Lexicons in {Path(folder).name}: {', '.join(have) or 'none'}. "
                         "Check the language codes in your script file, or add a lexicon file for this language.")
    lexicon = json.loads(path.read_text(encoding="utf-8"))
    if lexicon.get("language") != language:
        raise ValueError(f"{path.name} says language {lexicon.get('language')!r}, expected {language!r}.")
    terms = [e["term"] for e in lexicon["entries"]]
    duplicates = sorted({t for t in terms if terms.count(t) > 1})
    if duplicates:
        raise ValueError(f"{path.name} lists {', '.join(duplicates)} more than once. Keep one entry per term.")
    for entry in lexicon["entries"]:
        if entry["status"] not in {"approved", "pending", "rejected"}:
            raise ValueError(f"{path.name}: {entry['term']} has status {entry['status']!r}; "
                             "use approved, pending or rejected.")
        check_tags(entry.get("say", ""))
    return lexicon


def save_lexicon(folder: Path, lexicon: dict) -> None:
    path = lexicon_path(folder, lexicon["language"])
    path.write_text(json.dumps(lexicon, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def term_pattern(term: str) -> re.Pattern:
    """Match a whole term, so EMI never matches inside PREMIUM. Suffixes like KYC-ஐ still match."""
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])")


def apply_lexicon(text: str, lexicon: dict) -> tuple[str, list[str], list[str], list[str]]:
    """Swap approved terms for their spoken spelling, longest term first (Kredilo Flex before Kredilo).

    Pending and rejected terms stay as written: the line is still voiced, but never with a spelling
    nobody approved. Returns (spoken text, approved terms used, unapproved terms, words not in the lexicon).
    """
    spoken, held = text, []
    used, unapproved = [], []
    for entry in sorted(lexicon["entries"], key=lambda e: len(e["term"]), reverse=True):
        pattern = term_pattern(entry["term"])
        if not pattern.search(spoken):
            continue
        if entry["status"] == "approved":
            spoken = pattern.sub(entry["say"], spoken)
            used.append(entry["term"])
        else:  # park it so a shorter approved term (Kredilo inside Kredilo Flex) can't rewrite half of it
            held.append(entry["term"])
            spoken = pattern.sub(f"\0{len(held) - 1}\0", spoken)
            unapproved.append(f"{entry['term']} {entry['status']}")
    unreviewed = sorted(set(BRANDLIKE.findall(TAG_RE.sub("", spoken))))
    spoken = re.sub(r"\0(\d+)\0", lambda m: held[int(m.group(1))], spoken)
    return spoken, used, unapproved, unreviewed


# --- Evon: suggest a spelling for a new term. A person still approves it by ear. ---

SUGGEST_PROMPT = (
    "You write pronunciation respellings for a {language} text-to-speech voice. "
    "Given a brand name or acronym written in English letters, write how it should be spoken, "
    "in {script} script only. Spell acronyms letter by letter, with a space between letters, "
    "unless the note says it is said as a word. Follow the pronunciation note exactly. "
    "Reply with the respelling only: no English letters, no quotes, no explanation."
)


def make_llm():
    key = llm_api_key()
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if key else ["LLM_API_KEY"])
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-suggest and write the spellings yourself.")
    import logging

    from openai import OpenAI  # any OpenAI-compatible endpoint serving Evon

    logging.getLogger("httpx").setLevel(logging.WARNING)  # never log request URLs or headers
    return OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=key)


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


def suggest(llm, entry: dict, language: str, usage: dict) -> str:
    name, script = LANGUAGE_NAMES[language]
    for _ in range(2):  # one retry if the reply still has English letters or runs on
        response = llm.chat.completions.create(
            model=os.environ["LLM_MODEL"],
            temperature=0.2,
            **thinking_off(),  # Evon thinks by default; a one-word respelling does not need it
            messages=[
                {"role": "system", "content": SUGGEST_PROMPT.format(language=name, script=script)},
                {"role": "user", "content": f"Term: {entry['term']}\nNote: {entry.get('note') or 'none'}"},
            ],
        )
        usage["calls"] += 1
        usage["tokens"] += response.usage.total_tokens if response.usage else 0
        reply = response.choices[0].message.content.strip().strip("\"'").splitlines()[0].strip()
        if reply and not LATIN.search(reply) and not TAG_RE.search(reply) and len(reply) <= 4 * len(entry["term"]) + 10:
            return reply
    return ""


# --- audition: render each pending entry two ways and build a page to judge them by ear ---

def slug(term: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", term.lower()).strip("_") or "term"


def clip_names(entries: list[dict]) -> dict[str, str]:
    """A file name for each term. "Flexipay" and "Flexipay+" would share one, so the second gets a short code too."""
    names = {}
    for entry in entries:
        name = slug(entry["term"])
        if name in names.values():
            name += "_" + hashlib.sha1(entry["term"].encode()).hexdigest()[:6]
        names[entry["term"]] = name
    return names


def audition(args) -> None:
    llm, usage = None, {"calls": 0, "tokens": 0}
    tts = TimbreClient()
    billable = 0
    template = (HERE / "audition_template.html").read_text(encoding="utf-8")
    lexicons = {language: load_lexicon(args.lexicon, language) for language in args.languages}
    for language, lexicon in lexicons.items():  # check every language before the first paid request
        check_voice(args.voice or lexicon["audition_voice"], f"audition voice for {language}")
        if "{term}" not in lexicon["carrier"]:
            raise ValueError(f"The carrier sentence in {language}.json needs a {{term}} placeholder.")
        check_tags(lexicon["carrier"])
        for entry in lexicon["entries"]:
            check_tags(entry.get("say") or "")
    for language, lexicon in lexicons.items():
        voice = args.voice or lexicon["audition_voice"]
        clip_name = clip_names(lexicon["entries"])
        entries = [e for e in lexicon["entries"]
                   if (args.terms and e["term"] in args.terms) or (not args.terms and e["status"] == "pending")]
        out = args.out / language
        # rendered.json remembers what each clip says, so a re-run (after a 429, or once a spelling
        # changes) only pays for clips that are new or different. It also keeps Evon's suggestions.
        cache_path = out / "rendered.json"
        cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
        cache.setdefault("clips", {}), cache.setdefault("suggestions", {})
        items = []
        for entry in entries:
            suggested = False
            if not entry.get("say") and cache["suggestions"].get(entry["term"]):
                entry["say"], suggested = cache["suggestions"][entry["term"]], True
            elif not entry.get("say") and not args.no_suggest:
                llm = llm or make_llm()
                entry["say"] = suggest(llm, entry, language, usage)
                suggested = bool(entry["say"])
                if suggested:
                    cache["suggestions"][entry["term"]] = entry["say"]
            if not entry.get("say"):
                print(f"  {language} {entry['term']:<14} skipped: no spelling yet (add 'say' or let Evon suggest)")
                continue
            clips = {}
            for kind, word in (("written", entry["term"]), ("lexicon", entry["say"])):
                text = lexicon["carrier"].replace("{term}", word)
                check_tags(text)
                path = out / f"{clip_name[entry['term']]}_{kind}.wav"
                if cache["clips"].get(path.name) != f"{voice}|{text}" or not path.exists():
                    tts.synthesize(text, voice=voice, model=MODEL, language=language,
                                   audio_config=AUDITION_AUDIO, output_file=path)
                    billable += len(text)
                    cache["clips"][path.name] = f"{voice}|{text}"
                    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
                clips[kind] = path.name
            items.append({"term": entry["term"], "say": entry["say"], "note": entry.get("note", ""),
                          "status": entry["status"], "suggested_by_evon": suggested, **clips})
            source = "Evon suggestion" if suggested else "from lexicon"
            print(f"  {language} {entry['term']:<14} {entry['say']:<18} {source}")
        page = {"language": language, "lexicon_version": lexicon["version"], "voice": voice,
                "carrier": lexicon["carrier"], "items": items}
        out.mkdir(parents=True, exist_ok=True)
        (out / "audition.json").write_text(json.dumps(page, ensure_ascii=False, indent=2), encoding="utf-8")
        data = json.dumps(page, ensure_ascii=False).replace("</", "<\\/")
        (out / "index.html").write_text(template.replace("__AUDITION_DATA__", data), encoding="utf-8")
    evon = f" Evon: {usage['calls']} calls, {usage['tokens']} tokens." if usage["calls"] else ""
    print(f"Saved audition pages to {args.out}/LANG/index.html. Billable characters: {billable}.{evon}")


# --- apply: write the reviewer's decisions into the lexicon as a new version ---

def apply(args) -> None:
    decisions = json.loads(args.decisions.read_text(encoding="utf-8"))
    language, reviewer = decisions["language"], decisions.get("reviewer", "").strip()
    if not reviewer:
        raise ValueError("The decisions file has no reviewer name. Fill in your name on the audition page.")
    lexicon = load_lexicon(args.lexicon, language)
    if decisions["lexicon_version"] != lexicon["version"]:
        raise ValueError(f"These decisions were made on version {decisions['lexicon_version']} of {language}.json, "
                         f"but it is now version {lexicon['version']}. Run the audition again.")
    by_term = {e["term"]: e for e in lexicon["entries"]}
    today = datetime.date.today().isoformat()
    changes = []
    for d in decisions["decisions"]:
        entry = by_term.get(d["term"])
        if entry is None:
            raise ValueError(f"{d['term']!r} is not in {language}.json.")
        heard, say = d["heard"].strip(), d["say"].strip()
        check_tags(say)
        if d["decision"] == "approve" and say == heard:
            entry.update(say=say, status="approved", approved_by=reviewer, approved_on=today)
            change = f"approved {d['term']} as {say}"
        elif d["decision"] == "approve":  # edited on the page: nobody has heard the new spelling yet
            entry.update(say=say, status="pending")
            entry.pop("approved_by", None), entry.pop("approved_on", None)
            change = f"respelled {d['term']} as {say}, needs another audition"
        elif d["decision"] == "reject":
            entry.update(say=say if say != heard else entry.get("say", heard), status="rejected")
            entry.pop("approved_by", None), entry.pop("approved_on", None)
            change = f"rejected {d['term']} ({heard})"
        else:
            continue  # undecided: leave the entry as it was
        if d.get("comment"):
            entry["review_comment"] = d["comment"].strip()
        changes.append(change)
        print(f"  {language} {change}")
    if not changes:
        print(f"No decisions to apply. {language}.json stays at version {lexicon['version']}.")
        return
    lexicon["version"] += 1
    lexicon["changelog"].append({"version": lexicon["version"], "date": today, "by": reviewer, "changes": changes})
    save_lexicon(args.lexicon, lexicon)
    print(f"Saved {lexicon_path(args.lexicon, language)} as version {lexicon['version']}. "
          "Commit it so the change is reviewed like code.")


# --- render: voice every line through the approved entries only ---

def render(args) -> None:
    lines = json.loads(args.script.read_text(encoding="utf-8"))["lines"]
    lexicons = {lang: load_lexicon(args.lexicon, lang) for lang in sorted({line["language"] for line in lines})}
    plans, seen = [], set()
    for line in lines:  # check everything before the first paid request
        check_tags(line["text"])
        check_voice(line["voice"], line["key"])
        name = (line["language"], line["key"].lower())  # the file name; Windows and Mac ignore capitals
        if name in seen:
            raise ValueError(f"{args.script.name} uses the key '{line['key']}' twice for {line['language']}, so one clip "
                             "would replace the other. Give every line its own key.")
        seen.add(name)
        spoken, used, pending, unreviewed = apply_lexicon(line["text"], lexicons[line["language"]])
        check_tags(spoken)
        plans.append((line, spoken, used, pending, unreviewed))
    flagged = [p for p in plans if p[3] or p[4]]
    if args.strict and flagged:
        names = sorted({t.split()[0] for p in flagged for t in p[3] + p[4]})
        raise ValueError(f"{len(flagged)} line(s) use terms with no approved pronunciation: {', '.join(names)}. "
                         "Audition and approve them, or run without --strict.")

    tts = TimbreClient()
    manifest, billable = [], 0
    for line, spoken, used, pending, unreviewed in plans:
        path = args.out / line["language"] / f"{line['key']}.wav"
        tts.synthesize(spoken, voice=line["voice"], model=MODEL, language=line["language"],
                       audio_config=RENDER_AUDIO, output_file=path)
        billable += len(spoken)
        status = "ok" if not (pending or unreviewed) else "check: " + ", ".join(
            pending + [f"{t} not in lexicon" for t in unreviewed])
        manifest.append({"key": line["key"], "language": line["language"], "voice": line["voice"],
                         "file": str(path.relative_to(args.out)),
                         "lexicon_version": lexicons[line["language"]]["version"],
                         "entries_used": used, "unapproved": pending, "not_in_lexicon": unreviewed,
                         "text": line["text"], "spoken_text": spoken})
        print(f"  {line['language']} {line['key']:<12} v{lexicons[line['language']]['version']}  "
              f"{len(used)} applied  {status}")
    args.out.mkdir(parents=True, exist_ok=True)
    versions = {lang: lex["version"] for lang, lex in lexicons.items()}
    manifest = {"model": MODEL, "lexicon_versions": versions, "lines": manifest}
    (args.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(plans)} lines and manifest.json to {args.out}, {len(flagged)} to check. "
          f"Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--lexicon", type=Path, default=HERE / "lexicon", help="folder of LANG.json files (hi-IN.json, ...)")
    sub = parser.add_subparsers(dest="command", required=True)

    a = sub.add_parser("audition", help="render pending entries two ways and build a review page")
    a.add_argument("--languages", nargs="+", default=["hi-IN", "ta-IN"])
    a.add_argument("--terms", nargs="+", help="audition these terms, even if already approved")
    a.add_argument("--voice", help="override the lexicon's audition voice")
    a.add_argument("--no-suggest", action="store_true", help="skip Evon; entries with no spelling are skipped")
    a.add_argument("--out", type=Path, default=HERE / "out/audition")

    p = sub.add_parser("apply", help="write decisions from the audition page into the lexicon")
    p.add_argument("--decisions", type=Path, required=True)

    r = sub.add_parser("render", help="voice a script through the approved lexicon")
    r.add_argument("--script", type=Path, default=HERE / "script.json")
    r.add_argument("--strict", action="store_true", help="stop if any line uses a term with no approved pronunciation")
    r.add_argument("--out", type=Path, default=HERE / "out/render")
    args = parser.parse_args()

    for language in getattr(args, "languages", []):
        if language not in LANGUAGE_NAMES:
            raise ValueError(f"Unknown language {language!r}. Use one of: {', '.join(LANGUAGE_NAMES)}.")
    {"audition": audition, "apply": apply, "render": render}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
