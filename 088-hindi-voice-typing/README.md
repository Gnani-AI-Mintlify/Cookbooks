# Hindi voice typing: speak and get typed Devanagari text

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Hindi voice typing in your web browser: speak Hindi, say "पूर्ण विराम" or "नई लाइन" where you want them, and get typed Devanagari text for a letter or message. Your speech goes over the internet to Prisma, Gnani's speech-to-text service.

> **Hear the sample first:** open [sample.mp3](sample.mp3). It is 60 seconds of a voice dictating a letter about a water problem, with the commands spoken aloud. You can read [the typed letter in Step 5](#step-5-open-the-typing-page).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, typed in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser. A microphone to type your own words, but **not for the sample**. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [What it can get wrong](#what-it-can-get-wrong)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Common questions](#common-questions)
14. [Next steps](#next-steps)

## What this does, in plain words

Sunita Joshi, a made-up secretary of a residents' group in Indore, writes letters to the municipal office. She speaks Hindi all day, but typing it in Devanagari takes her an hour a page. With this program she **opens a page in her browser, presses one button and speaks.** The words appear in a box, where she can also click and type.

**You say the punctuation too.** Say a command, then pause:

| Say | You get |
|---|---|
| **पूर्ण विराम** (or फुल स्टॉप) | `।` |
| **अल्पविराम** (or कॉमा) | `,` |
| **प्रश्न चिह्न** (or प्रश्नवाचक चिह्न) | `?` |
| **विस्मय चिह्न** (or विस्मयादिबोधक चिह्न) | `!` |
| **कोलन** | `:` |
| **नई लाइन** (or अगली लाइन) | a new line |
| **नया पैराग्राफ** (or नया पैरा) | an empty line, then a new paragraph |
| **पिछला हटाओ** ("remove the last one") | takes out the last thing you said |

**How does it tell a command from ordinary words?** By the pause. Words are a command only when they are **the last thing you say before a pause**:

| You say | You get | Why |
|---|---|---|
| "धन्यवाद, नई लाइन" *(pause)* | `धन्यवाद` and a new line | A pause came right after it. |
| "पानी की नई लाइन बिछाई गई थी" *(pause)* | those words | The sentence went on, so it is a water pipe, not a command. |
| "लिखा है, **सिर्फ़ शब्द** नई लाइन" *(pause)* | `लिखा है नई लाइन` | "सिर्फ़ शब्द" ("only the words") just before it means: type it. |

If it guesses wrong, the page shows a button that puts the words back.

**What you get:** text in a box, with a **Copy** button for Word, Gmail or WhatsApp, and a **Save** button for a text file.

## Which languages does this work with?

The sample is in Hindi because typing Devanagari is slow for many people who speak Hindi every day.

| Language | What to expect |
|---|---|
| **Hindi** (`hi-IN`) | **Recommended.** This is what the sample uses and what was tested. |
| **Hindi with some English words** | Expect some words in English letters. **Not tested** beyond single words like "लाइन" and "पैराग्राफ". |
| **Marathi, Tamil or another Indian language** | **Not tested.** You would change `language` and write the commands in that language ([how](#change-the-commands)). |

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [type_hindi_by_voice.py](type_hindi_by_voice.py) | **The program itself.** You run this. | No |
| [typing_page.html](typing_page.html) | The page with the microphone button and the text box. The program opens it for you, so don't double-click it. | No |
| [commands.json](commands.json) | **The spoken commands**, and how long a pause is. | Only to add your own ([how](#change-the-commands)) |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [check_rules.py](check_rules.py) | Checks the command rules after you change them. | No |
| [sample_letter.wav](sample_letter.wav) | A letter dictated by Vasudha, a Timbre 3 voice (Gnani's text-to-speech), not a real person. | No |
| [sample_letter.json](sample_letter.json) | The words of that recording, and the letter it should give. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | The sample recording as an MP3, to listen to. | No |
| `out/` | Appears after your first run. Typed-out recordings are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. The test run in [Step 4](#step-4-do-a-test-run) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`088-hindi-voice-typing`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**Windows:** PowerShell blocks this command by default, so first run **one** of these two. If you are not sure, use Option A. If you already ran Option B before, go straight to the command that switches it on.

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

This reads [requirements.txt](requirements.txt) and downloads what's listed. It takes under a minute.

**You should see** a line starting with `Successfully installed`. A `[notice]` about a new version of pip may follow it. You can ignore it.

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

### Step 4: Do a test run

This types out the sample recording with a pretend version of Gnani's service. **Nothing is sent to Gnani.**

**Windows:**

```powershell
python dry_run.py type_hindi_by_voice.py type-recording --out out/test
```

**Mac:**

```bash
python3 dry_run.py type_hindi_by_voice.py type-recording --out out/test
```

**You should see** each phrase, with the command it ends in, and then the finished letter:

```text
sample_letter.wav: 59.6 s, 14 phrases. Prisma hears, and then what is typed:
    0.9s  सेवा में, नई लाइन   [new line]
    3.8s  नगर निगम इंदौर। नया पैराग्राफ   [new paragraph]
...
[dry run] 14 request(s), 0 characters, 51.5 s of audio sent to Prisma
```

The last line says "sent to Prisma", but in a test run that is the pretend one on your computer. It doesn't listen. It hands back the written words of the sample, so this checks your set-up and the commands, not the hearing.

### Step 5: Open the typing page

From this step on, what you say (or the sample recording) is sent to Gnani to be typed, using your key. **Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**5a. Start it:**

**Windows:**

```powershell
python type_hindi_by_voice.py open
```

**Mac:**

```bash
python3 type_hindi_by_voice.py open
```

**You should see** `Typing page: http://127.0.0.1:8788`, and the page opens in your browser. That address is your own computer, not a website. Keep the terminal open while you type.

**5b. Try it without a microphone.** Click **Try the sample recording**. In about 20 seconds, this letter fills the box. It came from a real run:

```text
सेवा में
नगर निगम इंदौर

विषय: वार्ड 12 में पानी की समस्या

श्रीमान जी, हमारी गली में पिछले महीने पानी की नई लाइन बिछाई गई थी। पर नल में अब भी पानी नहीं आता। ठेकेदार के बिल में काम का नाम लिखा है नई लाइन। क्या आप किसी को जांच के लिए भेज सकते हैं?

धन्यवाद
सुनीता जोशी
```

"नई लाइन" is typed as words twice here, and works as a command twice. The voice also said "सविता जोशी", then "पिछला हटाओ", then the right name.

**5c. Type your own words.**

1. Click **Clear** and confirm, then click **बोलना शुरू करें (Start)**. If the browser asks to use the microphone, click **Allow**.
2. Say a sentence, say "पूर्ण विराम", and pause for a second. The words appear a moment later.
3. Click **रोकें (Stop)** when you have finished.

New words go where the cursor is, so you can click in the middle of the text and speak there.

### Step 6: Use the text

Read it through first: names and numbers can come out wrong ([why](#what-it-can-get-wrong)). Then:

| Button | What it does |
|---|---|
| **Copy** | Copies everything. Paste it into Word, Gmail or WhatsApp with **Ctrl + V** (Mac: **Cmd + V**). |
| **Save as a text file** | Saves `hindi_text.txt` in your Downloads folder. It opens in Notepad, TextEdit or Word. |
| **Clear** | Empties the box, after asking you. |

The page doesn't keep your text. **Copy or save it before you close the page.** To stop the program, press **Ctrl + C** in the terminal.

### Step 7 (optional): Type out a recording

This types out a recording without the page. With nothing added to the command, it uses the sample:

**Windows:**

```powershell
python type_hindi_by_voice.py type-recording
```

**Mac:**

```bash
python3 type_hindi_by_voice.py type-recording
```

**You should see** what Prisma heard, phrase by phrase, and then the letter:

```text
sample_letter.wav: 59.6 s, 14 phrases. Prisma hears, and then what is typed:
    0.9s  सेवा में नई लाइन।   [new line]
    3.8s  नगर निगम इंदौर, नया पैराग्राफ।   [new paragraph]
    8.3s  विषय: कोलन   [:]
   11.3s  वार्ड 12 में पानी की समस्या। नया पैराग्राफ।   [new paragraph]
   16.5s  श्रीमान जी, अल्प विराम।   [,]
   20.4s  हमारी गली में पिछले महीने पानी की नई लाइन बिछाई गई थी। पूर्ण विराम।   [।]
...
Saved typed.txt and heard.json to out. Audio sent to Prisma: 51.5 s
```

The letter is in `out/typed.txt`. If you edit that file and run the command again, your version is kept under a new name. For your own recording, add `--audio my_letter.wav`. It must be a 16-bit mono WAV. The free tool ffmpeg converts a phone recording (the same command on Windows and Mac):

```text
ffmpeg -i my_letter.m4a -ac 1 -ar 16000 my_letter.wav
```

### Step 8 (optional): Make the sample recording again

You only need this if you change the words in [sample_letter.json](sample_letter.json). Timbre 3 reads each line and leaves a pause after it (412 characters):

**Windows:**

```powershell
python type_hindi_by_voice.py make-sample --out out/sample_letter.wav
```

**Mac:**

```bash
python3 type_hindi_by_voice.py make-sample --out out/sample_letter.wav
```

This saves a new file in `out`. The page's **Try the sample recording** button still plays the old one. To type out the new one, add `--audio out/sample_letter.wav` to the [Step 7](#step-7-optional-type-out-a-recording) command.

Without `--out`, the program stops and tells you the shipped sample was not replaced. Add `--force` to replace it on purpose.

## Make it your own

### Change the commands

Open [commands.json](commands.json) in any text editor (Notepad, TextEdit, VS Code).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

| Setting | What it means | In the sample |
|---|---|---|
| `language` | The language you speak. | `"hi-IN"` |
| `numbers` | `"digits"` types `12`. `"words"` types `बारह`. | `"digits"` |
| `pause_ms` | How long a pause is, in thousandths of a second (300 to 3000). Raise it if your sentences are cut while you think. Lower it to see words sooner. | `700` |
| `keep_automatic_marks` | Prisma ends most phrases with its own `।` or `?`. `false` drops it, so only the marks you say are typed. `true` keeps it, for people who don't want to say punctuation. | `false` |
| `write_as_words` | What to say just before a command to type it as words. | `["सिर्फ़ शब्द", "केवल शब्द"]` |
| `commands` | One row per command: what to `write`, and the phrases to `say`. | below |

To add another way of saying a command, add it to that row's list. Here "खड़ी पाई" is new:

```json
{"write": "।", "say": ["पूर्ण विराम", "फुल स्टॉप", "full stop", "खड़ी पाई"]},
```

- `write` must be one of `।` `,` `?` `!` `:` `;`, or `new line`, `new paragraph` or `undo`. For any other mark, a developer first adds it to `MARKS` in [type_hindi_by_voice.py](type_hindi_by_voice.py).
- A phrase can have at most 6 words. Give each command at least one phrase in Hindi script, because only those are sent to Prisma as words to expect.
- **A missing comma is the most common mistake.** Put one between phrases and between rows, but not after the last one.
- Choose phrases you don't use at the end of ordinary sentences.

Then check the rules. This uses no key and sends nothing:

**Windows:**

```powershell
python check_rules.py
```

**Mac:**

```bash
python3 check_rules.py
```

**You should see** `35 of 35 rules checks passed.` Restart the program ([Step 5](#step-5-open-the-typing-page)) to use the new commands.

### Tips for speaking

- **Pause after a command, not before it.** "पानी नहीं आता, पूर्ण विराम" *(pause)* works in one breath.
- **You can chain commands:** "प्रश्न चिह्न, नया पैराग्राफ" *(pause)* types both.
- **Pausing in the middle of a sentence is fine.** The next words carry on after it, and no `।` is added.
- **Say names and numbers slowly,** and check them on the screen.
- **Use a quiet room.** A television or another person talking is typed too.

## What it can get wrong

| What happens | Example | What to do |
|---|---|---|
| **An ordinary sentence ends in a command's words** | "मोहल्ले को दी है नई लाइन" *(pause)* gives a new line instead of the words. | Click **Not a command?** on the page. Or say "सिर्फ़ शब्द" before the words. |
| **A command stays as words** | You carried on speaking without a pause. | Delete it, or say "पिछला हटाओ" and say it again. |
| **A digit is wrong** | In one test, 98765 43210 was typed as 88765 43210. | Always read phone numbers, amounts and dates back. |
| **A word is misheard** | In another test recording, "महोदय" was typed as "बहोदय" and "बहुते". | Correct it with the keyboard. |
| **Spelling differs** | Both जाँच and जांच appear. Both are used in Hindi. | Pick one if your office needs it. |

**Not tested with a real microphone or a real person.** The commands were tested on two Timbre 3 voices, with hiss, a hum and thumps (nothing was typed for those), and with a recording played into Chrome as a pretend microphone. Accents, room noise, phones, Firefox, Safari and Edge were not tested.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 401: ...` or `403` | Prisma did not accept the key. | Check the key in `.env`, or copy a fresh one from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): Prisma returned 429. Waiting 2s.` | Prisma takes 60 requests a minute from one key, and this one is busy. | Nothing. The program sends the phrase again by itself. |
| `Prisma returned 503 on all 4 tries. Try again in a minute.` (or `Could not reach Prisma`) | Prisma was busy, or the internet dropped. | Wait a minute, then say that part again. |
| `[छूट गया]` ("missed") in your text | That phrase could not be sent. The reason is above the text box. | Delete the mark and say the phrase again there. |
| `The browser was not allowed to use the microphone.` | You clicked **Block**, or the browser remembers it. | Click the icon beside the address, allow the microphone, and press **Start** again. |
| `No microphone was found.` | The computer has no microphone switched on. | Plug one in, or use the sample recording. |
| `I can't hear anything.` | The browser is listening to the wrong microphone, or it is muted. | Pick the right one in your computer's sound settings, and speak closer to it. |
| `The program in the terminal has stopped.` | The terminal was closed, or **Ctrl + C** was pressed. | Copy your text first. Then run [Step 5](#step-5-open-the-typing-page) and reload the page. |
| The page opens but nothing works, and the address starts with `file:` | You opened `typing_page.html` by double-clicking it. | Close it and run [Step 5](#step-5-open-the-typing-page). |
| `Error: Port 8788 is already in use. ...` | The program is already running in another window. | Close that window, or add `--port 8789`. |
| `Error: --port must be between 1024 and 65535.` | The number after `--port` can't be used. | Use a number like `8789`. |
| `Expecting ',' delimiter` or another `Expecting ...` message | [commands.json](commands.json) has a missing or extra comma, quote or bracket. The line is in the message. | Fix that line, or the one above it. |
| `Error: "write": '.' is not something a command can type. ...` | `write` has a value the program doesn't know. | Use one from [the list](#change-the-commands). |
| `Error: "say" for '।' must be a list of phrases, like ["पूर्ण विराम"].` | `say` is empty, or has no square brackets. | Write it like `["पूर्ण विराम"]`. |
| `Error: A phrase under "say" for '।' is empty.` | There is an empty `""` in the list. | Delete it. |
| `Error: The phrase '...' is too long. A command can have at most 6 words.` | A phrase under `say` has 7 words or more. | Use a shorter one. |
| `Error: The phrase 'नई लाइन' is used for two commands. ...` | The same words are in two rows. | Keep them in one row. |
| `Error: "pause_ms" must be between 300 and 3000.` | The pause is too short, too long or in quotes. | Write it like `"pause_ms": 700`. |
| `Error: "numbers" must be "digits" (12) or "words" (बारह).` | `numbers` has another value. | Use one of the two. |
| `Error: "keep_automatic_marks" must be true or false, without quotes.` | It is written as text. | Write `"keep_automatic_marks": true`. |
| `Error: Missing field 'say' in an input file. ...` (or another name) | A setting is missing or misspelled. | Compare your file with the table in [Change the commands](#change-the-commands). |
| `Error: my_letter.wav must be a 16-bit mono WAV. ...` | The recording is stereo or in another format. | Run the ffmpeg command in the message. |
| `Error: could not read a WAV file (...). Use a 16-bit PCM .wav file.` | It isn't a real WAV, for example an M4A renamed to `.wav`. | Convert it with ffmpeg ([Step 7](#step-7-optional-type-out-a-recording)). |
| `Error: The sound is at 11025 Hz. It must be one of ...` | The recording has an unusual sound rate. | Convert it with ffmpeg ([Step 7](#step-7-optional-type-out-a-recording)). |
| `Error: No speech was found in my_letter.wav. ...` | The recording is silent or very quiet. | Play it to check, and record it again closer to the microphone. |
| `Error: File not found: ...` | The file name or folder is wrong. | Check the spelling, and that the file is in this folder. |
| `Error: sample_letter.wav is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was sent. | Add `--out out/sample_letter.wav`. |
| `Error: 'Vasudhaa' is not a voice this cookbook uses. Choose one of: ...` | A voice in the sample file is misspelled. | Use a name from the list in the message. |
| `Error: Unknown audio tag(s) ['pause'] in ...` | A word in `<...>` in the sample file isn't a Timbre 3 tag. | Remove it, or use a tag such as `<pauses>`. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[Microphone,<br/>in the browser] --> B[Program on<br/>your computer:<br/>cut at pauses]
  S[Sample or your<br/>WAV recording] --> B
  B --> C[Prisma:<br/>words of one phrase]
  C --> D{Does it end in<br/>a command?}
  D -- yes --> E[mark, new line<br/>or undo]
  D -- no --> F[plain words]
  E --> G[Text box:<br/>edit, copy, save]
  F --> G
```

Reading it left to right:

1. **Microphone or recording.** The page sends the sound to the program on your own computer.
2. **Cut at pauses.** The program waits for 0.7 seconds of quiet, then sends that phrase to Prisma. Silence is never sent.
3. **Prisma** writes down the words. It gets the list of commands too, so it writes them as words.
4. **Command or not.** Fixed rules look only at the end of the phrase.
5. **Text box.** The result goes in where the cursor is.

## For developers: how the code works

Everything on the Python side is in one file, [type_hindi_by_voice.py](type_hindi_by_voice.py). It uses only `requests` and `python-dotenv`; the web server is Python's own `http.server`. The commands and the pause length are in `commands.json`, and the sample's voice is in `sample_letter.json`. `MARKS`, `MAX_PHRASE_S` and `SAMPLE_AUDIO` are in the script.

| Part of the file | What it does |
|---|---|
| `timbre-client`, `timbre-tags`, `gnani-key` and `keep-edits` blocks | Shared by every cookbook. If you change one, change it there too. |
| `load_rules()` | Reads and checks `commands.json`, and builds the Prisma request with the command phrases as `keyterms`. |
| `simple()`, `split_commands()` | Make spellings comparable, and split a phrase into words and the commands at its end. |
| `add_words()`, `add_command()`, `type_phrase()` | Put one phrase into the text: spaces, marks, new lines and undo. The page and `type-recording` both use this. |
| `PhraseCutter` | Cuts 16-bit sound into phrases as it arrives. |
| `transcribe()` | One Prisma REST request per phrase, spaced 1.05 s apart and retried on 429, 5xx and dropped connections. |
| `Dictation`, `make_handler()`, `open_page()` | One press of Start, the local web server, and the `open` command. |
| [typing_page.html](typing_page.html) (separate file) | The microphone (an `AudioWorklet`), the text box and the buttons. No libraries. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that ignores the sound. It returns the lines of `sample_letter.json` in order, then one fixed sentence. Use it with `--out out/test`, or its text replaces your real `out/typed.txt`. |
| [check_rules.py](check_rules.py) (separate file) | 35 checks of the rules, the undo and the phrase cutter, with no network. Add your own to `PHRASES`. |

### Tell Prisma which commands to expect

Without `keyterms`, Prisma treats a spoken "पूर्ण विराम" as punctuation: it returns `।` or nothing, and may write "नई line". With them, the phrase comes back in words, in Devanagari:

```python
rules["request"] = {"model": STT_MODEL, "language_code": rules["language"], "format": FORMATS[rules["numbers"]],
                    "keyterms": json.dumps([p for p in phrases if not p.isascii()], ensure_ascii=False)}
```

Prisma still adds marks of its own, as in `थी। पूर्ण विराम।`, so a command's mark replaces a mark that is already there.

### Command or ordinary words

`split_commands()` reads backwards from the end of the phrase, longest match first, and stops at the first word that isn't a command. The words are compared with their spaces removed, so "पूर्णविराम" and "पूर्ण विराम" are the same. `simple()` also ignores the nukta (सिर्फ़ or सिर्फ), treats ँ and ं as one, and drops punctuation. There is no AI model here: the same words always give the same result.

A phrase cut because it reached 25 seconds, not because of a pause, has `paused=False`, and nothing in it is a command.

### Cut at the pauses

`PhraseCutter` measures the loudness of each 20 ms. Speech is anything above three times the quietest 5% of the last 10 seconds, within fixed limits. It keeps 0.3 s before the first word, ignores sounds under 0.16 s, and cuts at the quietest moment if nobody pauses for 25 s, because one REST request takes up to 30 s.

### Between the page and the program

| Request | What it does |
|---|---|
| `POST /start` | `{"rate": 48000}` for a microphone, or `{"sample": true}`. Returns an `id`. |
| `POST /audio?id=...&stop=0` | Raw 16-bit mono sound, about four times a second. Returns finished phrases and how many are waiting. |
| `POST /type` | The text before the cursor and one phrase. Returns the new text, the commands used, and `undo`. |

The server listens on `127.0.0.1` only, and refuses a request whose `Host` or `Origin` isn't its own page. Otherwise any website you visit could use your key through it. The key stays in the Python program and is never sent to the page. To serve other people, put it behind HTTPS and a login: browsers allow the microphone only on HTTPS or on your own computer.

### Commands and options

| Command | Option | Default | Meaning |
|---|---|---|---|
| `open` | `--port` | `8788` | The number at the end of the page's address |
| `open` | `--browser` / `--no-browser` | on | Open the page by itself |
| `open`, `type-recording` | `--commands` | `commands.json` | The commands and settings |
| `type-recording` | `--audio` | `sample_letter.wav` | A 16-bit mono WAV of any length |
| `type-recording` | `--out` | `out` | Where `typed.txt` and `heard.json` (what was heard, and the commands) go |
| `make-sample` | `--script` | `sample_letter.json` | The lines to read aloud, and the voice |
| `make-sample` | `--out` | `sample_letter.wav` | Where to save the recording |
| `make-sample` | `--force` | off | Replace the sample that comes with this cookbook |

`python dry_run.py type_hindi_by_voice.py open` opens the page on the pretend service, which is handy while you edit the page.

## Privacy

What you say is sent to Gnani to be turned into text, one phrase at a time. The microphone is on only between Start and Stop, and silence isn't sent. The page keeps nothing. `type-recording` saves the text in `out/`, so delete it if the letter is private. Tell other people in the room before you start.

> **Last tested:** 30 Dec 2026 with `prisma-v3.0` and `timbre-v3.0`, Python 3.14 and Chrome on Windows. **Not tested:** a real microphone, a real speaker, or a Mac. The Hindi was not checked by a native speaker.

## Common questions

- **Do I need to know how to code?** No. You copy and paste the commands in Steps 1 to 5.
- **Does it work without the internet?** No. Prisma, which turns your speech into text, runs on Gnani's servers.
- **Can I speak straight into Word or WhatsApp?** No. You speak into the page, then press **Copy** and paste.
- **Do I have to say the punctuation?** No. Set `keep_automatic_marks` to `true` and Prisma's own marks stay ([how](#change-the-commands)).
- **How long can I speak?** As long as you like. Each phrase between pauses is sent on its own.

## Next steps

Other Gnani cookbooks that build on this one:

- **Hands-free data entry for field agents**, when the answers belong in fixed boxes of a form, not in a letter
- **Few-minute recordings transcribed in seconds**, for a longer recording with no spoken commands
- **Live lecture captions**, for words that appear on a big screen while someone speaks

<details>
<summary><strong>Full script</strong> (the whole of type_hindi_by_voice.py, for reading on the web)</summary>

```python type_hindi_by_voice.py
"""Hindi voice typing: speak Hindi and get typed Devanagari text, with spoken commands for punctuation and new lines.

Open the typing page in your browser (http://127.0.0.1:8788):
    python3 type_hindi_by_voice.py open

Type out a recording instead of the microphone:
    python3 type_hindi_by_voice.py type-recording --audio sample_letter.wav --out out

Make the sample recording again (Timbre 3 reads sample_letter.json aloud):
    python3 type_hindi_by_voice.py make-sample --out out/sample_letter.wav
"""

from __future__ import annotations

import argparse
import io
import json
import os
import queue
import random
import re
import threading
import time
import unicodedata
import wave
import webbrowser
from array import array
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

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

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished run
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


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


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


# ---------------------------------------------------------------------------
# The typing rules: which words are commands, and how text is put together
# ---------------------------------------------------------------------------

MARKS = "।,?!:;"  # what a command may type, besides the three below. Add a mark here to use it in commands.json
LONGEST = 6  # words in the longest command
SPECIAL = {"new line": "\n", "new paragraph": "\n\n", "undo": ""}
END_MARKS = "।॥.,?!:;"  # marks Prisma may add by itself at the end of a phrase
QUOTES = "\"'“”‘’"


FORMATS = {"digits": "transcribe", "words": "verbatim"}  # "numbers" in commands.json -> Prisma's format


def simple(word: str) -> str:
    """One spelling for comparing: no punctuation, no nukta dot (ड़, फ़), one nasal mark, no joiners, small letters."""
    word = unicodedata.normalize("NFD", word).replace("\u093c", "").replace("ँ", "ं")
    return "".join(c for c in word if unicodedata.category(c)[0] in "LMN").casefold()


def load_rules(path: Path) -> dict:
    """Read commands.json and check every row, so a typing mistake there is found before you speak."""
    rules = json.loads(path.read_text(encoding="utf-8"))
    if not 300 <= rules["pause_ms"] <= 3000:
        raise ValueError('"pause_ms" must be between 300 and 3000.')
    if not isinstance(rules["keep_automatic_marks"], bool):
        raise ValueError('"keep_automatic_marks" must be true or false, without quotes.')
    if rules["numbers"] not in FORMATS:
        raise ValueError('"numbers" must be "digits" (12) or "words" (बारह).')
    lookup: dict[str, str] = {}
    for row in rules["commands"]:
        if row["write"] not in SPECIAL and (len(row["write"]) != 1 or row["write"] not in MARKS):
            raise ValueError(f'"write": {row["write"]!r} is not something a command can type. '
                             f'Use one of {" ".join(MARKS)} or {", ".join(SPECIAL)}.')
        if not isinstance(row["say"], list) or not row["say"]:
            raise ValueError(f'"say" for {row["write"]!r} must be a list of phrases, like ["पूर्ण विराम"].')
        for phrase in row["say"]:
            key = "".join(map(simple, phrase.split()))
            if not key:
                raise ValueError(f'A phrase under "say" for {row["write"]!r} is empty.')
            if len(phrase.split()) > LONGEST:
                raise ValueError(f"The phrase {phrase!r} is too long. A command can have at most {LONGEST} words.")
            if lookup.get(key, row["write"]) != row["write"]:
                raise ValueError(f"The phrase {phrase!r} is used for two commands. Keep it in one of them.")
            lookup[key] = row["write"]
    rules["lookup"] = lookup
    rules["as_words"] = {"".join(map(simple, p.split())) for p in rules["write_as_words"]} - {""}
    # Prisma is told to expect the command phrases. Without this it turns a spoken "पूर्ण विराम" into a mark or
    # leaves it out, and the rules below never see it.
    phrases = [p for row in rules["commands"] for p in row["say"]] + rules["write_as_words"]
    rules["request"] = {"model": STT_MODEL, "language_code": rules["language"], "format": FORMATS[rules["numbers"]],
                        "keyterms": json.dumps([p for p in phrases if not p.isascii()], ensure_ascii=False)}
    return rules


def split_commands(heard: str, rules: dict) -> tuple[list[str], list[str]]:
    """Split one phrase into its words and the commands at its very end, in spoken order.

    Only words right before the pause can be a command. "नई लाइन बिछाई गई" keeps its words, because the phrase
    goes on. "सिर्फ़ शब्द" just before a command turns it back into ordinary words.
    """
    words, found = heard.split(), []
    while words:
        for n in range(min(LONGEST, len(words)), 0, -1):  # longest first
            key = "".join(map(simple, words[-n:]))
            if key in rules["lookup"]:
                break
        else:
            break
        before = words[:-n]
        for k in range(1, min(3, len(before)) + 1):
            if "".join(map(simple, before[-k:])) in rules["as_words"]:
                lead = before[:-k]
                if lead:  # the comma Prisma writes for the little stop before "सिर्फ़ शब्द"
                    lead[-1] = lead[-1].rstrip(END_MARKS)
                return lead + [w.strip(END_MARKS + QUOTES) for w in words[-n:]], found[::-1]
        found.append(rules["lookup"][key])
        words = before
    return words, found[::-1]


def add_words(text: str, words: str) -> str:
    return text + ("" if not text or text[-1] in " \n([\"'“‘" else " ") + words


def add_command(text: str, write: str) -> str:
    text = text.rstrip(" ")
    if write == "new paragraph" and text.endswith("\n"):  # "नई लाइन" was said first: one more makes the empty line
        return text + "\n"
    if write in SPECIAL:
        return text + SPECIAL[write]
    if text and text[-1] in END_MARKS:  # "?" after a mark that is already there replaces it
        text = text[:-1]
    return text + write


def type_phrase(before: str, heard: str, rules: dict, as_words: bool = False, paused: bool = True) -> dict:
    """Add one phrase to the text before the cursor.

    Returns the new text, the commands used, and undo=True if the phrase before this one should be taken out.
    as_words=True types everything, commands included. paused=False means the phrase was cut because it was too
    long, not because the speaker paused, so nothing at its end is a command.
    """
    words, commands = (heard.split(), []) if as_words or not paused else split_commands(heard, rules)
    spoken = " ".join(words)
    if paused and not rules["keep_automatic_marks"]:
        spoken = spoken.rstrip(END_MARKS + " ")  # a pause is not always the end of a sentence
    if not any(simple(w) for w in words):
        spoken = ""
    text, undo = add_words(before, spoken) if spoken else before, False
    for write in commands:
        if write != "undo":
            text = add_command(text, write)
        elif text != before:
            text = before  # "... पिछला हटाओ" in the same breath: only this phrase goes
        else:
            undo = True
    return {"text": text, "commands": commands, "undo": undo}


# ---------------------------------------------------------------------------
# Cut the sound into phrases at the pauses
# ---------------------------------------------------------------------------

FRAME_MS = 20
LEAD_FRAMES = 15      # 0.3 s kept before the first word, so its first sound is not lost
MIN_LOUD_FRAMES = 8   # under 0.16 s of sound is a click or a cough, not a word
MAX_PHRASE_S = 25     # Prisma REST takes up to 30 s a request
RATES = (8000, 16000, 22050, 24000, 32000, 44100, 48000, 96000)


def pcm_to_wav(pcm: bytes, rate: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


class PhraseCutter:
    """Feed it sound as it arrives; it hands back a phrase each time the speaker pauses."""

    def __init__(self, rate: int, pause_ms: int):
        if rate not in RATES:
            raise ValueError(f"The sound is at {rate} Hz. It must be one of {', '.join(map(str, RATES))}.")
        self.rate = rate
        self.frame_bytes = 2 * (rate * FRAME_MS // 1000)
        self.pause_frames = max(1, pause_ms // FRAME_MS)
        self.rest = b""
        self.levels: deque[float] = deque(maxlen=10_000 // FRAME_MS)  # the last 10 s, to learn the room's own noise
        self.limit = 150.0
        self.lead: deque[bytes] = deque(maxlen=LEAD_FRAMES)
        self.at = 0          # frames heard so far
        self._clear()

    def _clear(self) -> None:
        self.frames: list[bytes] = []
        self.frame_levels: list[float] = []
        self.loud, self.quiet = 0, 0

    def _phrase(self, frames: list[bytes], paused: bool) -> list[dict]:
        start = (self.at - len(self.frames)) * FRAME_MS / 1000
        return [{"pcm": b"".join(frames), "at_s": round(max(start, 0), 2), "paused": paused}]

    def _frame(self, frame: bytes) -> list[dict]:
        samples = array("h", frame)
        level = (sum(s * s for s in samples) / len(samples)) ** 0.5
        self.levels.append(level)
        self.at += 1
        if self.at % 10 == 0:  # speech is anything well above the quietest 5% of the last 10 s
            floor = sorted(self.levels)[len(self.levels) // 20]
            self.limit = min(max(3 * floor, 150.0), 1500.0)
        is_loud = level > self.limit
        if not self.frames:
            if not is_loud:
                self.lead.append(frame)
                return []
            self.frames, self.frame_levels = [*self.lead], [0.0] * len(self.lead)
            self.lead.clear()
        self.frames.append(frame)
        self.frame_levels.append(level)
        self.loud += is_loud
        self.quiet = 0 if is_loud else self.quiet + 1
        if self.quiet >= self.pause_frames:
            return self.finish()
        if len(self.frames) * FRAME_MS >= MAX_PHRASE_S * 1000:
            # No pause for a long time: cut at the quietest moment of the last 5 s and carry the rest over.
            tail = 5000 // FRAME_MS
            cut = len(self.frames) - tail + min(range(tail), key=self.frame_levels[-tail:].__getitem__)
            done = self._phrase(self.frames[:cut], paused=False)
            self.frames, self.frame_levels = self.frames[cut:], self.frame_levels[cut:]
            self.loud = sum(x > self.limit for x in self.frame_levels)
            return done
        return []

    def feed(self, pcm: bytes) -> list[dict]:
        data, done = self.rest + pcm, []
        whole = len(data) - len(data) % self.frame_bytes
        for i in range(0, whole, self.frame_bytes):
            done += self._frame(data[i:i + self.frame_bytes])
        self.rest = data[whole:]
        return done

    def finish(self) -> list[dict]:
        """The speaker paused or pressed Stop: hand over what has been said."""
        done = self._phrase(self.frames, paused=True) if self.loud >= MIN_LOUD_FRAMES else []
        self._clear()
        return done


def read_recording(path: Path) -> tuple[int, bytes]:
    # A recorder that streams or was cut off leaves no real length in the header, so it is worked out from the data.
    with wave.open(io.BytesIO(fix_wav_header(path.read_bytes()))) as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError(f'{path.name} must be a 16-bit mono WAV. Convert it: ffmpeg -i "{path.name}" -ac 1 -ar 16000 '
                             f'-c:a pcm_s16le "{path.stem}_mono.wav"')
        return w.getframerate(), w.readframes(w.getnframes())


# ---------------------------------------------------------------------------
# Prisma: one REST request per phrase
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
LAST_REQUEST = [0.0]


def gnani_key() -> str:
    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    return key


def transcribe(phrase: dict, rate: int, request: dict, key: str) -> str:
    """The words of one phrase, as Prisma heard them."""
    import requests

    wav = pcm_to_wav(phrase["pcm"], rate)
    for attempt in range(1, TRIES + 1):
        if not os.getenv("TIMBRE_DRY_RUN"):  # Prisma takes 60 requests a minute
            time.sleep(max(0.0, LAST_REQUEST[0] + 1.05 - time.monotonic()))
        LAST_REQUEST[0] = time.monotonic()
        try:
            response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                     files={"audio_file": ("phrase.wav", wav, "audio/wav")}, data=request, timeout=30)
            problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
        except requests.RequestException as err:  # a dropped connection: send the phrase again
            response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return (response.json().get("transcript") or "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)
    raise AssertionError("unreachable")


# ---------------------------------------------------------------------------
# type-recording: a WAV file in, a text file out
# ---------------------------------------------------------------------------

def type_recording(audio: Path, rules: dict, out: Path) -> None:
    rate, pcm = read_recording(audio)
    cutter = PhraseCutter(rate, rules["pause_ms"])
    phrases = cutter.feed(pcm) + cutter.finish()
    if not phrases:
        raise ValueError(f"No speech was found in {audio.name}. Check that it plays, and that it is loud enough.")
    key = gnani_key()
    sent = sum(len(p["pcm"]) for p in phrases) / 2 / rate
    print(f"{audio.name}: {len(pcm) / 2 / rate:.1f} s, {len(phrases)} phrases. Prisma hears, and then what is typed:")
    text, history, log = "", [], []
    for phrase in phrases:
        heard = transcribe(phrase, rate, rules["request"], key)
        result = type_phrase(text, heard, rules, paused=phrase["paused"])
        if result["undo"]:
            text = history.pop() if history else text
        elif result["text"] != text:
            history.append(text)
            text = result["text"]
        used = f"   [{' + '.join(result['commands'])}]" if result["commands"] else ""
        print(f"  {phrase['at_s']:5.1f}s  {heard}{used}")
        log.append({"at_s": phrase["at_s"], "heard": heard, "commands": result["commands"]})
    out.mkdir(parents=True, exist_ok=True)
    save_text(out / "typed.txt", text + "\n")
    (out / "heard.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n{text}\n\nSaved typed.txt and heard.json to {out}. Audio sent to Prisma: {sent:.1f} s")


# ---------------------------------------------------------------------------
# open: the typing page. The browser sends the microphone's sound here; this program talks to Prisma.
# ---------------------------------------------------------------------------

PAGE = HERE / "typing_page.html"  # plain HTML, edit it freely
MAX_POST = 20 * 1024 * 1024


class Dictation:
    """One press of Start: sound goes in, phrases come out in the order they were spoken."""

    def __init__(self, rate: int, rules: dict, key: str):
        self.rate, self.request, self.key = rate, rules["request"], key
        self.cutter = PhraseCutter(rate, rules["pause_ms"])
        self.todo: queue.Queue = queue.Queue()
        self.lock, self.ready, self.waiting = threading.Lock(), [], 0
        threading.Thread(target=self._work, daemon=True).start()

    def add(self, pcm: bytes, stop: bool) -> dict:
        with self.lock:
            phrases = self.cutter.feed(pcm) + (self.cutter.finish() if stop else [])
            self.waiting += len(phrases)
            for phrase in phrases:
                self.todo.put(phrase)
            if stop:
                self.todo.put(None)
            ready, self.ready = self.ready, []
            return {"phrases": ready, "waiting": self.waiting, "speaking": bool(self.cutter.frames)}

    def _work(self) -> None:
        while (phrase := self.todo.get()) is not None:
            item = {"heard": "", "paused": phrase["paused"]}
            try:
                item["heard"] = transcribe(phrase, self.rate, self.request, self.key)
                print(f"  heard: {item['heard']}")
            except Exception as err:  # never lose a phrase silently: the page marks the gap and shows why
                item["error"] = str(err)
                print(f"  A phrase was lost: {err}")
            with self.lock:
                self.ready.append(item)
                self.waiting -= 1


def make_handler(rules: dict, key: str, port: int):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    sessions: dict[str, Dictation] = {}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:  # keep the terminal for what was heard
            pass

        def reply(self, body: bytes, kind: str, status: int = 200) -> None:
            self.send_response(status)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def reply_json(self, data: dict, status: int = 200) -> None:
            self.reply(json.dumps(data, ensure_ascii=False).encode(), "application/json", status)

        def do_GET(self) -> None:
            if self.headers.get("Host") not in hosts:
                return self.send_error(403)
            if self.path == "/":
                return self.reply(PAGE.read_bytes(), "text/html")
            if self.path == "/commands":
                return self.reply_json({"commands": rules["commands"], "write_as_words": rules["write_as_words"]})
            return self.send_error(404)

        def do_POST(self) -> None:
            # Any web page can try to send requests to this computer. Only our own page may use your account.
            origin = urlparse(self.headers.get("Origin", ""))
            if self.headers.get("Host") not in hosts or origin.scheme != "http" or origin.netloc not in hosts:
                return self.send_error(403)
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_POST:
                return self.send_error(413)
            body, url = self.rfile.read(length), urlparse(self.path)
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                if url.path == "/start":
                    return self.reply_json(self.start(json.loads(body)))
                if url.path == "/audio" and query.get("id") in sessions:
                    return self.reply_json(sessions[query["id"]].add(body, query.get("stop") == "1"))
                if url.path == "/type":
                    ask = json.loads(body)
                    return self.reply_json(type_phrase(ask["before"], ask["heard"], rules, ask.get("as_words", False),
                                                       ask.get("paused", True)))
            except (ValueError, KeyError, OSError) as err:
                return self.reply_json({"error": str(err)}, 400)
            return self.send_error(404)

        def start(self, ask: dict) -> dict:
            sessions.clear()  # one dictation at a time
            sample = read_recording(HERE / "sample_letter.wav") if ask.get("sample") else None
            session_id = f"{random.getrandbits(64):x}"
            sessions[session_id] = Dictation(sample[0] if sample else int(ask["rate"]), rules, key)
            if sample:
                sessions[session_id].add(sample[1], stop=True)
            return {"id": session_id}

    return Handler


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # on Windows this would let two copies share one port


def open_page(rules: dict, port: int, browser: bool) -> None:
    if not 1024 <= port <= 65535:
        raise ValueError("--port must be between 1024 and 65535.")
    key = gnani_key()
    try:
        server = Server(("127.0.0.1", port), make_handler(rules, key, port))  # this computer only
    except OSError:
        raise ValueError(f"Port {port} is already in use. Close the other window running this program, "
                         f"or add --port {port + 1}.") from None
    server.daemon_threads = True
    url = f"http://127.0.0.1:{port}"
    print(f"Typing page: {url}\nKeep this window open while you type. Press Ctrl+C here to stop.")
    if browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nClosed the typing page.")
    finally:
        server.server_close()


# ---------------------------------------------------------------------------
# make-sample: Timbre 3 reads the sample letter aloud, one phrase at a time
# ---------------------------------------------------------------------------

SAMPLE_AUDIO = AudioConfig(sample_rate=16000)  # enough for speech, and a small file
SAMPLE_GAP_S = 1.2  # the pause after each phrase


def make_sample(script: Path, out: Path) -> None:
    sample = json.loads(script.read_text(encoding="utf-8"))
    if sample["voice"] not in VOICES:
        raise ValueError(f"'{sample['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    for line in sample["say"]:
        check_tags(line)
    client, rate = TimbreClient(), SAMPLE_AUDIO["sample_rate"]
    pause = array("h", bytes(2 * int(SAMPLE_GAP_S * rate)))
    track, char_count = array("h", pause), 0
    for line in sample["say"]:
        audio = client.synthesize(line, voice=sample["voice"], language=sample["language"], audio_config=SAMPLE_AUDIO)
        char_count += len(line)
        with wave.open(io.BytesIO(audio)) as w:
            clip = array("h", w.readframes(w.getnframes()))
        print(f"  {len(track) / rate:5.1f}s  {len(clip) / rate:4.1f}s  {line}")
        track.extend(clip)
        track.extend(pause)
    rng = random.Random(7)
    for i, value in enumerate(track):  # a quiet room is never perfectly silent
        track[i] = max(-32768, min(32767, value + int(rng.gauss(0, 20))))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(pcm_to_wav(track.tobytes(), rate))
    print(f"Saved {out} ({len(track) / rate:.1f} s). Characters: {char_count}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    o = sub.add_parser("open", help="open the typing page in your browser")
    o.add_argument("--port", type=int, default=8788)
    o.add_argument("--browser", action=argparse.BooleanOptionalAction, default=True)
    t = sub.add_parser("type-recording", help="type out a WAV recording")
    t.add_argument("--audio", type=Path, default=HERE / "sample_letter.wav", help="16-bit mono WAV")
    t.add_argument("--out", type=Path, default=HERE / "out")
    for p in (o, t):
        p.add_argument("--commands", type=Path, default=HERE / "commands.json", help="the spoken commands")
    m = sub.add_parser("make-sample", help="read the sample letter aloud with Timbre 3")
    m.add_argument("--script", type=Path, default=HERE / "sample_letter.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_letter.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_letter.wav", args.force)
        make_sample(args.script, args.out)
    elif args.command == "open":
        open_page(load_rules(args.commands), args.port, args.browser)
    else:
        type_recording(args.audio, load_rules(args.commands), args.out)


if __name__ == "__main__":
    run(main)
```

</details>
