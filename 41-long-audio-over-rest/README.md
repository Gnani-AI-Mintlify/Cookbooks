# Few-minute recordings transcribed in seconds

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Get the full text of a two- or three-minute recording, like a reporter's phoned-in voice report, about 10 seconds after you send it, instead of waiting half a minute or more for a batch job.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 36 seconds: the first two pieces of the sample voice report, cut exactly where the program cuts them. Reporter Nidhi Srivastava opens from Kudiya Ghat in Lucknow, where the Gomti has crossed the danger mark, then describes the flooded lanes of Daliganj and Hussainabad. The whole 1 minute 56 second report came back as text 10.4 seconds after the first piece was sent.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹0.65 to transcribe the sample report (116.3 seconds of audio). The test in [Step 4](#step-4-test-it-for-free) is free. The optional side-by-side test with Prisma Batch in [Step 7](#step-7-optional-compare-with-prisma-batch) is about ₹2.58. |
| **Difficulty** | Intermediate. No coding, but you work with audio files and read timings. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. For your own recordings: the free tool ffmpeg, to turn phone recordings into WAV ([how](#use-your-own-recordings)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [REST pieces or Batch: which to use](#rest-pieces-or-batch-which-to-use)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

It is built for the web desk of a made-up Hindi news site in Lucknow. When the Gomti floods, reporters on the riverbank phone in two- or three-minute voice reports. The desk wants the words on screen while the reporter is still on the line, so an editor can check names and post a live update. A **transcript** (the written-out words of a recording) that arrives a minute later is a minute too late.

Gnani's speech-to-text service, **Prisma**, can be used in two ways for a recording like this:

- **Prisma REST** answers straight away, in about a second, but takes **up to 30 seconds of audio** per request.
- **Prisma Batch** takes recordings of any length, but works as a **job**: you upload the file, start the job, and check back every 10 seconds until it is done. On the sample it took 28.6 seconds.

This program gets the speed of REST for a recording longer than 30 seconds.

**You give it one thing:**

| What | What's in it | Example |
|---|---|---|
| **A recording** | One person or a conversation, a few minutes long, as a 16-bit mono WAV file. A made-up sample report is included, so you don't need one for the first run. | `sample_report.wav` (1 minute 56 seconds) |

**What it does:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1. **Cuts at pauses** | Measures how loud the recording is every 20 milliseconds, finds the quiet moments between sentences, and cuts the recording there into **pieces** of up to 25 seconds. No word is cut in half. | Your computer |
| 2. **Sends the pieces side by side** | Sends a new piece about every second, without waiting for the one before to come back. | **Prisma REST**, Gnani's speech-to-text service (it turns speech into written text) |
| 3. **Carries context forward** | As soon as piece 1 comes back, piece 2 goes with piece 1's words attached as `previous_text`: a hint about what was said just before, so Prisma can follow on. Pieces 3 and 4, 5 and 6 are paired the same way. | **Prisma REST** |
| 4. **Joins the text** | Puts the pieces' words back in order. | Your computer |

Gnani's text-to-speech service, **Timbre 3**, is only used to make the sample report, so no real person's voice is in this folder.

**Speed comes from not waiting.** Each piece takes Prisma about one second to write down. Prisma takes about one request a second from each key, so the program sends a piece every 1.1 seconds and never waits for an answer before sending the next. Six pieces are done in about 10 seconds.

**It can also measure itself.** The `compare` command (in [Step 7](#step-7-optional-compare-with-prisma-batch)) sends the same recording four ways: REST pieces with no context, in pairs (the default), one at a time with all the context, and as one Prisma Batch job. For each, it shows how long the text took and how many words differ from what was really said. On the sample, REST in pairs took 6.4 seconds and Batch 28.6, with nearly the same words.

**You get:**

| You get | What it is |
|---|---|
| **The transcript** (`transcript.txt`) | All the words of the recording, in order, ready to copy into a story or a content system. |
| **The pieces** (`pieces.json`) | Where each piece starts and ends, whether it was sent with context, when it was sent and came back, and its words. |
| **The comparison** (`compare/compare.md`, optional) | A table of speed and accuracy for the four ways, and each way's full transcript. |

Plain rules cut the recording and score the words, not an AI writing model, so the recording only goes to Prisma, and you can predict exactly where it will be cut.

## Which languages does this work with?

The words come from your recording. Prisma writes them down in the language you give with `--language`.

| Use `--language` | For recordings in | What to expect |
|---|---|---|
| `hi-IN` (the default) | **Hindi, with a few English words** | **Recommended.** This is what the sample uses and what was tested. Hindi comes back in Hindi script, numbers as digits ("चार नावें" as "4 नावें"), and some English words in English letters ("team", "inter college"). |
| `en-IN` | **Indian English** | **Not tested.** Cutting and sending work the same way. The word score in `compare` only knows Hindi number words, so "four" and "4" count as different words. |
| `mr-IN`, `ta-IN`, `bn-IN` and the other codes in [If something goes wrong](#if-something-goes-wrong) | **Another Indian language** | **Not tested.** The same as English: everything works, but numbers said in words count as wrong words in the score. |

**Why is the sample in Hindi?** A Lucknow news desk works in Hindi, and its reporters phone in their reports in Hindi, with names of people and places Prisma has to get right.

**Why Hindi script, and not English letters?** Prisma writes Hindi in Hindi script, so the right answer you give `compare` must be in Hindi script too (`"कुड़िया घाट"`, not `"Kudiya Ghat"`), or every word counts as different. **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `gomti nadi` in English letters and it turns into `गोमती नदी` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [transcribe_in_pieces.py](transcribe_in_pieces.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| `sample_report.wav` | **The sample voice report:** 1 minute 56 seconds, 16 kHz mono like a phone call recording, with a little street noise. The reporter is a Timbre 3 voice, not a real person, and every name in it is made up. | No. Use your own recordings instead ([how](#use-your-own-recordings)) |
| [sample_report.json](sample_report.json) | **The sample report, word for word.** Used to make `sample_report.wav`, and by `compare` as the right answer. | No ([how](#change-the-sample-report)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | The first two pieces of the sample report, so you know what it sounds like. | No |
| `out/` | Appears after your first run. The transcript, the pieces and the comparison are saved here. | No |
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

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`41-long-audio-over-rest`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Later: your own recordings

To transcribe your own reports, you need them as WAV files. See [Use your own recordings](#use-your-own-recordings). **You don't need any for the first run.**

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

This runs the whole program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** It really cuts the sample recording, so you see the pieces a real run would send, and how many seconds of audio that is.

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python dry_run.py transcribe_in_pieces.py transcribe --out out/test
```

**Mac:**

```bash
python3 dry_run.py transcribe_in_pieces.py transcribe --out out/test
```

**You should see** the six pieces and a summary:

```text
sample_report.wav: 1:56.3 long, cut at pauses into 6 pieces (longest 24.1 s). Sending with carry 'pairs':
  piece 1  0:00.0-0:17.7  sent at  0.0s  back at  0.0s  no context    यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  piece 3  0:35.6-0:59.7  sent at  0.0s  back at  0.0s  no context    यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  piece 5  1:19.8-1:40.7  sent at  0.0s  back at  0.0s  no context    यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  piece 2  0:17.7-0:35.6  sent at  0.0s  back at  0.0s  with context  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  ...
Saved transcript.txt and pieces.json to out\test. Text ready 0.0 s after the first piece was sent, for 1:56.3 of audio. Prisma audio: 116.3 s.
[dry run] 6 request(s), 0 billable characters
```

(On a Mac the folder is shown as `out/test`.)

In a test run, the pretend Prisma hears the same Hindi placeholder sentence in every piece (`यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।`, "this is a dry run sample transcript"), and answers at once, so every time is `0.0s`. **That's expected.** What the test does check is your recording, where it is cut, and the output files. `Prisma audio: 116.3 s` is what a real run would send and pay for.

### Step 5: Transcribe the sample report for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The sample report is already in this folder, so you can go straight to transcribing it:

**Windows:**

```powershell
python transcribe_in_pieces.py transcribe
```

**Mac:**

```bash
python3 transcribe_in_pieces.py transcribe
```

This takes about 10 seconds and costs about ₹0.65. **You should see** each piece as it comes back, then a summary:

```text
sample_report.wav: 1:56.3 long, cut at pauses into 6 pieces (longest 24.1 s). Sending with carry 'pairs':
  piece 1  0:00.0-0:17.7  sent at  0.2s  back at  2.1s  no context    नमस्कार, मैं निधि श्रीवास्तव लखनऊ के कुड़िया घाट
  piece 3  0:35.6-0:59.7  sent at  1.3s  back at  3.1s  no context    उन्होंने बताया कि नगर निगम की 4 नावें और राज्य आ
  Retrying (1 of 3): Prisma returned 429 for piece_02.wav. Sending it again in 2s.
  piece 5  1:19.8-1:40.7  sent at  2.4s  back at  4.8s  no context    प्रशासन ने हनुमान सेतु पर भारी वाहनों की आवाजाही
  piece 4  0:59.7-1:19.8  sent at  4.6s  back at  6.3s  with context  स्वास्थ्य विभाग की एक टीम बच्चों और बुजुर्गों की
  Retrying (1 of 3): Prisma returned 429 for piece_06.wav. Sending it again in 2s.
  piece 2  0:17.7-0:35.6  sent at  6.8s  back at  7.8s  with context  सबसे ज्यादा असर डालीगंज और हुसैनाबाद की निचली बस
  piece 6  1:40.7-1:56.3  sent at  9.3s  back at 10.4s  with context  दुकान का सामान रात में ही ऊपर पहुँचा दिया गया, ल
Saved transcript.txt and pieces.json to C:\...\41-long-audio-over-rest\out. Text ready 10.4 s after the first piece was sent, for 1:56.3 of audio. Prisma audio: 116.3 s.
```

**How to read a piece line:**

| Part | Example | Meaning |
|---|---|---|
| `piece 3` | | The third piece of the recording. Lines appear in the order the pieces **come back**, not in recording order. |
| `0:35.6-0:59.7` | | Where the piece starts and ends in the recording (minutes:seconds). |
| `sent at 1.3s` | | When the request that worked went out, counted from the first piece. |
| `back at 3.1s` | | When its words came back. |
| `no context` / `with context` | | Whether the piece was sent with the words of the piece before it (`previous_text`). |
| the Hindi text | | The start of what Prisma heard. |

The `Retrying ... 429` lines mean Prisma asked the program to slow down. It waits 2 seconds and sends the same piece again, and **the times shown already include that wait**. Prisma sometimes answers 429 to a piece even though requests go out 1.1 seconds apart, so expect one or two of these on most runs. With none, the sample is done in about 6.5 seconds, as in [Step 7](#step-7-optional-compare-with-prisma-batch).

The transcript is very close to what the reporter said: every number and almost every name is right. What comes back differently is covered in [Step 6](#step-6-read-the-transcript).

### Step 6: Read the transcript

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `transcript.txt` | The whole report as text, in recording order. | Any text editor. Copy it into your story or content system. |
| `pieces.json` | One entry per piece: `start_s` and `end_s` (where it sits in the recording), `cut_pause_s` (how long the pause it was cut at is), `context` (sent with `previous_text` or not), `sent_s` and `back_s` (timings), and `text`. | Any text editor. It looks best in VS Code. |
| `earlier_...` folders | Only there if you ran it more than once: the files of each earlier run, with any corrections you made. The date and time in the name say when they were saved. Delete them when you don't need them. | |

The start of `transcript.txt` from the run above:

```text
नमस्कार, मैं निधि श्रीवास्तव लखनऊ के कुड़िया घाट से बोल रही हूँ। पिछले 3 दिन की लगातार बारिश के बाद गोमती नदी का पानी आज सुबह खतरे के निशान से ऊपर पहुँच गया है। घाट की सीढ़ी... यह पूरी तरह डूब चुकी है और किनारे की दुकानें खाली करा दी गई हैं। सबसे ज्यादा असर डालीगंज और हुसैनाबाद की निचली बस्तियों में दिख रहा है। ...
```

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

Compared with what the reporter really said ([sample_report.json](sample_report.json)), the differences are small and worth knowing about before you publish:

| She said | Prisma wrote | Why it matters |
|---|---|---|
| "सीढ़ियाँ पूरी तरह डूब चुकी हैं" (the steps are fully under water) | "सीढ़ी... यह पूरी तरह डूब चुकी है" | One word heard as two. An editor would fix it in a second. |
| "निशातगंज पुल" (Nishatganj bridge) | "निषादगंज पुल" | **A wrong place name.** Check every name before you post. |
| "मैं निधि श्रीवास्तव" (her sign-off, the last words of the recording) | "श्री श्रीवास्तव" | The very last words of the recording came back wrong. Batch got them right. |
| "टीम", "इंटर कॉलेज", "कैमरापर्सन" | "team", "inter college", "camera person" | English words in English letters. Not wrong, but your style guide may want Hindi script. |
| "बालू अड्डा" (Balu Adda) | "बालूअड्डा" | A name written as one word. |
| "दो सौ परिवारों", "चौबीसों घंटे" | "200 परिवारों", "24 घंटे" | Numbers come back as digits, which is usually what a news desk wants. |

### Step 7 (optional): Compare with Prisma Batch

This sends the same sample report four ways, one after the other, and tells you how fast each one is and how many words it gets wrong. It is how you decide which way suits your recordings (see [REST pieces or Batch: which to use](#rest-pieces-or-batch-which-to-use)).

It sends the whole recording four times, so it costs four times as much as Step 5: about ₹2.58 for 465.1 seconds of audio. It takes about a minute, most of it waiting for the Batch job.

**Test it for free first** (the `--poll 0` option means the test doesn't wait between checks on the pretend Batch service):

**Windows:**

```powershell
python dry_run.py transcribe_in_pieces.py compare --poll 0 --out out/test_compare
```

**Mac:**

```bash
python3 dry_run.py transcribe_in_pieces.py compare --poll 0 --out out/test_compare
```

In the test, every way gets almost every word wrong (`words wrong 317/329`), because the pretend Prisma doesn't really listen. **That's expected.**

**Then run it for real:**

**Windows:**

```powershell
python transcribe_in_pieces.py compare
```

**Mac:**

```bash
python3 transcribe_in_pieces.py compare
```

**You should see:**

```text
sample_report.wav: 1:56.3 long, 6 pieces for REST. Each way sends the whole recording once (7:45.1 of Prisma audio in all).
  Retrying (1 of 3): Prisma returned 429 for piece_01.wav. Sending it again in 2s.
  Retrying (1 of 3): Prisma returned 429 for piece_02.wav. Sending it again in 2s.
  Retrying (2 of 3): Prisma returned 429 for piece_01.wav. Sending it again in 4s.
  rest-none    10.4 s   words wrong  11/329 ( 3.3%)   names right 14/16
  rest-pairs    6.4 s   words wrong  11/329 ( 3.3%)   names right 14/16
  rest-chain    8.4 s   words wrong  13/329 ( 4.0%)   names right 13/16
  batch      uploading, then checking every 10 s until the job is done...
  batch        28.6 s   words wrong   9/329 ( 2.7%)   names right 14/16
Saved compare.md and compare.json to C:\...\41-long-audio-over-rest\out\compare. Prisma audio: 465.1 s.
```

**How to read it:**

| Way | What it does | On the sample |
|---|---|---|
| `rest-none` | Every piece sent as fast as Prisma allows, no context. | 10.4 s. Pieces 1 and 2 got 429s at the start and went last, 9.5 s in. |
| `rest-pairs` | **The default.** Pieces 1, 3 and 5 first, each even piece as soon as the one before it is back, with its words as context. | **6.4 s.** |
| `rest-chain` | One piece at a time, each with all the words so far as context. | 8.4 s. Every piece waits for the one before. |
| `batch` | The whole recording as one Prisma Batch job, checked every 10 seconds. | 28.6 s. |

- **Words wrong** counts words swapped, missed or added compared with [sample_report.json](sample_report.json), out of 329. Numbers said in words and written as digits count as the same word ("चार" and "4"), but a wrong number still counts as wrong.
- **Names right** counts how often the 14 names in `names` (16 mentions, as two names are said twice) came back spelled exactly as in the file.

**What the sample shows:**

- **REST pieces were about 3 to 4.5 times faster than Batch**, with nearly the same words: 11 wrong against 9. Batch got the last words of the recording right ("मैं निधि श्रीवास्तव") and REST didn't; Batch joined "कुड़िया घाट" into one word and REST didn't.
- **Context made no difference to the words on this recording.** `rest-none` and `rest-pairs` came back word for word the same. `rest-chain`, with the most context, joined "बालू अड्डा" into one word and scored a little worse. The cuts fall in pauses between sentences, so no piece starts in the middle of a thought. Context is there for recordings where that isn't true, such as fast talkers with few pauses.
- **Batch's time is rounded up to the next check.** It checks every 10 seconds, so the job finished somewhere between 18.6 and 28.6 seconds after the upload began. Against the earliest finish, REST pieces were about 2 to 3 times faster. The docs ask for 10 seconds or more between checks, so a desk waiting for Batch waits that long too.

In `out/compare` you'll also find `compare.md` (the same table, plus each way's full transcript, to read side by side), `compare.json` (the same for a program) and one `pieces_<way>.json` per REST way.

To compare fewer ways, list them, for example `--methods rest-pairs batch` (about ₹1.29).

### Step 8 (optional): Make the sample report again

You only need this if you change [sample_report.json](sample_report.json). Timbre 3 speaks each paragraph, the program places them one after another with a pause between, and adds the street noise. It costs about ₹2.89 (1,608 characters) and takes about a minute. Save it under a new name, so the recording that comes with this cookbook stays as it is.

**Where to type this:** the same terminal, line starting `(.venv)`.

**8a. Make the recording:**

**Windows:**

```powershell
python transcribe_in_pieces.py make-sample --out out/my_report.wav
```

**Mac:**

```bash
python3 transcribe_in_pieces.py make-sample --out out/my_report.wav
```

**You should see** one line per paragraph, ending like this:

```text
  paragraph 1   16.8s  नमस्कार, मैं निधि श्रीवास्तव, लखनऊ के कुड़िया घाट से बोल
  paragraph 2   12.1s  सबसे ज़्यादा असर डालीगंज और हुसैनाबाद की निचली बस्तियों 
  ...
  paragraph 8    8.5s  मदद के लिए ज़िला प्रशासन का बाढ़ नियंत्रण कक्ष चौबीसों घ
Saved my_report.wav: 1:56.3, 16 kHz mono, voices noise at 24 dB. Billable characters: 1608
```

Timbre 3 reads a little differently each time, so the lengths change slightly from run to run, and so do the cuts.

If you leave out `--out`, the program stops before it sends anything and says `sample_report.wav is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**8b. Transcribe it and compare it with the right words:**

**Windows:**

```powershell
python transcribe_in_pieces.py compare --audio out/my_report.wav --reference sample_report.json --out out/my_compare
```

**Mac:**

```bash
python3 transcribe_in_pieces.py compare --audio out/my_report.wav --reference sample_report.json --out out/my_compare
```

## Make it your own

### Use your own recordings

1. **Turn the recording into a WAV.** Phones save calls and voice notes as M4A, MP3, AMR or OPUS. Convert them with the free tool [ffmpeg](https://ffmpeg.org/download.html): install it, then run (the same command on Windows and Mac, in the folder where the recording is):

   ```bash
   ffmpeg -i report.m4a -ac 1 -ar 16000 report.wav
   ```

   If your file is already called `report.wav`, give the new one another name, such as `report_16k.wav`: ffmpeg can't write over the file it is reading.

2. **Copy `report.wav` into this folder.**
3. **Transcribe it** ([Step 5](#step-5-transcribe-the-sample-report-for-real), with `--audio`):

**Windows:**

```powershell
python transcribe_in_pieces.py transcribe --audio report.wav --out out/report
```

**Mac:**

```bash
python3 transcribe_in_pieces.py transcribe --audio report.wav --out out/report
```

| Rule | Example |
|---|---|
| **16-bit mono WAV**, 8,000 to 48,000 Hz (16,000 is plenty for speech) | The ffmpeg line above makes exactly this. |
| **Up to 20 minutes.** Longer recordings belong in Batch ([why](#rest-pieces-or-batch-which-to-use)): `compare --methods batch` takes MP3 too, in files up to 10 MB. That is about 40 minutes of speech as a small MP3, so a longer recording goes in parts, and the error message gives the commands | A 3-minute report becomes about 9 pieces. |
| **Pauses between sentences** help the cutting | A reporter reading a report has plenty. Someone talking without stopping for 25 seconds is cut at the quietest moment instead. |

**Check it for free first**, the same way as [Step 4](#step-4-test-it-for-free): put `dry_run.py` in front, as in `python dry_run.py transcribe_in_pieces.py transcribe --audio report.wav --out out/test_report`. It shows how many pieces your recording becomes and how many seconds a real run sends.

### Choose how the pieces share context

Add `--carry` to `transcribe`:

| `--carry` | What happens | When to use it |
|---|---|---|
| `pairs` (the default) | Half the pieces go at once with no context. Each other piece goes as soon as the one before it is back, with its words. | **Recommended.** It was the fastest on the sample, and half the pieces still get context. |
| `none` | Every piece at once, no context. | When every second counts and the recording pauses often. It was as accurate as `pairs` on the sample. |
| `chain` | One piece at a time, each with all the words so far. | Recordings with few pauses, where a piece may start mid-sentence. **Not tested** on such a recording. |

Two more settings change the cutting:

| Option | Default | What it does |
|---|---|---|
| `--max-piece` | `25` | The longest piece, in seconds, from 10 to 29. Prisma REST takes up to 30 seconds; 25 leaves room. Shorter pieces mean more requests, so it is slower, not faster. |
| `--min-pause` | `0.25` | The shortest quiet moment, in seconds, the program may cut at. Raise it to `0.5` for a speaker who pauses briefly inside sentences. |

### Check a transcript against the right words

`compare` can score any recording if you give it the right words. Write what was said in a plain text file in Hindi script, for example `report_right.txt`, then:

**Windows:**

```powershell
python transcribe_in_pieces.py compare --audio report.wav --reference report_right.txt --out out/report_compare
```

**Mac:**

```bash
python3 transcribe_in_pieces.py compare --audio report.wav --reference report_right.txt --out out/report_compare
```

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

A `.txt` file gives the word score only. To score names too, copy [sample_report.json](sample_report.json), put your words in `paragraphs` and your names in `names`, and give that file instead. Without `--reference`, `compare` still measures the time of each way, and says `words: not checked (no --reference)`.

### Change the sample report

[sample_report.json](sample_report.json) is what the made-up reporter says. `make-sample` voices it ([Step 8](#step-8-optional-make-the-sample-report-again)), and `compare` uses it as the right answer.

| Field | What it means | Example from the sample |
|---|---|---|
| `language` | The language Timbre 3 speaks in. **Needed.** | `"hi-IN"` |
| `voice` | One of [the 13 voices](#the-13-voices). **Needed.** | `"Shivani"` |
| `paragraphs` | The report, one paragraph per entry, each voiced with one request. **Needed.** Write numbers as words, the way people say them. | `"सबसे ज़्यादा असर डालीगंज और हुसैनाबाद की ..."` |
| `paragraph_gap_s` | The pause between paragraphs, from 0.2 to 3 seconds. Optional. | `0.9` |
| `noise` | Background noise: `kind` is `voices` (people talking nearby), `wind` (gusts) or `hiss` (a cheap microphone); `snr_db` is how much louder speech is than the noise, from 0 to 40 (lower is noisier). Optional. | `{"kind": "voices", "snr_db": 24}` |
| `names` | Names and places `compare` checks. Optional. | `["कुड़िया घाट", "अनुराधा मिश्रा"]` |

**Keep the punctuation exactly like the example:** text in double quotes, a comma after every entry except the last, square brackets around lists. **A missing comma is the most common mistake.**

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). A clear, steady voice like Shivani's suits a reporter; try a male voice too, to check the cutting works the same.

### Add feelings with audio tags

Tags only matter in [sample_report.json](sample_report.json), where they change how Timbre 3 speaks a paragraph, like `<exhales> पानी अब भी बढ़ रहा है।`. The effect lasts until the next tag or the end of the paragraph. Prisma doesn't write tags down, and `compare` leaves them out of the right answer.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Prisma tips for fast transcripts

- **Cut at pauses, not at fixed times.** Every cut on the sample fell in a pause of 0.74 to 1.2 seconds (`cut_pause_s` in `pieces.json`), so no word was split between two pieces. Cutting every 25 seconds by the clock would split words, and Prisma would get both halves wrong.
- **Expect a 429 or two.** Prisma sometimes answers "too many requests" (429) even with requests 1.1 seconds apart, more often at the start of a run. Each one adds 2 seconds. Don't run two copies of the program with the same key at once: they share the one-a-second limit.
- **Check names before you publish.** 14 of 16 name mentions came back exactly right. "निशातगंज" came back as "निषादगंज", in every way including Batch. A rule worth keeping on the desk: every name in a transcript is checked against the reporter's notes.
- **The last words are the weakest.** The reporter's sign-off at the very end, "मैं निधि श्रीवास्तव", came back as "श्री श्रीवास्तव" in all three REST ways, while Batch got it right. Read the end of every transcript against the recording.
- **Numbers come back as digits.** "दो सौ परिवारों" came back as "200 परिवारों" and "दस बजे" as "10:00 बजे", in every way.

## REST pieces or Batch: which to use

Both cost the same, ₹20 per hour of audio, so the choice is about time and features.

**How long each takes.** REST pieces take about 1.1 seconds per piece to send, because of Prisma's limit of about one request a second, plus about a second for the last piece to come back. A piece is up to 25 seconds of audio, so that is roughly **1 second of waiting for every 20 seconds of recording**. Batch took 28.6 seconds for the sample, most of it a fixed wait for the job to be picked up and checked.

| Recording | REST pieces (about) | Batch | Use |
|---|---|---|---|
| Under 30 seconds | 1 to 2 s (one request) | Tens of seconds | **REST**, one request, no cutting needed |
| 2 minutes (the sample) | **6 to 10 s** (measured) | 28.6 s (measured) | **REST pieces** |
| 5 minutes | about 15 to 20 s | **Not tested** | REST pieces, if you need the text quickly |
| 10 minutes and more | about 30 s and up, and growing | **Not tested** | **Batch.** It is no longer slower, and it does more |

Only the 2-minute row is measured. The others are worked out from it: REST time grows with the length of the recording, while most of Batch's time is waiting, which doesn't grow much. Run `compare` on one of your own recordings to see where the line falls for you.

**Use Batch, not REST pieces, when:**

- **You need to know who said what.** Batch can tell speakers apart (**diarization**); REST pieces can't, and a cut can fall between two speakers.
- **You need times for every sentence**, for subtitles. Batch returns them; this program only knows where each piece starts.
- **The recording is long, or there are many.** An hour-long meeting is 150 or more REST requests, about three minutes of sending alone. Batch takes it as one upload, and many recordings run side by side.
- **Nobody is waiting.** For an overnight archive, Batch's half-minute doesn't matter.

**Use REST pieces when** someone is waiting for the words of a recording of a few minutes: a reporter's phone-in, a doctor's dictated note, a customer's voice message to a help desk, a voice search that runs long.

**Using it from your own program.** The whole flow is three functions in [transcribe_in_pieces.py](transcribe_in_pieces.py), so a web app can import them:

```python
from pathlib import Path
from transcribe_in_pieces import gnani_key, split_recording, transcribe_pieces

rate, samples, pieces = split_recording(Path("report.wav"), max_s=25, min_pause_s=0.25)
seconds = transcribe_pieces(pieces, "hi-IN", "transcribe", "pairs", workers=4, key=gnani_key(), quiet=True)
text = " ".join(p["text"] for p in pieces if p["text"])
print(f"{len(text)} characters in {seconds:.1f} s")
```

To show words even sooner, display each piece as it comes back (`back_s` in each piece tells you when), in its place in the recording.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired (only when making the sample report). | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 401: ...` or `403` | Prisma did not accept the key. | Check the key in `.env`, or copy a fresh one from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): Prisma returned 429 for piece_02.wav. Sending it again in 2s.` | Prisma asked the program to slow down. This is common ([why](#prisma-tips-for-fast-transcripts)). | Nothing. The program sends that piece again by itself. |
| `Retrying (1 of 3): could not reach Prisma (SSLError) for piece_02.wav. ...` | The connection dropped for a moment. | Nothing. The program sends that piece again by itself. If it keeps happening, check your internet connection. |
| `Error: Prisma returned 429 on all 4 tries. Try again in a minute.` | Prisma refused the same piece four times, often because another program is using the same key. | Wait a minute and run it again, or add `--workers 2`. |
| `Retrying (1 of 3): Prisma returned 429. Waiting 10s.` | The same, during the Batch part of `compare`. | Nothing. The program waits and tries again by itself. |
| `Error: Could not reach Prisma: ConnectionError` | No internet, or Gnani couldn't be reached, during the Batch part of `compare`. | Check your connection and run it again. |
| `Error: The Prisma Batch job is still running after 900s. Run compare again later.` | Gnani was slow to finish the Batch job. | Run it again later, or add `--timeout 1800`. |
| `Error: Prisma Batch could not transcribe report.wav (FAILED): ...` | Batch could not read the recording. The rest of the line says why. | Play the file to check it isn't empty or damaged, and convert it again ([how](#use-your-own-recordings)). |
| `Error: File not found: report.wav` | There is no recording with that name in this folder. | Check the name after `--audio`, including `.wav`, and that the file is in this folder. |
| `Error: report.wav is not a WAV file this program can read. Convert it first: ffmpeg -i report.wav -ac 1 -ar 16000 report_16k.wav` | The file isn't a WAV, for example an M4A renamed to `.wav`. | Convert it with the ffmpeg line in [Use your own recordings](#use-your-own-recordings). |
| `Error: report.wav must be 16-bit mono WAV. Convert it first: ...` | The WAV is stereo, or 8-bit or 24-bit. | Convert it with the ffmpeg line the message shows. |
| `Error: report.wav is 96000 Hz; use 8,000 to 48,000 Hz (16,000 is plenty for speech).` | The recording's sample rate is unusual. | Convert it with the ffmpeg line in [Use your own recordings](#use-your-own-recordings). |
| `Error: report.wav is 0.4 s long. Record at least a second of speech.` | The recording is almost empty. | Check you converted the right file. |
| `Error: meeting.wav is 64 minutes long. Pieces over REST suit recordings up to 20 minutes; ...` | The recording is too long for this way of working. | Run the commands in the message, with `python transcribe_in_pieces.py` in front of `compare`. If the file is over 10 MB, the message starts with an ffmpeg line. Up to 40 minutes, it makes one small MP3. For a longer recording it makes parts of up to 40 minutes (`meeting_part0.mp3`, `meeting_part1.mp3`...): run the `compare` command once for each part, changing the part's number in both places. A word right at a cut can be lost or split. If the last part is only a moment long, leave it out. See also [which to use](#rest-pieces-or-batch-which-to-use) and the **Transcripts for hour-long hybrid meetings** cookbook. |
| `Error: report.wav is over 10 MB, the Batch upload limit. To use Batch, make it smaller: ...` | `compare` can't upload a file this big to Batch. | Run the commands in the message, with `python transcribe_in_pieces.py` in front of `compare`: ffmpeg makes a small MP3, or several parts for a recording over 40 minutes or one that isn't a WAV, and `--methods batch` sends each one. An MP3 works only with Batch alone, because the REST ways need a WAV to cut. To compare only the REST ways, use `--methods rest-pairs rest-none`. |
| `Error: --max-piece must be between 10 and 29 seconds (one REST request takes up to 30 s).` | `--max-piece` is out of range. | Leave it out, or use a number from 10 to 29. |
| `Error: --workers must be between 1 and 8.` | `--workers` is out of range. | Leave it out (4), or use 1 to 8. |
| `Error: --language hindi is not a Prisma language. Use one of: bn-IN, en-IN, gu-IN, hi-IN, kn-IN, ml-IN, mr-IN, pa-IN, ta-IN, te-IN.` | The language code is wrong. | Use a code from the list, like `hi-IN`. |
| `Error: Missing field 'paragraphs' in an input file. Check that file for a missing or misspelled name.` | [sample_report.json](sample_report.json), or the `.json` you gave `--reference`, is missing a field or has it misspelled. | Compare your file with [Change the sample report](#change-the-sample-report). |
| `Error: 'paragraphs' in sample_report.json must be a list of texts, none of them empty.` | `paragraphs` isn't a list in square brackets, or has an empty `""` in it. | Write it as `"paragraphs": ["...", "..."]`. |
| `Error: 'paragraph_gap_s' must be between 0.2 and 3 seconds.` | The pause between paragraphs is out of range. | Use a number like `0.9`. |
| `Error: 'noise' needs kind hiss, wind or voices, and snr_db from 0 to 40.` | The `noise` setting is wrong. | See [Change the sample report](#change-the-sample-report), or remove `noise`. |
| `Error: 'language' in sample_report.json must be one of: ...` | The sample report's language code is wrong. | Use `hi-IN`. |
| `Error: 'Shivanni' (sample_report.json) is not a voice this cookbook uses. Choose one of: ...` | The voice is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: Unknown audio tag(s) ['softly'] in ...` | A tag in [sample_report.json](sample_report.json) is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Error: Expecting ',' delimiter: line 2 column 19 (char 39)` (or another `Expecting ...` message) | A `.json` file has a punctuation mistake near that line: a missing comma or quote, or an extra comma after the last item. | Compare that line with [sample_report.json](sample_report.json). |
| `Error: sample_report.wav is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`, and the sample recording is already there. Nothing was sent or charged. | Add `--out out/my_report.wav` ([Step 8](#step-8-optional-make-the-sample-report-again)). To replace the sample on purpose, add `--force`. |
| `words: not checked (no --reference)` | You ran `compare` on your own recording without the right words. | Nothing is wrong; only the times are measured. Add `--reference` to score the words ([how](#check-a-transcript-against-the-right-words)). |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end while making the sample report. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The transcript is in the wrong script, or mostly wrong words | `--language` doesn't match the recording. | See [Which languages does this work with?](#which-languages-does-this-work-with) |
| A word is wrong right where two pieces meet | A cut fell inside a word, because there was no pause in that stretch. | Raise `--min-pause` to `0.4`, or try `--carry chain` ([how](#choose-how-the-pieces-share-context)). |

## How it works, in one picture

```mermaid
flowchart LR
  A[recording<br/>16-bit mono WAV] --> B[loudness every<br/>20 ms]
  B --> C[find pauses of<br/>0.25 s or more]
  C --> D[cut into pieces<br/>of up to 25 s]
  D --> E[odd pieces to<br/>Prisma REST,<br/>1.1 s apart]
  E --> F[each even piece<br/>with the words<br/>before it]
  F --> G[join in order]
  G --> H[transcript.txt<br/>pieces.json]
```

Reading it left to right:

1. **Recording, 16-bit mono WAV.** The sample report, or your own.
2. **Loudness every 20 ms.** The program measures how loud each fiftieth of a second is.
3. **Find pauses of 0.25 s or more.** Stretches quieter than speech, between sentences.
4. **Cut into pieces of up to 25 s.** In each 25-second stretch, it cuts at the latest of the longest pauses.
5. **Odd pieces to Prisma REST, 1.1 s apart.** Pieces 1, 3, 5 go out without waiting for answers.
6. **Each even piece with the words before it.** Piece 2 goes as soon as piece 1 is back, with piece 1's words as `previous_text`.
7. **Join in order.** The pieces' words are put back in recording order.
8. **transcript.txt, pieces.json** are saved in `out/`.

## For developers: how the code works

Everything is in one file, [transcribe_in_pieces.py](transcribe_in_pieces.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. Here it voices the sample report, and its `run()` and key checks are reused for Prisma. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` and `requests.get` for fakes: Timbre requests get a beep as long as the text, Prisma REST returns a fixed Hindi sentence, and Prisma Batch jobs finish at once with a fixed transcript. Runs `transcribe_in_pieces.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `read_wav()`, `frame_levels()`, `find_pauses()`, `plan_pieces()`, `split_recording()` | Read the WAV, measure loudness, find pauses and choose the cuts. |
| `take_turn()`, `rest_request()`, `transcribe_pieces()` | Prisma REST: the shared 1.1 s gate, one request with retries, and the three ways of carrying context. |
| `prisma()`, `batch_transcribe()` | Prisma Batch, for `compare`: upload, start, poll, download. |
| `words()`, `digits_for_numbers()`, `word_errors()`, `names_heard()` | The scoring in `compare`: folding, number words to digits, word edit distance and name matches. |
| `transcribe()`, `compare()`, `make_sample()`, `main()` | The three commands and their options. |

### Cutting at pauses

`frame_levels()` gives the RMS of every 20 ms frame (with `math.sumprod` on Python 3.12+, which is fast enough for a 20-minute file). `find_pauses()` sets a threshold from the recording itself, so the same settings work for a quiet studio and a noisy riverbank:

```python
ranked = sorted(levels)
floor, peak = ranked[len(ranked) // 10], ranked[len(ranked) * 95 // 100]  # room noise, loud speech
threshold = min(max(floor * 3, peak * 0.06), peak * 0.5)
```

`plan_pieces()` then walks the recording. In each window from a third of `--max-piece` to `--max-piece` past the last cut, it takes the pauses at least 60% as long as the longest one, and cuts in the middle of the latest of them:

```python
window = [(a, b) for a, b in pauses if start + min_s < (a + b) / 2 <= start + max_s]
if window:
    longest = max(b - a for a, b in window)
    a, b = max((p for p in window if p[1] - p[0] >= 0.6 * longest), key=lambda p: p[0])
    cut, pause = (a + b) / 2, b - a
```

"Latest" keeps pieces long, so there are fewer requests; "nearly the longest" makes cuts land between paragraphs or sentences rather than at a short breath. With no pause at all in the window, it cuts at the quietest frame in its second half. On the sample this gave 6 pieces from 15.6 to 24.1 s, cut in pauses of 0.74 to 1.2 s.

### Sending pieces side by side

Prisma REST is `POST https://api.vachana.ai/stt/v3` with the audio as multipart `audio_file` and form fields `model` (`prisma-v3.0`), `language_code`, `format` and, for context, `previous_text` (the last 1,500 characters of the words before). Requests run in a `ThreadPoolExecutor` (`--workers`, default 4), but all go through one gate:

```python
def take_turn() -> None:
    with CALL_LOCK:
        gap = LAST_CALL[0] + 1.1 - time.monotonic()
        if gap > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(gap)
        LAST_CALL[0] = time.monotonic()
```

`pairs` submits the even-indexed pieces, then submits piece `i + 1` as each piece `i` finishes:

```python
running = {pool.submit(send, i, "") for i in range(0, len(pieces), 2)}
while running:
    finished, running = wait(running, return_when=FIRST_COMPLETED)
    for future in finished:
        i = future.result()
        if i % 2 == 0 and i + 1 < len(pieces):
            running.add(pool.submit(send, i + 1, pieces[i]["text"]))
```

- Each request took 0.7 to 2.4 s to come back on the sample, so with a 1.1 s gate there are rarely more than two in flight. More workers don't make it faster; the gate does.
- Prisma returns 429 to some requests even at 1.1 s spacing, more often at the start of a run. `rest_request()` retries 429, 5xx and dropped connections after 2, 4 and 6 s. `sent_s` is the time of the attempt that worked, so the logged timings include retries.
- `previous_text` made no measurable difference on the sample (the `none` and `pairs` transcripts are word for word the same). It costs nothing extra to send.
- `format` is `transcribe` by default; `verbatim` and `codemix` are passed through and **not tested** here.

### Batch, for the comparison

`batch_transcribe()` is the flow from the Batch cookbooks: `POST .../batch/jobs` with a JSON `config` part and the file, `POST .../{job}/start`, poll `GET .../{job}` every `--poll` s (default 10, as the docs ask) until a done state, then `GET .../{job}/files` and the pre-signed `transcript_url` (no key). The text is the segments' `text` joined. With `--methods batch` alone the file is sent as it is, so it can be an MP3 or longer than 20 minutes; only the 10 MB limit is checked. The reported time runs from the upload to the downloaded transcript, so it includes up to one poll interval of idle time.

### Scoring

`words()` strips punctuation and tags, folds nukta and chandrabindu (ज़ = ज, हँ = हं), maps Devanagari digits to ASCII, drops `:00` and thousands commas, and turns Hindi number words into digits with `digits_for_numbers()` ("दो सौ" = `200`, "एक हज़ार दो सौ चार" = `1204`, "चौबीसों" = `24`). `word_errors()` is a word-level edit distance, the numerator of a word error rate. `names_heard()` counts each name's occurrences in the folded reference and the folded transcript, and takes the smaller.

The scorer is strict about spaces: "बालूअड्डा" for "बालू अड्डा" counts as two wrong words and a missed name. That is deliberate for a news desk, where a name's spelling matters.

You get:

- `out/transcript.txt`: the joined text.
- `out/pieces.json`: per piece `start_s`, `end_s`, `cut_pause_s`, `piece`, `context`, `sent_s`, `back_s`, `text`.
- `out/compare/compare.md` and `compare.json`: per way `seconds`, `first_text_s`, `text`, and with a reference `words`, `words_wrong`, `names_right`, `names_said`.
- `out/compare/pieces_rest-none.json`, `pieces_rest-pairs.json`, `pieces_rest-chain.json`: the pieces of each REST way.

### Commands and options

The program has three commands. Type the command name right after `transcribe_in_pieces.py`.

`transcribe`: cut at pauses and send the pieces to Prisma REST side by side.

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `sample_report.wav` | The recording, a 16-bit mono WAV |
| `--carry` | `pairs` | How `previous_text` is passed: `pairs`, `none` or `chain` ([how](#choose-how-the-pieces-share-context)) |
| `--language` | `hi-IN` | The language of the recording |
| `--format` | `transcribe` | Prisma's output style: `transcribe`, `verbatim` or `codemix` |
| `--max-piece` | `25` | The longest piece in seconds, 10 to 29 |
| `--min-pause` | `0.25` | The shortest quiet stretch to cut at, in seconds |
| `--workers` | `4` | Requests in flight at once, 1 to 8 |
| `--out` | `out` | Where to save `transcript.txt` and `pieces.json` |

`compare`: send the recording each way and measure speed and accuracy. It takes the same `--audio`, `--language`, `--format`, `--max-piece`, `--min-pause` and `--workers` options, and:

| Option | Default | Meaning |
|---|---|---|
| `--methods` | all four | Any of `rest-none`, `rest-pairs`, `rest-chain`, `batch`. `batch` alone also takes MP3 and recordings over 20 minutes |
| `--reference` | `sample_report.json` for the sample, otherwise none | The right words: a `.txt` file, or a `.json` like [sample_report.json](sample_report.json) |
| `--poll` | `10` | Seconds between Batch status checks (the docs ask for 10 or more) |
| `--timeout` | `900` | Give up on Batch after this many seconds |
| `--out` | `out/compare` | Where to save the comparison |

`make-sample`: voice the sample report with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--sample` | `sample_report.json` | What the sample reporter says |
| `--out` | `sample_report.wav` | Where to save the recording. If `sample_report.wav` is already there, the program stops instead of replacing it, so pass a new name |
| `--force` | off | Replace the sample that comes with this cookbook |

Defaults are found next to the script, so it runs from any folder.

## Privacy

Voice reports can name people, and calls or voice messages from the public are personal data. Recordings go to Gnani's Prisma service to be transcribed; check that your data agreement with Gnani covers that, keep recordings and `out/` on your organisation's own systems, and delete recordings you no longer need. A transcript is a draft: have a person check names, numbers and quotes before anything is published. The sample reporter is a Timbre 3 voice, and every name in the sample report is made up.

## Cost

You pay for one thing when you transcribe, and Timbre 3 only for the sample:

- **Prisma: the length of the recording.** The sample report is 116.3 s, sent once by `transcribe`. Cutting into pieces doesn't add anything: the pieces add up to the same length. `compare` sends the recording once per way, so four ways is 465.1 s.
- **Timbre 3: only to make the sample report.** 1,608 billable characters, once. You don't need it to run the included sample, or for your own recordings.

Cutting, joining and scoring happen on your computer and cost nothing.

The rates:

| Service | What it does here | Price |
|---|---|---|
| Prisma (`prisma-v3.0`, REST and Batch) | Hearing the recording | ₹20 per hour of audio (about ₹0.33 a minute) |
| Timbre 3 (`timbre-v3.0`) | Voicing the sample report | ₹18 per 10,000 characters (₹1.80 per 1,000) |

At these rates, transcribing the sample report is about ₹0.65, `compare` about ₹2.58, and `make-sample` about ₹2.89. A desk that transcribes 40 two-minute reports a day sends 80 minutes of audio, about ₹27 a day.

[Step 4](#step-4-test-it-for-free) tells you the seconds of audio before you spend anything.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 3 Dec 2026 with `prisma-v3.0` (REST and Batch) and `timbre-v3.0`, Python 3.14. The reporter is a Timbre 3 voice with made-up details, not a real person. REST timings and 429s vary from run to run.

## Next steps

Other Gnani cookbooks that build on this one:

- **Transcripts for hour-long hybrid meetings**, for recordings too long for REST pieces, with speakers, chapters and captions from Prisma Batch
- **Live lecture captions**, to see words while someone is still speaking, instead of seconds after the recording ends
- **Reading fluency assessment for schools**, which also cuts recordings for Prisma REST and passes `previous_text`, one piece at a time, to score children's reading

<details>
<summary><strong>Full script</strong> (the whole of transcribe_in_pieces.py, for reading on the web)</summary>

```python transcribe_in_pieces.py
"""Transcribe a few-minute recording in seconds: cut it at pauses, send the pieces to Prisma REST in parallel.

Make the sample voice report once (Timbre 3 voices a reporter phoning in from a flooded ghat):
    python3 transcribe_in_pieces.py make-sample
Transcribe it (pieces under 30 s, sent side by side, each second piece carrying the words before it):
    python3 transcribe_in_pieces.py transcribe
Compare the ways of sending it, and Prisma Batch, on speed and accuracy:
    python3 transcribe_in_pieces.py compare
"""

from __future__ import annotations

import argparse
import io
import json
import math
import os
import random
import re
import threading
import time
import unicodedata
import wave
from array import array
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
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

AUDIO = AudioConfig(sample_rate=16000)  # what a phone records a call at: plenty for Prisma, small to upload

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


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


STT_URL = "https://api.vachana.ai/stt/v3"
BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
FORMATS = ("transcribe", "verbatim", "codemix")
LANGUAGES = {"hi-IN", "en-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "pa-IN", "ta-IN", "te-IN"}
CARRY = ("pairs", "none", "chain")
METHODS = ("rest-none", "rest-pairs", "rest-chain", "batch")
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
REST_LIMIT_S = 30  # the longest clip one REST request takes
MAX_UPLOAD_MB = 10  # Batch direct upload limit per file
MP3_MINUTES = 40  # how much speech fits in one upload as a 32 kbps MP3 (9.6 MB)
MAX_MINUTES = 20  # past this, Batch is the better tool (see the README)
CONTEXT_CHARS = 1500  # how much of the earlier text goes in previous_text
LAST_CALL = [0.0]  # when the last Prisma call went out
CALL_LOCK = threading.Lock()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))  # -sig: also reads files saved "UTF-8 with BOM"


def clock(seconds: float) -> str:
    return f"{int(seconds // 60)}:{seconds % 60:04.1f}"


# ---------------------------------------------------------------------------
# Audio: read the recording and find the pauses to cut at
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> tuple[int, array]:
    try:
        w = wave.open(io.BytesIO(fix_wav_header(path.read_bytes())))  # also reads a WAV whose header has no real length
    except (EOFError, wave.Error):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it first: "
                         f"ffmpeg -i {path.name} -ac 1 -ar 16000 {path.stem}_16k.wav") from None
    with w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV. Convert it first: "
                             f"ffmpeg -i {path.name} -ac 1 -ar 16000 {path.stem}_16k.wav")
        rate = w.getframerate()
        if not 8000 <= rate <= 48000:
            raise ValueError(f"{path.name} is {rate} Hz; use 8,000 to 48,000 Hz (16,000 is plenty for speech).")
        return rate, array("h", w.readframes(w.getnframes()))


def wav_bytes(samples: array, rate: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())
    return buf.getvalue()


FRAME_S = 0.02  # loudness is measured every 20 ms


def frame_levels(samples: array, rate: int) -> list[float]:
    """Loudness (RMS) of each 20 ms frame."""
    n = int(rate * FRAME_S)
    square = getattr(math, "sumprod", None)  # Python 3.12+: much faster than a generator
    levels = []
    for i in range(0, len(samples) - n + 1, n):
        frame = samples[i:i + n]
        levels.append(math.sqrt((square(frame, frame) if square else sum(s * s for s in frame)) / n))
    return levels


def find_pauses(levels: list[float], min_pause_s: float) -> list[tuple[float, float]]:
    """Every stretch quieter than speech for at least min_pause_s, as (start, end) in seconds."""
    if not levels:
        return []
    ranked = sorted(levels)
    floor, peak = ranked[len(ranked) // 10], ranked[len(ranked) * 95 // 100]  # room noise, loud speech
    threshold = min(max(floor * 3, peak * 0.06), peak * 0.5)
    pauses, start = [], None
    for i, level in enumerate(levels + [math.inf]):  # the sentinel closes a pause at the very end
        if level < threshold and start is None:
            start = i
        elif level >= threshold and start is not None:
            if (i - start) * FRAME_S >= min_pause_s:
                pauses.append((start * FRAME_S, i * FRAME_S))
            start = None
    return pauses


def plan_pieces(total_s: float, levels: list[float], pauses: list[tuple[float, float]],
                max_s: float, min_s: float) -> list[dict]:
    """Cut points: in each window of max_s, the latest of the longest pauses, so pieces stay long and cuts land
    between sentences. With no pause in the window (someone talks for max_s without stopping), the quietest
    20 ms in its second half."""
    pieces, start = [], 0.0
    while total_s - start > max_s:
        window = [(a, b) for a, b in pauses if start + min_s < (a + b) / 2 <= start + max_s]
        if window:
            longest = max(b - a for a, b in window)
            a, b = max((p for p in window if p[1] - p[0] >= 0.6 * longest), key=lambda p: p[0])
            cut, pause = (a + b) / 2, b - a
        else:
            first, last = int((start + max_s / 2) / FRAME_S), int((start + max_s) / FRAME_S)
            quietest = min(range(first, min(last, len(levels))), key=levels.__getitem__)
            cut, pause = quietest * FRAME_S, 0.0
        pieces.append({"start_s": round(start, 2), "end_s": round(cut, 2), "cut_pause_s": round(pause, 2)})
        start = cut
    pieces.append({"start_s": round(start, 2), "end_s": round(total_s, 2), "cut_pause_s": None})
    return pieces


def wav_minutes(path: Path) -> float | None:
    """How long a WAV is, from its size, so a wrong length in the header doesn't matter. None if it isn't a plain WAV."""
    try:
        with wave.open(str(path)) as w:
            return path.stat().st_size / (w.getframerate() * w.getnchannels() * w.getsampwidth()) / 60
    except (EOFError, wave.Error):
        return None


def batch_command(path: Path) -> str:
    """The commands that send this file with Batch alone, made small enough for the upload limit first."""
    if path.stat().st_size <= MAX_UPLOAD_MB * 1024 * 1024:
        return f'compare --methods batch --audio "{path}"'
    to_mp3, minutes = f'ffmpeg -i "{path}" -vn -ac 1 -ar 16000 -b:a 32k', wav_minutes(path)
    # New names, so ffmpeg never writes over its own input.
    if minutes and minutes <= MP3_MINUTES + 0.5:
        small = path.with_name(path.stem + "_small.mp3")
        return f'{to_mp3} "{small}" and then compare --methods batch --audio "{small}"'
    parts, first = path.with_name(path.stem + "_part%d.mp3"), path.with_name(path.stem + "_part0.mp3")
    seconds = MP3_MINUTES * 60
    if minutes:  # equal parts, so there is no last part of only a moment
        seconds = math.ceil(minutes * 60 / math.ceil(minutes / (MP3_MINUTES + 0.5))) + 1
    return (f'{to_mp3} -f segment -segment_time {seconds} "{parts}" and then, for each part it makes, '
            f'compare --methods batch --audio "{first}" --out "out/{first.stem}"')


def split_recording(path: Path, max_s: float, min_pause_s: float) -> tuple[int, array, list[dict]]:
    """Read the WAV and cut it for REST. Batch takes the file as it is, so it never needs this."""
    rate, samples = read_wav(path)
    total = len(samples) / rate
    if total < 1:
        raise ValueError(f"{path.name} is {total:.1f} s long. Record at least a second of speech.")
    if total > MAX_MINUTES * 60:
        raise ValueError(f"{path.name} is {total / 60:.0f} minutes long. Pieces over REST suit recordings up to "
                         f"{MAX_MINUTES} minutes. Send this one to Prisma Batch only: {batch_command(path)}")
    levels = frame_levels(samples, rate)
    pieces = plan_pieces(total, levels, find_pauses(levels, min_pause_s), max_s, min_s=max_s / 3)
    for i, p in enumerate(pieces, 1):
        p["piece"] = i
        p["audio"] = wav_bytes(samples[int(p["start_s"] * rate):int(p["end_s"] * rate)], rate)
    return rate, samples, pieces


# ---------------------------------------------------------------------------
# Prisma REST: one request per piece, up to --workers at once, spaced about 1 a second
# ---------------------------------------------------------------------------

def gnani_key() -> str:
    return TimbreClient().api_key  # the same checks and messages as every other cookbook


def take_turn() -> None:
    """Prisma takes about 1 request per second per key: requests run side by side, but start 1.1 s apart."""
    with CALL_LOCK:
        gap = LAST_CALL[0] + 1.1 - time.monotonic()
        if gap > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(gap)
        LAST_CALL[0] = time.monotonic()


def rest_request(audio: bytes, name: str, form: dict, key: str) -> tuple[str, float]:
    """One piece. Returns its text and when the request that worked went out (time.monotonic())."""
    import requests

    for attempt in range(1, TRIES + 1):
        take_turn()
        sent = time.monotonic()
        try:
            response = requests.post(STT_URL, headers={"X-API-Key-ID": key}, data=form, timeout=60,
                                     files={"audio_file": (name, audio, "audio/wav")})
            problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
        except requests.RequestException as err:  # a dropped connection: send the piece again
            response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return response.json().get("transcript", "").strip(), sent
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem} for {name}. Sending it again in {2 * attempt}s.")
        time.sleep(2 * attempt)


def transcribe_pieces(pieces: list[dict], language: str, fmt: str, carry: str, workers: int, key: str,
                      quiet: bool = False) -> float:
    """Fill in 'text', 'context', 'sent_s' and 'back_s' on every piece. Returns the seconds until the last came back.

    carry none:  every piece at once, no context.
    carry pairs: pieces 1, 3, 5... at once; as soon as piece 1 is back, piece 2 goes with piece 1's words
                 as previous_text, and so on. Half the pieces get context, for about one extra round trip.
    carry chain: one piece at a time, each with all the words so far. Every piece gets context; slowest.
    """
    began = time.monotonic()

    def send(i: int, previous: str) -> int:
        p = pieces[i]
        form = {"model": STT_MODEL, "language_code": language, "format": fmt}
        if previous:
            form["previous_text"] = previous[-CONTEXT_CHARS:]  # the words just before this piece
        p["context"] = bool(previous)
        p["text"], sent = rest_request(p["audio"], f"piece_{p['piece']:02d}.wav", form, key)
        p["sent_s"], p["back_s"] = round(sent - began, 2), round(time.monotonic() - began, 2)
        if not quiet:
            label = "with context" if previous else "no context"
            print(f"  piece {p['piece']:<2} {clock(p['start_s'])}-{clock(p['end_s'])}  sent at {p['sent_s']:4.1f}s  "
                  f"back at {p['back_s']:4.1f}s  {label:<12}  {p['text'][:48]}")
        return i

    with ThreadPoolExecutor(max_workers=workers) as pool:
        if carry == "chain":
            for i in range(len(pieces)):
                send(i, " ".join(p["text"] for p in pieces[:i] if p["text"]))
        elif carry == "none":
            for future in [pool.submit(send, i, "") for i in range(len(pieces))]:
                future.result()
        else:  # pairs
            running = {pool.submit(send, i, "") for i in range(0, len(pieces), 2)}
            while running:
                finished, running = wait(running, return_when=FIRST_COMPLETED)
                for future in finished:
                    i = future.result()
                    if i % 2 == 0 and i + 1 < len(pieces):
                        running.add(pool.submit(send, i + 1, pieces[i]["text"]))
    return time.monotonic() - began


# ---------------------------------------------------------------------------
# Prisma Batch: the whole recording as one job, for the comparison
# ---------------------------------------------------------------------------

def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Batch API call, spaced to about 1 per second and retried on 429 and 5xx."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        take_turn()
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


def batch_transcribe(path: Path, language: str, fmt: str, key: str, poll: float, timeout: float) -> tuple[str, float, float]:
    """Upload, start, poll, download. Returns the text, the seconds from upload to text, and the recording's length
    as Prisma measured it (0 if it doesn't say)."""
    began = time.monotonic()
    config = {"model": STT_MODEL, "language_code": language, "format": fmt}
    with open(path, "rb") as f:
        job = prisma("post", BATCH_URL, key, files=[
            ("config", (None, json.dumps(config), "application/json")),
            ("files", (path.name, f.read())),  # the extension tells Prisma the format
        ])["job_id"]
    prisma("post", f"{BATCH_URL}/{job}/start", key)  # a job does nothing until it is started
    while True:
        status = prisma("get", f"{BATCH_URL}/{job}", key)["status"]
        if status in DONE:
            break
        if time.monotonic() - began > timeout:
            raise ValueError(f"The Prisma Batch job is still running after {timeout:.0f}s. Run compare again later.")
        time.sleep(poll)  # the docs ask for 10 s or more between polls
    files = prisma("get", f"{BATCH_URL}/{job}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        detail = files[0].get("error_message") if files else "no files in the job"
        raise ValueError(f"Prisma Batch could not transcribe {path.name} ({status}): {detail}")
    doc = prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour
    text = " ".join(s["text"].strip() for s in doc.get("segments", []) if s.get("text")) or doc.get("full_transcript", "")
    ends = [s.get("end_time") or 0 for s in doc.get("segments", [])]
    return text.strip(), time.monotonic() - began, float(doc.get("duration_seconds") or max(ends, default=0))


# ---------------------------------------------------------------------------
# Scoring: how many words and names differ from what was really said
# ---------------------------------------------------------------------------

PUNCT_RE = re.compile(r"[।॥,.;:!?\"'“”‘’()\[\]{}…\-–—/]")
# Prisma writes most numbers as digits ("चार नावें" -> "4 नावें"), so numbers said in words are turned into
# digits before comparing. A wrong number still counts as a wrong word.
HINDI_1_TO_99 = (
    "एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस "
    "इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस "
    "छत्तीस सैंतीस अडतीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अडतालीस "
    "उनचास पचास इक्यावन बावन तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ "
    "पैंसठ छियासठ सडसठ अडसठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर "
    "अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानबे "
    "बानबे तिरानबे चौरानबे पचानबे छियानबे सत्तानबे अट्ठानबे निन्यानबे"
).split()
NUMBER_WORDS = {w: i for i, w in enumerate(HINDI_1_TO_99, 1)}
SCALES = {"सौ": 100, "हजार": 1000, "लाख": 100_000, "करोड": 10_000_000}  # spelled as words() folds them


def number_value(word: str) -> int | None:
    if word in NUMBER_WORDS:
        return NUMBER_WORDS[word]
    if word.endswith("ों") and word[:-2] in NUMBER_WORDS:  # चौबीसों घंटे: all twenty-four hours
        return NUMBER_WORDS[word[:-2]]
    return None


def digits_for_numbers(tokens: list[str]) -> list[str]:
    """दो सौ -> 200, चौबीस -> 24, एक हज़ार दो सौ -> 1200. Other words pass through unchanged."""
    out, total, current, in_number = [], 0, 0, False
    for word in tokens + [""]:  # the empty sentinel ends a number at the very end
        value = number_value(word)
        if value is not None and current % 100 == 0:  # "दो सौ चार": a unit after a hundred joins the number
            current, in_number = current + value, True
        elif word in SCALES and in_number:
            scale = SCALES[word]
            if scale == 100:
                current = (current or 1) * 100
            else:
                total, current = total + (current or 1) * scale, 0
        else:
            if in_number:
                out.append(str(total + current))
                total, current, in_number = 0, 0, False
                if value is not None:  # two numbers in a row ("दो तीन"): start the next one
                    current, in_number = value, True
                    continue
            if word:
                out.append(word)
    return out


def words(text: str) -> list[str]:
    """Text to comparable words: no punctuation, nukta and chandrabindu folded (ज़/ज, हँ/हं are one word),
    Devanagari digits and number words as plain digits."""
    text = unicodedata.normalize("NFD", TAG_RE.sub(" ", text)).replace("़", "")  # nukta
    text = unicodedata.normalize("NFC", text).replace("ँ", "ं")  # chandrabindu -> anusvara
    text = text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    text = re.sub(r"(\d):00\b", r"\1", re.sub(r"(?<=\d),(?=\d)", "", text))  # 10:00 बजे -> 10 बजे, 1,200 -> 1200
    return digits_for_numbers(PUNCT_RE.sub(" ", text).casefold().split())


def word_errors(reference: list[str], heard: list[str]) -> int:
    """Words swapped, missed or added (word-level edit distance)."""
    row = list(range(len(heard) + 1))
    for i, ref in enumerate(reference, 1):
        prev, row[0] = row[0], i
        for j, got in enumerate(heard, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (ref != got))
    return row[-1]


def names_heard(names: list[str], reference: str, heard: str) -> tuple[int, int]:
    """How many times each name is said, and how many of those Prisma spelled exactly as in the reference."""
    ref, got = f" {' '.join(words(reference))} ", f" {' '.join(words(heard))} "
    said = right = 0
    for name in names:
        key = f" {' '.join(words(name))} "
        said += ref.count(key)
        right += min(ref.count(key), got.count(key))
    return right, said


def load_reference(path: Path) -> tuple[str, list[str]]:
    """The right transcript: sample_report.json (paragraphs and names) or a plain .txt file."""
    if path.suffix.lower() == ".json":
        data = load_json(path)
        if not isinstance(data["paragraphs"], list) or not all(isinstance(p, str) for p in data["paragraphs"]):
            raise ValueError(f"'paragraphs' in {path.name} must be a list of texts.")
        return " ".join(data["paragraphs"]), list(data.get("names", []))
    return path.read_text(encoding="utf-8-sig"), []


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def check_options(args) -> None:
    if args.language not in LANGUAGES:
        raise ValueError(f"--language {args.language} is not a Prisma language. Use one of: {', '.join(sorted(LANGUAGES))}.")
    if not 10 <= args.max_piece <= 29:
        raise ValueError("--max-piece must be between 10 and 29 seconds (one REST request takes up to 30 s).")
    if not 1 <= args.workers <= 8:
        raise ValueError("--workers must be between 1 and 8.")


def save_pieces(pieces: list[dict], out: Path, name: str) -> None:
    rows = [{k: v for k, v in p.items() if k != "audio"} for p in pieces]
    (out / name).write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def keep_earlier(out: Path, names: list[str]) -> None:
    """Results already in this folder were paid for, and you may have edited them. Move them to a folder of their own."""
    old = [out / n for n in names if (out / n).exists()]
    if not old:
        return
    when, n = datetime.fromtimestamp(max(p.stat().st_mtime for p in old)), 1
    kept = out / f"earlier_{when:%Y%m%d-%H%M%S}"
    while kept.exists():
        n += 1
        kept = out / f"earlier_{when:%Y%m%d-%H%M%S}_{n}"
    kept.mkdir()
    for path in old:
        path.replace(kept / path.name)
    print(f"Note: the earlier {', '.join(p.name for p in old)} moved to {kept}.")


def transcribe(args) -> None:
    check_options(args)
    rate, samples, pieces = split_recording(args.audio, args.max_piece, args.min_pause)
    key = gnani_key()
    total = len(samples) / rate
    args.out.mkdir(parents=True, exist_ok=True)
    print(f"{args.audio.name}: {clock(total)} long, cut at pauses into {len(pieces)} pieces "
          f"(longest {max(p['end_s'] - p['start_s'] for p in pieces):.1f} s). Sending with carry '{args.carry}':")
    took = transcribe_pieces(pieces, args.language, args.format, args.carry, args.workers, key)
    text = " ".join(p["text"] for p in pieces if p["text"])
    keep_earlier(args.out, ["transcript.txt", "pieces.json"])
    (args.out / "transcript.txt").write_text(text + "\n", encoding="utf-8")
    save_pieces(pieces, args.out, "pieces.json")
    print(f"Saved transcript.txt and pieces.json to {args.out}. Text ready {took:.1f} s after the first piece was "
          f"sent, for {clock(total)} of audio. Prisma audio: {total:.1f} s.")


def compare(args) -> None:
    check_options(args)
    reference_path = args.reference
    if reference_path is None and args.audio.resolve() == (HERE / "sample_report.wav").resolve():
        reference_path = HERE / "sample_report.json"  # the sample's own script is the right answer
    reference, names = load_reference(reference_path) if reference_path else ("", [])
    if not args.audio.is_file():
        raise ValueError(f"File not found: {args.audio}")
    pieces, total = [], 0.0
    if args.methods != ["batch"]:  # Batch alone takes MP3 and long recordings, so there is nothing to cut or check
        rate, samples, pieces = split_recording(args.audio, args.max_piece, args.min_pause)
        total = len(samples) / rate
    if "batch" in args.methods and args.audio.stat().st_size > MAX_UPLOAD_MB * 1024 * 1024:
        raise ValueError(f"{args.audio.name} is over {MAX_UPLOAD_MB} MB, the Batch upload limit. "
                         f"To use Batch, make it smaller: {batch_command(args.audio)}"
                         + (". To compare only the REST ways, leave batch out of --methods." if pieces else ""))
    key = gnani_key()
    args.out.mkdir(parents=True, exist_ok=True)
    if pieces:
        print(f"{args.audio.name}: {clock(total)} long, {len(pieces)} pieces for REST. "
              f"Each way sends the whole recording once ({clock(total * len(args.methods))} of Prisma audio in all).")
    else:
        print(f"{args.audio.name}: sending the whole recording to Prisma Batch.")
    results, saved = [], ["compare.md", "compare.json"] + [f"pieces_{m}.json" for m in METHODS]
    for method in args.methods:
        if method == "batch":
            print(f"  batch      uploading, then checking every {args.poll:.0f} s until the job is done...")
            text, took, length = batch_transcribe(args.audio, args.language, args.format, key, args.poll, args.timeout)
            first, total = took, total or length
        else:
            for p in pieces:
                p["text"] = ""
            took = transcribe_pieces(pieces, args.language, args.format, method.split("-")[1], args.workers, key,
                                     quiet=True)
            text = " ".join(p["text"] for p in pieces if p["text"])
            first = min(p["back_s"] for p in pieces)
            keep_earlier(args.out, saved)  # not before the first way has worked
            saved = []
            save_pieces(pieces, args.out, f"pieces_{method}.json")
        row = {"method": method, "seconds": round(took, 1), "first_text_s": round(first, 1), "text": text}
        if reference:
            ref_words = words(reference)
            row["words"], row["words_wrong"] = len(ref_words), word_errors(ref_words, words(text))
            row["names_right"], row["names_said"] = names_heard(names, reference, text)
        results.append(row)
        print(f"  {method:<10} {row['seconds']:6.1f} s   {score_text(row)}")

    keep_earlier(args.out, saved)
    (args.out / "compare.json").write_text(json.dumps({"recording": args.audio.name, "seconds": round(total, 1),
                                                       "results": results}, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8")
    write_compare_md(args.out / "compare.md", args.audio.name, total, len(pieces), results, bool(reference))
    print(f"Saved compare.md and compare.json to {args.out}. Prisma audio: {total * len(args.methods):.1f} s.")


def score_text(row: dict) -> str:
    if "words" not in row:
        return "words: not checked (no --reference)"
    pct = 100 * row["words_wrong"] / max(row["words"], 1)
    names = f"   names right {row['names_right']}/{row['names_said']}" if row["names_said"] else ""
    return f"words wrong {row['words_wrong']:>3}/{row['words']} ({pct:4.1f}%){names}"


def write_compare_md(path: Path, name: str, total: float, n_pieces: int, results: list[dict], scored: bool) -> None:
    lines = [f"# {name}: REST pieces or Batch", "",
             f"Recording: {clock(total)} long" + (f", cut into {n_pieces} pieces for REST." if n_pieces else "."), "",
             "| Way | Text ready after | First text after | Words wrong | Names right |",
             "|---|---|---|---|---|"]
    for r in results:
        wrong = f"{r['words_wrong']} of {r['words']} ({100 * r['words_wrong'] / max(r['words'], 1):.1f}%)" if scored else "not checked"
        names = f"{r['names_right']} of {r['names_said']}" if scored and r["names_said"] else "not checked"
        lines.append(f"| {r['method']} | {r['seconds']:.1f} s | {r['first_text_s']:.1f} s | {wrong} | {names} |")
    for r in results:
        lines += ["", f"## {r['method']}", "", r["text"] or "(no text)"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# make-sample: voice the sample report with Timbre 3, as a phone would record it on a riverbank
# ---------------------------------------------------------------------------

def noise(n: int, kind: str, rng: random.Random, rate: int) -> list[float]:
    """Background noise with an RMS of 1: hiss (a cheap microphone), wind (gusts) or voices (people nearby)."""
    out, low = [], 0.0
    phase = rng.random() * 6.28
    for i in range(n):
        white = rng.gauss(0, 1)
        if kind == "hiss":
            out.append(white)
            continue
        low = 0.97 * low + 0.03 * white  # low rumble
        t = i / rate
        if kind == "wind":  # gusts that rise and fall every few seconds
            out.append(low * (0.5 + 0.5 * abs(math.sin(6.28 * t / 4.3 + phase))) + 0.1 * white)
        else:  # voices: muffled talk that rises and falls a few times a second
            out.append(low * (0.4 + 0.6 * abs(math.sin(6.28 * 2.3 * t + phase))) + 0.1 * white)
    rms = math.sqrt(sum(x * x for x in out) / max(n, 1)) or 1
    return [x / rms for x in out]


def add_noise(track: array, spec: dict | None, rng: random.Random, rate: int) -> array:
    if not spec:
        return track
    voiced = [s for s in track if s]
    speech_rms = math.sqrt(sum(s * s for s in voiced) / max(len(voiced), 1)) or 1000
    level = speech_rms / 10 ** (spec["snr_db"] / 20)  # snr_db: how much louder the speech is than the noise
    bed = noise(len(track), spec["kind"], rng, rate)
    return array("h", (max(-32768, min(32767, int(s + level * b))) for s, b in zip(track, bed)))


def make_sample(args) -> None:
    keep_sample(args.out, HERE / "sample_report.wav", args.force)
    report = load_json(args.sample)
    check_voice(report["voice"], args.sample.name)
    if report["language"] not in LANGUAGES:
        raise ValueError(f"'language' in {args.sample.name} must be one of: {', '.join(sorted(LANGUAGES))}.")
    paragraphs = report["paragraphs"]
    if not isinstance(paragraphs, list) or not paragraphs or not all(isinstance(p, str) and p.strip() for p in paragraphs):
        raise ValueError(f"'paragraphs' in {args.sample.name} must be a list of texts, none of them empty.")
    for text in paragraphs:
        check_tags(text)
    gap = report.get("paragraph_gap_s", 0.9)
    if not 0.2 <= gap <= 3:
        raise ValueError("'paragraph_gap_s' must be between 0.2 and 3 seconds.")
    spec = report.get("noise")
    if spec and (spec.get("kind") not in ("hiss", "wind", "voices") or not 0 <= spec.get("snr_db", -1) <= 40):
        raise ValueError("'noise' needs kind hiss, wind or voices, and snr_db from 0 to 40.")

    client, rate, billable = TimbreClient(), AUDIO["sample_rate"], 0
    track = array("h", bytes(int(0.6 * rate) * 2))  # the phone starts recording a moment before she speaks
    for i, text in enumerate(paragraphs, 1):
        audio = client.synthesize(text, voice=report["voice"], model=MODEL, language=report["language"],
                                  audio_config=AUDIO)
        billable += len(text)
        with wave.open(io.BytesIO(audio)) as w:
            if w.getframerate() != rate or w.getsampwidth() != 2:
                raise ValueError(f"Expected {rate} Hz 16-bit audio, got {w.getframerate()} Hz.")
            clip = array("h", w.readframes(w.getnframes()))
        track.extend(clip)
        track.extend(array("h", bytes(int(gap * rate) * 2)))
        print(f"  paragraph {i}  {len(clip) / rate:5.1f}s  {text[:56]}")
    track = add_noise(track, spec, random.Random(7), rate)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(wav_bytes(track, rate))
    where = f", {spec['kind']} noise at {spec['snr_db']} dB" if spec else ""
    print(f"Saved {args.out.name}: {clock(len(track) / rate)}, {rate // 1000} kHz mono{where}. Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    m = sub.add_parser("make-sample", help="voice the sample report with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_report.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_report.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")

    def common(p):
        p.add_argument("--audio", type=Path, default=HERE / "sample_report.wav", help="a 16-bit mono WAV file")
        p.add_argument("--language", default="hi-IN")
        p.add_argument("--format", choices=FORMATS, default="transcribe")
        p.add_argument("--max-piece", type=float, default=25, help="longest piece in seconds (REST takes up to 30)")
        p.add_argument("--min-pause", type=float, default=0.25, help="shortest quiet stretch to cut at, in seconds")
        p.add_argument("--workers", type=int, default=4, help="requests in flight at once")

    t = sub.add_parser("transcribe", help="cut at pauses and send the pieces to Prisma REST side by side")
    common(t)
    t.add_argument("--carry", choices=CARRY, default="pairs", help="how previous_text is passed between pieces")
    t.add_argument("--out", type=Path, default=HERE / "out")

    c = sub.add_parser("compare", help="REST with each kind of carry, and Batch: speed and accuracy")
    common(c)
    c.add_argument("--methods", nargs="+", choices=METHODS, default=list(METHODS))
    c.add_argument("--reference", type=Path, help="the right transcript (.txt, or .json like sample_report.json)")
    c.add_argument("--poll", type=float, default=10, help="seconds between Batch status checks")
    c.add_argument("--timeout", type=float, default=900, help="give up on Batch after this many seconds")
    c.add_argument("--out", type=Path, default=HERE / "out" / "compare")

    args = parser.parse_args()
    {"make-sample": make_sample, "transcribe": transcribe, "compare": compare}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
