# Live call captions for agents

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Show a call-centre agent live captions of both sides of a phone call, in a browser page, while the call is happening.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the sample bank support call this cookbook captions: the agent on the left side, the customer on the right, with the hiss of a phone line.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹0.71 to caption the sample call (127.5 seconds of streamed audio) |
| **Difficulty** | Intermediate. No coding, but you run a small web page on your own computer and stop it yourself. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी), with a few English words like UPI. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | A web browser (Chrome, Edge, Firefox or Safari). Nothing else to set up. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Prisma tips for call captions](#prisma-tips-for-call-captions)
9. [Use it on live calls](#use-it-on-live-calls)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Privacy](#privacy)
14. [Cost](#cost)
15. [Next steps](#next-steps)

## What this does, in plain words

The program plays a recorded phone call as if it were happening right now, and sends each side, a little at a time, to Gnani's speech-to-text service. That service is called **Prisma**. Its **realtime** version listens while the audio is still arriving and sends back each sentence as text a moment after the person stops talking.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| **A call recording** | A WAV file where each person is on their own side: the agent in the left ear, the customer in the right ear. Most call-centre recorders can save calls this way. This folder already has one. | [sample_call.wav](sample_call.wav) |
| **The call description** | A small settings file: the call's language, what calls like this are about, important words to listen for, and the names of the two sides. | [call.json](call.json): `"language": "hi-IN"` |

**You get:**

| You get | What it is |
|---|---|
| **A live captions page** | A page in your web browser. The agent's words appear on the left, the customer's on the right and a little larger. **Every number is highlighted in yellow**: amounts, reference numbers, phone digits. These are what agents miss on a noisy line. |
| **The captions in the terminal** | The same captions, printed as they arrive, with the time in the call and how long each one took to appear. |
| **call_notes.md** | When the call ends: the whole call as a neat table (time, speaker, caption), for after-call notes or a quality review. |
| **captions.jsonl** | When the call ends: every caption in a data file other software can read, ready to attach to the call record. |

There is also an optional extra: Gnani's text-to-speech service (**Timbre 3**) can make a fresh pretend call for you to test with, so you never need a real customer's voice.

A few words you'll see:

| Word | What it means |
|---|---|
| **WebSocket** | A connection that stays open, like a phone line between your computer and Prisma. Audio goes one way and captions come back the other way, without hanging up in between. |
| **8 kHz** | Phone-line sound quality. Calls are lower quality than music, and Prisma is set up for that. |
| **127.0.0.1** | Your own computer. The captions page is only visible on the machine that runs the program. |

## Why is the sample in Hindi?

**Why Hindi?** Many support calls in India are in Hindi, with English words mixed in (UPI, refund, ticket). Prisma and Timbre 3 are built for Indian languages. So the sample is a short Hindi bank support call: a customer whose ₹1,250 UPI payment failed reads out a payment reference number, and the agent gives a ticket number. It tests the hard part of call captions: numbers read out on a noisy line.

**Why Hindi script in call.json?** The lines in [call.json](call.json) are only used to make a test call with Timbre 3, and the voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("dhanyavaad") can be read in more than one way. Short English terms such as `UPI` and `UTR` were kept in English letters in the sample, and that worked.

**What the captions look like.** Prisma writes Hindi in Hindi script and keeps English words in English letters, and numbers come back as digits. In the sample, `UPI payment`, `registered mobile number` and `ticket` came back in English letters, and the amount came back as `1,250`.

**What you can use, and what to expect:**

| What the call is in | Example line in call.json | Set `language` in [call.json](call.json) to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** (with a few English words) | `"हाँ, लिखिए। <pauses> चार सात दो नौ"` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **English** | `"Can you tell me the UTR number?"` | `en-IN` (Indian English) | **Not tested** with this cookbook. Try a short test call first. |
| **Hindi, typed in English letters** ("Hinglish" typing) | `"Haan, likhiye."` | `hi-IN` | **Not recommended, and not tested** for making a test call: words may be read like English. This only matters for the test call lines. Real recordings have no text to type. |
| **Hindi and English in one call** | | `hi-IN` only | Use **one** code. A list like `hi-IN,en-IN` made the realtime service close the session when this was tested ([details](#prisma-tips-for-call-captions)). `hi-IN` still captioned the English words. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `dhanyavaad` in English letters and it turns into `धन्यवाद` as you go.

Other Indian languages, such as Tamil (`ta-IN`), Bengali (`bn-IN`) or Marathi (`mr-IN`), use the same idea: one code in `language`, and test call lines in that language's own script. These have **not been tested** with this cookbook, so try a short call first.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [live_call_captions.py](live_call_captions.py) | **The program itself.** It has two jobs: `make-call` (make a test call) and `caption` (show live captions). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [call.json](call.json) | **The call description:** its language, topic, important words, the two speakers and (for the test call) every line they say. | Only for your own calls ([how](#describe-your-own-call)) |
| [sample_call.wav](sample_call.wav) | **The test call** the captions come from: a Hindi bank support call, agent on the left, customer on the right. | No |
| [captions.html](captions.html) | **The captions page** that opens in your browser. | Only to change its look ([how](#change-how-the-page-looks)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | The test call as an MP3, so you can listen first. | No |
| `out/` | Appears after your first caption run. Your caption files are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons), your API key and a web browser.

## Before you start (one time only)

You need four things. If you have already done the first three for another cookbook, skip to [point 4](#4-a-web-browser).

### 1. Python 3.11 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **The same key works for Prisma and Timbre 3.**

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`20-live-call-captions`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

### 4. A web browser

Chrome, Edge, Firefox or Safari all work. **You don't need to set anything up:** the program opens the captions page for you.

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

No quotes and no spaces. **Save the file and close the editor.** The key stays in this program on your computer: the captions page never sees it.

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** It has two parts, one for each job.

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**4a. Make a pretend test call:**

**Windows:**

```powershell
python dry_run.py live_call_captions.py make-call --out out/test_call.wav
```

**Mac:**

```bash
python3 dry_run.py live_call_captions.py make-call --out out/test_call.wav
```

**You should see** one line per turn in the call, then a summary:

```text
    0.5s  Agent      7.9s  नमस्ते, सहयोग बैंक में आपका स्वागत है। मैं प्रिय
    8.9s  Customer   8.9s  <sigh> जी, मैंने कल शाम एक UPI पेमेंट किया था, ब
  ...
Saved out\test_call.wav (64.7 s, 8 kHz stereo: left Agent, right Customer). Billable characters: 734
[dry run] 9 request(s), 734 billable characters
```

**4b. Caption that pretend call,** without opening the browser:

**Windows:**

```powershell
python dry_run.py live_call_captions.py caption --audio out/test_call.wav --no-browser --out out/test_captions
```

**Mac:**

```bash
python3 dry_run.py live_call_captions.py caption --audio out/test_call.wav --no-browser --out out/test_captions
```

This plays the call at normal speed, so it takes about a minute. **You should see** one caption each time someone stops talking, then a summary. Every caption is the same placeholder sentence ("this is a dry-run sample transcript"), because nothing was really sent:

```text
Streaming 2 side(s) of test_call.wav at 8000 Hz to prisma-v3.0, in real time:
  00:08.4  Agent     +0.5s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  00:17.7  Customer  +0.5s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  ...
Saved 9 captions to out\test_captions\captions.jsonl and call_notes.md. Caption delay after the speaker stopped: median 0.5 s, max 0.5 s. Audio streamed to Prisma: 65.7 + 65.7 = 131.5 s
[dry run] 2 request(s), 0 billable characters, 131.5 s of audio streamed to Prisma
```

The last line of each part tells you what a real run would bill: **characters** for the test call, and **seconds of audio** for the captions. `out/test_call.wav` is just a beep. That's expected. On a Mac the paths print with `/` instead of `\`.

### Step 5: Make a fresh test call (optional)

This folder already has a test call, [sample_call.wav](sample_call.wav), so **you can skip this step** and go to [Step 6](#step-6-watch-the-live-captions).

If you want to make a new one, for example after changing the lines in [call.json](call.json), run this in the same terminal (line starts with `(.venv)`):

**Windows:**

```powershell
python live_call_captions.py make-call --out out/my_call.wav
```

**Mac:**

```bash
python3 live_call_captions.py make-call --out out/my_call.wav
```

Timbre 3 speaks each line in the agent's or customer's voice at phone quality, puts the agent on the left and the customer on the right, and adds steady line hiss. It saves the new call as `out/my_call.wav` and keeps `sample_call.wav` as it is. It takes about a minute and costs about ₹1.32 (734 characters). **You should see** each line with where it starts in the call, who says it and how long it lasts:

```text
    0.5s  Agent      7.0s  नमस्ते, सहयोग बैंक में आपका स्वागत है। मैं प्रिय
    8.0s  Customer   9.0s  <sigh> जी, मैंने कल शाम एक UPI पेमेंट किया था, ब
   17.4s  Agent      6.4s  समझ गई, असुविधा के लिए माफ़ी चाहती हूँ। क्या आप 
   24.3s  Customer   6.9s  हाँ, लिखिए। <pauses> चार सात दो नौ, एक आठ शून्य 
  ...
Saved out\my_call.wav (62.7 s, 8 kHz stereo: left Agent, right Customer). Billable characters: 734
```

To caption your new call in Step 6, add `--audio out/my_call.wav` to the command there.

> **The sample is protected.** If you leave out `--out`, the program stops before sending anything and says `sample_call.wav is the sample that comes with this cookbook, so it was not replaced`. To really replace the sample, add `--force`.

### Step 6: Watch the live captions

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python live_call_captions.py caption
```

**Mac:**

```bash
python3 live_call_captions.py caption
```

Two things happen:

1. **Your web browser opens a page** at `http://127.0.0.1:8765`. If it doesn't open by itself, open your browser and type that address into the address bar. The top of the page says "Call in progress".
2. **The call plays in real time** (about a minute) and the captions appear on the page a second or so after each person stops talking. Agent captions are on the left, customer captions on the right, and every number is highlighted. Above each caption is who said it, when, and how long after they stopped it appeared.

**You should see** the same captions in the terminal as they arrive:

```text
Captions page: http://127.0.0.1:8765
Streaming 2 side(s) of sample_call.wav at 8000 Hz to prisma-v3.0, in real time:
  00:07.1  Agent     +1.2s  नमस्ते, सहयोग बैंक में आपका स्वागत है। मैं प्रिया बोल रही हूँ। बताइए, मैं आपकी क्या मदद कर सकती हूँ?
  00:13.6  Customer  +1.1s  जी, मैंने कल शाम एक UPI payment किया था, 1,250 रुपये का।
  00:16.6  Customer  +1.0s  पैसा कट गया, पर दुकानदार को मिला ही नहीं।
  00:20.3  Agent     +1.1s  समझ गई। असुविधा के लिए माफ़ी चाहती हूँ।
  00:23.4  Agent     +1.0s  क्या आप उस पेमेंट का UTR नंबर बता सकते हैं?
  00:25.5  Customer  +0.9s  हाँ, लिखिए।
  00:29.8  Customer  +0.8s  47291803
  00:30.5  Customer  +1.0s  65
  ...
  01:00.8  Agent     +1.2s  तो इसी ticket number के साथ दोबारा call कीजिए, हम तुरंत आगे बढ़ा देंगे। आपका दिन शुभ हो।
Saved 15 captions to out/captions.jsonl and call_notes.md. Caption delay after the speaker stopped: median 1.0 s, max 1.4 s. Audio streamed to Prisma: 63.7 + 63.7 = 127.5 s
The captions page stays open until you press Ctrl+C.
```

Each terminal line shows:

| Part | Example | What it means |
|---|---|---|
| Time in the call | `00:29.8` | Minutes and seconds from the start of the call |
| Speaker | `Customer` | Which side spoke |
| Delay | `+0.8s` | How long after they stopped talking the caption appeared |
| Caption | `47291803` | What Prisma heard |

Every number in the call came through as digits: the amount, the UTR (a payment reference number), the last four digits of the phone and the ticket number. Prisma's own transcription time was 106 to 436 ms per caption (median 249 ms). The rest of each delay is the half-second of silence it waits for, to be sure the person has finished.

Opening the page late is fine: it shows every caption it missed.

### Step 7: Stop it

When the call ends, the page says "Call ended" and stays open so the agent can read back. The program keeps running to keep the page alive.

To stop it, **click the terminal window and press Ctrl + C** (on a Mac too: Control, not Command). **You should see:**

```text
Closed the captions page.
```

Then close the browser tab. If you press Ctrl + C while the call is still playing, the program stops at once and prints `Stopped.` In that case no caption files are saved.

### Step 8: Open your results

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **call_notes.md** | The whole call as a table in call order (time, speaker, caption), for after-call notes or a quality review. | Notepad, TextEdit or VS Code |
| **captions.jsonl** | One caption per line, in a form other software can read, ready to attach to the call record. | Any text editor |
| **captions_cut_short.jsonl**, **call_notes_cut_short.md** | Only there if a call stopped before its end: the part that was heard. The files of a whole call are never replaced by these. | The same way |
| **earlier_...** folders | Only there if you ran it more than once: the files of each earlier call, with anything you wrote in them. The date and time in the name say when they were saved. Delete them when you don't need them. | The same way |

Each line of `captions.jsonl` looks like this:

```json
{"speaker": "Customer", "call_time_s": 29.8, "text": "47291803", "delay_s": 0.8, "prisma_latency_ms": 178, "language": "hi-IN"}
```

| Field | What it means |
|---|---|
| `speaker` | Who spoke |
| `call_time_s` | When in the call they stopped talking, in seconds |
| `text` | What they said |
| `delay_s` | How long after they stopped the caption appeared |
| `prisma_latency_ms` | How long Prisma took to write it, in milliseconds |
| `language` | The language Prisma heard |

## Make it your own

### Describe your own call

Open [call.json](call.json) in any text editor (Notepad, TextEdit, VS Code).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.**

#### The settings in call.json

| Setting | What it means | Needed for |
|---|---|---|
| `language` | The language of the call. `hi-IN` means Hindi. **Use one code only** ([why](#prisma-tips-for-call-captions)). | Both jobs |
| `topic` | One or two sentences saying what calls like this are about. Prisma uses it as a hint. **Write it in English letters only**, because it is sent in a way that can't carry other scripts. | Captions (optional) |
| `keyterms` | A list of words Prisma should listen out for: your bank, product and plan names. These are the words a general model gets wrong. | Captions (optional) |
| `speakers` | **Exactly two people.** The **first** one is the left side of the recording, the second is the right side. Each has a short name (`agent`, `customer`) with two settings inside. | Both jobs |
| `speakers` > `label` | The name shown on the captions page and in the files. | Both jobs |
| `speakers` > `voice` | The Timbre 3 voice for this person. Must be one of [the 13 voices](#the-13-voices), spelled exactly. | Test call only |
| `lines` | Every line of the test call, in order. Each has a `speaker` (`agent` or `customer`, matching a short name under `speakers`) and the `text` they say. | Test call only |

**For captioning your own calls you only need** `language`, `keyterms`, `topic` and the speaker labels. `voice` and `lines` are only used by `make-call` ([Step 5](#step-5-make-a-fresh-test-call-optional)).

#### Example: the sample call.json, explained

The left side is what's in [call.json](call.json), shortened. The right side (after `->`) is an explanation and is **not** part of the file.

```text
{                                                    -> the file starts with {
  "language": "hi-IN",                               -> Hindi; one code only
  "topic": "A customer calls Sahyog Bank ...",       -> a hint for Prisma, English letters only
  "keyterms": ["Sahyog Bank", "UPI", "UTR",          -> words Prisma should listen out for
               "refund", "ticket"],
  "speakers": {
    "agent": {"label": "Agent", "voice": "Shivani"},       -> first = left side of the recording
    "customer": {"label": "Customer", "voice": "Prakash"}  -> second = right side
  },
  "lines": [                                         -> only for making a test call
    {"speaker": "agent", "text": "नमस्ते, सहयोग बैंक में ..."},      -> spoken by Shivani, left side
    {"speaker": "customer", "text": "<sigh> जी, मैंने कल ..."},     -> spoken by Prakash, right side
    {"speaker": "customer", "text": "हाँ, लिखिए। <pauses> चार ..."}  -> last line: no comma after it
  ]
}                                                    -> the file ends with }
```

**JSON rules that trip people up:** keep the quotes around every name and text, put a comma between items (but **not** after the last one in a list), and keep every `{` `[` paired with its `}` `]`.

#### A blank template to start from

Copy this into a new file, for example `my_call.json`, in this folder, then replace each part. This one is in English, so `language` is `en-IN` (**not tested**; see [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)).

```json
{
  "language": "en-IN",
  "topic": "A customer calls a broadband helpline about a slow connection. The agent checks the account and books a technician visit.",
  "keyterms": ["FiberNet", "router", "account ID", "technician"],
  "speakers": {
    "agent": {"label": "Agent", "voice": "Tarika"},
    "customer": {"label": "Customer", "voice": "Harshad"}
  },
  "lines": [
    {"speaker": "agent", "text": "Thank you for calling FiberNet. How can I help you today?"},
    {"speaker": "customer", "text": "<sigh> My internet has been very slow since yesterday."},
    {"speaker": "agent", "text": "Sorry about that. Can you tell me your account ID?"},
    {"speaker": "customer", "text": "Yes. <pauses> Four five one two, nine nine zero three."}
  ]
}
```

#### Run your own call file

To make a test call from your own file, run (in the same terminal, line starts with `(.venv)`):

**Windows:**

```powershell
python live_call_captions.py make-call --call my_call.json --out out/my_call.wav
```

**Mac:**

```bash
python3 live_call_captions.py make-call --call my_call.json --out out/my_call.wav
```

To check your file for free first, put `dry_run.py` before `live_call_captions.py`, the same way as in [Step 4](#step-4-test-it-for-free):

**Windows:**

```powershell
python dry_run.py live_call_captions.py make-call --call my_call.json --out out/test_my_call.wav
```

**Mac:**

```bash
python3 dry_run.py live_call_captions.py make-call --call my_call.json --out out/test_my_call.wav
```

Then caption it with your file's settings:

**Windows:**

```powershell
python live_call_captions.py caption --audio out/my_call.wav --context my_call.json
```

**Mac:**

```bash
python3 live_call_captions.py caption --audio out/my_call.wav --context my_call.json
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

#### Audio tags for the test call

In the test call's lines you can put a tag in angle brackets where the voice should change, to make it sound less read-out: `"<sigh> जी, मैंने कल शाम..."`. The effect lasts until the next tag or the end of the line. The `<pauses>` in the middle of the UTR number is a real test: people pause while reading digits.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Caption your own recording

Your recording must be a WAV file with:

| Rule | Details |
|---|---|
| **One side of the call per channel** (stereo) | The agent first (left) if you keep the default labels. |
| **16-bit sound** | The most common kind of WAV. |
| **Recorded at 8000, 16000, 44100 or 48000 Hz** | Most call recorders save 8000 Hz. |
| **Under 15 minutes** | One Prisma session lasts up to 15 minutes. A longer file is refused before anything is sent. Cut it into 14-minute parts with `ffmpeg -i my_call.wav -f segment -segment_time 840 -c copy my_call_%d.wav`, then run each part with its own `--out` folder. |

Put it in this folder, say as `my_call.wav`, and run (in the same terminal, line starts with `(.venv)`):

**Windows:**

```powershell
python live_call_captions.py caption --audio my_call.wav
```

**Mac:**

```bash
python3 live_call_captions.py caption --audio my_call.wav
```

The speaker names come from [call.json](call.json). To name the sides yourself, left first:

**Windows:**

```powershell
python live_call_captions.py caption --audio my_call.wav --speakers "Agent,Customer"
```

**Mac:**

```bash
python3 live_call_captions.py caption --audio my_call.wav --speakers "Agent,Customer"
```

A one-channel (mono) recording also works, but every caption gets the first name.

To check your recording is in the right format for free first (every caption will be the placeholder sentence):

**Windows:**

```powershell
python dry_run.py live_call_captions.py caption --audio my_call.wav --no-browser --out out/test_my_call
```

**Mac:**

```bash
python3 dry_run.py live_call_captions.py caption --audio my_call.wav --no-browser --out out/test_my_call
```

### Make captions faster or keep numbers whole

`--silence-ms` is how long Prisma waits in silence before it decides a sentence has ended. The default is 500 (half a second). **Lower is faster but splits sentences. Higher keeps sentences and numbers together but adds delay.** It must be between 100 and 2000.

**Windows:**

```powershell
python live_call_captions.py caption --silence-ms 700
```

**Mac:**

```bash
python3 live_call_captions.py caption --silence-ms 700
```

### Change how the page looks

[captions.html](captions.html) is a plain web page. Open it in a text editor. The colours are at the top, on the lines starting `:root`:

| Setting | What it changes |
|---|---|
| `--agent` | The colour of the agent's caption bubbles |
| `--cust` | The colour of the customer's caption bubbles |
| `--mark` | The yellow highlight on numbers |
| `font-size:21px` | The size of the customer's captions |

The second `:root` line (inside `prefers-color-scheme: dark`) holds the same colours for computers set to dark mode. Save, then run [Step 6](#step-6-watch-the-live-captions) again.

### Other handy options

Add these to the end of the Step 6 command:

| Option | What it does |
|---|---|
| `--no-browser` | Runs without opening the page. Captions still show in the terminal and are saved to `out`, and the program ends by itself. |
| `--port 8800` | Uses a different address (`http://127.0.0.1:8800`) if something else on your computer already uses 8765. |
| `--out my_folder` | Saves the caption files somewhere other than `out`. |

## Prisma tips for call captions

- **Use one language code.** On 23 Nov 2026 the realtime service closed the session for a list such as `hi-IN,en-IN` ("exactly one locale is required"), although the docs allow up to four. `hi-IN` still captioned the English words in this call (UPI payment, registered mobile number, ticket) in English letters.
- **`format: transcribe` is what makes captions useful here.** Spoken digits come back as `47291803` and `1,250` instead of words. The program always asks for this.
- **`--silence-ms` trades speed for whole sentences.** At 500 ms, captions land about 1 s after the speaker stops, but the customer's pause in the UTR split it into `47291803` and `65`. For calls full of reference numbers, try 700 to 800 ms: a short pause inside a number should then stay in one caption, at the cost of 0.2 to 0.3 s more delay on every caption (not measured here).
- **Keep `x-vad-threshold` at 0.7 on phone lines.** This is how sure Prisma must be that someone is speaking. Lower values let line hiss start a caption. Raise `x-min-speech-ms` to 300 if clicks or a cough produce empty captions. (Both are set in `stream_headers()` in the program.)
- **The `connected` message said `sample_rate: 16000` for an 8 kHz session.** Ignore it: the 8 kHz audio was transcribed correctly, and the segment lengths Prisma reported matched 8 kHz.

## Use it on live calls

This cookbook plays a recorded call in real time. To caption calls as they happen, a developer connects it to your phone system:

- **Your telephony platform does the audio.** Many dialers, CPaaS platforms and PBXs (FreeSWITCH and Asterisk among them) can fork a call's media to a WebSocket of yours as 8 kHz audio, one stream per leg. Replace the file reader in `stream_side()` with frames from that stream; everything after it stays the same.
- **One page per agent.** Run the script on a server, key the captions by agent, and serve each agent's page behind your normal login. Keep the server on your own network: captions are customer data.
- **G.711 µ-law or A-law audio** (what most media streams carry) must be decoded to 16-bit PCM before sending. Prisma takes raw PCM only.
- **Sessions last up to 15 minutes,** so the program refuses a longer file. For longer live calls, open a new session before the limit and carry on; the page keeps one list.
- **Expect mobile calls to lose numbers first.** The sample call was also streamed through a simulated landline and a simulated poor mobile line, each side encoded on its own as a real call carries it. The landline captioned as well as the clean recording. The poor mobile line kept captions on time but lost digits read one by one: the end of the UTR (`65`) and the last four digits of the mobile number disappeared, and "दिख गया" (I can see it) came out as "बिगड़ गया" (it went wrong). Have agents read reference numbers back to the customer rather than trust the caption alone.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'websockets'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_ and have no spaces or extra characters.` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Prisma refused the Agent stream with HTTP 401. Check GNANI_API_KEY.` (or `403`), or `Timbre API returned 401` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Could not open the Agent stream: ...` | The program couldn't reach Prisma. | Check your internet connection and try again. |
| `Error: my_call.wav is 22.0 minutes long, and one Prisma session lasts up to 15. ...` | The recording is too long for one session. Nothing was sent. | Cut it with the ffmpeg line in the message. |
| `The call was cut short. Saved the ...` | Prisma hung up or the internet dropped during the call. The next line says which. The captions heard before that are saved as `captions_cut_short.jsonl` and `call_notes_cut_short.md`. | Read what was saved in the `--out` folder, then run it again if you need the whole call. |
| `Prisma did not accept the Agent stream: ...` or `Prisma closed the Agent stream: ...` | Prisma turned the call away or hung up. The rest of the message says why. | Check `language` in [call.json](call.json) is a single code like `hi-IN` ([why](#prisma-tips-for-call-captions)), then try again. |
| `Error: File not found: my_call.wav` | The recording isn't where the command says. | Check the file name and that it is in this folder. |
| `my_call.wav must be 16-bit PCM at one of (8000, 16000, 44100, 48000) Hz` | The recording is in a format Prisma can't take. | Save it again as a 16-bit WAV at one of those rates ([details](#caption-your-own-recording)). |
| `my_call.wav has 3 channels; name each one with --speakers.` | The recording has more sides than names. | Add `--speakers "Agent,Customer,Supervisor"` with one name per channel, left first. |
| `'topic' is sent as a connection header, so write it in English letters.` | The `topic` in [call.json](call.json) has Hindi or another script in it. | Rewrite the topic in English letters. |
| `--silence-ms must be between 100 and 2000.` | The number after `--silence-ms` is too small or too big. | Use a number from 100 to 2000, like 700. |
| `Error: Expecting ',' delimiter: line 12 column 5 ...` (or another `Expecting ...` message) | [call.json](call.json) is not valid JSON: usually a missing comma, an extra comma after the last item, or a missing quote. The line number tells you where to look. | Compare it with [the example](#example-the-sample-calljson-explained). |
| `Error: Missing field 'lines' in an input file.` (or `'speakers'`, `'voice'`, `'label'`, `'text'`) | A setting is missing or misspelled in [call.json](call.json). | Check the spelling against [the settings table](#the-settings-in-calljson). `lines` and `voice` are only needed for `make-call`. |
| `call.json needs exactly two speakers` | `speakers` in [call.json](call.json) has one, or more than two, people. | Keep exactly two: the agent first, then the customer. |
| `Line speaker 'manager' is not in 'speakers'.` | A line in [call.json](call.json) names someone not listed under `speakers`. | Use `agent` or `customer`, or fix the spelling. |
| `'Shivani ' is not a voice this cookbook uses` | A voice name in [call.json](call.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in a line is misspelled or not supported. | Fix it using the [list of 13 tags](#audio-tags-for-the-test-call). |
| `Error: could not read a WAV file (file does not start with RIFF id). Use a 16-bit PCM .wav file.` | The file given to `--audio` isn't a real WAV file, for example an MP3 renamed to `.wav`. | Save or convert the recording as a 16-bit WAV ([details](#caption-your-own-recording)). |
| `Error: sample_call.wav is the sample that comes with this cookbook, so it was not replaced.` | You ran `make-call` without `--out`. The program stopped before sending anything, so nothing was charged. | Add `--out out/my_call.wav`, as in [Step 5](#step-5-make-a-fresh-test-call-optional). Add `--force` only if you really want to replace the sample. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end while making a test call. | Nothing. The program tries again by itself. |
| The browser page doesn't open | Your computer didn't open a browser by itself. | Open your browser and type `http://127.0.0.1:8765` into the address bar while the program is running. |
| The terminal seems stuck after "The captions page stays open until you press Ctrl+C." | That is normal: it keeps the page alive. | Press **Ctrl + C** in the terminal ([Step 7](#step-7-stop-it)). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The test call sounds wrong or reads Hindi words like English | The lines are Hindi typed in English letters, or `language` doesn't match the lines. | Write Hindi in Hindi script and check `language` in [call.json](call.json). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[call.json] --> B[make-call: Timbre 3 at 8 kHz]
  B --> C[sample_call.wav<br/>left agent, right customer]
  C --> D[split channels]
  D --> E[Prisma realtime: agent]
  D --> F[Prisma realtime: customer]
  E --> G[captions page<br/>127.0.0.1:8765]
  F --> G
  G --> H[captions.jsonl<br/>call_notes.md]
```

Reading it left to right:

1. **call.json** describes the call: language, topic, important words, the two speakers and the test lines.
2. **make-call** (optional) asks Timbre 3 to speak each line at phone quality.
3. **sample_call.wav** is the result: one recording with the agent on the left side and the customer on the right, plus line hiss.
4. **Split channels.** The program separates the recording into two: one for the agent, one for the customer.
5. **Prisma realtime: agent.** The agent's side gets its own open connection to Prisma. The audio is sent at normal speed, as if the call were live.
6. **Prisma realtime: customer.** The customer's side gets a second connection, started at the same moment. With one person per connection there is no guessing who said what, and a customer talking over the agent still gets captioned.
7. **The captions page** on your own computer shows each caption as soon as Prisma sends it back.
8. **captions.jsonl and call_notes.md** are saved in the `out` folder when the call ends.

## For developers: how the code works

Everything is in one file, [live_call_captions.py](live_call_captions.py), plus the page [captions.html](captions.html). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake Timbre that returns a beep as long as the line, and `websockets.connect` for a fake Prisma realtime stream that answers with a placeholder sentence after each stretch of speech. Runs `live_call_captions.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable characters and streamed seconds. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `make_call()` | The `make-call` job: voices each line at 8 kHz, places it on the left or right channel, adds hiss, writes a stereo WAV. |
| `gnani_key()` | Reads and checks the key for Prisma. |
| `read_channels()` | Splits a stereo WAV into one mono PCM stream per side. |
| `stream_headers()` | Builds the Prisma realtime settings: model, language, telephony VAD, keyterms, topic. |
| `CaptionBoard` | The shared list of captions that the streaming code adds to and the web page reads from. |
| `loud_frames()`, `speech_end_before()` | Find when the speaker stopped, so caption delay can be measured. |
| `stream_side()` | Streams one side to Prisma at real-time pace and turns each transcript into a caption. |
| `caption_call()` | Opens both sessions, then starts them on one shared clock. |
| `serve()` | A tiny web server on `127.0.0.1` that sends the page and pushes captions with Server-Sent Events. |
| `write_outputs()`, `keep_earlier()` | Save `captions.jsonl` and `call_notes.md`, or the `_cut_short` files. Files of an earlier call are moved to an `earlier_...` folder first. |
| `caption()`, `main()` | The `caption` job and the command-line options. |

### Step 1: Describe the call

`call.json` holds a short Hindi support call: a customer whose ₹1,250 UPI payment failed reads out a UTR number and the last four digits of their phone, and the agent gives a ticket number. The same file carries the context Prisma uses on every caption. For your own calls you only need `language`, `keyterms`, `topic` and the speaker labels.

### Step 2: Make a test call with Timbre 3

You need a two-channel 8 kHz call to test with, and you shouldn't use a real customer's voice. `make-call` voices each line with Timbre 3 straight at telephony quality (`AudioConfig(sample_rate=8000)`), places the agent on the left channel and the customer on the right, and adds steady line hiss.

```python
PHONE = AudioConfig(sample_rate=8000)  # narrowband telephony, the same rate the call is streamed at
audio = client.synthesize(line["text"], voice=who["voice"], model=MODEL, language=language,
                          audio_config=PHONE)
```

### Step 3: Open one Prisma session per side

Each channel is sent as raw 16-bit PCM in 1,024-byte frames (512 samples, 64 ms at 8 kHz). Settings go in the WebSocket headers: the telephony VAD preset, `format: transcribe` so numbers come back as digits, and the call's keyterms and topic.

```python
headers = {
    "x-api-key-id": gnani_key(),
    "model": STT_MODEL,                 # prisma-v3.0
    "language_code": context.get("language", "hi-IN"),
    "format": "transcribe",             # numbers come back as digits: 4729 is easier to read than words
    "x-sample-rate": str(rate),         # 8000 for a phone line
    "x-vad-threshold": "0.7",           # the telephony preset: ignore line hiss
    "x-min-speech-ms": "200",
    "x-min-silence-ms": str(silence_ms),  # the biggest lever on caption delay
    "x-idle-timeout-sec": "120",        # one side can stay quiet while the other talks
}
```

Both sessions connect first and then share one start time, so the two sides stay in step. Frames are sent at real-time pace, scheduled from that start so they never drift. On a live call you'd send frames as they arrive from your telephony platform instead of from a file.

### Step 4: Push captions to the browser

The script runs a tiny web server on `127.0.0.1` (this machine only) using just the standard library. The page in [captions.html](captions.html) listens with Server-Sent Events: agent captions on the left, customer captions on the right and a little larger, and every number highlighted.

```javascript
// Numbers are the details agents miss on a bad line: amounts, reference numbers, phone digits.
const markNumbers = s => esc(s).replace(/(₹\s?)?\d[\d,.\s-]*\d|\d/g, m => `<mark>${m}</mark>`);
```

Opening the page late is fine: it replays the captions it missed.

### Step 5: Measure caption delay

Caption delay is the gap between the speaker stopping and the caption appearing. The script measures it from the audio itself: it finds the last loud frame before the caption arrived (above the channel's own hiss), and counts from there.

```python
# The segment can only close after silence_ms of quiet, so the speaker stopped
# at the last loud frame before that: caption delay is measured from there.
stopped = speech_end_before(loud, heard - silence_ms / 1000, frame_s)
```

That delay is roughly `--silence-ms` (how long Prisma waits to be sure the sentence ended) plus transcription time, which Prisma reports in each transcript's `latency` field.

### Command-line options

The program has two jobs. Type the job name first, then any options.

`make-call`: make the test call with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--call` | `call.json` | The call description with the lines to speak |
| `--out` | `sample_call.wav` | Where to save the stereo call. The program won't replace the sample unless you add `--force`. |
| `--force` | off | Replace the sample that comes with this cookbook |
| `--noise-db` | `-38.0` | Line hiss level in dBFS (closer to 0 is louder) |

`caption`: stream a call to Prisma and show live captions.

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `sample_call.wav` | 16-bit WAV, one side per channel (left first) |
| `--context` | `call.json` | JSON with optional language, keyterms, topic and speakers |
| `--speakers` | from `call.json` | Channel names, left first, e.g. `Agent,Customer` |
| `--silence-ms` | `500` | Quiet time that ends a caption (100 to 2000; lower is faster, but splits sentences) |
| `--browser` / `--no-browser` | `--browser` | Open the captions page, or not |
| `--port` | `8765` | Port for the captions page on `127.0.0.1` |
| `--out` | `out` | Folder for `captions.jsonl` and `call_notes.md` |

Defaults are found next to the script, so it runs from any folder.

## Privacy

Captions contain whatever the customer says: account numbers, phone digits, sometimes card details. The page only listens on `127.0.0.1`; if you serve it to agents over a network, put it behind login and HTTPS. Decide how long `captions.jsonl` is kept under your call-recording policy, and tell callers the call is transcribed, as your call-recording notice already should.

## Cost

You pay for two things:

- **Prisma: audio streamed, per call.** Each side is a separate stream, so a call costs about twice its length. The sample call streamed 127.5 seconds (63.7 seconds per side, including one second of closing silence). A 6-minute support call is about 12 minutes of streamed audio. At ₹20 per hour of audio, the sample call cost about ₹0.71 and a 6-minute call about ₹4.
- **Timbre 3: once, for the test call.** `make-call` used 734 billable characters. You don't need it for real calls, and you can skip it because the test call is already in this folder.

The rates this cookbook uses:

| Service | What it does here | Price |
|---|---|---|
| Prisma realtime (`prisma-v3.0`) | The live captions | ₹20 per hour of audio (about ₹0.33 a minute) |
| Timbre 3 (`timbre-v3.0`) | Making a test call (optional) | ₹18 per 10,000 characters (₹1.80 per 1,000). The sample test call's 734 characters cost about ₹1.32. |

[Step 4](#step-4-test-it-for-free) shows both numbers for your own call before you spend anything.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `prisma-v3.0` (realtime) and `timbre-v3.0`, Python 3.14. Tested on a recorded call played in real time, clean and through simulated landline and mobile lines (see [Use it on live calls](#use-it-on-live-calls)), not on a live phone line.

## Next steps

Other Timbre cookbooks that build on this one:

- **SRT to timed voiceover**, for the other direction: timed text turned into speech
- **Indic character bot for Telegram**, to answer people with voice replies instead of reading along
- **Live lecture captions**, for one teacher on a classroom microphone, with syllabus keyterms and a projector page
- **Real-time compliance monitor for calls**, to check the agent's side against your rules and alert a supervisor during the call

<details>
<summary><strong>Full script</strong> (the whole of live_call_captions.py, for reading on the web)</summary>

```python live_call_captions.py
"""Live captions for call-centre agents: stream each side of a call to Prisma and show the captions in a browser.

Make the sample call once (Timbre 3 voices the agent and customer on a noisy 8 kHz line):
    python3 live_call_captions.py make-call --call call.json --out sample_call.wav

Caption it live, as if the call were happening now (opens http://127.0.0.1:8765):
    python3 live_call_captions.py caption --audio sample_call.wav --context call.json --out out
"""

from __future__ import annotations

import argparse
import asyncio
import io
import json
import os
import random
import re
import statistics
import threading
import time
import wave
import webbrowser
from array import array
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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
# make-call: render a two-channel phone call with Timbre 3 (agent left, customer right)
# ---------------------------------------------------------------------------

PHONE = AudioConfig(sample_rate=8000)  # narrowband telephony, the same rate the call is streamed at
TURN_GAP_S = 0.5  # silence between turns


def make_call(call_path: Path, out: Path, noise_db: float) -> None:
    call = json.loads(call_path.read_text(encoding="utf-8"))
    speakers = call["speakers"]
    if len(speakers) != 2:
        raise ValueError("call.json needs exactly two speakers: the first goes on the left channel, the second on the right.")
    for line in call["lines"]:
        check_tags(line["text"])
        if line["speaker"] not in speakers:
            raise ValueError(f"Line speaker {line['speaker']!r} is not in 'speakers'.")
    for who in speakers.values():
        if who["voice"] not in VOICES:  # check before the first paid request, not halfway through
            raise ValueError(f"'{who['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")

    client = TimbreClient()
    language = call["language"]  # Timbre and Prisma both get this one language code
    rate = PHONE["sample_rate"]
    tracks = {name: array("h") for name in speakers}
    position, billable = int(0.5 * rate), 0
    for line in call["lines"]:
        who = speakers[line["speaker"]]
        audio = client.synthesize(line["text"], voice=who["voice"], model=MODEL, language=language,
                                  audio_config=PHONE)
        billable += len(line["text"])
        with wave.open(io.BytesIO(audio)) as w:
            if w.getframerate() != rate or w.getsampwidth() != 2:
                raise ValueError(f"Expected {rate} Hz 16-bit audio, got {w.getframerate()} Hz.")
            clip = array("h", w.readframes(w.getnframes()))
        for name, track in tracks.items():  # both channels advance together; only the speaker's has sound
            track.extend(array("h", bytes(2 * (position - len(track)))))
            track.extend(clip if name == line["speaker"] else array("h", bytes(2 * len(clip))))
        print(f"  {position / rate:5.1f}s  {who['label']:<9} {len(clip) / rate:4.1f}s  {line['text'][:48]}")
        position += len(clip) + int(TURN_GAP_S * rate)

    # A noisy line: steady hiss on both channels, so the captions have something real to cope with.
    rng, sigma = random.Random(7), 32768 * 10 ** (noise_db / 20)
    left, right = (tracks[name] for name in speakers)
    end = position + int(1.0 * rate)
    stereo = array("h")
    for i in range(end):
        for track in (left, right):
            sample = (track[i] if i < len(track) else 0) + int(rng.gauss(0, sigma))
            stereo.append(max(-32768, min(32767, sample)))
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(stereo.tobytes())
    labels = [who["label"] for who in speakers.values()]
    print(f"Saved {out} ({end / rate:.1f} s, {rate // 1000} kHz stereo: left {labels[0]}, right {labels[1]}). "
          f"Billable characters: {billable}")


# ---------------------------------------------------------------------------
# caption: one Prisma realtime session per channel, captions pushed to a browser
# ---------------------------------------------------------------------------

STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_SAMPLES = 512  # Prisma wants 1,024-byte frames: 512 samples of 16-bit mono PCM
STREAM_RATES = (8000, 16000, 44100, 48000)
TAIL_S = 4.0  # after the audio ends, how long to wait for the last captions


def gnani_key() -> str:
    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    return key


MAX_CALL_S = 15 * 60 - 5  # one Prisma session lasts up to 15 minutes; 5 s are kept for the end of the last sentence


def read_channels(path: Path, labels: list[str]) -> tuple[int, dict[str, bytes]]:
    """Split a call recording into one mono PCM stream per side. Too long a call is refused before anything is sent."""
    # A recorder that streams or was cut off leaves no real length in the header, so it is worked out from the data.
    with wave.open(io.BytesIO(fix_wav_header(path.read_bytes()))) as w:
        rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        seconds, data = w.getnframes() / rate, w.readframes(w.getnframes())
    if seconds > MAX_CALL_S:
        raise ValueError(f"{path.name} is {seconds / 60:.1f} minutes long, and one Prisma session lasts up to 15. Cut it "
                         f'into parts first: ffmpeg -i "{path.name}" -f segment -segment_time 840 -c copy "{path.stem}_%d.wav". '
                         "Then run each part with its own --out folder.")
    if width != 2 or rate not in STREAM_RATES:
        raise ValueError(f"{path.name} must be 16-bit PCM at one of {STREAM_RATES} Hz "
                         f"(it is {8 * width}-bit, {rate} Hz).")
    if channels > len(labels):
        raise ValueError(f"{path.name} has {channels} channels; name each one with --speakers.")
    samples = array("h", data)
    return rate, {labels[c]: samples[c::channels].tobytes() for c in range(channels)}


def stream_headers(rate: int, context: dict, silence_ms: int) -> dict:
    headers = {
        "x-api-key-id": gnani_key(),
        "model": STT_MODEL,
        "language_code": context.get("language", "hi-IN"),
        "format": "transcribe",          # numbers come back as digits: 4729 is easier to read than words
        "x-sample-rate": str(rate),
        "x-vad-threshold": "0.7",        # the telephony preset: ignore line hiss
        "x-min-speech-ms": "200",
        "x-min-silence-ms": str(silence_ms),  # the biggest lever on caption delay
        "x-idle-timeout-sec": "120",     # one side can stay quiet while the other talks
    }
    if context.get("keyterms"):
        headers["keyterms"] = json.dumps(context["keyterms"])  # JSON with non-ASCII escaped, as the docs ask
    if context.get("topic"):
        if not context["topic"].isascii():
            raise ValueError("'topic' is sent as a connection header, so write it in English letters.")
        headers["topic"] = context["topic"]
    return headers


class CaptionBoard:
    """Captions shared between the streaming code and the browser page."""

    def __init__(self) -> None:
        self.items: list[dict] = []
        self.changed = threading.Condition()

    def add(self, item: dict) -> None:
        with self.changed:
            self.items.append(item)
            self.changed.notify_all()


def loud_frames(audio: bytes, frame_bytes: int) -> list[bool]:
    """Mark each frame as speech or not: well above this side's own background hiss."""
    levels = []
    for i in range(0, len(audio), frame_bytes):
        frame = array("h", audio[i:i + frame_bytes])
        levels.append((sum(s * s for s in frame) / max(1, len(frame))) ** 0.5)
    floor = sorted(levels)[len(levels) // 10] if levels else 0  # the quietest tenth is line noise
    return [level > max(4 * floor, 300) for level in levels]


def speech_end_before(loud: list[bool], at_s: float, frame_s: float) -> float:
    """Call time (s) when the last loud frame at or before at_s ended."""
    i = min(int(at_s / frame_s), len(loud) - 1)
    while i >= 0 and not loud[i]:
        i -= 1
    return (i + 1) * frame_s if i >= 0 else max(at_s, 0.0)


async def stream_side(label: str, pcm: bytes, rate: int, headers: dict, ready: asyncio.Future,
                      start: asyncio.Future, board: CaptionBoard, silence_ms: int) -> float:
    """Stream one side of the call at real-time pace and post each transcript as a caption."""
    import websockets.exceptions

    try:
        ws = await websockets.connect(STT_STREAM_URL, additional_headers=headers, open_timeout=15,
                                      max_size=2**20)
    except websockets.exceptions.InvalidStatus as err:
        code = err.response.status_code
        hint = " Check GNANI_API_KEY." if code in (401, 403) else ""
        raise ValueError(f"Prisma refused the {label} stream with HTTP {code}.{hint}") from None
    except (websockets.exceptions.WebSocketException, TimeoutError) as err:
        raise ValueError(f"Could not open the {label} stream: {err}") from None

    try:
        hello = json.loads(await ws.recv())
        if hello.get("type") != "connected":
            raise ValueError(f"Prisma did not accept the {label} stream: {hello.get('message', hello)}")
        ready.set_result(True)
        t0 = await start  # both sides wait here, so they share one call clock
        frame_s = FRAME_SAMPLES / rate
        frame_bytes = 2 * FRAME_SAMPLES
        audio = pcm + bytes(2 * rate)  # one second of silence, so the last sentence is closed
        audio += bytes(-len(audio) % frame_bytes)
        loop = asyncio.get_running_loop()

        async def send() -> None:
            for i in range(0, len(audio), frame_bytes):
                delay = t0 + (i // frame_bytes) * frame_s - loop.time()
                if delay > 0:  # real-time cadence, scheduled from the start so it never drifts
                    await asyncio.sleep(delay)
                await ws.send(audio[i:i + frame_bytes])
            await ws.send(json.dumps({"type": "commit"}))
            await asyncio.sleep(TAIL_S)
            await ws.close()

        loud = loud_frames(audio, frame_bytes)

        async def receive() -> None:
            async for raw in ws:
                if isinstance(raw, bytes):
                    continue
                msg = json.loads(raw)
                kind, heard = msg.get("type"), loop.time() - t0  # heard: position in the call, in seconds
                if kind == "transcript" and msg.get("text", "").strip():
                    # The segment can only close after silence_ms of quiet, so the speaker stopped
                    # at the last loud frame before that: caption delay is measured from there.
                    stopped = speech_end_before(loud, heard - silence_ms / 1000, frame_s)
                    item = {
                        "speaker": label,
                        "call_time_s": round(stopped, 2),
                        "text": msg["text"].strip(),
                        "delay_s": round(heard - stopped, 2),
                        "prisma_latency_ms": msg.get("latency"),
                        "language": msg.get("detected_language_code"),
                    }
                    board.add(item)
                    print(f"  {clock(item['call_time_s'])}  {label:<9} +{item['delay_s']:.1f}s  {item['text']}")
                elif kind == "error":
                    print(f"  ({label} stream) Prisma: {msg.get('message')}")

        await asyncio.gather(send(), receive())
    except websockets.exceptions.ConnectionClosed as err:
        raise ValueError(f"Prisma closed the {label} stream: {err}") from None
    finally:
        await ws.close()
    return len(audio) / 2 / rate


def clock(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{seconds % 60:04.1f}"


async def caption_call(sides: dict[str, bytes], rate: int, headers: dict, board: CaptionBoard,
                       silence_ms: int) -> list[float]:
    loop = asyncio.get_running_loop()
    start = loop.create_future()
    readies = [loop.create_future() for _ in sides]
    tasks = [asyncio.create_task(stream_side(label, pcm, rate, headers, ready, start, board, silence_ms))
             for (label, pcm), ready in zip(sides.items(), readies)]
    # Open every session first, then start one call clock for all of them, so the sides stay in step.
    while not all(r.done() for r in readies) and not any(t.done() for t in tasks):
        await asyncio.sleep(0.05)
    start.set_result(loop.time() + 0.2)
    return await asyncio.gather(*tasks)


PAGE = HERE / "captions.html"  # the agent's caption screen: plain HTML, edit it freely


def serve(board: CaptionBoard, labels: list[str], port: int, status: dict) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:  # keep the terminal for captions
            pass

        def do_GET(self) -> None:
            if self.path == "/":
                body = PAGE.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if self.path != "/events":
                self.send_error(404)
                return
            # Server-Sent Events: one long response the page reads line by line. The page
            # replays captions it missed, so opening it late is fine.
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            sent, last_status = 0, None
            try:
                while True:
                    with board.changed:
                        if sent == len(board.items) and status["text"] == last_status:
                            board.changed.wait(timeout=10)
                        new = board.items[sent:]
                    for item in new:
                        data = {**item, "side": labels.index(item["speaker"]), "clock": clock(item["call_time_s"])}
                        self.wfile.write(f"event: caption\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode())
                    sent += len(new)
                    if status["text"] != last_status:
                        last_status = status["text"]
                        self.wfile.write(f"event: status\ndata: {json.dumps(last_status)}\n\n".encode())
                    self.wfile.write(b": keep-alive\n\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                return  # the page was closed

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)  # this machine only
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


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


def write_outputs(board: CaptionBoard, out: Path, source: Path, cut_short: bool = False) -> tuple[Path, Path]:
    out.mkdir(parents=True, exist_ok=True)
    # A call that was cut short gets its own file names, so it never replaces the captions of a whole call.
    whole, cut = ["captions.jsonl", "call_notes.md"], ["captions_cut_short.jsonl", "call_notes_cut_short.md"]
    keep_earlier(out, cut if cut_short else whole + cut)
    jsonl, notes = (out / name for name in (cut if cut_short else whole))
    items = sorted(board.items, key=lambda c: c["call_time_s"])
    jsonl.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in items), encoding="utf-8")
    lines = [f"# Call captions: {source.name}", ""]
    if cut_short:
        lines += ["**The connection stopped before the end of the call. Later captions are missing.**", ""]
    lines += ["| Time | Speaker | Caption |", "|---|---|---|"]
    lines += [f"| {clock(c['call_time_s'])} | {c['speaker']} | {c['text'].replace('|', '/')} |" for c in items]
    notes.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return jsonl, notes


def caption(audio: Path, context_path: Path | None, labels: list[str], out: Path, silence_ms: int,
            browser: bool, port: int) -> None:
    import websockets  # noqa: F401  (fail here, before anything starts, if it is not installed)

    context = json.loads(context_path.read_text(encoding="utf-8")) if context_path else {}
    if not labels:
        labels = [s["label"] for s in context.get("speakers", {}).values()] or ["Agent", "Customer"]
    rate, sides = read_channels(audio, labels)
    headers = stream_headers(rate, context, silence_ms)
    labels = list(sides)
    board, status = CaptionBoard(), {"text": "Connecting..."}

    server = None
    if browser:
        server = serve(board, labels, port, status)
        url = f"http://127.0.0.1:{port}"
        print(f"Captions page: {url}")
        webbrowser.open(url)

    print(f"Streaming {len(sides)} side(s) of {audio.name} at {rate} Hz to {STT_MODEL}, in real time:")
    status["text"] = "Call in progress"
    with board.changed:
        board.changed.notify_all()
    try:
        seconds = asyncio.run(caption_call(sides, rate, headers, board, silence_ms))
    except BaseException:  # Prisma hung up, the internet dropped or Ctrl+C: keep the captions already paid for
        if board.items:
            jsonl, notes = write_outputs(board, out, audio, cut_short=True)
            print(f"The call was cut short. Saved the {len(board.items)} captions heard so far to {jsonl} and {notes.name}.")
        raise
    status["text"] = "Call ended"
    with board.changed:
        board.changed.notify_all()

    jsonl, notes = write_outputs(board, out, audio)
    delays = [c["delay_s"] for c in board.items]
    summary = (f"median {statistics.median(delays):.1f} s, max {max(delays):.1f} s" if delays else "no captions")
    print(f"Saved {len(board.items)} captions to {jsonl} and {notes.name}. "
          f"Caption delay after the speaker stopped: {summary}. "
          f"Audio streamed to Prisma: {' + '.join(f'{s:.1f}' for s in seconds)} = {sum(seconds):.1f} s")
    if server is not None and not os.getenv("TIMBRE_DRY_RUN"):
        print("The captions page stays open until you press Ctrl+C.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nClosed the captions page.")
        server.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-call", help="render the sample call with Timbre 3")
    m.add_argument("--call", type=Path, default=HERE / "call.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_call.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    m.add_argument("--noise-db", type=float, default=-38.0, help="line hiss level in dBFS (louder is closer to 0)")
    c = sub.add_parser("caption", help="stream a call to Prisma and show live captions")
    c.add_argument("--audio", type=Path, default=HERE / "sample_call.wav",
                   help="16-bit WAV, one side per channel (left first)")
    c.add_argument("--context", type=Path, default=HERE / "call.json",
                   help="JSON with optional language, keyterms, topic and speakers")
    c.add_argument("--speakers", default="", help="channel names, left first, e.g. 'Agent,Customer'")
    c.add_argument("--silence-ms", type=int, default=500,
                   help="quiet time that ends a caption (lower is faster, but splits sentences)")
    c.add_argument("--browser", action=argparse.BooleanOptionalAction, default=True)
    c.add_argument("--port", type=int, default=8765)
    c.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()

    if args.mode == "make-call":
        keep_sample(args.out, HERE / "sample_call.wav", args.force)
        make_call(args.call, args.out, args.noise_db)
    else:
        if not 100 <= args.silence_ms <= 2000:
            raise ValueError("--silence-ms must be between 100 and 2000.")
        labels = [s.strip() for s in args.speakers.split(",") if s.strip()]
        caption(args.audio, args.context, labels, args.out, args.silence_ms, args.browser, args.port)


if __name__ == "__main__":
    run(main)
```

</details>
