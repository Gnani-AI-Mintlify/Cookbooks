# Transcripts for hour-long hybrid meetings

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn the recording of a long Hindi-English meeting, with some people in a room and some on a call, into a written transcript that says who said what.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the first 45 seconds of the sample meeting this cookbook transcribes: three people in a Bengaluru office room and two on a call, speaking Hindi and English. The full 71-second recording is [review.wav](review.wav).

| | |
|---|---|
| **Time needed** | About 25 minutes the first time |
| **Cost** | About ₹0.43 to run the sample (70.9 seconds of audio) |
| **Difficulty** | Intermediate. No coding, but you may install one extra tool (ffmpeg) and you edit a small settings file. |
| **Language of the sample** | Hindi and English mixed in the same sentences, the way many Indian teams talk. See [Why is the sample in Hindi and English?](#why-is-the-sample-in-hindi-and-english) |
| **What else you need** | The free tool **ffmpeg** for recordings over 10 MB (most meetings longer than a few minutes). The sample works without it. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi and English?](#why-is-the-sample-in-hindi-and-english)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Prisma tips for hybrid meetings](#prisma-tips-for-hybrid-meetings)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

It sends the whole recording to Gnani's speech-to-text service, called **Prisma**. Prisma listens and writes down what was said. This cookbook uses **Prisma Batch**, the version for long files: you send the file, and Prisma works on it and hands back the finished text a little later.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| **A meeting recording** | Up to about 1 hour 45 minutes, with up to 8 people. Audio or video from Zoom, Meet or Teams works (wav, mp3, m4a, mp4, webm, ogg and a few more). | [review.wav](review.wav) |
| **An attendee list** | A small settings file with each person's name and whether they sat in the room or joined on the call. | [team.json](team.json): `"name": "Imran", "where": "remote"` |

**What happens to it:**

1. **Prisma tells the voices apart.** This is called **diarization**: it marks each sentence "speaker 1", "speaker 2" and so on.
2. **The program puts real names on those speakers.** Most hybrid meetings start with a round of "who's on the call", like "मैं Imran, Hyderabad से", and the program uses that to work out who is who. If it can't tell, it leaves the speaker as "Speaker 4", and you type the name in yourself. Fixing names later costs nothing from Prisma.
3. **Evon, Gnani's AI writing model, adds chapters** like "Intro and delivery time" and "Hindi voice search", so you can jump to the part you need. Evon is optional.

**You get, in the `out/review` folder:**

| You get | What it is |
|---|---|
| **transcript.md** | The full transcript, with a name on every turn, chapters and how long each person spoke. |
| **captions.vtt** | Captions with the speaker's name in each one, to show alongside the recording. VTT (WebVTT) is a common caption file format. |
| **talk_time.csv** | A small table of how much each person spoke, and how much the room and the call each got to speak. It opens in Excel. |
| **speakers.json** | Which speaker number is which name. You edit it to fill in missing names ([Step 6](#step-6-fill-in-the-missing-names)). |

English words stay in English letters (`inventory sync हर घंटे चलता है`), so you can search the transcript for product names.

## Why is the sample in Hindi and English?

**Why mixed?** Many Indian teams talk like this in meetings: Hindi sentences full of English work words ("पहला topic delivery time का है"). A transcript tool that only handles one language at a time gets these meetings wrong, so the sample is a made-up monthly product review for a grocery app, *QuickKirana*, written the way such a meeting sounds. Prisma is built for Indian languages and for this kind of mixing.

**What the transcript looks like.** The program asks Prisma for its `codemix` style: Hindi comes back in Hindi script (देवनागरी), and English words stay in English letters. Names sometimes come back in Hindi script (`इमरान` for Imran), which is why [team.json](team.json) lists both spellings.

**What was tested:** the sample meeting, with `language_code` set to `hi-IN,en-IN` (Hindi first, then English) and the `codemix` style. Everything else in the table below is **not tested**.

| The meeting is in | Set `language_code` in [team.json](team.json) to | What to expect |
|---|---|---|
| **Hindi and English mixed** | `hi-IN,en-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **Mostly English, some Hindi** | `en-IN,hi-IN` | Main language first. **Not tested.** |
| **Tamil and English mixed** | `ta-IN,en-IN` | **Not tested.** Other Indian languages follow the same pattern: that language's code, then `en-IN`. Two codes is best, and Prisma takes up to 4. |
| **Only one language** | One code, for example `hi-IN` | **Not tested.** |

**If you rebuild the sample recording** ([Step 8](#step-8-optional-rebuild-the-sample-recording)), the lines in [review_script.txt](review_script.txt) are read aloud by Timbre 3, Gnani's text-to-speech voice, in the **first** language of `language_code`. The voice reads exactly what you write, so write it the way the sample does:

| What you write in review_script.txt | Example | What to expect |
|---|---|---|
| **Hindi in Hindi script, English words in English letters** | `ARJUN: Tamil और Kannada कब तक आएगा?` | **Recommended.** This is how the sample was written and tested. |
| **Hindi typed in English letters** ("Hinglish" typing) | `ARJUN: Tamil aur Kannada kab tak aayega?` | **Not recommended, and not tested.** Hindi words may be read like English and sound wrong. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `aayega` in English letters and it turns into `आएगा` as you go.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [hybrid_transcript.py](hybrid_transcript.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [team.json](team.json) | **The attendee list:** names, where each person sat, other spellings of their names, and the meeting's languages. | **Yes, for your own meeting** ([how](#list-who-was-in-your-meeting)) |
| [review.wav](review.wav) | **The sample meeting recording** (71 seconds). A made-up meeting, voiced by Gnani's text-to-speech, so no real person's voice is in it. | No |
| [review_script.txt](review_script.txt) | The words of the sample meeting, used only to make `review.wav`. | Only to make a different sample ([how](#change-the-sample-meeting)) |
| [make_sample_meeting.py](make_sample_meeting.py) | A helper that turns `review_script.txt` into a meeting recording with Timbre 3 voices. `review.wav` was made this way. You don't need it to transcribe your own meetings. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | The first 45 seconds of the sample meeting, so you know what goes in. | No |
| `out/` | Appears after your first run. Your transcript, captions and talk-time table are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons), your API key and (for big recordings) ffmpeg.

**Timbre 3** is Gnani's text-to-speech service, which turns text into a spoken voice. Only `make_sample_meeting.py` uses it. The main program never does.

## Before you start (one time only)

You need four things. If you have already done the first three for another cookbook, skip to [point 4](#4-ffmpeg-for-recordings-over-10-mb).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **For the chapters, your key also needs Evon (LLM) access.** Without it, you can still run everything else with `--no-llm`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`21-hybrid-meeting-transcripts`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. ffmpeg, for recordings over 10 MB

ffmpeg is a free tool for converting audio and video. It comes with a second tool, `ffprobe`, that measures how long a recording is. The program uses them to shrink your recording so it fits Prisma's 10 MB upload limit. **You need ffmpeg for any recording over 10 MB**, which is most meetings longer than a few minutes. **The sample (3.4 MB) works without it**, so you can skip this for now and come back later.

**Windows:** in the terminal, run:

```powershell
winget install Gyan.FFmpeg
```

Answer `Y` if it asks you to accept the terms. When it finishes, **close the terminal and open a new one** in this folder, so Windows finds the new tool.

**Mac:** first install **Homebrew**, a free tool installer for Mac. Go to [brew.sh](https://brew.sh), copy the one-line command shown on the page, paste it into the terminal and press **Enter**. It asks for your Mac password and takes a few minutes. Then run:

```bash
brew install ffmpeg
```

(**Ubuntu or Debian Linux:** run `sudo apt install ffmpeg`.)

**Check it worked** (the same command on Windows and Mac):

```bash
ffmpeg -version
```

**You should see** a line starting `ffmpeg version`. If you skip ffmpeg, the program tells you before it sends anything:

| Your recording | Without ffmpeg |
| --- | --- |
| Under 10 MB | It uploads the file unchanged and carries on. You'll see `ffmpeg not found; review.wav is under 10 MB, so it goes up unchanged`. The sample works this way. |
| Over 10 MB | It stops with `Error: <file> is over 10 MB. Install ffmpeg so the script can shrink it`. Nothing is uploaded and nothing is billed. |

> **Before you record or transcribe a real meeting, get everyone's consent.**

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

No quotes and no spaces. **Leave the `LLM_` lines as they are:** they point at Evon, and Evon uses the same Gnani key. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Prisma. **Nothing is sent and nothing is charged.** `--no-llm` skips Evon (the pretend service can't stand in for it), and `--poll 0` stops it waiting between status checks.

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python dry_run.py hybrid_transcript.py --no-llm --poll 0 --out out/test_review
```

**Mac:**

```bash
python3 dry_run.py hybrid_transcript.py --no-llm --poll 0 --out out/test_review
```

**You should see:**

```text
  ffmpeg not found; review.wav is under 10 MB, so it goes up unchanged
  Prisma job dry-run-job started
  Prisma job completed in 0s
  Speaker 1 = not named (no evidence: set it in speakers.json)
  Speaker 2 = not named (no evidence: set it in speakers.json)
  Speaker 3 = not named (no evidence: set it in speakers.json)
  00:00  Speaker 1  Good morning. Rohit, payment API का status बताओ।
  ...
  by location: unknown 100%
Saved transcript.md, captions.vtt (3 cues), talk_time.csv, speakers.json, transcript.json to out\test_review. Prisma audio: 12.8 s. Evon: 0 call(s), 0 tokens. Billable characters: 0
[dry run] 4 request(s), 0 billable characters
```

The pretend Prisma always sends back the same three short lines about a different meeting, so the names don't match your team. That's expected. If you have installed ffmpeg, the first line instead shows the recording being shrunk to `upload.ogg`. On a Mac the folder prints as `out/test_review`.

### Step 5: Run it for real

**Where to type this:** in the same terminal as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python hybrid_transcript.py
```

**Mac:**

```bash
python3 hybrid_transcript.py
```

This sends [review.wav](review.wav) to Prisma with the attendee list from [team.json](team.json), and saves the results in `out/review`. It takes under a minute for the sample and costs about ₹0.43. Prisma works on the file on its side, and the program checks on it every 15 seconds. **You should see:**

```text
  review.wav: 1.2 min, 3.4 MB -> upload.ogg at 24 kbps, 0.18 MB
  Prisma job 01a20ba8-3220-7136-bf28-473bcf21547e started
  Prisma job completed in 16s
  Speaker 1 = Priya (introduced themselves)
  Speaker 2 = Imran (introduced themselves)
  Speaker 3 = Kavya (introduced themselves)
  Speaker 4 = not named (no evidence: set it in speakers.json)
  Speaker 5 = not named (no evidence: set it in speakers.json)
  -- Intro and delivery time
  00:00  Priya      Good afternoon सबको, मैं प्रिया बेंगलुरु ऑफिस से। रूम में मेरे स
  00:08  Imran      Hi, मैं इमरान हैदराबाद से join कर रहा हूँ।
  00:12  Kavya      और मैं Kavya, पुणे से, आवाज़ ठीक आ रही है?
  00:15  Priya      हाँ, clear है। पहला topic delivery time का है, Arjun, numbers बत
  ...
  -- Hindi voice search
  00:49  Kavya      voice search का beta दो हज़ार users को दिया था, लोग आधा किलो टमा
  ...
Saved transcript.md, captions.vtt (17 cues), talk_time.csv, speakers.json, transcript.json to out/review. Prisma audio: 70.9 s. Evon: 1 call(s), 661 tokens. Billable characters: 0
```

The lines starting `--` are Evon's chapters. If Prisma is busy you may also see a `Retrying` line. The program waits and tries again by itself. Without ffmpeg, the first line is the `ffmpeg not found` line from Step 4 instead.

**To skip Evon** (no chapters, and no Evon cost), add `--no-llm`:

**Windows:**

```powershell
python hybrid_transcript.py --no-llm
```

**Mac:**

```bash
python3 hybrid_transcript.py --no-llm
```

### Step 6: Fill in the missing names

Three speakers introduced themselves, so they got names. Arjun and Meenakshi, in the room, didn't, so they stayed `Speaker 4` and `Speaker 5`. **When the program can't tell, it leaves the number.** Check the names it did fill in too: they come from simple rules, not from knowing the voices.

**6a. Open the names file** (same terminal, line starts with `(.venv)`):

**Windows:**

```powershell
notepad out\review\speakers.json
```

**Mac:**

```bash
open -e out/review/speakers.json
```

**6b. Type the missing names.** Each speaker has an entry. Listen to a turn or two in the recording, then type the right name between quotes after `"name":`, replacing `null`. The left side below is what the file holds after you edit it. The right side (after `->`) is an explanation and is **not** part of the file.

```text
{"prisma_speaker_id": 4,              -> Prisma's number for this voice: don't change it
 "label": "Speaker 4",                -> what the transcript called them
 "name": "Arjun",                     -> was null: type the name, in quotes
 "why": null},                        -> filled in by the program; leave it
{"prisma_speaker_id": 5, "label": "Speaker 5", "name": "Meenakshi", "why": null}
```

**Keep the quotes around the name. Don't change the `prisma_speaker_id` numbers.** Save the file.

**6c. Rebuild everything** from the transcript Prisma already sent. This sends nothing to Prisma, so it costs no Prisma audio, only the Evon tokens for the chapters:

**Windows:**

```powershell
python hybrid_transcript.py --prisma-json out/review/prisma_transcript.json --names out/review/speakers.json
```

**Mac:**

```bash
python3 hybrid_transcript.py --prisma-json out/review/prisma_transcript.json --names out/review/speakers.json
```

**You should see** the talk-time part of the output with every name:

```text
  talk time  Priya      room      26.2 s   37%  4 turn(s)
  talk time  Imran      remote    17.9 s   25%  3 turn(s)
  talk time  Kavya      remote    16.1 s   23%  3 turn(s)
  talk time  Meenakshi  room       5.7 s    8%  1 turn(s)
  talk time  Arjun      room       5.0 s    7%  2 turn(s)
  by location: room 52%, remote 48%
Saved transcript.md, captions.vtt (17 cues), talk_time.csv, speakers.json, transcript.json to out/review. Prisma audio: 0.0 s. Evon: 1 call(s), 660 tokens. Billable characters: 0
```

If you changed `transcript.md` or `captions.vtt` by hand after the last run, your version isn't overwritten: it is kept beside the new one with the date and time in its name, such as `transcript_20260905-101500.md`. (`.written.json` in the same folder is how the program can tell. Leave it there.) The same goes for names you typed in `speakers.json` if you forget `--names`.

**To make the rebuild completely free**, add `--no-llm` (you lose the chapters):

**Windows:**

```powershell
python hybrid_transcript.py --prisma-json out/review/prisma_transcript.json --names out/review/speakers.json --no-llm
```

**Mac:**

```bash
python3 hybrid_transcript.py --prisma-json out/review/prisma_transcript.json --names out/review/speakers.json --no-llm
```

### Step 7: Open your results

Open the `out` folder inside this folder, then `review`. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **transcript.md** | The full transcript: attendees, talk time, chapters, then every turn with a time and a name. | Any text editor (Notepad, TextEdit, VS Code). VS Code shows it nicely formatted. |
| **captions.vtt** | Captions with the speaker's name in each one. | Load it next to the meeting recording in a video player or your learning platform. Players that support speaker names show them. You can also read it in a text editor. |
| **talk_time.csv** | Seconds, share and number of turns for each person, and whether they were in the room or on the call. | Excel, Numbers or Google Sheets. |
| **speakers.json** | Which speaker number is which name, and why. Edit it to fix names ([Step 6](#step-6-fill-in-the-missing-names)). | Any text editor. |
| **transcript.json** | Everything above in one file, for loading into a wiki, a search tool or a meeting app. | Any text editor. |
| **prisma_transcript.json** | Prisma's own answer, saved so you can re-run without paying for Prisma again. | You don't need to open it. |
| **upload.ogg** | The shrunk copy of your recording that was uploaded. Only there if ffmpeg is installed. | You don't need to open it. Delete it when you're done. |

A caption in `captions.vtt` looks like this:

```text
3
00:00:08.300 --> 00:00:12.020
<v Imran>Hi, मैं इमरान हैदराबाद से join कर रहा हूँ।
```

| Line | What it means |
|---|---|
| `3` | The caption's number |
| `00:00:08.300 --> 00:00:12.020` | When it shows: from 8.3 seconds to 12.02 seconds into the recording |
| `<v Imran>` | The speaker's name, then the words |

### Step 8 (optional): Rebuild the sample recording

You only need this to make a different sample meeting. To transcribe your own meeting, skip it and see [Use your own recording](#use-your-own-recording).

`make_sample_meeting.py` reads [review_script.txt](review_script.txt), speaks each line with the voice set in [team.json](team.json), and makes the people on the call sound like laptop call audio.

**8a. Test it for free first** (same terminal, line starts with `(.venv)`):

**Windows:**

```powershell
python dry_run.py make_sample_meeting.py --out out/test_review.wav
```

**Mac:**

```bash
python3 dry_run.py make_sample_meeting.py --out out/test_review.wav
```

**You should see** one line per turn, then the total:

```text
  PRIYA     Kalpana  room   8.8 s  Good afternoon सबको। मैं Priya, Bengaluru office स
  IMRAN     Devansh  call   3.5 s  Hi, मैं Imran, Hyderabad से join कर रहा हूँ।
  KAVYA     Riyaa    call   3.4 s  और मैं Kavya, Pune से। आवाज़ ठीक आ रही है?
  ...
Saved 78.0 s meeting to out\test_review.wav. Billable characters: 900
[dry run] 12 request(s), 900 billable characters
```

The test file is just a tone, because nothing was really sent.

**8b. Make the real recording** (900 billable characters, about ₹1.62). Save it under a new name:

**Windows:**

```powershell
python make_sample_meeting.py --out out/my_review.wav
```

**Mac:**

```bash
python3 make_sample_meeting.py --out out/my_review.wav
```

**8c. Transcribe it:**

**Windows:**

```powershell
python hybrid_transcript.py --audio out/my_review.wav --out out/my_review
```

**Mac:**

```bash
python3 hybrid_transcript.py --audio out/my_review.wav --out out/my_review
```

> **The sample is protected.** If you leave out `--out` in 8b, the program stops before sending anything and says `review.wav is the sample that comes with this cookbook, so it was not replaced`. To really replace the sample, add `--force`.

## Make it your own

### Use your own recording

Copy your meeting recording into this folder. **These file types work:** `.aac`, `.amr`, `.flac`, `.m4a`, `.mp3`, `.mp4`, `.ogg`, `.opus`, `.wav`, `.webm`. Video files are fine: the program keeps only the sound. Then run, with your own file name:

**Windows:**

```powershell
python hybrid_transcript.py --audio my_meeting.mp4 --out out/my_meeting
```

**Mac:**

```bash
python3 hybrid_transcript.py --audio my_meeting.mp4 --out out/my_meeting
```

**Give each meeting its own `--out` folder**, so it doesn't overwrite the last one. Also update [team.json](team.json) for the people in that meeting (next section), or make a copy and add `--team my_team.json` to the command.

To check your files for free first (the transcript will be the pretend three lines, but your attendee list and file type get checked):

**Windows:**

```powershell
python dry_run.py hybrid_transcript.py --audio my_meeting.mp4 --team my_team.json --no-llm --poll 0 --out out/test_my_meeting
```

**Mac:**

```bash
python3 dry_run.py hybrid_transcript.py --audio my_meeting.mp4 --team my_team.json --no-llm --poll 0 --out out/test_my_meeting
```

A meeting can be up to about 1 hour 45 minutes. If yours is longer, split it at a break (any audio editor works, or ffmpeg's `-ss` and `-t` options), and transcribe each part.

### List who was in your meeting

Open [team.json](team.json) in a text editor (Notepad, TextEdit, VS Code).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.**

#### The settings in team.json

| Setting | What it means | Rules |
|---|---|---|
| `meeting` | The title at the top of the transcript. | Any text. |
| `language_code` | The languages people spoke, main language first. `hi-IN,en-IN` means Hindi, then English. | Codes separated by commas, no spaces. Two is best, up to 4. See [Why is the sample in Hindi and English?](#why-is-the-sample-in-hindi-and-english) |
| `members` | One line per person. | **Between 1 and 8 people.** |
| `members` > `name` | The person's name. It is what appears in the transcript. | Plain text on one line. |
| `members` > `where` | `room` if they sat in the meeting room, `remote` if they joined on the call. The talk-time report uses it to show whether the people on the call got heard. | `room` or `remote`. |
| `members` > `city` | Shown next to the name in the attendee list. | Optional. |
| `members` > `voice` | Only used to make the sample recording. | Optional for your own meeting. One of [the 13 voices](#the-13-voices) if you use it. |
| `members` > `aliases` | Other spellings of the name. Prisma often writes names in Hindi script (`इमरान`), so add that spelling here. The program then recognises both. | A list in square brackets, each spelling in quotes. Optional. |

**Spelling help:** Prisma takes up to 4 names as spelling help, and the program sends the **first 4** in the list. So put the names that are hardest to spell first. Easy ones like Priya come through fine without help.

#### Example: the sample team.json, explained

The left side is what's in [team.json](team.json), shortened. The right side (after `->`) is an explanation and is **not** part of the file.

```text
{                                                   -> the file starts with {
  "meeting": "Monthly product review, QuickKirana app",   -> title of the transcript
  "language_code": "hi-IN,en-IN",                   -> Hindi first, then English
  "members": [                                      -> the attendee list starts
    {"name": "Meenakshi", "where": "room",          -> sat in the room
     "city": "Bengaluru office", "voice": "Chetana",
     "aliases": ["मीनाक्षी"]},                         -> her name in Hindi script; comma after }
    {"name": "Imran", "where": "remote", ...},      -> joined on the call
    ...
    {"name": "Priya", "where": "room", ...}         -> last person: no comma after }
  ]                                                 -> the attendee list ends
}                                                   -> the file ends with }
```

**JSON rules that trip people up:** keep the quotes around every name and value, put a comma after every person except the last, and keep every `{` `[` paired with its `}` `]`.

#### A blank template to start from

Copy this into a new file, for example `my_team.json`, in this folder, then replace each part. Delete the lines for people you don't need (and remember: no comma after the last person).

```json
{
  "meeting": "Weekly sales sync",
  "language_code": "hi-IN,en-IN",
  "members": [
    {"name": "Lakshmi", "where": "room", "city": "Chennai office", "aliases": ["लक्ष्मी"]},
    {"name": "Rohan", "where": "remote", "city": "Delhi", "aliases": ["रोहन"]},
    {"name": "Farah", "where": "remote", "city": "Mumbai", "aliases": ["फ़राह"]}
  ]
}
```

Then run it with `--team my_team.json`, as in [Use your own recording](#use-your-own-recording).

### Chapter titles in another language

Chapter titles are in English by default. To get them in Hindi (not tested with the sample), add `--chapter-language Hindi`:

**Windows:**

```powershell
python hybrid_transcript.py --chapter-language Hindi
```

**Mac:**

```bash
python3 hybrid_transcript.py --chapter-language Hindi
```

### English words in English letters

By default the program asks Prisma for the `codemix` style, which keeps English words in English letters. That makes product and tech names easy to search. The program also accepts `--format transcribe` and `--format verbatim`, Prisma's other styles, but **`codemix` is the one this cookbook was tested with**.

### When Prisma takes a long time

For a long meeting, Prisma can take a while. The program checks every 15 seconds and waits up to an hour. If it gives up, it prints the job ID. **Run it again later with that ID** to collect the finished transcript without uploading again:

**Windows:**

```powershell
python hybrid_transcript.py --job-id <the job ID it printed> --out out/my_meeting
```

**Mac:**

```bash
python3 hybrid_transcript.py --job-id <the job ID it printed> --out out/my_meeting
```

Replace `<the job ID it printed>` (including the `<` and `>`) with the ID.

### Change the sample meeting

Open [review_script.txt](review_script.txt). Each line is one turn.

| Kind of line | How to write it | Example |
|---|---|---|
| **A turn** | The speaker's name in CAPITALS (letters only, no spaces), a colon, then the words. | `KAVYA: अगले sprint में Tamil, फिर Kannada।` |
| **Note to yourself** | Start the line with `#`. Skipped. | `# Imran and Kavya join on the call` |
| **Blank line** | Leave it empty. Skipped. | |

- **Each name must match a `name` in [team.json](team.json)** (in any case: `PRIYA` matches `Priya`), and that person needs a `voice`.
- People marked `remote` in team.json are made to sound like call audio.
- You can add [audio tags](#audio-tags-for-the-sample-meeting) like `<sigh>`. A misspelled tag stops the program before anything is charged.

Then run [Step 8](#step-8-optional-rebuild-the-sample-recording).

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

#### Audio tags for the sample meeting

Put a tag in angle brackets where the voice should change: `IMRAN: <sigh> हाँ, inventory sync हर घंटे चलता है।`. The effect lasts until the next tag or the end of the line.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<sign>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

## Prisma tips for hybrid meetings

- Record from the meeting app (Zoom, Meet or Teams cloud recording), not a phone on the table. The app recording gets the remote voices clean and the room through its mic, which is the mix the sample imitates.
- Open with a round of introductions ("main Kavya, Pune se"). It costs 20 seconds and names most speakers automatically. Ask the people in the room to introduce themselves too.
- Prisma gives each segment (about one sentence) a single speaker number by matching it to the voices it has heard. Two people with similar voices can get swapped for a sentence, usually right where one hands over to the other. In the sample, the first sentence of Arjun's answer at 00:21 came back under Imran's number, while the rest of his answer was correct. The same thing happened with the uncompressed WAV, so the shrinking step doesn't cause it. Renaming in `speakers.json` fixes whole speakers. For a single swapped sentence, edit `transcript.md` by hand before you share it.
- Give 2 language hints, the main language first (`hi-IN,en-IN`). For a Tamil-English team use `ta-IN,en-IN`.
- `codemix` keeps most English in English letters, but common words sometimes come back in Hindi script (`पायलट`, `ग्रेट`). Search in both scripts. (`aliases` don't help here: they are only for people's names. A product name there can put the wrong name on a speaker.)
- Evon's chapters can differ a little between runs on the same transcript. The names never change between runs, because they come from the introductions rule or from your `speakers.json`, not from Evon.

## If something goes wrong

The program checks your files before it uploads anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: Prisma returned 401` or `403 ... Check GNANI_API_KEY.` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into `.env`, or add `--no-llm` to skip chapters. |
| `Error: Evon returned 403. Your key needs LLM access.` | Your Gnani key isn't set up for Evon. | Ask Gnani to turn on Evon for your key, or add `--no-llm`. |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is only ever sent to Gnani. | Put that provider's key after `LLM_API_KEY=` in `.env`. |
| `Error: Evon is busy (...) on all 4 tries. Try again in a minute.` | Evon was overloaded. | Wait a minute and re-run with `--prisma-json out/review/prisma_transcript.json`, so Prisma isn't paid for again. |
| `Error: Evon did not reply with JSON` | Evon sent back something the program couldn't read. | Run the same `--prisma-json` command again. Chapters can differ a little between runs. |
| `Error: <file> is over 10 MB. Install ffmpeg so the script can shrink it` | Your recording is too big to upload as it is. | Install ffmpeg ([how](#4-ffmpeg-for-recordings-over-10-mb)), open a new terminal, and run again. Nothing was billed. |
| `Error: ffprobe could not read <file>. Is it an audio or video file?` | The file is damaged, or isn't audio or video. | Check it plays in a media player. Export it again from the meeting app if not. |
| `Error: <file>: use one of .aac, .amr, ...` | The file type isn't one Prisma accepts. | Use one of the listed types. Most meeting apps export `.mp4` or `.m4a`. |
| `Error: File not found: my_meeting.mp4` (or `my_team.json`) | The file isn't where the command says. | Check the file name and that it is in this folder. |
| `Error: <file> is ... min long: too long to fit 10 MB at 12 kbps.` | The meeting is longer than about 1 hour 45 minutes. | Split it at a break and transcribe each part ([how](#use-your-own-recording)). |
| `Error: <file> is ... h long. Prisma Batch takes up to 4 h per file.` | The recording is over 4 hours. | Split it into parts. |
| `Error: List 1 to 8 attendees in the team file` | [team.json](team.json) has no people, or more than 8. | List between 1 and 8 people under `members`. |
| `Error: Attendee names must be one line each, without '<\|' or '\|>'.` | A name in team.json has a line break or those symbols. | Keep each `name` to plain text on one line. |
| `Error: Missing field 'members' in an input file.` (or `'name'`) | A field is missing or misspelled in team.json. | Compare your file with [the settings table](#the-settings-in-teamjson). |
| `Error: Expecting ',' delimiter: line 6 column 5 ...` (or another `Expecting ...` message) | team.json or speakers.json is not valid JSON: usually a missing comma, an extra comma after the last person, or a missing quote. The line number tells you where to look. | Compare it with [the example](#example-the-sample-teamjson-explained). |
| `Error: Prisma job ... is still ... after 3600s. Re-run later with --job-id to collect it.` | Prisma hadn't finished after an hour of waiting. | Run again later with `--job-id` and the ID shown ([how](#when-prisma-takes-a-long-time)). |
| `Error: Prisma could not transcribe <file>` | Prisma failed on this file, for example because it couldn't tell the voices apart. | Check the recording has clear speech, then run again. |
| `Error: Prisma found no speech in the recording.` | The recording is silent or has no speech Prisma could hear. | Check you picked the right file and that it plays with sound. |
| `Retrying (1 of 3): Prisma returned 429. Waiting 10s.` | Prisma was busy for a moment. | Nothing. The program tries again by itself. |
| `Speaker 4 = not named (no evidence: set it in speakers.json)` | That person never introduced themselves. | Not an error. Type their name in `speakers.json` ([Step 6](#step-6-fill-in-the-missing-names)). |
| `Error: review_script.txt line 3: expected 'NAME: text'` (sample maker) | A line in the script doesn't start with `NAME:`. Common causes: a lowercase name (`Priya:`), a space in the name, or a space before the colon. | Add the speaker's name in CAPITALS and a colon at the start of that line ([rules](#change-the-sample-meeting)). Put `#` in front if it's a note. |
| `Error: review_script.txt line 3: ROHIT is not in the team file.` (sample maker) | A speaker in the script isn't in team.json. | Add them to [team.json](team.json) with a `voice`. |
| `Error: Missing field 'voice' in an input file.` (sample maker) | Someone in team.json has no `voice`. | Add a `voice` from [the 13 voices](#the-13-voices) for every person in team.json. |
| `Error: Unknown audio tag(s) ['sign']` (sample maker) | A tag in the script is misspelled or not supported. | Fix it using the [list of audio tags](#audio-tags-for-the-sample-meeting). |
| `Error: 'Riya' is not a voice this cookbook uses` (sample maker) | A `voice` in team.json is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: review.wav is the sample that comes with this cookbook, so it was not replaced.` (sample maker) | You ran `make_sample_meeting.py` without `--out`. The program stopped before sending anything, so nothing was charged. | Add `--out out/my_review.wav`, as in [Step 8](#step-8-optional-rebuild-the-sample-recording). Add `--force` only if you really want to replace the sample. |

## How it works, in one picture

```mermaid
flowchart LR
  A[meeting recording<br/>+ team.json] --> B[ffmpeg: mono 16 kHz<br/>Opus, under 10 MB]
  B --> C[Prisma Batch<br/>codemix + speaker_names]
  C --> D[names from<br/>introductions]
  D --> E[Evon: chapters]
  E --> F[transcript.md<br/>captions.vtt<br/>talk_time.csv]
  D -.-> G[speakers.json<br/>edit, re-run free]
  G -.-> D
```

Reading it left to right:

1. **The meeting recording and team.json** are the two things you give it. Before anything is sent, the program checks the attendee list and your key, so a mistake costs nothing.
2. **ffmpeg shrinks the recording.** An hour of meeting audio is hundreds of MB, but Prisma takes at most 10 MB per upload. ffmpeg turns it into one-channel, small Opus audio (Opus is a compact audio format made for speech), which keeps voices clear and fits about 1 hour 45 minutes into 10 MB. This happens on your computer, so it's free.
3. **Prisma Batch** transcribes the whole meeting in one job. It tells the voices apart and keeps English words in English letters (`codemix`). It also gets the first 4 names from team.json to help it spell them.
4. **Names from introductions.** Prisma only says "speaker 1", "speaker 2". The program reads the opening round of introductions to put real names on them. When it can't tell, it leaves the number.
5. **Evon: chapters.** Evon reads the named transcript and marks where each new topic starts. You can skip this with `--no-llm`.
6. **The finished files** land in the `out` folder: the transcript, the captions and the talk-time table.
7. **speakers.json** (the dotted arrows) is saved on every run. You fill in any missing names and re-run with `--names`. That goes straight back to the naming step, using Prisma's saved answer, so Prisma isn't paid for again.

## For developers: how the code works

Everything is in one file, [hybrid_transcript.py](hybrid_transcript.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` and `timbre-tags` blocks (top) | Shared by every cookbook. This script doesn't speak, but it uses `run()` and the key checks from `TimbreClient`. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` and `requests.get` for a fake Prisma Batch (a finished job with three speakers) and a fake Timbre that returns a beep as long as the line. Runs `hybrid_transcript.py` or `make_sample_meeting.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. It doesn't fake Evon, so use `--no-llm` with it. |
| `probe_seconds()`, `prepare_upload()` | Measure the recording with ffprobe and shrink it with ffmpeg to mono 16 kHz Opus under 10 MB. Without ffmpeg, a file under 10 MB goes up unchanged. |
| `prisma()` | One Prisma Batch call, about one per second, retried on 429 and 5xx. |
| `transcribe_meeting()`, `fetch_transcript()` | Create the job, start it, poll until it's done, then download the transcript from its pre-signed link. |
| `to_turns()`, `stamp()` | Join back-to-back segments from one speaker into turns, and format times. |
| `spellings()`, `find_name()`, `with_someone()`, `is_intro()`, `intro_at()`, `name_speakers()` | Put names on Prisma's speaker numbers from introductions and from people being addressed by name. |
| `CHAPTER_PROMPT`, `compact()`, `thinking_off()`, `llm_api_key()`, `ask_evon()`, `make_chapters()` | Ask Evon for chapters and keep its answer honest. |
| `vtt_time()`, `write_vtt()` | Write WebVTT captions with a speaker voice span per cue. |
| `talk_time()`, `by_location()`, `write_transcript()` | Talk-time stats, the room-versus-remote line, and `transcript.md`. |
| `main()` | Checks the inputs, then runs the steps above and writes every file. |

[make_sample_meeting.py](make_sample_meeting.py) has the same shared blocks, plus `read_script()` (reads and checks `review_script.txt`), `call_audio()` (the 300 to 3,400 Hz band-pass that makes remote voices sound like a call) and `main()`.

### List who was in the meeting

The team file says who attended and where they sat. `where` is `room` or `remote`. `aliases` are other spellings, because Prisma often writes names in Devanagari (`इमरान`). `voice` is only used to make the sample recording. You can list up to 8 people, which is the most voices Prisma will tell apart (`num_speakers`). Prisma's `speaker_names` takes only 4, so the script sends the first 4 names:

```python
speaker_names = [m["name"] for m in members][:4]  # Prisma takes up to 4; list hard-to-spell names first
```

The sample recording, `review.wav`, is a made-up meeting voiced by Timbre 3 from [review_script.txt](review_script.txt) with `make_sample_meeting.py`, so no real person's voice is in the repo. The script runs the two remote voices through a 300 to 3,400 Hz band-pass filter so they sound like laptop call audio next to the room mic.

### Shrink the recording so an hour fits one upload

Prisma has two ways to send a file. The REST endpoint takes clips up to 30 seconds. Anything longer has to go to Prisma Batch, whatever its size, so this script always uses Batch. Batch takes up to 4 hours of audio per file, but a direct upload is limited to 10 MB. Size is a separate limit from length, and how much audio fits in 10 MB depends on the format:

| Format | About this much fits in 10 MB |
| --- | --- |
| WAV, 48 kHz stereo (a typical meeting-app export) | 55 s |
| WAV, 48 kHz mono | 1.8 min |
| WAV, 16 kHz mono | 5.5 min |
| MP3 or M4A at 128 kbps | 11 min |
| Opus at 24 kbps (what this script makes for short meetings) | 58 min |
| Opus at 12 kbps (what it makes for the longest meetings) | 1 h 55 min |

So an hour of meeting audio from Zoom, Meet or Teams is several hundred MB as WAV and about 55 MB as a 128 kbps M4A. Speech-to-text needs much less than that. The script converts the recording to mono 16 kHz Opus and works out the bitrate from the length, between 12 and 24 kbps, so the file stays under 10 MB:

```python
kbps = min(MAX_KBPS, int(TARGET_BYTES * 8 / seconds / 1000))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(audio), "-vn", "-ac", "1", "-ar", "16000",
                "-c:a", "libopus", "-b:a", f"{kbps}k", "-application", "voip", str(upload)], check=True)
```

That fits up to about 1 h 45 min. `-vn` drops the video track, so you can pass the `.mp4` from your meeting app straight in. If a meeting is longer, split it at a break and transcribe each part. Prisma's docs also describe a presigned upload for files up to 5 GiB (`POST /stt/v3/batch/v2/jobs`). That endpoint returned `404` when this cookbook was tested, so the script doesn't use it yet.

### Transcribe the whole meeting in one Prisma job

The whole meeting goes up as one file. That matters for long meetings: if you cut the audio into pieces, each piece numbers its speakers from scratch, and "Speaker 2" in part one may be someone else in part two. One job keeps the speaker numbers the same from start to end.

```python
config = {
    "model": STT_MODEL,
    "language_code": team.get("language_code", "hi-IN,en-IN"),  # up to 4 hints
    "format": args.format,
    "with_diarization": True,  # fail the file if diarization fails, instead of one long speaker
    "num_speakers": max(len(members), 2),  # an upper bound (up to 8), not a target
    "speaker_names": speaker_names,  # helps Prisma spell the names people say out loud
}
```

- `format: codemix` keeps English words in Latin script (`inventory sync हर घंटे चलता है`), so you can search the transcript for product names and tech words.
- `speaker_names` helps Prisma spell names. It does not label the speakers: segments come back with a `speaker_id` number. Prisma doesn't accept `speaker_names` together with `keyterms` or `topic`.
- The script polls every 15 seconds and waits up to an hour. If it gives up, it prints the job ID; re-run with `--job-id <id>` to collect the finished transcript without uploading again.

### Put names on the speakers

Hybrid meetings usually start with a round of introductions, because people on the call can't see who is in the room. A speaker who says "मैं इमरान, हैदराबाद से" is Imran. The script looks for a team name right next to a cue (`मैं`, `main`, `I'm`, `this is` before it; `here`, `हूँ`, `बोल रही हूँ` after it) at the start of a turn. That evidence counts most. "Kavya, मैं numbers share करता हूँ" and "मैं Kavya को भेज दूँगा" are not introductions, because someone else is speaking. Neither is "मैं Kavya और Imran को भेज दूँगा", but "मैं Kavya और मैं Pune से हूँ" is. After that, "Arjun, numbers बताओ" means the next voice is probably Arjun, and the person who said it is not.

```text
  Speaker 1 = Priya (introduced themselves)
  Speaker 2 = Imran (introduced themselves)
  Speaker 3 = Kavya (introduced themselves)
  Speaker 4 = not named (no evidence: set it in speakers.json)
  Speaker 5 = not named (no evidence: set it in speakers.json)
```

If two speakers have equal evidence for one name, or one speaker for two names, the script leaves them unnamed. The rules can still be wrong when people are only addressed by name, or when one attendee is left for one speaker, so read the reason printed next to each name. People in the room often skip introducing themselves, as Arjun and Meenakshi did in the sample, so some speakers stay `Speaker 4` and `Speaker 5`. Every run writes `speakers.json`. Fill in the missing names after listening to a turn or two:

```json
{"prisma_speaker_id": 4, "label": "Speaker 4", "name": "Arjun", "why": null},
{"prisma_speaker_id": 5, "label": "Speaker 5", "name": "Meenakshi", "why": null}
```

Then rebuild everything from the saved Prisma transcript. This costs no Prisma audio, only the Evon tokens for the chapters:

```bash
python hybrid_transcript.py --prisma-json out/review/prisma_transcript.json --names out/review/speakers.json
```

### Add chapters, captions and talk time

**Chapters.** Nobody reads an hour of transcript from the top. Evon gets the named transcript and returns a chapter at each change of topic. For meetings over 20 minutes it is asked to keep chapters at least 3 minutes long. The script doesn't trust the times blindly: it moves each chapter start to the nearest real turn, drops repeats, and adds an "Opening" chapter if Evon's first chapter starts after 00:00. For a long meeting the transcript is trimmed per turn to stay within about 40,000 characters, so it fits one Evon request.

**Captions.** `captions.vtt` has one cue per Prisma segment, split so no cue runs longer than about 6 seconds or 84 characters, and each cue carries the speaker in a WebVTT voice span:

```text
3
00:00:08.300 --> 00:00:12.020
<v Imran>Hi, मैं इमरान हैदराबाद से join कर रहा हूँ।
```

Load it next to the meeting recording in a video player or your LMS. Players that support voice spans show the name.

**Talk time.** `talk_time.csv` adds up each speaker's seconds and turns, and the transcript adds a room-versus-remote line. In a hybrid meeting, the people on the call are the easiest to talk over, and this line shows it.

`transcript.json` holds the speakers (with the reason for each name), chapters, talk time and every turn. Load it into your wiki, a search index or a meeting app.

### Command-line options

`hybrid_transcript.py`:

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `review.wav` | The meeting recording |
| `--team` | `team.json` | The attendee list |
| `--out` | `out/review` | The folder for the results |
| `--names` | none | An edited `speakers.json` from an earlier run: fixes names for free |
| `--format` | `codemix` | Prisma's output style: `codemix`, `transcribe` or `verbatim`. `codemix` keeps English words in Latin script |
| `--chapter-language` | `English` | The language of the chapter titles |
| `--prisma-json` | none | Reuse a saved `prisma_transcript.json` and skip Prisma |
| `--job-id` | none | Collect a Prisma job that finished after `--timeout`, and skip the upload |
| `--no-llm` | off | Skip Evon: no chapters |
| `--poll` | `15` | Seconds between status checks |
| `--timeout` | `3600` | Give up waiting after this many seconds |

`make_sample_meeting.py`:

| Option | Default | Meaning |
|---|---|---|
| `--script` | `review_script.txt` | The words of the sample meeting |
| `--team` | `team.json` | The attendee list, with a `voice` for each person |
| `--out` | `review.wav` | Where to save the recording. The program won't replace the sample unless you add `--force`. |
| `--force` | off | Replace the sample that comes with this cookbook |

Defaults are found next to the script, so it runs from any folder.

## Privacy

Meeting audio and transcripts can hold personal and confidential information. Tell people they are being recorded and transcribed, keep `out/` and `.env` out of version control (list them in a `.gitignore` file if you use Git), and delete recordings and `upload.ogg` files you no longer need.

## Cost

You pay once per meeting:

- **Prisma** charges by the length of the audio: 70.9 seconds for the sample, 60 minutes for an hour-long meeting.
- **Evon** charges by tokens (small pieces of words): about 660 for the sample. For an hour-long meeting the transcript sent to Evon is capped at about 40,000 characters per request.
- **Timbre 3** isn't used by the main program at all. Making the sample recording with `make_sample_meeting.py` costs 900 Timbre characters, once.

The rates this cookbook uses:

| Service | What it does here | Price |
|---|---|---|
| Prisma Batch (`prisma-v3.0`) | The transcript | ₹20 per hour of audio (about ₹0.33 a minute) |
| Evon (`evon-v3.5`) | The chapters (optional) | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |
| Timbre 3 (`timbre-v3.0`) | Rebuilding the sample recording (optional) | ₹18 per 10,000 characters (₹1.80 per 1,000) |

At these rates, the sample is about ₹0.43 (₹0.39 Prisma, under ₹0.04 Evon). An hour-long meeting is ₹20 of Prisma plus Evon. The sample recording was ₹1.62.

Re-running with `--prisma-json`, for example after fixing names, costs only Evon tokens, and with `--no-llm` it is free. [Step 4](#step-4-test-it-for-free) runs the whole flow free with a pretend Prisma and without Evon.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 24 Nov 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` (for the sample recording), Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Meeting minutes for code-mixed teams**, to turn a short standup into minutes and action items
- **Subtitles for regional creators**, for more on captions from Prisma Batch

<details>
<summary><strong>Full script</strong> (the whole of hybrid_transcript.py, for reading on the web)</summary>

```python hybrid_transcript.py
"""Turn an hour-long hybrid meeting recording into a speaker-attributed transcript, chapters and captions.

Usage:
    python3 hybrid_transcript.py --audio review.wav --team team.json --out out/review
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import time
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

# This script doesn't speak, but it keeps the shared blocks so sync_tags.py keeps run() and the
# key checks the same as every other cookbook.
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

BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
AUDIO_TYPES = {".aac", ".amr", ".flac", ".m4a", ".mp3", ".mp4", ".ogg", ".opus", ".wav", ".webm"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # Prisma Batch direct upload limit per file
TARGET_BYTES = 9.5 * 1024 * 1024  # leave room for the Ogg container
MIN_KBPS, MAX_KBPS = 12, 24  # Opus speech stays clear at 12 kbps; above 24 adds nothing for speech-to-text
MAX_HOURS = 4  # Prisma Batch limit per file
LAST_CALL = [0.0]  # when the last Batch call went out
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
# How people introduce themselves: a cue right before the name ("मैं Kavya", "this is Kavya") or right after it ("Kavya here").
CUE_BEFORE = re.compile(r"(?:^|[\s,.।!?])(?:मैं|(?<!the )main|mai|i['’]?m|i am|this is|my name(?: is|['’]s)|मेरा नाम|mera naam|myself)[\s,:–-]+"
                        r"(?:(?:हूँ|हूं|hoon|is|है|hai)\s+)?(?:(?:यहाँ|यहां|yahan)\s+)?(?:\S+\s+(?:office\s+)?(?:से|se)\s+)?"
                        r"(?:(?:बोल|bol) \S+ (?:हूँ|हूं|hoon)\s+)?$", re.I)
CUE_AFTER = re.compile(r"^\s+(?:हूँ|हूं|hoon|(?:बोल|bol) (?:रहा|रही|raha|rahi)(?!\s+(?:है|हैं|थ|हो|hai|tha|thi|ho\b))|speaking|this side"
                       r"|(?:from (?:\S+ ){1,3})?here(?=\s*(?:$|[,.।!]|from\b|से)))", re.I)
# "मैं Kavya को भेज दूँगा" and "I'm Kavya's manager" talk about Kavya: the word after the name shows it.
NOT_INTRO = re.compile(r"^\s*(?:['’]s\b|\?|(?:(?:जी|ji)\s+)?(?:को|से|का|की|के|ने|पर|वाल\S*|"
                       r"ko|se|ka|ki|ke|ne)(?=[\s,.।!?]|$))", re.I)


# ---------- Step 1: shrink the recording so an hour fits one upload ----------

def probe_seconds(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        raise ValueError(f"ffprobe could not read {path.name}. Is it an audio or video file?") from None


def prepare_upload(audio: Path, out_dir: Path) -> tuple[Path, float]:
    """Return a file Prisma Batch accepts in one direct upload, and the recording's length.

    A 60-minute meeting recorded at 48 kHz stereo is about 650 MB. Mono 16 kHz Opus at 12 to 24 kbps
    keeps the voices clear for speech-to-text and fits up to about 1 h 45 min in 10 MB.
    """
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        if audio.stat().st_size <= MAX_UPLOAD_BYTES:  # small enough already: send it as it is
            print(f"  ffmpeg not found; {audio.name} is under 10 MB, so it goes up unchanged")
            return audio, 0.0
        raise ValueError(f"{audio.name} is over 10 MB. Install ffmpeg so the script can shrink it "
                         "(macOS: brew install ffmpeg; Ubuntu: sudo apt install ffmpeg; Windows: winget install Gyan.FFmpeg).")
    seconds = probe_seconds(audio)
    if seconds > MAX_HOURS * 3600:
        raise ValueError(f"{audio.name} is {seconds / 3600:.1f} h long. Prisma Batch takes up to {MAX_HOURS} h per file.")
    kbps = min(MAX_KBPS, int(TARGET_BYTES * 8 / seconds / 1000))
    if kbps < MIN_KBPS:
        raise ValueError(f"{audio.name} is {seconds / 60:.0f} min long: too long to fit 10 MB at {MIN_KBPS} kbps. "
                         "Split it at a break (ffmpeg -ss/-t) and transcribe each part.")
    out_dir.mkdir(parents=True, exist_ok=True)
    upload = out_dir / "upload.ogg"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(audio), "-vn", "-ac", "1", "-ar", "16000",
                    "-c:a", "libopus", "-b:a", f"{kbps}k", "-application", "voip", str(upload)], check=True)
    size = upload.stat().st_size
    if size > MAX_UPLOAD_BYTES:
        raise ValueError(f"{upload.name} came out at {size / 1e6:.1f} MB, over the 10 MB upload limit.")
    print(f"  {audio.name}: {seconds / 60:.1f} min, {audio.stat().st_size / 1e6:.1f} MB "
          f"-> {upload.name} at {kbps} kbps, {size / 1e6:.2f} MB")
    return upload, seconds


# ---------- Step 2: Prisma Batch, one job per meeting ----------

def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Batch API call, retried on 429 and 5xx like the Timbre client."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_CALL[0] = time.monotonic()
        try:
            response = getattr(requests, method)(url, headers=headers, timeout=300, **kwargs)
        except requests.RequestException as err:
            raise ValueError(f"Could not reach Prisma: {err.__class__.__name__}") from None
        if response.status_code in (200, 201, 202):
            return response.json()
        if response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"Prisma returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        wait = 10 * attempt
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {wait}s.")
        time.sleep(wait)


def transcribe_meeting(audio: Path, config: dict, key: str, poll: float, timeout: float) -> dict:
    """Send one recording to Prisma Batch and return its transcript document."""
    with open(audio, "rb") as f:
        job = prisma("post", BATCH_URL, key, files=[
            ("config", (None, json.dumps(config), "application/json")),
            ("files", (audio.name, f.read())),  # the extension tells Prisma the format
        ])
    job_id = job["job_id"]
    prisma("post", f"{BATCH_URL}/{job_id}/start", key)  # a job does nothing until it is started
    print(f"  Prisma job {job_id} started")

    began = time.monotonic()
    while True:
        status = prisma("get", f"{BATCH_URL}/{job_id}", key)["status"]
        if status in DONE:
            break
        if time.monotonic() - began > timeout:
            raise ValueError(f"Prisma job {job_id} is still {status} after {timeout:.0f}s. "
                             "Re-run later with --job-id to collect it.")
        time.sleep(poll)  # the docs ask for 10 s or more between polls
    print(f"  Prisma job {status.lower()} in {time.monotonic() - began:.0f}s")
    return fetch_transcript(job_id, key, status, audio.name)


def fetch_transcript(job_id: str, key: str, status: str, name: str) -> dict:
    files = prisma("get", f"{BATCH_URL}/{job_id}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        detail = files[0].get("error_message") if files else "no files in the job"
        raise ValueError(f"Prisma could not transcribe {name} ({status}): {detail}")
    return prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour


def to_turns(segments: list[dict]) -> list[dict]:
    """Join back-to-back segments from the same speaker into one turn. Drops no-speech segments."""
    turns = []
    for seg in segments:
        text = (seg.get("text") or "").strip()
        if not text or seg.get("speaker_id", -1) < 0:
            continue
        if turns and turns[-1]["speaker_id"] == seg["speaker_id"]:
            turns[-1]["text"] += " " + text
            turns[-1]["end"] = seg["end_time"]
        else:
            turns.append({"speaker_id": seg["speaker_id"], "start": seg["start_time"],
                          "end": seg["end_time"], "text": text})
    return turns


def stamp(seconds: float, hours: bool = False) -> str:
    h, rest = divmod(int(seconds), 3600)
    return f"{h}:{rest // 60:02d}:{rest % 60:02d}" if hours or h else f"{rest // 60:02d}:{rest % 60:02d}"


# ---------- Step 3: names from the round of introductions ----------

def spellings(member: dict) -> list[str]:
    return [member["name"], *member.get("aliases", [])]


def find_name(text: str, spelling: str) -> int:
    """Where a name starts in the text, or -1. Aliases cover names Prisma writes in Devanagari (मीनाक्षी)."""
    if spelling.isascii():
        hit = re.search(rf"\b{re.escape(spelling)}\b", text, re.I)
        return hit.start() if hit else -1
    return text.find(spelling)


def with_someone(after: str, others: list[str]) -> bool:
    """True for 'मैं Kavya और Imran को भेज दूँगा', but not for 'मैं Priya और Arjun मेरे साथ हैं' or 'मैं Kavya और मैं Pune से'."""
    second = re.match(r"\s*(?:और|aur|and)\s+(.*)", after, re.I | re.S)
    if not second or not any(second[1].lower().startswith(name.lower()) for name in others):
        return False
    return not re.search(r"मेरे साथ|mere saath|with me|यहाँ|यहां|room|\bhere\b", second[1][:60], re.I)


def is_intro(text: str, at: int, spelling: str, others: list[str] = ()) -> bool:
    """'मैं Imran, Hyderabad से', 'this is Kavya', 'Arjun here': the cue touches the name.

    'Kavya, मैं numbers share करता हूँ' has a cue too, but it is someone else talking to Kavya."""
    before, after = text[:at], text[at + len(spelling):]
    if NOT_INTRO.search(after) or with_someone(after, others):
        return False
    return bool(CUE_BEFORE.search(before) or CUE_AFTER.search(after))


def intro_at(text: str, spelling: str, others: list[str] = ()) -> int:
    """Where someone introduces themselves by this name near the start of a turn, or -1. others: the rest of the team."""
    at = find_name(text, spelling)
    while 0 <= at < 80:
        if is_intro(text, at, spelling, others):
            return at
        rest = find_name(text[at + len(spelling):], spelling)
        at = at + len(spelling) + rest if rest >= 0 else -1
    return -1


def name_speakers(turns: list[dict], members: list[dict]) -> tuple[dict[int, str], dict[int, str]]:
    """Put names on Prisma's speaker numbers.

    Hybrid meetings start with a round of 'who is on the call', so a speaker who says
    'मैं Imran' is Imran (+3). Later, 'Arjun, numbers बताओ' means the next voice is
    probably Arjun (+1) and the person who said it is not (-2).
    """
    score: dict[int, dict[str, int]] = {t["speaker_id"]: {m["name"]: 0 for m in members} for t in turns}
    for i, turn in enumerate(turns):
        hits = []  # (position, name, spelling) for each attendee named in this turn
        for m in members:
            found = [(find_name(turn["text"], s), m["name"], s) for s in spellings(m)]
            found = [h for h in found if h[0] >= 0]
            if found:
                hits.append(min(found))
        addressed, introduced = [], False
        for at, name, spelling in sorted(hits):
            # People introduce themselves near the start of their turn, and only once per turn.
            member = next(m for m in members if m["name"] == name)
            others = [s for m in members if m["name"] != name for s in spellings(m)]
            if not introduced and any(intro_at(turn["text"], s, others) >= 0 for s in spellings(member)):
                score[turn["speaker_id"]][name] += 3
                introduced = True
            else:
                score[turn["speaker_id"]][name] -= 2
                addressed.append(name)
        if len(addressed) == 1 and i + 1 < len(turns) and turns[i + 1]["speaker_id"] != turn["speaker_id"]:
            score[turns[i + 1]["speaker_id"]][addressed[0]] += 1
    names, why, unclear = {}, {}, set()
    pairs = sorted(((s, spk, name) for spk, row in score.items() for name, s in row.items() if s > 0), reverse=True)
    for s, spk, name in pairs:  # strongest evidence first, each name used once
        if spk in names or name in names.values() or spk in unclear or name in unclear:
            continue
        rivals = [(spk2, name2) for s2, spk2, name2 in pairs if s2 == s and (spk2 == spk) != (name2 == name)
                  and spk2 not in names and name2 not in names.values()]
        if rivals:  # equal evidence, such as two people for one name: leave them for you to fill in
            unclear.update((spk, name), *rivals)
            continue
        names[spk] = name
        why[spk] = "introduced themselves" if s >= 3 else f"answered when addressed by name ({s}x)"
    left_spk = [spk for spk in score if spk not in names]
    left_names = [m["name"] for m in members if m["name"] not in names.values()]
    if len(left_spk) == 1 and len(left_names) == 1 and score[left_spk[0]][left_names[0]] >= -2:
        names[left_spk[0]], why[left_spk[0]] = left_names[0], "the only attendee left"
    return names, why


# ---------- Step 4: chapters with Evon, so an hour is easy to navigate ----------

CHAPTER_PROMPT = (
    "You split a meeting transcript into chapters so people can jump to the part they need. "
    "The transcript mixes Hindi and English. Start a chapter at the opening (introductions, small talk) "
    "and a new one each time the meeting moves to a new topic or agenda item. A topic usually runs over "
    "several turns and speakers, so a reply, a question or a follow-up stays in the current chapter.{length} "
    "Never more than 15 chapters. "
    "Titles are 2 to 6 words in {language}, keeping product and tech words as the team said them. "
    'Reply with JSON only, with each start copied from the [mm:ss] of the line where the chapter begins, like: '
    '{{"chapters": [{{"start": "00:00", "title": "Introductions"}}, {{"start": "04:12", "title": "Q3 sales numbers"}}]}}'
)
LONG_MEETING = " In a long meeting, keep chapters at least 3 minutes long; merge small side topics into their neighbours."


def compact(turns: list[dict], label, limit: int = 40000) -> str:
    """The transcript for Evon, trimmed so an hour-long meeting stays well inside one request."""
    width = 400
    while True:
        lines = [f"[{stamp(t['start'])}] {label(t)}: {t['text'][:width]}" for t in turns]
        text = "\n".join(lines)
        if len(text) <= limit or width <= 80:
            return text[:limit]
        width = int(width * 0.7)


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

    for attempt in range(1, TRIES + 1):
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.1,
                **thinking_off(),  # Evon thinks by default; chapter titles don't need it
                response_format={"type": "json_object"},  # keeps the reply a single, complete JSON object
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == TRIES:  # Evon allows about 1 request per second, so a quick retry usually works
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {TRIES} tries. Try again in a minute.") from None
            time.sleep(2 * attempt)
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
        return json.JSONDecoder().raw_decode(reply, start)[0] if start >= 0 else {}
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None


def parse_stamp(value: str) -> float | None:
    parts = re.findall(r"\d+", str(value))
    if not 2 <= len(parts) <= 3:
        return None
    seconds = 0
    for p in parts:
        seconds = seconds * 60 + int(p)
    return float(seconds)


def make_chapters(reply: dict, turns: list[dict]) -> list[dict]:
    """Keep Evon's chapters honest: snap each start to a real turn, sort, drop repeats, start at 0."""
    starts = [t["start"] for t in turns]
    chapters = {}
    for ch in reply.get("chapters", []) if isinstance(reply.get("chapters"), list) else []:
        at, title = parse_stamp(ch.get("start", "")), str(ch.get("title", "")).strip()[:60]
        if at is None or not title:
            continue
        index = min(range(len(starts)), key=lambda i: abs(starts[i] - at))
        chapters.setdefault(index, title)
    if not chapters:
        return []
    ordered = sorted(chapters.items())
    if ordered[0][0] != 0:
        ordered.insert(0, (0, "Opening"))  # everything before Evon's first chapter
    return [{"turn": i, "start": starts[i], "title": title} for i, title in ordered]


# ---------- Step 5: write the files ----------

def vtt_time(seconds: float) -> str:
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def write_vtt(path: Path, segments: list[dict], speaker_of) -> int:
    """WebVTT captions with a <v Name> voice span per cue, split so no cue runs longer than about 6 s."""
    lines, cues = ["WEBVTT", ""], 0
    for seg in segments:
        text = (seg.get("text") or "").strip()
        if not text or seg.get("speaker_id", -1) < 0:
            continue
        words = text.split()
        start, end = float(seg["start_time"]), float(seg["end_time"])
        pieces = max(1, round((end - start) / 6), -(-len(text) // 84))
        per = -(-len(words) // pieces)
        chunks = [words[i:i + per] for i in range(0, len(words), per)]
        total = sum(len(" ".join(c)) for c in chunks)
        at = start
        for chunk in chunks:
            piece = " ".join(chunk)
            stop = at + (end - start) * len(piece) / total
            safe = piece.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            cues += 1
            lines += [str(cues), f"{vtt_time(at)} --> {vtt_time(stop)}", f"<v {speaker_of(seg['speaker_id'])}>{safe}", ""]
            at = stop
    save_text(path, "\n".join(lines))
    return cues


def talk_time(turns: list[dict], members: list[dict]) -> list[dict]:
    """Seconds, share and turns per speaker. Hybrid meetings often drown out the people on the call."""
    where = {m["name"]: m.get("where", "") for m in members}
    rows: dict[str, dict] = {}
    for t in turns:
        row = rows.setdefault(t["speaker"], {"speaker": t["speaker"], "where": where.get(t["speaker"], "unknown"),
                                             "seconds": 0.0, "turns": 0})
        row["seconds"] += t["end"] - t["start"]
        row["turns"] += 1
    total = sum(r["seconds"] for r in rows.values()) or 1
    for r in rows.values():
        r["share"] = f"{100 * r['seconds'] / total:.0f}%"
        r["seconds"] = round(r["seconds"], 1)
    return sorted(rows.values(), key=lambda r: -r["seconds"])


def by_location(stats: list[dict]) -> str:
    """'room 52%, remote 48%': is the call side getting heard?"""
    total = sum(r["seconds"] for r in stats) or 1
    share: dict[str, float] = {}
    for r in stats:
        share[r["where"] or "unknown"] = share.get(r["where"] or "unknown", 0) + r["seconds"]
    return ", ".join(f"{where} {100 * sec / total:.0f}%" for where, sec in sorted(share.items(), key=lambda x: -x[1]))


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


def write_transcript(path: Path, team: dict, turns: list[dict], chapters: list[dict], stats: list[dict],
                     duration: float) -> None:
    hours = duration >= 3600
    lines = [f"# {team.get('meeting', 'Meeting')}", "",
             f"Recording: {stamp(duration, hours)}. Transcribed by Prisma with speaker labels. "
             "Check names and wording against the recording before you share it.", "", "## Attendees", ""]
    for m in team["members"]:
        lines.append(f"- {m['name']} ({m.get('where', '')}{', ' + m['city'] if m.get('city') else ''})")
    lines += ["", "## Talk time", "", "| Speaker | Where | Time | Share | Turns |", "|---|---|---|---|---|"]
    lines += [f"| {r['speaker']} | {r['where']} | {stamp(r['seconds'])} | {r['share']} | {r['turns']} |" for r in stats]
    lines += ["", f"By location: {by_location(stats)}."]
    if chapters:
        lines += ["", "## Chapters", ""]
        lines += [f"- [{stamp(c['start'], hours)}] {c['title']}" for c in chapters]
    starts = {c["turn"]: c["title"] for c in chapters}
    lines += ["", "## Transcript"]
    for i, t in enumerate(turns):
        if i in starts:
            lines += ["", f"### {starts[i]}"]
        lines += ["", f"**[{stamp(t['start'], hours)}] {t['speaker']}:** {t['text']}"]
    save_text(path, "\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--audio", type=Path, default=HERE / "review.wav")
    parser.add_argument("--team", type=Path, default=HERE / "team.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/review")
    parser.add_argument("--names", type=Path, help="an edited speakers.json from an earlier run: fixes names for free")
    parser.add_argument("--format", default="codemix", choices=["codemix", "transcribe", "verbatim"],
                        help="codemix keeps English words in Latin script, as the team said them")
    parser.add_argument("--chapter-language", default="English")
    parser.add_argument("--prisma-json", type=Path, help="reuse a saved prisma_transcript.json, skip Prisma")
    parser.add_argument("--job-id", help="collect a Prisma job that finished after --timeout, skip the upload")
    parser.add_argument("--no-llm", action="store_true", help="skip Evon: no chapters")
    parser.add_argument("--poll", type=float, default=15, help="seconds between status checks")
    parser.add_argument("--timeout", type=float, default=3600, help="give up waiting after this many seconds")
    args = parser.parse_args()

    # 1. Check everything before uploading, so a mistake costs nothing.
    team = json.loads(args.team.read_text(encoding="utf-8"))
    members = team["members"]
    if not 1 <= len(members) <= 8:
        raise ValueError("List 1 to 8 attendees in the team file (Prisma tells apart up to 8 voices).")
    if any("\n" in m["name"] or "<|" in m["name"] or "|>" in m["name"] for m in members):
        raise ValueError("Attendee names must be one line each, without '<|' or '|>'.")
    speaker_names = [m["name"] for m in members][:4]  # Prisma takes up to 4; list hard-to-spell names first
    fixed = json.loads(args.names.read_text(encoding="utf-8")) if args.names else None
    key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
    llm, usage = None, {"calls": 0, "tokens": 0}
    if not args.no_llm:
        llm_key = llm_api_key()
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI

        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    # 2. Prisma Batch: one diarized, code-mixed transcript for the whole meeting.
    config = {
        "model": STT_MODEL,
        "language_code": team.get("language_code", "hi-IN,en-IN"),  # up to 4 hints
        "format": args.format,
        "with_diarization": True,  # fail the file if diarization fails, instead of one long speaker
        "num_speakers": max(len(members), 2),  # an upper bound (up to 8), not a target
        "speaker_names": speaker_names,  # helps Prisma spell the names people say out loud
    }
    if args.prisma_json:
        doc = json.loads(args.prisma_json.read_text(encoding="utf-8"))
        print(f"  Reusing {args.prisma_json.name}, no Prisma request")
    elif args.job_id:
        doc = fetch_transcript(args.job_id, key, "COMPLETED", args.job_id)
    else:
        if args.audio.suffix.lower() not in AUDIO_TYPES:
            raise ValueError(f"{args.audio.name}: use one of {', '.join(sorted(AUDIO_TYPES))}.")
        upload, _ = prepare_upload(args.audio, args.out)
        doc = transcribe_meeting(upload, config, key, args.poll, args.timeout)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "prisma_transcript.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    segments = doc.get("segments", [])
    turns = to_turns(segments)
    if not turns:
        raise ValueError("Prisma found no speech in the recording.")
    duration = float(doc.get("duration_seconds") or turns[-1]["end"])

    # 3. Who is who: Prisma's speaker numbers, then names from introductions, or your edited speakers.json.
    labels: dict[int, str] = {}
    for t in turns:
        labels.setdefault(t["speaker_id"], f"Speaker {len(labels) + 1}")
    if fixed:
        names = {s["prisma_speaker_id"]: s["name"] for s in fixed if s.get("name")}
        why = {spk: "set in " + args.names.name for spk in names}
    else:
        names, why = name_speakers(turns, members)
    for t in turns:
        t["speaker"] = names.get(t["speaker_id"], labels[t["speaker_id"]])
    for spk, label in labels.items():
        print(f"  {label} = {names.get(spk, 'not named')} ({why.get(spk, 'no evidence: set it in speakers.json')})")

    # 4. Chapters.
    chapters = []
    if llm:
        length = LONG_MEETING if duration > 1200 else ""
        reply = ask_evon(llm, usage, CHAPTER_PROMPT.format(length=length, language=args.chapter_language),
                         compact(turns, lambda t: t["speaker"]))
        chapters = make_chapters(reply, turns)

    # 5. Files.
    stats = talk_time(turns, members)
    speakers = [{"prisma_speaker_id": spk, "label": label, "name": names.get(spk), "why": why.get(spk)}
                for spk, label in labels.items()]
    speakers_path, speakers_text = args.out / "speakers.json", json.dumps(speakers, ensure_ascii=False, indent=2)
    if args.names and speakers_path.exists() and args.names.resolve() == speakers_path.resolve():
        speakers_path.write_text(speakers_text, encoding="utf-8")  # your names, still yours: a later run without --names keeps them
    else:
        save_text(speakers_path, speakers_text)
    (args.out / "transcript.json").write_text(json.dumps({"meeting": team.get("meeting"), "duration_seconds": duration,
                                                         "speakers": speakers, "chapters": chapters, "talk_time": stats,
                                                         "turns": turns}, ensure_ascii=False, indent=2), encoding="utf-8")
    write_transcript(args.out / "transcript.md", team, turns, chapters, stats, duration)
    cues = write_vtt(args.out / "captions.vtt", segments, lambda spk: names.get(spk, labels.get(spk, "Speaker")))
    with open(args.out / "talk_time.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["speaker", "where", "seconds", "share", "turns"])
        writer.writeheader()
        writer.writerows(stats)

    chapter_at = {c["turn"]: c["title"] for c in chapters}
    for i, t in enumerate(turns):
        if i in chapter_at:
            print(f"  -- {chapter_at[i]}")
        print(f"  {stamp(t['start'])}  {t['speaker']:<10} {t['text'][:64]}")
    for r in stats:
        print(f"  talk time  {r['speaker']:<10} {r['where']:<7} {r['seconds']:6.1f} s  {r['share']:>4}  {r['turns']} turn(s)")
    print(f"  by location: {by_location(stats)}")
    prisma_seconds = 0 if (args.prisma_json or args.job_id) else duration
    print(f"Saved transcript.md, captions.vtt ({cues} cues), talk_time.csv, speakers.json, transcript.json to {args.out}. "
          f"Prisma audio: {prisma_seconds:.1f} s. Evon: {usage['calls']} call(s), {usage['tokens']} tokens. "
          "Billable characters: 0")


if __name__ == "__main__":
    run(main)
```

</details>
