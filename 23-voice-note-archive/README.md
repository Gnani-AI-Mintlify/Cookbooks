# Searchable voice-note archive

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn the voice notes from a WhatsApp group into a written archive you can search by any word, whatever language each note was spoken in.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the six sample voice notes played back to back (Hindi, Tamil, Kannada, Marathi, Bengali, and a Hindi-English weekly update, 57 seconds). This cookbook writes them all down and lets you search them.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹0.63 to run the sample (six voice notes, 70.3 seconds of audio) |
| **Difficulty** | Intermediate. The sample is easy to run. Your own chats mean exporting them from your phone and editing a small settings file. |
| **Language of the sample** | Five languages: Hindi, Tamil, Kannada, Marathi and Bengali, each in its own script, with English words mixed in. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the sample. For your own group: a WhatsApp chat exported **with its voice notes** ([how](#index-your-own-whatsapp-chat)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Use the archive in your own tools](#use-the-archive-in-your-own-tools)
9. [Prisma and Evon tips for voice-note archives](#prisma-and-evon-tips-for-voice-note-archives)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Privacy](#privacy)
14. [Cost](#cost)
15. [Next steps](#next-steps)

## What this does, in plain words

Teams that run on voice notes, like field sales, site supervisors and delivery crews, can never find last week's note once the group fills up. This program fixes that.

**You give it one folder:**

| What | What's in it | Example |
|---|---|---|
| **A WhatsApp chat export** | The chat text (`_chat.txt`) and one audio file per voice note, exactly as WhatsApp exports them. | `sample_export/` (the sample) or `my_export/` (your own) |
| **A small settings file** (optional) | The group's name, the languages to listen for, what the notes are about, and the names that must be spelled right. | [archive.json](archive.json) |

**For each voice note it:**

1. **Finds out who sent it and when**, from the chat text.
2. **Writes down what was said.** It sends the audio to Gnani's speech-to-text service (called **Prisma**), which works out the language by itself. Notes longer than 30 seconds go to **Prisma Batch**, the version of Prisma made for longer recordings.
3. **Adds a summary** (you can skip this). It asks **Evon**, Gnani's AI writing model, for a one-line English summary, a few English keywords, and a copy of the note in Latin letters (the way people type Hindi or Tamil on WhatsApp).
4. **Saves everything** in a small database file on your computer.

Then you **search with one word**, like `GST`, `payment`, `स्टॉक` or a shop name, and it lists every note that mentions it, in any language.

**You get:**

| You get | What it is |
|---|---|
| **archive.db** | The database. It is a **SQLite** file: one ordinary file that holds a searchable table, with no server to set up. |
| **archive.md** | A plain text list of every note by day, with who sent it, its language, its words and a link to the audio. |
| **The `search` command** | Type a word, get every matching note with the sender, time and the words around your search word. Searching is free. |

## Which languages does this work with?

**Why five languages in the sample?** A real field team in India often speaks several languages in one group. So the sample is a made-up week in the field team of a goods distributor: five reps and the owner, each speaking their own language, with English trade words (order, payment, GST) mixed in, the way people really talk. It shows that one archive and one search can cover all of them.

**What was tested.** The six sample notes were indexed for real, and Prisma detected all six languages correctly:

| Language spoken | Code Prisma returns | Tested? |
|---|---|---|
| **Hindi** (two notes, one a 30-second update with many English words) | `hi-IN` | **Yes** |
| **Tamil** | `ta-IN` | **Yes** |
| **Kannada** | `kn-IN` | **Yes** |
| **Marathi** | `mr-IN` | **Yes** |
| **Bengali** | `bn-IN` | **Yes** |
| **Gujarati, Malayalam, Punjabi, Telugu, English** | `gu-IN`, `ml-IN`, `pa-IN`, `te-IN`, `en-IN` | **Not tested** with this cookbook. Prisma's automatic detection (`indic-auto`) listens for these too, so they should work. Try a few of your own notes first. |

**How the words are written down.** Each note is written in its own script (Hindi in देवनागरी, Tamil in தமிழ், and so on). English words that people say inside a sentence, like `payment`, `GST` or `UPI`, are kept in English letters. That is why one search for `payment` finds notes in every script. Names in your keyterms list (like `Annapoorna Stores`) also come back in English letters ([how](#describe-your-group)).

**How searching across scripts works:**

| You search for | It finds | Cost |
|---|---|---|
| **An English word or name** (`payment`, `annapoorna`) | Notes that say it, in any language, plus notes whose English summary or Latin-letter copy has it | Free |
| **A word in one script** (`स्टॉक`) | Notes that have that word in the same script | Free |
| **A word in one script, with `--translate`** (`ट्रक`) | Also notes in other scripts, because Evon turns your word into English and Latin letters first. In the sample, a Hindi word found the Kannada note. | One small Evon request |

**If you remake the sample notes** with [make_sample_export.py](make_sample_export.py), the text is read aloud by Gnani's voices. Write each language in its own script (the sample was tested this way). Hindi typed in English letters ("payment kal aayega") is **not recommended and not tested**, because the voice may read it like English. The sample keeps a few English words in English letters inside Hindi, Tamil or Bengali sentences, and that worked.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [voice_note_archive.py](voice_note_archive.py) | **The program itself.** You run this. It has two commands: `index` (add notes) and `search` (find notes). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [archive.json](archive.json) | **The settings for Prisma:** the group's name, languages, what the notes are about, and the names it should spell right. | Yes, for your own group ([how](#describe-your-group)) |
| `sample_export/` | **The sample WhatsApp export:** `_chat.txt` and six `.opus` voice notes. A made-up week in the field team of a goods distributor, in five languages. No real person's voice is in it. | No |
| [make_sample_export.py](make_sample_export.py) | A helper that made the sample export, using Gnani's text-to-speech voices. You don't need it for your own chats. | No |
| [sample_notes.json](sample_notes.json) | The words, senders, times and voices of the sample notes. Only used by `make_sample_export.py`. | Only to make a different sample ([how](#change-the-sample-notes)) |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | The six sample voice notes as one MP3, so you can hear them. | No |
| `out/` | Appears after your first run. `archive.db` and `archive.md` are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

For the summaries and for searching across scripts, your key also needs **Evon access** (LLM access). Without it you can still transcribe and search: add `--no-llm` to the `index` command.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`23-voice-note-archive`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

**Only for your own chats (not for the sample):** a WhatsApp chat exported with its voice notes. See [Index your own WhatsApp chat](#index-your-own-whatsapp-chat).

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

No quotes and no spaces. **Leave the other lines** (the ones starting with `LLM_`) as they are: they tell the program to use Evon with the same key. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

**Where to type this:** the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder and run [Step 1b](#step-1-make-a-private-python-space) first.

This runs the program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It builds a test archive called `out/test_archive.db`.

**4a. Index the sample notes into a test archive:**

**Windows:**

```powershell
python dry_run.py voice_note_archive.py index --no-llm --poll 0 --db out/test_archive.db
```

**Mac:**

```bash
python3 dry_run.py voice_note_archive.py index --no-llm --poll 0 --db out/test_archive.db
```

| Part of the command | Why it's there |
|---|---|
| `--no-llm` | Skips Evon. The free test can only pretend to be Prisma, not Evon, so without this the Evon part would be real and would cost a little. |
| `--poll 0` | Stops it from waiting 10 seconds between checks on the long note, since the pretend service finishes at once. |
| `--db out/test_archive.db` | Keeps the test archive separate from the real one. |

**You should see** one line per voice note, then a total:

```text
  6 voice notes in sample_export, 6 matched to a sender in the chat text
  Ramesh Yadav     hi-IN    9.0 s  REST   यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  Selvi Murugan    hi-IN    6.6 s  REST   यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  ...
  Vikram Malhotra  ?       30.2 s  Batch  Good morning. Rohit, payment API का status बताओ।
Indexed 6 notes (0 already there, 6 in all) into out\test_archive.db and archive.md. Prisma audio: 70.3 s. Evon: 0 calls, 0 tokens.
[dry run] 9 request(s), 0 billable characters
```

(On a Mac the path shows as `out/test_archive.db`.)

Every note says the same made-up sentence ("this is a sample dry-run transcript"), and the long note gets a made-up English and Hindi meeting line. That's expected: the pretend service doesn't really listen. The test only checks that everything on your computer is set up right. `Prisma audio: 70.3 s` tells you how much audio a real run would send.

**4b. Try a search on the test archive.** Searching never costs anything:

**Windows:**

```powershell
python dry_run.py voice_note_archive.py search payment --db out/test_archive.db
```

**Mac:**

```bash
python3 dry_run.py voice_note_archive.py search payment --db out/test_archive.db
```

**You should see:**

```text
1 note(s) match 'payment':
  2026-11-20 18:30  Vikram Malhotra  ?        30 s  00000007-AUDIO-2026-11-20-18-30-12.opus
    …Rohit, [payment] API का status बताओ। PR rais…
[dry run] 0 request(s), 0 billable characters
```

When you're done testing, you can delete the `out` folder so the test archive doesn't mix with the real one.

### Step 5: Index the voice notes for real

**Where to type this:** the same terminal as before, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python voice_note_archive.py index
```

**Mac:**

```bash
python3 voice_note_archive.py index
```

This takes about 30 seconds and costs about ₹0.63. **You should see** one line per note: who sent it, the language Prisma detected, its length, how it was sent (`REST` for notes up to 30 seconds, `Batch` for longer ones) and the start of its words. From a real run:

```text
  6 voice notes in sample_export, 6 matched to a sender in the chat text
  Ramesh Yadav     hi-IN    9.0 s  REST   गुप्ता General Store से order मिल गया है: बीस ca
  Selvi Murugan    ta-IN    6.6 s  REST   Annapoorna Stores-ல போன மாசம் பதினெட்டாயிரத்தி ஐ
  Manjunath Gowda  kn-IN    7.2 s  REST   Hosur Road ನಲ್ಲಿ ನಮ್ಮ ಟ್ರಕ್ ಟ್ರಾಫಿಕ್‌ನಲ್ಲಿ ಸಿಕ್ಕ
  Sunita Patil     mr-IN    7.8 s  REST   वाशी मार्केटमध्ये Surf Excel चा स्टॉक संपला आहे,
  Arijit Sen       bn-IN    9.5 s  REST   শিলিগুড়ির দোকানগুলোতে নতুন schemeটা ভালো চলছে।
  Vikram Malhotra  hi-IN   30.2 s  Batch  सबको नमस्ते। इस हफ्ते का quick update: पहली बात,
Indexed 6 notes (0 already there, 6 in all) into out/archive.db and archive.md. Prisma audio: 70.3 s. Evon: 12 calls, 4226 tokens.
```

Prisma detected all six languages correctly. **If you run `index` again**, it prints `Indexed 0 notes (6 already there, 6 in all)` and costs nothing, because it remembers every note it has already done.

> **No Evon access on your key?** Add `--no-llm` to the end of the command. You can add the summaries later ([how](#add-summaries-later)).

### Step 6: Search the archive

**Where to type this:** the same terminal, with `(.venv)` at the start of the line.

Put the word you're looking for after `search`. A plain search makes no requests to Gnani, so it's **free**:

**Windows:**

```powershell
python voice_note_archive.py search annapoorna
```

**Mac:**

```bash
python3 voice_note_archive.py search annapoorna
```

**You should see:**

```text
2 note(s) match 'annapoorna':
  2026-11-18 11:02  Selvi Murugan    ta-IN     7 s  00000003-AUDIO-2026-11-18-11-02-17.opus
    Annapoorna Stores owes Rs. 18,500 from last month, payment promised on Monday.
    [Annapoorna] Stores-ல போன மாசம் பதினெட்டாயிர…
  2026-11-20 18:30  Vikram Malhotra  hi-IN    30 s  00000007-AUDIO-2026-11-20-18-30-12.opus
    Pending payment list due Friday, ten carton discount ends month end, GST invoice system, Manjunath talk Monday.
    …ye, khaas karke [Annapoorna] stores wala aat…
```

**How to read a match:**

| Line | What it shows |
|---|---|
| First line | When it was sent, who sent it, its language, its length and its audio file name |
| Second line | Evon's English summary (only if you didn't use `--no-llm`) |
| Third line | The matching words, with your search word in `[square brackets]` |

The Tamil note matched on its own words. The Hindi one matched on its Latin-letter copy.

**Search rules:**

| Rule | Example |
|---|---|
| A search word needs **at least 3 letters**. | `GST` works, `TV` doesn't |
| **Several words:** a note must contain all of them. | `search payment friday` |
| **Words with spaces:** put them in quotes. | `search "Hosur Road"` |
| Capital letters don't matter for English letters. | `annapoorna` finds `Annapoorna` |

### Step 7: Search across languages

**Where to type this:** the same terminal, with `(.venv)` at the start of the line.

Add `--translate` and Evon also turns your search word into English and Latin letters, so a word typed in one script finds notes in another. That is one small Evon request per search (about 120 tokens):

**Windows:**

```powershell
python voice_note_archive.py search "ट्रक" --translate
```

**Mac:**

```bash
python3 voice_note_archive.py search "ट्रक" --translate
```

**You should see:**

```text
  Also searching: 'truck', 'truck'
2 note(s) match 'ट्रक':
  2026-11-19 08:40  Manjunath Gowda  kn-IN     7 s  00000004-AUDIO-2026-11-19-08-40-55.opus
    Truck stuck on Hosur Road, Malleshwaram delivery tomorrow morning.
    Hosur Road nalli namma [truck] traffic nalli…
  2026-11-20 18:30  Vikram Malhotra  hi-IN    30 s  00000007-AUDIO-2026-11-20-18-30-12.opus
    Pending payment list due Friday, ten carton discount ends month end, GST invoice system, Manjunath talk Monday.
    …थ होसुर road वाले [truck] के लिए Monday को म…
Evon: 1 call, 120 tokens
```

A Hindi search word found the Kannada note.

> **Windows:** if the Hindi letters look like boxes or question marks in the terminal, the search still works. The terminal's font just can't draw them. Search for an English word, or open `archive.md` instead.

### Step 8: Read the whole archive

Open the `out` folder and open **archive.md** in any text editor (Notepad, TextEdit, VS Code).

| What's in it | Details |
|---|---|
| **One heading per day** | Notes are listed in the order they were sent. |
| **One entry per note** | The time, sender, language, length, Evon's summary and keywords, the full words, and a link to the audio file. |

In VS Code, press **Ctrl + Shift + V** (Windows) or **Cmd + Shift + V** (Mac) to see it formatted, then click a link to play that note.

`archive.db` is the database itself. You don't need to open it, but you can ([how](#use-the-archive-in-your-own-tools)).

### Step 9 (optional): Rebuild the sample export

You only need this if you change [sample_notes.json](sample_notes.json) and want new sample voice notes. It reads each note aloud with Gnani's text-to-speech voices (the service is called **Timbre 3**), saves them as `.opus` files like real WhatsApp notes, and writes a matching `_chat.txt`.

**Where to type this:** the same terminal, with `(.venv)` at the start of the line.

**9a. Test it for free first.** This writes empty test files to `out/test_export`, so your real `sample_export` folder is not touched:

**Windows:**

```powershell
python dry_run.py make_sample_export.py --out out/test_export
```

**Mac:**

```bash
python3 dry_run.py make_sample_export.py --out out/test_export
```

**You should see:**

```text
  00000001-AUDIO-2026-11-18-09-14-03.opus  Ramesh Yadav     hi-IN    0.0 KB
  00000003-AUDIO-2026-11-18-11-02-17.opus  Selvi Murugan    ta-IN    0.0 KB
  ...
  00000007-AUDIO-2026-11-20-18-30-12.opus  Vikram Malhotra  hi-IN    0.0 KB
Saved a 8-message export to out\test_export. Billable characters: 1007
[dry run] 6 request(s), 1007 billable characters
```

The files are `0.0 KB` because nothing was really spoken. That's expected.

**9b. Make it for real, in a new folder.** This costs 1,007 characters, about ₹1.81:

**Windows:**

```powershell
python make_sample_export.py --out out/my_export
```

**Mac:**

```bash
python3 make_sample_export.py --out out/my_export
```

It prints the same kind of lines, with the real size of each note.

**9c. Index the new notes into their own archive:**

**Windows:**

```powershell
python voice_note_archive.py index --export out/my_export --db out/my_archive.db
```

**Mac:**

```bash
python3 voice_note_archive.py index --export out/my_export --db out/my_archive.db
```

Pass the same `--db out/my_archive.db` to `search`.

> **The program keeps `sample_export` safe.** If you leave out `--out`, it stops before sending anything and says `sample_export is the sample that comes with this cookbook, so it was not replaced`. To really replace the sample, add `--force`.

## Make it your own

### Index your own WhatsApp chat

1. **Tell the group first.** Everyone should know their voice notes are being written down (see [Privacy](#privacy)).
2. **Export the chat with its voice notes.** In WhatsApp, open the chat and tap its name at the top. Then:

   | Phone | Tap |
   |---|---|
   | **iPhone** | **Export chat**, then **Attach media** |
   | **Android** | **⋮ > More > Export chat > Include media** |

3. **Unzip it into a folder** inside this cookbook folder, for example `my_export`. It should have a `_chat.txt` (or `WhatsApp Chat ... .txt`) file and the voice notes in it.
4. **Describe your group** in a copy of [archive.json](archive.json), saved as `my_group.json` ([how](#describe-your-group)).
5. **Test it for free** (same terminal, with `(.venv)` at the start of the line):

   **Windows:**

   ```powershell
   python dry_run.py voice_note_archive.py index --export my_export --context my_group.json --no-llm --poll 0 --db out/test_my_group.db
   ```

   **Mac:**

   ```bash
   python3 dry_run.py voice_note_archive.py index --export my_export --context my_group.json --no-llm --poll 0 --db out/test_my_group.db
   ```

   The first line tells you how many voice notes it found and how many it matched to a sender. The `Prisma audio` number at the end tells you how much audio a real run will send ([cost](#cost)).

6. **Run it for real:**

   **Windows:**

   ```powershell
   python voice_note_archive.py index --export my_export --context my_group.json --db out/my_group.db
   ```

   **Mac:**

   ```bash
   python3 voice_note_archive.py index --export my_export --context my_group.json --db out/my_group.db
   ```

   `--db` gives your group its own archive, apart from the sample's. Add the same `--db out/my_group.db` when you search ([how](#use-a-different-archive-file)).

**What the export folder can contain:**

| Thing | Rule |
|---|---|
| **Audio types** | `.aac`, `.amr`, `.flac`, `.m4a`, `.mp3`, `.mp4`, `.ogg`, `.opus`, `.wav` and `.webm`. Other files (photos, stickers) are ignored. |
| **The chat text** | A file called `_chat.txt`, or one whose name starts with `WhatsApp Chat` and ends in `.txt`. Leave it exactly as WhatsApp made it. |
| **A voice note not in the chat text** | Still indexed, with the file's date and no sender. |
| **Dates** | Read day first, as Indian phones write them (`18/11/26`). If your phone writes the month first (`11/18/26`), add `--month-first` to the `index` command. |

**Next week:** export the same chat again, unzip it over the same folder, and run the same command. Only new notes are sent to Prisma and Evon, so you only pay for those. Each note is saved as soon as Prisma has written it out, before Evon is asked, so if a run stops halfway, you keep what you already paid for.

#### What the chat text looks like (you don't edit it)

The program reads the lines that attach a voice note and skips everything else. Both phone formats work. The left side is what a line in `_chat.txt` looks like. The right side (after `->`) is an explanation and is **not** part of the file.

```text
[18/11/26, 9:14:03 AM] Ramesh Yadav: <attached: 00000001-AUDIO-2026-11-18-09-14-03.opus>   -> iPhone: voice note, sender and time read
[18/11/26, 9:20:41 AM] Vikram Malhotra: 👍                                                  -> a text message: skipped
18/11/26, 9:14 am - Ramesh Yadav: PTT-20261118-WA0001.opus (file attached)                  -> Android: voice note, sender and time read
```

If the first line of a run says `0 matched to a sender`, the chat text was not found or its lines look different. The notes are still indexed, just without a sender.

### Describe your group

Open [archive.json](archive.json) in any text editor. The left side is exactly what's in the file. The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "chat": "Balaji Distributors Field Team",       -> the group's name
  "language_code": "indic-auto",                  -> work out the language of each note
  "format": "codemix",                            -> keep English words in English letters
  "topic": "Voice notes from the field ...",      -> one sentence about what the notes are about
  "keyterms": ["Parle-G", "Aashirvaad", ...]      -> names to spell the same way in every note
}
```

| Field | What it means | Must you fill it in? |
|---|---|---|
| `chat` | The group's name. Evon sees it, and it is saved with each note. | No. If you leave it out, the export folder's name is used. |
| `language_code` | Which languages to listen for. `indic-auto` means "work it out for each note", from Hindi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Punjabi, Tamil, Telugu and English. If everyone speaks one or two languages, you can name them instead, like `hi-IN,en-IN` (not tested with this cookbook). | No. Leaving it out means `indic-auto`. |
| `format` | How Prisma writes the words. `codemix` keeps English words in English letters inside any language, like `payment Friday तक UPI से`. That is what lets one search for `payment` or `GST` find notes in every script. **Keep it.** | No. Leaving it out means `codemix`. |
| `topic` | One sentence about what the notes are about. It helps Prisma with trade words like scheme, carton and cheque. | No, but it helps. |
| `keyterms` | The names your team says every day, like brands, shops and places. Prisma then spells them the same way in every language, so one search finds them all. | No, but it is the cheapest way to make names searchable. |

**Rules for the file:** keep the curly brackets, the quotes around every name and value, the commas between lines (but not after the last line), and the square brackets around the `keyterms` list.

#### A blank template to start from

Copy this into a new file called `my_group.json`, then replace each part with your own group's details:

```json
{
  "chat": "Sharma Construction Site Team",
  "language_code": "indic-auto",
  "format": "codemix",
  "topic": "Voice notes from site supervisors: cement and steel deliveries, labour attendance, daily progress and safety issues.",
  "keyterms": ["UltraTech", "TMT", "Wakad", "Hinjewadi", "Block C"]
}
```

### Add summaries later

If you indexed with `--no-llm`, run `index` again without it. Only the saved words go to Evon; no audio is sent to Prisma again:

**Windows:**

```powershell
python voice_note_archive.py index
```

**Mac:**

```bash
python3 voice_note_archive.py index
```

If you ever change the Evon instructions inside the program, `--redo-llm` asks Evon again for every saved note, also without Prisma.

### Use a different archive file

`--db` picks where the archive is saved. **Use one per group**, and pass the same `--db` to `search`.

**Index into its own file:**

**Windows:**

```powershell
python voice_note_archive.py index --export my_export --context my_group.json --db out/my_group.db
```

**Mac:**

```bash
python3 voice_note_archive.py index --export my_export --context my_group.json --db out/my_group.db
```

**Search that file:**

**Windows:**

```powershell
python voice_note_archive.py search payment --db out/my_group.db
```

**Mac:**

```bash
python3 voice_note_archive.py search payment --db out/my_group.db
```

`archive.md` is always saved next to the `.db` file. `--limit 20` shows up to 20 search results instead of 10.

### Change the sample notes

Open [sample_notes.json](sample_notes.json). Each entry in `messages` is one chat message. The left side is a real entry from the file. The right side (after `->`) is an explanation and is **not** part of the file.

```text
{"at": "2026-11-18 09:14:03",        -> when it was sent
 "sender": "Ramesh Yadav",           -> the person's name in the chat
 "voice": "Yashraj",                 -> which voice reads it aloud
 "language": "hi-IN",                -> the language code
 "text": "गुप्ता जनरल स्टोर से order मिल गया है। ..."}   -> what is said
{"at": "2026-11-18 09:20:41", "sender": "Vikram Malhotra", "text": "👍"}   -> no voice: a text message, not spoken
```

| Field | What it means | Rules |
|---|---|---|
| `at` | When it was sent | `YYYY-MM-DD HH:MM:SS`, like `2026-11-18 09:14:03` |
| `sender` | The person's name in the chat | Any name |
| `voice` | Which voice reads it | One of [the 13 voices](#the-13-voices). Leave `voice` out for a plain text message (like the `👍`), which is written to the chat but not spoken. |
| `language` | The language code | `hi-IN` Hindi, `ta-IN` Tamil, `kn-IN` Kannada, `mr-IN` Marathi, `bn-IN` Bengali (all tested). Others are not tested. |
| `text` | What is said | Write each language in its own script. You can add [audio tags](#audio-tags) like `<sigh>`. |

The `chat` line at the top of the file is the group's name, written into the first line of `_chat.txt`. Then follow [Step 9](#step-9-optional-rebuild-the-sample-export).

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own text before you pick one.

#### Audio tags

Put a tag in angle brackets where the way of speaking should change, like `<sigh>` at the start of the Kannada sample note. The effect lasts until the next tag or the end of the text. Tags count as characters you pay for, angle brackets included.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

If you make a typo like `<sighs>`, the program stops and tells you **before anything is charged**.

## Use the archive in your own tools

`archive.db` is a normal SQLite file. Open it in the free [DB Browser for SQLite](https://sqlitebrowser.org), Datasette, or any programming language with SQLite, and ask it questions directly:

```sql
SELECT sent_at, sender, language, summary FROM notes
WHERE id IN (SELECT rowid FROM notes_fts WHERE notes_fts MATCH '"payment"')
ORDER BY sent_at DESC;
```

`archive.md` links every entry to its audio file, so you can read the week and play any note in one click.

## Prisma and Evon tips for voice-note archives

- **Use `indic-auto`** when a group mixes languages. If everyone speaks one or two languages, you can give those codes instead (`hi-IN,en-IN`).
- **Fill `keyterms`** with your shop, brand, product and place names. It is the cheapest way to make names searchable across languages, because Prisma then writes them the same way in every note.
- **Search amounts by a nearby word.** Prisma writes spoken numbers in the note's own words or digits depending on the language, for example `अठारह हज़ार पाँच सौ` in Hindi. Search for the shop or `payment`, not the figure.
- **Evon's summary is for finding a note, not for quoting it.** Before you act on an amount, a date or a name, read the words or play the note.
- **Busy services are handled for you.** Prisma and Evon each take about one request a second per key. The program spaces its Prisma requests, waits and retries when Evon is busy, and stops with a clear message if the key's daily Evon allowance is used up. Run `index` again later and it carries on where it stopped.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `'requests'`, `'openai'` or `'mutagen'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: File not found: ...` | A file or folder name in your command is misspelled. | Check the spelling, and that the folder is inside this cookbook folder. |
| `Error: No voice notes in my_export. Export the chat with media, unzip it and point --export at it.` | The folder has no audio files. | Export the chat again with **Attach media** / **Include media**, and unzip it. |
| `6 voice notes in my_export, 0 matched to a sender in the chat text` | The program couldn't find `_chat.txt`, or couldn't read its lines. | Check `_chat.txt` is in the same folder as the notes, and that you didn't edit it ([what it looks like](#what-the-chat-text-looks-like-you-dont-edit-it)). The notes are still indexed, just without a sender. |
| `Error: month must be in 1..12` | Your phone writes dates month first. | Add `--month-first` to the `index` command. |
| `Error: note.opus: not an audio file mutagen can read.` | A file has an audio name but isn't readable audio. | Delete that file from the export folder, or export the chat again. |
| `Error: Expecting ',' delimiter` or `Expecting property name` | A comma or quote is missing or extra in `my_group.json` or `sample_notes.json`. | Compare it with the [blank template](#a-blank-template-to-start-from). No comma after the last line. |
| `Error: Missing field 'messages' in an input file.` (Step 9) | A field name in `sample_notes.json` is missing or misspelled. | Check the field names against [the table](#change-the-sample-notes). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The Evon lines are missing from `.env`. | Copy the `LLM_` lines from [.env.example](.env.example) into `.env`, or add `--no-llm`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points to another AI provider, which needs its own key. | Put that provider's key after `LLM_API_KEY=`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Prisma returned 401` or `403` ... `Check GNANI_API_KEY.` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Evon returned 403. Your key needs LLM access.` | Your key can't use Evon. | Ask Gnani to turn on LLM access, or add `--no-llm`. |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Retrying (1 of 3): Prisma returned 429. Waiting 10s.` | Prisma is busy for a moment. | Nothing. The program tries again by itself. |
| `Evon is busy, waiting 5s` | Evon is finishing another request on your key. | Nothing. The program waits and tries again. |
| `Error: Prisma returned 429 on all 4 tries.` or `Error: Evon is busy ... on all 6 tries. Run index again later.` | The service stayed busy. | Wait a minute and run `index` again. Notes already done are skipped, and a note that only missed its summary isn't sent to Prisma again. |
| `Error: Evon's daily token quota is used up.` | Your key has used today's Evon allowance. | Run `index` again after it resets to add the summaries, or add `--no-llm`. Notes done so far are saved. |
| `Error: Could not reach Prisma: ...` | Your computer can't reach Gnani. | Check your internet connection and try again. |
| `Error: Prisma job ... is still ... after 15 minutes. Run index again later.` | A long note is taking a long time. | Run `index` again later. |
| `Error: Prisma could not transcribe ...` | Prisma couldn't read that note. | Play the note to check it isn't empty or broken. |
| `Error: Evon did not reply with JSON` | Evon sent back an answer the program couldn't read. | Run `index` again. Notes already done are skipped. |
| `Error: out/archive.db does not exist yet. Run the index command first.` | You searched before making the archive, or used a different `--db`. | Run [Step 5](#step-5-index-the-voice-notes-for-real) first, or pass the same `--db` you used for `index`. |
| `Error: Search for a word of 3 or more letters.` | Every search word was shorter than 3 letters. | Use a longer word, like `GST` or `payment`. |
| `0 note(s) match 'xyz'.` | No note has that word. | Try another spelling, an English word, or add `--translate`. |
| `Error: Unknown audio tag(s) ['sighs']` (Step 9) | A tag in the sample notes is misspelled. | Use one of the [13 tags](#audio-tags). |
| `Error: Yash is not a voice this cookbook uses.` (Step 9) | A voice name in [sample_notes.json](sample_notes.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: sample_export is the sample that comes with this cookbook, so it was not replaced.` (Step 9) | You ran `make_sample_export.py` without `--out`. The program stopped before sending anything, so nothing was charged. | Add `--out out/my_export`, as in [Step 9](#step-9-optional-rebuild-the-sample-export). Add `--force` only if you really want to replace the sample. |

## How it works, in one picture

```mermaid
flowchart LR
  A[WhatsApp export<br/>_chat.txt + .opus] --> B[sender and time<br/>for each note]
  B --> C[Prisma indic-auto<br/>REST up to 30 s,<br/>Batch for longer]
  C --> D[Evon: English summary,<br/>keywords, romanised text]
  D --> E[SQLite FTS5<br/>trigram index]
  E --> F[archive.db<br/>archive.md<br/>search command]
```

Reading it left to right:

1. **WhatsApp export** is the folder you give it: the chat text and the voice notes.
2. **Sender and time for each note.** The program reads `_chat.txt` and matches each line like `Ramesh Yadav: <attached: 00000001-AUDIO-....opus>` to its audio file.
3. **Prisma indic-auto.** Each note is sent to Prisma, which works out its language and writes down the words. Notes up to 30 seconds go one at a time in a quick request (REST). Longer notes go to Prisma Batch, which works on them in the background.
4. **Evon.** Evon writes a one-line English summary, a few English keywords, and a copy of the words in Latin letters ("romanised"). These are what let a search in one script find a note in another.
5. **SQLite FTS5 trigram index.** Everything goes into the SQLite database, with a search index that can match any piece of a word of 3 letters or more, in any script.
6. **archive.db, archive.md and the search command.** The database, the readable list of every note, and the `search` command you use to find notes.

## For developers: how the code works

The main program is one file, [voice_note_archive.py](voice_note_archive.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | The shared Timbre 3 client and `run()`, which turns errors into one clear line. This script only uses it to check `GNANI_API_KEY`. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` and `requests.get` for fakes: Prisma REST returns a fixed Hindi sentence, Prisma Batch returns a finished job with a fixed transcript, and Timbre returns placeholder audio for `make_sample_export.py`. Runs the script unchanged, logs every request to `out/dry_run_requests.json` and prints the request count. Evon is not faked, so use `--no-llm`. |
| `IOS_LINE`, `ANDROID_LINE`, `parse_chat()` | Read `_chat.txt` in both phone formats and map each attached file to its sender and time. |
| `audio_seconds()` | Reads a note's length from its file header with `mutagen`, so no ffmpeg is needed. |
| `prisma()`, `transcribe_short()`, `transcribe_long()` | Prisma calls spaced about 1 second apart and retried on 429 and 5xx; REST for notes up to 30 s, Batch for longer. |
| `ENRICH_PROMPT`, `ROMAN_PROMPT`, `QUERY_PROMPT` | The three Evon instructions: summary and keywords, romanised copy, and search-word forms. |
| `ask_evon()`, `latin_share()`, `enrich()`, `evon_client()` | Call Evon in JSON mode, check the romanised copy is really in Latin letters, and set up the client. |
| `SCHEMA`, `open_db()`, `save_fts()` | The SQLite tables and the full-text index. |
| `write_markdown()` | Writes `archive.md`. |
| `index()`, `fts_query()`, `search()` | The two commands. |
| `main()` | Reads the command line and runs `index` or `search`. |

[make_sample_export.py](make_sample_export.py) reads [sample_notes.json](sample_notes.json), checks every tag and voice, sends each spoken message to Timbre 3 as Ogg Opus, and writes an iPhone-style `_chat.txt`.

### Step 1: Read the export

An export is a folder with `_chat.txt` and one file per voice note. The chat text says who sent each note and when, so the script reads it first and matches each line to its file. It understands both phone formats:

```text
[18/11/26, 9:14:03 AM] Ramesh Yadav: <attached: 00000001-AUDIO-2026-11-18-09-14-03.opus>   iPhone
18/11/26, 9:14 am - Ramesh Yadav: PTT-20261118-WA0001.opus (file attached)                  Android
```

Dates are read day first, as Indian phones write them. Pass `--month-first` if your phone writes `11/18/26`. A voice note that isn't in the chat text is still indexed, with the file's date and no sender.

The sample export, `sample_export/`, is a made-up week in the field team of an FMCG distributor: five reps and the owner, in five languages. The notes were voiced by Timbre 3 from [sample_notes.json](sample_notes.json) with `make_sample_export.py`, straight to Ogg Opus like real WhatsApp notes, so no real person's voice is in the repo. Rebuilding it costs 1,007 billable characters.

### Step 2: Transcribe each note with automatic language detection

Nobody labels a voice note with its language, so the script sends `language_code: indic-auto`. Prisma works out the language for each note (any of Hindi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Punjabi, Tamil, Telugu and English) and returns it as `detected_language_code`. The context comes from [archive.json](archive.json):

```json
{
  "chat": "Balaji Distributors Field Team",
  "language_code": "indic-auto",
  "format": "codemix",
  "topic": "Voice notes from the field sales team of an FMCG distributor: shop orders, pending payments, ...",
  "keyterms": ["Parle-G", "Aashirvaad", "Surf Excel", "Annapoorna Stores", "GST", "UPI", "Hosur Road", ...]
}
```

- `format: codemix` keeps English words in Latin script inside any language: `payment Friday तक UPI से`, `GST bill কবে আসবে?`. That is what makes `GST` or `payment` one search across scripts.
- `keyterms` are the names your team says every day: brands, shops, places. Prisma then spells them the same way in every language. In the live run, the Tamil and Kannada notes came back with `Annapoorna Stores` and `Hosur Road` in Latin letters, so one search finds them.
- `topic` tells Prisma what the notes are about, which helps with trade words like scheme, carton and cheque.

Notes up to 30 seconds go to the REST endpoint, one request each. Longer notes go to Prisma Batch (up to 4 hours per file), which returns the language on each segment; the script keeps the most common one. Either way you get one transcript per note. The script reads each note's length from its header with `mutagen`, so it needs no ffmpeg.

### Step 3: Add an English summary, keywords and a romanised copy with Evon

Codemix and keyterms cover English words and names. They don't cover the rest of a note: a Hindi speaker searching `ट्रक` won't find the Kannada `ಟ್ರಕ್` note, and the same shop can come out as `अन्नपूर्णा stores` in one note and `Annapoorna Stores` in another. So Evon adds three search fields to each note, in two small calls:

- an English **summary** and English **keywords**, so `stock` finds the Marathi `स्टॉक` note
- a **romanised copy**: the same words in Latin letters, the way people type them on WhatsApp (`Hosur Road nalli namma truck traffic nalli sikkihakiddide`), so `annapoorna` finds the Hindi note too

```python
"Transliterate a {language} WhatsApp voice-note transcript into Latin letters, the way people type {language} "
"on WhatsApp. Change only the script: keep every {language} word, in the same order, ... Never translate. "
"For example, Hindi 'पेमेंट कल आएगा' becomes 'payment kal aayega', not 'payment will come tomorrow'. ..."
```

Three things made this reliable in testing:

- **A separate call for the romanised copy.** Asked for an English summary and a romanised copy in one reply, Evon often wrote the "romanised" copy in English too. On its own, with the note's language named (Prisma detected it in Step 2) and one example, it changes only the script.
- **A check on the result.** If the romanised copy still has non-Latin letters in it, the script asks once more and keeps the better reply.
- **One spelling for each name.** The prompts list your `keyterms` and every sender in the chat, so Evon writes `Annapoorna` and `Manjunath` the same way in every note. The summary prompt also says never to add a name the note doesn't say, because with a list of names in front of it Evon sometimes attached a shop to a note that never mentioned it.

The script asks for JSON mode, as in the **Meeting minutes** cookbook, and runs one note at a time. Pass `--no-llm` to skip Evon; run `index` again later without it and only the saved transcripts go to Evon, with no new Prisma requests. After you change a prompt, `--redo-llm` asks Evon again for every saved note, also without Prisma.

### Step 4: Index everything in SQLite

Each note is a row in `notes` and in `notes_fts`, an FTS5 full-text table over the transcript, romanised copy, summary, keywords and sender. The index uses the `trigram` tokenizer:

```sql
CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
    transcript, roman, summary, keywords, sender, tokenize = 'trigram'
);
```

The default `unicode61` tokenizer treats Indian vowel signs as word breaks. It splits `पेमेंट` into its consonants, so a search for `पेमेंट` also matches unrelated words with the same consonants. `trigram` matches any piece of text 3 characters or longer, in any script, and it also finds inflected forms: `स्टॉक` finds `स्टॉकमध्ये`. The cost is that a search word needs at least 3 characters.

The archive is built up over time. Each note is stored with a hash of its file, so when you export the same chat next week and run `index` again, only new notes are sent to Prisma and Evon. Each note is saved as soon as Prisma returns its text, and again after Evon. If Evon fails, the next run asks only Evon for that note.

### Command-line options

[voice_note_archive.py](voice_note_archive.py) has two commands. `index` options:

| Option | Default | Meaning |
|---|---|---|
| `--export` | `sample_export` | The unzipped WhatsApp export folder |
| `--context` | `archive.json` | Language, format, topic and keyterms |
| `--db` | `out/archive.db` | The archive file. `archive.md` is saved next to it. |
| `--month-first` | off | The phone writes dates as MM/DD/YY |
| `--no-llm` | off | Skip Evon: no summaries, keywords or romanised text |
| `--redo-llm` | off | Ask Evon again for saved notes (after a prompt change); no Prisma |
| `--poll` | `10` | Seconds between Batch status checks |

`search` options:

| Option | Default | Meaning |
|---|---|---|
| `query` | (required) | The word or words to find |
| `--db` | `out/archive.db` | The archive file to search |
| `--translate` | off | One Evon call: also search the English and romanised forms |
| `--limit` | `10` | The most results to show |

[make_sample_export.py](make_sample_export.py):

| Option | Default | Meaning |
|---|---|---|
| `--notes` | `sample_notes.json` | The sample messages to voice |
| `--out` | `sample_export` | Where to save the export. The program won't replace the sample unless you add `--force`. |
| `--force` | off | Replace the sample that comes with this cookbook |

Defaults are found next to the scripts, so they run from any folder.

## Privacy

Voice notes carry customer names, phone numbers, amounts and personal talk. Tell the group before you transcribe their notes, keep `out/` and your exports out of version control (if you use git, add `out/` to your `.gitignore`), and delete notes you no longer need. Everything stays on your computer except the audio sent to Prisma and the words sent to Evon.

## Cost

You pay once per note, the first time it is indexed:

- **Prisma** is billed by the length of the audio: 70.3 seconds for the six sample notes.
- **Evon** is billed by tokens (small pieces of words) for the summary, keywords and romanised copy: 4,226 tokens in 12 calls for the sample, about 700 per note.
- **Searching is free**, except `--translate`, which uses one small Evon call (about 120 tokens).
- **Re-running** on a bigger export pays only for new notes.
- **Timbre 3** is used only to make the sample export with `make_sample_export.py`: 1,007 characters, once.

In rupees, the six sample notes cost about ₹0.63 at most (₹0.39 for Prisma, under ₹0.24 for Evon), and making the sample export cost ₹1.81. [Step 4](#step-4-test-it-for-free) is free.

| Service | What it's used for here | Price |
|---|---|---|
| **Prisma** REST and Batch (`prisma-v3.0`) | Writing down each voice note | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Evon** (`evon-v3.5`) | Summary, keywords, Latin-letter copy, `--translate` | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |
| **Timbre 3** (`timbre-v3.0`) | Only for remaking the sample export | ₹18 per 10,000 characters (₹1.80 per 1,000) |

A **token** is roughly a short word or part of a word. For your own group, an hour of voice notes costs about ₹20 for Prisma, plus about 700 Evon tokens per note.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` (for the sample notes), Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Meeting minutes for code-mixed teams**, to turn a longer recording into a who-said-what transcript and action items
- **Indic character bot for Telegram**, the other direction: answering in voice notes

<details>
<summary><strong>Full script</strong> (the whole of voice_note_archive.py, for reading on the web)</summary>

```python voice_note_archive.py
"""Turn a WhatsApp chat export into a searchable voice-note archive: transcripts in any Indian language, in SQLite.

Usage:
    python3 voice_note_archive.py index --export sample_export --db out/archive.db
    python3 voice_note_archive.py search "payment" --db out/archive.db
    python3 voice_note_archive.py search "स्टॉक" --translate
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import time
from collections import Counter
from datetime import datetime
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

STT_URL = "https://api.vachana.ai/stt/v3"
BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
REST_MAX_SECONDS = 29.5  # Prisma REST takes up to 30 s; longer notes go to Prisma Batch
AUDIO_TYPES = {".aac", ".amr", ".flac", ".m4a", ".mp3", ".mp4", ".ogg", ".opus", ".wav", ".webm"}
EVON_TRIES = 6  # Evon answers 429 while another request on the same key is running
LAST_CALL = [0.0]  # when the last Prisma call went out
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
LANGUAGES = {"hi-IN": "Hindi", "en-IN": "English", "bn-IN": "Bengali", "gu-IN": "Gujarati", "kn-IN": "Kannada",
             "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "ta-IN": "Tamil", "te-IN": "Telugu"}

# One line of _chat.txt. iPhone: "[18/11/26, 9:14:03 AM] Ramesh: <attached: 00000001-AUDIO-....opus>"
# Android: "18/11/26, 9:14 am - Ramesh: PTT-20261118-WA0001.opus (file attached)"
IOS_LINE = re.compile(r"^\[(\d{1,2}/\d{1,2}/\d{2,4}),? (\d{1,2}:\d{2}(?::\d{2})?)(?: ?([ap])\.?m\.?)?\] ([^:]+): (.*)$", re.I)
ANDROID_LINE = re.compile(r"^(\d{1,2}/\d{1,2}/\d{2,4}),? (\d{1,2}:\d{2}(?::\d{2})?)(?: ?([ap])\.?m\.?)? - ([^:]+): (.*)$", re.I)
ATTACHED = re.compile(r"<attached: ([^>]+)>|^(\S+\.\w+) \(file attached\)")


# ---------- 1. Read the export ----------

def parse_chat(folder: Path, month_first: bool) -> dict[str, dict]:
    """Map each attached file name to its sender and time, from the export's chat text."""
    chats = sorted(folder.glob("_chat.txt")) or sorted(folder.glob("WhatsApp Chat*.txt"))
    if not chats:
        return {}
    found = {}
    for raw in chats[0].read_text(encoding="utf-8-sig").splitlines():
        line = raw.replace("‎", "").replace(" ", " ").replace(" ", " ").strip()
        match = IOS_LINE.match(line) or ANDROID_LINE.match(line)
        if not match:
            continue  # the next line of a multi-line message
        date, clock, half, sender, body = match.groups()
        attached = ATTACHED.search(body.strip())
        if not attached:
            continue
        day, month, year = (int(x) for x in date.split("/"))
        if month_first:
            day, month = month, day
        hour, minute, *sec = (int(x) for x in clock.split(":"))
        if half:  # 12-hour clock
            hour = hour % 12 + (12 if half.lower() == "p" else 0)
        at = datetime(year + 2000 if year < 100 else year, month, day, hour, minute, sec[0] if sec else 0)
        found[attached.group(1) or attached.group(2)] = {"sender": sender.strip(), "sent_at": at.isoformat(" ")}
    return found


def audio_seconds(path: Path) -> float:
    """Length of a voice note, read from the file header (Opus, MP3, M4A, WAV...)."""
    import mutagen

    info = mutagen.File(path)
    if info is None or not getattr(info, "info", None):
        raise ValueError(f"{path.name}: not an audio file mutagen can read.")
    return float(info.info.length)


# ---------- 2. Prisma: one note in, a transcript and its language out ----------

def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Prisma call, spaced to about 1 per second and retried on 429 and 5xx."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the Batch transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_CALL[0] = time.monotonic()
        try:
            response = getattr(requests, method)(url, headers=headers, timeout=120, **kwargs)
        except requests.RequestException as err:
            raise ValueError(f"Could not reach Prisma: {err.__class__.__name__}") from None
        if response.status_code in (200, 201, 202):
            return response.json()
        if response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"Prisma returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {10 * attempt}s.")
        time.sleep(10 * attempt)


def transcribe_short(path: Path, context: dict, key: str) -> tuple[str, str]:
    """Up to 30 s: one REST request. indic-auto detects the language for you."""
    name = path.stem + ".ogg" if path.suffix.lower() == ".opus" else path.name  # .opus is Ogg Opus inside
    form = {"model": STT_MODEL, "language_code": context["language_code"], "format": context["format"]}
    if context.get("keyterms"):
        form["keyterms"] = json.dumps(context["keyterms"], ensure_ascii=False)
    if context.get("topic"):
        form["topic"] = context["topic"]
    with open(path, "rb") as f:
        reply = prisma("post", STT_URL, key, files={"audio_file": (name, f.read())}, data=form)
    return reply.get("transcript", "").strip(), reply.get("detected_language_code") or ""


def transcribe_long(path: Path, context: dict, key: str, poll: float) -> tuple[str, str]:
    """Over 30 s: a Prisma Batch job (up to 4 h per file), polled until it finishes."""
    config = {"model": STT_MODEL, "language_code": context["language_code"], "format": context["format"]}
    config.update({k: context[k] for k in ("keyterms", "topic") if context.get(k)})
    with open(path, "rb") as f:
        job = prisma("post", BATCH_URL, key, files=[
            ("config", (None, json.dumps(config), "application/json")),
            ("files", (path.name, f.read())),
        ])
    job_id = job["job_id"]
    prisma("post", f"{BATCH_URL}/{job_id}/start", key)  # a job does nothing until it is started
    began = time.monotonic()
    while (status := prisma("get", f"{BATCH_URL}/{job_id}", key)["status"]) not in DONE:
        if time.monotonic() - began > 900:
            raise ValueError(f"Prisma job {job_id} is still {status} after 15 minutes. Run index again later.")
        time.sleep(poll)  # the docs ask for 10 s or more between polls
    files = prisma("get", f"{BATCH_URL}/{job_id}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        detail = files[0].get("error_message") if files else "no files in the job"
        raise ValueError(f"Prisma could not transcribe {path.name} ({status}): {detail}")
    doc = prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour
    segments = [s for s in doc.get("segments", []) if (s.get("text") or "").strip()]
    text = " ".join(s["text"].strip() for s in segments)
    votes = Counter(s.get("language_detected") for s in segments if s.get("language_detected"))
    language = doc.get("language_code") if doc.get("language_code") not in (None, "auto", "indic-auto") else ""
    return text, language or (votes.most_common(1)[0][0] if votes else "")


# ---------- 3. Evon: an English summary, keywords and a romanised copy, so any script finds the note ----------

ENRICH_PROMPT = (
    "You index WhatsApp voice notes from the group '{chat}' so the team can search them in any language. "
    "You get one note's transcript. It is in {language} and may mix in English. Reply with JSON only: "
    '{{"summary": one English sentence under 25 words with the people, shops, places, products, amounts and days '
    'that were said, "keywords": 4 to 8 lowercase English search words (products, shops, places, and topics such '
    'as payment, order, stock, delivery, scheme, invoice)}}. '
    "If one of these names is said, spell it like this: {names}. Never add a name, shop or place that "
    "the note doesn't say. Use only facts in the transcript."
)
# A separate call, because asked together with an English summary Evon tended to translate instead.
ROMAN_PROMPT = (
    "Transliterate a {language} WhatsApp voice-note transcript into Latin letters, the way people type {language} "
    "on WhatsApp. Change only the script: keep every {language} word, in the same order, so someone who speaks "
    "{language} can read it aloud and say the same sentence. Never translate. For example, Hindi 'पेमेंट कल आएगा' "
    "becomes 'payment kal aayega', not 'payment will come tomorrow'. Keep English words as they are, and spell "
    'these names like this: {names}. Reply with JSON only: {{"roman": "..."}}.'
)
QUERY_PROMPT = (
    "Turn a search query for a voice-note archive into the forms that may appear in it. Reply with JSON only: "
    '{"english": the query in English, 1 to 4 words, "roman": the query in the original language written in '
    'Latin letters, or the same English words if it is already English}.'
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


def ask_evon(llm, usage: dict, system: str, user: str) -> dict:
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.1,
                **thinking_off(),  # Evon thinks by default; these short tasks don't need it
                response_format={"type": "json_object"},  # without it Evon sometimes closes the JSON early
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if "quota" in f"{err} {getattr(err, 'body', '')}".lower():  # a daily quota, not a busy key: waiting a minute won't help
                raise ValueError("Evon's daily token quota is used up. Notes indexed so far are saved; run index "
                                 "again after it resets to add summaries, or pass --no-llm.") from None
            if attempt == EVON_TRIES:  # Evon runs one request at a time per key, so wait for the other one to finish
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. Run index again later.") from None
            print(f"  Evon is busy, waiting {5 * attempt}s")
            time.sleep(5 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    reply = response.choices[0].message.content or ""
    start = reply.find("{")
    try:
        data, _ = json.JSONDecoder().raw_decode(reply, max(start, 0))  # skips a ```json fence or a lead-in line
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None
    return data if isinstance(data, dict) else {}


def latin_share(text: str) -> float:
    """Share of letters that are Latin (a-z). A romanised copy should be almost all Latin."""
    letters = [c for c in text if c.isalpha()]
    return sum(c.isascii() for c in letters) / max(1, len(letters))


def enrich(llm, usage: dict, language: str, names: str, chat: str, text: str) -> dict:
    """Two small Evon calls: English summary and keywords, then a romanised copy (asked once more if not Latin)."""
    extra = ask_evon(llm, usage, ENRICH_PROMPT.format(chat=chat, language=language, names=names), text)
    system = ROMAN_PROMPT.format(language=language, names=names)
    roman = str(ask_evon(llm, usage, system, text).get("roman", ""))
    if latin_share(roman) < 0.9:
        again = str(ask_evon(llm, usage, system + " Write every word in Latin letters.", text).get("roman", ""))
        roman = again if latin_share(again) > latin_share(roman) else roman
    extra["roman"] = roman
    return extra


def evon_client():
    llm_key = llm_api_key()
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
    import logging

    from openai import OpenAI

    logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
    return OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)


# ---------- 4. SQLite: a table of notes and a full-text index over every script ----------

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY, file TEXT NOT NULL, sha1 TEXT NOT NULL UNIQUE, chat TEXT, sender TEXT,
    sent_at TEXT, seconds REAL, language TEXT, transcript TEXT, roman TEXT, summary TEXT, keywords TEXT,
    indexed_at TEXT
);
-- trigram: matches any 3+ character piece of text in any script. The default unicode61 tokenizer
-- splits Indian-language words at vowel signs, so "पेमेंट" would also match unrelated words.
CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
    transcript, roman, summary, keywords, sender, tokenize = 'trigram'
);
"""


def open_db(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def save_fts(db: sqlite3.Connection, note_id: int) -> None:
    """Keep the search index in step with the notes table (one row per note, same rowid)."""
    db.execute("DELETE FROM notes_fts WHERE rowid = ?", (note_id,))
    db.execute("INSERT INTO notes_fts (rowid, transcript, roman, summary, keywords, sender) "
               "SELECT id, transcript, roman, summary, keywords, sender FROM notes WHERE id = ?", (note_id,))


def write_markdown(db: sqlite3.Connection, path: Path, export: Path) -> None:
    """archive.md: every note by day, readable without SQLite."""
    lines, day = [f"# Voice-note archive\n\nGenerated {datetime.now():%d %b %Y %H:%M}. "
                  "Search it with `python3 voice_note_archive.py search \"...\"`.\n"], ""
    for n in db.execute("SELECT * FROM notes ORDER BY sent_at, file"):
        if (n["sent_at"] or "")[:10] != day:
            day = (n["sent_at"] or "")[:10]
            lines.append(f"\n## {day or 'Unknown date'}\n")
        audio = os.path.relpath(export / n["file"], path.parent)
        language = LANGUAGES.get(n["language"], n["language"] or "unknown")
        lines.append(f"**{(n['sent_at'] or '')[11:16]} {n['sender'] or 'Unknown'}** · {language} · "
                     f"{n['seconds']:.0f} s · [{n['file']}](<{audio}>)\n")
        if n["summary"]:
            lines.append(f"*{n['summary']}*  ")
            lines.append(f"Keywords: {n['keywords']}\n")
        lines.append(f"> {n['transcript']}\n")
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------- Commands ----------

def index(args) -> None:
    export = args.export
    context = json.loads(args.context.read_text(encoding="utf-8")) if args.context else {}
    context.setdefault("language_code", "indic-auto")
    context.setdefault("format", "codemix")
    chat_name = context.get("chat") or export.name

    # Check everything before sending anything, so a mistake costs nothing.
    notes = sorted(p for p in export.iterdir() if p.suffix.lower() in AUDIO_TYPES)
    if not notes:
        raise ValueError(f"No voice notes in {export}. Export the chat with media, unzip it and point --export at it.")
    meta = parse_chat(export, args.month_first)
    print(f"  {len(notes)} voice notes in {export.name}, {len(meta)} matched to a sender in the chat text")
    # Names Evon must spell one way in every note: your keyterms plus everyone who sent a note.
    names = ", ".join(dict.fromkeys(context.get("keyterms", []) + sorted({m["sender"] for m in meta.values()})))

    key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
    llm = None if args.no_llm else evon_client()
    usage, prisma_seconds, new, skipped = {"calls": 0, "tokens": 0}, 0.0, 0, 0
    db = open_db(args.db)

    for path in notes:
        sha1 = hashlib.sha1(path.read_bytes()).hexdigest()
        row = db.execute("SELECT * FROM notes WHERE sha1 = ?", (sha1,)).fetchone()
        if row and (not llm or (row["summary"] and not args.redo_llm)):
            skipped += 1  # already in the archive: re-running on a bigger export only pays for new notes
            continue
        info = meta.get(path.name, {})
        if row:  # transcribed before (with --no-llm, or --redo-llm): Evon only, no new Prisma request
            note_id, text, language, seconds = row["id"], row["transcript"], row["language"], row["seconds"]
            how = "saved"
        else:
            seconds = audio_seconds(path)
            if seconds <= REST_MAX_SECONDS:
                text, language = transcribe_short(path, context, key)
                how = "REST"
            else:
                text, language = transcribe_long(path, context, key, args.poll)
                how = "Batch"
            prisma_seconds += seconds
            sent_at = info.get("sent_at") or datetime.fromtimestamp(path.stat().st_mtime).isoformat(" ", "seconds")
            note_id = db.execute(
                "INSERT INTO notes (file, sha1, chat, sender, sent_at, seconds, language, transcript, indexed_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (path.name, sha1, chat_name, info.get("sender", ""), sent_at, round(seconds, 1), language, text,
                 datetime.now().isoformat(" ", "seconds"))).lastrowid
            save_fts(db, note_id)
            db.commit()  # Prisma is paid for now: if Evon fails next, the next run asks only Evon
        if llm and text:
            extra = enrich(llm, usage, LANGUAGES.get(language, "an Indian language"), names, chat_name, text)
            keywords = extra.get("keywords") or []
            db.execute("UPDATE notes SET summary = ?, keywords = ?, roman = ? WHERE id = ?",
                       (str(extra.get("summary", "")).strip(),
                        ", ".join(keywords) if isinstance(keywords, list) else str(keywords),
                        str(extra.get("roman", "")).strip(), note_id))
        save_fts(db, note_id)
        db.commit()  # one note at a time, so a stopped run keeps what it paid for
        new += 1
        print(f"  {info.get('sender', '?')[:16]:<16} {language or '?':<6} {seconds:5.1f} s  {how:<5}  {text[:48]}")

    write_markdown(db, args.db.with_name("archive.md"), export)
    total = db.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    print(f"Indexed {new} notes ({skipped} already there, {total} in all) into {args.db} and "
          f"{args.db.with_name('archive.md').name}. Prisma audio: {prisma_seconds:.1f} s. "
          f"Evon: {usage['calls']} calls, {usage['tokens']} tokens.")


def fts_query(text: str) -> str:
    """Each word becomes a quoted phrase; trigram needs 3 or more characters per word."""
    words = [w.strip(".,!?;:'\"()") for w in text.split()]
    words = [w for w in words if len(w) >= 3]
    return " AND ".join('"' + w.replace('"', '""') + '"' for w in words)


def search(args) -> None:
    if not args.db.exists():
        raise ValueError(f"{args.db} does not exist yet. Run the index command first.")
    db = open_db(args.db)
    args.query = " ".join(args.query)
    queries, usage = [fts_query(args.query)], {"calls": 0, "tokens": 0}
    if args.translate:  # one small Evon call: also look for the English and romanised forms
        forms = ask_evon(evon_client(), usage, QUERY_PROMPT, args.query)
        queries += [fts_query(str(forms.get(k, ""))) for k in ("english", "roman")]
        print(f"  Also searching: {forms.get('english', '')!r}, {forms.get('roman', '')!r}")
    match = " OR ".join(f"({q})" for q in dict.fromkeys(q for q in queries if q))
    if not match:
        raise ValueError("Search for a word of 3 or more letters.")
    rows = db.execute(
        "SELECT n.*, snippet(notes_fts, -1, '[', ']', '…', 40) AS hit FROM notes_fts "
        "JOIN notes n ON n.id = notes_fts.rowid WHERE notes_fts MATCH ? ORDER BY bm25(notes_fts) LIMIT ?",
        (match, args.limit)).fetchall()
    print(f"{len(rows)} note(s) match {args.query!r}" + (":" if rows else "."))
    for n in rows:
        print(f"  {n['sent_at'][:16]}  {n['sender'] or 'Unknown':<16} {n['language'] or '?':<6} "
              f"{n['seconds']:4.0f} s  {n['file']}")
        if n["summary"]:
            print(f"    {n['summary']}")
        print(f"    {n['hit']}")
    if usage["calls"]:
        print(f"Evon: {usage['calls']} call, {usage['tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("index", help="transcribe new voice notes in an export and add them to the archive")
    p.add_argument("--export", type=Path, default=HERE / "sample_export", help="unzipped WhatsApp export folder")
    p.add_argument("--context", type=Path, default=HERE / "archive.json", help="language, format, topic, keyterms")
    p.add_argument("--db", type=Path, default=HERE / "out/archive.db")
    p.add_argument("--month-first", action="store_true", help="the phone writes dates as MM/DD/YY")
    p.add_argument("--no-llm", action="store_true", help="skip Evon: no summaries, keywords or romanised text")
    p.add_argument("--redo-llm", action="store_true", help="ask Evon again for saved notes (after a prompt change); no Prisma")
    p.add_argument("--poll", type=float, default=10, help="seconds between Batch status checks")
    p.set_defaults(func=index)

    p = sub.add_parser("search", help="full-text search across every language and script")
    p.add_argument("query", nargs="+", help="one word or several; a note must contain all of them")
    p.add_argument("--db", type=Path, default=HERE / "out/archive.db")
    p.add_argument("--translate", action="store_true", help="one Evon call: also search the English and romanised forms")
    p.add_argument("--limit", type=int, default=10)
    p.set_defaults(func=search)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    run(main)
```

</details>
