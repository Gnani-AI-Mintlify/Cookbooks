# Low-latency narration server

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Start reading text aloud while it is still arriving, so a listener hears the first sentence in about a second instead of waiting for the whole paragraph.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the sample text from [passage_hi.txt](passage_hi.txt), read sentence by sentence as it arrived (24 seconds).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹2.02 for the comparison test (1,121 characters), and about ₹0.50 each time you press Play in the browser (279 characters) |
| **Difficulty** | Intermediate. You run a small server and open it in a web browser. No coding needed. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | A web browser. It was tested in Chrome and Edge. |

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
11. [Use it in your app](#use-it-in-your-app)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

"Read aloud" buttons feel slow when listeners wait for a whole paragraph to be ready. This cookbook shows a faster way.

The program pretends the text is arriving a few words at a time, the way an AI chatbot's answer appears word by word. **As soon as one sentence is complete**, it sends that sentence to Gnani's text-to-speech service (called **Timbre 3**), which turns written text into speech. It doesn't wait for the rest. The audio plays while the next sentence is still arriving.

In the real test, listeners heard the first sentence about **1.2 seconds** after the first word arrived, instead of **9.5 seconds**.

**You give it one small text file:**

| File | What's in it | Example |
|---|---|---|
| **The text to read** ([passage_hi.txt](passage_hi.txt)) | A few normal sentences. The sample is a short Hindi answer about what to do if a UPI payment goes to the wrong account. | `UPI से पैसे गलत खाते में चले गए? घबराइए मत।` |

**There are two ways to use it:**

| Command | What it does | What you get |
|---|---|---|
| **`bench`** (a comparison test) | Reads the same text four different ways and measures how quickly each one started talking. | One audio file per way, and a small table of the timings (`latency.md`). |
| **`serve`** (the browser player) | Starts a small **server** on your computer. A server is a program that waits for requests and answers them. You open its address in your web browser and press Play. | The text read aloud in your browser while the words appear on screen, plus timing boxes on the page. |

**The four ways** differ in how the program talks to Timbre 3:

| Way | What it means |
|---|---|
| **REST, whole paragraph** | Wait for all the text, then ask for all the audio in one go. This is the slow way, for comparison. |
| **REST, per sentence** | One ordinary web request per sentence. Each answer comes back as one complete clip. |
| **SSE, per sentence** | SSE (Server-Sent Events) is a web connection where the answer arrives in small pieces, one after another, so audio can start playing before the clip is finished. |
| **WebSocket, per sentence** | A WebSocket is a connection that stays open both ways. The program opens it once and sends every sentence over it, so it doesn't have to reconnect each time. |

## Why is the sample in Hindi?

**Why Hindi?** A read-aloud button is most useful for people who prefer listening to reading, and Timbre 3 is built for Indian languages. So the sample is the kind of short Hindi answer a banking or payments chatbot might give.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("ghabraiye mat") can be read in more than one way, so the voice may guess wrong.

**What you can write, and what to expect:**

| What you write | Example | Add `--language` | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `घबराइए मत।` | Nothing (Hindi, `hi-IN`, is the default) | **Recommended.** This is what the sample uses and what was tested. |
| **Hindi with short English abbreviations** | `UPI से पैसे गलत खाते में चले गए?` | Nothing | Works. The sample leaves `UPI` and `NPCI` in English letters, and this was tested. |
| **English** | `Don't panic. Call your bank first.` | `--language en-IN` (Indian English) | Should work, but **not tested** with this cookbook. Try it with the free test first, then one short real reading. |
| **Hindi, typed in English letters** ("Hinglish" typing) | `Ghabraiye mat.` | Nothing | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the text in Hindi script instead (tip below). |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `ghabraiye` in English letters and it turns into `घबराइए` as you go. Paste the result into your text file.

Other Indian languages, such as Tamil (`--language ta-IN`), are written the same way: in that language's own script, with the matching code. These have **not been tested** with this cookbook either.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [narration_server.py](narration_server.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [passage_hi.txt](passage_hi.txt) | **The text it reads aloud.** A short Hindi answer about a UPI payment sent to the wrong account. | Only to read your own text ([how](#use-your-own-text)) |
| [player.html](player.html) | **The player page** the server shows in your browser. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the finished narration sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The comparison test saves its audio and timing table here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons), your API key and a web browser.

## Before you start (one time only)

You need four things. If you have already done the first three for another cookbook, skip to [4. A web browser](#4-a-web-browser).

### 1. Python 3.11 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`14-narration-server`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. A web browser

You need one for the player page in [Step 6](#step-6-start-the-browser-player). It was tested in Chrome and Edge. Other browsers have not been tested.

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

This reads [requirements.txt](requirements.txt) and downloads what's listed, including the small web server and the WebSocket add-on. It takes under a minute.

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

No quotes and no spaces. **Save the file and close the editor.** The key stays on your computer: the browser page never sees it.

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the comparison test against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill. `--words-per-sec 200` makes the pretend text arrive very fast, so the test takes a second instead of half a minute.

**Windows:**

```powershell
python dry_run.py narration_server.py bench --words-per-sec 200 --out out/test_bench
```

**Mac:**

```bash
python3 dry_run.py narration_server.py bench --words-per-sec 200 --out out/test_bench
```

**You should see** one row for each of the four ways, then a summary:

```text
Text arrives at 200 words a second (58 words). Voice Kalpana, hi-IN.
  REST, whole paragraph    first audio  0.75 s   all audio in  0.75 s   stalls 0 (0.00 s)   22.7 s of speech
  REST, per sentence       first audio  0.10 s   all audio in  0.64 s   stalls 0 (0.00 s)   22.3 s of speech
  SSE, per sentence        first audio  0.09 s   all audio in  0.52 s   stalls 0 (0.00 s)   22.3 s of speech
  WebSocket, per sentence  first audio  0.12 s   all audio in  0.73 s   stalls 0 (0.00 s)   22.3 s of speech
Saved latency.md, latency.json and 4 narration WAVs to out\test_bench. Billable characters: 1121
[dry run] 19 request(s), 1121 billable characters
```

Your times will be a little different each run, and they are not real, because nothing was really sent. The audio files in `out/test_bench` are just beeps. That's expected. The character count (1121) is exact.

### Step 5: Run the comparison test for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python narration_server.py bench
```

**Mac:**

```bash
python3 narration_server.py bench
```

This takes about a minute and costs about ₹2, because the text arrives at a natural 8 words a second and is read four times. **You should see** something like this real output from 23 Nov 2026:

```text
  Retrying (1 of 3): the API returned 429. Sending the same request again in 2s, so this line takes a little longer.
  ...
Text arrives at 8 words a second (58 words). Voice Kalpana, hi-IN.
  REST, whole paragraph    first audio  9.48 s   all audio in  9.48 s   stalls 0 (0.00 s)   23.1 s of speech
  REST, per sentence       first audio  1.72 s   all audio in  8.61 s   stalls 0 (0.00 s)   21.7 s of speech
  SSE, per sentence        first audio  1.22 s   all audio in 19.70 s   stalls 3 (6.91 s)   22.5 s of speech
  WebSocket, per sentence  first audio  1.17 s   all audio in  9.73 s   stalls 1 (0.23 s)   24.0 s of speech
Saved latency.md, latency.json and 4 narration WAVs to C:\...\14-narration-server\out\bench. Billable characters: 1121
```

**How to read it:**

| Column | What it means |
|---|---|
| **first audio** | How long after the first word the listener would hear something. **Smaller is better.** |
| **all audio in** | When the last piece of audio arrived. |
| **stalls** | How many times the player would have run out of audio and gone silent, and for how long in total. |
| **s of speech** | How long the finished audio is. |

The `Retrying` lines mean the service asked the program to slow down (`429`). Timbre allows **one active request per API key**, and another program was using the same key at that moment. The program waits and tries again by itself. That is also why the SSE row shows 6.9 s of stalls: that time was spent waiting to retry, not SSE itself. You may not see any `Retrying` lines at all.

**To re-run just one way,** add `--modes` (this one costs about ₹0.50):

**Windows:**

```powershell
python narration_server.py bench --modes sse --out out/bench_sse
```

**Mac:**

```bash
python3 narration_server.py bench --modes sse --out out/bench_sse
```

**You should see** something like:

```text
Text arrives at 8 words a second (58 words). Voice Kalpana, hi-IN.
  SSE, per sentence        first audio  1.29 s   all audio in  8.40 s   stalls 1 (0.24 s)   23.1 s of speech
Saved latency.md, latency.json and 1 narration WAVs to C:\...\14-narration-server\out\bench_sse. Billable characters: 279
```

**Your results** are in the `out` folder inside this folder, then the `bench` folder:

| File | What it is | What to do with it |
|---|---|---|
| **narration_paragraph.wav**, **narration_rest.wav**, **narration_sse.wav**, **narration_ws.wav** | The audio from each of the four ways. | Double-click to listen. They should sound like [sample.mp3](sample.mp3). |
| **latency.md** | The timing table. | Open it in any text editor. |
| **latency.json** | The same numbers with more detail, for a program to read. | Nothing, unless you are a developer. |

### Step 6: Start the browser player

**Where to type this:** the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder and run [Step 1b](#step-1-make-a-private-python-space) first.

**Want to try the player for free first?** Use the **6a** commands. You hear beeps instead of a voice, and nothing is charged. When you're happy, stop it ([Step 7](#step-7-stop-the-server)) and use **6b** for the real voice.

**6a. Free test of the player** (optional):

**Windows:**

```powershell
python dry_run.py narration_server.py serve
```

**Mac:**

```bash
python3 dry_run.py narration_server.py serve
```

**6b. The real player:**

**Windows:**

```powershell
python narration_server.py serve
```

**Mac:**

```bash
python3 narration_server.py serve
```

**You should see:**

```text
Open http://127.0.0.1:8014 and press Play. Ctrl+C to stop.
```

The server is now running and waiting. **Leave this window open.**

1. **Open your web browser** and go to [http://127.0.0.1:8014](http://127.0.0.1:8014). (`127.0.0.1` means "this computer". Only your own computer can open it.)
2. You'll see the **Narration player** page. Leave the two drop-down menus as they are, or pick a different way to reach Timbre under **To Timbre**.
3. **Press Play.** The words appear as they "arrive", and the voice starts after the first sentence. Each sentence is highlighted as it is spoken.
4. The boxes below show how soon you heard the first audio, how many stalls there were, and how many characters were billed.
5. **Press Stop** to stop early. The server then stops sending sentences to Timbre, so you don't pay for audio nobody hears.

Each press of Play is one full reading (about 279 characters, about ₹0.50). Each time, the terminal prints one line. **You should see** something like this real one:

```text
  WebSocket to browser WebSocket, per sentence  first audio 1.21 s, 6 request(s), 279 characters
```

On the page, this run showed first audio at 1.33 s: the server's 1.21 s plus a 100 ms head start the player adds. All 22.6 s of speech played.

Only one reading can play at a time. If you press Play in a second tab while one is playing, you'll see `Another narration is playing. Try again when it ends.`

### Step 7: Stop the server

**Click the terminal window and press Ctrl + C** (hold the Ctrl key and press C). This is the same on Windows and Mac. You'll see a line starting `Stopped. Billable characters:` with the total for this session. The player page stops working until you start the server again with [Step 6](#step-6-start-the-browser-player).

## Make it your own

### Use your own text

Open [passage_hi.txt](passage_hi.txt) in any text editor (Notepad, TextEdit, VS Code) and replace the text with your own.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The rules for your text

| Rule | What it means | Example |
|---|---|---|
| **Write normal sentences** | A sentence ends at a word that ends in `।`, `॥`, `?`, `!` or `.`. Each sentence is read as soon as it is complete. | `घबराइए मत।` |
| **Make the first sentence short** | It decides how soon the listener hears anything. The sample starts with an 8-word question, so it is ready after about 1 second. | `UPI से पैसे गलत खाते में चले गए?` |
| **Line breaks don't matter** | All the text is joined into one paragraph first, so you can put it on one line or many. | |
| **Very long sentences are cut at a comma** | Once a sentence passes 160 characters, it is also cut at its next comma, so a run-on sentence doesn't hold back the audio. | |
| **Watch out for dots inside a sentence** | Any word ending in `.` ends a sentence, so `Dr. Rao` is read as two pieces. Write `Doctor Rao` instead. | |
| **Audio tags go where the voice should change** | A tag lasts only until the end of its sentence. [Tags are explained below.](#add-feelings-with-audio-tags) | `<slow> याद रखिए, ...` |

#### Example: how the sample text is split

Here is the whole sample text, cut where the program cuts it. The left side is what's in [passage_hi.txt](passage_hi.txt) (it is one line in the file). The right side (after `->`) is an explanation and is **not** part of the file.

```text
UPI से पैसे गलत खाते में चले गए?                          -> sentence 1: short, so the voice starts fast
घबराइए मत।                                              -> sentence 2
सबसे पहले अपने UPI ऐप में उस लेन-देन की शिकायत दर्ज कीजिए।     -> sentence 3
फिर बैंक के कस्टमर केयर को फ़ोन करके पूरी जानकारी दीजिए।        -> sentence 4
<pauses> तीस दिन में हल न निकले, तो NPCI की वेबसाइट पर ...     -> sentence 5: starts with a short pause
<slow> याद रखिए, कोई भी आपसे पिन या ओटीपी नहीं माँगेगा।         -> sentence 6: read slowly
```

That's 6 sentences, so the per-sentence ways send 6 requests per reading.

#### Run your own text

To keep the sample and use a new file instead, save your text as, say, `my_text.txt` in this folder.

**To test it for free first:**

**Windows:**

```powershell
python dry_run.py narration_server.py bench --text my_text.txt --words-per-sec 200 --out out/test_my_text
```

**Mac:**

```bash
python3 dry_run.py narration_server.py bench --text my_text.txt --words-per-sec 200 --out out/test_my_text
```

**To run the comparison test for real:**

**Windows:**

```powershell
python narration_server.py bench --text my_text.txt --out out/bench_my_text
```

**Mac:**

```bash
python3 narration_server.py bench --text my_text.txt --out out/bench_my_text
```

**To use it in the browser player:**

**Windows:**

```powershell
python narration_server.py serve --text my_text.txt
```

**Mac:**

```bash
python3 narration_server.py serve --text my_text.txt
```

### Change the voice, language or speed

Add these options to the end of a `bench` or `serve` command:

| Option | What it changes | Default | Example |
|---|---|---|---|
| `--voice` | The Timbre 3 voice. Use a name from [the 13 voices](#the-13-voices) below, spelled exactly. | `Kalpana` | `--voice Shivani` |
| `--language` | The language of your text. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) | `hi-IN` (Hindi) | `--language en-IN` |
| `--words-per-sec` | How fast the pretend text arrives. 8 is about the speed of an AI chatbot's reply. | `8` | `--words-per-sec 12` |
| `--modes` | `bench` only: test only some of the four ways (`paragraph`, `rest`, `sse`, `ws`). | all four | `--modes ws sse` |
| `--port` | `serve` only: the address number of the player page. | `8014` | `--port 8015` |

For example, to start the player with the voice Shivani and faster text:

**Windows:**

```powershell
python narration_server.py serve --voice Shivani --words-per-sec 12
```

**Mac:**

```bash
python3 narration_server.py serve --voice Shivani --words-per-sec 12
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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own text before you pick one.

### Add feelings with audio tags

Put a tag in angle brackets where the voice should change: `<slow> याद रखिए, ...`. Here, the effect lasts until the end of that sentence.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Audio tag tips for streamed narration

- **A tag lasts only until the end of its sentence.** Each sentence is its own request, so a `<slow>` at the start of the paragraph no longer slows the rest. Put the tag in the sentence it belongs to. The sample's `<slow>` covers only the last sentence, the safety reminder.
- **Put a tag after the full stop, not before it.** `दीजिए। <pauses> तीस दिन` sends `<pauses>` with the next sentence, where it gives a beat before the new point. Before the `।` it would end the earlier sentence with a pause instead.
- **A sentence that is only a tag is not sent alone.** The splitter waits for spoken words first, because a request with only `<pauses>` would bill characters for silence.
- **Keep tags out of what the reader sees.** The player hides words like `<pauses>`. Do the same if you show captions.

## If something goes wrong

The program checks your text before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `'requests'`, `'websockets'` or `'aiohttp'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401`, `Timbre SSE returned 401` (or `403`) | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): the API returned 429` | Timbre allows one request at a time per key, and another one was running. | Nothing. The program waits and tries again by itself. If it keeps happening, close other programs that use the same key. |
| `Error: Could not open the Timbre WebSocket: ...` | The WebSocket connection was refused: a wrong key, no internet, or a network that blocks it. | Check your key and internet. Add `--modes rest sse` to the `bench` command to skip the WebSocket. |
| `Error: No audio on all 4 tries for: ...` | The service sent back empty audio several times. | Wait a minute and run it again. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in your text is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `'Kalpana ' is not a voice this cookbook uses` | The voice name after `--voice` is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: File not found: my_text.txt` | There is no file with that name in this folder. | Check the spelling, and that the file is saved in this folder (not in Downloads). Windows may have hidden a `.txt` on the end, so `my_text.txt` could really be `my_text.txt.txt`. |
| `Error: my_text.txt has no text to read.` | The text file is empty. | Put some text in it and save. |
| `Error: --words-per-sec must be more than 0.` | The speed is 0 or less. | Use a number above 0, like 8. |
| The voice takes a long time to start | The first sentence is long, or the text has no sentence endings (`।`, `?`, `!`, `.`), so the program waits for more words. | Start with a short sentence and end every sentence with punctuation. See [the rules for your text](#the-rules-for-your-text). |
| `Another narration is playing. Try again when it ends.` (on the player page) | Only one reading can play at a time. | Wait for it to end, or press Stop in the other tab. |
| The page doesn't open, or says it can't connect | The server isn't running. | Check the terminal window is still open and shows `Open http://127.0.0.1:8014`. If not, run [Step 6](#step-6-start-the-browser-player) again. |
| `error while attempting to bind on address ('127.0.0.1', 8014)` | Something else, perhaps an earlier copy of the server, is already using that port. | Close the other terminal, or start on another port: add `--port 8015` to the `serve` command, then open `http://127.0.0.1:8015`. |
| The voice sounds wrong or reads Hindi words like English | The text is Hindi typed in English letters, or `--language` doesn't match the text. | Write Hindi in Hindi script. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
    A[Text arriving<br>word by word] --> B[Sentence splitter]
    B -->|one sentence| C{Timbre 3}
    C -->|REST: whole clip| D[Server]
    C -->|SSE: chunks| D
    C -->|WebSocket: chunks| D
    D -->|SSE or WebSocket| E[Browser player<br>Web Audio]
    D --> F[latency.md<br>narration WAVs]
```

Reading it left to right:

1. **Text arriving word by word.** In the sample, the words of `passage_hi.txt` are released at 8 a second, to stand in for an AI chatbot's reply.
2. **Sentence splitter.** As soon as a sentence ends (`।`, `?`, `!` or `.`), it is passed on, while the next sentence is still arriving.
3. **Timbre 3** turns each sentence into speech. The audio comes back as plain sound data with no file header, so each piece can be played the moment it lands.
4. **REST, SSE, WebSocket** are the three ways of asking Timbre. REST gets the whole clip at once. SSE and WebSocket get it in small pieces.
5. **Server** is this program. It collects the audio as it comes back.
6. **Browser player.** With `serve`, the server passes each piece on to your browser, which plays them one after another without gaps.
7. **latency.md and narration WAVs.** With `bench`, the server saves the audio from each way and a table of how fast each one was.

## For developers: how the code works

Everything is in one file, [narration_server.py](narration_server.py), plus the page [player.html](player.html). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` (REST and SSE) and the WebSocket connection for fakes that return a beep as long as the text, runs `narration_server.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. Works with `bench` and `serve`. |
| `SSE_URL`, `WS_URL`, `AUDIO`, `MODES` | The streaming endpoints, the raw 24 kHz PCM format, and the four modes. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `feed_sentences()` | Releases the text word by word in a thread and queues each finished sentence. |
| `Upstream` | Sends one sentence to Timbre over REST, SSE or WebSocket and yields raw PCM chunks. |
| `narrate()` | Runs one narration, records when audio arrives and counts stalls. |
| `bench()` | Narrates the text once per mode and writes the WAVs, `latency.md` and `latency.json`. |
| `serve()` | The aiohttp server: the player page, `/sse` and `/ws`, one narration at a time. |
| `main()` | Reads the command line, checks the text and voice, then runs `bench` or `serve`. |

### Step 1: Cut the text into sentences as it arrives

The feed runs in its own thread, so text keeps arriving while Timbre is speaking. A sentence is ready when a word ends with sentence punctuation. A very long sentence is also cut at its next comma once it passes 160 characters, so a run-on sentence doesn't hold back the audio.

```python
SENTENCE_END = re.compile(r"[।॥?!.]$")  # a word that ends a sentence
...
if spoken and (SENTENCE_END.search(word) or (len(sentence) >= SOFT_SPLIT_CHARS and word.endswith(","))):
    sentences.put(sentence)
```

The first sentence decides how soon the listener hears anything. The sample starts with a short question (`UPI से पैसे गलत खाते में चले गए?`, 8 words), so it is ready after 1.0 s. If you write the text, or prompt the LLM that writes it, a short first sentence is the cheapest speed-up there is.

### Step 2: Send each sentence to Timbre three ways

Every request names the Timbre 3 model, set once as `MODEL` at the top of the script, and asks for headerless PCM:

```python
AUDIO = AudioConfig(sample_rate=24000, container="raw")
```

- **REST** (`/api/v1/tts/inference`): the shared `TimbreClient`, which returns the whole clip in one response.
- **SSE** (`/api/v1/tts/sse`): a `requests.post(..., stream=True)` that reads `event: chunk` lines and decodes the base64 `audio` field.
- **WebSocket** (`wss://api.vachana.ai/api/v1/tts`): one connection for the whole narration. It opens while the first sentence is still arriving, then every sentence is a JSON message on it.

```python
def _ws_messages(self, text: str):
    self.ws.send(json.dumps(self.body(text)))
    started = False
    while True:
        message = json.loads(self.ws.recv(timeout=60))
        ...
        if kind == "start":
            started = True
        elif not started:
            continue  # a late "Streaming completed" from the sentence before
```

Two things we saw on the live API that the docs don't spell out:

- The WebSocket sends **two** `complete` messages per request: one with `data.is_final`, then a `Streaming completed` message. The script waits for the next `start` before it reads audio, so the late one is never mistaken for the end of the next sentence.
- Streamed chunks can have an **odd number of bytes**, which splits a 16-bit sample in half. The script holds back the odd byte and adds it to the next chunk. Without this the audio turns into loud noise from that point on.

### Step 3: Measure what the listener would hear

`narrate()` records when each piece of audio arrives, counted from the first word of text. It also simulates playback that starts the moment the first audio lands. A **stall** is any gap of more than 50 ms where the player would have run out of audio.

```python
if stats["first_audio"] is None:
    stats["first_audio"], play_end = now, now
elif now > play_end + 0.05:  # the listener hears unplanned silence here
    stats["stalls"] += 1
    stats["stall_seconds"] += now - play_end
play_end = max(play_end, now) + seconds
```

`bench` runs the same text through four modes: the slow baseline (wait for the whole paragraph, one REST request), then REST, SSE and WebSocket per sentence. It saves one WAV per mode, plus `latency.md` and `latency.json`.

Put together, with the clean SSE row from the rerun in [Step 5](#step-5-run-the-comparison-test-for-real):

| Mode | Time to first audio | Timbre's share: first audio after sentence 1 was ready | All audio received |
|---|---|---|---|
| REST, whole paragraph | 9.48 s | 2.04 s (one request) | 9.48 s |
| REST, per sentence | 1.72 s | 0.69 s | 8.61 s |
| SSE, per sentence | 1.29 s | 0.26 s | 8.40 s |
| WebSocket, per sentence | 1.17 s | 0.15 s | 9.73 s |

All three per-sentence modes cut the wait by about 8 seconds, because the listener no longer waits for the last word (7.4 s). Between them, the WebSocket answers fastest once a sentence is ready. It skips a new HTTPS handshake per sentence. The first sentence is ready at 1.03 s, so most of the 1.17 s is the text arriving, not Timbre.

The one stall of about 0.2 s in the SSE and WebSocket rows comes at the very start. The first chunk holds only 80 ms of audio, and the next one lands a little later. The player's 100 ms head start covers most of it. REST per sentence has no stall, because each sentence arrives whole.

### Step 4: Stream to the browser

`serve` starts an [aiohttp](https://docs.aiohttp.org) server with three routes: the player page (`player.html`), `/sse` and `/ws`. You choose the transport to the browser and the mode to Timbre on the page.

- Over **SSE** the server sends `event: audio` with base64 PCM. It is one-way, works through most proxies, and the browser's `EventSource` reconnects on its own.
- Over **WebSocket** audio goes as binary frames, with no base64, so about 25% less data. The browser closing the socket is also a clean signal to stop.

Either way, the page converts each chunk to a Web Audio buffer and schedules it right after the last one. It starts 100 ms ahead of the first chunk, so small gaps between chunks are never heard.

```javascript
if (firstHeard === null) nextTime = ctx.currentTime + LEAD;   // LEAD = 0.1 s
const at = Math.max(nextTime, ctx.currentTime);
node.start(at);
nextTime = at + audio.duration;
```

When the listener presses Stop or closes the tab, the server stops sending sentences to Timbre, so you don't pay for audio nobody hears.

### Command-line options

The first word after the script name is the command: `bench` (the default) or `serve`. The other options work with both.

| Option | Default | Meaning |
|---|---|---|
| `bench` or `serve` | `bench` | Run the comparison test, or start the browser player |
| `--text` | `passage_hi.txt` | The text file to read |
| `--voice` | `Kalpana` | Any Timbre 3 voice |
| `--language` | `hi-IN` | The language of the text |
| `--words-per-sec` | `8` | How fast the text arrives, like a streaming LLM reply |
| `--modes` | all four | `paragraph`, `rest`, `sse` and/or `ws` (used by `bench`) |
| `--out` | `out/bench` | Where `bench` saves its files |
| `--host` | `127.0.0.1` | Keep `127.0.0.1` unless you add your own login |
| `--port` | `8014` | The port `serve` listens on |

Defaults are found next to the script, so it runs from any folder.

## Use it in your app

- **Feed it real text.** Replace `feed_sentences()` with your source: an LLM's streamed reply (Evon, Gnani's AI writing model, streams over SSE too), a live commentary feed, or a chat message. Keep the rule of putting each finished sentence on the queue.
- **One narration at a time per key.** A second request while one is running gets `429 RATE_LIMITED`. The server holds a lock and tells a second listener to wait. For many listeners at once, render popular text ahead of time (like the **Listen-to-article for publishers** cookbook does), or ask Gnani about limits for your key.
- **Keep the server on `127.0.0.1`** until you add your own login. Anyone who can reach `/sse` or `/ws` can spend your credits.
- **SSE or WebSocket to the browser?** Use SSE when the page only listens and you want the simplest thing that passes proxies. Use WebSocket when you also want to send text or controls back, or when bandwidth matters.

## Cost

You pay Timbre characters for every sentence you narrate, once per play. Tags count, angle brackets included. The sample text is 279 to 284 characters per narration (the per-sentence modes drop the spaces between sentences). `bench` narrates it four times, 1,121 characters, and each Play in the browser is one narration. At ₹18 per 10,000 characters, one narration is about ₹0.50 and the bench about ₹2.02.

| Service | What it does | Price | Limit |
|---|---|---|---|
| Timbre (`timbre-v3.0`) | Text to speech, over REST, SSE or WebSocket | ₹18 per 10,000 characters (₹1.80 per 1,000) | 60 requests a minute, one active request per key |

Building this cookbook used about 2,570 Timbre characters in all. That includes the 1,121-character bench, the 279-character SSE rerun, one 279-character browser play, about 850 characters from two bench runs cut short by `429` from other programs on the same key, and a few short probes. When a listener presses Stop, the server sends no more sentences; the terminal line counts only the sentences already sent.

For a read-aloud button on a 1,000-character answer, expect about 1,000 characters per listen (₹1.80). If the same text is played often, cache the audio the first time and serve the file after that. [Step 4](#step-4-test-it-for-free) gives you the exact count for your own text, free.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14, aiohttp 3.14.5 and websockets 17.4.

## Next steps

Other Timbre cookbooks that build on this one:

- **Listen-to-article for publishers**, to pre-render long articles once, with chapter markers, when the text doesn't change
- **Indic character bot for Telegram**, for voice replies in a character's voice inside a chat app

<details>
<summary><strong>Full script</strong> (the whole of narration_server.py, for reading on the web)</summary>

```python narration_server.py
"""Read text aloud while it is still arriving: stream Timbre audio sentence by sentence, and measure time to first audio for REST, SSE and WebSocket.

Usage:
    python3 narration_server.py bench --text passage_hi.txt --out out/bench
    python3 narration_server.py serve --text passage_hi.txt --port 8014
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import queue
import re
import threading
import time
import wave
from contextlib import ExitStack
from pathlib import Path

import requests
from websockets.exceptions import WebSocketException
from websockets.sync import client as ws_client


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

SSE_URL = "https://api.vachana.ai/api/v1/tts/sse"
WS_URL = "wss://api.vachana.ai/api/v1/tts"
# Raw 16-bit PCM has no header, so every chunk can go straight to a player.
AUDIO = AudioConfig(sample_rate=24000, container="raw")
BYTES_PER_SECOND = 24000 * 2
MODES = {  # how each mode sends text to Timbre
    "paragraph": "REST, whole paragraph",
    "rest": "REST, per sentence",
    "sse": "SSE, per sentence",
    "ws": "WebSocket, per sentence",
}
SENTENCE_END = re.compile(r"[।॥?!.]$")  # a word that ends a sentence
SOFT_SPLIT_CHARS = 160  # a sentence this long is also cut at its next comma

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


def feed_sentences(text: str, words_per_sec: float, sentences: queue.Queue, on_word, cancel: threading.Event) -> None:
    """Let the text arrive word by word, like a streaming LLM reply, and queue each finished sentence."""
    current: list[str] = []
    for word in text.split():
        if cancel.is_set():
            break
        time.sleep(1 / words_per_sec)
        on_word(word)
        current.append(word)
        sentence = " ".join(current)
        spoken = TAG_RE.sub("", sentence).strip()
        if spoken and (SENTENCE_END.search(word) or (len(sentence) >= SOFT_SPLIT_CHARS and word.endswith(","))):
            sentences.put(sentence)
            current = []
    if current and TAG_RE.sub("", " ".join(current)).strip():
        sentences.put(" ".join(current))
    sentences.put(None)


class Upstream:
    """Sends one sentence at a time to Timbre over REST, SSE or WebSocket and yields raw PCM chunks."""

    def __init__(self, mode: str, client: TimbreClient, voice: str, language: str):
        self.mode, self.client, self.voice, self.language = mode, client, voice, language
        self.ws, self.stack = None, ExitStack()

    def body(self, text: str) -> dict:
        return {"text": text, "model": MODEL, "voice": self.voice, "language": self.language, "audio_config": AUDIO}

    def open(self) -> None:
        if self.mode == "ws":  # one connection for every sentence: no new handshake per request
            try:
                self.ws = self.stack.enter_context(ws_client.connect(
                    WS_URL, additional_headers={"X-API-Key-ID": self.client.api_key}, open_timeout=15, max_size=None))
            except Exception as err:  # bad key, no network, gateway refusal
                raise TimbreError(f"Could not open the Timbre WebSocket: {err}") from None

    def close(self) -> None:
        self.stack.close()
        self.ws = None

    def stream(self, text: str):
        if self.mode in ("paragraph", "rest"):
            yield self.client.synthesize(text, voice=self.voice, model=MODEL,
                                         language=self.language, audio_config=AUDIO)
        elif self.mode == "sse":
            yield from self._sse(text)
        else:
            yield from self._ws(text)

    def _sse(self, text: str):
        import sys

        for attempt in range(1, TRIES + 1):
            try:
                response = requests.post(SSE_URL, json=self.body(text), stream=True, timeout=60,
                                         headers={"X-API-Key-ID": self.client.api_key,
                                                  "Content-Type": "application/json"})
            except requests.RequestException as err:
                raise TimbreError(f"Could not reach the Timbre SSE endpoint: {err}") from None
            if response.status_code == 200:
                break
            if response.status_code != 429 and response.status_code < 500 or attempt == TRIES:
                hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
                raise TimbreError(f"Timbre SSE returned {response.status_code}: {response.text[:200].strip()}{hint}")
            print(f"  Retrying ({attempt} of {TRIES - 1}): the API returned {response.status_code}. Sending the same "
                  f"request again in {2 * attempt}s, so this line takes a little longer.", file=sys.stderr)
            time.sleep(2 * attempt)
        event = ""
        try:
            for line in response.iter_lines(decode_unicode=True):
                if line.startswith("event:"):
                    event = line[6:].strip()
                elif line.startswith("data:"):
                    data = json.loads(line[5:])
                    if event == "error":
                        raise TimbreError(f"Timbre SSE error: {data.get('message', data)}")
                    if data.get("audio"):
                        yield base64.b64decode(data["audio"])
                    if event == "complete" or data.get("is_final"):
                        break
        except requests.RequestException as err:
            raise TimbreError(f"The Timbre SSE stream broke off: {err}") from None
        finally:
            response.close()

    def _ws(self, text: str):
        try:
            yield from self._ws_messages(text)
        except WebSocketException as err:
            raise TimbreError(f"The Timbre WebSocket closed: {err}") from None

    def _ws_messages(self, text: str):
        self.ws.send(json.dumps(self.body(text)))
        started = False
        while True:
            message = json.loads(self.ws.recv(timeout=60))
            kind = message.get("type")
            if kind == "error":
                raise TimbreError(f"Timbre WebSocket error: {message.get('message', message)}")
            if kind == "start":
                started = True
            elif not started:
                continue  # a late "Streaming completed" from the sentence before
            elif kind == "audio" and message["data"].get("audio"):
                yield base64.b64decode(message["data"]["audio"])
            elif kind == "complete":
                return


def narrate(text: str, upstream: Upstream, words_per_sec: float, on_event, cancel: threading.Event | None = None) -> dict:
    """Run one narration. Calls on_event(kind, payload) for "word", "sentence" and "audio", and returns timing stats."""
    cancel = cancel or threading.Event()
    sentences: queue.Queue = queue.Queue()
    t0 = time.perf_counter()
    clock = lambda: round(time.perf_counter() - t0, 3)  # noqa: E731
    feeder = threading.Thread(target=feed_sentences, daemon=True,
                              args=(text, words_per_sec, sentences, lambda w: on_event("word", w), cancel))
    feeder.start()
    upstream.open()  # the WebSocket connects while the first sentence is still arriving

    stats = {"mode": upstream.mode, "first_audio": None, "stalls": 0, "stall_seconds": 0.0,
             "billable": 0, "sentences": [], "audio_seconds": 0.0}
    play_end = 0.0  # when the listener would hear the last byte so far, if playback started at first audio
    carry = b""  # chunks can split a 16-bit sample in half; keep the odd byte for the next chunk

    def batches():
        if upstream.mode == "paragraph":  # the slow baseline: wait for every word first
            parts = []
            while (sentence := sentences.get()) is not None:
                parts.append(sentence)
            if parts:
                yield " ".join(parts)
        else:
            while (sentence := sentences.get()) is not None:
                yield sentence

    try:
        for index, sentence in enumerate(batches()):
            if cancel.is_set():
                break
            ready = clock()
            on_event("sentence", {"index": index, "text": sentence, "ready": ready})
            got = 0
            for attempt in range(1, TRIES + 1):
                for chunk in upstream.stream(sentence):
                    if cancel.is_set():
                        break
                    data, carry = carry + chunk, b""
                    if len(data) % 2:
                        data, carry = data[:-1], data[-1:]
                    if not data:
                        continue
                    now, seconds = clock(), len(data) / BYTES_PER_SECOND
                    if stats["first_audio"] is None:
                        stats["first_audio"], play_end = now, now
                    elif now > play_end + 0.05:  # the listener hears unplanned silence here
                        stats["stalls"] += 1
                        stats["stall_seconds"] += now - play_end
                    play_end = max(play_end, now) + seconds
                    stats["audio_seconds"] += seconds
                    got += len(data)
                    on_event("audio", data)
                if got or cancel.is_set() or attempt == TRIES:
                    break
                print(f"  Retrying ({attempt} of {TRIES - 1}): the API sent back empty audio.")
            if not got and not cancel.is_set():
                raise TimbreError(f"No audio on all {TRIES} tries for: {sentence[:40]!r}. Try again in a minute.")
            stats["billable"] += len(sentence)
            stats["sentences"].append({"text": sentence, "ready": ready, "done": clock(),
                                       "seconds": round(got / BYTES_PER_SECOND, 2)})
    finally:
        cancel.set()  # stop the feed if we left early
        upstream.close()
    stats["last_audio"] = clock()
    stats["stall_seconds"] = round(stats["stall_seconds"], 2)
    stats["audio_seconds"] = round(stats["audio_seconds"], 2)
    return stats


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes(pcm)


def bench(args, client: TimbreClient, text: str) -> None:
    """Narrate the same text once per mode and compare when the first audio arrives."""
    results, billable = [], 0
    print(f"Text arrives at {args.words_per_sec:g} words a second ({len(text.split())} words). "
          f"Voice {args.voice}, {args.language}.")
    for mode in args.modes:
        pcm: list[bytes] = []
        stats = narrate(text, Upstream(mode, client, args.voice, args.language), args.words_per_sec,
                        lambda kind, data: pcm.append(data) if kind == "audio" else None)
        write_wav(args.out / f"narration_{mode}.wav", b"".join(pcm))
        billable += stats["billable"]
        results.append(stats)
        print(f"  {MODES[mode]:<24} first audio {stats['first_audio']:5.2f} s   all audio in {stats['last_audio']:5.2f} s"
              f"   stalls {stats['stalls']} ({stats['stall_seconds']:.2f} s)   {stats['audio_seconds']:4.1f} s of speech")

    rows = ["| Mode | Time to first audio | All audio received | Stalls | Speech |", "|---|---|---|---|---|"]
    for s in results:
        rows.append(f"| {MODES[s['mode']]} | {s['first_audio']:.2f} s | {s['last_audio']:.2f} s | "
                    f"{s['stalls']} ({s['stall_seconds']:.2f} s) | {s['audio_seconds']:.1f} s |")
    note = (f"\nText arrived at {args.words_per_sec:g} words a second, so the last word landed at about "
            f"{len(text.split()) / args.words_per_sec:.1f} s. Times count from the first word.\n")
    (args.out / "latency.md").write_text("\n".join(rows) + "\n" + note, encoding="utf-8")
    (args.out / "latency.json").write_text(json.dumps(
        {"voice": args.voice, "language": args.language, "words_per_sec": args.words_per_sec, "runs": results},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved latency.md, latency.json and {len(results)} narration WAVs to {args.out}. Billable characters: {billable}")


def serve(args, client: TimbreClient, text: str) -> None:
    """Serve a player page that streams narration to the browser over SSE or WebSocket."""
    import asyncio

    from aiohttp import WSMsgType, web

    busy = asyncio.Lock()  # Timbre allows one active request per key, so one narration at a time
    total = {"billable": 0}

    async def run_narration(mode: str, label: str, send) -> None:
        loop, events, cancel = asyncio.get_running_loop(), asyncio.Queue(), threading.Event()

        def on_event(kind, data):
            loop.call_soon_threadsafe(events.put_nowait, (kind, data))

        def work():
            try:
                stats = narrate(text, Upstream(mode, client, args.voice, args.language),
                                args.words_per_sec, on_event, cancel)
                on_event("done", stats)
                return stats
            except Exception as err:  # reported to the browser and the terminal
                on_event("error", str(err))

        job, finished = loop.run_in_executor(None, work), False
        try:
            while not finished:
                kind, data = await events.get()
                await send(kind, data)
                finished = kind in ("done", "error")
        finally:
            cancel.set()  # if the browser left, stop sending text to Timbre
            stats = await job
            if stats:  # count what was billed, even for a narration the listener stopped
                total["billable"] += stats["billable"]
                ended = "" if finished else ", stopped by the browser"
                first = f"{stats['first_audio']:.2f} s" if stats["first_audio"] is not None else "none"
                print(f"  {label:<20} {MODES[mode]:<24} first audio {first}, "
                      f"{len(stats['sentences'])} request(s), {stats['billable']} characters{ended}", flush=True)
            elif finished:
                print(f"  {label:<20} Error: {data}", flush=True)

    def pick_mode(request) -> str:
        mode = request.query.get("mode", "ws")
        return mode if mode in MODES else "ws"

    async def page(_request):
        return web.FileResponse(HERE / "player.html")

    async def sse(request):
        if busy.locked():
            return web.Response(status=409, text="Another narration is playing. Try again when it ends.")
        async with busy:
            response = web.StreamResponse(headers={"Content-Type": "text/event-stream", "Cache-Control": "no-cache"})
            await response.prepare(request)

            async def send(kind, data):
                if kind == "audio":
                    data = base64.b64encode(data).decode()
                await response.write(f"event: {kind}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode())

            try:
                await run_narration(pick_mode(request), "SSE to browser", send)
            except ConnectionResetError:
                pass  # the browser closed the page or pressed Stop
            return response

    async def websocket(request):
        socket = web.WebSocketResponse()
        await socket.prepare(request)
        message = await socket.receive()  # the browser sends {"mode": ...} once, then listens
        if message.type == WSMsgType.TEXT and busy.locked():
            await socket.send_json({"event": "error", "data": "Another narration is playing. Try again when it ends."})
        elif message.type == WSMsgType.TEXT:
            async with busy:
                async def send(kind, data):
                    if kind == "audio":
                        await socket.send_bytes(data)  # binary frames: no base64 overhead
                    else:
                        await socket.send_json({"event": kind, "data": data})

                mode = json.loads(message.data).get("mode", "ws")
                narration = asyncio.ensure_future(
                    run_narration(mode if mode in MODES else "ws", "WebSocket to browser", send))
                left = asyncio.ensure_future(socket.receive())  # the browser closing (Stop) ends the narration
                await asyncio.wait({narration, left}, return_when=asyncio.FIRST_COMPLETED)
                for task in (narration, left):
                    task.cancel()
                try:
                    await narration
                except (asyncio.CancelledError, ConnectionResetError):
                    pass
        await socket.close()
        return socket

    app = web.Application()
    app.add_routes([web.get("/", page), web.get("/sse", sse), web.get("/ws", websocket)])
    print(f"Open http://{args.host}:{args.port} and press Play. Ctrl+C to stop.", flush=True)
    web.run_app(app, host=args.host, port=args.port, access_log=None, print=None)
    print(f"Stopped. Billable characters: {total['billable']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", nargs="?", choices=("bench", "serve"), default="bench")
    parser.add_argument("--text", type=Path, default=HERE / "passage_hi.txt")
    parser.add_argument("--voice", default="Kalpana")
    parser.add_argument("--language", default="hi-IN")
    parser.add_argument("--words-per-sec", type=float, default=8.0,
                        help="how fast the text arrives, like a streaming LLM reply (default 8)")
    parser.add_argument("--modes", nargs="+", choices=list(MODES), default=list(MODES))
    parser.add_argument("--out", type=Path, default=HERE / "out/bench")
    parser.add_argument("--host", default="127.0.0.1", help="keep 127.0.0.1 unless you add your own login")
    parser.add_argument("--port", type=int, default=8014)
    args = parser.parse_args()

    text = " ".join(args.text.read_text(encoding="utf-8").split())
    if not text:
        raise ValueError(f"{args.text} has no text to read.")
    check_tags(text)  # before any request: a dropped tag is a silent bug
    if args.words_per_sec <= 0:
        raise ValueError("--words-per-sec must be more than 0.")
    client = TimbreClient()
    if args.voice not in VOICES:
        raise TimbreError(f"'{args.voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")

    if args.command == "serve":
        serve(args, client, text)
    else:
        bench(args, client, text)


if __name__ == "__main__":
    run(main)
```

</details>
