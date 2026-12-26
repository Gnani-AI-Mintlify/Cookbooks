# Subtitles for regional creators

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn the sound of a Hindi video into subtitle files for YouTube or Instagram, plus a second set written in Latin letters (Hinglish).

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the 52-second sample food vlog this cookbook makes subtitles for: a creator and a stall owner at Indore's Sarafa Bazaar, talking in Hindi with English words mixed in.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹0.34 to run the sample (51.5 seconds of audio) |
| **Difficulty** | Intermediate. The sample is easy to run, but using your own videos means editing a settings file and, for big videos, installing one extra free tool. |
| **Language of the sample** | Hindi with English words mixed in. The subtitles come out in Hindi script (देवनागरी) and, as a second set, in English letters. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | Only for your own big videos: the free tool **ffmpeg**. The sample doesn't need it. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Use it on your own videos](#use-it-on-your-own-videos)
9. [Prisma tips for subtitles](#prisma-tips-for-subtitles)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Accessibility](#accessibility)
14. [Cost](#cost)
15. [Next steps](#next-steps)

## What this does, in plain words

It sends the audio to Gnani's speech-to-text service (called **Prisma**). Prisma writes down what was said and when. Because videos are long, the program uses **Prisma Batch**, the version of Prisma that takes a whole recording at once and works on it in the background.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| **The sound of your video** | An audio file such as `vlog.wav` or `my_video.mp3`, or the video itself if it is under 10 MB. | [vlog.wav](vlog.wav) |
| **A short description of the video** | What it is about, the names and dishes it should spell right, and how many people talk. | [video.json](video.json): `"speakers": 2` |

The program cuts Prisma's text into short subtitles that are easy to read: not too many letters on a line, not too fast, and never mixing two people's words.

**You get, in the `out/vlog` folder:**

| You get | What it is |
|---|---|
| **subtitles.hi.srt** | The Hindi subtitles. **SRT** is the subtitle file type YouTube, Instagram and video editors take. |
| **subtitles.hi.vtt** | The same subtitles as **VTT**, the file type website video players take. |
| **subtitles.hi-Latn.srt** and **.vtt** | The same words in Latin letters (Hinglish), with exactly the same timings. Written by **Evon**, Gnani's AI writing model. You can skip this part. |
| **report.md** | A short report that lists any subtitle you should check by eye before you publish. |

Many viewers read Hindi faster in Latin letters, the way they type on WhatsApp (`aaj hum aaye hain`). That is why there is a second set.

## Why is the sample in Hindi?

**Why Hindi?** A lot of Indian creators make videos in Hindi with English words mixed in ("आज का plan simple है"). Prisma is built for Indian languages and for this kind of mixing. So the sample is a made-up food vlog from Indore's Sarafa Bazaar, with a creator and a stall owner, written the way such a video sounds.

**What the subtitles look like.** The program asks Prisma for its `transcribe` style: Hindi comes back in Hindi script (देवनागरी), English words stay in English letters, and numbers come back as digits. In the sample, "दस बजे" came back as `10:00` and "चालीस रुपये" as `40 रुपये`. Evon then writes a second set in Latin letters: `Aaj hum aaye hain Indore ke Sarafa Bazaar`. It transliterates (same words, different letters). It does not translate.

**What was tested:** the sample vlog, with `language_code` set to `hi-IN,en-IN`, both the Hindi and the Hinglish subtitles. Everything else in the table is **not tested**.

| The video is in | Set `language_code` in [video.json](video.json) to | What to expect |
|---|---|---|
| **Hindi with English words** | `hi-IN,en-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **Only Hindi** | `hi-IN` | **Not tested.** Should work like the sample. |
| **Another Indian language**, such as Tamil | `ta-IN,en-IN` | **Not tested.** The Hindi-script subtitles become that language's script. The Hinglish set is written for Hindi only, so add `--no-hinglish`. |

**If you rebuild the sample recording** ([Step 7](#step-7-optional-rebuild-the-sample-recording)), the lines in [vlog_script.txt](vlog_script.txt) are read aloud by Timbre 3, Gnani's text-to-speech voice, in the **first** language of `language_code`. The voice reads exactly what you write:

| What you write in vlog_script.txt | Example | What to expect |
|---|---|---|
| **Hindi in Hindi script, English words in English letters** | `VENDOR: और जलेबी भी खाकर जाना।` | **Recommended.** This is how the sample was written and tested. |
| **Hindi typed in English letters** ("Hinglish" typing) | `VENDOR: Aur jalebi bhi khaakar jaana.` | **Not recommended, and not tested.** Hindi words may be read like English and sound wrong. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `jalebi` in English letters and it turns into `जलेबी` as you go.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_subtitles.py](make_subtitles.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [video.json](video.json) | **The description of the video:** title, languages, topic, special words, number of speakers and your own spelling fixes. | **Yes, for each new video** ([how](#describe-your-video)) |
| [vlog.wav](vlog.wav) | **The sample recording** the program makes subtitles for. A made-up food vlog with two voices, so no real person is in it. | No |
| [vlog_script.txt](vlog_script.txt) | The words of the sample vlog, one line per speaker. Only used by `make_sample_vlog.py`. | Only to make a different sample ([how](#change-the-sample-vlog)) |
| [make_sample_vlog.py](make_sample_vlog.py) | A helper that made `vlog.wav` from the script, using Gnani's text-to-speech voices. You don't need it for your own videos. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | The sample vlog as an MP3, so you can hear it. | No |
| `out/` | Appears after your first run. Your subtitles and report are saved here, in `out/vlog/`. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons), your API key and (for big videos) ffmpeg.

## Before you start (one time only)

You need three things, plus a fourth only for your own big videos. If you have already done the first three for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **For the Hinglish subtitles, your key also needs access to Evon (LLM access).** If it doesn't have it, you can still make the Hindi subtitles.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`22-regional-subtitles`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. ffmpeg, only for your own big videos

ffmpeg is a free tool for converting audio and video. You need it only to pull a small audio track out of a video over 10 MB ([how](#use-it-on-your-own-videos)). **The sample doesn't need it**, so you can skip this for now.

**Windows:** in the terminal, run:

```powershell
winget install Gyan.FFmpeg
```

Answer `Y` if it asks you to accept the terms. When it finishes, **close the terminal and open a new one** in this folder, so Windows finds the new tool.

**Mac:** first install **Homebrew**, a free tool installer for Mac. Go to [brew.sh](https://brew.sh), copy the one-line command shown on the page, paste it into the terminal and press **Enter**. Then run:

```bash
brew install ffmpeg
```

**Check it worked** (the same command on Windows and Mac). **You should see** a line starting `ffmpeg version`:

```bash
ffmpeg -version
```

Other ways to install it are on [ffmpeg.org/download.html](https://ffmpeg.org/download.html).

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

No quotes and no spaces. **Leave the other lines (the ones starting with `LLM_`) as they are:** they tell the program to use Evon with the same key. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.**

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python dry_run.py make_subtitles.py --no-hinglish --poll 0 --out out/test_vlog
```

**Mac:**

```bash
python3 dry_run.py make_subtitles.py --no-hinglish --poll 0 --out out/test_vlog
```

| Part of the command | Why it's there |
|---|---|
| `--no-hinglish` | Skips Evon. The free test can only pretend to be Prisma, not Evon, so without this the Evon part would be real and would cost a little. |
| `--poll 0` | Stops it from waiting 10 seconds between checks, since the pretend service finishes at once. |
| `--out out/test_vlog` | Keeps the test files apart from your real ones. |

**You should see:**

```text
  Prisma job dry-run-job started
  Prisma job completed in 0s
  001  00:00:00,000   4.2 s  11.4 cps  Good morning. Rohit, / payment API का status बताओ।
  002  00:00:04,600   4.5 s   9.8 cps  PR raise हो गया है। / Farhan, आज review कर दोगे?
  003  00:00:09,500   3.3 s   9.1 cps  हाँ, lunch के बाद review कर लूँगा।
Saved subtitles.hi.srt, subtitles.hi.vtt, cues.json, report.md to out\test_vlog. 3 cues, 0 to check. Prisma audio: 12.8 s. Evon: 0 call(s), 0 tokens. Billable characters: 0
[dry run] 4 request(s), 0 billable characters
```

The subtitles are about a work meeting, not the food vlog. That's expected: the pretend service always sends back the same short made-up transcript. The test only checks that everything on your computer is set up right. On a Mac the folder prints as `out/test_vlog`.

### Step 5: Make the subtitles for real

**Where to type this:** in the same terminal as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python make_subtitles.py
```

**Mac:**

```bash
python3 make_subtitles.py
```

This takes about 20 seconds and costs about ₹0.34. **You should see** each subtitle with its number, start time, how long it stays on screen, its reading speed (`cps`, characters per second) and its Hindi lines. The Hinglish lines are printed underneath. From a real run:

```text
  Prisma job 01a20821-8b42-7efa-951f-d54d2f8f7cf8 started
  Prisma job completed in 6s
  Words changed by "fixes" in video.json: keys -> कीस (1x)
  001  00:00:00,000   3.5 s  11.5 cps  नमस्ते दोस्तों, welcome back to the channel।
                                     Namaste doston, / welcome back to the channel.
  002  00:00:03,549   5.2 s  11.5 cps  आज हम आए हैं इंदौर के सराफा बाज़ार, / जो रात को 10:00 के बाद खुलता है।
                                     Aaj hum aaye hain Indore ke Sarafa Bazaar, / jo raat ko 10:00 ke baad khulata hai.
  ...
  013  00:00:49,563   2.0 s   9.7 cps  मिलते हैं अगले stop पर।
                                     Milte hain agle stop par.
Saved subtitles.hi.srt, subtitles.hi.vtt, subtitles.hi-Latn.srt, subtitles.hi-Latn.vtt, cues.json, report.md to out/vlog. 13 cues, 0 to check. Prisma audio: 51.5 s. Evon: 1 call(s), 800 tokens. Billable characters: 0
```

| Part of a line | Example | What it means |
|---|---|---|
| Number | `002` | The subtitle's number |
| Start time | `00:00:03,549` | Hours:minutes:seconds,milliseconds into the video |
| On screen | `5.2 s` | How long it stays on screen |
| Reading speed | `11.5 cps` | Characters per second. Up to 17 is comfortable. |
| Text | `... / ...` | The two lines of the subtitle, split at `/` |

`Billable characters: 0` means no text-to-speech was used. Prisma and Evon are billed in other ways (see [Cost](#cost)).

**If your key has no Evon access**, make only the Hindi subtitles:

**Windows:**

```powershell
python make_subtitles.py --no-hinglish
```

**Mac:**

```bash
python3 make_subtitles.py --no-hinglish
```

### Step 6: Look at your results

Open the `out` folder, then the `vlog` folder inside it. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **subtitles.hi.srt** | The Hindi subtitles. Upload this to YouTube or Instagram, or load it in your video editor. | Right-click, **Open with**, Notepad (Windows) or TextEdit (Mac). |
| **subtitles.hi.vtt** | The same Hindi subtitles for a website video player. | Same as above. |
| **subtitles.hi-Latn.srt** and **.vtt** | The Hinglish subtitles in Latin letters, with the same timings. Only there if Evon ran. | Same as above. |
| **report.md** | A short check of every subtitle. It lists any that break a rule. | Any text editor. |
| **cues.json** | Every subtitle with its times and checks, for other programs. | Any text editor. You don't need it. |
| **prisma_transcript.json** | What Prisma sent back. Lets you re-cut the subtitles later without paying for Prisma again ([how](#re-cut-without-paying-again)). | You don't need to open it. |
| **hinglish.json** | The Hinglish lines Evon wrote, saved so a re-run doesn't pay for them twice. | You don't need to open it. |

An SRT file is plain text. Each subtitle looks like this:

```text
2
00:00:03,549 --> 00:00:08,789
आज हम आए हैं इंदौर के सराफा बाज़ार,
जो रात को 10:00 के बाद खुलता है।
```

| Line | What it means |
|---|---|
| `2` | The subtitle's number |
| `00:00:03,549 --> 00:00:08,789` | When it shows and when it goes |
| The next one or two lines | The words on screen |

`report.md` for the sample says every subtitle passes:

```text
# Subtitle check: Indore Sarafa Bazaar food walk, part 1

13 cues over 51.5 s. Rules: 42 characters a line, 2 lines, 17 characters a second, 1 to 7 s on screen.

Words changed by `fixes` in video.json: keys -> कीस (1x).

Every cue passes. Cue times inside a Prisma segment are shared out by length, so still watch the file once against the video.
```

To see the subtitles with the sound, play [sample.mp3](sample.mp3) and read `subtitles.hi.srt` along with it. A video player such as VLC can also show an SRT file over a video.

### Step 7 (optional): Rebuild the sample recording

You only need this if you change [vlog_script.txt](vlog_script.txt) and want a new sample recording. It reads the script aloud with two of Gnani's text-to-speech voices (the service is called **Timbre 3**) and saves a new recording.

**7a. Test it for free first.** This writes a beep file to `out/test_vlog.wav`, so your real `vlog.wav` is not touched:

**Windows:**

```powershell
python dry_run.py make_sample_vlog.py --out out/test_vlog.wav
```

**Mac:**

```bash
python3 dry_run.py make_sample_vlog.py --out out/test_vlog.wav
```

**You should see** one line per turn, then the total:

```text
  CREATOR  Riyaa     14.3 s  <excited> नमस्ते दोस्तों, welcome back to the chan
  CREATOR  Riyaa      4.3 s  पहला stop है भुट्टे का कीस। भैया, ये कब से बना रहे
  VENDOR   Prakash   10.6 s  अरे, हमारी दुकान 1985 से है। तीन पीढ़ी से यही काम 
  ...
Saved 51.8 s vlog audio to out\test_vlog.wav. Billable characters: 603
[dry run] 6 request(s), 603 billable characters
```

**7b. Make it for real**, under a new name. This costs 603 characters, about ₹1.09:

**Windows:**

```powershell
python make_sample_vlog.py --out out/my_vlog.wav
```

**Mac:**

```bash
python3 make_sample_vlog.py --out out/my_vlog.wav
```

It prints the same kind of lines, with the real length of each spoken line.

**7c. Make subtitles for the new recording:**

**Windows:**

```powershell
python make_subtitles.py --audio out/my_vlog.wav --out out/my_vlog
```

**Mac:**

```bash
python3 make_subtitles.py --audio out/my_vlog.wav --out out/my_vlog
```

> **The sample is protected.** If you leave out `--out` in 7b, the program stops before sending anything and says `vlog.wav is the sample that comes with this cookbook, so it was not replaced`. To really replace the sample, add `--force`.

## Make it your own

### Describe your video

Open [video.json](video.json) in any text editor (Notepad, TextEdit, VS Code). It tells Prisma what it's listening to, and holds your fixes for next time.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.**

#### The settings in video.json

| Setting | What it means | Rules |
|---|---|---|
| `title` | The name shown at the top of `report.md`. | Any text. |
| `language_code` | The languages spoken. `hi-IN,en-IN` means Hindi with English mixed in. | Up to 4 codes, separated by commas. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| `topic` | One or two sentences about what the video is about. It helps Prisma guess unclear words. Write one per series and reuse it. | **30 to 1,600 characters.** |
| `keyterms` | A short list of names, places, dishes or products Prisma should spell right. | **Up to 200.** Each in quotes, in square brackets. |
| `speakers` | How many different people talk. If it is more than 1, Prisma works out who is speaking when, so one subtitle never mixes two people's words. | A number, no quotes. |
| `voices` | Only used by `make_sample_vlog.py`. Each name on the left matches a speaker in [vlog_script.txt](vlog_script.txt); each name on the right is one of [the 13 voices](#the-13-voices). | Not needed for your own videos. |
| `fixes` | Corrects words Prisma keeps getting wrong: the wrong word on the left, the right one on the right ([more](#fix-a-word-prisma-keeps-mishearing)). | Optional. |
| `spellings` | Sets how Evon writes your names, dishes and places in Latin letters ([more](#control-the-hinglish-spellings)). | Optional. |

#### Example: the sample video.json, explained

The left side is what's in [video.json](video.json), shortened. The right side (after `->`) is an explanation and is **not** part of the file.

```text
{                                                       -> the file starts with {
  "title": "Indore Sarafa Bazaar food walk, part 1",    -> top line of report.md
  "language_code": "hi-IN,en-IN",                       -> Hindi with English mixed in
  "topic": "A Hindi food vlog at Sarafa Bazaar, ...",   -> 30 to 1,600 characters
  "keyterms": ["सराफा बाज़ार", "इंदौर",                    -> words Prisma should spell right
               "भुट्टे का कीस", "जलेबी"],
  "speakers": 2,                                        -> two people talk: a number, no quotes
  "voices": {"CREATOR": "Riyaa", "VENDOR": "Prakash"},  -> only for rebuilding the sample
  "fixes": {"keys": "कीस"},                              -> Prisma heard "keys": change it to कीस
  "spellings": {"भुट्टे का कीस": "bhutte ka kees",       -> how the Hinglish set spells these
                "घी": "ghee", "सराफा": "Sarafa"}           -> last setting: no comma after }
}                                                       -> the file ends with }
```

**JSON rules that trip people up:** keep the quotes around every word, put a comma between settings (but **not** after the last one), and keep every `{` `[` paired with its `}` `]`.

#### A blank template to start from

Copy this into a new file, for example `my_video.json`, in this folder, then replace each part. `fixes` and `spellings` can stay empty (`{}`) until you need them.

```json
{
  "title": "Jaipur street food, part 1",
  "language_code": "hi-IN,en-IN",
  "topic": "A Hindi food vlog in Jaipur's old city. The creator tries pyaaz kachori and lassi and talks to the shop owners.",
  "keyterms": ["जयपुर", "प्याज़ कचौरी", "लस्सी"],
  "speakers": 2,
  "fixes": {},
  "spellings": {}
}
```

Then use it with `--video my_video.json`, as in [Use it on your own videos](#use-it-on-your-own-videos).

### Change the subtitle rules

The program follows common subtitle rules. You can change most of them by adding an option to the command:

| Rule | Default | Option |
|---|---|---|
| Characters per line | 42 | `--max-line` |
| Lines per subtitle | 2 | (fixed) |
| Reading speed | 17 characters a second | `--max-cps` |
| Time on screen | 1 to 7 seconds | `--min-duration`, `--max-duration` |
| Gap between subtitles | 2 frames (0.083 s) | (fixed) |

For example, for Instagram Reels and Shorts, where the subtitles are burned into a narrow video, use shorter lines:

**Windows:**

```powershell
python make_subtitles.py --max-line 32
```

**Mac:**

```bash
python3 make_subtitles.py --max-line 32
```

### Fix a word Prisma keeps mishearing

If Prisma mishears the same word in your videos, add it to `fixes` in [video.json](video.json): **the wrong word on the left, the right one on the right.** In the sample, Prisma heard the dish name "कीस" as the English word "keys", even with it in `keyterms`, so `"fixes": {"keys": "कीस"}` corrects it before the subtitles are made. English words only match as whole words, so `keys` won't change `monkeys`. The program prints every fix that changed something, like `Words changed by "fixes" in video.json: keys -> कीस (1x)`, and lists it in `report.md`, so you notice a fix that doesn't belong to this video.

**Keyterms make a word more likely. Fixes make it certain.**

### Control the Hinglish spellings

`spellings` in [video.json](video.json) tells Evon exactly how to write your names, dishes and places in Latin letters. Evon spelled the dish two different ways in early runs until it was listed as the whole phrase `"भुट्टे का कीस": "bhutte ka kees"`. Keep this list for your channel, so your spellings stay the same across videos.

The Hinglish lines are saved in `out/vlog/hinglish.json`, so a re-run only pays for new or changed lines. If you change `spellings`, the program starts fresh and asks Evon for every line again.

### Make Hindi subtitles only

Add `--no-hinglish` to skip Evon completely, as shown at the end of [Step 5](#step-5-make-the-subtitles-for-real).

### Re-cut without paying again

If you changed a subtitle file by hand after the last run, your version isn't overwritten: it is kept beside the new one with the date and time in its name, such as `subtitles.hi_20260905-101500.srt`. (`.written.json` in the same folder is how the program can tell. Leave it there.)

Every real run saves Prisma's answer as `out/vlog/prisma_transcript.json`. To try different rules on the same video without sending the audio again (so without paying for Prisma again):

**Windows:**

```powershell
python make_subtitles.py --prisma-json out/vlog/prisma_transcript.json --max-line 32
```

**Mac:**

```bash
python3 make_subtitles.py --prisma-json out/vlog/prisma_transcript.json --max-line 32
```

### Change the sample vlog

Open [vlog_script.txt](vlog_script.txt). Each line is one speaker's turn.

| Kind of line | How to write it | Example |
|---|---|---|
| **A turn** | The speaker's name in CAPITALS (letters only, no spaces), a colon, then the words. | `VENDOR: और जलेबी भी खाकर जाना।` |
| **Note to yourself** | Start the line with `#`. Ignored. | `# The vendor speaks next` |
| **Blank line** | Leave it empty. Ignored. | |

**Every name must also be in `voices`** in [video.json](video.json). You can add [audio tags](#audio-tags-for-the-sample-vlog) like `<laugh>` or `<pauses>` to change how a line is spoken. Then follow [Step 7](#step-7-optional-rebuild-the-sample-recording).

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

#### Audio tags for the sample vlog

Put a tag in angle brackets where the voice should change: `CREATOR: <laugh> भैया, ये तो कमाल है!`. The effect lasts until the next tag or the end of the line.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<laughs>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

## Use it on your own videos

**1. Pull a small mono audio track out of the video** with ffmpeg ([install it](#4-ffmpeg-only-for-your-own-big-videos)). Speech needs very little quality, and this keeps an hour of video under the 10 MB upload limit. The same command on Windows and Mac:

```bash
ffmpeg -i my_video.mp4 -vn -ac 1 -ar 16000 -b:a 16k my_video.mp3
```

If your video is already under 10 MB, you can skip this and use the video file itself. The program takes `.aac`, `.amr`, `.flac`, `.m4a`, `.mp3`, `.mp4`, `.ogg`, `.opus`, `.wav` and `.webm`.

**2. Describe the video.** Copy [video.json](video.json) to `my_video.json` (or start from [the blank template](#a-blank-template-to-start-from)), write your own `topic` and `keyterms`, and set `speakers`. **Empty the sample's `fixes` and `spellings`** (`"fixes": {}, "spellings": {}`). They belong to the sample: its fix would turn the word "keys" into "कीस" in your subtitles. Add your own later if Prisma or Evon needs them.

**3. Test it for free** (same terminal, line starts with `(.venv)`). The subtitles will be the pretend work meeting, but your files get checked:

**Windows:**

```powershell
python dry_run.py make_subtitles.py --audio my_video.mp3 --video my_video.json --no-hinglish --poll 0 --out out/test_my_video
```

**Mac:**

```bash
python3 dry_run.py make_subtitles.py --audio my_video.mp3 --video my_video.json --no-hinglish --poll 0 --out out/test_my_video
```

**4. Run it for real:**

**Windows:**

```powershell
python make_subtitles.py --audio my_video.mp3 --video my_video.json --out out/my_video
```

**Mac:**

```bash
python3 make_subtitles.py --audio my_video.mp3 --video my_video.json --out out/my_video
```

**5. Read `out/my_video/report.md`**, then watch the video once with the subtitles on.

**6. Upload.** Upload `subtitles.hi.srt` as the Hindi subtitle track. Upload `subtitles.hi-Latn.srt` as a second track. If your platform has no separate option for Hindi in Latin letters, add it as Hindi and name the track "Hinglish".

The `.vtt` files are for your own website's video player (`<track kind="subtitles" srclang="hi" src="subtitles.hi.vtt">`) and for editors that prefer WebVTT. For Instagram Reels and Shorts, where you burn the subtitles into the video, use a shorter line: `--max-line 32`.

## Prisma tips for subtitles

- **Use `format: transcribe`** (the program already does). It writes numbers and ₹ as digits, which are quicker to read. The other styles are worse for subtitles: `codemix` spells numbers out in Hindi, and `verbatim` writes English words in Hindi letters, which Hinglish-speaking audiences read more slowly.
- **Write one `topic` per series and reuse it.** It can be up to 1,600 characters, so describe the show, the regular guests and the places. Prisma won't take `topic` together with `speaker_names`, so this program uses `topic` and `keyterms`.
- **Keep the `keyterms` list short and specific:** dish names, places, product names, your channel name. Extra context helps some audio and hurts other audio, so compare a run with and without it on one of your own videos.
- **Add a word to `fixes` when Prisma mishears it the same way twice.** Keyterms make a word more likely; fixes make it certain.
- **Music under speech makes the timing looser.** Export the voice track without the background music if your editor can.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: [Errno 1] Operation not permitted: ...` (Mac) | macOS is stopping Python from reading files in Downloads, Desktop or Documents. | Move this folder to somewhere like a `Projects` folder in your home folder. |
| `Error: File not found: ...` | A file name in your command is misspelled, or the file is in another folder. | Check the spelling, and put the file in this folder. |
| `Error: my_video.mov: Prisma Batch takes .aac, .amr, ...` | Prisma doesn't take that file type. | Make an MP3 with ffmpeg ([how](#use-it-on-your-own-videos)). |
| `Error: my_video.mp4 is over 10 MB. Extract mono mp3 audio first` | The file is too big to upload. | Make a small mono MP3 with ffmpeg ([how](#use-it-on-your-own-videos)). |
| `Error: Prisma takes a topic of 30 to 1,600 characters.` | `topic` in your video file is too short or too long. | Write one or two full sentences, or shorten it. |
| `Error: Prisma takes at most 200 keyterms.` | Your `keyterms` list is too long. | Keep only the words Prisma gets wrong. |
| `Error: Expecting ',' delimiter: line 5 column 3 ...` (or another `Expecting ...` message) | Your video file is not valid JSON: usually a missing comma, an extra comma after the last setting, or a missing quote. The line number tells you where to look. | Compare it with [the example](#example-the-sample-videojson-explained). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-hinglish.` | The Evon lines are missing from `.env`. | Copy the `LLM_` lines from [.env.example](.env.example) into `.env`, or add `--no-hinglish`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points to another AI provider, which needs its own key. | Put that provider's key after `LLM_API_KEY=`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Prisma returned 401` or `403` ... `Check GNANI_API_KEY.` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Evon returned 403. Your key needs LLM access.` | Your key can't use Evon. | Ask Gnani to turn on LLM access, or add `--no-hinglish`. |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Retrying (1 of 3): Prisma returned 429. Waiting 10s.` | Prisma is busy for a moment. | Nothing. The program tries again by itself. |
| `Error: Prisma returned 429 on all 4 tries.` or `Error: Evon is busy ... on all 4 tries.` | The service stayed busy. | Wait a minute and run the same command again. If it was Evon, add `--prisma-json out/vlog/prisma_transcript.json`, so you don't pay for Prisma twice. |
| `Error: Could not reach Prisma: ...` | Your computer can't reach Gnani. | Check your internet connection and try again. |
| `Error: Prisma job ... is still ... after 900s. Check it later.` | A long video is taking more than 15 minutes. | Run again with `--timeout 3600` to wait up to an hour. |
| `Error: Prisma could not transcribe ...` | Prisma couldn't read the file. | Make a fresh MP3 with ffmpeg and try again. |
| `Error: Prisma found no speech in the recording.` | The file is silent, or only music. | Check you picked the right file, and that the voice track is in it. |
| `Error: Evon did not reply with JSON` | Evon sent back an answer the program couldn't read. The lines already done, and Prisma's answer, are saved. | Run it again with `--prisma-json out/vlog/prisma_transcript.json`, so you don't pay for Prisma twice. |
| `2 Hinglish line(s) did not check out; asking Evon once more` | Some Hinglish lines still had Hindi letters or missing words. | Nothing. If they still fail, `report.md` lists them for you to fix by hand. |
| `CHECK:` at the end of a line, or cues listed in `report.md` | That subtitle breaks a rule, for example fast speech straight into the next line. | Fix it by hand in your editor, or shorten the words. |
| `Error: vlog_script.txt line 3: expected 'NAME: text'` (Step 7) | A line in the sample script doesn't start with `NAME:`. Common causes: a lowercase name, a space in the name, or a space before the colon. | Add the speaker's name in CAPITALS and a colon ([rules](#change-the-sample-vlog)). Put `#` in front if it's a note. |
| `Error: vlog_script.txt line 3: GUEST has no voice in the video file.` (Step 7) | A speaker is missing from `voices` in [video.json](video.json). | Add them, with the same spelling in CAPITALS. |
| `Error: Missing field 'voices' in an input file.` (Step 7) | The video file has no `voices`, which only the sample maker needs. | Add `voices` as in [the example](#example-the-sample-videojson-explained). |
| `Error: Unknown audio tag(s) ['laughs']` (Step 7) | A tag in the sample script is misspelled. | Use one of the [13 tags](#audio-tags-for-the-sample-vlog). |
| `'Riya' is not a voice this cookbook uses` (Step 7) | A voice name in `voices` is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: vlog.wav is the sample that comes with this cookbook, so it was not replaced.` (Step 7) | You ran `make_sample_vlog.py` without `--out`. The program stopped before sending anything, so nothing was charged. | Add `--out out/my_vlog.wav`, as in [Step 7](#step-7-optional-rebuild-the-sample-recording). Add `--force` only if you really want to replace the sample. |

## How it works, in one picture

```mermaid
flowchart LR
  A[vlog.wav<br/>+ video.json] --> B[Prisma Batch<br/>transcribe + topic + keyterms]
  B --> C[timed segments<br/>per speaker]
  C --> D[cues: 42 chars a line,<br/>2 lines, 17 chars/s]
  D --> E[subtitles.hi.srt / .vtt]
  D --> F[Evon: same words<br/>in Latin script]
  F --> G[subtitles.hi-Latn.srt / .vtt]
  D --> H[report.md]
```

Reading it left to right:

1. **vlog.wav and video.json** are the recording and its description that you give it. The program checks both before it sends anything.
2. **Prisma Batch.** The recording is uploaded to Prisma with your topic and keyterms. The program waits, checking every 10 seconds, until Prisma has finished.
3. **Timed segments per speaker.** Prisma sends back the words in pieces, each with a start time, an end time and who said it. A piece is usually 3 to 12 seconds of one person talking.
4. **Cues.** A cue is one subtitle on screen. The program cuts each piece into cues of at most 2 lines of 42 characters, slow enough to read at 17 characters a second.
5. **subtitles.hi.srt and .vtt.** The Hindi subtitles, saved in both file types.
6. **Evon: same words in Latin script.** Evon rewrites each Hindi cue in Latin letters, without translating it.
7. **subtitles.hi-Latn.srt and .vtt.** The Hinglish subtitles, with exactly the same timings as the Hindi ones.
8. **report.md.** A check of every cue, listing any you should look at before you publish.

## For developers: how the code works

The main program is one file, [make_subtitles.py](make_subtitles.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | The shared Timbre 3 client and `run()`, which turns errors into one clear line. This script only uses it to check `GNANI_API_KEY`. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` and `requests.get` for a fake Prisma Batch (a finished job with three speakers) and a fake Timbre that returns a beep as long as the line. Runs `make_subtitles.py` or `make_sample_vlog.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. It doesn't fake Evon, so use `--no-hinglish` with it. |
| `pace()`, `prisma()` | Keep Prisma and Evon calls about 1 second apart, and retry on 429 and 5xx. |
| `transcribe()` | Creates a Prisma Batch job, starts it, polls until it's done, and downloads the transcript. |
| `width()`, `split_to_fit()`, `halve()`, `break_lines()` | Count visible characters, cut text to fit, and break a cue into two balanced lines. |
| `apply_fixes()`, `fixes_used()`, `capitalise()` | Apply your `fixes`, list the ones that changed something, and start each sentence with a capital letter. |
| `segments_to_cues()`, `fix_timing()`, `check_cue()` | Turn Prisma segments into cues, adjust their timing, and list any rule a cue still breaks. |
| `write_srt()`, `write_vtt()` | Write the subtitle files. |
| `HINGLISH_PROMPT`, `ask_evon()`, `latin_problem()`, `to_hinglish()` | Ask Evon for Latin-script lines, check each one, and retry the ones that fail. |
| `main()` | Checks the inputs, then runs every step and writes the files and the report. |

[make_sample_vlog.py](make_sample_vlog.py) reads [vlog_script.txt](vlog_script.txt), checks every tag, sends each line to Timbre 3 with the voice from `voices`, and joins the clips with 0.6 seconds of silence between them.

### Step 1: Describe the video

`video.json` tells Prisma what it's listening to and holds your fixes for next time.

- `topic` and `keyterms` are Prisma context: what the video is about, and the places, dishes and names it should spell right. Prisma accepts them together. Write one `topic` per series and reuse it.
- `speakers` turns on diarization (working out who is speaking when) when it is more than 1, so a cue never mixes two people's words.
- `fixes` and `spellings` are explained in Steps 3 and 5.
- `voices` is only used to make the sample recording.

The sample recording, `vlog.wav`, is a made-up vlog voiced by Timbre 3 from [vlog_script.txt](vlog_script.txt) with `make_sample_vlog.py`, so no real person's voice is in this folder. Rebuilding it costs 603 billable characters.

### Step 2: Get timed segments from Prisma Batch

The REST endpoint takes clips up to 30 seconds, and videos are longer, so the script uses the Batch API (up to 4 hours per file): create a job with the file and a config, start it, poll, then download the transcript from a link that works for 1 hour.

```python
config = {
    "model": STT_MODEL,
    "language_code": video.get("language_code", "hi-IN,en-IN"),  # up to 4 hints
    "format": "transcribe",  # digits and ₹ read faster on screen than spelled-out numbers
    "with_diarization": video.get("speakers", 1) > 1,  # a speaker change always starts a new cue
    "num_speakers": max(video.get("speakers", 1), 1),
}
```

`format: transcribe` keeps English words in Latin script and writes numbers as digits, which is what you want on screen: "दस बजे" came back as `10:00` and "चालीस रुपये" as `40 रुपये`. Each segment has a start, an end and a speaker. From the live run:

```json
{"start_time": 18.112, "end_time": 29.664, "speaker_id": 2,
 "text": "अरे, हमारी दुकान 1985 से है, तीन पीढ़ी से यही काम कर रहे हैं, एक प्लेट 40 रुपये की है। घी में बनता है, ऊपर से नींबू और हरा धनिया।"}
```

A segment is usually 3 to 12 seconds of one person talking, which is too much for one subtitle. Step 3 cuts it up.

### Step 3: Cut segments into cues that follow the rules

The script uses common subtitle rules, and you can change most of them with a flag (see [Change the subtitle rules](#change-the-subtitle-rules)).

Characters are counted the way a viewer sees them. In Devanagari, marks like ्, ं and ़ sit on another letter and take no space of their own, so `len()` overcounts Hindi. The script counts visible characters instead:

```python
def width(text: str) -> int:
    """Characters a viewer sees. Devanagari combining marks (्, ं, ़) take no space of their own."""
    return sum(1 for ch in text if unicodedata.category(ch) not in ("Mn", "Me", "Cf"))
```

Each segment is cut at sentence ends (`।`, `?`, `!`) first, then at commas, then between words, and neighbouring sentences are joined back while they fit two lines. Prisma times segments, not words, so the script shares a segment's time between its cues by length. A cue that would stay up longer than 7 seconds is cut again. Then each cue gets:

- a gap before the next cue, so two subtitles never touch;
- extra time into the silence that follows if it is too fast to read or under 1 second;
- a line break near the middle, after a comma or full stop where possible, with the longer line at the bottom.

A speaker change always starts a new cue, because cues never cross a segment.

If Prisma keeps mishearing a word in your videos, add it to `fixes`. In the sample, Prisma heard the dish name "कीस" as the English word "keys", even with it in `keyterms`, so `"fixes": {"keys": "कीस"}` corrects it before cueing. Latin words match whole words only.

### Step 4: Check every cue

Every cue is checked against the rules, and `report.md` lists any that break one, with the reason: a line over 42 characters, too fast to read, or under 1 second on screen. A cue can only break a rule when there's no silence after it to borrow, for example fast speech straight into the next line. Fix those by hand in your editor or shorten the words. The sample run has none (see [Step 6](#step-6-look-at-your-results)).

### Step 5: Add a Hinglish track with Evon

Many viewers read Hindi faster in Latin letters, the way they type on WhatsApp. Prisma Batch has no Latin-script output style, so Evon writes the same words in Latin script, cue by cue, and the Hinglish track reuses the Hindi cue times exactly. The prompt asks it to transliterate, not translate:

```python
"Transliterate, do not translate. Keep every word in the same order; add nothing and drop nothing. "
"Words already in English stay in normal English spelling. Keep numbers, ₹ and other punctuation as they are, "
```

- Evon gets up to 30 cues per call as JSON (`{"1": "...", "2": "..."}`) in JSON mode, so each reply maps back to its cue.
- Each line is checked: no Devanagari left, and about the same number of words as the Hindi. A line that fails is sent once more; if it still fails, the report flags it.
- `spellings` in `video.json` fixes how your names, dishes and places are written. Keep this list per channel, so your spellings stay the same across videos.
- Lines are saved in `out/vlog/hinglish.json`, so re-runs only pay for new or changed cues. Changing `spellings` starts fresh.

Pass `--no-hinglish` for Hindi subtitles only, with no Evon call.

### Command-line options

[make_subtitles.py](make_subtitles.py):

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `vlog.wav` | The video's audio, or the video itself if under 10 MB |
| `--video` | `video.json` | The video description |
| `--out` | `out/vlog` | The folder to save the subtitles and report in |
| `--max-line` | `42` | Visible characters per line (2 lines per cue) |
| `--max-cps` | `17` | Reading speed: visible characters per second |
| `--min-duration` | `1.0` | Shortest time a cue stays on screen, in seconds |
| `--max-duration` | `7.0` | Longest time a cue stays on screen, in seconds |
| `--prisma-json` | (none) | Reuse a saved `prisma_transcript.json` and skip Prisma |
| `--no-hinglish` | off | Skip Evon: Hindi subtitles only |
| `--poll` | `10` | Seconds between status checks |
| `--timeout` | `900` | Give up waiting after this many seconds |

[make_sample_vlog.py](make_sample_vlog.py):

| Option | Default | Meaning |
|---|---|---|
| `--script` | `vlog_script.txt` | The sample vlog's words |
| `--video` | `video.json` | Where the voices and language come from |
| `--out` | `vlog.wav` | Where to save the recording. The program won't replace the sample unless you add `--force`. |
| `--force` | off | Replace the sample that comes with this cookbook |

Defaults are found next to the scripts, so they run from any folder.

## Accessibility

Subtitles for viewers who are deaf or hard of hearing should also describe sounds that matter, like `[हँसी]` or `[music]`. Prisma writes words, not sound descriptions, so add those by hand in your editor where they help the story.

## Cost

Three Gnani services can be used here, each billed in its own way:

- **Prisma** is billed by the length of the audio, once per video: 51.5 seconds for the sample. A 10-minute vlog is 10 minutes of audio. Re-cutting with `--prisma-json` sends no audio, so it's free.
- **Evon** is billed by tokens (small pieces of words), once per new subtitle: about 800 tokens for the sample's 13 subtitles, so roughly 60 tokens a subtitle. Saved lines are free on re-runs.
- **Timbre 3** is used only to make the sample recording (603 characters, once). Subtitling your own video uses no Timbre characters.

In rupees, the sample costs about ₹0.34 (₹0.29 for Prisma, under ₹0.05 for Evon). A 10-minute vlog is about ₹3.33 of Prisma. The sample recording cost ₹1.09. [Step 4](#step-4-test-it-for-free) is free.

The rates this cookbook uses:

| Service | What it does here | Price |
|---|---|---|
| Prisma Batch (`prisma-v3.0`) | The Hindi subtitles | ₹20 per hour of audio (about ₹0.33 a minute) |
| Evon (`evon-v3.5`) | The Hinglish subtitles (optional) | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |
| Timbre 3 (`timbre-v3.0`) | Rebuilding the sample recording (optional) | ₹18 per 10,000 characters (₹1.80 per 1,000) |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` (for the sample recording), Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **SRT to timed voiceover**, to turn the subtitle file back into a Hindi voiceover fitted to the same timings
- **Meeting minutes for code-mixed teams**, for more on Prisma Batch, diarization and putting names on speakers

<details>
<summary><strong>Full script</strong> (the whole of make_subtitles.py, for reading on the web)</summary>

```python make_subtitles.py
"""Turn a creator video's audio into Hindi SRT and VTT subtitles, plus an optional Latin-script Hinglish track.

Usage:
    python3 make_subtitles.py --audio vlog.wav --video video.json --out out/vlog
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
import unicodedata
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
MAX_UPLOAD_MB = 10  # direct upload limit per file; bigger files go through a presigned upload
LAST_CALL = [0.0]  # when the last Prisma or Evon call went out
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}


# ---------- Prisma Batch: upload, start, wait, fetch ----------

def pace() -> None:
    """Prisma Batch and Evon each allow about 1 request per second."""
    wait = LAST_CALL[0] + 1.1 - time.monotonic()
    if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
        time.sleep(wait)
    LAST_CALL[0] = time.monotonic()


def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Batch API call, retried on 429 and 5xx like the Timbre client."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        pace()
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
        wait = 10 * attempt
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {wait}s.")
        time.sleep(wait)


def transcribe(audio: Path, config: dict, key: str, poll: float, timeout: float) -> dict:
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
            raise ValueError(f"Prisma job {job_id} is still {status} after {timeout:.0f}s. Check it later.")
        time.sleep(poll)  # the docs ask for 10 s or more between polls
    print(f"  Prisma job {status.lower()} in {time.monotonic() - began:.0f}s")

    files = prisma("get", f"{BATCH_URL}/{job_id}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        detail = files[0].get("error_message") if files else "no files in the job"
        raise ValueError(f"Prisma could not transcribe {audio.name} ({status}): {detail}")
    return prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour


# ---------- Subtitle rules: width, splitting, line breaks, timing ----------

def width(text: str) -> int:
    """Characters a viewer sees. Devanagari combining marks (्, ं, ़) take no space of their own."""
    return sum(1 for ch in text if unicodedata.category(ch) not in ("Mn", "Me", "Cf"))


SENTENCE_RE = re.compile(r"(?<=[।?!.])\s+")
CLAUSE_RE = re.compile(r"(?<=[,;:])\s+")


def split_to_fit(text: str, limit: int) -> list[str]:
    """Cut text into pieces no wider than limit: at sentence ends first, then commas, then words."""
    if width(text) <= limit:
        return [text]
    for pattern in (SENTENCE_RE, CLAUSE_RE):
        parts = [p for p in pattern.split(text) if p.strip()]
        if len(parts) > 1:
            packed = []
            for part in parts:  # join neighbours back up while they still fit
                if packed and width(packed[-1] + " " + part) <= limit:
                    packed[-1] += " " + part
                else:
                    packed.append(part)
            return [piece for p in packed for piece in split_to_fit(p, limit)]
    words = text.split()
    if len(words) == 1:
        return [text]
    middle = min(range(1, len(words)),
                 key=lambda i: abs(width(" ".join(words[:i])) - width(" ".join(words[i:]))))
    return split_to_fit(" ".join(words[:middle]), limit) + split_to_fit(" ".join(words[middle:]), limit)


def halve(text: str) -> list[str]:
    """Cut text in two near the middle: at a sentence end if it has one, else a comma, else a space."""
    for pattern in (SENTENCE_RE, CLAUSE_RE, re.compile(r"\s+")):
        cuts = [m.start() for m in pattern.finditer(text)]
        if cuts:
            at = min(cuts, key=lambda c: abs(width(text[:c]) - width(text[c:])))
            return [text[:at].strip(), text[at:].strip()]
    return [text]


def break_lines(text: str, max_line: int) -> list[str]:
    """One line if it fits, else two: balanced, after punctuation if possible, bottom line longer."""
    if width(text) <= max_line:
        return [text]
    words = text.split()
    best, best_score = None, None
    for i in range(1, len(words)):
        top, bottom = " ".join(words[:i]), " ".join(words[i:])
        over = max(width(top) - max_line, 0) + max(width(bottom) - max_line, 0)
        score = (over * 100 + abs(width(top) - width(bottom))
                 - (16 if top[-1] in ",।?!.;:" else 0) + (3 if width(top) > width(bottom) else 0))
        if best_score is None or score < best_score:
            best, best_score = [top, bottom], score
    return best


def apply_fixes(text: str, fixes: dict[str, str]) -> str:
    """Your own corrections for words Prisma keeps mishearing. Latin words match whole words only."""
    for wrong, right in fixes.items():
        if wrong.isascii():
            text = re.sub(rf"\b{re.escape(wrong)}\b", right, text, flags=re.I)
        else:
            text = text.replace(wrong, right)
    return text


def fixes_used(segments: list[dict], fixes: dict[str, str]) -> list[str]:
    """Which of your fixes changed something, so one left over from another video is noticed: 'keys -> कीस (2x)'."""
    used = []
    text = "\n".join(" ".join((seg.get("text") or "").split()) for seg in segments)
    for wrong, right in fixes.items():
        found = len(re.findall(rf"\b{re.escape(wrong)}\b", text, re.I)) if wrong.isascii() else text.count(wrong)
        used += [f"{wrong} -> {right} ({found}x)"] if found else []
        text = apply_fixes(text, {wrong: right})
    return used


def capitalise(pieces: list[str]) -> list[str]:
    """Start each sentence with a capital: Prisma often writes 'guys, ...' or 'video ...'."""
    out, new_sentence = [], True
    for p in pieces:
        out.append(p[:1].upper() + p[1:] if new_sentence else p)
        new_sentence = p.rstrip()[-1:] in "।?!."
    return out


def segments_to_cues(segments: list[dict], rules: dict, fixes: dict[str, str]) -> list[dict]:
    """Split Prisma's segments into cues. A cue never spans two segments, so never two speakers."""
    cues = []
    for seg in segments:
        text = apply_fixes(" ".join((seg.get("text") or "").split()), fixes)
        if not text or seg.get("speaker_id", 0) < 0:
            continue
        start, end = float(seg["start_time"]), float(seg["end_time"])
        pieces = split_to_fit(text, rules["max_line"] * 2)
        # Prisma times segments, not words, so share the segment's time by visible characters.
        while True:
            total = sum(width(p) for p in pieces)
            spans, at = [], start
            for p in pieces:
                length = (end - start) * width(p) / total
                spans.append((at, at + length))
                at += length
            too_long = [i for i, (s, e) in enumerate(spans) if e - s > rules["max_duration"] and len(pieces[i].split()) > 1]
            if not too_long:
                break
            i = too_long[0]  # slow speech: cut that piece in two, at a sentence end if it has one
            pieces[i:i + 1] = halve(pieces[i])
        for p, (s, e) in zip(capitalise(pieces), spans):
            cues.append({"start": s, "end": e, "text": p, "speaker_id": seg.get("speaker_id")})
    return cues


def fix_timing(cues: list[dict], rules: dict, duration: float) -> None:
    """Keep a gap between cues, then lengthen short or fast cues into the silence that follows."""
    for i, cue in enumerate(cues):
        limit = cues[i + 1]["start"] - rules["min_gap"] if i + 1 < len(cues) else duration
        cue["end"] = min(cue["end"], limit)  # back-to-back pieces of one segment need a gap
        need = max(rules["min_duration"], width(cue["text"]) / rules["max_cps"])
        if cue["end"] - cue["start"] < need:  # too fast to read: hold it on screen longer if there's room
            cue["end"] = min(cue["start"] + need, limit, cue["start"] + rules["max_duration"])


def check_cue(lines: list[str], start: float, end: float, rules: dict) -> list[str]:
    """Rule breaks a person should look at. An empty list means the cue passes."""
    problems = []
    if len(lines) > 2:
        problems.append(f"{len(lines)} lines")
    widest = max(width(line) for line in lines)
    if widest > rules["max_line"]:
        problems.append(f"line {widest} chars")
    seconds = end - start
    cps = width(" ".join(lines)) / max(seconds, 0.001)
    if cps > rules["max_cps"] + 0.05:
        problems.append(f"{cps:.0f} chars/s")
    if seconds < rules["min_duration"] - 0.01:
        problems.append(f"{seconds:.1f} s on screen")
    return problems


# ---------- Writing SRT and VTT ----------

def clock(seconds: float, sep: str) -> str:
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{sep}{ms % 1000:03d}"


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


def write_srt(path: Path, cues: list[dict], key: str) -> None:
    blocks = [f"{n}\n{clock(c['start'], ',')} --> {clock(c['end'], ',')}\n" + "\n".join(c[key])
              for n, c in enumerate(cues, 1)]
    save_text(path, "\n\n".join(blocks) + "\n")


def write_vtt(path: Path, cues: list[dict], key: str, language: str) -> None:
    blocks = [f"{n}\n{clock(c['start'], '.')} --> {clock(c['end'], '.')}\n" + "\n".join(c[key])
              for n, c in enumerate(cues, 1)]
    save_text(path, f"WEBVTT\nKind: captions\nLanguage: {language}\n\n" + "\n\n".join(blocks) + "\n")


# ---------- Evon: the same words in Latin script (Hinglish) ----------

HINGLISH_PROMPT = (
    "You write Hinglish subtitles for an Indian creator's video. Rewrite each Hindi subtitle in Latin "
    "script, the way people type Hindi on WhatsApp and Instagram: 'aaj hum aaye hain Indore ke Sarafa Bazaar'. "
    "Transliterate, do not translate. Keep every word in the same order; add nothing and drop nothing. "
    "Words already in English stay in normal English spelling. Keep numbers, ₹ and other punctuation as they are, "
    "and write the danda (।) as a full stop. Use everyday spellings without accents: hai, hain, nahi, kya, bhi, "
    "aur, mein. Reply with JSON only: an object that maps each subtitle id to its Latin text, "
    'for example {"1": "...", "2": "..."}.'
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

    for attempt in range(1, TRIES + 1):
        pace()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.1,
                **thinking_off(),  # Evon thinks by default; transliteration doesn't need it
                response_format={"type": "json_object"},  # without it Evon sometimes closes the JSON early
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == TRIES:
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
    try:
        data, _ = json.JSONDecoder().raw_decode(reply, reply.find("{"))
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None
    return data if isinstance(data, dict) else {}


def latin_problem(hindi: str, latin: str) -> str | None:
    """Why a Hinglish line can't be trusted, or None. Catches leftover Devanagari and dropped words."""
    if not latin.strip():
        return "empty"
    if any("ऀ" <= ch <= "ॿ" and ch != "।" for ch in latin):
        return "still has Devanagari"
    if not 0.6 <= len(latin.split()) / max(len(hindi.split()), 1) <= 1.6:
        return "word count differs from the Hindi"
    return None


def to_hinglish(llm, usage: dict, texts: list[str], cache: dict, batch: int, spellings: dict[str, str],
                save=lambda: None) -> dict[str, str]:
    """Latin text for every Hindi cue. Saved lines come from the cache; failures retry once.

    save() runs after every reply, so an error part-way keeps the lines already done."""
    system = HINGLISH_PROMPT
    if spellings:  # the creator's own spellings for names, dishes and places
        system += " Always spell these words this way: " + ", ".join(f"{hi} = {la}" for hi, la in spellings.items()) + "."
    todo = [t for t in dict.fromkeys(texts) if t not in cache]
    for attempt in (1, 2):
        for i in range(0, len(todo), batch):
            chunk = todo[i:i + batch]
            ids = {str(n): t for n, t in enumerate(chunk, 1)}
            reply = ask_evon(llm, usage, system, json.dumps(ids, ensure_ascii=False))
            for n, hindi in ids.items():
                latin = " ".join(str(reply.get(n, "")).split())
                if not latin_problem(hindi, latin) or attempt == 2:
                    cache[hindi] = latin
            save()
        todo = [t for t in todo if t not in cache]
        if not todo:
            break
        print(f"  {len(todo)} Hinglish line(s) did not check out; asking Evon once more")
    return cache


# ---------- Main ----------

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--audio", type=Path, default=HERE / "vlog.wav", help="the video's audio, or the video itself if under 10 MB")
    parser.add_argument("--video", type=Path, default=HERE / "video.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/vlog")
    parser.add_argument("--max-line", type=int, default=42, help="visible characters per line (2 lines per cue)")
    parser.add_argument("--max-cps", type=float, default=17, help="reading speed: visible characters per second")
    parser.add_argument("--min-duration", type=float, default=1.0)
    parser.add_argument("--max-duration", type=float, default=7.0)
    parser.add_argument("--prisma-json", type=Path, help="reuse a saved prisma_transcript.json, skip Prisma")
    parser.add_argument("--no-hinglish", action="store_true", help="skip Evon: Hindi subtitles only")
    parser.add_argument("--poll", type=float, default=10, help="seconds between status checks")
    parser.add_argument("--timeout", type=float, default=900, help="give up waiting after this many seconds")
    args = parser.parse_args()
    rules = {"max_line": args.max_line, "max_cps": args.max_cps, "min_duration": args.min_duration,
             "max_duration": args.max_duration, "min_gap": 0.083}  # 2 frames at 24 fps between cues

    # 1. Check everything before uploading, so a mistake costs nothing.
    video = json.loads(args.video.read_text(encoding="utf-8"))
    if not args.prisma_json:
        if args.audio.suffix.lower() not in AUDIO_TYPES:
            raise ValueError(f"{args.audio.name}: Prisma Batch takes {', '.join(sorted(AUDIO_TYPES))}.")
        if args.audio.stat().st_size > MAX_UPLOAD_MB * 1024 * 1024:
            raise ValueError(f"{args.audio.name} is over {MAX_UPLOAD_MB} MB. Extract mono mp3 audio first "
                             "(see the README).")
    topic = video.get("topic", "")
    if topic and not 30 <= len(topic) <= 1600:
        raise ValueError("Prisma takes a topic of 30 to 1,600 characters.")
    if len(video.get("keyterms", [])) > 200:
        raise ValueError("Prisma takes at most 200 keyterms.")

    key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
    llm, usage = None, {"calls": 0, "tokens": 0}
    if not args.no_hinglish:
        llm_key = llm_api_key()
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-hinglish.")
        import logging

        from openai import OpenAI

        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    # 2. Prisma Batch: timed segments, English words in Latin, numbers as digits.
    config = {
        "model": STT_MODEL,
        "language_code": video.get("language_code", "hi-IN,en-IN"),  # up to 4 hints
        "format": "transcribe",  # digits and ₹ read faster on screen than spelled-out numbers
        "with_diarization": video.get("speakers", 1) > 1,  # a speaker change always starts a new cue
        "num_speakers": max(video.get("speakers", 1), 1),
    }
    if topic:
        config["topic"] = topic  # what the video is about
    if video.get("keyterms"):
        config["keyterms"] = video["keyterms"]  # places, dishes and names Prisma should spell right
    args.out.mkdir(parents=True, exist_ok=True)
    if args.prisma_json:
        doc = json.loads(args.prisma_json.read_text(encoding="utf-8"))
        print(f"  Reusing {args.prisma_json.name}, no Prisma request")
    else:
        doc = transcribe(args.audio, config, key, args.poll, args.timeout)
        (args.out / "prisma_transcript.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    segments = sorted(doc.get("segments", []), key=lambda s: s["start_time"])
    if not any((s.get("text") or "").strip() for s in segments):
        raise ValueError("Prisma found no speech in the recording.")
    duration = float(doc.get("duration_seconds") or segments[-1]["end_time"])

    # 3. Segments become cues that follow the rules.
    cues = segments_to_cues(segments, rules, video.get("fixes", {}))
    used = fixes_used(segments, video.get("fixes", {}))
    if used:
        print(f"  Words changed by \"fixes\" in {args.video.name}: {', '.join(used)}")
    fix_timing(cues, rules, duration)
    for cue in cues:
        cue["hi"] = break_lines(cue["text"], rules["max_line"])

    # 4. Evon: a Latin-script Hinglish track with the same cue times.
    if llm:
        cache_path = args.out / "hinglish.json"  # re-runs only pay for new or changed lines
        spellings = video.get("spellings", {})
        saved = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
        cache = saved.get("lines", {}) if saved.get("spellings") == spellings else {}  # new spellings: start fresh

        def save() -> None:
            cache_path.write_text(json.dumps({"spellings": spellings, "lines": cache}, ensure_ascii=False, indent=2),
                                  encoding="utf-8")

        to_hinglish(llm, usage, [c["text"] for c in cues], cache, batch=30, spellings=spellings, save=save)
        for cue in cues:
            latin = cache.get(cue["text"], "")
            cue["latin"] = latin[:1].upper() + latin[1:]
            cue["latin_lines"] = break_lines(cue["latin"], rules["max_line"])

    # 5. Check every cue, print it, write the files and a report.
    flagged = []
    for n, cue in enumerate(cues, 1):
        cue["problems"] = check_cue(cue["hi"], cue["start"], cue["end"], rules)
        if llm:
            why = latin_problem(cue["text"], cue["latin"])
            cue["problems"] += ([f"Hinglish {why}"] if why else [])
            cue["problems"] += [f"Hinglish {p}" for p in check_cue(cue["latin_lines"], cue["start"], cue["end"], rules)]
        cps = width(cue["text"]) / (cue["end"] - cue["start"])
        mark = "  CHECK: " + "; ".join(cue["problems"]) if cue["problems"] else ""
        print(f"  {n:03d}  {clock(cue['start'], ',')}  {cue['end'] - cue['start']:4.1f} s  {cps:4.1f} cps  "
              f"{' / '.join(cue['hi'])}{mark}")
        if llm:
            print(f"{'':37}{' / '.join(cue['latin_lines'])}")
        if cue["problems"]:
            flagged.append(n)

    made = ["subtitles.hi.srt", "subtitles.hi.vtt"]
    write_srt(args.out / made[0], cues, "hi")
    write_vtt(args.out / made[1], cues, "hi", "hi")
    if llm:
        made += ["subtitles.hi-Latn.srt", "subtitles.hi-Latn.vtt"]
        write_srt(args.out / made[2], cues, "latin_lines")
        write_vtt(args.out / made[3], cues, "latin_lines", "hi-Latn")
    keep = ("start", "end", "speaker_id", "text", "hi", "latin", "latin_lines", "problems")
    (args.out / "cues.json").write_text(json.dumps({"rules": rules, "cues": [{k: c[k] for k in keep if k in c} for c in cues]},
                                                   ensure_ascii=False, indent=2), encoding="utf-8")
    report = [f"# Subtitle check: {video.get('title', args.audio.name)}", "",
              f"{len(cues)} cues over {duration:.1f} s. Rules: {rules['max_line']} characters a line, 2 lines, "
              f"{rules['max_cps']:g} characters a second, {rules['min_duration']:g} to {rules['max_duration']:g} s on screen.", ""]
    if used:
        report += [f"Words changed by `fixes` in {args.video.name}: {', '.join(used)}.", ""]
    if flagged:
        report += ["Watch these cues against the video before you publish:", "", "| # | Time | Text | Check |", "|---|---|---|---|"]
        report += [f"| {n} | {clock(cues[n - 1]['start'], ',')} | {cues[n - 1]['text']} | {'; '.join(cues[n - 1]['problems'])} |"
                   for n in flagged]
    else:
        report.append("Every cue passes. Cue times inside a Prisma segment are shared out by length, so still "
                      "watch the file once against the video.")
    (args.out / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    made += ["cues.json", "report.md"]

    prisma_seconds = 0 if args.prisma_json else duration
    print(f"Saved {', '.join(made)} to {args.out}. {len(cues)} cues, {len(flagged)} to check. "
          f"Prisma audio: {prisma_seconds:.1f} s. Evon: {usage['calls']} call(s), {usage['tokens']} tokens. "
          "Billable characters: 0")


if __name__ == "__main__":
    run(main)
```

</details>
