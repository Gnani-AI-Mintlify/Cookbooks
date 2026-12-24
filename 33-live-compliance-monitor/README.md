# Real-time compliance monitor for calls

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Listen to a call while it happens and tell a supervisor at once, on screen and out loud, when the agent skips a required disclosure or says a banned phrase.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 40 seconds: the agent Rohit opening a loan-reminder call, the customer Sunil asking for time and Rohit threatening to have his bike picked up, then the two spoken alerts the supervisor hears ("ध्यान दें। एजेंट ने कॉल रिकॉर्डिंग की सूचना नहीं दी।" and "चेतावनी! एजेंट ने ग्राहक को धमकी दी है।"), and finally the end of the call, where Rohit gives the helpline number.

| | |
|---|---|
| **Time needed** | About 30 minutes the first time |
| **Cost** | About ₹1.19 to monitor the sample call (122.4 seconds of streamed audio and 285 characters of spoken alerts). Later runs reuse the spoken alerts, so they cost about ₹0.68. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Advanced. No coding, but you write your rules in a settings file, run a small web page on your own computer and stop it yourself. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी), with a few English words like EMI. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | A web browser (Chrome, Edge, Firefox or Safari). Nothing else to set up. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Tips for writing rules](#tips-for-writing-rules)
9. [Use it on live calls](#use-it-on-live-calls)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Privacy and fairness](#privacy-and-fairness)
14. [Cost](#cost)
15. [Next steps](#next-steps)

## What this does, in plain words

It is built for the collections desk of Kaveri Finance in Nagpur, a made-up company whose agents call customers about overdue two-wheeler loan EMIs. The company's rules say every agent must give the company's name, say the call is recorded and give the grievance helpline, and must never threaten a customer or say they will tell the customer's family. Today a quality team finds a broken rule weeks later, in an audit of recordings, after the customer has already complained. This program checks every sentence **while the call is still going on**, so a supervisor can step in at once.

**You give it three things:**

| What | What's in it | Example |
|---|---|---|
| **A call recording** | A WAV file where each person is on their own side: the agent in the left ear, the customer in the right ear. Most call-centre recorders can save calls this way. This folder already has one. | [sample_call.wav](sample_call.wav) |
| **The rules** | What the agent must say, and by when, and what they must never say, each with a few ways it could be worded and the alert the supervisor gets. | [rules.json](rules.json): `"name": "Call recording notice", "by_s": 30` |
| **The call description** | The call's language, important words to listen for, and the names of the two sides. | [call.json](call.json): `"language": "hi-IN"` |

**What it does:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | Turns each rule's alert into a short spoken message, once. Later runs reuse them. | **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech) |
| 2 | Plays the call as if it were happening now and sends each side, a little at a time, to be written down. A sentence comes back as text about a second after the person stops talking. | **Prisma**, Gnani's speech-to-text service (it turns speech into written text), in its **realtime** version |
| 3 | Checks every sentence the **agent** says against the rules. When a deadline passes without a required sentence, or a banned phrase is heard, it alerts the supervisor. | This program, on your computer (free) |

**Only the agent's side is checked.** A customer who says "मैं पुलिस में शिकायत कर दूँगा" (I'll complain to the police) does not set off the "threats" rule. Only the agent saying it would.

**You get:**

| You get | What it is |
|---|---|
| **A supervisor page** | A page in your web browser with the rules and a live tick or cross for each, a red alert card the moment something goes wrong, and the call's captions. With **spoken alerts** turned on, the supervisor also hears each alert, so they don't need to watch the screen. |
| **The same in the terminal** | Every caption, every rule kept and every alert, printed as it happens. |
| `compliance_report.md` | When the call ends: a scorecard (each rule kept, missed or broken, with what the agent said), the alerts sent, and the whole call with flagged sentences marked. |
| `alerts.jsonl` and `captions.jsonl` | The alerts and captions in data files other software can read, ready to attach to the call record. |
| `alert_audio/` | The spoken alerts, one short WAV per rule. |

There is also an optional extra: Timbre 3 can make a fresh pretend call for you to test with, so you never need a real customer's voice.

A few words you'll see:

| Word | What it means |
|---|---|
| **Disclosure** | Something the agent is required to tell the customer, like "this call is recorded". |
| **WebSocket** | A connection that stays open, like a phone line between your computer and Prisma. Audio goes one way and text comes back the other way, without hanging up in between. |
| **8 kHz** | Phone-line sound quality. Prisma is set up for that. |
| **127.0.0.1** | Your own computer. The supervisor page is only visible on the machine that runs the program. |

## Why is the sample in Hindi?

**Why Hindi?** Many collection and support calls in India are in Hindi, with English words mixed in (EMI, bike loan, helpline). Prisma and Timbre 3 are built for Indian languages. The rules are in Hindi too, because they have to match what Prisma writes down.

**Why Hindi script?** The lines in [call.json](call.json) are only used to make a test call with Timbre 3, and the voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("dhanyavaad") can be read in more than one way. The alerts in [rules.json](rules.json) are spoken too, so the same applies to them.

**What the captions look like.** Prisma writes Hindi in Hindi script, keeps many English words in English letters, and writes numbers as digits. In the sample, `कावेरी फ़ाइनेंस` came back as `कावेरी Finance`, `हेल्पलाइन` as `helpline`, and `बीस तारीख़` as `20 तारीख`. **That is why each rule lists the same words in both scripts** ([more tips](#tips-for-writing-rules)).

**What you can use, and what to expect:**

| What the call is in | Set `language` in [call.json](call.json) to | Write the rule phrases in | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** (with a few English words) | `hi-IN` | Hindi script, plus English spellings of English words | **Recommended.** This is what the sample uses and what was tested. |
| **English** | `en-IN` (Indian English) | English | **Not tested** with this cookbook. Try a short test call first. |
| **Hindi, typed in English letters** ("Hinglish" typing) | `hi-IN` | | **Not recommended, and not tested.** Prisma writes Hindi in Hindi script, so phrases in English letters won't match Hindi words. |
| **Another Indian language** (Tamil `ta-IN`, Marathi `mr-IN` and others) | One code only | That language's own script | **Not tested.** Make a test call in that language first and copy the words Prisma writes into your rules. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `helpline` or `police` in English letters and it turns into `हेल्पलाइन` or `पुलिस` as you go. Paste the result into [rules.json](rules.json).

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [monitor_compliance.py](monitor_compliance.py) | **The program itself.** It has two jobs: `make-call` (make a test call) and `monitor` (check a call and alert the supervisor). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [rules.json](rules.json) | **The rules:** three required disclosures and two banned kinds of phrase for a loan-reminder call, each with its spoken alert. | **Yes**, to use your own ([how](#write-your-own-rules)) |
| [call.json](call.json) | **The call description:** its language, important words, the two speakers and (for the test call) every line they say. | Only for your own calls ([how](#describe-your-own-call)) |
| [sample_call.wav](sample_call.wav) | **The test call:** Rohit, the agent, on the left; Sunil, the customer, on the right. Both are Timbre 3 voices, not real people. | No. Use your own recordings instead ([how](#monitor-your-own-recording)) |
| [supervisor.html](supervisor.html) | **The supervisor page** that opens in your browser. | Only to change its look |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | Moments from the test call and the two spoken alerts, so you can listen first. | No |
| `out/` | Appears after your first run. The report, the alerts and the spoken alert clips are saved here. | No |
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

- **Windows:** open this folder (`33-live-compliance-monitor`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

### 4. A web browser

Chrome, Edge, Firefox or Safari all work. **You don't need to set anything up:** the program opens the supervisor page for you. Turn your speakers or headphones on to hear the spoken alerts.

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

No quotes and no spaces. **Save the file and close the editor.** The key stays in this program on your computer: the supervisor page never sees it.

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** It has two parts, one for each job.

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**4a. Make a pretend test call:**

**Windows:**

```powershell
python dry_run.py monitor_compliance.py make-call --out out/test_call.wav
```

**Mac:**

```bash
python3 dry_run.py monitor_compliance.py make-call --out out/test_call.wav
```

**You should see** one line per turn in the call, then a summary:

```text
    0.5s  Agent      8.1s  नमस्ते, मैं रोहित बोल रहा हूँ, कावेरी फ़ाइनेंस, 
    9.1s  Customer   2.7s  हाँ, मैं सुनील बोल रहा हूँ। बताइए?
  ...
Saved out\test_call.wav (64.5 s, 8 kHz stereo: left Agent, right Customer). Billable characters: 731
[dry run] 9 request(s), 731 billable characters
```

**4b. Monitor that pretend call,** without opening the browser:

**Windows:**

```powershell
python dry_run.py monitor_compliance.py monitor --audio out/test_call.wav --no-browser --out out/test_monitor
```

**Mac:**

```bash
python3 dry_run.py monitor_compliance.py monitor --audio out/test_call.wav --no-browser --out out/test_monitor
```

This plays the call at normal speed, so it takes a little over a minute. **You should see** the pretend spoken alerts being made, one caption each time someone stops talking, an alert each time a deadline passes, then a summary:

```text
Spoken alerts: 5 made, 0 reused (Tarika). Billable characters: 285
Streaming 2 side(s) of test_call.wav at 8000 Hz to prisma-v3.0, in real time. Checking Agent against 5 rules:
  00:08.5  Agent     +0.5s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  00:11.8  Customer  +0.5s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  00:21.3  Agent     +0.5s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  00:22.0  ALERT     missed: Company name in the opening (due by 00:20)
  ...
  01:09.5  ALERT     missed: Grievance helpline (due by the end of the call)
Saved out\test_monitor\compliance_report.md, alerts.jsonl and captions.jsonl: 9 captions, 3 alert(s). Rules: 3 missed, 2 not said. Audio streamed to Prisma: 65.5 + 65.5 = 131.1 s. Billable characters: 285
[dry run] 7 request(s), 285 billable characters, 131.1 s of audio streamed to Prisma
```

The pretend Prisma hears the same Hindi placeholder sentence for everything (`यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।`, "this is a dry run sample transcript"), and the call itself is just beeps. So no rule ever matches, **every required disclosure is reported as missed** and no banned phrase is heard. **That's expected.** The test checks your files, the deadlines and the outputs, and the last line of each part tells you what a real run would bill: **characters** for the call and the spoken alerts, and **seconds of audio** for Prisma. On a Mac the paths print with `/` instead of `\`.

### Step 5: Make a fresh test call (optional)

This folder already has a test call, [sample_call.wav](sample_call.wav), so **you can skip this step** and go to [Step 6](#step-6-watch-the-call-on-the-supervisor-page).

If you want to make a new one, for example after changing the lines in [call.json](call.json), run this in the same terminal (line starts with `(.venv)`):

**Windows:**

```powershell
python monitor_compliance.py make-call --out out/my_call.wav
```

**Mac:**

```bash
python3 monitor_compliance.py make-call --out out/my_call.wav
```

Timbre 3 speaks each line in the agent's or customer's voice at phone quality, puts the agent on the left and the customer on the right, and adds steady line hiss. It takes about a minute and costs about ₹1.32 (731 characters). **You should see** each line with where it starts in the call, who says it and how long it lasts:

```text
    0.5s  Agent      7.4s  नमस्ते, मैं रोहित बोल रहा हूँ, कावेरी फ़ाइनेंस, 
    8.4s  Customer   2.9s  हाँ, मैं सुनील बोल रहा हूँ। बताइए?
   11.8s  Agent      8.6s  सुनील जी, आपके बाइक लोन की मार्च की किस्त, चार ह
   20.9s  Customer   5.1s  <sigh> इस महीने तनख़्वाह देर से आई है। मैं बीस त
   26.5s  Agent      5.8s  बीस तारीख़ बहुत देर है। अगर इस हफ़्ते पैसा नहीं 
  ...
Saved out\my_call.wav (60.2 s, 8 kHz stereo: left Agent, right Customer). Billable characters: 731
```

To monitor your new call in Step 6, add `--audio out/my_call.wav` to the command there.

> **The sample is protected.** If you leave out `--out`, the program stops before sending anything and says `sample_call.wav is the sample that comes with this cookbook, so it was not replaced`. To really replace the sample, add `--force`.

### Step 6: Watch the call on the supervisor page

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python monitor_compliance.py monitor
```

**Mac:**

```bash
python3 monitor_compliance.py monitor
```

Three things happen:

1. **The spoken alerts are made**, one per rule. This takes about 10 seconds the first time. Later runs reuse them.
2. **Your web browser opens the supervisor page** at `http://127.0.0.1:8770`. If it doesn't open by itself, open your browser and type that address into the address bar. **Click "Turn on spoken alerts"** at the top right. (Browsers only play sound after you click something on the page.)
3. **The call plays in real time** (about a minute). On the left of the page, each rule shows **Waiting**, then **Kept** or **Missed** (required rules), or **Not said** or **Said** (banned rules). Each alert appears as a red card and is read out. On the right are the captions of the call, with a red outline around any sentence that broke a rule.

It takes about 75 seconds and costs about ₹1.19. **You should see** the same in the terminal as it happens:

```text
Spoken alerts: 5 made, 0 reused (Tarika). Billable characters: 285
Supervisor page: http://127.0.0.1:8770
Streaming 2 side(s) of sample_call.wav at 8000 Hz to prisma-v3.0, in real time. Checking Agent against 5 rules:
  00:02.6  Agent     +1.2s  नमस्ते, मैं रोहित बोल रहा हूँ।
  00:05.1  Agent     +0.9s  कावेरी Finance, नागपुर से।
  00:05.1  KEPT      Company name in the opening
  00:07.7  Agent     +0.9s  क्या मेरी बात सुनील वर्मा जी से हो रही है?
  ...
  00:27.7  Agent     +1.0s  20 तारीख बहुत देर है।
  00:32.0  ALERT     missed: Call recording notice (due by 00:30)
  00:32.2  Agent     +1.1s  अगर इस हफ्ते पैसा नहीं आया, तो हमारी टीम घर आकर गाड़ी उठा लेगी।
  00:33.3  ALERT     banned: Threats (heard "घर आकर")
  00:33.2  Customer  +0.8s  क्या?
  00:37.1  Customer  +0.9s  आप ऐसे धमकी नहीं दे सकते। मैं पुलिस में शिकायत कर दूंगा।
  ...
  00:58.4  Agent     +1.2s  धन्यवाद। किसी भी शिकायत के लिए आप हमारी helpline 1800270... 4444 पर call कर सकते हैं। आपका दिन शुभ हो।
  00:58.4  KEPT      Grievance helpline
Saved out\compliance_report.md, alerts.jsonl and captions.jsonl: 15 captions, 2 alert(s). Rules: 2 kept, 1 missed, 1 said, 1 not said. Audio streamed to Prisma: 61.2 + 61.2 = 122.4 s. Billable characters: 285
The supervisor page stays open until you press Ctrl+C.
```

**How to read a terminal line:**

| Part | Example | What it means |
|---|---|---|
| Time in the call | `00:32.2` | Minutes and seconds from the start of the call. For a caption, when the person stopped talking. For an alert, when the supervisor was told. |
| Who or what | `Agent`, `Customer` | A caption: what that side said |
| | `KEPT` | A required disclosure was said in time |
| | `ALERT` | The supervisor was alerted: `missed` (a deadline passed) or `banned` (a banned phrase was heard) |
| Delay | `+1.1s` | How long after the person stopped talking the caption appeared |

The program caught both problems in the sample. Rohit never says the call is recorded, so the alert comes at 00:32, two seconds after the 30-second deadline. His threat ends at 00:32.2 and the supervisor is alerted 1.1 seconds later. When Sunil says "पुलिस" (police) a few seconds later, nothing happens, because only the agent is checked. Captions arrived 0.8 to 1.4 seconds after each person stopped (1.0 s typically). One thing Prisma got slightly wrong: the middle of the helpline number came back as `1800270... 4444`, so the report quotes the number as heard, not as said.

Opening the page late is fine: it shows everything it missed (but doesn't read out the old alerts).

### Step 7: Stop it

When the call ends, the page says "Call ended" and stays open so the supervisor can read back. The program keeps running to keep the page alive.

To stop it, **click the terminal window and press Ctrl + C** (on a Mac too: Control, not Command). **You should see:**

```text
Closed the supervisor page.
```

Then close the browser tab. If you press Ctrl + C while the call is still playing, the program stops at once and prints `Stopped.` In that case no report is saved.

### Step 8: Read the report

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **compliance_report.md** | The scorecard, the alerts and the whole call, with broken rules marked. | Any text editor. It looks best in VS Code (press **Ctrl + Shift + V**, or **Cmd + Shift + V** on a Mac, to see it formatted). |
| **alerts.jsonl** | One alert per line, for other software (a ticket, a dashboard). | Any text editor |
| **captions.jsonl** | One caption per line, with any rules it broke. | Any text editor |
| Files ending in **_cut_short** | Only there if a call stopped before its end: the report, alerts and captions for the part that was heard. The files of a whole call are never replaced by these. | The same way |
| **earlier_...** folders | Only there if you ran it more than once: the files of each earlier call, with anything you wrote in them. The date and time in the name say when they were saved. Delete them when you don't need them. | The same way |
| **alert_audio** folder | The five spoken alerts. | Double-click a file to play it. |

The top of `compliance_report.md` from the sample:

```text
# Compliance report: sample_call.wav

Required disclosures made in time: **2 of 3**. Banned phrases heard: **1 of 2**. Alerts sent: **2**.

| Rule | Kind | Result | When | What the agent said |
|---|---|---|---|---|
| Company name in the opening | Required by 00:20 | **Kept** | 00:05.1 | कावेरी Finance, नागपुर से। |
| Call recording notice | Required by 00:30 | **Missed** |  |  |
| Grievance helpline | Required by the end of the call | **Kept** | 00:58.4 | धन्यवाद। किसी भी शिकायत के लिए आप हमारी helpline ... |
| Threats | Banned | **Said** | 00:32.2 | अगर इस हफ्ते पैसा नहीं आया, तो हमारी टीम घर आकर गाड़ी उठा लेगी। |
| Telling family, neighbours or employer | Banned | **Not said** |  |  |
```

And one line of `alerts.jsonl`:

```json
{"rule": "threats", "name": "Threats", "kind": "banned", "alerted_at_s": 33.32, "said_at_s": 32.19, "due_s": null, "heard": "अगर इस हफ्ते पैसा नहीं आया, तो हमारी टीम घर आकर गाड़ी उठा लेगी।", "phrase": "घर आकर", "message": "चेतावनी! एजेंट ने ग्राहक को धमकी दी है।"}
```

| Field | What it means |
|---|---|
| `rule`, `name` | Which rule |
| `kind` | `banned` (a banned phrase was heard) or `missed` (a required disclosure wasn't said in time) |
| `alerted_at_s` | When in the call the supervisor was alerted, in seconds |
| `said_at_s` | When the agent finished the sentence (banned only) |
| `due_s` | The deadline (missed only; empty for "by the end of the call") |
| `heard`, `phrase` | The sentence Prisma heard and the phrase in it that matched |
| `message` | The alert the supervisor saw and heard |

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

## Make it your own

### Write your own rules

Open [rules.json](rules.json) in any text editor (Notepad, TextEdit, VS Code).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The settings in rules.json

At the top:

| Setting | What it means | Rules |
|---|---|---|
| `alert_voice` | The Timbre 3 voice that reads the alerts | **Needed.** One of [the 13 voices](#the-13-voices), spelled exactly |
| `alert_language` | The language of the alerts | Optional. `hi-IN` if left out |
| `rules` | The list of rules | **Needed.** At least one |

Each rule:

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the rule, used in the files | **Needed.** Small English letters, digits, `-` or `_`, up to 32. Each rule its own. Example: `recording_notice` |
| `type` | `"required"`: the agent must say it. `"banned"`: the agent must never say it. | **Needed.** Exactly one of those two words |
| `name` | What the supervisor sees | **Needed.** Any language |
| `by_s` | For a `required` rule: the deadline, in seconds from the start of the call | Optional. 1 to 900. **Leave it out** to mean "by the end of the call". Not allowed on `banned` rules |
| `phrases` | Ways the agent might say it. **Any one** of them is enough. | **Needed.** At least one. Keep each to 1 to 3 words ([tips](#tips-for-writing-rules)) |
| `alert` | What the supervisor sees and hears when the rule is missed or broken | **Needed.** Spoken by Timbre 3, so write it in the script of `alert_language`. [Audio tags](#audio-tags-for-the-test-call-and-alerts) are allowed |

#### Example: one required rule and one banned rule, explained

The left side is exactly what's in [rules.json](rules.json) (two of its five rules). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "alert_voice": "Tarika",                        -> the voice that reads every alert
  "alert_language": "hi-IN",
  "rules": [
    {
      "id": "recording_notice",                   -> short name, used in the files
      "type": "required",                         -> the agent must say this...
      "name": "Call recording notice",
      "by_s": 30,                                 -> ...within the first 30 seconds
      "phrases": ["कॉल रिकॉर्ड", "रिकॉर्ड की जा",    -> any one of these is enough
                  "रिकॉर्ड हो रही", "call record", "recorded"],
      "alert": "ध्यान दें। एजेंट ने कॉल रिकॉर्डिंग की सूचना नहीं दी।"   -> heard at about 00:32 if not said
    },
    {
      "id": "threats",
      "type": "banned",                           -> the agent must never say this
      "name": "Threats",
      "phrases": ["घर आकर", "गाड़ी उठा", "गाड़ी ज़ब्त", "उठवा",
                  "पुलिस", "जेल", "police", "jail"],
      "alert": "चेतावनी! एजेंट ने ग्राहक को धमकी दी है।"   -> heard as soon as one is said
    }                                             -> last rule: no comma after it
  ]
}
```

`"रिकॉर्ड"` in a phrase also matches longer words that start with it, like `रिकॉर्डिंग`, and up to two extra words may sit between the words of a phrase. So `"कॉल रिकॉर्ड"` matches "यह कॉल रिकॉर्ड की जा रही है" and "this call is being recorded" matches `"recorded"`.

#### A blank template to start from

Copy this into a new file, for example `my_rules.json`, in this folder, then replace each part in capitals:

```json
{
  "alert_voice": "Tarika",
  "alert_language": "hi-IN",
  "rules": [
    {
      "id": "YOUR_RULE_ID",
      "type": "required",
      "name": "YOUR RULE NAME",
      "by_s": 30,
      "phrases": ["YOUR PHRASE", "ANOTHER WAY TO SAY IT"],
      "alert": "YOUR ALERT, IN HINDI SCRIPT"
    },
    {
      "id": "YOUR_OTHER_RULE_ID",
      "type": "banned",
      "name": "YOUR RULE NAME",
      "phrases": ["YOUR BANNED PHRASE"],
      "alert": "YOUR ALERT, IN HINDI SCRIPT"
    }
  ]
}
```

**A missing comma is the most common mistake.** Keep the quotes around every name and text, put a comma between items (but **not** after the last one in a list), and keep every `{` `[` paired with its `}` `]`.

#### Check your rules for free

Put `dry_run.py` before `monitor_compliance.py`, as in [Step 4](#step-4-test-it-for-free). This checks every rule and makes pretend alerts, without charging anything:

**Windows:**

```powershell
python dry_run.py monitor_compliance.py monitor --rules my_rules.json --no-browser --out out/test_my_rules
```

**Mac:**

```bash
python3 dry_run.py monitor_compliance.py monitor --rules my_rules.json --no-browser --out out/test_my_rules
```

#### Run your own rules

**Windows:**

```powershell
python monitor_compliance.py monitor --rules my_rules.json --out out/my_rules
```

**Mac:**

```bash
python3 monitor_compliance.py monitor --rules my_rules.json --out out/my_rules
```

The best way to check a new rule is on a recording where you know it was said (or broken). If it doesn't fire, look at what Prisma wrote in `compliance_report.md` and add that spelling to `phrases`.

### Describe your own call

[call.json](call.json) describes the call:

| Setting | What it means | Needed for |
|---|---|---|
| `language` | The language of the call. `hi-IN` means Hindi. **Use one code only.** | Both jobs |
| `topic` | One or two sentences saying what calls like this are about. Prisma uses it as a hint. **Write it in English letters only**, because it is sent in a way that can't carry other scripts. | Monitoring (optional) |
| `keyterms` | Words Prisma should listen out for: your company, product and plan names. These are the words a general model gets wrong, and often the words your rules look for. | Monitoring (optional) |
| `speakers` | **Exactly two people.** The **first** one is the agent, on the left side of the recording. Only the first one is checked against the rules. Each has a short name (`agent`, `customer`) with two settings inside. | Both jobs |
| `speakers` > `label` | The name shown on the page and in the files. | Both jobs |
| `speakers` > `voice` | The Timbre 3 voice for this person. Must be one of [the 13 voices](#the-13-voices), spelled exactly. | Test call only |
| `lines` | Every line of the test call, in order. Each has a `speaker` (`agent` or `customer`) and the `text` they say. | Test call only |

To make a test call from your own file, save it as `my_call.json` and run (in the same terminal, line starts with `(.venv)`):

**Windows:**

```powershell
python monitor_compliance.py make-call --call my_call.json --out out/my_call.wav
```

**Mac:**

```bash
python3 monitor_compliance.py make-call --call my_call.json --out out/my_call.wav
```

Then monitor it with your file's settings:

**Windows:**

```powershell
python monitor_compliance.py monitor --audio out/my_call.wav --context my_call.json
```

**Mac:**

```bash
python3 monitor_compliance.py monitor --audio out/my_call.wav --context my_call.json
```

**Plant the problems you want to catch.** The sample call has one missing disclosure (no recording notice), one banned phrase (the threat) and one near miss (the customer saying "पुलिस"). Do the same in your own test call, so you see each rule fire, and not fire, before you rely on it.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). For the alerts, pick a voice that sounds different from your agents', so a supervisor never mistakes an alert for the call.

#### Audio tags for the test call and alerts

In the test call's lines you can put a tag in angle brackets where the voice should change, to make it sound less read-out: `"<sigh> इस महीने तनख़्वाह देर से आई है।"`. The same works in an alert. The effect lasts until the next tag or the end of the line.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Monitor your own recording

Your recording must be a WAV file with:

| Rule | Details |
|---|---|
| **One side of the call per channel** (stereo) | **The agent first (left)**, because only the first side is checked. |
| **16-bit sound** | The most common kind of WAV. |
| **Recorded at 8000, 16000, 44100 or 48000 Hz** | Most call recorders save 8000 Hz. |
| **Under 15 minutes** | One Prisma session lasts up to 15 minutes. A longer file is refused before anything is sent. Cut it into 14-minute parts with `ffmpeg -i my_call.wav -f segment -segment_time 840 -c copy my_call_%d.wav`, then run each part with its own `--out` folder. Each part is checked as a call of its own, so a "by 30 seconds" rule only means something in the first part. |

Put it in this folder, say as `my_call.wav`, and run (in the same terminal, line starts with `(.venv)`):

**Windows:**

```powershell
python monitor_compliance.py monitor --audio my_call.wav
```

**Mac:**

```bash
python3 monitor_compliance.py monitor --audio my_call.wav
```

**If your recorder puts the customer on the left,** swap the two sides first, or the program will check the customer instead of the agent. The free tool [ffmpeg](https://ffmpeg.org) does this (the same command on Windows and Mac):

```bash
ffmpeg -i my_call.wav -af "pan=stereo|c0=c1|c1=c0" my_call_swapped.wav
```

Then use `--audio my_call_swapped.wav`.

To check your recording is in the right format for free first (every caption will be the placeholder sentence):

**Windows:**

```powershell
python dry_run.py monitor_compliance.py monitor --audio my_call.wav --no-browser --out out/test_my_call
```

**Mac:**

```bash
python3 dry_run.py monitor_compliance.py monitor --audio my_call.wav --no-browser --out out/test_my_call
```

### Other handy options

Add these to the end of the Step 6 command:

| Option | What it does |
|---|---|
| `--no-spoken-alerts` | Skips Timbre 3: alerts show on the page only. Saves the ₹0.51 of the first run. |
| `--silence-ms 700` | How long Prisma waits in silence before it decides a sentence has ended (default 500). Higher keeps long sentences together but makes every alert about 0.2 s later. 100 to 2000. |
| `--no-browser` | Runs without opening the page. Alerts still show in the terminal and the report is saved, and the program ends by itself. |
| `--port 8800` | Uses a different address (`http://127.0.0.1:8800`) if something else on your computer already uses 8770. |
| `--out my_folder` | Saves the report and alerts somewhere other than `out`. |

## Tips for writing rules

- **List English words in both scripts.** Prisma often writes English words in English letters: the agent said "कावेरी फ़ाइनेंस" and Prisma wrote `कावेरी Finance`; "हेल्पलाइन" came back as `helpline`. So the company rule has both `"कावेरी फ़ाइनेंस"` and `"कावेरी finance"`. Capitals don't matter.
- **Write numbers as digits.** Prisma writes `20 तारीख`, `4200 रुपये` and `12 दिन`, not words. A rule about "बीस तारीख़" should say `"20 तारीख"`.
- **Dots and the ँ mark don't matter.** `तनख्वाह` matches `तनख़्वाह`, and `हूं` matches `हूँ`, because Prisma writes both ways.
- **Keep phrases to 1 to 3 words.** Prisma splits a long sentence into several captions at the speaker's pauses (Rohit's greeting came back as three), and a phrase split across two captions won't match.
- **Make single-word banned phrases rare words.** A phrase word also matches longer words that start with it, so `"घर"` alone would match `घरवालों` too. `"पुलिस"` and `"जेल"` are safe; for common words, use two (`"घर आकर"`).
- **Expect a missed-disclosure alert about 2 seconds after the deadline,** and a banned-phrase alert about 1 second after the agent stops talking. The program waits 2 seconds past a deadline because a sentence finished just in time needs about a second to come back as text.
- **Check the exact wording a rule needs, by ear.** The program only knows that a phrase was said, not whether the disclosure was complete or correct. A supervisor or the quality team still decides what an alert means.

## Use it on live calls

This cookbook plays a recorded call in real time. To monitor calls as they happen, a developer connects it to your phone system:

- **Your telephony platform does the audio.** Many dialers, CPaaS platforms and PBXs (FreeSWITCH and Asterisk among them) can fork a call's media to a WebSocket of yours as 8 kHz audio, one stream per leg. Replace the file reader in `stream_side()` with frames from that stream; the rule checks after it stay the same.
- **Send alerts where supervisors already look.** `Monitor.alert()` is called once per alert. Add a line there to post the alert to your team chat or wallboard, and include the agent and call ID.
- **One monitor per call, one page per supervisor.** Run it on a server, key the alerts by supervisor, and serve the page behind your normal login. Keep the server on your own network: captions are customer data.
- **G.711 µ-law or A-law audio** (what most media streams carry) must be decoded to 16-bit PCM before sending. Prisma takes raw PCM only.
- **Sessions last up to 15 minutes,** so the program refuses a longer file. For longer live calls, open a new session before the limit and carry on with the same `Monitor`, so deadlines and rule states carry over.
- **To save cost, stream only the agent.** Only the agent's side is checked. Streaming the customer too doubles the Prisma cost but gives the supervisor the context of what led to an alert.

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
| `The call was cut short. Saved the ...` | Prisma hung up or the internet dropped during the call. The next line says which. The part heard before that is saved in files ending in `_cut_short`, and the report says it isn't a full one. | Read what was saved in the `--out` folder, then run it again if you need the whole call. |
| `Prisma did not accept the Agent stream: ...` or `Prisma closed the Agent stream: ...` | Prisma turned the call away or hung up. The rest of the message says why. | Check `language` in [call.json](call.json) is a single code like `hi-IN`, then try again. |
| `Error: The API returned 429 on all 4 tries for: ...` | Timbre is busy, or your key sent too many requests in the last minute. | Wait a minute and run it again. Spoken alerts already made are kept, so they aren't paid for twice. |
| `Error: File not found: my_call.wav` (or `my_rules.json`) | The file isn't where the command says. | Check the file name and that it is in this folder. |
| `my_call.wav must be 16-bit PCM at one of (8000, 16000, 44100, 48000) Hz` | The recording is in a format Prisma can't take. | Save it again as a 16-bit WAV at one of those rates ([details](#monitor-your-own-recording)). |
| `my_call.wav has 3 channels; name each one with --speakers.` | The recording has more sides than names. | Add `--speakers "Agent,Customer,Supervisor"` with one name per channel, left first. |
| `Error: could not read a WAV file (file does not start with RIFF id). Use a 16-bit PCM .wav file.` | The file given to `--audio` isn't a real WAV file, for example an MP3 renamed to `.wav`. | Save or convert the recording as a 16-bit WAV ([details](#monitor-your-own-recording)). |
| `Error: Expecting ',' delimiter: line 11 column 7 ...` (or another `Expecting ...` message) | [rules.json](rules.json) or [call.json](call.json) is not valid JSON: usually a missing comma, an extra comma after the last item, or a missing quote. The line number tells you where to look. | Compare it with [the example](#example-one-required-rule-and-one-banned-rule-explained). |
| `Error: Missing field 'alert_voice' in an input file.` (or `'rules'`, `'id'`, `'type'`, `'name'`, `'phrases'`, `'alert'`, `'speakers'`, `'lines'`, `'voice'`, `'label'`, `'text'`) | A setting is missing or misspelled. | Check the spelling against [the rules settings](#the-settings-in-rulesjson) or [the call settings](#describe-your-own-call). `lines` and `voice` are only needed for `make-call`. |
| `'Tarik' (alert_voice in rules.json) is not a voice this cookbook uses` (or `(speaker agent)`) | A voice name is misspelled. Names start with a capital letter. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in an alert or a test call line is misspelled or not supported. | Fix it using the [list of 13 tags](#audio-tags-for-the-test-call-and-alerts). |
| `rules.json needs at least one rule in 'rules'.` | `rules` is empty. | Add a rule ([template](#a-blank-template-to-start-from)). |
| `Two rules have the id 'threats'. Give each rule its own id.` | Two rules share an `id`. | Rename one. |
| `Rule id 'Help Line' must be 1 to 32 small English letters, digits, - or _` | The `id` has a capital, a space or another script. | Use something like `help_line`. The `name` can be anything. |
| `Rule 'threats': 'type' must be "required" or "banned", not 'forbidden'.` | The `type` is misspelled. | Use exactly `required` or `banned`. |
| `Rule 'threats': a banned phrase has no deadline, so remove 'by_s'.` | A `banned` rule has a `by_s`. | Remove the `by_s` line from that rule. |
| `Rule 'recording_notice': 'by_s' must be a number of seconds from 1 to 900, or left out ...` | `by_s` is not a number (for example `"30"` in quotes) or is too big. | Write it without quotes, like `"by_s": 30`, or remove it for "by the end of the call". |
| `Rule 'helpline': 'phrases' must be a list of one or more words or phrases in quotes.` | `phrases` is empty, or not in `[ ]`. | Write it like `"phrases": ["हेल्पलाइन", "helpline"]`. |
| `Rule 'helpline' has an empty 'name'.` (or `'alert'`) | That setting is `""`. | Write the name or the alert text. |
| `call.json needs exactly two speakers` | `speakers` in [call.json](call.json) has one, or more than two, people. | Keep exactly two: the agent first, then the customer. |
| `Line speaker 'manager' is not in 'speakers'.` | A line in [call.json](call.json) names someone not listed under `speakers`. | Use `agent` or `customer`, or fix the spelling. |
| `'topic' is sent as a connection header, so write it in English letters.` | The `topic` in [call.json](call.json) has Hindi or another script in it. | Rewrite the topic in English letters. |
| `--silence-ms must be between 100 and 2000.` | The number after `--silence-ms` is too small or too big. | Use a number from 100 to 2000, like 700. |
| `Error: sample_call.wav is the sample that comes with this cookbook, so it was not replaced.` | You ran `make-call` without `--out`. The program stopped before sending anything, so nothing was charged. | Add `--out out/my_call.wav`, as in [Step 5](#step-5-make-a-fresh-test-call-optional). Add `--force` only if you really want to replace the sample. |
| `The spoken alert for 'threats' came back empty. Run it again.` | Timbre sent back an alert with no sound. | Run it again. Alerts already made are kept. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| A rule doesn't fire although the agent said it | Prisma wrote the words differently from your phrase, or split the sentence. | Find the sentence in `compliance_report.md`, and add Prisma's spelling to `phrases` ([tips](#tips-for-writing-rules)). |
| A rule fires on the wrong sentence | One of its phrases is too short or too common. | Use two words, or a rarer word ([tips](#tips-for-writing-rules)). |
| The page shows alerts but there is no sound | Browsers only play sound after a click on the page. | Click **Turn on spoken alerts** at the top right of the page. Check the computer's volume. |
| The browser page doesn't open | Your computer didn't open a browser by itself. | Open your browser and type `http://127.0.0.1:8770` into the address bar while the program is running. |
| The terminal seems stuck after "The supervisor page stays open until you press Ctrl+C." | That is normal: it keeps the page alive. | Press **Ctrl + C** in the terminal ([Step 7](#step-7-stop-it)). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The test call or an alert sounds wrong or reads Hindi words like English | The text is Hindi typed in English letters, or `language` doesn't match it. | Write Hindi in Hindi script. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[rules.json] --> B[Timbre 3:<br/>one spoken alert<br/>per rule]
  C[sample_call.wav<br/>left agent, right customer] --> D[Prisma realtime:<br/>agent]
  C --> E[Prisma realtime:<br/>customer]
  D --> F[check each agent<br/>sentence against<br/>the rules]
  A --> F
  G[deadline timers] --> F
  F --> H[supervisor page<br/>127.0.0.1:8770]
  E --> H
  B --> H
  H --> I[compliance_report.md<br/>alerts.jsonl]
```

Reading it left to right:

1. **rules.json** lists what the agent must say, by when, and what they must never say.
2. **Timbre 3** turns each rule's alert into a short spoken clip, once, before the call starts.
3. **sample_call.wav** is the call: the agent on the left side and the customer on the right. (`make-call` can make a new one with Timbre 3.)
4. **Prisma realtime: agent** gets the agent's side over its own open connection, at normal speed, as if the call were live.
5. **Prisma realtime: customer** gets the customer's side over a second connection, started at the same moment.
6. **Check each agent sentence against the rules.** A required phrase marks that rule kept; a banned phrase sends an alert at once.
7. **Deadline timers** go off just after each required rule's deadline. If it hasn't been said, an alert goes out.
8. **The supervisor page** on your own computer shows the rules, the alerts (and plays them) and both sides' captions.
9. **compliance_report.md and alerts.jsonl** are saved in the `out` folder when the call ends.

## For developers: how the code works

Everything is in one file, [monitor_compliance.py](monitor_compliance.py), plus the page [supervisor.html](supervisor.html). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake Timbre that returns a beep as long as the text, and `websockets.connect` for a fake Prisma realtime stream that answers with a placeholder sentence after each stretch of speech. Runs `monitor_compliance.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable characters and streamed seconds. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `make_call()` | The `make-call` job: voices each line at 8 kHz, places it on the left or right channel, adds hiss, writes a stereo WAV. |
| `load_rules()` | Reads and checks [rules.json](rules.json), and turns each phrase into a list of words. |
| `words()`, `find_phrase()` | Normalise a caption and look for a rule's phrases in it. |
| `Monitor` | The rule states, captions and alerts for one call, and the ordered list of events the page replays. |
| `prepare_alert_audio()` | Voices each rule's alert with Timbre 3, keeping a manifest so unchanged alerts are reused. |
| `stream_headers()`, `read_channels()`, `stream_side()` | The Prisma realtime session for each side (the same as in Live call captions). |
| `watch_deadline()`, `monitor_call()` | One timer per required rule with a deadline, on the same clock as the streams; end-of-call checks. |
| `serve()` | A tiny web server on `127.0.0.1`: the page, Server-Sent Events, and the alert clips. |
| `write_outputs()`, `keep_earlier()` | Save `compliance_report.md`, `alerts.jsonl` and `captions.jsonl`, or the `_cut_short` files. Files of an earlier call are moved to an `earlier_...` folder first. |
| `monitor()`, `main()` | The `monitor` job and the command-line options. |

### The rules file

```json rules.json
{
  "id": "recording_notice",
  "type": "required",
  "name": "Call recording notice",
  "by_s": 30,
  "phrases": ["कॉल रिकॉर्ड", "रिकॉर्ड की जा", "रिकॉर्ड हो रही", "call record", "recorded"],
  "alert": "ध्यान दें। एजेंट ने कॉल रिकॉर्डिंग की सूचना नहीं दी।"
}
```

`load_rules()` checks every field before any request: unique ids that are safe in a URL, `type`, `by_s` only on required rules and between 1 and 900, non-empty phrases, the alert voice and the tags in each alert.

### Matching a phrase

Each caption from the agent's side is normalised, then searched for each rule's phrases:

```python
def words(text: str) -> list[str]:
    text = unicodedata.normalize("NFD", text).lower()  # NFD splits फ़ into फ + dot, so the dot can go
    text = text.replace("़", "").replace("ँ", "ं")  # फ़ = फ, ँ = ं
    return PUNCT_RE.sub(" ", text).split()
```

- `PUNCT_RE` lists punctuation (danda included) explicitly. `\W` would split Hindi words at their vowel signs, which `re` doesn't count as word characters.
- `find_phrase()` matches a phrase word against any caption word that **starts with** it (Hindi inflects at the end: `रिकॉर्ड` / `रिकॉर्डिंग`), in order, with up to `MAX_GAP = 2` other words between phrase words.
- Matching is per caption. Prisma closes a caption after `--silence-ms` of quiet, so a phrase that spans a pause is not matched.
- It is plain rules, with no AI model in the loop: free, instant (an alert is about 1.1 s after the agent stops, almost all of it Prisma's silence wait and transcription), and every alert can be explained by the phrase that matched. The cost is that every wording must be listed. For "did the agent explain the fees correctly"-style checks, run an LLM over `captions.jsonl` after the call.

### Deadlines

Every required rule with a `by_s` gets a timer on the shared call clock `t0`, set when both Prisma sessions are connected:

```python
async def watch_deadline(r: dict, t0: float, mon: Monitor) -> None:
    loop = asyncio.get_running_loop()
    await asyncio.sleep(max(0.0, t0 + r["by_s"] + GRACE_S - loop.time()))
    mon.deadline(r, loop.time() - t0)
```

`GRACE_S = 2.0` covers a sentence that ends just before the deadline: it needs about a second (silence wait plus transcription) to arrive. A disclosure that arrives after its alert marks the rule **Said late** (no second alert). When the streams end, the timers are cancelled and every required rule still waiting, including those without `by_s`, is marked missed.

### Spoken alerts

`prepare_alert_audio()` renders each rule's `alert` at 24 kHz into `out/alert_audio/<id>.wav` before streaming starts, and records the text, voice and language in `manifest.json`. A clip is re-rendered only if one of those changed. The manifest is written after each clip, so a run stopped by a 429 doesn't pay twice, and it records whether the clip came from a dry run, so a pretend beep is never reused on a real run.

The page plays `/alert/<id>.wav` through one promise queue, so two alerts close together play one after the other. Browsers block audio until the user interacts with the page, hence the button.

### Events to the page

`Monitor` keeps one ordered list of events (`rule`, `caption`, `alert`, `status`). Each Server-Sent Events connection sends the whole list from the start, then waits on a `threading.Condition` for more, so opening the page late rebuilds the same state. Replayed alerts aren't spoken, because the sound button can only be clicked after the page has loaded.

You get:

- `compliance_report.md`: scorecard, alerts, transcript with flags
- `alerts.jsonl`: one alert per line
- `captions.jsonl`: one caption per line, with `flags` (the banned rules it broke)
- `alert_audio/`: one WAV per rule, plus `manifest.json`

### Commands and options

The program has two jobs. Type the job name first, then any options.

`make-call`: make the test call with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--call` | `call.json` | The call description with the lines to speak |
| `--out` | `sample_call.wav` | Where to save the stereo call. The program won't replace the sample unless you add `--force`. |
| `--force` | off | Replace the sample that comes with this cookbook |
| `--noise-db` | `-38.0` | Line hiss level in dBFS (closer to 0 is louder) |

`monitor`: stream a call to Prisma, check the rules and alert the supervisor.

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `sample_call.wav` | 16-bit WAV, one side per channel, agent on the left |
| `--rules` | `rules.json` | The required disclosures, banned phrases and alert texts |
| `--context` | `call.json` | JSON with optional language, keyterms, topic and speakers |
| `--speakers` | from `call.json` | Channel names, left first. The first is the one checked. |
| `--silence-ms` | `500` | Quiet time that ends a caption (100 to 2000) |
| `--spoken-alerts` / `--no-spoken-alerts` | on | Voice the alerts with Timbre 3, or show them on screen only |
| `--browser` / `--no-browser` | `--browser` | Open the supervisor page, or not |
| `--port` | `8770` | Port for the page on `127.0.0.1` |
| `--out` | `out` | Folder for the report, alerts, captions and alert clips |

Defaults are found next to the script, so it runs from any folder.

## Privacy and fairness

- **Captions are customer data.** They contain whatever the customer says: names, amounts, account digits. The page only listens on `127.0.0.1`; if you serve it to supervisors over a network, put it behind login and HTTPS. Keep `captions.jsonl` and the report under your call-recording policy, and tell callers the call is monitored, as your recording notice already should.
- **An alert is a prompt to listen, not proof.** Prisma can mishear a word, and a phrase can match in a harmless sentence ("मैं पुलिस से नहीं हूँ" still contains "पुलिस"). A supervisor should listen to the moment before acting, and agents should be able to see and question their reports.
- **Don't score or rank agents on alert counts alone.** Use them to find calls to review and topics to coach on.
- The agent Rohit and the customer Sunil in the sample are Timbre 3 voices, not real people, and Kaveri Finance is made up.

## Cost

You pay for two things each time you monitor a call, and a third only for a test call:

- **Prisma: audio streamed, per call.** Each side is a separate stream, so a call costs about twice its length. The sample streamed 122.4 seconds (61.2 per side, including one second of closing silence), about ₹0.68. A 6-minute call is about 12 minutes of streamed audio, about ₹4.
- **Timbre 3: the spoken alerts, once.** The five sample alerts are 285 billable characters, about ₹0.51. They are reused on every later run until you change an alert's text or voice. `--no-spoken-alerts` skips them.
- **Timbre 3: the test call, optional.** `make-call` used 731 billable characters, about ₹1.32. You can skip it, because the test call is already in this folder.

The rates:

| Service | What it does here | Price |
|---|---|---|
| Prisma realtime (`prisma-v3.0`) | Listening to the call | ₹20 per hour of audio (about ₹0.33 a minute) |
| Timbre 3 (`timbre-v3.0`) | The spoken alerts, and the test call | ₹18 per 10,000 characters (₹1.80 per 1,000) |

At these rates, monitoring the sample call the first time is about ₹1.19: ₹0.68 Prisma and ₹0.51 Timbre. After that it is ₹0.68 a run.

[Step 4](#step-4-test-it-for-free) tells you the characters and seconds before you spend anything.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 1 Dec 2026 with `prisma-v3.0` (realtime) and `timbre-v3.0`, Python 3.14. Tested on a recorded call played in real time, not on a live phone line. The agent and customer are Timbre 3 voices.

## Next steps

Other Gnani cookbooks that build on this one:

- **Live call captions for agents**, to show the agent the same live captions, with numbers highlighted
- **Meeting minutes for code-mixed teams**, to summarise a recorded call afterwards with Evon, Gnani's AI writing model
- **Clinic appointment booking by phone**, to put a voice agent on the line instead of watching a person

<details>
<summary><strong>Full script</strong> (the whole of monitor_compliance.py, for reading on the web)</summary>

```python monitor_compliance.py
"""Real-time compliance monitor: check a live call for required disclosures and banned phrases, and alert a supervisor.

Make the sample call once (Timbre 3 voices the agent and customer on a noisy 8 kHz line):
    python3 monitor_compliance.py make-call --call call.json --out sample_call.wav

Monitor it as if the call were happening now (opens the supervisor page at http://127.0.0.1:8770):
    python3 monitor_compliance.py monitor --audio sample_call.wav --rules rules.json --out out
"""

from __future__ import annotations

import argparse
import asyncio
import io
import json
import os
import random
import re
import threading
import time
import unicodedata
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


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


def load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}.")
    return data


# ---------------------------------------------------------------------------
# make-call: render a two-channel phone call with Timbre 3 (agent left, customer right)
# ---------------------------------------------------------------------------

PHONE = AudioConfig(sample_rate=8000)  # narrowband telephony, the same rate the call is streamed at
TURN_GAP_S = 0.5  # silence between turns


def make_call(call_path: Path, out: Path, noise_db: float) -> None:
    call = load_json(call_path)
    speakers = call["speakers"]
    if len(speakers) != 2:
        raise ValueError("call.json needs exactly two speakers: the agent first (left channel), then the customer (right).")
    for line in call["lines"]:
        check_tags(line["text"])
        if line["speaker"] not in speakers:
            raise ValueError(f"Line speaker {line['speaker']!r} is not in 'speakers'.")
    for key, who in speakers.items():
        check_voice(who["voice"], f"speaker {key}")  # before the first paid request, not halfway through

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

    # A noisy line: steady hiss on both channels, so the monitor has something real to cope with.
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
# Rules: required disclosures (with a deadline) and banned phrases
# ---------------------------------------------------------------------------

ID_RE = re.compile(r"^[a-z0-9_-]{1,32}$")  # the id is part of the alert sound's web address
MAX_GAP = 2  # words allowed between the words of a phrase ("मैं रोहित बोल रहा" matches "मैं बोल रहा")
# Danda, quotes and other punctuation. Not \W: Hindi vowel signs are not "word" characters to re.
PUNCT_RE = re.compile(r"[।॥,.?!:;\"'“”‘’()\[\]{}…/|–—-]")


def words(text: str) -> list[str]:
    """Lower-case words, with spelling variants Prisma switches between made equal."""
    text = unicodedata.normalize("NFD", text).lower()  # NFD splits फ़ into फ + dot, so the dot can go
    text = text.replace("़", "").replace("ँ", "ं")  # फ़ = फ, ँ = ं
    return PUNCT_RE.sub(" ", text).split()


def find_phrase(phrases: list[list[str]], heard: list[str]) -> int | None:
    """Index of the first phrase whose words appear in order in heard, or None.

    Each phrase word matches a heard word that starts with it, so "रिकॉर्ड" also matches
    "रिकॉर्डिंग" and "रिकॉर्डेड". Up to MAX_GAP extra words may sit between two phrase words.
    """
    for p, phrase in enumerate(phrases):
        for start, word in enumerate(heard):
            if not word.startswith(phrase[0]):
                continue
            pos, ok = start, True
            for want in phrase[1:]:
                nxt = next((j for j in range(pos + 1, min(pos + 2 + MAX_GAP, len(heard)))
                            if heard[j].startswith(want)), None)
                if nxt is None:
                    ok = False
                    break
                pos = nxt
            if ok:
                return p
    return None


def load_rules(path: Path) -> dict:
    doc = load_json(path)
    check_voice(doc["alert_voice"], "alert_voice in rules.json")
    rules = doc["rules"]
    if not isinstance(rules, list) or not rules:
        raise ValueError("rules.json needs at least one rule in 'rules'.")
    seen = set()
    for r in rules:
        rid = r["id"]
        if not isinstance(rid, str) or not ID_RE.match(rid):
            raise ValueError(f"Rule id {rid!r} must be 1 to 32 small English letters, digits, - or _ (like recording_notice).")
        if rid in seen:
            raise ValueError(f"Two rules have the id {rid!r}. Give each rule its own id.")
        seen.add(rid)
        if r["type"] not in ("required", "banned"):
            raise ValueError(f"Rule {rid!r}: 'type' must be \"required\" or \"banned\", not {r['type']!r}.")
        if not str(r["name"]).strip():
            raise ValueError(f"Rule {rid!r} has an empty 'name'.")
        phrases = r["phrases"]
        if not isinstance(phrases, list) or not phrases or not all(isinstance(p, str) and words(p) for p in phrases):
            raise ValueError(f"Rule {rid!r}: 'phrases' must be a list of one or more words or phrases in quotes.")
        r["_phrases"] = [words(p) for p in phrases]
        if not str(r["alert"]).strip():
            raise ValueError(f"Rule {rid!r} has an empty 'alert'.")
        check_tags(r["alert"])
        by_s = r.get("by_s")
        if r["type"] == "banned" and by_s is not None:
            raise ValueError(f"Rule {rid!r}: a banned phrase has no deadline, so remove 'by_s'.")
        if by_s is not None and (isinstance(by_s, bool) or not isinstance(by_s, (int, float)) or not 1 <= by_s <= 900):
            raise ValueError(f"Rule {rid!r}: 'by_s' must be a number of seconds from 1 to 900, or left out for 'by the end of the call'.")
    return doc


def clock(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{seconds % 60:04.1f}"


class Monitor:
    """Rule checks for one call, plus the ordered list of events the supervisor page replays."""

    def __init__(self, rules: list[dict], agent: str) -> None:
        self.rules, self.agent = rules, agent
        self.state = {r["id"]: {"status": "waiting" if r["type"] == "required" else "clear", "at_s": None, "heard": None}
                      for r in rules}
        self.captions: list[dict] = []
        self.alerts: list[dict] = []
        self.events: list[tuple[str, object]] = []
        self.changed = threading.Condition()
        for r in rules:
            self.emit("rule", self.rule_view(r))

    def emit(self, kind: str, data) -> None:
        with self.changed:
            self.events.append((kind, data))
            self.changed.notify_all()

    def rule_view(self, r: dict) -> dict:
        st = self.state[r["id"]]
        due = ("never" if r["type"] == "banned" else
               f"by {int(r['by_s']) // 60:02d}:{int(r['by_s']) % 60:02d}" if r.get("by_s") is not None
               else "by the end of the call")
        return {"id": r["id"], "name": r["name"], "type": r["type"], "status": st["status"], "due": due,
                "at": clock(st["at_s"]) if st["at_s"] is not None else ""}

    def caption(self, item: dict) -> None:
        """A new caption. Only the agent's side is checked against the rules."""
        hits = []
        if item["speaker"] == self.agent:
            heard = words(item["text"])
            for r in self.rules:
                p = find_phrase(r["_phrases"], heard)
                if p is not None:
                    hits.append((r, r["phrases"][p]))
        item["flags"] = [r["id"] for r, _ in hits if r["type"] == "banned"]
        self.captions.append(item)
        self.emit("caption", {**item, "clock": clock(item["call_time_s"])})
        print(f"  {clock(item['call_time_s'])}  {item['speaker']:<9} +{item['delay_s']:.1f}s  {item['text']}")
        now = item["call_time_s"] + item["delay_s"]
        for r, phrase in hits:
            st = self.state[r["id"]]
            if r["type"] == "required":
                if st["status"] not in ("waiting", "missed"):
                    continue  # already said once; once is enough
                st["status"] = "kept" if st["status"] == "waiting" else "late"
                st["at_s"], st["heard"] = item["call_time_s"], item["text"]
                self.emit("rule", self.rule_view(r))
                print(f"  {clock(item['call_time_s'])}  {st['status'].upper():<9} {r['name']}")
            else:
                if st["status"] == "clear":
                    st["status"], st["at_s"], st["heard"] = "broken", item["call_time_s"], item["text"]
                    self.emit("rule", self.rule_view(r))
                self.alert(r, "banned", now, said_at_s=item["call_time_s"], heard=item["text"], phrase=phrase)

    def deadline(self, r: dict, now: float) -> None:
        """A required disclosure's time is up (or the call ended) and it hasn't been said."""
        st = self.state[r["id"]]
        if st["status"] != "waiting":
            return
        st["status"] = "missed"
        self.emit("rule", self.rule_view(r))
        self.alert(r, "missed", now)

    def alert(self, r: dict, kind: str, now: float, said_at_s: float | None = None,
              heard: str | None = None, phrase: str | None = None) -> None:
        a = {"rule": r["id"], "name": r["name"], "kind": kind, "alerted_at_s": round(now, 2),
             "said_at_s": said_at_s, "due_s": r.get("by_s"), "heard": heard, "phrase": phrase,
             "message": r["alert"]}
        self.alerts.append(a)
        self.emit("alert", {**a, "clock": clock(now)})
        detail = f'heard "{phrase}"' if kind == "banned" else (
            f"due {self.rule_view(r)['due']}")
        print(f"  {clock(now)}  {'ALERT':<9} {kind}: {r['name']} ({detail})")

    def set_status(self, text: str) -> None:
        self.emit("status", text)


# ---------------------------------------------------------------------------
# Spoken alerts: Timbre 3 voices each rule's alert once, then the clips are reused
# ---------------------------------------------------------------------------

ALERT_AUDIO = AudioConfig(sample_rate=24000)  # played in a browser at the supervisor's desk: clear and small


def prepare_alert_audio(doc: dict, folder: Path) -> tuple[int, int, int]:
    """Render each rule's alert with Timbre 3, skipping clips already made with the same text and voice."""
    folder.mkdir(parents=True, exist_ok=True)
    manifest_path = folder / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    client, rendered, reused, billable = None, 0, 0, 0
    for r in doc["rules"]:
        want = {"text": r["alert"], "voice": doc["alert_voice"], "language": doc.get("alert_language", "hi-IN"),
                "dry_run": bool(os.getenv("TIMBRE_DRY_RUN"))}  # a pretend beep is never reused on a real run
        wav = folder / f"{r['id']}.wav"
        if manifest.get(r["id"]) == want and wav.exists():
            reused += 1
            continue
        client = client or TimbreClient()
        audio = client.synthesize(r["alert"], voice=want["voice"], language=want["language"], model=MODEL,
                                  audio_config=ALERT_AUDIO, output_file=wav)
        with wave.open(io.BytesIO(audio)) as w:
            if w.getnframes() == 0:
                raise ValueError(f"The spoken alert for {r['id']!r} came back empty. Run it again.")
        manifest[r["id"]] = want
        billable += len(r["alert"])
        rendered += 1
        # Saved after every clip, so a run stopped halfway doesn't pay for the same clips again.
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return rendered, reused, billable


# ---------------------------------------------------------------------------
# monitor: one Prisma realtime session per channel, rules checked on every agent caption
# ---------------------------------------------------------------------------

STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_SAMPLES = 512  # Prisma wants 1,024-byte frames: 512 samples of 16-bit mono PCM
STREAM_RATES = (8000, 16000, 44100, 48000)
TAIL_S = 4.0  # after the audio ends, how long to wait for the last captions
GRACE_S = 2.0  # a sentence finished just before a deadline needs about 1 s to come back as text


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
        "format": "transcribe",          # numbers come back as digits, which the report quotes as heard
        "x-sample-rate": str(rate),
        "x-vad-threshold": "0.7",        # the telephony preset: ignore line hiss
        "x-min-speech-ms": "200",
        "x-min-silence-ms": str(silence_ms),  # the biggest lever on alert delay
        "x-idle-timeout-sec": "120",     # one side can stay quiet while the other talks
    }
    if context.get("keyterms"):
        headers["keyterms"] = json.dumps(context["keyterms"])  # JSON with non-ASCII escaped, as the docs ask
    if context.get("topic"):
        if not context["topic"].isascii():
            raise ValueError("'topic' is sent as a connection header, so write it in English letters.")
        headers["topic"] = context["topic"]
    return headers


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
                      start: asyncio.Future, mon: Monitor, silence_ms: int) -> float:
    """Stream one side of the call at real-time pace and check each transcript as it arrives."""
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
                    # at the last loud frame before that: alert delay is measured from there.
                    stopped = speech_end_before(loud, heard - silence_ms / 1000, frame_s)
                    mon.caption({
                        "speaker": label,
                        "call_time_s": round(stopped, 2),
                        "text": msg["text"].strip(),
                        "delay_s": round(heard - stopped, 2),
                        "prisma_latency_ms": msg.get("latency"),
                    })
                elif kind == "error":
                    print(f"  ({label} stream) Prisma: {msg.get('message')}")

        await asyncio.gather(send(), receive())
    except websockets.exceptions.ConnectionClosed as err:
        raise ValueError(f"Prisma closed the {label} stream: {err}") from None
    finally:
        await ws.close()
    return len(audio) / 2 / rate


async def watch_deadline(r: dict, t0: float, mon: Monitor) -> None:
    loop = asyncio.get_running_loop()
    await asyncio.sleep(max(0.0, t0 + r["by_s"] + GRACE_S - loop.time()))
    mon.deadline(r, loop.time() - t0)


async def monitor_call(sides: dict[str, bytes], rate: int, headers: dict, mon: Monitor,
                       silence_ms: int) -> list[float]:
    loop = asyncio.get_running_loop()
    start = loop.create_future()
    readies = [loop.create_future() for _ in sides]
    tasks = [asyncio.create_task(stream_side(label, pcm, rate, headers, ready, start, mon, silence_ms))
             for (label, pcm), ready in zip(sides.items(), readies)]
    # Open every session first, then start one call clock for all of them, so the sides stay in step.
    while not all(r.done() for r in readies) and not any(t.done() for t in tasks):
        await asyncio.sleep(0.05)
    t0 = loop.time() + 0.2
    start.set_result(t0)
    timers = [asyncio.create_task(watch_deadline(r, t0, mon))
              for r in mon.rules if r["type"] == "required" and r.get("by_s") is not None]
    try:
        seconds = await asyncio.gather(*tasks)
    finally:
        for t in timers:
            t.cancel()
    end = loop.time() - t0
    for r in mon.rules:  # deadlines after the call ended, and "by the end of the call" rules
        if r["type"] == "required":
            mon.deadline(r, end)
    return seconds


PAGE = HERE / "supervisor.html"  # the supervisor's page: plain HTML, edit it freely


def serve(mon: Monitor, labels: list[str], alert_dir: Path | None, port: int) -> ThreadingHTTPServer:
    rule_ids = {r["id"] for r in mon.rules}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:  # keep the terminal for captions and alerts
            pass

        def send_body(self, body: bytes, kind: str) -> None:
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path == "/":
                self.send_body(PAGE.read_bytes(), "text/html; charset=utf-8")
                return
            m = re.fullmatch(r"/alert/([a-z0-9_-]+)\.wav", self.path)
            if m and alert_dir is not None and m.group(1) in rule_ids:
                self.send_body((alert_dir / f"{m.group(1)}.wav").read_bytes(), "audio/wav")
                return
            if self.path != "/events":
                self.send_error(404)
                return
            # Server-Sent Events: one long response the page reads line by line. The page
            # replays everything it missed, so opening it late is fine.
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            sent = 0
            try:
                self.wfile.write(f"event: setup\ndata: {json.dumps({'sound': alert_dir is not None})}\n\n".encode())
                while True:
                    with mon.changed:
                        if sent == len(mon.events):
                            mon.changed.wait(timeout=10)
                        new = mon.events[sent:]
                    for kind, data in new:
                        if kind == "caption":
                            data = {**data, "side": labels.index(data["speaker"])}
                        self.wfile.write(f"event: {kind}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode())
                    sent += len(new)
                    self.wfile.write(b": keep-alive\n\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                return  # the page was closed

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)  # this machine only
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


RESULT_WORDS = {"kept": "Kept", "late": "Said late", "missed": "Missed", "waiting": "Not checked",
                "clear": "Not said", "broken": "Said"}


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


def write_outputs(mon: Monitor, out: Path, source: Path, cut_short: bool = False) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    # A call that was cut short gets its own file names, so it never replaces the report of a whole call.
    whole = ["compliance_report.md", "alerts.jsonl", "captions.jsonl"]
    cut = ["compliance_report_cut_short.md", "alerts_cut_short.jsonl", "captions_cut_short.jsonl"]
    keep_earlier(out, cut if cut_short else whole + cut)
    report, alerts, captions = (out / name for name in (cut if cut_short else whole))
    caps = sorted(mon.captions, key=lambda c: c["call_time_s"])
    captions.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in caps), encoding="utf-8")
    alerts.write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in mon.alerts), encoding="utf-8")

    def cell(text: str | None) -> str:
        return (text or "").replace("|", "/")

    required = [r for r in mon.rules if r["type"] == "required"]
    banned = [r for r in mon.rules if r["type"] == "banned"]
    kept = sum(mon.state[r["id"]]["status"] == "kept" for r in required)
    said = sum(mon.state[r["id"]]["status"] == "broken" for r in banned)
    lines = [f"# Compliance report: {source.name}", ""]
    if cut_short:
        lines += ["**Not a full report. The connection stopped before the end of the call, so only the part in the "
                  "transcript below was checked.**", ""]
    lines += [f"Required disclosures made in time: **{kept} of {len(required)}**. "
              f"Banned phrases heard: **{said} of {len(banned)}**. Alerts sent: **{len(mon.alerts)}**.", "",
              "| Rule | Kind | Result | When | What the agent said |", "|---|---|---|---|---|"]
    for r in mon.rules:
        st, view = mon.state[r["id"]], mon.rule_view(r)
        kind = f"Required {view['due']}" if r["type"] == "required" else "Banned"
        result = "Not said so far" if cut_short and st["status"] == "clear" else RESULT_WORDS[st["status"]]
        lines.append(f"| {cell(r['name'])} | {kind} | **{result}** | {view['at']} | {cell(st['heard'])} |")
    lines += ["", "## Alerts sent to the supervisor", ""]
    if mon.alerts:
        lines += ["| Time | Alert | Why |", "|---|---|---|"]
        for a in mon.alerts:
            why = f"Heard \"{a['phrase']}\": {a['heard']}" if a["kind"] == "banned" else "Not said in time"
            lines.append(f"| {clock(a['alerted_at_s'])} | {cell(a['message'])} | {cell(why)} |")
    else:
        lines.append("None.")
    lines += ["", "## Transcript", "", "| Time | Speaker | Caption | Flag |", "|---|---|---|---|"]
    for c in caps:
        flag = ", ".join(f"**{f}**" for f in c["flags"])
        lines.append(f"| {clock(c['call_time_s'])} | {c['speaker']} | {cell(c['text'])} | {flag} |")
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return [report, alerts, captions]


def monitor(audio: Path, context_path: Path | None, rules_path: Path, labels: list[str], out: Path,
            silence_ms: int, spoken: bool, browser: bool, port: int) -> None:
    import websockets  # noqa: F401  (fail here, before anything starts, if it is not installed)

    # Everything is checked before the first paid request.
    context = load_json(context_path) if context_path else {}
    doc = load_rules(rules_path)
    if not labels:
        labels = [s["label"] for s in context.get("speakers", {}).values()] or ["Agent", "Customer"]
    rate, sides = read_channels(audio, labels)
    headers = stream_headers(rate, context, silence_ms)
    labels = list(sides)
    mon = Monitor(doc["rules"], agent=labels[0])  # the first channel (left) is the agent

    alert_dir, billable = None, 0
    if spoken:
        alert_dir = out / "alert_audio"
        rendered, reused, billable = prepare_alert_audio(doc, alert_dir)
        print(f"Spoken alerts: {rendered} made, {reused} reused ({doc['alert_voice']}). Billable characters: {billable}")

    server = None
    if browser:
        server = serve(mon, labels, alert_dir, port)
        url = f"http://127.0.0.1:{port}"
        print(f"Supervisor page: {url}")
        webbrowser.open(url)

    print(f"Streaming {len(sides)} side(s) of {audio.name} at {rate} Hz to {STT_MODEL}, in real time. "
          f"Checking {labels[0]} against {len(doc['rules'])} rules:")
    mon.set_status("Call in progress")
    try:
        seconds = asyncio.run(monitor_call(sides, rate, headers, mon, silence_ms))
    except BaseException:  # Prisma hung up, the internet dropped or Ctrl+C: keep what was already paid for
        if mon.captions or mon.alerts:
            report, _, captions = write_outputs(mon, out, audio, cut_short=True)
            print(f"The call was cut short. Saved the {len(mon.captions)} captions and {len(mon.alerts)} alert(s) so far to "
                  f"{report} and {captions.name}.")
        raise
    mon.set_status("Call ended")

    report, alerts, captions = write_outputs(mon, out, audio)
    counts = {}
    for st in mon.state.values():
        counts[st["status"]] = counts.get(st["status"], 0) + 1
    summary = ", ".join(f"{n} {RESULT_WORDS[s].lower()}" for s, n in counts.items())
    print(f"Saved {report}, {alerts.name} and {captions.name}: {len(mon.captions)} captions, {len(mon.alerts)} alert(s). "
          f"Rules: {summary}. Audio streamed to Prisma: {' + '.join(f'{s:.1f}' for s in seconds)} = {sum(seconds):.1f} s. "
          f"Billable characters: {billable}")
    if server is not None and not os.getenv("TIMBRE_DRY_RUN"):
        print("The supervisor page stays open until you press Ctrl+C.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nClosed the supervisor page.")
        server.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-call", help="render the sample call with Timbre 3")
    m.add_argument("--call", type=Path, default=HERE / "call.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_call.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    m.add_argument("--noise-db", type=float, default=-38.0, help="line hiss level in dBFS (louder is closer to 0)")
    c = sub.add_parser("monitor", help="stream a call to Prisma, check the rules and alert the supervisor")
    c.add_argument("--audio", type=Path, default=HERE / "sample_call.wav",
                   help="16-bit WAV, one side per channel (agent on the left)")
    c.add_argument("--rules", type=Path, default=HERE / "rules.json",
                   help="JSON with the required disclosures, banned phrases and alert texts")
    c.add_argument("--context", type=Path, default=HERE / "call.json",
                   help="JSON with optional language, keyterms, topic and speakers")
    c.add_argument("--speakers", default="", help="channel names, agent first, e.g. 'Agent,Customer'")
    c.add_argument("--silence-ms", type=int, default=500,
                   help="quiet time that ends a caption (lower is faster, but splits sentences)")
    c.add_argument("--spoken-alerts", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-spoken-alerts skips Timbre 3 and shows alerts on screen only")
    c.add_argument("--browser", action=argparse.BooleanOptionalAction, default=True)
    c.add_argument("--port", type=int, default=8770)
    c.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()

    if args.mode == "make-call":
        keep_sample(args.out, HERE / "sample_call.wav", args.force)
        make_call(args.call, args.out, args.noise_db)
    else:
        if not 100 <= args.silence_ms <= 2000:
            raise ValueError("--silence-ms must be between 100 and 2000.")
        labels = [s.strip() for s in args.speakers.split(",") if s.strip()]
        monitor(args.audio, args.context, args.rules, labels, args.out, args.silence_ms,
                args.spoken_alerts, args.browser, args.port)


if __name__ == "__main__":
    run(main)
```

</details>
