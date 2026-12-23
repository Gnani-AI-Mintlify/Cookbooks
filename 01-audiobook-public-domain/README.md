# Build audiobooks from public-domain Indian literature

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a story written as plain text into one narrated audiobook file, with a different voice for each character, using Gnani's Timbre 3 text-to-speech. The sample costs about ₹1.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the 52-second story this cookbook makes from the text in [sample_chapter.txt](sample_chapter.txt).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹1 to run the sample (604 characters) |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). English works too. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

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
11. [Cost](#cost)
12. [Next steps](#next-steps)
13. [Common questions](#common-questions)

## What this does, in plain words

An **audiobook** is a story read aloud. This one sounds like a radio play: a narrator tells the story, and each character speaks in their own voice.

**You give it two small text files:**

| File | What's in it | Example |
|---|---|---|
| **The story** | Every paragraph on its own line, starting with who speaks. A line with only `***` marks a scene break. | `MEERA: दादी, आज कौन सी कहानी सुनाओगी?` |
| **The cast list** | Which voice reads which character, and the language of the story. | MEERA is read by the voice **Lakshmi** |

It sends each paragraph to Gnani's text-to-speech service (called **Timbre 3**), gets back the spoken audio, and **gives you one thing:**

| You get | What it is |
|---|---|
| **The finished chapter** (`chapter_01.wav`) | One audio file you can play, with every paragraph in order and short pauses between them. |

You can also put small **audio tags** in the story, like `<whispers>` or `<giggle>`, and the voice will whisper or giggle at that point.

## Why is the sample in Hindi?

**Why Hindi?** This cookbook is about narrating Indian literature, and much of the best-loved public-domain writing, such as Premchand's stories, is in Hindi. Timbre 3 is built for Indian languages. So the sample is a short Hindi story about a grandmother telling her granddaughter the tale of a king who was afraid of his own shadow. It is original demo text written for this cookbook, in the style of such a story. It also shows off the Hindi voices and the audio tags (whispers, giggles, a shout).

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("Dadi, aaj kaun si kahani sunaogi?") can be read in more than one way, so the voice may guess wrong.

**What you can write, and what to expect:**

| What you write | Example | Set `language` in [cast.json](cast.json) to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `MEERA: दादी, आज कौन सी कहानी सुनाओगी?` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **English** | `MEERA: Grandma, which story will you tell today?` | `en-IN` (Indian English) | Works. The sample has only been tested in Hindi, so listen to a short test first ([how](#try-a-two-line-test-first)). |
| **Hindi, typed in English letters** ("Hinglish" typing) | `MEERA: Dadi, aaj kaun si kahani sunaogi?` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the line in Hindi script instead (tip below). |
| **Hindi with a few English words** | `RAJA: मेरा ताज कहाँ है? मेरा क्राउन!` | `hi-IN` | Write the English word in Hindi script too (क्राउन, not "crown") so the whole line is read in one smooth voice. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `dadi` in English letters and it turns into `दादी` as you go. Paste the result into your story.

Other Indian languages, such as Bengali (`bn-IN`) for Tagore, Tamil (`ta-IN`) or Marathi (`mr-IN`), are written the same way: in that language's own script, with the matching code in `language`. These have not been tested with this cookbook either, so try a short test first.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_audiobook.py](make_audiobook.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [sample_chapter.txt](sample_chapter.txt) | **The story.** A short Hindi story about a grandmother and a king. | Only to narrate your own story ([how](#use-your-own-story)) |
| [cast.json](cast.json) | **The cast list:** which voice reads which character, and the language. | Only to change voices or language ([how](#change-the-voices-and-the-language)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the finished chapter sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your finished audio is saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**. When it finishes, close any terminal windows you already had open: only new ones can find Python.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer, even if your Mac seems to have Python already: Apple's built-in copy is too old (3.9). When it finishes, close any Terminal windows you already had open: only new ones find the new Python.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`01-audiobook-public-domain`, the one with this README and `sample.mp3` in it) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder** (on some Macs it's switched off: **System Settings > Keyboard > Keyboard Shortcuts > Services > Files and Folders** turns it on). (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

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

**You should see** `Python 3.10` or any higher number, such as `Python 3.14.0`. If you see `python is not recognized` (Windows), `Python 3.9` or a pop-up asking to install "command line developer tools" (Mac), see [If something goes wrong](#if-something-goes-wrong).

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

This creates a folder called `.venv` (short for "virtual environment") where this program keeps its **add-ons**, the extra pieces of Python software it needs, separate from the rest of your computer.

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
> **Windows:** if you see "running scripts is disabled on this system", type `Set-ExecutionPolicy -Scope Process Bypass`, press **Enter**, answer `Y`, then run 1b again. This only affects the window you have open.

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

**You should see** a line starting with `Successfully installed`, near the end. If a `[notice] A new release of pip is available` message comes after it, ignore it: the install worked.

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

**3c. Paste your key.** The file has a line `GNANI_API_KEY=`. Click at the very end of that line and paste your key right after the `=` sign, so it looks like this (with your real key):

```text
GNANI_API_KEY=vach_abc123yourkeyhere
```

No quotes and no spaces. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you the **billable characters**: how many letters, spaces and tags a real run would charge you for.

**Windows:**

```powershell
python dry_run.py make_audiobook.py --out out/test_beep.wav
```

**Mac:**

```bash
python3 dry_run.py make_audiobook.py --out out/test_beep.wav
```

**You should see** each paragraph with who speaks it, then a summary:

```text
  NARRATOR   गाँव के किनारे एक पुराना बरगद का पेड़ था, और उसके
  NARRATOR   उस शाम हवा ठंडी थी। <pauses> दूर कहीं मंदिर की घंट
  ...
  MEERA      <whispers> फिर क्या हुआ, दादी?
Saved out\test_beep.wav (55.4s). Billable characters: 604
[dry run] 10 request(s), 604 billable characters
```

On a Mac the file is shown as `out/test_beep.wav`, with `/` instead of `\`. `out/test_beep.wav` is just a beep, because nothing was really sent. That's expected. The length is close to a real run but not exact.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python make_audiobook.py
```

**Mac:**

```bash
python3 make_audiobook.py
```

This takes about a minute and costs about ₹1. **You should see** one line per paragraph as it's spoken, then a summary:

```text
  NARRATOR   गाँव के किनारे एक पुराना बरगद का पेड़ था, और उसके
  NARRATOR   उस शाम हवा ठंडी थी। <pauses> दूर कहीं मंदिर की घंट
  MEERA      <giggle> दादी, आज कौन सी कहानी सुनाओगी?
  ...
Saved C:\...\01-audiobook-public-domain\out\chapter_01.wav (51.7s). Billable characters: 604
```

The `Saved` line shows the full path to this folder on your computer (on a Mac, with `/` instead of `\`).

### Step 6: Listen to your result

Open the `out` folder inside this folder. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **chapter_01.wav** | The whole story, narrated. | Double-click to play (on a Mac, you can also select it in Finder and press **Space**). It should sound like [sample.mp3](sample.mp3). |

## Make it your own

### Use your own story

Open [sample_chapter.txt](sample_chapter.txt) in any text editor (Notepad, TextEdit, VS Code) and replace the text with your own.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The rules for every line

| Kind of line | How to write it | Example | Spoken? |
|---|---|---|---|
| **Paragraph** | Speaker's name in CAPITALS, a colon, then the words. A whole paragraph goes on **one line**. | `DADI: <whispers> आज उस राजा की कहानी...` | **Yes** |
| **Scene break** | `***` on a line of its own, nothing else. | `***` | No. Adds a longer pause. |
| **Note to yourself** | Start the line with `#`. | `# Chapter 2 starts here` | No. Ignored. |
| **Blank line** | Leave it empty. | | No. Ignored. |

**Speaker names:** start with a capital letter, then use only CAPITALS, numbers and `_`, with no spaces (`RAJA`, `OLD_MAN` or `GUARD_2`, not `Old Man` or `2ND_GUARD`), and put the colon straight after the name with no space before it. Every speaker must also be listed in [cast.json](cast.json). The narrator is a speaker too, so write `NARRATOR:` in front of every narrated paragraph.

**Long paragraphs are fine.** A paragraph over 800 characters is split at the end of a sentence (after `.`, `!`, `?` or `।`) and sent in pieces. You hear it as one paragraph, and an audio tag like `<whispers>` carries on into the next piece. (800 is this program's own setting, to keep each request small. A single sentence longer than 800 characters is sent whole.)

#### The pauses between paragraphs

All pauses are added on your computer, so they're free:

| Where | Pause |
|---|---|
| The same speaker keeps talking | 0.4 seconds |
| A different speaker starts | 0.7 seconds |
| At a `***` scene break | 1.8 seconds |

#### Example: what the sample story sounds like

Here is the whole sample story, with what the listener hears on each line. The left side is exactly what's in [sample_chapter.txt](sample_chapter.txt). The right side (after `->`) is an explanation and is **not** part of the file.

```text
# Sample chapter. This is original ...         -> note to yourself, ignored
NARRATOR: गाँव के किनारे एक पुराना बरगद ...       -> narrator (voice Yashraj) starts the story
NARRATOR: उस शाम हवा ठंडी थी। <pauses> ...       -> 0.4 s pause (same speaker), then narrator
MEERA: <giggle> दादी, आज कौन सी कहानी सुनाओगी?   -> 0.7 s pause (new speaker), Meera giggles
DADI: <whispers> आज उस राजा की कहानी, ...        -> 0.7 s pause, Dadi whispers
MEERA: अपनी परछाईं से? <laugh> ...              -> 0.7 s pause, Meera laughs mid-line
***                                           -> 1.8 s silence: scene break
NARRATOR: <slow> बहुत समय पहले, ...             -> narrator, slowly
RAJA: <shouting> दरबार में आज से ...             -> 0.7 s pause, the king shouts
NARRATOR: <whispers> मंत्री एक-दूसरे को ...       -> 0.7 s pause, narrator whispers
DADI: <giggle> और जानती हो मीरा, ...             -> 0.7 s pause, Dadi giggles
MEERA: <whispers> फिर क्या हुआ, दादी?           -> 0.7 s pause, Meera whispers; the story ends
```

#### A blank template to start from

Copy this into a new file, then replace each part. This one is in English, so set `"language": "en-IN"` in [cast.json](cast.json) and list these speaker names there (see [Change the voices](#change-the-voices-and-the-language)).

```text
# My story. Notes like this line are never spoken.
NARRATOR: Long ago, in a village by the river, there lived a clever potter.
NARRATOR: Every morning he walked to the market with his pots on his head.
POTTER: <excited> Fresh pots! Strong pots! The best pots in the kingdom!
***
NARRATOR: <slow> One day, the king himself stopped at his stall.
KING: <laugh> Strong pots, you say? Let us see.
POTTER: <whispers> Please, Your Majesty, not that one...
```

#### Run your own story

To keep the sample and use a new file instead, save your story as, say, `my_story.txt` in this folder and run:

**Windows:**

```powershell
python make_audiobook.py --chapter my_story.txt --out out/my_story.wav
```

**Mac:**

```bash
python3 make_audiobook.py --chapter my_story.txt --out out/my_story.wav
```

Your audiobook is saved as `out/my_story.wav`.

To test your story for free first, put `dry_run.py` before `make_audiobook.py`, the same way as in [Step 4](#step-4-test-it-for-free):

**Windows:**

```powershell
python dry_run.py make_audiobook.py --chapter my_story.txt --out out/test_my_story.wav
```

**Mac:**

```bash
python3 dry_run.py make_audiobook.py --chapter my_story.txt --out out/test_my_story.wav
```

#### Try a two-line test first

Before a whole chapter in a new language or with new voices, make a tiny story with just two lines, run it for real (it costs a few paise), and listen. If it sounds right, write the rest.

### Change the voices and the language

Open [cast.json](cast.json):

```json
{
  "language": "hi-IN",
  "voices": {
    "NARRATOR": "Yashraj",
    "MEERA": "Lakshmi",
    "DADI": "Kalpana",
    "RAJA": "Shubham"
  }
}
```

| Setting | What it means | How to change it |
|---|---|---|
| `language` | The language your story is written in. `hi-IN` means Hindi. | Use `en-IN` for English, or another code such as `bn-IN` (Bengali). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| `voices` (left side) | The speaker names. They must match the story **exactly**, in CAPITALS. | Add one line per character. |
| `voices` (right side) | The Timbre 3 voice for that character. | Use one of the 13 voices in the [voice list](#the-13-voices) below. Spelling and capital letters matter. |

For the English template above, `voices` would list `NARRATOR`, `POTTER` and `KING`. Keep the commas between lines and the quotes around every name, exactly as in the example. There is no comma after the last name in the list.

#### The 13 voices

This cookbook uses 13 of Timbre 3's 34 voices: 6 male and 7 female. Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | Gender | Voice | Gender |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own lines before you pick one. For a long book, choose a calm, clear narrator voice, because listeners will hear it for hours.

### Add feelings with audio tags

Put a tag in angle brackets where the voice should change: `DADI: <whispers> आज उस राजा की कहानी...`. The effect lasts until the next tag or the end of the paragraph.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Audio tag tips for audiobooks

- **Use two or three tags per paragraph at most.** More sounds over-acted.
- **A `<pauses>` before a surprise** works better than any adjective.
- **Keep the narrator mostly plain,** and save `<shouting>` for one or two moments in a chapter.

### Choose a story you're allowed to use

In India, books become free to use (public domain) 60 years after the author's death. Original-language works by authors who died in 1965 or earlier are a safe start, for example Premchand's Hindi stories or Tagore's Bengali writing. A modern translation can still be under copyright even when the original isn't. [Wikisource](https://wikisource.org) has many Indian-language originals. When in doubt, ask a legal advisor before publishing.

### Save as MP3

The program saves WAV files. To make an MP3, install the free tool ffmpeg: on Windows from [ffmpeg.org/download.html](https://ffmpeg.org/download.html), on a Mac with [Homebrew](https://brew.sh) by running `brew install ffmpeg`. Then run (the same command on Windows and Mac):

```bash
ffmpeg -i out/chapter_01.wav -b:a 128k out/chapter_01.mp3
```

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| A pop-up asks to install "command line developer tools", or `python3 --version` shows `Python 3.9` (Mac) | That's Apple's built-in Python, which is too old. | Click **Cancel** (or let it finish, either is fine), install Python from [python.org/downloads](https://www.python.org/downloads/), then close Terminal and open a new one. `python3 --version` should now show 3.10 or higher. |
| `Operation not permitted` or `PermissionError` (Mac) | macOS blocks Terminal from reading files in Downloads, Desktop and Documents. | Move this folder to a folder in your home folder, such as `Projects`, and open the terminal there ([how](#3-a-terminal-open-in-this-folder)). |
| `no such file or directory: .venv/bin/activate` (Mac) | Step 1a wasn't run, or the terminal is in a different folder. | Open the terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1a](#step-1-make-a-private-python-space), then 1b. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in your story is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: MEERA is not in cast.json. Speaker names in the script and cast file must match exactly, in CAPITALS.` | A speaker in the story is missing from the cast list. | Add them to [cast.json](cast.json), with the same spelling in CAPITALS. |
| `Error: Line has no SPEAKER: prefix` | A line in the story doesn't start with `NAME:`. Common causes: a lowercase name (`Meera:`), a space in the name (`OLD MAN:`), a space before the colon (`MEERA :`), a name with nothing after the colon, or one paragraph broken over two lines. | See [the rules for every line](#the-rules-for-every-line). Join a broken paragraph back into one line, or put `#` in front if it's a note. |
| `Error: 'Lakshmi ' (MEERA in cast.json) is not a voice this cookbook uses` | A voice name in [cast.json](cast.json) is misspelled. Nothing was charged. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Missing field 'language' in an input file` (or `'voices'`) | [cast.json](cast.json) is missing one of its two settings. | Put back `"language"` and `"voices"`, exactly as in [the example](#change-the-voices-and-the-language). |
| `Error: Expecting ',' delimiter` or `Error: Expecting property name enclosed in double quotes` | [cast.json](cast.json) has a missing or extra comma, or a missing quote. | Compare it with [the example](#change-the-voices-and-the-language): a comma after every line in `voices` except the last, and quotes around every name. |
| `Error: 'utf-8' codec can't decode byte` | The story was saved in a format other than plain text UTF-8. | Save it again as plain text, UTF-8 (in TextEdit, choose **Format > Make Plain Text** first). |
| `Error: File not found: my_story.txt` | The program can't find your story file. | Check the file is in this folder and the name after `--chapter` matches it exactly. |
| `The chapter has no lines to narrate.` | The story has only notes, blank lines or `***`. | Add at least one `SPEAKER: ...` line. |
| `Retrying (1 of 3): the API sent back empty audio` (or `the API returned 429` or `503`) | A temporary hiccup at Gnani's end, or too many requests at once. | Nothing. The program tries again by itself. |
| `Error: The API returned 503 on all 4 tries for: ...` (or `sent back empty audio on all 4 tries`) | The hiccup lasted through every retry. Lines finished before it were billed; the file wasn't saved. | Wait a minute and run the same command again. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice sounds wrong or reads Hindi words like English | The story is Hindi typed in English letters, or `language` doesn't match the story. | Write Hindi in Hindi script and check `language` in [cast.json](cast.json). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[sample_chapter.txt<br/>the story] --> C[Check every line]
  B[cast.json<br/>the voices] --> C
  C --> D[Send each paragraph<br/>to Timbre 3]
  D --> E[Join the clips<br/>with short pauses]
  E --> F[out/chapter_01.wav]
```

Reading it left to right:

1. **The story and the cast list** are the two files you give it.
2. **Check every line.** Before spending anything, the program makes sure every speaker has a voice and every tag is on the allowed list. If anything is wrong, it stops here and tells you what to fix.
3. **Send each paragraph to Timbre 3.** Each paragraph goes to Gnani's service on its own, with that character's voice, and comes back as a short audio clip. Very long paragraphs are split at the end of a sentence first.
4. **Join the clips.** The clips are joined in order with short silences: shorter when the same person keeps talking, longer when the speaker changes, longest at a `***` scene break. These pauses are added on your computer, so they're free.
5. **The finished file** lands in the `out` folder.

## For developers: how the code works

Everything is in one file, [make_audiobook.py](make_audiobook.py). Each paragraph is one POST to `https://api.vachana.ai/api/v1/tts/inference` with the `X-API-Key-ID` header, and one WAV comes back.

**Where the settings live:**

| To change | Edit |
|---|---|
| The voice for each character, and the language | [cast.json](cast.json) |
| The output format (sample rate) | `AUDIO` in the Settings block, right after the `timbre-client` block |
| The pauses between paragraphs | `GAP_MS`, same place |
| Where long paragraphs are split | `MAX_CHARS`, same place |
| The model ID and the voice list | `MODEL` and `VOICES` at the top of the `timbre-client` block (synced from `tools/tags.json`; don't edit by hand) |

The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. (REST means one request in, one finished audio file back.) It retries empty audio and temporary 429/5xx errors (4 tries, waiting 2, 4 and 6 s) and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the paragraph, runs `make_audiobook.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `split_long()` | Splits paragraphs over 800 characters at sentence ends. |
| `parse_chapter()` | Reads the story file into speaker lines and scene breaks. Files are read as `utf-8-sig`, so a file saved with a BOM (Windows PowerShell adds one) works too. |
| `read_wav()`, `silence()`, `write_wav()`, `seconds()` | Small WAV helpers built on Python's `wave` module, for joining clips. |
| `main()` | Validates every voice, speaker and tag, then synthesises, stitches and saves. |

### Check every tag before you spend credits

The API strips unknown tags silently. A typo like `<wisper>` still costs characters and comes back in a neutral voice, so the script checks the whole chapter first.

```python
def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )
```

### Split long paragraphs without losing the tag

A tag lasts until the next tag or the end of the request. If a long whispered paragraph is split in two, the second half would come back in a normal voice. `split_long` breaks at sentence ends (including `।`) and repeats the active tag at the start of the next chunk.

```python
carried, active = [], None
for chunk in chunks:
    first = TAG_RE.match(chunk.lstrip())
    if active and not (first and first.group(1) not in SILENCE_TAGS):
        chunk = f"<{active}> {chunk}"
    carried.append(chunk)
    delivery = [t for t in TAG_RE.findall(chunk) if t not in SILENCE_TAGS]
    if delivery:
        active = delivery[-1]
```

### Synthesise each paragraph

Every request names the Timbre 3 model, set once as `MODEL` at the top of the script.

```python
audio = client.synthesize(
    chunk,
    voice=voices[speaker],
    model=MODEL,
    language=language,
    audio_config=AUDIO,
)
```

### Stitch the chapter

Clips are joined with Python's built-in `wave` module. Silence added locally is free, while a `<pauses>` tag is billed, so use tags only for pauses inside a sentence.

```python
GAP_MS = {"same_speaker": 400, "speaker_change": 700, "scene": 1800}
```

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--chapter` | `sample_chapter.txt` | The story file |
| `--cast` | `cast.json` | The cast list |
| `--out` | `out/chapter_01.wav` | Where to save the audio |

Defaults are found next to the script, so it runs from any folder.

## Cost

Gnani's Timbre 3 text-to-speech costs ₹18 per 10,000 characters, and tags count as characters (angle brackets included). The sample story is 604 characters, so it costs about ₹1. A 10,000-character chapter costs about ₹18. [Step 4](#step-4-test-it-for-free) tells you the exact count for your own story before you spend anything. The pauses between paragraphs are added on your computer, so they're free.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Build your own audio microdramas**, for episodes with separate audio for each line and a cue sheet
- **Listen-to-article for publishers**, for one voice reading a long article

## Common questions

- **Do I need to know how to code?** No. You copy and paste the commands in [Steps 1 to 6](#run-it-step-by-step); it takes about 15 minutes the first time.
- **Does it work on a Mac?** Yes. Every step has a Mac box; install Python 3.10 or newer from python.org first, because the Mac's built-in Python is too old.
- **How much does a Timbre 3 audiobook cost?** ₹18 per 10,000 characters, tags included, so the 604-character sample costs about ₹1. The pauses between paragraphs are free.
- **Can I test it without paying?** Yes. [Step 4](#step-4-test-it-for-free) runs everything against a pretend service and prints the characters a real run would bill.
- **Which voices and tags can I use?** This cookbook uses [13 of Timbre 3's 34 voices](#the-13-voices) (6 male, 7 female) and [13 audio tags](#add-feelings-with-audio-tags), such as `<whispers>`, `<giggle>` and `<pauses>`.
- **Can I narrate Premchand or Tagore?** Yes, in the original language: in India a book is public domain 60 years after the author's death. A modern translation may still be under copyright ([more](#choose-a-story-youre-allowed-to-use)).

<details>
<summary><strong>Full script</strong> (the whole of make_audiobook.py, for reading on the web)</summary>

```python make_audiobook.py
"""Narrate a chapter of public-domain Indian literature with a cast of Timbre 3 voices.

Usage:
    python3 make_audiobook.py --chapter sample_chapter.txt --cast cast.json --out out/chapter_01.wav
"""

from __future__ import annotations

import argparse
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


# Settings. Voices and language are in cast.json; everything else you'd tune is here.
MAX_CHARS = 800  # this script's own choice, not a Timbre limit: long paragraphs split at sentence ends
AUDIO = AudioConfig(sample_rate=44100)  # the output format: WAV, 16-bit linear PCM, mono
GAP_MS = {"same_speaker": 400, "speaker_change": 700, "scene": 1800}  # silence added between clips (free)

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
SILENCE_TAGS = {"pauses"}
TAG_RE = re.compile(r"<([^<>\n]+)>")


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted(
        {t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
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


SENTENCE_END = re.compile(r"(?<=[.!?।])\s+")


def split_long(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Split at sentence ends and carry the active tag into the next chunk.

    A tag lasts until the next tag or the end of the request, so a chunk that
    starts mid-whisper would otherwise come back in a neutral voice.
    """
    if len(text) <= max_chars:
        return [text]
    chunks, current = [], ""
    for sentence in SENTENCE_END.split(text):
        if current and len(current) + len(sentence) + 1 > max_chars:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)

    carried, active = [], None
    for chunk in chunks:
        first = TAG_RE.match(chunk.lstrip())
        if active and not (first and first.group(1) not in SILENCE_TAGS):
            chunk = f"<{active}> {chunk}"
        carried.append(chunk)
        delivery = [t for t in TAG_RE.findall(chunk) if t not in SILENCE_TAGS]
        if delivery:
            active = delivery[-1]
    return carried


LINE_RE = re.compile(r"^([A-Z][A-Z0-9_]*):\s*(.+)$")


def parse_chapter(path: Path) -> list[tuple[str, str | None, str | None]]:
    """Return ("line", SPEAKER, text) items and ("scene", None, None) breaks."""
    items = []
    # utf-8-sig also reads files saved with a BOM, which Windows PowerShell and some editors add
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line == "***":
            items.append(("scene", None, None))
            continue
        match = LINE_RE.match(line)
        if not match:
            raise ValueError(f"Line has no SPEAKER: prefix (speaker names must be in CAPITALS, like NARRATOR:): {line[:60]!r}")
        items.append(("line", match.group(1), match.group(2)))
    return items


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--chapter", type=Path,
                        default=HERE / "sample_chapter.txt")
    parser.add_argument("--cast", type=Path, default=HERE / "cast.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/chapter_01.wav")
    args = parser.parse_args()

    cast = json.loads(args.cast.read_text(encoding="utf-8-sig"))
    language, voices = cast["language"], cast["voices"]
    items = parse_chapter(args.chapter)

    # Validate the whole chapter before spending any credits.
    for speaker, voice in voices.items():
        if voice not in VOICES:  # otherwise a typo only shows up at that speaker's first line, after earlier lines are billed
            raise ValueError(f"'{voice}' ({speaker} in {args.cast.name}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
    for kind, speaker, text in items:
        if kind == "line":
            if speaker not in voices:
                raise ValueError(f"{speaker} is not in {args.cast.name}. Speaker names in the script and cast file must match exactly, in CAPITALS.")
            check_tags(text)

    client = TimbreClient()  # reads GNANI_API_KEY from the environment
    params, frames, billable, previous = None, [], 0, None

    for kind, speaker, text in items:
        if kind == "scene":
            if params:
                frames.append(silence(params, GAP_MS["scene"]))
            previous = None
            continue
        for chunk in split_long(text):
            audio = client.synthesize(
                chunk,
                voice=voices[speaker],
                model=MODEL,
                language=language,
                audio_config=AUDIO,
            )
            billable += len(chunk)  # tags count toward billable characters
            p, f = read_wav(audio)
            if params is None:
                params = p
            elif previous is not None:
                gap = "same_speaker" if speaker == previous else "speaker_change"
                frames.append(silence(params, GAP_MS[gap]))
            frames.append(f)
            previous = speaker
        print(f"  {speaker:<10} {text[:50]}")

    if params is None:
        raise SystemExit("The chapter has no lines to narrate.")
    audio_frames = b"".join(frames)
    write_wav(args.out, params, audio_frames)
    print(
        f"Saved {args.out} ({seconds(params, audio_frames):.1f}s). Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
```

</details>
