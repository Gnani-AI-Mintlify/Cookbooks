# Record family stories in an elder's own voice

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Record family stories by asking a parent or grandparent questions in Hindi, spoken by Gnani's Timbre 3. Gnani's Prisma writes down the answers, and you get a page of chapters with the original recording beside the words.

> **Hear the sample first:** open [sample.mp3](sample.mp3). It is 48 seconds: a question about her childhood home and the start of the answer, then a question about her wedding day and the answer. The grandmother, Savitri Devi, is made up. Her voice is a Timbre 3 voice, not a real person.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time, plus the time you spend listening to the stories |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser. For your own family: any phone that records sound. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Record your own family](#record-your-own-family)
8. [Consent and privacy](#consent-and-privacy)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Questions people ask](#questions-people-ask)
13. [Next steps](#next-steps)

## What this does, in plain words

| Step | Who does it | What happens |
|---|---|---|
| 1. Ask | **Timbre 3**, Gnani's text-to-speech service (it turns text into a voice) | It speaks your questions in Hindi. You can also ask them yourself. |
| 2. Record | **You**, with your phone | One recording for each question. It can be long and full of pauses. |
| 3. Write down | **Prisma**, Gnani's speech-to-text service (it turns speech into text) | It writes down the words. Long silences are left out. |
| 4. Mark | **Fixed rules**, and **Evon**, Gnani's AI writing model | The rules mark the numbers and years. Evon points at the names. You check the marked words. |
| 5. Make the page | **The program**, on your computer | Each question becomes a chapter, with the recording and the words. |

**What to know:**

- **The recording is the keepsake.** The program copies it into the page's folder, checks that the copy is identical, and never changes, replaces or deletes it.
- **The elder's voice is never imitated.** Timbre 3 only asks the questions.
- **No AI rewrites the story.** The words are what Prisma heard. Evon can only point at words that are already there.
- **But Prisma can mishear.** It doesn't say how sure it is, so a wrong word may have no mark. Listen to each story once with the words in front of you.

## Which languages does this work with?

| Language | What to expect |
|---|---|
| Hindi (`hi-IN`) | **Recommended and tested**, with the four practice recordings. It was not tested on real grandparents: real recordings have more noise, dialect and people talking together, so expect more to correct. |
| Bengali, Gujarati, Indian English, Kannada, Malayalam, Marathi, Punjabi, Tamil, Telugu | **Not tested.** Put the code in your settings file, such as `mr-IN`. Only numbers written as digits are marked, so check number words yourself. The few fixed words on the page are in English. |

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [record_stories.py](record_stories.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [family.json](family.json) | **The settings:** who is speaking, that they agreed, and four questions. | You make your own copy ([how](#record-your-own-family)) |
| `sample_recordings/` | **The practice recordings:** four answers by the made-up Savitri Devi, voiced by Timbre 3. | No |
| [page_template.html](page_template.html) | The look of the page: colours, letter size and layout. | Only to change the look |
| [sample_script.json](sample_script.json), [sample_prisma.json](sample_prisma.json) | The words of the practice recordings, and what Prisma heard in them on a real run. The test run replays it. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | Two questions and answers, to listen to. | No |
| `out/` | Appears after your first run. The questions and the page are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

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

- **Windows:** open this folder (`085-record-family-stories`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**Windows:** PowerShell blocks this command by default, so first run **one** of these two. If you already ran Option B before, go straight to the command that switches it on.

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

This makes the whole page from the practice recordings, with a pretend version of Gnani's service on your own computer. **Nothing is sent to Gnani.**

**Windows:**

```powershell
python dry_run.py record_stories.py book --no-names --out out/test
```

**Mac:**

```bash
python3 dry_run.py record_stories.py book --no-names --out out/test
```

**You should see:**

```text
  1 home.m4a             00:26  3 line(s), 0 to check
  2 tamarind.m4a         00:18  2 line(s), 0 to check
  3 wedding.m4a          00:19  2 line(s), 2 to check
  4 kitchen.m4a          00:04  NO WORDS: there is only a steady noise. Listen to it yourself.
Saved 4 recording(s) to out\test\book\index.html. Still to check in words.txt: 3. Not written down: 1.
Prisma audio: 49.6 s. Evon: 0 call(s), 0 tokens.
[dry run] 7 request(s), 0 characters
```

`NO WORDS` is meant to happen: a loud fan noise was added to that recording on purpose. The program says so and doesn't guess. It counts as one of the 3 to check, with the two years in the wedding story. `--no-names` leaves out Evon, which has no pretend version, so names are not marked here. To see the page, open `out`, then `test`, then `book`, and double-click `index.html`.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**5a. Make the spoken questions:**

**Windows:**

```powershell
python record_stories.py questions
```

**Mac:**

```bash
python3 record_stories.py questions
```

**You should see** a list of eight sound files, two for each question. Play them from `out`, then `questions`.

**5b. Make the page from the practice recordings.** This takes about half a minute:

**Windows:**

```powershell
python record_stories.py book
```

**Mac:**

```bash
python3 record_stories.py book
```

**You should see** the same list as in Step 4, with the names marked too. Evon's marks can differ a little from run to run. The last lines are:

```text
Saved 4 recording(s) to out\book\index.html. Still to check in words.txt: 7. Not written down: 1.
Prisma audio: 49.6 s. Evon: 7 call(s), 2309 tokens.
```

### Step 6: Check the words, then keep the page

**6a. Open the page.** In the `out` folder, open `book` and double-click `index.html`. Press **▶** beside a line to hear it. Words in yellow still need checking.

**6b. Open the words:**

**Windows:**

```powershell
notepad out\words.txt
```

**Mac:**

```bash
open -e out/words.txt
```

Listen to each line with a marked word. If the word is wrong, correct it. Then take away the `{` and the `?}`. Here she says 1962 and corrects herself to 1963. Both were said, so both stay. Before and after:

```text
[00:00] शादी हुई {उन्नीस सौ बासठ?} में, नहीं नहीं, {तिरसठ?} में।
[00:00] शादी हुई उन्नीस सौ बासठ में, नहीं नहीं, तिरसठ में।
```

For the recording with no words, listen and type what you can make out in place of the mark. **Leave the `===` lines and the `[time]` alone. Save the file and close it.**

**6c. Run the command from Step 5b again.** Nothing already written down is sent again, and your corrections stay. When `Still to check` says 0, the yellow note on the page is gone.

**6d. Keep it.** The `book` folder is the finished keepsake: `index.html` and a `recordings` folder. It opens and plays without the internet. Copy the **whole folder** to a USB stick or another computer, because the page can't play without its recordings. Keep a second copy, and the originals too.

## Record your own family

**1. Ask first.** Tell them what will be recorded, that Gnani will receive the sound ([details](#consent-and-privacy)), and who will get the page.

**2. Make your own settings file:**

**Windows:**

```powershell
copy family.json my_family.json
```

**Mac:**

```bash
cp family.json my_family.json
```

**3. Open it:**

**Windows:**

```powershell
notepad my_family.json
```

**Mac:**

```bash
open -e my_family.json
```

Change these, and keep the quotes and commas as they are:

| Setting | What to write |
|---|---|
| `title` | The title of the page |
| `elder` | Their name |
| `agreed` | The date they said yes, such as `"5 January 2027"`. The program stops until you change it. |
| `voice` | Who asks the questions. Women: `Shivani`, `Lakshmi`, `Kalpana`, `Chetana`, `Vasudha`, `Riyaa`, `Tarika`. Men: `Avinash`, `Shubham`, `Prakash`, `Devansh`, `Yashraj`, `Harshad`. |
| `chapters` | The questions. Each has a `title`, a `question`, and `ask_next` for when the answer is short. |

The sample speaks to a grandmother. For someone else, change `दादी`. For a man, also change `बड़ी हुईं` to `बड़े हुए`, `खड़ी हैं` to `खड़े हैं`, `हँसती हैं` to `हँसते हैं`, and `बताती जाइए` to `बताते जाइए`.

**4. Make the questions:**

**Windows:**

```powershell
python record_stories.py questions --family my_family.json --out out/my_questions
```

**Mac:**

```bash
python3 record_stories.py questions --family my_family.json --out out/my_questions
```

**5. Record.** Make one recording for each question, as long as they like:

- Turn off the fan and the TV. Put the phone on the table, close to them.
- **Start the phone's voice recorder first.** Then play the question, or ask it yourself.
- **Don't fill the silences.** Count to five before you speak. The best part often comes after a pause.
- When they finish, play the `_next` question if the answer was short. Then stop the recorder.
- Stop when they are tired. You can add more recordings on another day.

**6. Copy the recordings to this folder.** In the recorder app, choose **Share** and send each recording to yourself, for example by email or through Google Drive, or connect the phone with a cable. On the computer, make a folder called `my_recordings` inside this folder and put them in.

**Then rename each file so that it starts with the number of its question.** `20261231_101010.m4a` becomes `1.m4a` or `1 home.m4a`. A second recording for question 1 can be `1b.m4a`. M4A, MP3, WAV, AAC, OGG, OPUS and FLAC files work.

**7. Check the files with a test run.** Nothing is sent, and the words it shows are made up:

**Windows:**

```powershell
python dry_run.py record_stories.py book --no-names --family my_family.json --recordings my_recordings --out out/my_test
```

**Mac:**

```bash
python3 dry_run.py record_stories.py book --no-names --family my_family.json --recordings my_recordings --out out/my_test
```

**You should see** every recording with its length. If a length is shorter than on the phone, the copy isn't complete: copy it again.

**8. Make the page:**

**Windows:**

```powershell
python record_stories.py book --family my_family.json --recordings my_recordings --out out/my_book
```

**Mac:**

```bash
python3 record_stories.py book --family my_family.json --recordings my_recordings --out out/my_book
```

An hour of talk takes about 15 to 35 minutes. For a long recording, a line such as `1.m4a: 20 of 214 lines` shows how far it is.

**9. Check the words** as in [Step 6](#step-6-check-the-words-then-keep-the-page), in `out/my_book/words.txt`. The questions were recorded too, so they are written down as well. If you don't want them on the page, delete their words, or the whole line if it holds nothing else. The recording itself stays as it is.

When you add recordings later, run the command from step 8 again. Only the new ones are sent.

### Questions that bring out a story

Ask about **one moment**, not a whole life. "Tell me about your childhood" is hard to answer. "You are standing at the door of that house. What do you hear?" is easy. The [Smithsonian's interviewing guide](https://folklife.si.edu/the-smithsonian-folklife-and-oral-history-interviewing-guide/smithsonian) also suggests open questions, which can't be answered with yes or no.

To add these two, paste them into `chapters` in `my_family.json`, right after the `[`. New questions at the top change the numbers of the others, so do this before you name your recordings:

```json
    {
      "title": "पक्का दोस्त",
      "question": "बचपन के अपने सबसे पक्के दोस्त के बारे में बताइए। आप दोनों मिले कैसे थे?",
      "ask_next": "आप दोनों साथ में क्या-क्या करते थे?"
    },
    {
      "title": "पहली कमाई",
      "question": "अपनी पहली कमाई याद है? वह दिन कैसा था, और उस पैसे का आपने क्या किया?",
      "ask_next": "घर पर सबने क्या कहा?"
    },
```

## Consent and privacy

**Ask the elder before you record, and again before you share.** They can say no to a question, or change their mind later.

| What | Where it goes |
|---|---|
| Everything that can be heard in the recordings, except long silences. This includes the questions and **other people's voices** | To Gnani's Prisma service, in short pieces. The file names are not sent. A name is sent only if someone says it. |
| The words Prisma wrote | To Gnani's Evon, to point at names. Add `--no-names` to the `book` command to skip this. |
| Your questions | To Gnani's Timbre 3, to be spoken. |
| The original recordings, your corrections and the page | They stay on your computer. The page loads nothing from the internet. |

Gnani's guide to the speech service doesn't say how long it keeps the sound. If that matters to your family, ask Gnani before you send a private story. If other people can be heard, ask them too.

**To take a story out,** delete its recording from `my_recordings`, its part of `words.txt`, and its copy in `book/recordings`. Run the `book` command again. Then delete `heard.json`, which also holds the words. The program never deletes a recording itself. Anyone you already gave the page to still has it.

Files and folders that start with `my_`, and everything in `out`, are left out of git, so your family's recordings are not uploaded with the code by accident.

## If something goes wrong

The program checks your files before it sends anything. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'av'`, `'numpy'`, `'dotenv'`, `'requests'` or `'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401`, `Error: Prisma returned 401: ...` or `Error: Evon returned 401.` (or `403`) | The key is wrong or has expired, or it has no access to Evon (Gnani calls this LLM access). | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). If only Evon fails, add `--no-names`. |
| `Error: Prisma returned 400: ...` | Prisma could not use a piece of the sound. | Listen to the recording. If it plays well, run the command again. |
| `Retrying (1 of 3): Prisma returned 429. Waiting 3s.` | Prisma takes about one request a second. | Nothing. The program tries again by itself. |
| `Error: Prisma returned 429 on all 4 tries. Try again in a minute. What was done so far is saved.` (or `Could not reach Prisma`, or `Prisma sent an answer this program can't use`) | Prisma was busy or had a problem, or your internet dropped. | Wait a minute and run the same command again. It carries on from where it stopped. |
| `Error: Evon did not give a list of names (...) on all 4 tries. ...` | Evon was busy or gave an answer the program can't use. | Run it again, or add `--no-names` and check the names yourself. |
| `Error: Set LLM_BASE_URL and LLM_MODEL in your .env file, ...` | Two lines are missing from `.env`. | Copy them from [.env.example](.env.example), or add `--no-names`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | You use another AI model instead of Evon. | Put that provider's key after `LLM_API_KEY=`. |
| `Error: Ask ... first. When they say yes, write the date next to "agreed" in my_family.json.` | `agreed` is empty or still has the sample's text. | Ask them, then write the date. |
| `NO WORDS: there is only a steady noise.` (or `it is silent`, `it is shorter than 1 second`, `Prisma heard no words in it`) | The words of that recording can't be made out. The recording is still on the page. | Listen to it, and type the words in `words.txt`. Or record the answer again, and add it under a new name, such as `4b.m4a`. |
| `Error: 2.m4a could not be opened. ...` | The file is damaged or only half copied. | Copy it from the phone again. |
| `Note: 2.m4a is damaged or not complete: about 12 s could not be read. ...` | Part of the file is missing or broken. The rest is written down. | Copy it from the phone again into `my_recordings`. Delete its part of `words.txt` **and** the damaged copy in `book/recordings`, then run the command again. |
| `Error: 2.m4a changed while the program was running, ...` | The file was replaced or edited during the run. | Leave the recordings alone and run it again. |
| `Error: holiday.m4a must start with the number of its question, 1 to 4. ...` | The program can't tell which question it answers. | Rename it, for example to `3 holiday.m4a`. |
| `Error: story.amr is not a kind of recording a web page can play. ...` | It is another kind of file. | Keep the original. Choose M4A, MP3 or WAV when you share it from the recorder app, or make a copy with a converter. |
| `Error: The book already has a different recording called 2.m4a. ...` | Two recordings have the same name. Nothing was replaced. | Rename the new one, for example to `2b.m4a`, and put the old one back. |
| `Error: family.json is about a made-up person, so it can't be used for your own recordings. ...` | You left out `--family`, so your recordings would be used with the sample's settings. Nothing was sent. | Add `--family my_family.json`. |
| `Error: out\my_book\heard.json is damaged. ...` | The file with the saved answers can't be read. | Delete `heard.json` and run it again. Your recordings and `words.txt` are safe. |
| `Error: 2.m4a is in words.txt but not in my_recordings. ...` | The recording was moved or renamed. | Put it back under the old name. To remove a story, see [Consent and privacy](#consent-and-privacy). |
| `Error: 2.m4a was not copied correctly. ...` | The disk may be full. | Free some space and run it again. |
| `Error: That is the book's own copy of the recordings. ...` | `--recordings` points inside the finished page. | Use the folder with your originals. |
| `Error: There is no folder my_recordings. ...` or `Error: No recordings in my_recordings. ...` | The folder is missing or empty. | Make it in this folder and put the recordings in. |
| `Error: words.txt, row 7 has no [time] at the start: ...` | The `[00:12]` was deleted, or a line was split in two. | Put it back, or join the line to the one above. |
| `Error: words.txt, row 7: a { or ?} is left over. ...` | Only half of a mark was taken away. | Take away both halves. |
| `Error: words.txt isn't saved as UTF-8 text. ...` | The editor saved it in another way. | Choose **Save as** and pick **UTF-8** as the encoding. |
| `Error: out\test came from a test run, so its words are not real. ...` | You used the test folder for a real run. | Use another `--out`. |
| `Error: out holds a real book. Give the test its own folder, ...` | A test run would mix with your real page. | Add `--out out/test` to the test command. |
| `Error: A test run can't look for names, because Evon is not pretended. Add --no-names.` | The test command needs `--no-names`. | Add it, as in [Step 4](#step-4-do-a-test-run). |
| `Error: 'Shivni' in my_family.json is not a voice this cookbook uses. ...` | A voice is misspelled. | Copy a name from the message. |
| `Error: 'hindi' in my_family.json is not a language this program knows. ...` | The language needs its code. | Copy one from the message, such as `hi-IN`. |
| `Error: my_family.json has no chapters. Add at least one question.` | The `chapters` list is empty. | Copy one from [family.json](family.json). |
| `Error: Chapter 2 in my_family.json needs words in quotes for its title and its question.` | One of them is empty. | Write it, or delete that chapter. |
| `Error: Unknown audio tag(s) ['pause'] in ...` | A word in `<...>` isn't a tag Timbre 3 knows. | Use `<pauses>`, or take it out. |
| `Expecting ',' delimiter` or another `Expecting ...` message, `Illegal trailing comma ...` or `Invalid control character ...` | `my_family.json` has a missing or extra comma or quote. The line is in the message. | Fix that line. A comma goes between items, but not after the last one. |
| `Error: Missing field 'title' in an input file. ...` | A setting was deleted from `my_family.json`. | Put it back, as in [family.json](family.json). |
| `Error: File not found: my_family.json` | The name or the folder is wrong. | Check that the file is in this folder. |
| `Error: sample_recordings is the sample that comes with this cookbook, so it was not replaced. ...` or `Error: 1 home.m4a is already in ..., so nothing was made. ...` | `make-sample` doesn't replace files. Nothing was sent. | Add `--out out/my_sample`, or another new folder. |
| A recording doesn't play on the page | The page was moved without its `recordings` folder, or an old browser can't play WhatsApp's `.ogg` and `.opus` files. | Copy the whole `book` folder. Or open the page in a current Chrome, Edge or Firefox. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  Q[your questions] --> T[Timbre 3<br/>speaks them]
  T --> R[the elder answers,<br/>a phone records]
  R --> S[find the pauses]
  S --> P[Prisma writes<br/>down each line]
  S -- only noise or silence --> W
  P --> M[rules mark numbers,<br/>Evon points at names]
  M --> W[words.txt<br/>you check it]
  R -- identical copy --> B[book/index.html]
  W --> B
```

Reading it left to right:

1. **Timbre 3** speaks the questions, and you record the answers.
2. **The program finds the pauses** and sends only the parts with sound, one line at a time.
3. **Prisma** writes down each line. A recording with only noise or silence is reported instead.
4. **Rules and Evon** mark what to check. No word is changed.
5. **The page** is made from `words.txt` and an identical copy of each recording.

## For developers: how the code works

Everything is in one file, [record_stories.py](record_stories.py). Settings are in capitals above the code that uses them.

| Part of the file | What it does |
|---|---|
| `read_family()`, `find_recordings()` | Check the input before anything is sent |
| `read_sound()` | Decodes any accepted format to 16 kHz mono with [PyAV](https://pyav.org), so ffmpeg isn't needed |
| `find_lines()` | Splits at pauses, drops silence, rejects unusable sound |
| `transcribe()` | One Prisma REST request per line |
| `number_spans()`, `find_names()`, `mark()` | What the family should check |
| `read_words()`, `make_page()` | `words.txt` in, escaped HTML out, laid out by [page_template.html](page_template.html) |
| `make_book()` | Runs it all |

**Splitting.** Loudness is measured every 20 ms. A pause of 1 second ends a line once it has 5 seconds of sound, and 2.5 seconds always does. After 25 seconds without a pause, the line is cut at its quietest moment, because Prisma REST takes up to 30 seconds. If the loudest and quietest parts are less than 8 dB apart (`STEADY_DB`), it is a steady noise and nothing is sent.

**Evon can't add a word.** It returns names as JSON, and a name counts only if it is in the text letter for letter:

```python
return [n for n in names if n and n in text]
```

It gets one line at a time, because with several lines together it misses more names. In 16 lines (the 7 practice lines and 9 written ones, also used to tune the instruction) it found all 14 names and marked 4 ordinary words as well.

**Numbers never go through Evon.** `number_spans()` finds digits in any script, the Hindi words for 0 to 99, सौ, हज़ार and so on, English decades in Hindi letters, and the word after सन. एक is not marked on its own, because it usually means "a". Prisma runs with `format=verbatim`, so spoken numbers aren't turned into digits.

**Files in `--out`.** Each recording is copied into `book/recordings` before its first request, under a temporary name until its SHA-256 is checked, so words and sound always belong together. `words.txt` is only ever added to. `heard.json` saves each answer from Prisma and each list of names from Evon, so a run that stopped halfway carries on without asking again. Both files say if they came from a test run, and the two kinds are never mixed. To rebuild `words.txt`, delete it and run `book` again: your corrections are lost, but nothing is asked again.

**Damaged files.** A spot that can't be decoded becomes silence, so later times stay right in M4A, FLAC, WAV, OGG and OPUS. In MP3 and AAC they can come a few seconds early. A half-copied file is noticed only if it says how long it should be: M4A, FLAC and most MP3 files do.

**Checks.** `python dry_run.py selftest` takes a few seconds. It covers marking, splitting, damaged files, answers that can't be used, stopping halfway, consent, and that recordings and corrections stay unchanged.

### Commands and options

| Command | Option | Default | Meaning |
|---|---|---|---|
| `questions` | `--family` | `family.json` | The settings file |
| | `--out` | `out/questions` | Where to save the spoken questions. A test run names its beeps `test_question_1.wav` |
| `book` | `--family` | `family.json` | The settings file |
| | `--recordings` | `sample_recordings` | Folder with the recordings |
| | `--out` | `out` | Folder for `words.txt` and `book/`. Use one per family member |
| | `--names`, `--no-names` | on | Ask Evon to point at names, or don't |
| `make-sample` | `--script` | `sample_script.json` | What the made-up grandmother says |
| | `--out` | `sample_recordings` | Where to save the practice recordings |
| | `--force` | off | Replace recordings that are already there |

> **Last tested:** 31 Dec 2026 with `timbre-v3.0`, `prisma-v3.0` and `evon-v3.5`, Python 3.14 on Windows. The page was played in Edge. Not tested on a Mac or with a real person's recording.

## Questions people ask

**What is the easiest way to record my grandparents' stories?** Put a phone on the table and ask one question at a time. This Gnani cookbook then turns the recordings into a page with their voice and their words.

**Does it copy or clone my grandmother's voice?** No. The page plays her own recording. Timbre 3 only speaks the questions.

**Can I use WhatsApp voice notes?** Yes, if you save each one as a file and start its name with the question's number. A recorder app usually sounds better.

**Does the page work without the internet?** The finished page does. Making it needs the internet, because Prisma and Evon run on Gnani's servers.

**Can the AI invent something she didn't say?** Evon can't add words. Prisma can mishear a word, so listen once and correct it.

**Can it record several people talking?** It writes everyone's words together and doesn't say who spoke.

## Next steps

Other Gnani cookbooks that go well with this one:

- **Searchable voice-note archive** (23), to search a family WhatsApp group's voice notes for any word
- **Audiobooks from public-domain Indian literature** (1), to make a narrated story from text
- **Bilingual read-along storybook** (35), to turn a written story into a page for children

<details>
<summary><strong>Full script</strong> (the whole of record_stories.py, for reading on the web)</summary>

```python record_stories.py
"""Record family stories: turn an elder's phone recordings into a page of chapters, with their own voice beside the words.

Timbre 3 (text-to-speech) asks the questions. Prisma (speech-to-text) writes down the answers. Evon (Gnani's AI writing
model) only points at names to check: it never writes a word of the page. The recordings are copied, never changed.

Voice the questions in family.json:
    python3 record_stories.py questions
Make the page from the practice recordings:
    python3 record_stories.py book
Make it from your own:
    python3 record_stories.py book --family my_family.json --recordings my_recordings --out out/my_book
Make the practice recordings again (Timbre 3 voices; they come with this cookbook):
    python3 record_stories.py make-sample --out out/sample_recordings
"""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import os
import re
import shutil
import time
import unicodedata
import wave
from pathlib import Path
from string import Template
from urllib.parse import quote

import numpy as np

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent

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
AUDIO = AudioConfig(sample_rate=24000)  # clear speech in a file small enough to send to a phone


def is_test_run() -> bool:
    return bool(os.getenv("TIMBRE_DRY_RUN"))


def shown(path: Path) -> Path:
    """The path as seen from the folder you are in, so messages stay readable."""
    return path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path


def clock(seconds: float) -> str:
    return f"{int(seconds) // 60:02d}:{int(seconds) % 60:02d}"


# ---------------------------------------------------------------------------
# family.json: who is speaking, that they agreed, and the questions
# ---------------------------------------------------------------------------

LANGUAGES = ("hi-IN", "en-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "pa-IN", "ta-IN", "te-IN")


def is_practice(folder: Path) -> bool:
    """True for the practice recordings, and nothing else in that folder."""
    names = {r["file"] for r in json.loads((HERE / "sample_script.json").read_text(encoding="utf-8"))["recordings"]}
    return folder.resolve() == HERE / "sample_recordings" and {p.name for p in folder.iterdir() if p.suffix.lower() in SOUND_FILES} <= names


def read_family(path: Path, recordings: Path | None = None) -> dict:
    family = json.loads(path.read_text(encoding="utf-8-sig"))
    agreed = str(family["agreed"]).strip()
    sample = path.resolve() == HERE / "family.json"
    if sample and "made-up" in agreed and recordings and recordings.is_dir() and not is_practice(recordings):
        raise ValueError(f"{path.name} is about a made-up person, so it can't be used for your own recordings. Make your own copy of it, "
                         "ask the person who speaks, and add --family with its name, like --family my_family.json")
    if not agreed or ("made-up" in agreed and not sample):  # a copy of the sample is not a yes
        raise ValueError(f"Ask {family['elder']} first. When they say yes, write the date next to \"agreed\" in {path.name}.")
    if family["language"] not in LANGUAGES:
        raise ValueError(f"'{family['language']}' in {path.name} is not a language this program knows. Choose one of: {', '.join(LANGUAGES)}.")
    if family["voice"] not in VOICES:
        raise ValueError(f"'{family['voice']}' in {path.name} is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not family["chapters"]:
        raise ValueError(f"{path.name} has no chapters. Add at least one question.")
    for n, chapter in enumerate(family["chapters"], 1):
        if not all(isinstance(text, str) and text.strip() for text in (chapter["title"], chapter["question"])):
            raise ValueError(f"Chapter {n} in {path.name} needs words in quotes for its title and its question.")
        check_tags(chapter["question"] + (chapter.get("ask_next") or ""))
    return family


def check_tags(text: str) -> None:
    """Stop at tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(f"Unknown audio tag(s) {unknown} in {text[:60]!r}. Fix them or take them out.")


def make_questions(args) -> None:
    family = read_family(args.family)
    client, chars = TimbreClient(), 0
    test = "test_" if is_test_run() else ""  # so a beep never replaces a real question
    for n, chapter in enumerate(family["chapters"], 1):
        for name, text in ((f"{test}question_{n}.wav", chapter["question"]), (f"{test}question_{n}_next.wav", chapter.get("ask_next"))):
            if text:
                audio = client.synthesize(text, voice=family["voice"], language=family["language"], audio_config=AUDIO, output_file=args.out / name)
                chars += len(text)
                print(f"  {name:<20} {(len(audio) - 44) / 2 / AUDIO['sample_rate']:>5.1f}s")
    print(f"Saved the questions to {shown(args.out)}. Characters: {chars}")


# ---------------------------------------------------------------------------
# Reading a recording, and leaving out its silences
# ---------------------------------------------------------------------------

SOUND_FILES = {".m4a", ".mp3", ".wav", ".aac", ".ogg", ".opus", ".flac"}  # what both browsers and this program can play
RATE = 16000  # Prisma works at 16 kHz
HOP_S = 0.02  # loudness is measured every 20 ms
LOUD_FRAMES = 25  # half a second of sound, so a single knock doesn't count as speech
SILENT_DB = -50  # a recording that never gets louder than this has nobody in it
STEADY_DB = 8  # speech rises and falls much more than this; a fan or an engine doesn't
PAUSE_S = 1.0  # a pause this long ends a line, once the line has SHORT_S of sound
LONG_PAUSE_S = 2.5  # a pause this long always ends a line, and the silence is not sent
SHORT_S, LONG_S = 5, 25  # Prisma takes up to 30 seconds at a time
PAD_S = 0.3  # kept on both sides, so a soft first or last sound isn't lost


def read_sound(path: Path) -> np.ndarray:
    """The whole recording as 16 kHz mono. The file is only read. A damaged spot becomes silence, so the times stay right."""
    import av

    parts, have, lost, full, bad = [], 0, 0, 0, 0
    to_mono = None

    def add(piece: np.ndarray) -> None:
        nonlocal have
        parts.append(piece)
        have += len(piece)

    try:
        with av.open(str(path)) as f:
            stream = f.streams.audio[0]
            # Only these files say how long they should be. For the others the length is a guess, so it can't show that some is missing.
            says_length = path.suffix.lower() in (".m4a", ".flac", ".wav") or (path.suffix.lower() == ".mp3" and stream.start_time)
            full = float(stream.duration * stream.time_base) * RATE if says_length and stream.duration else 0
            first = float(stream.start_time * stream.time_base) if stream.start_time is not None else 0.0
            for packet in f.demux(stream):
                try:
                    frames = packet.decode()
                except av.FFmpegError:  # skip the damaged spot; the gap is seen at the next good one
                    bad += 1
                    continue
                for frame in frames:
                    gap = round((frame.time - first) * RATE) - have if frame.time is not None else 0
                    if gap > RATE / 5:
                        if to_mono:
                            for p in to_mono.resample(None):
                                gap -= p.samples
                                add(p.to_ndarray()[0])
                            to_mono = None
                        add(np.zeros(max(0, gap), dtype=np.int16))
                        lost += max(0, gap)
                    to_mono = to_mono or av.AudioResampler(format="s16", layout="mono", rate=RATE)
                    for p in to_mono.resample(frame):
                        add(p.to_ndarray()[0])
            for p in to_mono.resample(None) if to_mono else []:
                add(p.to_ndarray()[0])
    except (av.FFmpegError, IndexError):  # not a recording, or damaged from here to the end
        pass
    if not have:
        raise ValueError(f"{path.name} could not be opened. Check that it plays, and copy it from the phone again.")
    lost += max(0, full - have)
    if lost > RATE or bad > 1:  # one bad bit at the very end is common in good recordings
        much = f"about {lost / RATE:.0f} s" if lost > RATE else "a short part"
        print(f"  Note: {path.name} is damaged or not complete: {much} could not be read. Copy it from the phone again.")
    return np.concatenate(parts)


def find_lines(sound: np.ndarray) -> tuple[list[tuple[float, float]], str]:
    """(start, end) in seconds of each stretch of speech, or no stretches and the reason."""
    hop = round(RATE * HOP_S)
    if len(sound) < RATE:
        return [], "it is shorter than 1 second"
    # A minute at a time, so an hour-long recording doesn't fill the memory
    whole = sound[:len(sound) - len(sound) % hop].reshape(-1, hop)
    db = np.concatenate([10 * np.log10(((whole[i:i + 3000] / 32768.0) ** 2).mean(axis=1) + 1e-10) for i in range(0, len(whole), 3000)])
    quiet, loud = np.percentile(db, 5), np.sort(db)[-LOUD_FRAMES]  # not a share of the file: a few words in a long silence count
    if loud < SILENT_DB:
        return [], "it is silent"
    if loud - quiet < STEADY_DB:
        return [], "there is only a steady noise"
    speech = np.flatnonzero(db > max(min(quiet + 8, loud - 12), loud - 40))  # quiet talk counts too: better sent than lost
    smooth = np.convolve(np.pad(db, 5, mode="edge"), np.ones(11) / 11, mode="valid")
    lines, start, last = [], speech[0], speech[0]
    for at in speech[1:]:
        gap, length = (at - last) * HOP_S, (last - start) * HOP_S
        if gap >= LONG_PAUSE_S or (gap >= PAUSE_S and length >= SHORT_S):
            lines.append((start, last + 1))
            start = at
        elif (at - start) * HOP_S > LONG_S:  # a long talk without a pause: cut at its quietest moment
            begin = start + round(LONG_S * 0.5 / HOP_S)
            cut = begin + int(np.argmin(smooth[begin:at]))
            lines.append((start, cut))
            start = cut
        last = at
    lines.append((start, last + 1))
    pad, end, padded = PAD_S, len(sound) / RATE, []
    for n, (a, b) in enumerate(lines):  # never reach into the line before or after
        before = lines[n - 1][1] if n else 0
        after = lines[n + 1][0] if n + 1 < len(lines) else len(db)
        padded.append((max(a * HOP_S - pad, (a + before) / 2 * HOP_S, 0), min(b * HOP_S + pad, (b + after) / 2 * HOP_S, end)))
    return padded, ""


# ---------------------------------------------------------------------------
# Prisma: one request per line. Every answer is saved, so nothing is sent twice
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
SECONDS_APART = 1.1  # Prisma and Evon each allow about 1 request per second per key
RETRY_WAIT_S = 3  # after a busy answer: 3 seconds, then 6, then 9
LAST_CALL = {"Prisma": 0.0, "Evon": 0.0}


def wait_turn(service: str) -> None:
    if not is_test_run():
        time.sleep(max(0.0, LAST_CALL[service] + SECONDS_APART - time.monotonic()))
    LAST_CALL[service] = time.monotonic()


def replace_file(new: Path, path: Path) -> None:
    """Put a finished file in its place in one step. Windows can hold a file for a moment (OneDrive, a virus check), so try again."""
    for attempt in range(10):
        try:
            return os.replace(new, path)
        except PermissionError:
            if attempt == 9:
                raise
            time.sleep(0.2)


def write_whole(path: Path, data: bytes) -> None:
    """Write a file so that stopping halfway leaves the old one as it was."""
    new = path.with_name(path.name + ".part")
    new.write_bytes(data)
    replace_file(new, path)


def save_heard(path: Path, saved: dict) -> None:
    write_whole(path, json.dumps(saved, ensure_ascii=False, indent=1).encode("utf-8"))


def fingerprint(*parts: str | bytes) -> str:
    return hashlib.sha256(b"|".join(p.encode() if isinstance(p, str) else p for p in parts)).hexdigest()[:32]


def transcribe(name: str, sound: np.ndarray, language: str, key: str) -> str:
    """The words in one line. "verbatim" keeps them as spoken: Prisma doesn't turn numbers into digits."""
    import requests

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(sound.astype("<i2").tobytes())
    form = {"model": STT_MODEL, "language_code": language, "format": "verbatim"}
    for attempt in range(1, TRIES + 1):
        wait_turn("Prisma")
        try:
            response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                     files={"audio_file": (name, buffer.getvalue(), "audio/wav")}, data=form, timeout=60)
            problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
        except requests.RequestException as err:  # a dropped connection: send the line again
            response, problem = None, f"Could not reach Prisma ({err.__class__.__name__})"
        if not problem:
            try:
                answer = response.json()
            except ValueError:  # not JSON
                answer = None
            if isinstance(answer, dict) and answer.get("success") is not False and isinstance(answer.get("transcript"), str):
                words = answer["transcript"].replace("{", "(").replace("}", ")")  # { } are our own marks
                return unicodedata.normalize("NFC", " ".join(words.split()))  # "" means no speech
            problem = "Prisma sent an answer this program can't use"
        elif response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem} on all {TRIES} tries. Try again in a minute. What was done so far is saved.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {RETRY_WAIT_S * attempt}s.")
        time.sleep(RETRY_WAIT_S * attempt)
    raise AssertionError("not reached")


# ---------------------------------------------------------------------------
# What the family should check: numbers by fixed rules, names pointed at by Evon. A mark looks like {बासठ?}
# ---------------------------------------------------------------------------

LETTERS = "\u0900-\u0963\u0966-\u097f\u0980-\u0d7f"  # Indian scripts: \w leaves out their vowel signs
WORD_RE = re.compile(rf"[\w{LETTERS}]+")
NUMBER_WORDS = set((
    "शून्य ज़ीरो दो तीन चार पाँच छह छः छे सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह पन्द्रह सोलह सत्रह सत्तरह अठारह अट्ठारह उन्नीस "
    "बीस इक्कीस बाईस बाइस तेईस तेइस चौबीस पच्चीस छब्बीस सत्ताईस सत्ताइस अट्ठाईस अठाईस अट्ठाइस उनतीस उन्तीस "
    "तीस इकतीस इकत्तीस बत्तीस तैंतीस तेंतीस चौंतीस चौतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस उन्तालीस "
    "चालीस इकतालीस बयालीस ब्यालीस तैंतालीस तिरालीस चवालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास उन्चास "
    "पचास इक्यावन इकयावन बावन तिरपन तिरेपन चौवन चौव्वन पचपन छप्पन सत्तावन अट्ठावन अठावन उनसठ "
    "साठ इकसठ बासठ तिरसठ तिरेसठ चौंसठ चौसठ पैंसठ छियासठ सड़सठ सरसठ अड़सठ उनहत्तर "
    "सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर सतत्तर अठहत्तर उन्यासी उनासी "
    "अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी अठासी नवासी "
    "पिचहत्तर पिचासी नब्बे इक्यानवे बानवे बानबे तिरानवे तिरानबे चौरानवे चौरानबे पचानवे पंचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे "
    "इक्यानबे पंचानबे पचानबे छियानबे सत्तानबे अट्ठानबे निन्यानबे "
    "सौ हज़ार लाख करोड़ डेढ़ ढाई सवा साढ़े पौने उन्नीसौ "
    "नाइनटीन नाइंटीन ट्वेंटी थर्टी फोर्टी फिफ्टी सिक्सटी सिक्स्टी सेवेंटी सेवंटी एटी नाइंटी").split())
AFTER_A_NUMBER = {"एक", "वन", "टू", "थ्री", "फोर", "फाइव", "सिक्स", "सेवन", "एट", "नाइन"}  # on their own these are other words
YEAR_WORDS = {"सन", "सन्", "ईसवी"}  # the word after these is a year, even if it is misspelled


def fold(word: str) -> str:
    """One way to write each word: no nukta dots, and ँ as ं."""
    return unicodedata.normalize("NFD", word).replace("़", "").replace("ँ", "ं")


NUMBERS_FOLDED, AFTER_FOLDED = {fold(w) for w in NUMBER_WORDS}, {fold(w) for w in AFTER_A_NUMBER}


def number_spans(text: str) -> list[tuple[int, int]]:
    """Where the numbers, years and ages are. Digits work in every language, number words in Hindi only."""
    spans: list[tuple[int, int]] = []
    before, open_span = "", False
    for m in WORD_RE.finditer(text):
        word = fold(m.group())
        joined = open_span and not text[spans[-1][1]:m.start()].strip(" -")
        number = (any(c.isdigit() for c in word) or word in NUMBERS_FOLDED or re.sub("(वीं|वां|वें)$", "", word) in NUMBERS_FOLDED
                  or before in YEAR_WORDS or (joined and word in AFTER_FOLDED))
        if number and joined:
            spans[-1] = (spans[-1][0], m.end())
        elif number:
            spans.append((m.start(), m.end()))
        open_span, before = number, m.group()
    return spans


def mark(text: str, names: list[str]) -> str:
    """Put {…?} around every number, and around every name Evon pointed at. No other character changes."""
    spans = number_spans(text)
    for name in sorted(names, key=len, reverse=True):
        for m in re.finditer(rf"(?<![\w{LETTERS}]){re.escape(name)}(?![\w{LETTERS}])", text):
            if all(m.end() <= a or m.start() >= b for a, b in spans):
                spans.append(m.span())
    for a, b in sorted(spans, reverse=True):
        text = f"{text[:a]}{{{text[a:b]}?}}{text[b:]}"
    return text


ASK_NAMES = """You get lines someone said about their life, in an Indian language. The lines are numbered. Give one item for each line,
also when it has no names. List the names of particular people,
and of particular places or organisations (villages, cities, rivers, schools, shops, temples, companies), so the family can check the spelling.
Copy each name exactly as it is written, same letters. Don't correct or translate it.
Leave out everything that is not the name of one particular person, place or organisation: family words (माँ, चाचा, दादी), jobs (डॉक्टर),
things, food, rooms, animals, days and festivals.
Example: "1. चाचा सुरेश जबलपुर के बाज़ार से आम लाए, डॉक्टर साहब को दिए।
2. रोटी चूल्हे पर बनती थी।"
Answer: {"lines": [{"line": 1, "names": [{"name": "सुरेश", "kind": "person"}, {"name": "जबलपुर", "kind": "place"}]}, {"line": 2, "names": []}]}
"kind" is person, place or organisation. Answer with JSON only."""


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


def check_evon_settings() -> None:
    """Stop before anything is sent if the names can't be looked for."""
    if is_test_run():
        raise ValueError("A test run can't look for names, because Evon is not pretended. Add --no-names.")
    if not os.getenv("LLM_BASE_URL") or not os.getenv("LLM_MODEL"):
        raise ValueError("Set LLM_BASE_URL and LLM_MODEL in your .env file, as in .env.example, or add --no-names.")
    llm_api_key()


def find_names(text: str, usage: dict) -> list[str]:
    """The names Evon points at in one line (with several lines at once it misses more). One that isn't in the text letter for letter is thrown away, so Evon can't add a word."""
    import openai

    llm = openai.OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_api_key(), max_retries=0)
    for attempt in range(1, TRIES + 1):
        wait_turn("Evon")
        try:
            response = llm.chat.completions.create(model=os.environ["LLM_MODEL"], temperature=0, **thinking_off(),
                                                   response_format={"type": "json_object"},
                                                   messages=[{"role": "system", "content": ASK_NAMES}, {"role": "user", "content": f"1. {text}"}])
            usage["calls"] += 1
            usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
            answer = [n for line in json.loads(response.choices[0].message.content or "")["lines"] for n in line["names"]]
            names = {unicodedata.normalize("NFC", str(n["name"])).strip() for n in answer if n["kind"] in ("person", "place", "organisation")}
            return [n for n in names if n and n in text]
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError,
                json.JSONDecodeError, KeyError, TypeError, IndexError, AttributeError) as err:
            if attempt == TRIES:
                raise ValueError(f"Evon did not give a list of names ({err.__class__.__name__}) on all {TRIES} tries. Try again in a "
                                 "minute, or add --no-names. What was done so far is saved.") from None
            time.sleep(RETRY_WAIT_S * attempt)
        except openai.APIStatusError as err:
            hint = " Check that your key is right and has LLM access, or add --no-names." if err.status_code in (401, 403) else ""
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    raise AssertionError("not reached")


# ---------------------------------------------------------------------------
# words.txt: the words the family checks. The program only adds to it, so corrections are never lost
# ---------------------------------------------------------------------------

WORDS_HELP = """# The words of every recording. The page is made from this file.
# {...?} means: listen, then correct the words and take away the { and the ?}.
# Keep the === lines and the [time] at the start of each line. When you are done, save and run the book command again.
"""
TEST_NOTE = "# TEST RUN: these words are made up."
LINE_RE = re.compile(r"\[(\d+):([0-5]\d)\]\s*(.*)")
MARK_RE = re.compile(r"\{([^{}]*)\?\}")
LABELS = {  # words on the page: Hindi for a Hindi book, English for the rest
    "hi-IN": {"check": "पीले शब्द अभी जाँचने हैं: रिकॉर्डिंग सुनकर मिलाएँ।", "play": "यहाँ से सुनें", "unusable": "इस रिकॉर्डिंग के शब्द लिखे नहीं जा सके",
              "unheard": "यहाँ के शब्द समझ नहीं आए", "by": "अपनी आवाज़ में:"},
    "en-IN": {"check": "Words in yellow still need checking: listen and compare.", "play": "Listen from here",
              "unusable": "The words of this recording could not be written down", "unheard": "The words here were not understood",
              "by": "In their own voice:"},
}


def read_words(path: Path) -> dict[str, list[tuple[int, str]]]:
    """{recording: [(seconds, text), ...]}"""
    try:
        rows = path.read_text(encoding="utf-8-sig").splitlines() if path.exists() else []
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} isn't saved as UTF-8 text. Save it again and choose UTF-8.") from None
    words: dict[str, list[tuple[int, str]]] = {}
    lines = None
    for n, row in enumerate(rows, 1):
        row = row.strip()
        if not row or row.startswith("#"):
            continue
        if row.startswith("==="):
            lines = words.setdefault(row.strip("= "), [])
            continue
        m = LINE_RE.fullmatch(row)
        if not m or lines is None:
            raise ValueError(f"{path.name}, row {n} has no [time] at the start: {row[:40]!r}. Put it back, like [00:12], or join it to the row above.")
        if re.search(r"[{}]", MARK_RE.sub("", m[3])):
            raise ValueError(f"{path.name}, row {n}: a {{ or ?}} is left over. Take away both, or put both back.")
        lines.append((int(m[1]) * 60 + int(m[2]), unicodedata.normalize("NFC", m[3])))
    return words


# ---------------------------------------------------------------------------
# The book: recordings in, a page out
# ---------------------------------------------------------------------------


def find_recordings(folder: Path, chapters: int) -> list[tuple[int, Path]]:
    """(question number, file). The name starts with the number: "2.m4a", "2 school.m4a", "2b.m4a"."""
    if not folder.is_dir():
        raise ValueError(f"There is no folder {shown(folder)}. Make it and put the recordings in it, or pass another with --recordings.")
    found = []
    for path in sorted(folder.iterdir(), key=lambda p: p.name.casefold()):
        if path.is_dir() or path.name.startswith(".") or path.name.casefold() in ("desktop.ini", "thumbs.db"):
            continue
        if path.suffix.lower() not in SOUND_FILES:
            raise ValueError(f"{path.name} is not a kind of recording a web page can play. Keep it safe, take it out of the folder, "
                             "and put in a copy saved as M4A, MP3 or WAV.")
        number = re.match(r"\d+", path.name)
        if not number or not 1 <= int(number.group()) <= chapters:
            raise ValueError(f"{path.name} must start with the number of its question, 1 to {chapters}. For example: rename it to 1 {path.name}")
        found.append((int(number.group()), path))
    if not found:
        raise ValueError(f"No recordings in {shown(folder)}. Put one in, named after its question, like 1.m4a.")
    return sorted(found, key=lambda f: f[0])


def digest(path: Path) -> bytes:
    return hashlib.sha256(path.read_bytes()).digest()


def changed(path: Path) -> ValueError:
    return ValueError(f"{path.name} changed while the program was running, so it stopped. Leave the recordings alone and run it again.")


def keep_copy(path: Path, kept: Path, expected: bytes) -> None:
    """Put an identical copy into the book. It gets its real name only after it is checked, so a failed copy leaves nothing behind."""
    if kept.exists():
        return
    new = kept.with_name(kept.name + ".part")
    try:
        shutil.copy2(path, new)
        if digest(new) != expected:
            if digest(path) != expected:
                raise changed(path)
            raise ValueError(f"{path.name} was not copied correctly. Check that the disk isn't full, and run it again.")
        replace_file(new, kept)
    finally:
        new.unlink(missing_ok=True)


def open_saved(out: Path, words_path: Path, heard_path: Path) -> dict:
    """The saved answers of earlier runs. A test run and a real book are never mixed, also when one of the two files is gone."""
    made_up = words_path.exists() and TEST_NOTE.encode() in words_path.read_bytes()
    saved = {"test": made_up or (is_test_run() and not words_path.exists()), "heard": {}, "names": {}}
    if heard_path.exists():
        try:
            saved |= json.loads(heard_path.read_text(encoding="utf-8"))
        except (ValueError, TypeError):
            raise ValueError(f"{shown(heard_path)} is damaged. Delete it and run this again. Your recordings and words.txt are safe.") from None
    if (saved["test"] or made_up) and not is_test_run():
        raise ValueError(f"{shown(out)} came from a test run, so its words are not real. Pass another --out.")
    if is_test_run() and not saved["test"]:
        raise ValueError(f"{shown(out)} holds a real book. Give the test its own folder, for example --out out/test.")
    return saved


def make_book(args) -> None:
    family = read_family(args.family, args.recordings)
    recordings = find_recordings(args.recordings, len(family["chapters"]))
    labels = LABELS.get(family["language"], LABELS["en-IN"])
    copies, words_path, heard_path = args.out / "book" / "recordings", args.out / "words.txt", args.out / "heard.json"
    if copies.resolve() == args.recordings.resolve():
        raise ValueError("That is the book's own copy of the recordings. Pass the folder with your originals.")

    # Everything is checked before anything is sent.
    saved = open_saved(args.out, words_path, heard_path)
    words = read_words(words_path)
    if gone := [name for name in words if name not in {p.name for _, p in recordings}]:
        raise ValueError(f"{gone[0]} is in words.txt but not in {shown(args.recordings)}. Put the recording back, or, to take the story "
                         "out of the book, delete its part of words.txt.")
    digests = {path: digest(path) for _, path in recordings}
    for path, expected in digests.items():
        if (copies / path.name).exists() and digest(copies / path.name) != expected:
            raise ValueError(f"The book already has a different recording called {path.name}. Nothing was replaced. "
                             f"Give the new one another name, such as {path.stem}b{path.suffix}")
    new = [(n, path, read_sound(path)) for n, path in recordings if path.name not in words]
    key = ""
    if new:
        key = TimbreClient().api_key  # the same key for every service; this also checks it
        if args.names:
            check_evon_settings()

    sent, usage, unusable = 0.0, {"calls": 0, "tokens": 0}, 0
    copies.mkdir(parents=True, exist_ok=True)
    save_heard(heard_path, saved)
    for number, path, sound in new:
        keep_copy(path, copies / path.name, digests[path])  # first, so these words can only belong to this recording
        pieces, problem = find_lines(sound)
        texts, names = [], []
        for n, (start, end) in enumerate(pieces, 1):
            piece = sound[round(start * RATE):round(end * RATE)]
            spoken = fingerprint(STT_MODEL, family["language"], piece.tobytes())
            if spoken not in saved["heard"]:
                saved["heard"][spoken] = transcribe(f"{number}-{n:03d}.wav", piece, family["language"], key)
                sent += len(piece) / RATE
                save_heard(heard_path, saved)
            text = saved["heard"][spoken]
            if text and args.names:
                asked = fingerprint(os.environ["LLM_MODEL"], ASK_NAMES, text)
                if asked not in saved["names"]:
                    saved["names"][asked] = find_names(text, usage)
                    save_heard(heard_path, saved)
                names += saved["names"][asked]
            texts.append(text)
            if n % 10 == 0:
                print(f"    {path.name}: {n} of {len(pieces)} lines", flush=True)
        if pieces and not any(texts):
            problem = "Prisma heard no words in it"
        if problem:
            rows, unusable = [(0, f"{{{labels['unusable']}?}}")], unusable + 1
            print(f"  {path.name:<22} {clock(len(sound) / RATE)}  NO WORDS: {problem}. Listen to it yourself.")
        else:
            rows = [(start, mark(text, names) if text else f"{{{labels['unheard']}?}}") for (start, _), text in zip(pieces, texts)]
            print(f"  {path.name:<22} {clock(len(sound) / RATE)}  {len(rows)} line(s), {sum(len(MARK_RE.findall(t)) for _, t in rows)} to check")
        if digest(path) != digests[path]:
            raise changed(path)
        # Only added to: the family's corrections stay as they are.
        old = words_path.read_bytes() if words_path.exists() else (WORDS_HELP + (f"{TEST_NOTE}\n" if is_test_run() else "")).encode("utf-8")
        section = f"\n=== {path.name} ===\n" + "".join(f"[{clock(at)}] {text}\n" for at, text in rows)
        write_whole(words_path, old + (b"" if old.endswith(b"\n") else b"\n") + section.encode("utf-8"))

    for path, expected in digests.items():
        keep_copy(path, copies / path.name, expected)
    words = read_words(words_path)
    page = args.out / "book" / "index.html"
    page.write_text(make_page(family, recordings, words, labels), encoding="utf-8")
    left = sum(len(MARK_RE.findall(text)) for lines in words.values() for _, text in lines)
    missing = [str(n) for n in range(1, len(family["chapters"]) + 1) if n not in {r[0] for r in recordings}]
    if missing:
        print(f"  No recording yet for question {', '.join(missing)}. The page leaves it out.")
    print(f"Saved {len(recordings)} recording(s) to {shown(page)}. Still to check in words.txt: {left}."
          + (f" Not written down: {unusable}." if unusable else "") + f"\nPrisma audio: {sent:.1f} s. Evon: {usage['calls']} call(s), {usage['tokens']} tokens.")


def make_page(family: dict, recordings: list, words: dict, labels: dict) -> str:
    """One plain page with no links to the internet. Every piece of text is escaped."""
    esc = lambda text: html.escape(str(text))  # noqa: E731
    show = lambda text: MARK_RE.sub(r'<mark class="check">\1</mark>', esc(text))  # noqa: E731
    parts, last = [], 0
    for number, path in recordings:
        chapter = family["chapters"][number - 1]
        if number != last:
            parts.append(f"<h2>{esc(chapter['title'])}</h2>\n<p class=\"question\">{esc(TAG_RE.sub('', chapter['question']))}</p>")
        last = number
        lines = "\n".join(f'<div class="line"><button data-at="{at}" title="{esc(labels["play"])}">▶ {clock(at)}</button><span class="words">{show(text)}</span></div>'
                          for at, text in words.get(path.name, []))
        parts.append(f'<section class="story"><audio controls preload="metadata" src="recordings/{quote(path.name)}"></audio>\n{lines}</section>')
    marks = any(MARK_RE.search(text) for lines in words.values() for _, text in lines)
    page = Template((HERE / "page_template.html").read_text(encoding="utf-8"))
    return page.substitute(lang=family["language"][:2], title=esc(family["title"]), by=esc(labels["by"]), elder=esc(family["elder"]),
                           note=f'<p class="note"><mark class="check">{esc(labels["check"])}</mark></p>\n' if marks else "", chapters="\n".join(parts))


# ---------------------------------------------------------------------------
# The practice recordings, voiced by Timbre 3, so no real person's voice is in this folder
# ---------------------------------------------------------------------------


def make_sample(args) -> None:
    import av

    keep_sample(args.out, HERE / "sample_recordings", args.force)
    script = json.loads(args.script.read_text(encoding="utf-8"))
    if there := [r["file"] for r in script["recordings"] if (args.out / r["file"]).exists() and (is_test_run() or not args.force)]:
        raise ValueError(f"{there[0]} is already in {shown(args.out)}, so nothing was made. Pass --out with a new folder name.")
    rate, rng, chars, client = AUDIO["sample_rate"], np.random.default_rng(85), 0, TimbreClient()
    args.out.mkdir(parents=True, exist_ok=True)
    for recording in script["recordings"]:
        parts = [np.zeros(rate)]
        for line in recording["lines"]:
            check_tags(line["text"])
            data = client.synthesize(line["text"], voice=script["voice"], language=script["language"], speed=script["speed"], audio_config=AUDIO)
            with wave.open(io.BytesIO(data)) as w:
                parts += [np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float), np.zeros(round(line["pause"] * rate))]
            chars += len(line["text"])
        sound = np.concatenate(parts)
        noise = np.convolve(rng.normal(0, 1, len(sound)), np.ones(24) / 24, mode="same")  # a room, or a fan next to the phone
        sound = sound * recording.get("volume", 1) + noise / noise.std() * recording.get("noise", 15)
        path = args.out / recording["file"]
        with av.open(str(path), "w") as f:  # M4A, as most phones record
            stream = f.add_stream("aac", rate=rate, layout="mono", bit_rate=64000)
            frame = av.AudioFrame.from_ndarray(np.clip(sound, -32768, 32767).astype(np.int16)[None], format="s16", layout="mono")
            frame.sample_rate = rate
            for packet in [*stream.encode(frame), *stream.encode(None)]:
                f.mux(packet)
        print(f"  {path.name:<22} {clock(len(sound) / rate)}")
    print(f"Saved {len(script['recordings'])} recordings to {shown(args.out)}. Characters: {chars}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    q = sub.add_parser("questions", help="voice the questions with Timbre 3")
    q.add_argument("--family", type=Path, default=HERE / "family.json", help="who is speaking, and the questions")
    q.add_argument("--out", type=Path, default=HERE / "out" / "questions", help="folder for the spoken questions")
    b = sub.add_parser("book", help="write down new recordings and make the page")
    b.add_argument("--family", type=Path, default=HERE / "family.json", help="who is speaking, and the questions")
    b.add_argument("--recordings", type=Path, default=HERE / "sample_recordings", help="folder with the recordings")
    b.add_argument("--out", type=Path, default=HERE / "out", help="folder for words.txt and the book")
    b.add_argument("--names", action=argparse.BooleanOptionalAction, default=True, help="--no-names: don't ask Evon to point at names")
    m = sub.add_parser("make-sample", help="voice the practice recordings with Timbre 3")
    m.add_argument("--script", type=Path, default=HERE / "sample_script.json", help="what the made-up grandmother says")
    m.add_argument("--out", type=Path, default=HERE / "sample_recordings", help="folder for the practice recordings")
    m.add_argument("--force", action="store_true", help="replace the practice recordings that come with this cookbook")
    args = parser.parse_args()
    {"questions": make_questions, "book": make_book, "make-sample": make_sample}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
