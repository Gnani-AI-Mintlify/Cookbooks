# Game localisation pipeline

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Translate a game's English dialogue into Indian languages and voice every line, with each character keeping its own voice and acting direction.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 21 seconds of the guard, the merchant, the oracle and the kid speaking Hindi, made from [strings.json](strings.json) and the Hindi lines in [sample_translations.json](sample_translations.json).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹1 to voice the sample in Hindi (339 characters). Translating with Evon costs a little extra. |
| **Difficulty** | Intermediate. No coding, but you edit small settings files and choose between two ways to run it. |
| **Language of the sample** | English lines, voiced in Hindi written in Hindi script (देवनागरी). Evon can also translate into Tamil, Kannada, Bengali and more. See [Which languages does this work with?](#which-languages-does-this-work-with) |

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

**Localising** a game means making it work in other languages. Here that means the spoken dialogue.

**You give it two small files** (and a third one if you already have translations):

| File | What's in it | Example |
|---|---|---|
| **The lines** ([strings.json](strings.json)) | Every line of dialogue in English, with a short name for the line and who says it. | The guard says: `Halt! Nobody enters the fort after sunset.` |
| **The characters** ([characters.json](characters.json)) | Whether each character is male or female, and, if you like, the exact voice they should have in a language. | The oracle is female and speaks Hindi as **Kalpana** |
| **Your own translations** (optional, like [sample_translations.json](sample_translations.json)) | Ready-made translations of the lines. If you give this, no AI translation is used. | `"guard_halt": "रुको! सूरज ढलने के बाद..."` |

Then, for every language you pick (Hindi, Tamil, Kannada and Bengali by default):

1. **Evon**, Gnani's AI writing model, translates each line. It keeps any **audio tags** in place. Audio tags are small notes in angle brackets, like `<whispers>` or `<giggle>`, that tell the voice how to act.
2. **The program checks the translation** kept the same tags in the same order. If not, it asks Evon once more. If it's still wrong, the line is marked "needs review" instead of being voiced wrong.
3. **Gnani's text-to-speech service** (called **Timbre 3**) speaks each line in the character's voice and saves it as a small audio file.

**You get three things:**

| You get | What it is |
|---|---|
| **One folder of audio per language** | One small audio file per line, named after the line (like `guard_halt.ogg`), so your game can find it. |
| **translations.json** | A copy of every translation. You can fix any line by hand and voice it again. |
| **report.csv** | A table with every line in every language. It flags the lines a person should check before the game ships. It opens in Excel or Google Sheets. |

**You don't have to use Evon.** If you already have translations, give them to the program in a file and it only does the voicing. The included sample does exactly that for Hindi.

## Which languages does this work with?

**The lines you write are in English.** English is the language game writers usually start in, so [strings.json](strings.json) holds English lines with the audio tags written once. Every language then gets the same acting direction.

**The sample is voiced in Hindi** because Timbre 3 is built for Indian languages and Hindi has the widest audience. The Hindi lines are in [sample_translations.json](sample_translations.json), so you can hear the result without Evon.

**Why Hindi script and not English letters?** The voice reads exactly what it is given. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("ruko, suraj dhalne ke baad") can be read in more than one way, so the voice may guess wrong. Evon writes each language in its own script, and your own translations should be the same.

**The languages the program knows:**

| Code | Language | What was tested |
|---|---|---|
| `hi-IN` | Hindi | **Tested.** The sample translations were voiced for real. This is what [sample.mp3](sample.mp3) is. |
| `ta-IN` | Tamil | One of the four default languages of the full Evon run ([Step 6](#step-6-run-it-for-real-with-evon-translating)). Listen before you ship. |
| `kn-IN` | Kannada | One of the four default languages of the full Evon run. Listen before you ship. |
| `bn-IN` | Bengali | One of the four default languages of the full Evon run. Listen before you ship. |
| `en-IN` | Indian English | Not tested. |
| `te-IN` | Telugu | Not tested. |
| `ml-IN` | Malayalam | Not tested. |
| `mr-IN` | Marathi | Not tested. |
| `gu-IN` | Gujarati | Not tested. |
| `pa-IN` | Punjabi | Not tested. |

For anything marked "not tested", voice two or three lines first and have a native speaker listen ([how](#choose-the-languages)).

**What you can put in a translations file, and what to expect:**

| What you write | Example | What to expect |
|---|---|---|
| **Hindi, in Hindi script** | `"guard_halt": "रुको! सूरज ढलने के बाद किले में कोई नहीं जाएगा।"` | **Recommended.** This is what the sample uses and what was tested. |
| **Another language, in its own script** | Tamil in Tamil script, Bengali in Bengali script | Works the same way. Not tested with your own files, so listen to a few lines first. |
| **Hindi, typed in English letters** ("Hinglish" typing) | `"guard_halt": "Ruko! Suraj dhalne ke baad..."` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the line in Hindi script instead (tip below). |
| **A line with audio tags** | `"<giggle> दस सिक्के? ..."` | Keep the tags **in English**, in the same order as the English line. Otherwise the line is marked "needs review" and not voiced. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `ruko` in English letters and it turns into `रुको` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [localise_and_voice.py](localise_and_voice.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani voice service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [strings.json](strings.json) | **The English lines:** six lines for a guard, a merchant, an oracle and a kid in a fantasy game. | Only to voice your own game ([how](#write-your-own-lines)) |
| [characters.json](characters.json) | **The characters:** each one's gender, and an optional voice per language. | Only to change the cast ([how](#describe-your-characters)) |
| [sample_translations.json](sample_translations.json) | **Ready-made Hindi translations** of the six lines, so you can run it without Evon. | Only to add your own translations ([how](#bring-your-own-translations)) |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the finished Hindi lines sound like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your audio, translations and report are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **The same key also works for Evon**, so you don't need a second key.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`05-game-localisation`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This reads [requirements.txt](requirements.txt) and downloads what's listed, including the add-on that talks to Evon. It takes under a minute.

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

**3c. Paste your key** right after the `=` sign on the `GNANI_API_KEY` line, so the line looks like this (with your real key):

```text
GNANI_API_KEY=vach_abc123yourkeyhere
```

No quotes and no spaces. **Leave the other lines as they are:** they already point at Evon, and Evon uses the same key. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's voice service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Where to type this:** in the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The free test can't pretend to be Evon, so it uses the ready-made Hindi translations instead (that's what `--translations sample_translations.json` means):

**Windows:**

```powershell
python dry_run.py localise_and_voice.py --translations sample_translations.json --languages hi-IN --out out/test_game_audio
```

**Mac:**

```bash
python3 dry_run.py localise_and_voice.py --translations sample_translations.json --languages hi-IN --out out/test_game_audio
```

**You should see** one line per line of dialogue, with the voice it got, then a summary:

```text
  hi-IN guard_halt         Shubham  ok
  hi-IN guard_bribe        Shubham  ok
  hi-IN merchant_hello     Yashraj  ok
  ...
  hi-IN kid_found_map      Lakshmi  ok
Voiced 6 lines, 0 need review. Billable TTS characters: 339
[dry run] 6 request(s), 339 billable characters
```

The files in `out/test_game_audio` are not real audio, because nothing was really sent. **They won't play.** That's expected.

### Step 5: Run it for real with the sample translations

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This voices the six Hindi lines from [sample_translations.json](sample_translations.json). **It does not use Evon.**

**Windows:**

```powershell
python localise_and_voice.py --translations sample_translations.json --languages hi-IN
```

**Mac:**

```bash
python3 localise_and_voice.py --translations sample_translations.json --languages hi-IN
```

This takes under a minute and costs about ₹1. **You should see** one line per line of dialogue as it's voiced:

```text
  hi-IN guard_halt         Shubham  ok
  hi-IN merchant_secret    Yashraj  ok
  hi-IN oracle_warning     Kalpana  ok
  hi-IN kid_found_map      Lakshmi  ok
  ...
Voiced 6 lines, 0 need review. Billable TTS characters: 339
```

Each line shows the language, the line's name, the voice used, and `ok` if it was voiced.

### Step 6: Run it for real with Evon translating

**Where to type this:** the same terminal, line starts with `(.venv)`.

This is the full pipeline. **Evon translates every line** into Hindi, Tamil, Kannada and Bengali, and Timbre 3 voices them all:

**Windows:**

```powershell
python localise_and_voice.py
```

**Mac:**

```bash
python3 localise_and_voice.py
```

It takes a few minutes, because each line is translated and voiced in four languages. **You should see** the same kind of line as in Step 5, one per line per language, starting with the language code (`hi-IN`, `ta-IN`, `kn-IN`, `bn-IN`), then the summary:

```text
  hi-IN guard_halt         Shubham  ok
  ...
  bn-IN kid_found_map      Kalpana  ok
Voiced 24 lines, 0 need review. Billable TTS characters: ...
```

The number of characters depends on Evon's translations. **Any line that ends in something other than `ok` needs a look** (see [Step 8](#step-8-read-the-report)).

Evon's translations are saved, so running it again only translates new lines. That saves time and money. To pick your own languages, see [Choose the languages](#choose-the-languages).

> The free test in Step 4 can't try this step, because it doesn't pretend to be Evon.

### Step 7: Listen to your result

Open the `out` folder inside this folder, then `game_audio`. There is **one folder per language**, like `hi-IN`, with **one file per line**, named after the line, like `guard_halt.ogg`.

These are **OGG** files, a small audio format often used in games. To play one, drag it into a Chrome, Edge or Firefox window, or open it with the free [VLC player](https://www.videolan.org/vlc/). The Hindi ones should sound like [sample.mp3](sample.mp3).

### Step 8: Read the report

In the same `game_audio` folder you'll also find:

| File | What it is | What to do with it |
|---|---|---|
| **report.csv** | One row for every line in every language. | Double-click to open in Excel, or upload it to Google Sheets. Check the `status` column (table below). |
| **translations.json** | Every translation, by language and line name. | Open it in Notepad or TextEdit to fix any line, then voice your fixed version ([how](#fix-a-translation-and-voice-it-again)). |

The `status` column in `report.csv` says what happened:

| Status | What it means | What to do |
|---|---|---|
| `ok` | The line was translated and voiced. | Nothing. |
| `ok, fallback voice (no voice of this gender for this language)` | It was voiced, but in a voice of the other gender. | Listen to it, and set a voice by hand in [characters.json](characters.json) if needed. |
| `tags changed in translation, needs review` | The translation lost, added or moved an audio tag, even after a second try. It was **not** voiced. | Fix the translation in `translations.json`, then voice it again ([how](#fix-a-translation-and-voice-it-again)). |
| `missing translation` | There was no translation for this line in this language. It was not voiced. | Add the translation, or run without `--translations` so Evon fills it in. |

> If the Hindi text in `report.csv` looks like strange symbols in Excel, open the file in Notepad or Google Sheets instead. The file itself is fine.

## Make it your own

> **Save every file as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

### Write your own lines

Open [strings.json](strings.json) in any text editor (Notepad, TextEdit, VS Code) and replace the lines with your own.

#### The parts of strings.json

| Part | What it means | Rules |
|---|---|---|
| `source_language` | The language the lines are written in. | Leave it as `"en-IN"`. The program doesn't read it; it's a note for people. |
| `lines` | The list of lines, between `[` and `]`. | One `{...}` per line of dialogue, with a comma after every one except the last. |
| `key` | A short, unique name for the line. | No spaces, like `guard_halt`. It becomes the audio file's name (`guard_halt.ogg`), so your game can find it. Every key must be different. |
| `character` | Who says it. | Must match a name in [characters.json](characters.json) **exactly**, small letters included. |
| `text` | The line in English. | Put any [audio tags](#add-feelings-with-audio-tags) here, in angle brackets. Only the 13 listed tags work. |

#### Example: what the sample file means

The left side is exactly what's in [strings.json](strings.json) (shortened with `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{                                                        -> the file starts with {
  "source_language": "en-IN",                            -> a note: lines are in English
  "lines": [                                             -> the list of lines starts
    {"key": "guard_halt", "character": "guard",
     "text": "Halt! Nobody enters the fort after sunset."},  -> saved as guard_halt.ogg, said by the guard
    {"key": "guard_bribe", "character": "guard",
     "text": "<giggle> Ten coins? You think I'm that cheap?"}, -> the guard giggles first
    ...
    {"key": "kid_found_map", "character": "kid",
     "text": "<giggle> Look what I found! <pauses> It's a map!"} -> no comma: this is the last line
  ]                                                      -> the list ends
}                                                        -> the file ends
```

#### A blank template to start from

Copy this into a new file called, say, `my_strings.json`, then replace each part. Every character you use must also be in [characters.json](characters.json) (see [Describe your characters](#describe-your-characters)).

```json
{
  "source_language": "en-IN",
  "lines": [
    {"key": "captain_welcome", "character": "captain", "text": "Welcome aboard. We sail at dawn."},
    {"key": "captain_storm", "character": "captain", "text": "<shouting> Hold on! The storm is here!"},
    {"key": "parrot_joke", "character": "parrot", "text": "<giggle> Pieces of eight! <pauses> Pieces of eight!"}
  ]
}
```

To add a line, copy one `{...}` line, put a comma after the line before it, and change the values. Keep the quotes, commas and brackets exactly as they are.

#### Run your own lines

Your own lines need a translation. To let **Evon translate** them into the default four languages, run:

**Windows:**

```powershell
python localise_and_voice.py --strings my_strings.json --out out/my_game
```

**Mac:**

```bash
python3 localise_and_voice.py --strings my_strings.json --out out/my_game
```

Your audio, `translations.json` and `report.csv` are saved in `out/my_game`. If you made your own characters file, add `--characters my_characters.json` too.

The free test needs ready-made translations (it can't pretend to be Evon). If you have a translations file for your lines ([how](#bring-your-own-translations)), test it for free like this:

**Windows:**

```powershell
python dry_run.py localise_and_voice.py --strings my_strings.json --translations my_translations.json --languages hi-IN --out out/test_my_game
```

**Mac:**

```bash
python3 dry_run.py localise_and_voice.py --strings my_strings.json --translations my_translations.json --languages hi-IN --out out/test_my_game
```

### Describe your characters

Open [characters.json](characters.json):

```json
{
  "guard": {"gender": "male"},
  "merchant": {"gender": "male"},
  "oracle": {"gender": "female", "voices": {"hi-IN": "Kalpana"}},
  "kid": {"gender": "female"}
}
```

| Part | What it means | How to change it |
|---|---|---|
| The name on the left (`"guard"`) | The character. | Must match the `character` in your lines file **exactly**. |
| `gender` | `"male"` or `"female"`. | The program picks a voice of that gender, and gives every character a different voice where it can. |
| `voices` (optional) | The exact voice for a language, like the oracle above, who always speaks Hindi as Kalpana. | Add `"voices": {"ta-IN": "Riyaa"}` and so on. The voice must be one of the [13 voices](#the-13-voices), spelled exactly. A voice you choose this way is not given to anyone else. |

Here is what the sample file means. The right side (after `->`) is **not** part of the file:

```text
{                                                          -> the file starts with {
  "guard": {"gender": "male"},                             -> gets the first free male voice (Shubham)
  "merchant": {"gender": "male"},                          -> gets the next free male voice (Yashraj)
  "oracle": {"gender": "female", "voices": {"hi-IN": "Kalpana"}},
                                                           -> Hindi: always Kalpana; other languages: picked for her
  "kid": {"gender": "female"}                              -> no comma: this is the last character
}                                                          -> the file ends
```

For the template above, `characters.json` would list `captain` and `parrot`:

```json
{
  "captain": {"gender": "male"},
  "parrot": {"gender": "female"}
}
```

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own lines before you pick one.

### Choose the languages

Add `--languages` and the codes you want, separated by spaces. The codes are in the table in [Which languages does this work with?](#which-languages-does-this-work-with). For example, Hindi, Marathi and Gujarati:

**Windows:**

```powershell
python localise_and_voice.py --languages hi-IN mr-IN gu-IN
```

**Mac:**

```bash
python3 localise_and_voice.py --languages hi-IN mr-IN gu-IN
```

**For a language marked "not tested",** try it on two or three lines first: make a small lines file with just those lines and run it with `--strings`, as in [Run your own lines](#run-your-own-lines). It costs a few paise. If it sounds right, do the rest.

### Bring your own translations

If you already have translations, you don't need Evon. Make a file like [sample_translations.json](sample_translations.json).

#### The rules for a translations file

| Part | What it means | Rules |
|---|---|---|
| The language code (`"hi-IN"`) | Which language the translations below it are in. | One of the codes in [the language table](#which-languages-does-this-work-with). You can have several languages in one file. |
| Each line's `key` (`"guard_halt"`) | Which line this translation is for. | Must match a `key` in your lines file **exactly**. |
| The translation | What the character says in that language. | Write it in the language's own script. Keep the same audio tags, **in English**, in the same order as the English line. |

Any line you leave out is marked `missing translation` in the report.

#### Example: what the sample translations mean

The right side (after `->`) is **not** part of the file:

```text
{                                                        -> the file starts with {
  "hi-IN": {                                             -> Hindi translations start
    "guard_halt": "रुको! सूरज ढलने के बाद ...",               -> for the line called guard_halt
    "guard_bribe": "<giggle> दस सिक्के? ...",                -> same <giggle> tag as the English line
    ...
    "kid_found_map": "<giggle> देखो मुझे क्या मिला! <pauses> ..." -> two tags, same order as the English line
  }                                                      -> Hindi ends (put a comma here to add another language)
}                                                        -> the file ends
```

#### A blank template to start from

This one has two languages, so you can see where the comma goes between them. Replace the `...` with your translations:

```json
{
  "hi-IN": {
    "captain_welcome": "...",
    "captain_storm": "<shouting> ...",
    "parrot_joke": "<giggle> ... <pauses> ..."
  },
  "ta-IN": {
    "captain_welcome": "...",
    "captain_storm": "<shouting> ...",
    "parrot_joke": "<giggle> ... <pauses> ..."
  }
}
```

#### Run your own translations

Save your file as, say, `my_translations.json` in this folder, and list the languages it covers:

**Windows:**

```powershell
python localise_and_voice.py --translations my_translations.json --languages hi-IN --out out/my_game
```

**Mac:**

```bash
python3 localise_and_voice.py --translations my_translations.json --languages hi-IN --out out/my_game
```

If your lines are not the sample lines, add `--strings my_strings.json` too. To test it for free first, put `dry_run.py` before `localise_and_voice.py`, the same way as in [Step 4](#step-4-test-it-for-free):

**Windows:**

```powershell
python dry_run.py localise_and_voice.py --translations my_translations.json --languages hi-IN --out out/test_my_game
```

**Mac:**

```bash
python3 dry_run.py localise_and_voice.py --translations my_translations.json --languages hi-IN --out out/test_my_game
```

#### Fix a translation and voice it again

After a run, every translation is in `out/game_audio/translations.json`, in the same layout as above. **Open it, fix any line, save it**, and voice your fixed version:

**Windows:**

```powershell
python localise_and_voice.py --translations out/game_audio/translations.json --languages hi-IN ta-IN kn-IN bn-IN --out out/game_audio_fixed
```

**Mac:**

```bash
python3 localise_and_voice.py --translations out/game_audio/translations.json --languages hi-IN ta-IN kn-IN bn-IN --out out/game_audio_fixed
```

This voices every line in the file again, so it is billed again.

### Casting across languages

Some voices may suit some languages better than others. The `FEMALE` and `MALE` lists near the top of [localise_and_voice.py](localise_and_voice.py) hold all 13 voices; remove any that don't suit a language. When a language has no voice of the gender a character needs, the program uses the closest available voice and marks the line `fallback voice` in the report, so you can review it or set a voice by hand in [characters.json](characters.json).

### Add feelings with audio tags

Put a tag in angle brackets where the voice should change: `<whispers> Come closer.` The effect lasts until the next tag or the end of the line.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Audio tag tips for game dialogue

- **Tag the English source, never the translations.** One source of acting direction keeps every language consistent.
- **Short barks** (`<giggle>`, `<laugh>`, `<coughs>`) at the start of a line make NPCs (the characters players meet) feel alive at almost no cost.
- **Use `<whispers>` for secrets**, and `<slow>` with `<pauses>` for anything ominous. Preview each language once before a full render.

### Use a different AI model

Evon is the default, but any AI service that offers an "OpenAI-compatible" connection can do the translating. You don't need to change any code. Just change these lines in your `.env` file:

```text
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=sk-...
LLM_REASONING_EFFORT=
```

| Line | What to put there |
|---|---|
| `LLM_BASE_URL` | The provider's OpenAI-compatible address (table below). |
| `LLM_MODEL` | A model name that provider offers. |
| `LLM_API_KEY` | Your key for that provider. Leave it empty for Evon. Your Gnani key is only ever sent to Gnani. |
| `LLM_REASONING_EFFORT` | Leave it empty if the model rejects this setting. |

| Provider | `LLM_BASE_URL` | Notes |
|---|---|---|
| Gnani Evon (default) | `https://api.vachana.ai/v1` | Uses your `GNANI_API_KEY`. Leave `LLM_API_KEY` empty. |
| OpenAI | `https://api.openai.com/v1` | Leave `LLM_REASONING_EFFORT` empty for models like `gpt-4o-mini` |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai/` | Gemini's OpenAI-compatible address |
| Ollama (runs on your own computer) | `http://localhost:11434/v1` | No key needed. Download the model first, for example `ollama pull llama3.1` |
| Groq, Together, OpenRouter, vLLM and others | Their OpenAI-compatible address | Not tested with this cookbook. |

Only Evon was tested with this cookbook.

## If something goes wrong

The program checks your English lines for bad tags before it sends anything. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --translations to reuse saved translations.` | The Evon settings are missing from `.env`. | Copy the `LLM_BASE_URL` and `LLM_MODEL` lines from [.env.example](.env.example) into `.env`. Or use your own translations with `--translations` ([Step 5](#step-5-run-it-for-real-with-the-sample-translations)). |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, so your Gnani key won't be sent there. | Put that provider's key after `LLM_API_KEY=` in `.env`, or set `LLM_BASE_URL` back to Evon's address. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in your lines or translations is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: Missing field 'wizard' in an input file.` | A line's `character` isn't in [characters.json](characters.json), or a language code isn't one the program knows. | Add the character to [characters.json](characters.json), or use a code from [the language table](#which-languages-does-this-work-with). |
| `Error: Missing field 'gender' in an input file.` (or `'key'`, `'text'`, `'lines'`) | A part is missing or misspelled in [strings.json](strings.json) or [characters.json](characters.json). | Add the part named in the message. See [The parts of strings.json](#the-parts-of-stringsjson) and [Describe your characters](#describe-your-characters). |
| `Error: Expecting ',' delimiter: line 5 column 3 ...`, `Illegal trailing comma ...` or `Expecting property name enclosed in double quotes` | A JSON file has a missing or extra comma, quote or bracket. The line number tells you where to look. | Check that line and the one before it. Every `{...}` except the last needs a comma after it, and every name and text needs straight double quotes (`"`). |
| `Error: File not found: my_translations.json` | The file name after `--translations`, `--strings` or `--characters` is wrong, or the file isn't in this folder. | Check the spelling, and that the file is saved in this folder (not as `my_translations.json.txt`). |
| `'Kalpana ' is not a voice this cookbook uses` | A voice in [characters.json](characters.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `missing translation` in the report | That line has no translation for that language. | See [Bring your own translations](#bring-your-own-translations). |
| `tags changed in translation, needs review` in the report | The translation's tags don't match the English line, even after one retry. | Fix the line in `translations.json` and voice it again ([how](#fix-a-translation-and-voice-it-again)). |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice sounds wrong or reads Hindi words like English | A translation is typed in English letters. | Write each language in its own script. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  A[strings.json<br/>English + tags] --> B[Evon translates<br/>tags kept in place]
  B --> C{tags match<br/>the source?}
  C -- yes --> D[Timbre 3<br/>character voice]
  C -- no, after one retry --> E[report: needs review]
  D --> F[audio/lang/key.ogg]
```

Reading it left to right:

1. **strings.json** holds the English lines, with the audio tags written once.
2. **Evon translates, tags kept in place.** Evon translates each line into the language, keeping the tags in English at the matching moment. If you use `--translations`, this box is skipped and your file is used instead.
3. **Tags match the source?** The program compares the tags in the translation with the tags in the English line. If they differ, it asks Evon once more.
4. **Report: needs review.** If the tags still don't match, the line is not voiced. It goes into the report so a person can fix it.
5. **Timbre 3, character voice.** Lines that pass are spoken by Timbre 3 in that character's voice for that language.
6. **audio/lang/key.ogg.** Each line is saved as its own file, in a folder per language, named by its key. (In this cookbook the folder is `out/game_audio/<language>/<key>.ogg`.)

## For developers: how the code works

Everything is in one file, [localise_and_voice.py](localise_and_voice.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. (REST means one request in, one finished audio file back.) It retries empty audio. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns placeholder bytes instead of OGG audio, runs `localise_and_voice.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. It doesn't fake Evon, so pass `--translations` during a dry run. |
| `AUDIO` | The output format: 48 kHz OGG Opus, which keeps game builds small. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `LANGUAGE_NAMES` | The language codes the program knows, and the name used in the prompt. |
| `FEMALE`, `MALE`, `VOICE_POOL` | The voices by gender, per language. Remove a voice from a list if it doesn't suit a language. |
| `PROMPT`, `translate()` | The instruction to Evon, and the call that translates one line. It names the line's tags so Evon keeps them. |
| `thinking_off()` | Asks Evon to answer without thinking first. Controlled by `LLM_REASONING_EFFORT`. |
| `llm_api_key()` | Picks the key for the AI model. Your Gnani key is only ever sent to a Gnani address. |
| `assign_voices()` | Gives each character a different voice for a language, honouring any voice set by hand. |
| `main()` | Loads the files, translates (or uses `--translations`), checks tags, voices each line and writes `translations.json` and `report.csv`. |

### Step 1: Write the source lines with tags

Writers tag the English once. Every language inherits the same acting direction.

```json strings.json
{
  "source_language": "en-IN",
  "lines": [
    {"key": "guard_halt", "character": "guard", "text": "Halt! Nobody enters the fort after sunset."},
    {"key": "merchant_secret", "character": "merchant", "text": "<whispers> Come closer. I know a tunnel under the east wall."},
    {"key": "oracle_warning", "character": "oracle", "text": "<slow> The river remembers every name. <pauses> Even yours."}
  ]
}
```

### Step 2: Describe your characters

Give each character a gender and, optionally, a voice per language. The script fills in the rest from the Timbre 3 voices and gives every character a different voice (a voice you set by hand counts as taken, so nobody else is given it).

```json characters.json
{
  "guard": {"gender": "male"},
  "merchant": {"gender": "male"},
  "oracle": {"gender": "female", "voices": {"hi-IN": "Kalpana"}},
  "kid": {"gender": "female"}
}
```

### Step 3: Translate and keep the tags

The prompt tells Evon to copy tags exactly, in English, at the matching moment in the sentence, and names each line's tags in order. Without that list Evon tends to drop a tag at the start of a line, such as `<slow>`, or translate a tag into the target language. The script then compares the tag sequence in the translation against the source. If they differ, it retries once, and if they still differ the line goes into the report for review instead of being voiced wrong.

```python
text = translate(llm, source, language)
if TAG_RE.findall(text) != TAG_RE.findall(source):  # tags lost or moved: retry once
    text = translate(llm, source, language)
```

Translations are cached in `translations.json`, so a re-run only translates new lines and lines whose English changed (`translated_from.json` remembers the English). A translation you corrected by hand is never replaced: if its English changes later, the report asks you to check it. To skip the LLM entirely, pass your own file with `--translations`.

### Step 4: Voice each line

Every request names the Timbre 3 model, set once as `MODEL` at the top of the script. Output is OGG Opus, which keeps game builds small.

```python
tts.synthesize(text, voice=voice, model=MODEL, language=language,
               audio_config=AUDIO, output_file=path)
```

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--strings` | `strings.json` | The English lines |
| `--characters` | `characters.json` | The characters and any voices set by hand |
| `--languages` | `hi-IN ta-IN kn-IN bn-IN` | The languages to translate into and voice, separated by spaces |
| `--translations` | none | A file of saved translations. When given, Evon is not used. |
| `--out` | `out/game_audio` | The folder to save the audio, `translations.json` and `report.csv` in |

Defaults are found next to the script, so it runs from any folder.

## Cost

There are two costs: Evon for translating, and Timbre 3 for speaking.

| Service | What it does here | Price |
|---|---|---|
| Timbre 3 (`timbre-v3.0`) | Speaks each line | ₹18 per 10,000 characters (₹1.80 per 1,000), for each language |
| Evon (`evon-v3.5`) | Translates each line | Per 1 million tokens: ₹14 sent to it, ₹55 written back, ₹4 for repeated (cached) input |

- **Speaking:** tags count as characters, angle brackets included. The six Hindi sample lines are 339 characters, so voicing them costs about ₹1.
- **Translating:** a **token** is roughly a short word or part of a word. Six short lines are a tiny fraction of a million tokens. If you use `--translations`, there is no Evon cost at all.

Saved translations mean re-runs only pay **Evon** for new or changed lines. The speech is made again on every run, so all lines are charged for speaking each time. [Step 4](#step-4-test-it-for-free) tells you the exact speaking cost before you spend anything.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0` and `evon-v3.5`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Build your own audio microdramas**, to use the same cast for cutscenes
- **SRT to timed voiceover**, for trailers and tutorial videos

<details>
<summary><strong>Full script</strong> (the whole of localise_and_voice.py, for reading on the web)</summary>

```python localise_and_voice.py
"""Translate a game's dialogue strings into Indian languages, keep the audio tags, and voice every line.

Usage:
    python3 localise_and_voice.py --strings strings.json --characters characters.json \
        --languages hi-IN ta-IN kn-IN bn-IN --out out/game_audio

Add --translations translations.json to reuse saved translations and skip the LLM.
"""

from __future__ import annotations

import argparse
import csv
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

AUDIO = AudioConfig(sample_rate=48000, encoding="oggopus", container="ogg")  # compact files for game builds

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

# Timbre 3 voices by gender (voice names are listed in the main README).
# Remove a voice from a list if it doesn't suit a language. Leave a list empty when a language has no
# voice of that gender; the script then falls back to the other gender and reports it.
FEMALE = ["Lakshmi", "Kalpana", "Shivani", "Chetana", "Vasudha", "Riyaa", "Tarika"]
MALE = ["Shubham", "Yashraj", "Avinash", "Prakash", "Devansh", "Harshad"]
VOICE_POOL = {language: {"female": list(FEMALE), "male": list(MALE)} for language in LANGUAGE_NAMES}

PROMPT = (
    "You translate dialogue for a casual mobile game. Translate the line into {language} "
    "as a native speaker would say it out loud. Keep the character's tone. "
    "Copy every audio tag such as <giggle> or <whispers> exactly as written, in English, "
    "and place it at the matching moment in the sentence. Do not add or remove tags. "
    "Reply with the translated line only."
)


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


def translate(llm, text: str, language: str) -> str:
    system = PROMPT.format(language=LANGUAGE_NAMES[language])
    tags = [f"<{tag}>" for tag in TAG_RE.findall(text)]
    if tags:  # naming the line's tags stops the model dropping a leading tag or translating one
        system += f" This line has these tags, in this order: {', '.join(tags)}. Every one must appear in your reply."
    response = llm.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        temperature=0.2,
        **thinking_off(),  # Evon thinks by default; a one-line translation does not need it
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": text},
        ],
    )
    return response.choices[0].message.content.strip()


def assign_voices(characters: dict, language: str) -> dict[str, tuple[str, bool]]:
    """Give each character its own voice. Returns {character: (voice, is_fallback)}."""
    picks = {}
    for name, info in characters.items():
        override = info.get("voices", {}).get(language)
        if override:
            picks[name] = (override, False)
    taken = {voice for voice, _ in picks.values()}  # voices set by hand count as used
    reused = 0
    for name, info in characters.items():
        if name in picks:
            continue
        gender, fallback = info["gender"], False
        if not VOICE_POOL[language][gender]:  # a language with no voice of this gender
            gender, fallback = ("female" if gender == "male" else "male"), True
        pool = VOICE_POOL[language][gender]
        free = [v for v in pool if v not in taken]
        if free:
            voice = free[0]
        else:  # every voice is taken: repeat from the start of the pool
            voice = pool[reused % len(pool)]
            reused += 1
        taken.add(voice)
        picks[name] = (voice, fallback)
    return picks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--strings", type=Path, default=HERE / "strings.json")
    parser.add_argument("--characters", type=Path, default=HERE / "characters.json")
    parser.add_argument("--languages", nargs="+", default=["hi-IN", "ta-IN", "kn-IN", "bn-IN"])
    parser.add_argument("--translations", type=Path, help="reuse saved translations, skip the LLM")
    parser.add_argument("--out", type=Path, default=HERE / "out/game_audio")
    args = parser.parse_args()

    lines = json.loads(args.strings.read_text(encoding="utf-8"))["lines"]
    characters = json.loads(args.characters.read_text(encoding="utf-8"))
    for line in lines:
        check_tags(line["text"])
        if line["character"] not in characters:
            raise ValueError(f"{line['key']}: character {line['character']!r} is not in {args.characters.name}.")
    unknown = [language for language in args.languages if language not in VOICE_POOL]
    if unknown:
        raise ValueError(f"--languages {' '.join(unknown)}: choose from {', '.join(VOICE_POOL)}.")
    voices_for = {language: assign_voices(characters, language) for language in args.languages}
    for language, voices in voices_for.items():  # checked now, so a typo doesn't show up after other lines are billed
        for name, (voice, _) in voices.items():
            if voice not in VOICES:
                raise ValueError(f"'{voice}' ({name}, {language} in {args.characters.name}) is not a voice this cookbook uses. "
                                 f"Choose one of: {', '.join(VOICES)}.")

    cache_path = args.out / "translations.json"
    if args.translations:
        translations = json.loads(args.translations.read_text(encoding="utf-8"))
        llm = None
    else:
        translations = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
        TimbreClient()  # if GNANI_API_KEY is missing, say so first: every step needs it
        llm_key = llm_api_key()
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if llm_key else ["LLM_API_KEY"])
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --translations to reuse saved translations.")
        from openai import OpenAI  # any OpenAI-compatible endpoint serving Evon

        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    # The English each saved translation was made from, so a line whose English changed is translated again.
    source_path = args.out / "translated_from.json"
    made_from = json.loads(source_path.read_text(encoding="utf-8")) if llm and source_path.exists() else {}
    tts = TimbreClient()
    report, billable = [], 0
    for language in args.languages:
        voices = voices_for[language]
        for line in lines:
            key, source = line["key"], line["text"]
            text = translations.get(language, {}).get(key)
            status = "ok"
            made, note = made_from.get(language, {}).get(key), ""
            if llm is not None and text and made and made["english"] != source:  # the English was edited since
                if text == made["evon"]:
                    text = None
                else:
                    note = "ok, but the English changed after you corrected this: check it"
                    print(f"  {language} {key}: kept your corrected translation, though the English changed. Check it.")
            if text is None and llm is not None:
                text = translate(llm, source, language)
                if TAG_RE.findall(text) != TAG_RE.findall(source):  # tags lost or moved: retry once
                    text = translate(llm, source, language)
                translations.setdefault(language, {})[key] = text
                made = {"evon": text}
            if llm is not None and made:
                made_from.setdefault(language, {})[key] = {"english": source, "evon": made["evon"]}
            if text is None:
                status = "missing translation"
            elif TAG_RE.findall(text) != TAG_RE.findall(source):
                status = "tags changed in translation, needs review"
            else:
                check_tags(text)

            voice, fallback = voices[line["character"]]
            file = ""
            if status == "ok":
                path = args.out / language / f"{key}.ogg"
                tts.synthesize(text, voice=voice, model=MODEL, language=language,
                               audio_config=AUDIO, output_file=path)
                billable += len(text)
                file = str(path.relative_to(args.out))
                if fallback:
                    status = "ok, fallback voice (no voice of this gender for this language)"
                status = note or status
            report.append({"language": language, "key": key, "character": line["character"],
                           "voice": voice, "status": status, "file": file, "text": text or ""})
            print(f"  {language} {key:<18} {voice:<8} {status}")

    args.out.mkdir(parents=True, exist_ok=True)
    if llm is not None or not cache_path.exists():  # with --translations, never replace translations saved earlier
        cache_path.write_text(json.dumps(translations, ensure_ascii=False, indent=2), encoding="utf-8")
    if llm is not None:
        source_path.write_text(json.dumps(made_from, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(args.out / "report.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(report[0]))
        writer.writeheader()
        writer.writerows(report)
    review = sum(not r["status"].startswith("ok") for r in report)
    print(f"Voiced {len(report) - review} lines, {review} need review. Billable TTS characters: {billable}")


if __name__ == "__main__":
    run(main)
```

</details>
