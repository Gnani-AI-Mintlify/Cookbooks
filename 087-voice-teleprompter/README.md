# Voice activated teleprompter for Hindi and Hinglish scripts

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Build a voice activated teleprompter in your browser. It listens with Gnani's Prisma speech-to-text, scrolls as you read your Hindi or Hindi-English script, waits when you pause or go off script, and picks up again when you return.

> **Hear the sample first:** open [sample.mp3](sample.mp3). It is 45 seconds of a presenter misreading her script on purpose. She chats about her uncle, comes back, says a wrong number, repeats a line, and then skips one. The teleprompter follows all of it.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Difficulty** | Intermediate. No coding, but you use a terminal and a web page. |
| **Language of the sample** | Hindi with English words, as people speak it. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser. A microphone only when you read your own script ([Step 7](#step-7-read-your-own-script-with-a-microphone)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [What was tested, and what can go wrong](#what-was-tested-and-what-can-go-wrong)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Common questions](#common-questions)
14. [Next steps](#next-steps)

## What this does, in plain words

A **teleprompter** shows your script in big letters while you look at the camera. Most scroll at a fixed speed, so you chase the text. This one listens, and moves only when you do.

The sample is a script by Ritu, a made-up presenter in Indore, about buying a second-hand laptop. Her recording was made with **Timbre 3**, Gnani's text-to-speech service, so no real person's voice is in this folder.

| When the speaker | The page |
|---|---|
| Reads the script | Greys out the words that were read, and scrolls |
| Pauses | Waits |
| Says something that isn't in the script | Waits at the same line, with an orange bar beside it |
| Comes back to the script | Carries on from there |
| Skips a line, or repeats one | Jumps to the line they are on |
| Says a wrong word or number | Carries on. The words around it are enough. |

**How it knows where you are.** **Prisma**, Gnani's speech-to-text service, writes down what you say, a second or two at a time. The program then looks for those words in your script. This works even when Prisma writes a word differently: `laptop` or `लैपटॉप`, `15` or `पंद्रह`, `4th` or `चौथी`.

**You get:**

| You get | What it is |
|---|---|
| **The teleprompter page** | Your script in your browser, with text size, mirror and arrow-key controls |
| `read_through.md` | After each take: the lines you skipped, repeated or added to. Useful when you edit the video. |

## Which languages does this work with?

| You read in | Use | What to expect |
|---|---|---|
| **Hindi with English words** | Nothing to change (`hi-IN`) | **Recommended.** This is what the sample uses and what was tested. |
| Hindi only | Nothing to change | Works the same way |
| English | `--language en-IN` | **Not tested** |
| Another Indian language, such as Tamil | `--language ta-IN` | **Not tested** |

**Write Hindi in Hindi script (देवनागरी).** Prisma writes Hindi in Hindi script, so that is what the program looks for. Hindi typed in English letters ("namaste doston") is not recommended, and not tested. English words can be in either script.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `namaste` in English letters and it turns into `नमस्ते` as you go. Paste the result into your script file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [follow_voice.py](follow_voice.py) | **The program itself.** You run this. | No |
| [script.txt](script.txt) | **The script to read.** | **Yes**, for your own ([how](#write-your-own-script)) |
| [teleprompter.html](teleprompter.html) | **The page** you read from. The program opens it. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [check_matching.py](check_matching.py), [check_cases.json](check_cases.json) | **The awkward cases:** skipped, repeated, added and misheard words, checked without a key. | Only to add your own |
| [sample_take.wav](sample_take.wav) | **The sample recording** (75 seconds). | No |
| [sample_take.json](sample_take.json), [sample_take_times.json](sample_take_times.json) | What the sample presenter says, and when she says it. | Only to change the sample ([how](#change-the-sample-recording)) |
| [sample_heard.json](sample_heard.json) | What Prisma heard on a real run, saved so the test run can replay it. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | 45 seconds of the sample recording. | No |
| `out/` | Appears after your first run. The reports are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.11 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`087-voice-teleprompter`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

### 4. Later: a microphone

[Step 7](#step-7-read-your-own-script-with-a-microphone) uses the microphone in your laptop, or a clip-on one. **You don't need one for the first run.**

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

This plays the sample recording to a pretend version of Prisma on your own computer. **Nothing is sent to Gnani.**

**Windows:**

```powershell
python dry_run.py follow_voice.py follow --out out/test
```

**Mac:**

```bash
python3 dry_run.py follow_voice.py follow --out out/test
```

It takes a few seconds. **You should see** each piece of speech, the line the page would be on, and what the program made of it:

```text
Script: 9 lines, 137 words. Playing sample_take.wav (74.8 s) to prisma-v3.0 at the speed it was spoken:
  00:02.6  line 1   reading                 नमस्ते दोस्तों।
  ...
           (quiet, waiting)
  ...
  00:25.4  line 4   not in script, waiting  वैसे कल मेरे चाचाजी भी यही।
  ...
  00:31.7  line 4   reading                 पहली चीज़ है battery।
  ...
  00:49.6  line 5   went back               screen
  ...
  00:57.0  line 7   jumped ahead            4th चीज़ है bill।
  ...
Right line: 10 of 10 parts.
Saved out\test\read_through.md and out\test\follow.json. Prisma audio: 75.8 s.
[dry run] 1 request(s), 0 characters, 75.8 s of audio streamed to Prisma
```

(On a Mac the paths show with `/`.) The last line counts what went to the pretend Prisma on your computer. Nothing left your computer, and no credit was used.

**Optional: check the awkward cases.** You can skip this and go to Step 5. It needs no key either:

**Windows:**

```powershell
python dry_run.py check_matching.py
```

**Mac:**

```bash
python3 dry_run.py check_matching.py
```

**You should see** `ok` on every group:

```text
  ok    awkward moments, written by hand: 23 of 23
  ok    a jump from every line to every line: 90 of 90
  ok    one word in five dropped or changed: 540 of 540
  ok    remarks that are not in the script: 216 of 216
  ok    another script: jumps: 90 of 90
  ok    another script: dropped or changed words: 536 of 540
  ok    another script: remarks: 216 of 216
  known limit: 'अगली बार हम phone की बात करेंगे' moves the marker from 2 of 9 places
7 of 7 groups passed. Nothing was sent to Gnani.
[dry run] 0 request(s), 0 characters
```

`536 of 540` and the `known limit` line are expected. They are not errors.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python follow_voice.py serve
```

**Mac:**

```bash
python3 follow_voice.py serve
```

**You should see** this line, and the teleprompter opens in your browser:

```text
Script: 9 lines, 137 words. Open http://127.0.0.1:8765 in your browser. Press Ctrl+C here to stop.
```

(That address means "this computer". The page is not on the internet.)

Press **Play the sample**. You hear the presenter, and the page follows her for 75 seconds. Watch for these moments:

| At about | She | The page |
|---|---|---|
| 13 seconds | Stops for 5 seconds | "Quiet. Waiting for you." |
| 23 seconds | Talks about her uncle | "Not in the script. Waiting here." |
| 30 seconds | Reads the battery line, with दस (10) for पंद्रह (15) | Carries on |
| 45 seconds | Repeats the screen line | "Went back with you." |
| 55 seconds | Skips the keyboard line | "Jumped ahead with you." |

**The page moves in small steps, one or two seconds behind the voice.** Prisma sends words back a few at a time, not one by one. The next lines are always on the screen, so you can read on without waiting.

When you're done, click the terminal and press **Ctrl + C**.

### Step 6: Read the report

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `read_through.md` | What was skipped, repeated and added, with the time | Any text editor (Notepad, TextEdit, VS Code) |
| `follow.json` | Every piece Prisma heard and where it was placed, for other programs | You don't need it |

From the real run:

```text
## Lines skipped

- line 6: तीसरी चीज़ है keyboard। Notepad खोलकर हर एक बटन दबाइए, space bar भी।

## Went back

- 00:49.6 line 5

## Said, but not in the script

- 00:25.3 वैसे कल मेरे चाचाजी भी यही।
...
```

Each time you press **Play the sample** or **Start with my microphone**, the last report is replaced. Copy the file if you want to keep it.

### Step 7: Read your own script with a microphone

You can try this with the sample script first.

1. Start the page again with the command from [Step 5](#step-5-run-it-for-real).
2. Press **Start with my microphone**, and allow the microphone when the browser asks. **It listens until you press Stop, or for 14 minutes.**
3. Read aloud at your normal speed. Try a pause, a remark of your own and a skipped line.
4. Press **Stop**. The marker stays where you stopped, so **Start** goes on from that line.

| Control | What it does |
|---|---|
| Click a line | Moves the marker there |
| **Up** and **Down** arrow keys, or a presentation clicker | Move one line |
| **A−** and **A+** | Make the text smaller or bigger |
| **Mirror** | Flips the text, for a teleprompter with a glass in front of the camera |
| **Back to the top** | Starts the script again |

One teleprompter session lasts up to 14 minutes, because Gnani's Prisma closes a connection at 15. Press **Start** again to go on.

## Make it your own

### Write your own script

Make a new text file in this folder, such as `my_script.txt`, with one or two sentences on each line:

```text
नमस्ते, मैं हूँ अमित।                                  -> one line on the page
[मुस्कुराइए]                                         -> a note to yourself: shown in blue, never waited for
आज हम 3 आसान recipes बनाएँगे। [प्लेट दिखाइए]           -> a note can also sit at the end of a line
```

The part after `->` is an explanation. Don't put it in your file.

- Put notes in **square brackets**. Everything else is something you will say.
- Numbers can be digits or words: `15`, `१५` or `पंद्रह`.
- The limit is 5,000 words, which is about 35 minutes of speech.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

**Windows:**

```powershell
python follow_voice.py serve --script my_script.txt
```

**Mac:**

```bash
python3 follow_voice.py serve --script my_script.txt
```

After you edit the file, refresh the page. You don't need to restart the program.

### Follow your own recording

This is a good way to test a script before you film. Save the recording as a 16-bit WAV. The free tool [ffmpeg](https://ffmpeg.org/download.html) converts a phone recording (the same command on Windows and Mac):

```bash
ffmpeg -i my_take.m4a -ac 1 -ar 16000 -sample_fmt s16 my_take.wav
```

**Windows:**

```powershell
python follow_voice.py follow --script my_script.txt --audio my_take.wav --out out/my_take
```

**Mac:**

```bash
python3 follow_voice.py follow --script my_script.txt --audio my_take.wav --out out/my_take
```

### Change how quickly it reacts

`--piece-s` sets how often Prisma sends words back while you talk without a pause. The default is `1.5` seconds. Try `1.0` for a faster page, though Prisma mishears more when it gets shorter pieces. Try `2.5` if the page jumps about. Only `1.5` was tested with the full sample.

### Change the sample recording

Edit the words in [sample_take.json](sample_take.json), and change `"voice"` there to use another voice. The words use female grammar (such as "बोलती हूँ"), so change them too if you pick a male voice. For each part, `line` is the script line the marker should be on when that part ends. Then make the recording with Timbre 3 under a new name:

**Windows:**

```powershell
python follow_voice.py make-sample --out out/my_sample.wav
```

**Mac:**

```bash
python3 follow_voice.py make-sample --out out/my_sample.wav
```

The sample is 822 characters. To follow it, run this (on a Mac, type `python3` instead of `python`):

```text
python follow_voice.py follow --audio out/my_sample.wav --out out/my_sample
```

The program then tells you how many parts ended on the right line. Do this for real: the test run always replays the words of the original sample.

The voice must be one of these 13: Avinash, Shubham, Prakash, Devansh, Yashraj and Harshad (male), or Shivani, Lakshmi, Kalpana, Chetana, Vasudha, Riyaa and Tarika (female).

## What was tested, and what can go wrong

**No real microphone and no real person was used in the tests.**

| Tested | How |
|---|---|
| Following the sample | Live with Prisma, twice. The right line in 10 of 10 parts each time. |
| The microphone button | Live with Prisma, in a Chromium browser, with the sample recording fed in as if it were a microphone. It waited, went back and jumped ahead correctly. |
| The awkward cases | On the computer only, with typed words, on two scripts |
| **Not tested** | A real microphone, a real voice, a noisy room, two people talking, a glass teleprompter, Firefox, Safari, a phone, or a session near 14 minutes |

**So test it with your own voice, in your own room, before you film.**

- **A remark made of the script's own words can move the marker.** On the sample script, "अगली बार हम phone की बात करेंगे" looks like the first line, "आज हम बात करेंगे". Click the right line, or read on and it corrects itself.
- **After a jump it may wait for a few more words.** "चीज़ है" is in four lines of the sample, so the program waits until the words fit only one place.
- **Don't let the microphone hear another voice.** It follows whoever reads the script.
- **Keep the arrow keys or a clicker in reach** for a live event. They always win over the voice.

## If something goes wrong

The program checks your files before it sends anything. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` (or `'requests'`, `'websockets'`, `'aiohttp'`) | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Error: Prisma refused the connection with HTTP 401. Check GNANI_API_KEY.` (or `403`), or `Timbre API returned 401` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Could not open the Prisma connection: ...` or `Error: The Prisma connection closed early: ...` | The live connection failed or dropped. | Check your internet connection and press Start again. |
| `Error: Prisma did not accept the settings: ...` or `Error: Prisma said: ...` | Prisma refused a setting. The rest of the line says why. | Check `--language`. |
| `Error: Prisma heard no speech in ...` | The recording is silent, or in another language. | Play the file, and check `--language`. |
| `Error: script.txt has no words to speak. ...` | The file is empty, or has only [notes]. | Write what you will say outside the brackets. |
| `Error: script.txt has 6200 words, and the limit is 5000. Split it into parts.` | The script is too long. | Make two files. |
| `Error: 'utf-8' codec can't decode byte ...` | The script wasn't saved as UTF-8 plain text. | Save it again as UTF-8 ([how](#write-your-own-script)). |
| `Error: File not found: ...` | A file name in your command is misspelled. | Check the spelling, and that the file is in this folder. |
| `Error: my_take.wav is empty or cut off. Save it again as a 16-bit WAV.` | The file has no sound in it, or was not copied fully. | Export or copy the recording again. |
| `Error: my_take.wav must be a 16-bit WAV at one of ...` or `Error: could not read a WAV file ...` | The recording has the wrong format, or is an MP3 or M4A renamed to `.wav`. | Convert it with ffmpeg ([how](#follow-your-own-recording)). |
| `Error: my_take.wav is longer than 14 minutes. Split it into parts.` | Prisma closes a connection at 15 minutes. | Cut the recording in two. |
| `Error: --piece-s must be between 0.8 and 5.` | The number is out of range. | Try `1.5`. |
| `Error: Missing field 'X' in an input file. ...` or `Error: Expecting ',' delimiter: ...` | A name, comma or quote is missing in [sample_take.json](sample_take.json). | Compare it with the original file. |
| `Error: 'Riya' in sample_take.json is not a voice this cookbook uses. ...` | The voice name is misspelled. | Use a name from the list in the message. |
| `Error: Line 19 in sample_take.json is not in script.txt, ...` | `line` is bigger than the number of spoken lines. | Count the lines again, without the [notes]. |
| `Error: Unknown audio tag(s) [...]` | A word in angle brackets isn't one of Timbre 3's tags. | Remove it, or fix the spelling. |
| `Error: sample_take.wav is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. | Add `--out out/my_sample.wav`. |
| `Retrying (1 of 3): ...` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `Error: [Errno 10048] ...` or `Address already in use` | Another program, or an earlier run, is using port 8765. | Press **Ctrl + C** in the other terminal, or add `--port 8766`. |
| The page says "The browser was not allowed to use the microphone" | You pressed Block, or the computer blocks it. | Click the icon beside the address and allow the microphone. On a Mac, also check **System Settings > Privacy & Security > Microphone**. |
| The page says "This microphone runs at ... Hz, which Prisma can't take." | Your sound device runs at an unusual rate. | Set it to 48000 Hz in your computer's sound settings. |
| The page says "The teleprompter is already running in another tab." | Only one tab can listen at a time. | Press **Stop** in the other tab. |
| The page says "Not in the script" while you are reading it | Prisma mishears you, often because of noise. | Look at the terminal to see what it heard. Move closer to the microphone, or click your line. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[Your voice<br/>or a recording] --> B[follow_voice.py<br/>cuts it into short pieces]
  B --> C[Prisma realtime<br/>speech to text]
  C --> D[Matcher<br/>finds the words in the script]
  E[script.txt] --> D
  D --> F[Teleprompter page<br/>scrolls or waits]
  D --> G[read_through.md]
```

Reading it left to right:

1. **Your voice** goes from the browser to the program on your computer.
2. **The program** passes it to Prisma, and closes a piece about every 1.5 seconds.
3. **Prisma** sends back the words in that piece, about 0.3 seconds later.
4. **The matcher** looks for the words in your script, near the marker first.
5. **The page** scrolls if there is a good match, and waits if there isn't.
6. **read_through.md** is written when you stop.

## For developers: how the code works

Everything is in one file, [follow_voice.py](follow_voice.py), plus the page. The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, and the one-line error messages, shared by every cookbook. Only `make-sample` calls Timbre. If you change it, change it in the other cookbooks too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake Timbre, and `websockets.connect` for a fake Prisma that replays [sample_heard.json](sample_heard.json) by audio time. Logs every request to `out/dry_run_requests.json`. |
| `to_words()`, `sound_key()`, `same()` | Put the script and the transcript into one comparable form. |
| `Script` | Lines, notes, words, and how much each word is worth. |
| `Matcher` | `heard(text)` moves `position`, or leaves it. No network and no clock, so it is easy to test. |
| `Listener` | The Prisma connection: sends sound, forces short pieces, and gives each transcript to the matcher. |
| `follow()`, `serve()`, `make_sample()` | The three commands. |
| `read_mono()`, `write_report()`, `check_against()` | Read the WAV, write the two report files, and compare a run with `_times.json`. |
| [check_matching.py](check_matching.py) | Hand-written cases, plus generated jumps, noise and remarks. |

### Comparing words across two scripts

Prisma decides for itself whether to write `laptop` or `लैपटॉप`. `sound_key()` reduces both to consonants (`lptp`). Numbers in words become digits (`दो हज़ार छब्बीस` is `2026`), and ordinals get one form (`चौथी` and `4th`). A number matches only the same number, so `10` never counts as `15`. The line still matches, because the words around it do.

### Finding the place

`places()` runs a local alignment (Smith-Waterman) of the last few heard words against the whole script. It tolerates extra, missing and wrong words, and gives one score for each place the speech could end. `find()` then decides:

```python
if -NEAR <= jump <= NEAR and place["to"] > self.position:
    # Reading on needs little proof, but half of what was just said has to be in the script.
    enough = place["matched"] >= len(new) / 2
    need, handicap = 1.2 if not enough else 0.15 if jump == 0 else 0.7, 0.0
elif -SOON <= jump <= SOON:
    need, handicap = CLOSE_JUMP, 0.3
else:
    need, handicap = FAR_JUMP, 0.6
```

- **A word that appears once in the script scores 1.** One that appears twice scores 0.7, and a more common one 0.4. A word whose sound key is a single letter scores half of that, so है alone never moves the marker far.
- **A far jump must beat every other place by `MARGIN`.** Otherwise the words are kept in `recent` and tried again with the next piece.
- **If another place fits clearly better than reading on, it waits too.** "चौथी चीज़ है" partly fits the next line, "तीसरी चीज़ है".
- One call takes about 45 ms on a 4,800-word script and far less on a normal one. It runs on the event loop.

### Getting words back quickly

Prisma realtime sends one final transcript per piece of speech, and a piece ends at a pause. A presenter can talk for 10 seconds without one. So `Listener.send()` closes the piece itself:

```python
if open_s >= self.piece_s and (quiet_s > 0 or open_s >= self.piece_s + GRACE_S):
    await ws.send(json.dumps({"type": "commit"}))
    open_s = 0.0
```

The cut waits up to 0.6 s for a quiet frame, so it usually falls between words. A word that is cut or heard twice doesn't matter to the alignment. In the sample run Prisma's own latency was 0.3 s (median), and at most 0.45 s. The English words in the script are sent as `keyterms`.

### Measuring it

When a recording has a `_times.json` file beside it, `follow` checks the marker at the end of each part. From the live run (the seconds are from the start of a part to the first match on its line):

```text
  ok  line 4    1.9 s  comes back, and says दस for पंद्रह
  ok  line 5    1.9 s  reads line 5
  ok  line 5    1.2 s  says she will repeat it, and reads line 5 again
  ok  line 7    2.0 s  skips line 6 and reads line 7
Right line: 10 of 10 parts.
```

For the repeat, 1.2 s is the end of the first reading arriving. The marker reached the start of the line again 4.3 s after she began with "रुकिए, यह फिर से बोलती हूँ".

### The page

The browser sends 16-bit PCM at its own sample rate (usually 48,000), which Prisma accepts. The API key stays in the Python program. The server listens on `127.0.0.1` only and refuses a WebSocket from any other page, so another website can't use your account.

### Commands and options

| Option | Default | Meaning |
|---|---|---|
| `--script` | `script.txt` | The script to read (all commands) |
| `--audio` | `sample_take.wav` | `follow`: the recording to follow. `serve`: what **Play the sample** uses. |
| `--language` | `hi-IN` | The language the speaker reads in |
| `--piece-s` | `1.5` | Get words back at least this often, 0.8 to 5 seconds |
| `--out` | `out` | Folder for `read_through.md` and `follow.json`, which the next run replaces. `make-sample`: the WAV file, `sample_take.wav` by default. |
| `--port` | `8765` | `serve`: the page's port |
| `--browser` / `--no-browser` | `--browser` | `serve`: open the page by itself |
| `--take` | `sample_take.json` | `make-sample`: what the presenter says |
| `--force` | off | `make-sample`: replace the sample that comes with this cookbook |

Defaults are found next to the script, so it runs from any folder.

## Privacy

While it is listening, everything the microphone hears goes to Gnani's Prisma service, asides included. Press **Stop** when you finish. The program doesn't save the sound, but `read_through.md`, `follow.json` and the terminal hold the words that were heard. Tell other people in the room, and delete the `out` folder if someone said something private.

## Common questions

**Does a voice activated teleprompter need special hardware?** No. This one, built on Gnani's Prisma speech-to-text, runs in a web browser and uses the computer's microphone. The mirror button is there if you have a teleprompter glass.

**Does it work without the internet?** No. Prisma, which turns your speech into text, runs on Gnani's servers.

**What happens if I go off script?** The page stays on your line and shows "Not in the script. Waiting here." It moves again when you read words from the script.

**Can it follow Hindi mixed with English?** Yes. The sample script does this, and it matches English words written in either script.

**Do I need to know how to code?** No. You copy the commands in Steps 1 to 5, and write your script in a text file.

## Next steps

Other Gnani cookbooks that build on this one:

- **Live lecture captions**, to show everything a speaker says, when there is no script
- **Reading fluency assessment for schools**, to score how well someone read a passage
- **Shorts and Reels voiceover factory**, for when you would rather have Timbre 3 read the script

> **Last tested:** 30 Dec 2026 with `prisma-v3.0` and `timbre-v3.0`, Python 3.14. The presenter is a Timbre 3 voice, not a real person.

<details>
<summary><strong>Full script</strong> (the whole of follow_voice.py, for reading on the web)</summary>

```python follow_voice.py
"""Voice activated teleprompter: Prisma realtime hears the speaker, and the page moves to the word they have reached.

Read your own script in the browser, with your microphone (opens http://127.0.0.1:8765):
    python3 follow_voice.py serve --script script.txt

Follow a recording in the terminal, as if it were being spoken now:
    python3 follow_voice.py follow --audio sample_take.wav --out out

Make the sample recording again (Timbre 3 plays the presenter):
    python3 follow_voice.py make-sample --out out/sample_take.wav
"""

from __future__ import annotations

import argparse
import asyncio
import difflib
import functools
import io
import json
import os
import random
import re
import time
import unicodedata
import wave
import webbrowser
from array import array
from collections import Counter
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


# ---------------------------------------------------------------------------
# Words: put the script and what Prisma heard into one comparable form
# ---------------------------------------------------------------------------
# The same word can be written two ways: laptop or लैपटॉप, ज़रूर or जरूर, पंद्रह or 15. Each word becomes a
# "sound key" (its consonants, in English letters) and each number becomes digits, on both sides.

CONSONANTS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळऴऱऩ",
                      "k k g g n C C j j n t t d d n t t d d n p f b b m y r l v S S s h l l r n".split()))
LATIN = [("sch", "sk"), ("tch", "C"), ("tion", "Sn"), ("ph", "f"), ("sh", "S"), ("ch", "C"), ("ck", "k"), ("qu", "kv"),
         ("x", "ks"), ("w", "v"), ("z", "j"), ("q", "k")]
UNITS = """शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस
पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चौवालीस
पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ
छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी
छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे""".split()
ENGLISH_UNITS = "zero one two three four five six seven eight nine ten eleven twelve".split()
SCALES = {"सौ": 100, "हज़ार": 1000, "लाख": 100_000, "करोड़": 10_000_000, "hundred": 100, "thousand": 1000, "lakh": 100_000,
          "crore": 10_000_000}
WORD_RE = re.compile(r"\d+(?:st|nd|rd|th)\b|\d[\d,]*(?:\.\d+)?|%|[^\W\d_]+(?:[\u0900-\u0dff\u200c\u200d'’]+[^\W\d_]*)*")


def plain(word: str) -> str:
    """Lower case, with the spelling choices Hindi writers differ on removed: nukta dots, and ँ or ं."""
    word = unicodedata.normalize("NFD", word.lower())
    return "".join("ं" if c == "ँ" else c for c in word if c not in "़\u200c\u200d'’")


NUMBERS = {plain(w): n for n, w in enumerate(UNITS)} | {w: n for n, w in enumerate(ENGLISH_UNITS)}
NUMBERS |= {plain(w): n for w, n in {"पांच": 5, "छः": 6, "छे": 6, "पन्द्रह": 15, "अठ्ठाईस": 28, "नवासी": 89}.items()}
BIG = {plain(w): n for w, n in SCALES.items()}
# Prisma may write चौथी as 4th. पहले is left out, because it usually means "before".
ORDINALS = {plain(stem + end): f"{n}th" for n, stems in enumerate(
    ("पहल", "दूसर", "तीसर", "चौथ", "पाँचव पांचव", "छठ छठव", "सातव", "आठव", "नौव", "दसव"), 1) for stem in stems.split()
    for end in ("ा", "ी", "े", "ाँ", "ीं", "ें") if stem + end != "पहले"}


def spelled(word: str) -> str:
    """One word as the matcher compares it: 1,500 -> 1500, 2nd and दूसरी -> 2th, % -> percent."""
    word = "percent" if word == "%" else plain(word).replace(",", "")
    return ORDINALS.get(word) or re.sub(r"^(\d+)(st|nd|rd)$", r"\1th", word)


@functools.lru_cache(maxsize=None)
def sound_key(word: str) -> str:
    """laptop and लैपटॉप -> lptp. Vowels are left out, because the two scripts disagree on them most."""
    out = ""
    if word.isascii():
        for old, new in LATIN:
            word = word.replace(old, new)
        word = re.sub(r"c(?=[eiy])", "s", word).replace("c", "k")
        word = re.sub(r"g(?=[eiy])", "j", word)
        word = re.sub(r"(?<=[kgtdbjC])h", "", word)
        out = re.sub(r"(?<!^)y|[aeiou]", "", word)
    else:
        for i, char in enumerate(word):
            code = ord(char)
            if 0x0900 <= code < 0x0D80:  # Unicode lays the Indian scripts out alike, so Tamil க lands on क
                char = chr(0x0900 + code % 0x80)
            if char == "ं" and i + 1 < len(word):
                out += "n"
            elif char in CONSONANTS and not (char == "य" and i):
                out += CONSONANTS[char]
    return re.sub(r"(.)\1+", r"\1", out)


class Word:
    """One word, or one number written over several words (दो हज़ार छब्बीस)."""

    def __init__(self, text: str, start: int, end: int):
        self.text, self.start, self.end = text, start, end  # start and end count characters in the line
        self.key = text if text[0].isdigit() else sound_key(text)


def to_words(text: str) -> list[Word]:
    """Split text into words. Numbers become digits, whether they were written as digits or in words."""
    text = re.sub(r"\[[^\]]*\]", lambda note: " " * len(note[0]), text)  # [notes] are not spoken
    text = "".join(" " if c in "।॥" else str(unicodedata.digit(c)) if c.isdigit() else c for c in text)  # १५ -> 15
    found = list(WORD_RE.finditer(text))
    raw = [spelled(m[0]) for m in found]
    out, i = [], 0
    while i < len(raw):
        total, part, j, last = 0, None, i, None  # last: what kind of number word came before
        while j < len(raw):
            if raw[j] in NUMBERS and last in (None, "big"):
                part, last = NUMBERS[raw[j]], "unit"
            elif raw[j] in BIG and (last or raw[j] == plain("सौ")):  # सौ alone is 100, but a loose हज़ार is only a word
                scale = BIG[raw[j]]
                if scale == 100:
                    part = (part or 1) * 100
                else:
                    total, part = total + (part or 1) * scale, 0
                last = "big"
            else:
                break
            # "एक सौ पचास": the 50 is added to the 100, not put in its place
            if last == "unit" and j > i and BIG.get(raw[j - 1]) == 100:
                part += hundreds
            hundreds = part if last == "big" else 0
            j += 1
        if j > i:
            out.append(Word(str(total + (part or 0)), found[i].start(), found[j - 1].end()))
            i = j
        else:
            out.append(Word(raw[i], found[i].start(), found[i].end()))
            i += 1
    return out


@functools.lru_cache(maxsize=200_000)
def same(a: str, a_key: str, b: str, b_key: str) -> float:
    """How alike two words are: 1 for the same word, 0 for different ones."""
    if a == b:
        return 1.0
    if a[0].isdigit() or b[0].isdigit():
        return 0.0  # 10 is not 15, however close they look
    if a_key == b_key and len(a_key) >= 2:
        return 1.0 if a.isascii() != b.isascii() else 0.8
    spelling = difflib.SequenceMatcher(None, a, b).ratio()
    if min(len(a), len(b)) >= 4 and spelling >= 0.75:
        return spelling
    if min(len(a_key), len(b_key)) >= 4 and difflib.SequenceMatcher(None, a_key, b_key).ratio() >= 0.75:
        return 0.7
    return 0.0


# ---------------------------------------------------------------------------
# The script: spoken lines, and [notes] that are shown but never waited for
# ---------------------------------------------------------------------------

class Script:
    def __init__(self, text: str, name: str = "the script"):
        self.rows: list[dict] = []    # what the page shows, notes included
        self.words: list[Word] = []   # every spoken word, in order
        self.line_of: list[int] = []  # the spoken line (from 0) of each word
        self.starts: list[int] = []   # the first word of each spoken line
        self.lines: list[str] = []
        for row in (r.strip() for r in text.replace("\ufeff", "").splitlines()):
            words = to_words(row)
            if words:
                self.rows.append({"text": row, "line": len(self.lines), "words": [[w.start, w.end] for w in words]})
                self.starts.append(len(self.words))
                self.line_of += [len(self.lines)] * len(words)
                self.words += words
                self.lines.append(row)
            elif row:
                self.rows.append({"text": row.strip("[]").strip(), "line": None})
        if not self.words:
            raise ValueError(f"{name} has no words to speak. Write one sentence or two on each line.")
        if len(self.words) > MAX_WORDS:
            raise ValueError(f"{name} has {len(self.words)} words, and the limit is {MAX_WORDS}. Split it into parts.")
        # A word that comes up once in the script says exactly where the speaker is. है or a repeated word says little.
        seen = Counter(w.key for w in self.words)
        self.weight = [{1: 1.0, 2: 0.7}.get(seen[w.key], 0.4) * (0.5 if len(w.key) < 2 and not w.key.isdigit() else 1)
                       for w in self.words]

    def english_words(self) -> list[str]:
        """The English words in the script. Prisma is told to expect them, because they are the hardest to hear."""
        spoken = re.sub(r"\[[^\]]*\]", " ", " ".join(self.lines))
        found = {w.lower(): w for w in re.findall(r"[A-Za-z][A-Za-z'-]{2,}", spoken)}
        return list(found.values())[:200]


# ---------------------------------------------------------------------------
# The matcher: where in the script is the speaker now?
# ---------------------------------------------------------------------------

MAX_WORDS = 5000   # about 35 minutes of speech
RECENT = 14        # unplaced words that are kept, so two short pieces can be placed together
MISS = 0.3         # what one extra, missing or different word costs
NEAR = 3           # up to this many script words missed still counts as reading on
SOON = 15          # a jump of this size is a skipped phrase or a restarted sentence
CLOSE_JUMP, FAR_JUMP = 1.6, 2.4  # the score a jump needs; one matching rare word scores 1
MARGIN = 0.5       # a far jump must beat every other place by this much, or the marker waits for more words


class Matcher:
    """Follows one speaker. Give heard() each piece of text; it moves `position`, or leaves it where it is."""

    def __init__(self, script: Script, position: int = 0):
        self.script = script
        self.go_to(position)

    def go_to(self, position: int) -> None:
        """Put the marker on a word by hand. position counts words from 0; the script's length means finished."""
        self.position = max(0, min(position, len(self.script.words)))
        self.recent: list[Word] = []  # heard, but not placed in the script yet

    @property
    def line(self) -> int:
        return self.script.line_of[min(self.position, len(self.script.words) - 1)]

    def heard(self, text: str) -> dict:
        new = to_words(text)
        before = self.position
        place = self.find(new) if new else None
        if place is None:
            self.recent = (self.recent + new)[-RECENT:]
            return {"kind": "off" if new else "nothing", "from": before, "to": before, "score": 0.0, "earlier": 0}
        self.position = place["to"]
        self.recent = (self.recent + new)[place["used"]:][-RECENT:]
        kind = "back" if self.position < before else "skip" if place["start"] - before > NEAR else "read"
        return {"kind": kind, "from": before, "to": self.position, "score": round(place["score"], 2),
                "earlier": place["earlier"]}  # how many words that had seemed off script belong to this move

    def find(self, new: list[Word]) -> dict | None:
        """The best place for the recent words, or None when nothing fits well enough."""
        heard = self.recent + new
        places = self.places(heard, len(self.recent))
        for place in places:
            jump = place["start"] - self.position
            if -NEAR <= jump <= NEAR and place["to"] > self.position:
                # Reading on needs little proof, but half of what was just said has to be in the script.
                enough = place["matched"] >= len(new) / 2
                need, handicap = 1.2 if not enough else 0.15 if jump == 0 else 0.7, 0.0
            elif -SOON <= jump <= SOON:
                need, handicap = CLOSE_JUMP, 0.3
            else:
                need, handicap = FAR_JUMP, 0.6
            place["fits"], place["rank"] = place["score"] >= need, place["score"] - handicap
        best = max((p for p in places if p["fits"]), key=lambda p: (p["rank"], -abs(p["start"] - self.position)), default=None)
        if best is None:
            return None
        # "चीज़ है" fits several lines. If another place fits clearly better, or a jump has a close rival, wait for more.
        rival = max((p["rank"] for p in places if abs(p["to"] - best["to"]) > NEAR), default=0.0)
        moved = not -SOON <= best["start"] - self.position <= SOON
        return None if rival > best["rank"] - (MARGIN if moved else -MARGIN) else best

    def places(self, heard: list[Word], old: int) -> list[dict]:
        """Local alignment (Smith-Waterman) of the heard words with the whole script.

        Each result ends on a matching word, and that word must be one that was just heard. The best
        result for each end point is kept."""
        words, weight = self.script.words, self.script.weight
        blank = (0.0, -1, 0, 0)  # score, first matching script word, words matched, first matching heard word
        above, found = [blank] * (len(words) + 1), {}
        for h, spoken in enumerate(heard):
            row = [blank]
            for s, written in enumerate(words):
                alike = same(spoken.text, spoken.key, written.text, written.key)
                score, start, matched, begin = above[s]
                if alike:
                    cell = (score + alike * weight[s], start if start >= 0 else s, matched + 1, begin if start >= 0 else h)
                    if h >= old and (s not in found or cell[0] > found[s]["score"]):
                        found[s] = {"score": cell[0], "start": cell[1], "matched": cell[2], "to": s + 1, "used": h + 1,
                                    "earlier": max(0, old - cell[3])}
                else:
                    cell = (score - MISS, start, matched, begin)
                for other in (above[s + 1], row[s]):  # a word that is not in the script, or one that was left out
                    if other[0] - MISS > cell[0]:
                        cell = (other[0] - MISS, *other[1:])
                row.append(cell if cell[0] > 0 else blank)
            above = row
        return list(found.values())


# ---------------------------------------------------------------------------
# Prisma realtime: short pieces, so the page never falls far behind
# ---------------------------------------------------------------------------

STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_SAMPLES = 512  # Prisma wants 1,024-byte frames: 512 samples of 16-bit mono PCM
FRAME_BYTES = 2 * FRAME_SAMPLES
STREAM_RATES = (8000, 16000, 44100, 48000)
SESSION_S = 14 * 60  # Prisma ends a connection at 15 minutes
GRACE_S = 0.6        # how long a cut waits for a gap between words
TAIL_S = 2.5         # after the last sound, how long to wait for the last words
PAUSED_S = 1.5       # quiet for this long means the speaker has paused


def gnani_key() -> str:
    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    return key


def loudness(frame: bytes) -> float:
    samples = array("h", frame)
    return (sum(s * s for s in samples) / max(1, len(samples))) ** 0.5


class Listener:
    """Streams sound to Prisma, moves the matcher with what comes back, and reports every change through emit()."""

    def __init__(self, script: Script, language: str, piece_s: float, emit, position: int = 0):
        self.script, self.language, self.piece_s, self.emit = script, language, piece_s, emit
        self.matcher = Matcher(script, position)
        self.log: list[dict] = []
        self.sent_s = 0.0

    def headers(self, rate: int) -> dict:
        headers = {
            "x-api-key-id": gnani_key(),
            "model": STT_MODEL,
            "language_code": self.language,
            "format": "transcribe",
            "x-sample-rate": str(rate),
            "x-min-silence-ms": "300",     # a breath between phrases closes a piece on its own
            "x-min-segment-ms": "250",     # a mouse click is not a word
            "x-idle-timeout-sec": "900",   # a presenter may stop for minutes to fix the lights
        }
        if english := self.script.english_words():
            headers["keyterms"] = json.dumps(english)
        return headers

    async def run(self, frames, rate: int) -> None:
        """frames yields 1,024-byte pieces of sound at the speed they are spoken."""
        import websockets
        import websockets.exceptions

        try:
            ws = await websockets.connect(STT_STREAM_URL, additional_headers=self.headers(rate), open_timeout=15)
        except websockets.exceptions.InvalidStatus as err:
            code = err.response.status_code
            hint = " Check GNANI_API_KEY." if code in (401, 403) else ""
            raise ValueError(f"Prisma refused the connection with HTTP {code}.{hint}") from None
        except (websockets.exceptions.WebSocketException, TimeoutError, OSError) as err:
            raise ValueError(f"Could not open the Prisma connection: {err}") from None
        receiver = None
        try:
            hello = json.loads(await ws.recv())
            if hello.get("type") != "connected":
                raise ValueError(f"Prisma did not accept the settings: {hello.get('message', hello)}")
            receiver = asyncio.create_task(self.receive(ws))
            self.emit("state", {"state": "listening"})
            await self.send(ws, frames, rate)
            await asyncio.sleep(TAIL_S)
            await ws.close()
            await receiver
        except websockets.exceptions.ConnectionClosed as err:
            raise ValueError(f"The Prisma connection closed early: {err}") from None
        finally:
            if receiver:
                receiver.cancel()
            await ws.close()

    async def send(self, ws, frames, rate: int) -> None:
        """Send the sound. While someone is speaking, close the open piece about every piece_s seconds.

        Prisma sends text only when a piece closes, and a presenter can talk for 10 seconds without a pause.
        A cut waits up to GRACE_S for a quiet frame, so it usually falls between two words."""
        frame_s = FRAME_SAMPLES / rate
        floor, open_s, quiet_s, paused = 200.0, 0.0, 0.0, False
        async for frame in frames:
            await ws.send(frame)
            self.sent_s += frame_s
            level = loudness(frame)
            floor = min(max(level, 20.0), floor * 1.002)  # follows the room: down at once, up slowly
            if level > max(4 * floor, 250):
                quiet_s, open_s = 0.0, open_s + frame_s
                if paused:
                    paused = False
                    self.emit("state", {"state": "listening"})
            else:
                quiet_s += frame_s
                open_s += frame_s if open_s else 0.0
                if quiet_s >= 0.35:  # just over x-min-silence-ms in headers(). Change the two together
                    open_s = 0.0  # Prisma has closed this piece by itself
                if quiet_s >= PAUSED_S and not paused:
                    paused = True
                    self.emit("state", {"state": "paused"})
            if open_s >= self.piece_s and (quiet_s > 0 or open_s >= self.piece_s + GRACE_S):
                await ws.send(json.dumps({"type": "commit"}))
                open_s = 0.0
        await ws.send(json.dumps({"type": "commit"}))

    async def receive(self, ws) -> None:
        async for raw in ws:
            message = json.loads(raw)
            if message.get("type") == "error":
                raise ValueError(f"Prisma said: {message.get('message')}")
            text = message.get("text", "").strip() if message.get("type") == "transcript" else ""
            if text:
                self.place(text, message.get("latency"))

    def place(self, text: str, latency=None) -> None:
        move = self.matcher.heard(text)
        if move["kind"] == "nothing":
            return
        item = {"at_s": round(self.sent_s, 2), "heard": text, **move, "line": self.matcher.line + 1,
                "prisma_ms": latency}
        self.log.append(item)
        self.emit("move", item)


def read_mono(path: Path) -> tuple[int, bytes]:
    """A recording as one mono PCM stream (stereo is mixed down)."""
    try:
        with wave.open(str(path)) as w:
            rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
            data = w.readframes(w.getnframes())
    except EOFError:
        raise ValueError(f"{path.name} is empty or cut off. Save it again as a 16-bit WAV.") from None
    if width != 2 or rate not in STREAM_RATES:
        raise ValueError(f"{path.name} must be a 16-bit WAV at one of {STREAM_RATES} Hz (it is {8 * width}-bit, {rate} Hz).")
    samples = array("h", data)
    if channels > 1:
        samples = array("h", (sum(samples[i:i + channels]) // channels for i in range(0, len(samples), channels)))
    if len(samples) / rate > SESSION_S:
        raise ValueError(f"{path.name} is longer than 14 minutes. Split it into parts.")
    return rate, samples.tobytes()


async def play_at_real_speed(pcm: bytes, rate: int, fast: bool = False):
    """A recording, frame by frame, at the speed it was spoken. One second of quiet follows it."""
    pcm += bytes(2 * rate)
    pcm += bytes(-len(pcm) % FRAME_BYTES)
    start = time.monotonic()
    for i in range(0, len(pcm), FRAME_BYTES):
        wait = start + i / 2 / rate - time.monotonic()  # scheduled from the start, so it never drifts
        await asyncio.sleep(0 if fast else max(0, wait))
        yield pcm[i:i + FRAME_BYTES]


# ---------------------------------------------------------------------------
# What gets printed and saved
# ---------------------------------------------------------------------------

KINDS = {"read": "reading", "skip": "jumped ahead", "back": "went back", "off": "not in script, waiting"}


def clock(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{seconds % 60:04.1f}"


def print_event(kind: str, data: dict) -> None:
    if kind == "move":
        print(f"  {clock(data['at_s'])}  line {data['line']:<3} {KINDS[data['kind']]:<23} {data['heard']}", flush=True)
    elif data["state"] == "paused":
        print("           (quiet, waiting)", flush=True)


def write_report(script: Script, log: list[dict], out: Path, first: int = 0) -> tuple[Path, Path]:
    """follow.json (every piece Prisma heard) and read_through.md (what was skipped, repeated or added)."""
    out.mkdir(parents=True, exist_ok=True)
    read, back, added = set(), [], []
    for item in log:
        if item["kind"] == "off":
            added.append((clock(item["at_s"]), item["heard"]))
            continue
        while item["earlier"] > 0 and added:  # those words were the start of a jump, not an aside
            words = len(to_words(added[-1][1]))
            if words > item["earlier"]:
                break
            item = {**item, "earlier": item["earlier"] - words}
            added.pop()
        # Words passed over in a jump were not read, so count only the words that were matched up to.
        start = item["from"] if item["kind"] == "read" else script.starts[script.line_of[item["to"] - 1]]
        read |= {script.line_of[w] for w in range(start, item["to"])}
        if item["kind"] == "back":
            back.append(f"- {clock(item['at_s'])} line {script.line_of[item['to'] - 1] + 1}")
    last = max((script.line_of[i["to"] - 1] for i in log if i["to"]), default=-1)
    skipped = [f"- line {n + 1}: {script.lines[n]}" for n in range(script.line_of[min(first, len(script.words) - 1)], last)
               if n not in read]
    parts = ["# Read-through", ""]
    for title, rows in (("Lines skipped", skipped), ("Went back", back), ("Said, but not in the script", [f"- {at} {text}" for at, text in added])):
        parts += [f"## {title}", "", *(rows or ["- none"]), ""]
    report, raw = out / "read_through.md", out / "follow.json"
    report.write_text("\n".join(parts), encoding="utf-8")
    raw.write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report, raw


def check_against(times: list[dict], script: Script, log: list[dict]) -> tuple[int, list[str]]:
    """Compare a run with the known sample: was the marker on the right line at the end of each part?"""
    right, rows = 0, []
    for i, part in enumerate(times):
        until = times[i + 1]["start_s"] + 0.8 if i + 1 < len(times) else float("inf")  # the last words need a moment
        line = arrived = None
        for item in log:
            if item["at_s"] < until and item["to"]:
                line = script.line_of[item["to"] - 1] + 1  # the line of the last word that was matched
                if item["at_s"] >= part["start_s"] and line == part["line"] and arrived is None:
                    arrived = item["at_s"] - part["start_s"]
        right += line == part["line"]
        where = f"line {line}" if line else "not started"
        rows.append(f"  {'ok ' if line == part['line'] else 'NO '} {where:<8} "
                    + (f"{arrived:4.1f} s  " if arrived is not None else "        ") + part["what"])
    return right, rows


def load_script(path: Path) -> Script:
    return Script(path.read_text(encoding="utf-8"), path.name)


def follow(args) -> None:
    script = load_script(args.script)
    rate, pcm = read_mono(args.audio)
    times_file = args.audio.with_name(args.audio.stem + "_times.json")
    print(f"Script: {len(script.lines)} lines, {len(script.words)} words. Playing {args.audio.name} "
          f"({len(pcm) / 2 / rate:.1f} s) to {STT_MODEL} at the speed it was spoken:")
    listener = Listener(script, args.language, args.piece_s, print_event)
    asyncio.run(listener.run(play_at_real_speed(pcm, rate, fast=bool(os.getenv("TIMBRE_DRY_RUN"))), rate))
    if not listener.log:
        raise ValueError(f"Prisma heard no speech in {args.audio.name}. Play the file to check it, and check --language.")
    report, raw = write_report(script, listener.log, args.out)
    if times_file.exists():
        times = json.loads(times_file.read_text(encoding="utf-8"))
        right, rows = check_against(times, script, listener.log)
        print("Where the marker was after each part of the recording, and how soon that line was matched:")
        print("\n".join(rows))
        print(f"Right line: {right} of {len(times)} parts.")
    print(f"Saved {report} and {raw}. Prisma audio: {listener.sent_s:.1f} s.")


# ---------------------------------------------------------------------------
# make-sample: Timbre 3 plays the presenter, so no real person's voice is needed
# ---------------------------------------------------------------------------

STUDIO = AudioConfig(sample_rate=16000)  # what a microphone recording is sent to Prisma at


def make_sample(take_path: Path, script_path: Path, out: Path) -> None:
    take, script = json.loads(take_path.read_text(encoding="utf-8")), load_script(script_path)
    parts, voice, language, rate = take["parts"], take["voice"], take["language"], STUDIO["sample_rate"]
    if voice not in VOICES:
        raise ValueError(f"'{voice}' in {take_path.name} is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    for part in parts:
        check_tags(part["text"])
        part["what"]  # a missing field stops the program here, before anything is sent
        if not 1 <= part["line"] <= len(script.lines):
            raise ValueError(f"Line {part['line']} in {take_path.name} is not in {script_path.name}, "
                             f"which has {len(script.lines)} spoken lines.")
    client, track, times, characters = TimbreClient(), array("h", bytes(2 * rate)), [], 0
    for part in parts:
        audio = client.synthesize(part["text"], voice=voice, language=language, audio_config=STUDIO)
        characters += len(part["text"])
        with wave.open(io.BytesIO(audio)) as w:
            clip = array("h", w.readframes(w.getnframes()))
        start = len(track) / rate
        track.extend(clip)
        times.append({"start_s": round(start, 2), "end_s": round(len(track) / rate, 2), "line": part["line"],
                      "what": part["what"]})
        track.extend(array("h", bytes(2 * int(part.get("gap_s", take.get("gap_s", 0.6)) * rate))))
        print(f"  {clock(start)}  {len(clip) / rate:4.1f}s  {part['what']}")
    rng = random.Random(87)  # a little room noise, because a real room is never perfectly silent
    track = array("h", (max(-32768, min(32767, s + int(rng.gauss(0, 50)))) for s in track))
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(track.tobytes())
    out.with_name(out.stem + "_times.json").write_text(json.dumps(times, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {out} ({len(track) / rate:.1f} s, voice {voice}). Characters: {characters}")


# ---------------------------------------------------------------------------
# serve: the teleprompter page, with your microphone or the sample
# ---------------------------------------------------------------------------

async def microphone(chunks: asyncio.Queue):
    """Frames of exactly 1,024 bytes from whatever sizes the browser sends, until it stops or 14 minutes pass."""
    buffer, start = b"", time.monotonic()
    while time.monotonic() - start < SESSION_S and (chunk := await chunks.get()) is not None:
        buffer += chunk
        while len(buffer) >= FRAME_BYTES:
            yield buffer[:FRAME_BYTES]
            buffer = buffer[FRAME_BYTES:]


async def run_session(socket, args, start: dict) -> None:
    """One press of Start: the page's sound goes in, and the marker's moves go back to the page."""
    from aiohttp import WSMsgType

    script, events, chunks = load_script(args.script), asyncio.Queue(), asyncio.Queue()
    first = int(start.get("position", 0))

    def emit(kind: str, data: dict) -> None:
        print_event(kind, data)
        events.put_nowait({"event": kind, **data})

    listener = Listener(script, args.language, args.piece_s, emit, first)

    async def from_page() -> None:  # sound, a click on a line, or Stop
        async for message in socket:
            if message.type == WSMsgType.BINARY:
                chunks.put_nowait(message.data)
            elif message.type == WSMsgType.TEXT:
                command = json.loads(message.data)
                if "go_to" not in command:
                    break
                listener.matcher.go_to(int(command["go_to"]))
        chunks.put_nowait(None)

    async def to_page() -> None:
        while (event := await events.get()) is not None:
            try:
                await socket.send_json(event)
            except ConnectionError:
                return  # the tab was closed

    if start["source"] == "mic":
        rate, frames = start["rate"], microphone(chunks)
    else:
        rate, pcm = read_mono(args.audio)
        frames = play_at_real_speed(pcm, rate)
    print(f"Started: {'microphone' if start['source'] == 'mic' else args.audio.name}.", flush=True)
    reader, writer = asyncio.create_task(from_page()), asyncio.create_task(to_page())
    job = asyncio.create_task(listener.run(frames, rate))
    if start["source"] != "mic":
        reader.add_done_callback(lambda _: job.cancel())  # Stop ends the sample at once
    try:
        await job
        events.put_nowait({"event": "done", "message": "Stopped. Press Start to go on from the marked line."})
    except asyncio.CancelledError:
        events.put_nowait({"event": "done", "message": "Stopped. Press Start to go on from the marked line."})
    except (ValueError, OSError) as err:
        print(f"  Error: {err}", flush=True)
        events.put_nowait({"event": "error", "message": str(err)})
    events.put_nowait(None)
    await writer
    reader.cancel()
    if listener.log:
        report, _ = write_report(script, listener.log, args.out, first)
        print(f"Saved {report}. Prisma audio: {listener.sent_s:.1f} s.", flush=True)


def serve(args) -> None:
    from aiohttp import WSMsgType, web

    script = load_script(args.script)  # find mistakes in the files now, not when someone presses Start
    if args.audio.exists():
        read_mono(args.audio)
    busy = asyncio.Lock()

    async def page(_request):
        return web.FileResponse(HERE / "teleprompter.html")

    async def sample(_request):
        return web.FileResponse(args.audio) if args.audio.exists() else web.HTTPNotFound()

    async def websocket(request):
        # Any web page can try to open a connection to this computer. Only our own page may use your account.
        if request.headers.get("Origin") not in (f"http://127.0.0.1:{args.port}", f"http://localhost:{args.port}"):
            raise web.HTTPForbidden(text="Open the page from this program.")
        socket = web.WebSocketResponse(max_msg_size=2**20)
        await socket.prepare(request)
        now = load_script(args.script)  # read again, so an edited script needs only a page refresh
        await socket.send_json({"event": "script", "name": args.script.name, "rows": now.rows, "sample": args.audio.exists()})
        first = await socket.receive()  # {"source": "sample"} or {"source": "mic", "rate": 48000}
        if first.type != WSMsgType.TEXT:
            return socket
        start = json.loads(first.data)
        if busy.locked():
            await socket.send_json({"event": "error", "message": "The teleprompter is already running in another tab."})
        elif start.get("source") == "mic" and start.get("rate") not in STREAM_RATES:
            await socket.send_json({"event": "error", "message": f"This microphone runs at {start.get('rate')} Hz, which "
                                    "Prisma can't take. Set it to 48000 Hz in your computer's sound settings."})
        else:
            async with busy:
                await run_session(socket, args, start)
        await socket.close()
        return socket

    app = web.Application()
    app.add_routes([web.get("/", page), web.get("/sample.wav", sample), web.get("/ws", websocket)])
    url = f"http://127.0.0.1:{args.port}"
    print(f"Script: {len(script.lines)} lines, {len(script.words)} words. Open {url} in your browser. "
          "Press Ctrl+C here to stop.", flush=True)
    if args.browser:
        webbrowser.open(url)
    web.run_app(app, host="127.0.0.1", port=args.port, access_log=None, print=None)
    print("Stopped.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("serve", help="open the teleprompter page")
    f = sub.add_parser("follow", help="follow a recording in the terminal")
    for p in (s, f):
        p.add_argument("--audio", type=Path, default=HERE / "sample_take.wav", help="16-bit WAV of someone reading the script")
        p.add_argument("--language", default="hi-IN", help="the language the speaker reads in")
        p.add_argument("--piece-s", type=float, default=1.5, help="send words back at least this often, in seconds")
        p.add_argument("--out", type=Path, default=HERE / "out")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--browser", action=argparse.BooleanOptionalAction, default=True)
    m = sub.add_parser("make-sample", help="voice the sample presenter with Timbre 3")
    m.add_argument("--take", type=Path, default=HERE / "sample_take.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_take.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    for p in (s, f, m):
        p.add_argument("--script", type=Path, default=HERE / "script.txt", help="your script, one or two sentences a line")
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_take.wav", args.force)
        make_sample(args.take, args.script, args.out)
        return
    if not 0.8 <= args.piece_s <= 5:
        raise ValueError("--piece-s must be between 0.8 and 5.")
    gnani_key()
    follow(args) if args.command == "follow" else serve(args)


if __name__ == "__main__":
    run(main)
```

</details>
