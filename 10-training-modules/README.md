# Training modules for frontline staff

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn the speaker notes of a PowerPoint training deck into narrated audio in a regional language, with key rules read slowly so staff remember them.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the 37-second module this cookbook makes from the three-slide Hindi deck [sample_deck.pptx](sample_deck.pptx).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹0.78 to run the sample (431 characters) |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | For your own module: a PowerPoint deck saved as `.pptx`, with speaker notes. You can write the notes in PowerPoint, Google Slides, Keynote or LibreOffice Impress. |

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
11. [Before you roll it out](#before-you-roll-it-out)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

Trainers already write what they would say in the **speaker notes** of a PowerPoint deck: the box under each slide that the audience never sees.

**You give it one file:**

| File | What's in it | Example |
|---|---|---|
| **The deck** (a `.pptx` file) | Your training slides, with speaker notes written in the language your staff speak. Each line of the notes is read aloud. | Slide 2's notes: `हर नए खाते के लिए ग्राहक के मूल दस्तावेज़ देखना ज़रूरी है।` ("For every new account, you must see the customer's original documents.") |

It reads the notes slide by slide, sends each line to Gnani's text-to-speech service (called **Timbre 3**), which turns written text into spoken audio, and **gives you three things:**

| You get | What it is |
|---|---|
| **One audio file per slide** (`slide_01.wav` and so on) | A learner can replay just that slide. |
| **One audio file for the whole module** (`module.wav`) | All the slides in order, for a single listen. |
| **`manifest.json`** | A small list of the slides, their titles, file names and lengths. A learning system (LMS) can use it to show the right audio next to each slide. |

Banks and insurers can then roll out the same training in the language each branch speaks.

**Two simple marks** in the notes control how a line is read, so trainers don't have to learn anything technical:

| In the notes | What the listener hears |
|---|---|
| A line starting with `!` | A key rule, read slowly |
| `[pause]` | A short pause |
| Anything else | Normal narration |

The program reads the notes exactly as written. **It does not translate them**, so write the notes in the language you want to hear.

## Why is the sample in Hindi?

**Why Hindi?** Frontline staff at bank and insurance branches across India often train best in the language they speak every day, and Timbre 3 is built for Indian languages. So the sample is a short Hindi module on customer identity checks (KYC), written the way a branch trainer would say it. It also shows both marks: two key rules read slowly and two short pauses.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("grahak ki pehchaan") can be read in more than one way, so the voice may guess wrong.

**What you can write, and what to expect:**

| What you write in the notes | Example | Set `--language` to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `हर नए खाते के लिए ग्राहक के मूल दस्तावेज़ देखना ज़रूरी है।` | `hi-IN` (the default) | **Recommended.** This is what the sample uses and what was tested. |
| **Hindi with a short English word or abbreviation** | `! कभी भी किसी ग्राहक का OTP या पासवर्ड न माँगें।` | `hi-IN` | The sample does this with `OTP`, and it was tested. For longer English words, write them in Hindi script too (पासवर्ड, not "password") so the line is read in one smooth voice. |
| **English** | `For every new account, check the customer's original documents.` | `en-IN` (Indian English) | Should work, but **not tested** with this cookbook. Run a one-slide test first and listen ([how](#try-a-one-slide-test-first)). |
| **Hindi, typed in English letters** ("Hinglish" typing) | `Har naye khaate ke liye grahak ke mool dastavez dekhna zaroori hai.` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the notes in Hindi script instead (tip below). |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `grahak` in English letters and it turns into `ग्राहक` as you go. Paste the result into the notes.

Other Indian languages, such as Tamil (`ta-IN`), Bengali (`bn-IN`) or Marathi (`mr-IN`), work the same way: the notes in that language's own script, with the matching code after `--language`. These have **not been tested** with this cookbook, so try a one-slide test first.

One deck is read in **one voice and one language**. For another language, make a copy of the deck with the notes rewritten in that language, and run it with a different `--language`.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [pptx_to_training_audio.py](pptx_to_training_audio.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [sample_deck.pptx](sample_deck.pptx) | **The sample deck:** three slides about customer identity checks (KYC), with Hindi speaker notes. You can open it in PowerPoint. | No. Use your own deck instead ([how](#use-your-own-deck)) |
| [make_sample_deck.py](make_sample_deck.py) | A small helper that builds `sample_deck.pptx` from scratch. You only need it if the sample deck gets changed or deleted ([how](#rebuild-the-sample-deck)). | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs, including `python-pptx`, which reads PowerPoint files. | No |
| [sample.mp3](sample.mp3) | What the finished result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your finished audio is saved in `out/module_01/`. | No |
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

- **Windows:** open this folder (`10-training-modules`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Something to write speaker notes (for your own deck)

You **don't need PowerPoint to run the program**. You only need it (or Google Slides, Keynote or LibreOffice Impress) to write the notes in your own deck. The sample deck is ready to use.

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

**Where to type this:** in the same terminal window, with the line starting with `(.venv)`. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Windows:**

```powershell
python dry_run.py pptx_to_training_audio.py --out out/test_module
```

**Mac:**

```bash
python3 dry_run.py pptx_to_training_audio.py --out out/test_module
```

**You should see** one line per slide, with its length and title, then a summary:

```text
  slide  1   10.8s  ग्राहक की पहचान: KYC की मूल बातें
  slide  2   15.3s  दस्तावेज़ जाँचते समय
  slide  3   10.3s  याद रखने वाली बातें
Saved 3 slide tracks, module.wav and manifest.json. Billable characters: 431
[dry run] 7 request(s), 431 billable characters
```

The test audio in `out/test_module` is just a beep, because nothing was really sent. That's expected. The lengths here are guesses; the real ones come in the next step.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python pptx_to_training_audio.py
```

**Mac:**

```bash
python3 pptx_to_training_audio.py
```

This reads [sample_deck.pptx](sample_deck.pptx) with the voice **Yashraj** in Hindi, and saves the result in `out/module_01`. It takes about a minute and costs about ₹0.78. **You should see** one line per slide, with how long its audio is:

```text
  slide  1    9.7s  ग्राहक की पहचान: KYC की मूल बातें
  slide  2   13.2s  दस्तावेज़ जाँचते समय
  slide  3    9.3s  याद रखने वाली बातें
Saved 3 slide tracks, module.wav and manifest.json. Billable characters: 431
```

The short command uses these settings. Typing them out in full does exactly the same thing:

| Setting | Used by the short command | Change it with |
|---|---|---|
| The deck | `sample_deck.pptx` | `--deck` |
| The voice | `Yashraj` | `--voice` |
| The language of the notes | `hi-IN` (Hindi) | `--language` |
| Where the result goes | `out/module_01` | `--out` |

### Step 6: Listen to your result

Open the `out` folder inside this folder, then `module_01`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **slide_01.wav**, **slide_02.wav**, **slide_03.wav** | One track per slide. | Double-click to play. |
| **module.wav** | All three slides in one track, with a 1.5 second pause between slides. | Double-click to play. It should sound like [sample.mp3](sample.mp3). |
| **manifest.json** | The list of slides. | Open it in any text editor, or give it to whoever runs your learning system. |

`manifest.json` looks like this (the numbers here are from the free test, so a real run's lengths are a little different):

```text
{
  "deck": "sample_deck.pptx",
  "voice": "Yashraj",
  "language": "hi-IN",
  "total_seconds": 39.5,
  "slides": [
    {
      "slide": 1,
      "title": "ग्राहक की पहचान: KYC की मूल बातें",
      "file": "slide_01.wav",
      "seconds": 10.8
    },
    ...
  ]
}
```

| Field | What it means |
|---|---|
| `deck`, `voice`, `language` | Which deck, voice and language were used. |
| `total_seconds` | The length of `module.wav`, in seconds. |
| `slides` | One entry per slide that has notes: its number in the deck, its title, its audio file and its length in seconds. |

## Make it your own

### Use your own deck

1. **Open your deck** in PowerPoint. To see the notes box, click **Notes** at the bottom of the window (or **View > Notes**). In Google Slides, the notes box is under each slide.
2. **Write what the trainer would say**, in the language you want to hear. **Press Enter after each sentence or two.** Each line is read on its own.
3. **Use the two marks** where you need them (rules below).
4. **Slides with no notes** (like a title slide) are skipped. That's fine.
5. **Save the deck as a `.pptx` file in this folder.** From Google Slides, use **File > Download > Microsoft PowerPoint (.pptx)**. From Keynote, use **File > Export To > PowerPoint**. An old `.ppt` file won't work; save it again as `.pptx`.

#### The rules for the speaker notes

| Kind of line | How to write it | Example | How it's read |
|---|---|---|---|
| **Normal line** | Just the words. One sentence or two per line. | `हर नए खाते के लिए ग्राहक के मूल दस्तावेज़ देखना ज़रूरी है।` | At normal pace. |
| **Key rule** | `!` as the **very first character** of the line, then the rule. | `! कभी भी किसी ग्राहक का OTP या पासवर्ड न माँगें।` | Slowly. Only this line; the next line is back to normal pace. The `!` is not read. |
| **Pause** | `[pause]` anywhere in a line, in small letters with square brackets. | `[pause] धन्यवाद।` | A short pause (about half a second) at that point. |
| **Blank line** | Leave it empty. | | Ignored. |
| **Audio tag** | A tag in angle brackets, like `<laugh>`. | `<laugh> चलिए शुरू करते हैं।` | See [the 13 tags](#tips-for-the-notes). Keep them rare in training. |

**Pauses added for you:** half a second between lines, and 1.5 seconds between slides. They're added on your computer, so they're free.

**The slide title** (the title box on the slide) goes into `manifest.json`. It is **not** read aloud. A slide with no title box is listed as `Slide 4` and so on.

#### Example: the sample deck's notes, explained

Here are the notes of all three slides in [sample_deck.pptx](sample_deck.pptx). The left side is exactly what's in the notes box. The right side (after `->`) is an explanation and is **not** part of the notes.

```text
Slide 1 (title: ग्राहक की पहचान: KYC की मूल बातें)
नमस्ते। इस मॉड्यूल में हम ग्राहक की पहचान ...       -> normal pace
यह प्रशिक्षण लगभग पाँच मिनट का है। [pause] चलिए ...   -> 0.5 s gap; a short pause in the middle of the line

Slide 2 (title: दस्तावेज़ जाँचते समय)                  -> 1.5 s gap between slides
हर नए खाते के लिए ग्राहक के मूल दस्तावेज़ ...         -> normal pace
! कभी भी किसी ग्राहक का OTP या पासवर्ड न माँगें।      -> 0.5 s gap; key rule, read slowly
अगर कोई दस्तावेज़ संदिग्ध लगे, तो ...                 -> 0.5 s gap; back to normal pace

Slide 3 (title: याद रखने वाली बातें)                   -> 1.5 s gap between slides
! ग्राहक की जानकारी केवल सिस्टम में दर्ज करें, ...      -> key rule, read slowly
[pause] धन्यवाद। अब आप इस मॉड्यूल की क्विज़ ...       -> 0.5 s gap; starts with a short pause
```

The `Slide 1 (title: ...)` lines are only labels here. They are not in the notes.

#### A blank template to start from

Paste this into the notes box of one slide, then replace the words. It is in English, so run it with `--language en-IN` (English has **not been tested** with this cookbook, so try it on one slide first).

```text
Welcome. In this module we will learn how to check a customer's identity.
For every new account, look at the customer's original documents.
! Never ask a customer for their OTP or password.
If a document looks suspicious, tell your branch manager straight away.
[pause] Thank you. You can now take the quiz for this module.
```

#### Run your own deck

If your deck is called `kyc_training.pptx`, test it for free first, the same way as in [Step 4](#step-4-test-it-for-free). This also shows the exact character count:

**Windows:**

```powershell
python dry_run.py pptx_to_training_audio.py --deck kyc_training.pptx --out out/test_kyc_training
```

**Mac:**

```bash
python3 dry_run.py pptx_to_training_audio.py --deck kyc_training.pptx --out out/test_kyc_training
```

Then run it for real:

**Windows:**

```powershell
python pptx_to_training_audio.py --deck kyc_training.pptx --out out/kyc_training
```

**Mac:**

```bash
python3 pptx_to_training_audio.py --deck kyc_training.pptx --out out/kyc_training
```

Use a different `--out` folder for each module, or the new run replaces the old files.

#### Try a one-slide test first

Before a full deck in a new language or with a new voice, make a copy of the deck with just one slide, run it for real (it costs a few paise), and listen. If it sounds right, run the whole deck.

### Change the voice or language

Add `--voice` and `--language` to the command. For example, to read your deck with the voice Vasudha in Hindi:

**Windows:**

```powershell
python pptx_to_training_audio.py --deck kyc_training.pptx --voice Vasudha --language hi-IN --out out/kyc_training
```

**Mac:**

```bash
python3 pptx_to_training_audio.py --deck kyc_training.pptx --voice Vasudha --language hi-IN --out out/kyc_training
```

| Option | What it means | Rules |
|---|---|---|
| `--voice` | The voice that reads every slide. | One of the [13 voices](#the-13-voices) below. Spelling and capital letters matter. |
| `--language` | The language the notes are written in, like `hi-IN` for Hindi or `en-IN` for English. | Must match the notes. The program does not translate. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

Clear, professional voices suit training. **Use the same voice across a course** so learners get used to it.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own notes before you pick one.

### Tips for the notes

- **Reserve `!` (read slowly) for rules with consequences.** If every line is a key rule, none of them stands out.
- **Put `[pause]` after a question** you want learners to think about before you give the answer.
- **You can also type audio tags straight into the notes**, like `<laugh>`, but skip expressive ones. A light opener is fine, but compliance content should sound steady.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. (`!` and `[pause]` are just easier ways to type `<slow>` and `<pauses>`.)

### Rebuild the sample deck

[make_sample_deck.py](make_sample_deck.py) writes `sample_deck.pptx` from scratch, with the three slides and their notes. It works offline and costs nothing. You only need it if the sample deck was changed or deleted:

**Windows:**

```powershell
python make_sample_deck.py
```

**Mac:**

```bash
python3 make_sample_deck.py
```

**You should see:**

```text
Saved sample_deck.pptx
```

It replaces any `sample_deck.pptx` already in this folder, without asking.

## If something goes wrong

The program checks your deck before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'pptx'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: kyc_training.pptx not found. Run make_sample_deck.py to create the sample deck, or pass --deck.` | There's no deck with that name in this folder. | Check the spelling after `--deck`, and that the deck is saved in this folder. For the sample, see [Rebuild the sample deck](#rebuild-the-sample-deck). |
| `Error: Could not open old.ppt as a PowerPoint deck` | The file is not a `.pptx` deck, for example an old `.ppt` file or a PDF. Nothing was charged. | Open it in PowerPoint (or Google Slides, Keynote) and save it again as `.pptx`. |
| `No speaker notes found in the deck.` | None of the slides have notes. | Add notes to your slides ([how](#use-your-own-deck)) and save the deck again. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in the notes is misspelled or not supported. | Fix it using the [list of 13 tags](#tips-for-the-notes). |
| A key rule is read at normal pace | The `!` is not the very first character of the line (for example there's a word or a bullet before it). | Put `!` at the very start of the line. See [the rules for the speaker notes](#the-rules-for-the-speaker-notes). |
| There's no pause where you put `[pause]`, or you hear the word read out | The mark is written differently, like `[Pause]`, `(pause)` or `[ pause ]`. | Write it exactly as `[pause]`, in small letters with square brackets and no spaces. |
| `'Yashraj ' is not a voice this cookbook uses` | The name after `--voice` is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice sounds wrong or reads Hindi words like English | The notes are Hindi typed in English letters, or `--language` doesn't match the notes. | Write Hindi in Hindi script and check `--language`. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[sample_deck.pptx<br/>speaker notes] --> B[Read the notes<br/>slide by slide]
  B --> C[Apply the marks<br/>! and pause]
  C --> D[Send each line<br/>to Timbre 3]
  D --> E[Join lines into<br/>one track per slide]
  E --> F[out/module_01/<br/>slide tracks, module.wav,<br/>manifest.json]
```

Reading it left to right:

1. **The deck** is the PowerPoint file you give it.
2. **Read the notes.** The program opens the deck and takes the speaker notes from each slide, line by line. Slides without notes are skipped.
3. **Apply the marks.** A line starting with `!` gets a "read slowly" tag, and `[pause]` becomes a pause tag. Then every tag is checked. If anything is wrong, it stops here, before spending anything.
4. **Send each line to Timbre 3.** Each line goes on its own, so "read slowly" covers only the key rule and the next line is back to normal pace.
5. **Join lines into one track per slide.** Lines are joined with a half-second pause, and slides with a longer pause. These pauses are added on your computer, so they're free.
6. **The finished files** land in `out/module_01`: a track for each slide, the whole module, and the manifest.

## For developers: how the code works

The program is one file, [pptx_to_training_audio.py](pptx_to_training_audio.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the line, runs `pptx_to_training_audio.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `GAP_MS` | The silence between lines (500 ms) and between slides (1,500 ms). |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `read_notes()` | Opens the deck with `python-pptx` and returns each slide's number, title and note lines. |
| `to_speech()` | Applies the notes markup: `!` becomes `<slow>`, `[pause]` becomes `<pauses>`. |
| `main()` | Validates, synthesises each line, writes the slide tracks, `module.wav` and `manifest.json`. |

[make_sample_deck.py](make_sample_deck.py) is a separate short helper that builds the sample deck with `python-pptx`, using the title-only layout and putting the lines in each slide's notes.

Trainers already write what they would say in the speaker notes. The script reads those notes slide by slide and applies two simple markup rules, so the trainer controls the delivery without learning tag syntax.

### Step 1: Read the notes from the deck

```python
for n, slide in enumerate(Presentation(str(deck)).slides, start=1):
    if not slide.has_notes_slide:
        continue
    notes = slide.notes_slide.notes_text_frame.text
    lines = [line.strip() for line in notes.splitlines() if line.strip()]
```

Slides without notes are skipped, so title and section slides don't need any.

### Step 2: Apply the markup

```python
def to_speech(line: str) -> str:
    """Apply the notes markup: key rules are read slowly, [pause] becomes a pause tag."""
    line = line.replace("[pause]", "<pauses>")
    if line.startswith("!"):
        return f"<slow> {line[1:].strip()}"
    return line
```

Each line is sent as its own request. A tag lasts until the end of its request, so `<slow>` covers only the key rule and the next line returns to normal pace.

### Step 3: Narrate each slide

Every request names the Timbre 3 model, set once as `MODEL` at the top of the script.

```python
audio = client.synthesize(text, voice=args.voice, model=MODEL,
                          language=args.language, audio_config=AUDIO)
```

The slide tracks are saved individually so learners can replay one slide, and are also joined into `module.wav` for a single listen.

### Command-line options

`pptx_to_training_audio.py`:

| Option | Default | Meaning |
|---|---|---|
| `--deck` | `sample_deck.pptx` | The PowerPoint deck to read |
| `--voice` | `Yashraj` | The Timbre 3 voice |
| `--language` | `hi-IN` | The language of the notes |
| `--out` | `out/module_01` | The folder to save the slide tracks, `module.wav` and `manifest.json` in |

Defaults are found next to the script, so it runs from any folder. `make_sample_deck.py` takes no options.

## Before you roll it out

Training content on regulated topics such as KYC or data handling should be reviewed by your compliance team in each language before release. The sample deck is demo content only.

## Cost

You pay once per module, and every learner reuses the audio. Gnani charges ₹18 per 10,000 characters, and tags count as characters (angle brackets included). The sample deck's notes are 431 characters, so it costs about ₹0.78. A 15-slide module with about 60 words of notes per slide comes to roughly 5,000 characters in Hindi, about ₹9. Changing one slide still means running the whole deck again, unless you make a copy of the deck with only that slide. [Step 4](#step-4-test-it-for-free) tells you the exact count for your own deck before you spend anything.

| Service | What it does | Price |
|---|---|---|
| Timbre (`timbre-v3.0`) | Text to speech | ₹18 per 10,000 characters (₹1.80 per 1,000) |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **SRT to timed voiceover**, to dub recorded training videos
- **Listen-to-article for publishers**, for policy documents and circulars
- **Discharge instructions in the patient's language**, for patient-facing hospital audio a clinician approves first

<details>
<summary><strong>Full script</strong> (the whole of pptx_to_training_audio.py, for reading on the web)</summary>

```python pptx_to_training_audio.py
"""Turn the speaker notes of a training deck into narrated audio, one track per slide.

Notes markup:
    a line starting with "!"   a key rule, read slowly
    [pause]                    a short pause
    everything else            normal narration

Usage:
    python3 pptx_to_training_audio.py --deck sample_deck.pptx --voice "Yashraj" --language hi-IN --out out/module_01
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import wave
from pathlib import Path

from pptx import Presentation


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
GAP_MS = {"line": 500, "slide": 1500}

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


def read_notes(deck: Path) -> list[dict]:
    """Return [{"slide": n, "title": str, "lines": [str]}] for slides that have notes."""
    slides = []
    try:
        presentation = Presentation(str(deck))
    except Exception as err:  # python-pptx raises its own errors for .ppt and other non-pptx files
        raise ValueError(f"Could not open {deck.name} as a PowerPoint deck ({type(err).__name__}). "
                         "Use a .pptx file. If it's an old .ppt, open it in PowerPoint and save it as .pptx.") from None
    for n, slide in enumerate(presentation.slides, start=1):
        if not slide.has_notes_slide:
            continue
        notes = slide.notes_slide.notes_text_frame.text
        lines = [line.strip() for line in notes.splitlines() if line.strip()]
        if lines:
            title = slide.shapes.title.text if slide.shapes.title is not None else f"Slide {n}"
            slides.append({"slide": n, "title": title, "lines": lines})
    return slides


def to_speech(line: str) -> str:
    """Apply the notes markup: key rules are read slowly, [pause] becomes a pause tag."""
    line = line.replace("[pause]", "<pauses>")
    if line.startswith("!"):
        return f"<slow> {line[1:].strip()}"
    return line


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--deck", type=Path, default=HERE / "sample_deck.pptx")
    parser.add_argument("--voice", default="Yashraj")
    parser.add_argument("--language", default="hi-IN")
    parser.add_argument("--out", type=Path, default=HERE / "out/module_01")
    args = parser.parse_args()

    if not args.deck.exists():
        raise FileNotFoundError(f"{args.deck} not found. Run make_sample_deck.py to create the sample deck, or pass --deck.")
    slides = read_notes(args.deck)
    if not slides:
        raise SystemExit("No speaker notes found in the deck.")
    for slide in slides:
        for line in slide["lines"]:
            check_tags(to_speech(line))

    client = TimbreClient()
    params, module_frames, manifest, billable = None, [], [], 0
    for slide in slides:
        slide_frames = []
        for line in slide["lines"]:
            text = to_speech(line)  # each line is its own request, so <slow> ends with the line
            audio = client.synthesize(text, voice=args.voice, model=MODEL,
                                      language=args.language, audio_config=AUDIO)
            billable += len(text)
            p, f = read_wav(audio)
            params = params or p
            if slide_frames:
                slide_frames.append(silence(params, GAP_MS["line"]))
            slide_frames.append(f)
        joined = b"".join(slide_frames)
        path = args.out / f"slide_{slide['slide']:02d}.wav"
        write_wav(path, params, joined)
        if module_frames:
            module_frames.append(silence(params, GAP_MS["slide"]))
        module_frames.append(joined)
        manifest.append({"slide": slide["slide"], "title": slide["title"], "file": path.name,
                         "seconds": round(seconds(params, joined), 1)})
        print(f"  slide {slide['slide']:>2}  {manifest[-1]['seconds']:>5.1f}s  {slide['title'][:40]}")

    module = b"".join(module_frames)
    write_wav(args.out / "module.wav", params, module)
    (args.out / "manifest.json").write_text(
        json.dumps({"deck": args.deck.name, "voice": args.voice, "language": args.language,
                    "total_seconds": round(seconds(params, module), 1), "slides": manifest},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Saved {len(manifest)} slide tracks, module.wav and manifest.json. Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
```

</details>
