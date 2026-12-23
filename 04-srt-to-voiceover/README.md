# SRT to timed voiceover

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a video's subtitle file into one spoken voiceover track, with each line fitted to the moment it appears on screen.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the finished 34-second Hindi voiceover this cookbook makes from the subtitles in [explainer_hi.srt](explainer_hi.srt).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | Under ₹1 to run the sample (324 characters) |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). English works too. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | Only to put the voiceover into a video: the free tool **ffmpeg** ([how](#4-optional-ffmpeg-to-put-the-voiceover-into-your-video)) |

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

## What this does, in plain words

Subtitles for a video usually come as an **SRT file**: a plain text file where each subtitle has a number, a start and end time, and the words. Every subtitle has a **time slot**: the seconds between when it appears and when it disappears.

**You give it one file:**

| File | What's in it | Example |
|---|---|---|
| **The subtitles** (`.srt`) | Every subtitle with its time slot, **already in the language you want to hear**. | `00:00:13,100 --> 00:00:16,000` then `टपकते नल को जल्दी ठीक करवाएँ।` |

It sends each subtitle to Gnani's text-to-speech service (called **Timbre 3**) and gets back spoken audio. Then:

- If a spoken line is too long for its slot, it asks for that line again, **spoken a little faster**.
- It places every line at its subtitle's start time, so the voice matches the video.
- If a line still runs long, the next line waits for it, so two lines never talk over each other.

**You get two things:**

| You get | What it is |
|---|---|
| **The voiceover** (`voiceover.wav`) | One audio file the length of the video, with every line at the right moment and silence in between. |
| **A report** (`voiceover.report.csv`) | A small table that shows, for every subtitle, how long the slot was, how long the spoken line was, and whether it still runs over. It opens in Excel or Google Sheets. |

Use it to dub YouTube explainers or course videos into Indian languages from subtitles you already have. **It voices subtitles. It does not translate them.** If your subtitles are in English and you want a Hindi voice, translate the `.srt` first.

## Why is the sample in Hindi?

**Why Hindi?** Dubbing explainer and course videos into Hindi is one of the most common uses for subtitle voiceovers, and Timbre 3 is built for Indian languages. So the sample is six Hindi subtitles from a short video about saving water at home. It also shows the styling clean-up (an `<i>` in the first line) and two audio tags (`<giggle>` and `<slow>`).

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("Tapakte nal ko jaldi theek karvaayen") can be read in more than one way, so the voice may guess wrong.

**What you can write, and what to expect:**

| What your subtitles are in | Example | Set `--language` to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `टपकते नल को जल्दी ठीक करवाएँ।` | `hi-IN` (the default, so you can leave it out) | **Recommended.** This is what the sample uses and what was tested. |
| **English** | `Get dripping taps fixed quickly.` | `en-IN` (Indian English) | Works. The sample has only been tested in Hindi, so try a short test first ([how](#try-a-short-test-first)). |
| **Hindi, typed in English letters** ("Hinglish" typing) | `Tapakte nal ko jaldi theek karvaayen.` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the subtitles in Hindi script instead (tip below). |
| **Hindi with a few English words** | `अपने फ़ोन पर टाइमर लगाएँ।` | `hi-IN` | Write the English word in Hindi script too (फ़ोन, not "phone") so the whole line is read in one smooth voice. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `nal` in English letters and it turns into `नल` as you go. Paste the result into your subtitle file.

Other Indian languages, such as Tamil (`ta-IN`), Bengali (`bn-IN`) or Marathi (`mr-IN`), are written the same way: in that language's own script, with the matching code after `--language`. These have not been tested with this cookbook either, so try a short test first. Different languages are spoken at different speeds, so check the report for lines that run over.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [srt_to_voiceover.py](srt_to_voiceover.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [explainer_hi.srt](explainer_hi.srt) | **The subtitles.** Six Hindi lines from a short video about saving water at home. | Only to voice your own subtitles ([how](#use-your-own-subtitles)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the finished voiceover sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your voiceover and report are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key (plus ffmpeg, only if you want to mix the voiceover into a video).

## Before you start (one time only)

You need three things, plus one optional tool. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`04-srt-to-voiceover`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Optional: ffmpeg, to put the voiceover into your video

**ffmpeg** is a free tool for joining audio and video. You only need it for [Step 7](#step-7-mix-it-into-your-video). Skip this if you only want the audio.

**Windows** (or download it from [ffmpeg.org/download.html](https://ffmpeg.org/download.html)):

```powershell
winget install ffmpeg
```

Then **close the terminal and open a new one** in this folder, so it can find ffmpeg.

**Mac** (needs [Homebrew](https://brew.sh); or download it from [ffmpeg.org/download.html](https://ffmpeg.org/download.html)):

```bash
brew install ffmpeg
```

**Check that ffmpeg works** (the same command on Windows and Mac):

```bash
ffmpeg -version
```

**You should see** a line starting with `ffmpeg version`.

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

**Windows:**

```powershell
python dry_run.py srt_to_voiceover.py --out out/test_voiceover.wav
```

**Mac:**

```bash
python3 dry_run.py srt_to_voiceover.py --out out/test_voiceover.wav
```

**You should see** one line per subtitle, then a summary:

```text
  cue   1  slot  4.70s  audio  3.76s  speed 1.0
  cue   2  slot  6.90s  audio  5.52s  speed 1.0
  ...
  cue   6  slot  4.80s  audio  3.84s  speed 1.0
Saved out\test_voiceover.wav and test_voiceover.report.csv. 0 cue(s) still over their slot. Billable characters: 324
[dry run] 6 request(s), 324 billable characters
```

On a Mac the file is shown as `out/test_voiceover.wav`, with `/` instead of `\`. `out/test_voiceover.wav` is just beeps, because nothing was really sent. That's expected. The lengths are a guess, so the real run will show slightly different numbers.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python srt_to_voiceover.py
```

**Mac:**

```bash
python3 srt_to_voiceover.py
```

This takes about a minute and costs under ₹1. **You should see** one line per subtitle as it's spoken, then a summary:

```text
  cue   1  slot  4.70s  audio  4.56s  speed 1.0
  cue   2  slot  6.90s  audio  5.76s  speed 1.0
  cue   3  slot  2.90s  audio  2.24s  speed 1.0
  ...
Saved out/voiceover.wav and voiceover.report.csv. 0 cue(s) still over their slot. Billable characters: 324
```

Each line means:

| Part | What it means |
|---|---|
| `cue 1` | The subtitle number. |
| `slot 4.70s` | How long that subtitle is on screen. |
| `audio 4.56s` | How long the spoken line is. |
| `speed 1.0` | Normal speed. `1.2` means the line was spoken faster to fit. |
| `OVER SLOT` | Appears at the end only if the line is still too long, even at the fastest speed. |

### Step 6: Listen to your result and read the report

Open the `out` folder inside this folder. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **voiceover.wav** | The full voiceover. | Double-click to play. It should sound like [sample.mp3](sample.mp3). |
| **voiceover.report.csv** | The report: one row per subtitle. | Double-click to open in Excel, or upload it to Google Sheets. |

The report's columns:

| Column | What it means |
|---|---|
| `cue` | The subtitle number |
| `slot_s` | How long the subtitle is on screen, in seconds |
| `audio_s` | How long the spoken line is, in seconds |
| `speed` | The speed used. `1.0` is normal. `1.2` is the faster take. |
| `late_by_s` | How many seconds late the line started, because the line before it ran long. `0.0` means on time. |
| `overruns_slot` | `True` if the line is still longer than its slot |
| `text` | The words that were spoken |

Lines marked `True` under `overruns_slot` need a shorter subtitle or a longer slot. **Fix those in the `.srt` file and run again.**

> If the Hindi text in the report looks like strange symbols in Excel, open the file in Notepad or Google Sheets instead. The file itself is fine.

### Step 7: Mix it into your video

This step is optional and needs [ffmpeg](#4-optional-ffmpeg-to-put-the-voiceover-into-your-video). **Put your video in this folder and rename it `video.mp4`**, then run this one line (the same command on Windows and Mac). It keeps the video's original sound quietly in the background (at 20% volume) and lays the voiceover on top:

```bash
ffmpeg -i video.mp4 -i out/voiceover.wav -filter_complex "[0:a]volume=0.2[bg];[bg][1:a]amix=inputs=2:duration=first[a]" -map 0:v -map "[a]" -c:v copy dubbed.mp4
```

The dubbed video is saved as `dubbed.mp4` in this folder. Double-click it to watch.

> This command expects the video to have a sound track. Mixing was not tested as part of this cookbook's free test, so check `dubbed.mp4` before you share it.

## Make it your own

### Use your own subtitles

You need an `.srt` file **in the language you want to hear**. Most video editors and YouTube Studio can export one. You can also write one by hand in any text editor (Notepad, TextEdit, VS Code).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The rules for every subtitle

| Part | How to write it | Example | Spoken? |
|---|---|---|---|
| **Number** | The subtitle number, on its own line. | `3` | No |
| **Time line** | Start time, ` --> `, end time. Each time is hours:minutes:seconds,milliseconds. | `00:00:13,100 --> 00:00:16,000` | No. Sets the time slot. |
| **Text** | The words to speak, on the lines under the time line. It can run over more than one line. | `टपकते नल को जल्दी ठीक करवाएँ।` | **Yes** |
| **Blank line** | One empty line after each subtitle. | | No. **Required** between subtitles. |

**Styling is removed for you.** Subtitle styling such as `<i>`, `<b>`, `<u>`, `<font color=...>` and `{\an8}` is taken out before anything is spoken, so you don't need to clean it. **Audio tags such as `<pauses>` or `<giggle>` stay in**, so you can direct the voice right in the file. A subtitle with no words left after the styling is removed is skipped.

#### Example: what the sample subtitles sound like

Here are the first two subtitles of [explainer_hi.srt](explainer_hi.srt), with what happens on each line. The left side is exactly what's in the file. The right side (after `->`) is an explanation and is **not** part of the file.

```text
1                                         -> subtitle number, not spoken
00:00:00,500 --> 00:00:05,200             -> slot: 0.5 s to 5.2 s, so 4.7 seconds
<i>नमस्ते!</i> आज हम सीखेंगे कि ...         -> <i> and </i> removed; the rest is spoken at 0.5 s
                                          -> blank line: end of this subtitle
2                                         -> subtitle number, not spoken
00:00:05,700 --> 00:00:12,600             -> slot: 5.7 s to 12.6 s, so 6.9 seconds
ब्रश करते समय नल बंद रखें। <pauses> ...     -> spoken at 5.7 s, with a short pause in the middle
```

If a spoken line is longer than its slot, it is spoken again at speed 1.2. If it is still too long, the next subtitle starts a little late and the report shows it.

#### A blank template to start from

Copy this into a new file, then replace the times and words. This one is in English, so add `--language en-IN` when you run it (see [Change the voice or the language](#change-the-voice-or-the-language)).

```text
1
00:00:00,500 --> 00:00:05,500
Welcome! Today we'll learn three ways to save water.

2
00:00:06,000 --> 00:00:13,000
First, turn off the tap while you brush. <pauses> It saves litres every day.

3
00:00:13,500 --> 00:00:16,500
<slow> Small habits, big change.
```

**Rule of thumb for slot length:** in the sample's real run, Hindi speech took about 0.08 to 0.1 seconds per character, so a 40-character line needs a slot of about 3.5 to 4 seconds. Tags count as characters too.

#### Run your own subtitles

Save your file in this folder, say as `my_video.srt`, and run:

**Windows:**

```powershell
python srt_to_voiceover.py --srt my_video.srt --out out/my_video.wav
```

**Mac:**

```bash
python3 srt_to_voiceover.py --srt my_video.srt --out out/my_video.wav
```

Your voiceover is saved as `out/my_video.wav`, and the report as `out/my_video.report.csv`.

To test your subtitles for free first, put `dry_run.py` before `srt_to_voiceover.py`, the same way as in [Step 4](#step-4-test-it-for-free):

**Windows:**

```powershell
python dry_run.py srt_to_voiceover.py --srt my_video.srt --out out/test_my_video.wav
```

**Mac:**

```bash
python3 dry_run.py srt_to_voiceover.py --srt my_video.srt --out out/test_my_video.wav
```

#### Try a short test first

Before a whole video in a new language or with a new voice, make a tiny `.srt` with just two subtitles, run it for real (it costs a few paise), and listen. If it sounds right, do the rest.

### Change the voice or the language

The sample uses the voice **Vasudha** in **Hindi** (`hi-IN`). To change either one, add `--voice` and `--language` to the command:

**Windows:**

```powershell
python srt_to_voiceover.py --srt my_video.srt --voice Shivani --language hi-IN --out out/my_video.wav
```

**Mac:**

```bash
python3 srt_to_voiceover.py --srt my_video.srt --voice Shivani --language hi-IN --out out/my_video.wav
```

| Option | What it means | Rules |
|---|---|---|
| `--voice` | The voice that reads every line. | One of the [13 voices](#the-13-voices). Spelling and capital letters matter. If you leave it out, the voice is Vasudha. |
| `--language` | The language your subtitles are written in. | `hi-IN` for Hindi or `en-IN` for Indian English, or another code such as `ta-IN` (Tamil). If you leave it out, it is `hi-IN`. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

You can add `--voice` and `--language` to the free test the same way. Just put `dry_run.py` before `srt_to_voiceover.py`.

#### The 13 voices

Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops and shows you the list.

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

Put a tag in angle brackets where the voice should change: `<slow> छोटी आदतें, बड़ा बदलाव।`. The effect lasts until the next tag or the end of the subtitle.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Audio tag tips for voiceover

- **Tags add length.** A `<pauses>` adds roughly 0.4 to 0.7 seconds, so leave room for it in tight subtitles.
- **`<slow>` on the final line** of a video gives it a natural sign-off.
- **Don't change the tone to make a line fit.** Let the program speed it up, or shorten the subtitle instead, since a different delivery changes the feel as well as the pace.

## If something goes wrong

The program checks your subtitles for bad tags before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: File not found: my_video.srt` | The program can't find your subtitle file. | Check the file is in this folder and the name after `--srt` matches it exactly. |
| `No subtitle cues found.` | The file has no subtitles in the SRT layout. | Check each subtitle has a time line like `00:00:05,700 --> 00:00:12,600` with text under it. See [the rules for every subtitle](#the-rules-for-every-subtitle). |
| `Error: Two subtitles are joined together near '00:00:00,500 --> 00:00:05,200'.` | The blank line between two subtitles is missing. The program stops before anything is charged. | Put one empty line after every subtitle's text, near the time shown. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in your subtitles is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: Unknown audio tag(s) ['/s', 's']` (or another short name) | The file uses subtitle styling the program doesn't remove, such as `<s>` (strikethrough). Only `<i>`, `<b>`, `<u>`, `<font>` and `{\...}` are removed. | Delete that styling from the `.srt` file. |
| `Error: 'utf-8' codec can't decode byte` | The file was saved in a format other than plain text UTF-8. | Save it again as plain text, UTF-8 (in TextEdit, choose **Format > Make Plain Text** first). |
| `'Shivani ' is not a voice this cookbook uses` | The name after `--voice` is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `OVER SLOT` at the end of a cue line | Not an error. That line is still too long for its slot, even spoken faster. | Shorten that subtitle's text, or give it a longer time slot, and run again. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `ffmpeg is not recognized` (Windows) or `command not found: ffmpeg` (Mac) | ffmpeg isn't installed, or the terminal was open before you installed it. | Install it ([how](#4-optional-ffmpeg-to-put-the-voiceover-into-your-video)), then close and reopen the terminal. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice sounds wrong or reads Hindi words like English | The subtitles are Hindi typed in English letters, or `--language` doesn't match the subtitles. | Write Hindi in Hindi script and check `--language`. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[explainer_hi.srt<br/>the subtitles] --> B[Read each subtitle<br/>and remove styling]
  B --> C[Speak it<br/>at normal speed]
  C --> D{Fits its slot?}
  D -- no --> E[Speak it again<br/>a little faster]
  D -- yes --> F[Place it at its<br/>start time]
  E --> F
  F --> G[out/voiceover.wav]
  F --> H[voiceover.report.csv]
```

Reading it left to right:

1. **The subtitles** are the file you give it.
2. **Read each subtitle and remove styling.** The program reads each subtitle's time slot and text, takes out styling like `<i>`, and checks the audio tags before spending anything.
3. **Speak it at normal speed.** Each subtitle goes to Timbre 3 on its own and comes back as a short audio clip. The program measures how long it is.
4. **Fits its slot?** It compares the clip's length with the subtitle's time slot.
5. **Speak it again, faster.** If the clip is too long, it asks for the same line again at speed 1.2. This second request is billed too.
6. **Place it at its start time.** Each clip goes in at its subtitle's start time. If the line before is still playing, it waits, so lines never overlap.
7. **The voiceover and the report** land in the `out` folder.

## For developers: how the code works

Everything is in one file, [srt_to_voiceover.py](srt_to_voiceover.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. (REST means one request in, one finished audio file back.) It retries empty audio and fixes the WAV header. `SPEEDS` (0.8, 1.0 and 1.2, the only speeds Timbre 3 supports) is set here. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the line (shorter when a faster `speed` is asked for), runs `srt_to_voiceover.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `AUDIO` | The output format: 48 kHz WAV, which matches most video projects. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `read_wav()`, `seconds()`, `write_wav()` | Small helpers to read a clip, measure its length and save a WAV. |
| `TIME_RE`, `STYLE_RE`, `to_seconds()`, `parse_srt()` | Read the SRT file into cues with start, end and spoken text, without the styling. |
| `main()` | Renders each cue, re-renders faster if it overruns, places clips on the timeline, and writes the WAV and the report. |

### How it fits each line

Every subtitle has a time slot. The script renders each line at normal speed and measures it. If the clip is longer than its slot, it renders once more at `speed` 1.2, the fastest Timbre 3 supports. Each clip is placed at its subtitle's start time, and if the previous clip is still playing, it waits so lines never overlap.

### Step 1: Parse the subtitles

Subtitle files often carry styling like `<i>` or `{\an8}`. Those are stripped before anything reaches the API. Audio tags such as `<pauses>` or `<giggle>` stay in, so subtitle writers can direct the delivery right in the file.

```python
# Subtitle styling such as <i>, <b>, <font color=...> and {\an8} is not speech.
STYLE_RE = re.compile(r"</?(?:i|b|u|font)(?:\s[^>]*)?>|\{\\[^}]*\}", re.I)
```

```text explainer_hi.srt
2
00:00:05,700 --> 00:00:12,600
ब्रश करते समय नल बंद रखें। <pauses> इससे हर दिन कई लीटर पानी बचता है।
```

### Step 2: Fit each line to its slot

Every request names the Timbre 3 model, set once as `MODEL` at the top of the script.

```python
if length > slot and slot > 0:  # too long for its slot: speak it again at the fastest speed
    speed = SPEEDS[-1]
    p, frames = render(cue["text"], speed)
    billable += len(cue["text"])  # the retry is billed too
    length = seconds(p, frames)
```

### Step 3: Place clips on the timeline

```python
start = max(cue["start"], cursor)  # never overlap the previous line
placed.append((start, frames))
cursor = start + length
```

The track is then built as one buffer of silence with each clip written in at its start time.

### Step 4: Read the report

`voiceover.report.csv` lists every cue with its slot, the audio length, the speed used and how late it started. Lines marked `overruns_slot` need a shorter subtitle or a longer slot. Fix those in the `.srt` and run again.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--srt` | `explainer_hi.srt` | The subtitle file |
| `--voice` | `Vasudha` | The voice that reads every line |
| `--language` | `hi-IN` | The language of the subtitles |
| `--out` | `out/voiceover.wav` | Where to save the voiceover. The report is saved next to it with `.report.csv` at the end. |

Defaults are found next to the script, so it runs from any folder.

## Cost

Gnani charges ₹18 per 10,000 characters, and tags count as characters (angle brackets included). A line that needs a faster second take is billed twice, so shorter subtitles are cheaper and sound better. The sample is 324 characters, so it costs under ₹1. A 5-minute Hindi voiceover is about 3,750 characters, about ₹6.75. [Step 4](#step-4-test-it-for-free) tells you the count for your own subtitles before you spend anything, though a real run can be a little higher if some lines need a second, faster take. The silence between lines is added on your computer, so it's free.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Listen-to-article for publishers**, for long-form narration without fixed timing
- **Training modules for frontline staff**, to narrate slide decks
- **Subtitles for regional creators**, to make the SRT from a video's audio in the first place
- **Game localisation pipeline**, for a translation step you can reuse before voicing

<details>
<summary><strong>Full script</strong> (the whole of srt_to_voiceover.py, for reading on the web)</summary>

```python srt_to_voiceover.py
"""Turn an .srt subtitle file into one voiceover track that fits each subtitle's time slot.

Usage:
    python3 srt_to_voiceover.py --srt explainer_hi.srt --voice "Vasudha" --language hi-IN --out out/voiceover.wav
"""

from __future__ import annotations

import argparse
import csv
import io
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

AUDIO = AudioConfig(sample_rate=48000)  # matches most video projects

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


def seconds(params, frames: bytes) -> float:
    return len(frames) / (params.framerate * params.sampwidth * params.nchannels)


def write_wav(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames)


TIME_RE = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")
# Subtitle styling such as <i>, <b>, <font color=...> and {\an8} is not speech.
STYLE_RE = re.compile(r"</?(?:i|b|u|font)(?:\s[^>]*)?>|\{\\[^}]*\}", re.I)


def to_seconds(h: str, m: str, s: str, ms: str) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")[:3]) / 1000


def parse_srt(path: Path) -> list[dict]:
    cues = []
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    text = re.sub("[\u200b-\u200d\ufeff](?=\\s|$)", "", text)  # invisible characters left by some editors
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().splitlines()
        timing = next((i for i, line in enumerate(lines) if TIME_RE.search(line)), None)
        if timing is None:
            if all(line.strip().isdigit() for line in lines) or lines[0].startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
                continue  # a number with nothing after it, or a file header or comment: nothing to say
            raise ValueError(f"Can't read the time of the subtitle near {' / '.join(lines)[:80]!r}. "
                             "Its time line must look like 00:00:13,000 --> 00:00:16,000, with no blank line inside the subtitle.")
        if any(TIME_RE.search(line) for line in lines[timing + 1:]):
            raise ValueError(f"Two subtitles are joined together near {lines[timing].strip()!r}. "
                             "Put a blank line between every subtitle in the .srt file.")
        g = TIME_RE.search(lines[timing]).groups()
        spoken = STYLE_RE.sub("", " ".join(lines[timing + 1:])).strip()
        if spoken:
            cues.append({"start": to_seconds(*g[:4]), "end": to_seconds(*g[4:]), "text": spoken})
    return cues


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--srt", type=Path, default=HERE / "explainer_hi.srt")
    parser.add_argument("--voice", default="Vasudha")
    parser.add_argument("--language", default="hi-IN")
    parser.add_argument("--out", type=Path, default=HERE / "out/voiceover.wav")
    args = parser.parse_args()

    cues = parse_srt(args.srt)
    for cue in cues:
        check_tags(cue["text"])

    client = TimbreClient()

    def render(text: str, speed: float):
        audio = client.synthesize(
            text, voice=args.voice, model=MODEL, language=args.language,
            speed=speed, audio_config=AUDIO,
        )
        return read_wav(audio)

    params, placed, report, billable = None, [], [], 0
    cursor = 0.0  # where the previous clip ended
    for n, cue in enumerate(cues, start=1):
        slot = cue["end"] - cue["start"]
        speed = 1.0
        p, frames = render(cue["text"], speed)
        billable += len(cue["text"])
        length = seconds(p, frames)

        if length > slot and slot > 0:  # too long for its slot: speak it again at the fastest speed
            speed = SPEEDS[-1]
            p, frames = render(cue["text"], speed)
            billable += len(cue["text"])  # the retry is billed too
            length = seconds(p, frames)

        params = params or p
        start = max(cue["start"], cursor)  # never overlap the previous line
        placed.append((start, frames))
        cursor = start + length
        drift = round(start - cue["start"], 2)
        report.append({
            "cue": n, "slot_s": round(slot, 2), "audio_s": round(length, 2),
            "speed": speed, "late_by_s": drift, "overruns_slot": length > slot, "text": cue["text"],
        })
        flag = "  OVER SLOT" if length > slot else ""
        print(f"  cue {n:>3}  slot {slot:>5.2f}s  audio {length:>5.2f}s  speed {speed}{flag}")

    if params is None:
        raise SystemExit("No subtitle cues found.")
    bytes_per_second = params.framerate * params.sampwidth * params.nchannels
    frame_size = params.sampwidth * params.nchannels
    track = bytearray(int(cursor * bytes_per_second) + frame_size)
    for start, frames in placed:
        offset = int(start * params.framerate) * frame_size
        track[offset:offset + len(frames)] = frames
    write_wav(args.out, params, bytes(track))

    report_path = args.out.with_suffix(".report.csv")
    with open(report_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(report[0]))
        writer.writeheader()
        writer.writerows(report)
    over = sum(r["overruns_slot"] for r in report)
    print(f"Saved {args.out} and {report_path.name}. {over} cue(s) still over their slot. "
          f"Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
```

</details>
