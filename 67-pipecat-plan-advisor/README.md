# Telecom plan advisor with Pipecat

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Build a Pipecat Hindi voice bot for a mobile operator: a caller says how much video they watch and how long the recharge should last, and the bot picks a plan and says the exact price.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 55 seconds, cut from one call: the bot greets the caller and says it is an AI, Farhan says he watches two hours of video a day, then asks for 28 days within 350 rupees and hears a plan for 319 rupees, and at the end he accepts it and hears the price again.

| | |
|---|---|
| **Time needed** | About 25 minutes the first time |
| **Cost** | About ₹1.50 for the sample call. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Advanced. No coding, but three Gnani services and Pipecat work together in a live call. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | A Gnani key with **LLM access** ([why](#2-a-gnani-api-key-with-llm-access)) and about 300 MB of free disk space. **On a Mac:** an Apple chip (M1 or newer) and macOS 14 or newer. Intel Macs won't work. No microphone, phone line or other account. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Put it on a phone line](#put-it-on-a-phone-line)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

Lehar Mobile, a made-up operator, gets the same call all day: "which recharge should I take?" This bot answers it. **Pipecat** is a free, open-source framework for voice bots: it carries the sound between the caller and the AI services, notices when the caller stops talking, and stops the bot when the caller interrupts.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [plans.json](plans.json) | Your plans, the greeting and the voice | `"data_gb_per_day": 2, "days": 28, "price_rupees": 319` |
| A caller | Recordings for a test, your microphone, or a phone line | "मैं रोज़ करीब दो घंटे वीडियो देखता हूँ" ("I watch about two hours of video a day") |

**What happens in each turn of the call:**

| Step | What happens | Which service does it |
|---|---|---|
| Hear | The caller's speech is turned into text. | **Prisma**, Gnani's speech-to-text service |
| Note | The numbers the caller said are filled into a small form: data or video hours, days, budget. | **Evon**, Gnani's AI writing model |
| Check and pick | Each number is checked against the caller's words. The cheapest plan that covers the usage is picked. | Fixed rules in the program |
| Speak | The plan and price are said out loud, with the price in words. | **Timbre 3**, Gnani's text-to-speech service |

**The AI model never says a price.** Evon only fills in the form. The program picks the plan and builds every sentence the caller hears, so the price always matches your list.

**You get:**

| You get | What it is |
|---|---|
| `call.wav` | The whole call, both voices |
| `result.json` | What the caller needs, the plan, whether they accepted it, each turn, and what was billed |

A Python file you can point at your own microphone, or adapt for a phone line, comes with it.

## Why is the sample in Hindi?

The caller can speak Hindi with everyday English words mixed in, as most callers do. Numbers are understood as digits, Hindi words (`साढ़े तीन सौ`), Hindi in English letters (`do ghante`) or English (`three fifty`). A number the program doesn't recognise is asked again, never guessed. The bot's sentences are Hindi, written into the program and [plans.json](plans.json).

| Language | What to expect |
|---|---|
| Hindi, with English words such as "video" and "recharge" | **Recommended.** This is what the sample uses and what was tested. |
| Another Indian language | **Not tested.** The bot's sentences and number words need translating in [advise_plan.py](advise_plan.py) first. See [Other languages](#other-languages). |

**Why Hindi script and not English letters?** The voice reads `कीमत है तीन सौ उन्नीस रुपये` correctly because the letters match the sounds. **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `lehar` in English letters and it turns into `लहर` as you go. Paste the result into your plans file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [advise_plan.py](advise_plan.py) | **The program itself.** You run this. | No, unless you change the bot's sentences ([how](#change-what-the-bot-says)) |
| [plans.json](plans.json) | **The plans:** eight made-up plans, the greeting, the goodbye and the voice. | **Yes**, to use your own ([how](#write-your-own-plans)) |
| [dry_run.py](dry_run.py) | **The free tester.** Runs a whole call against a pretend Gnani service on your computer, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [talk_in_browser.py](talk_in_browser.py) | Lets you talk to the bot with your microphone ([Step 8](#step-8-optional-talk-to-it-yourself)), and the starting point for a phone line. | No |
| `sample_caller/` | **Farhan's four recordings**, one per turn. Farhan is a Timbre 3 voice, not a real person. | No. Use your own recordings instead ([how](#use-your-own-recordings)) |
| [sample_caller.json](sample_caller.json) | What Farhan says, and the plan he should end with. | Only to change the sample caller |
| [sample_turns.json](sample_turns.json) | What Prisma heard and Evon noted on a real run, saved so the free test can replay it. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The recorded call and its results are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. **On a Mac, first check that yours can run this:** open the Apple menu and choose **About This Mac**. It must show an Apple chip (M1 or newer) and macOS 14 or newer. One of Pipecat's add-ons (`onnxruntime`) has no version for Intel Macs or older macOS, so Step 2 fails there. If you have already done this setup for another cookbook **and your Python is 3.11 to 3.14**, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.11 to 3.14

Python is the language this program is written in. Pipecat needs version 3.11, 3.12, 3.13 or 3.14. **Don't use 3.15 yet:** one of Pipecat's add-ons (`loudness`) has no ready-made version for it, so Step 2 fails. The big download button on python.org gives 3.15, so use this link instead: [python.org/downloads/latest/python3.14](https://www.python.org/downloads/latest/python3.14/). Scroll to **Files** at the bottom of that page.

- **Windows:** download the **Windows installer (64-bit)**. When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac (Apple chip, macOS 14 or newer):** download the **macOS installer** and run it.

**Already have 3.15?** Keep it and install 3.14 as well. Then, in [Step 1a](#step-1-make-a-private-python-space) only, type `py -3.14 -m venv .venv` (Windows) or `python3.14 -m venv .venv` (Mac).

### 2. A Gnani API key, with LLM access

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

Your key needs **LLM access**, so it can use Evon. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`67-pipecat-plan-advisor`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**You should see** something like `Python 3.14.0`. If it says 3.15 or newer, see [1. Python 3.11 to 3.14](#1-python-311-to-314). If you see an error instead, see [If something goes wrong](#if-something-goes-wrong).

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

This reads [requirements.txt](requirements.txt) and downloads what's listed. It is about 250 MB, so it can take a few minutes.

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

No quotes and no spaces. The file also has two lines for Evon, `LLM_BASE_URL` and `LLM_MODEL`, already filled in. **Leave them as they are.** Evon uses the same Gnani key, so **leave `LLM_API_KEY` empty**. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

**4a. Try the plan rules.** This picks a plan for two hours of video a day, 28 days and up to ₹350. It uses no internet and no key.

**Windows:**

```powershell
python advise_plan.py pick --hours 2 --days 28 --budget 350
```

**Mac:**

```bash
python3 advise_plan.py pick --hours 2 --days 28 --budget 350
```

**You should see** the plan and the sentence the caller would hear:

```text
  needs   1.62 GB a day for 28 days, up to ₹350
  plan    video_28: 2 GB a day, 28 days, ₹319 (fits)
  says    आपके लिए लहर वीडियो प्लान ठीक रहेगा। रोज़ दो जीबी डेटा, अट्ठाईस दिन, और अनलिमिटेड कॉल। कीमत है तीन सौ उन्नीस रुपये। क्या यह प्लान ठीक है?
```

**4b. Test a whole call.** This runs the real Pipecat bot against a pretend version of Gnani's services on your own computer. **Nothing is sent to Gnani and nothing is charged.** It takes about a minute, because the call runs in real time.

**Windows:**

```powershell
python dry_run.py advise_plan.py call --out out/test
```

**Mac:**

```bash
python3 dry_run.py advise_plan.py call --out out/test
```

**You should see** the call, line by line:

```text
Calling लहर मोबाइल with 4 caller turns. This runs in real time.
      bot     नमस्ते, लहर मोबाइल में आपका स्वागत है। मैं एक एआई असिस्टेंट हूँ, इंसान नहीं। बताइए, आप रोज़ कितने घंटे वीडियो देखते हैं या कितना डेटा इस्तेमाल करते हैं, और रिचार्ज कितने दिन का चाहिए?
  t1  caller  मैं रोज़ करीब 2 घंटे video देखता हूँ और बाकी बस message भेजता हूँ।
      noted   {"action": "usage", "video_hours_per_day": 2}
      bot     रिचार्ज कितने दिन का चाहिए? अट्ठाईस, छप्पन, चौरासी या तीन सौ पैंसठ दिन?
  ...
Plan: video_28, ₹319 (accepted).
Bot answered 0.6 to 1.1 s after the caller stopped.
Saved the call to out\test. Billable characters: 752. Prisma audio: about 14.9 s. Evon: 4 call(s), 0 tokens.
Check: OK, the sample caller should end with video_28 at ₹319.
[dry run] 13 request(s), 752 billable characters
```

(On a Mac the folder is shown as `out/test`.) If you play `out/test/call.wav`, you hear Farhan and a beep for each of the bot's lines. **That's expected.** The words Prisma and Evon "heard" come from [sample_turns.json](sample_turns.json).

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python advise_plan.py call
```

**Mac:**

```bash
python3 advise_plan.py call
```

This takes about a minute and a half and costs about ₹1.50. **You should see** the same call, now with the real services:

```text
Calling लहर मोबाइल with 4 caller turns. This runs in real time.
      bot     नमस्ते, लहर मोबाइल में आपका स्वागत है। मैं एक एआई असिस्टेंट हूँ, इंसान नहीं। बताइए, आप रोज़ कितने घंटे वीडियो देखते हैं या कितना डेटा इस्तेमाल करते हैं, और रिचार्ज कितने दिन का चाहिए?
  t1  caller  मैं रोज़ करीब 2 घंटे video देखता हूँ और बाकी बस message भेजता हूँ।
      noted   {"action": "usage", "video_hours_per_day": 2}
      bot     रिचार्ज कितने दिन का चाहिए? अट्ठाईस, छप्पन, चौरासी या तीन सौ पैंसठ दिन?
  t2  caller  28 दिन का चाहिए और बजट 350 रुपये तक है।
      noted   {"action": "usage", "days": 28, "budget_rupees": 350}
      bot     आपके लिए लहर वीडियो प्लान ठीक रहेगा। रोज़ दो जीबी डेटा, अट्ठाईस दिन, और अनलिमिटेड कॉल। कीमत है तीन सौ उन्नीस रुपये। क्या यह प्लान ठीक है?
  t3  caller  अच्छा, और अगर 84 दिन का लूँ तो कितने का पड़ेगा?
      noted   {"action": "repeat", "data_gb_per_day": 2, "video_hours_per_day": 2, "days": 84, "budget_rupees": 350}
      bot     इतने इस्तेमाल वाला प्लान आपके बजट से ऊपर है। ऐसा सबसे सस्ता प्लान लहर वीडियो लंबा है। रोज़ दो जीबी डेटा, चौरासी दिन, और अनलिमिटेड कॉल। कीमत है आठ सौ उनहत्तर रुपये। क्या यह प्लान ठीक है?
  t4  caller  नहीं नहीं 28 दिन वाला ही ठीक है वही चाहिए
      noted   {"action": "accept", "data_gb_per_day": 2, "video_hours_per_day": 2, "days": 28, "budget_rupees": 350}
      bot     ठीक है, लहर वीडियो प्लान, अट्ठाईस दिन, कीमत तीन सौ उन्नीस रुपये। रिचार्ज आप लहर ऐप या नज़दीकी दुकान से कर सकते हैं। इस कॉल पर कोई पैसा नहीं लिया गया। धन्यवाद!
Plan: video_28, ₹319 (accepted).
Bot answered 1.7 to 2.1 s after the caller stopped.
Saved the call to ...\67-pipecat-plan-advisor\out. Billable characters: 752. Prisma audio: about 14.9 s. Evon: 4 call(s), 3778 tokens.
Check: OK, the sample caller should end with video_28 at ₹319.
```

**How to read a turn:**

| Line | What it means |
|---|---|
| `t2  caller` | What Prisma heard. It writes numbers as digits. |
| `noted` | What Evon filled into the form. |
| `bot` | What the bot said. This text comes from the program, not from Evon. |

In t3, Evon notes the old hours and budget again although Farhan didn't repeat them. The program compares every number with the caller's words, so an old number changes nothing and a made-up one is asked again. The bot answers about 2 seconds after the caller stops, which is noticeable on a call. See [Make it answer faster](#make-it-answer-faster).

### Step 6: Listen to the call

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `call.wav` | The whole call, about a minute and a half | Double-click to play. |
| `result.json` | The caller's needs, the plan, each turn and what was billed | Any text editor, such as VS Code. |

The top of `result.json` from the sample call:

```json
{
  "accepted": true,
  "plan": {
    "id": "video_28",
    "name_hi": "लहर वीडियो",
    "data_gb_per_day": 2,
    "days": 28,
    "price_rupees": 319
  },
  "fit": "fits",
  "usage": {
    "video_hours": 2.0,
    "data_gb": 1.62,
    "days": 28,
    "budget_rupees": 350
  },
  ...
```

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Make the sample caller again

You only need this if you change [sample_caller.json](sample_caller.json). It costs about ₹0.40. Save it to a new folder:

**Windows:**

```powershell
python advise_plan.py make-sample --out out/sample_caller
```

**Mac:**

```bash
python3 advise_plan.py make-sample --out out/sample_caller
```

Without `--out`, the program stops and says "sample_caller is the sample that comes with this cookbook", so the original isn't lost. Add `--force` to replace it on purpose.

### Step 8 (optional): Talk to it yourself

You need a microphone, a web browser and one more add-on, about 250 MB:

**Windows:**

```powershell
python -m pip install "pipecat-ai[runner,webrtc]~=1.19.0"
```

**Mac:**

```bash
python3 -m pip install "pipecat-ai[runner,webrtc]~=1.19.0"
```

Then start the page:

**Windows:**

```powershell
python talk_in_browser.py -t webrtc --port 8767
```

**Mac:**

```bash
python3 talk_in_browser.py -t webrtc --port 8767
```

Open [http://localhost:8767](http://localhost:8767), allow the microphone when the browser asks (the bot needs no camera), and click **Connect**. Use headphones, so the bot doesn't hear itself. The terminal fills with Pipecat's own log; that's normal. Press **Ctrl + C** in the terminal to stop. This uses the real services, at about ₹1 a minute.

> **What was tested:** a whole call over this connection, with the real services and the sample recordings as the caller. **Not tested:** a real person with a microphone.

## Make it your own

### Write your own plans

Open [plans.json](plans.json) in any text editor (Notepad, TextEdit, VS Code), save a copy as `my_plans.json` in this folder, and change the copy.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The settings at the top

| Setting | What it means | Rules |
|---|---|---|
| `operator` | Your company's name, shown on screen | Any text |
| `voice` | The bot's voice | One of [the 13 voices](#the-13-voices) |
| `greeting` | The first thing the caller hears | Must say it is an AI (`एआई`). The program refuses a greeting that doesn't. |
| `goodbye` | Said after the caller accepts a plan | Say how to pay. The bot takes no money. |
| `gb_per_video_hour` | Data used by one hour of video | 0 to 10. See [Where the video figure comes from](#where-the-video-figure-comes-from). |
| `gb_for_everything_else` | Data for messages and browsing, added to the video | 0 to 10 |

#### Each plan

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for your records | Different for every plan |
| `name_hi` | The name the bot says | Hindi script |
| `data_gb_per_day` | Data a day, in GB | Steps of 0.5, so it can be said as `डेढ़` or `ढाई` |
| `days` | How long it lasts | A whole number |
| `price_rupees` | The price | A whole number, no quotes and no ₹ |

The bot says every plan has unlimited calls (`अनलिमिटेड कॉल`). If yours don't, [change that sentence](#change-what-the-bot-says).

#### How a plan is picked

| The caller needs | The bot offers |
|---|---|
| Something your plans cover | The **cheapest** plan with enough data and enough days |
| Something your plans cover, but above their budget | The same plan, and it says it is over the budget |
| More than any plan has | The closest plan, and it says it is not a full match |

#### Where the video figure comes from

The sample uses **0.66 GB for an hour of video at 480p**, which is ordinary phone quality. [Android Authority measured YouTube](https://www.androidauthority.com/how-much-data-does-youtube-use-964560/) (19 June 2023) at 480 to 660 MB an hour at 480p. The program uses the top of that range, so the plan is less likely to run out. The 0.3 GB for messages and browsing is an assumption without a source.

These two numbers decide the plan. Farhan's two hours need 2 × 0.66 + 0.3 = 1.62 GB a day, so he is offered the 2 GB plan at ₹319. At the bottom of the range, 0.48, he would need 1.26 GB and be offered the 1.5 GB plan at ₹267. Video in HD uses much more. **Use figures from your own network before real callers rely on this.**

#### A blank template to start from

```json
{
  "operator": "YOUR COMPANY",
  "voice": "Shivani",
  "greeting": "नमस्ते, YOUR COMPANY में आपका स्वागत है। मैं एक एआई असिस्टेंट हूँ, इंसान नहीं। आप रोज़ कितना डेटा इस्तेमाल करते हैं, और रिचार्ज कितने दिन का चाहिए?",
  "goodbye": "रिचार्ज आप हमारी ऐप से कर सकते हैं। धन्यवाद!",
  "gb_per_video_hour": 0.66,
  "gb_for_everything_else": 0.3,
  "plans": [
    {"id": "plan_1", "name_hi": "YOUR PLAN", "data_gb_per_day": 1, "days": 28, "price_rupees": 199},
    {"id": "plan_2", "name_hi": "YOUR PLAN", "data_gb_per_day": 2, "days": 28, "price_rupees": 299}
  ]
}
```

**Keep the punctuation exactly like the example:** a comma after every plan except the last. **A missing comma is the most common mistake.**

#### Check your plans for free

**Windows:**

```powershell
python advise_plan.py pick --plans my_plans.json --data 1.5 --days 28
```

**Mac:**

```bash
python3 advise_plan.py pick --plans my_plans.json --data 1.5 --days 28
```

Then run a call with them, adding `--plans my_plans.json --out out/my_call` to the command in [Step 4b](#step-4-test-it-for-free) (free) or [Step 5](#step-5-run-it-for-real) (paid). [talk_in_browser.py](talk_in_browser.py) always reads `plans.json`, so copy your plans into that file before you use it.

### Use your own recordings

1. **Record each caller turn as its own file.** Use a volunteer who has agreed to it.
2. **Convert each one** to 16-bit mono WAV at 16,000 samples a second, up to 30 seconds long. With [ffmpeg](https://ffmpeg.org) (the same command on Windows and Mac):

   ```text
   ffmpeg -i turn1.m4a -ac 1 -ar 16000 t1.wav
   ```

3. **Put them in one folder** and name them in order: `t1.wav`, `t2.wav`, and so on (`t01.wav` if there are ten or more).
4. **Run the call** with that folder:

**Windows:**

```powershell
python advise_plan.py call --caller my_caller --out out/my_call
```

**Mac:**

```bash
python3 advise_plan.py call --caller my_caller --out out/my_call
```

A silence longer than about half a second inside a recording can make the bot think the caller has finished.

### Change the voice

Set `voice` in your plans file.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The bot's sentences don't show whether the speaker is a man or a woman, so any voice fits.

### Change what the bot says

The greeting and goodbye are in [plans.json](plans.json). The other sentences are in [advise_plan.py](advise_plan.py): the questions in `question()`, the plan and price in `OPENING` and `plan_line()`. Keep the words in curly brackets, such as `{name}`: the program fills them in.

### Add feelings with audio tags

The price sentence has one tag, `<pauses>`, so there is a short silence before the price. You can add tags to the greeting and the goodbye. The effect lasts until the next tag or the end of the text.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Make it answer faster

- **Lower `PAUSE`** in [advise_plan.py](advise_plan.py) from 0.6 seconds. At 0.4 or less, the commas in the sample caller's sentences count as the end of a turn, and the bot answers half a sentence.
- **Keep the bot's lines short.** The caller waits less for the part they want.
- **Use the plugin's streaming Prisma service**, described in [Hear with Prisma](#hear-with-prisma). Not tested here.

## Put it on a phone line

**None of this section has been tried on a real phone line.** It needs an account with a phone provider.

[talk_in_browser.py](talk_in_browser.py) uses Pipecat's runner, which also accepts calls from providers such as Exotel, Plivo and Twilio. The bot itself doesn't change. In outline:

1. **Give your computer a public address** with a tunnel such as ngrok, or put the bot on a server.
2. **Start the bot for your provider**, for example `python talk_in_browser.py -t exotel` or `python talk_in_browser.py -t twilio -x your-name.ngrok.io`.
3. **Point your phone number at that address** in the provider's dashboard. The steps for each one are in the [Pipecat docs](https://docs.pipecat.ai).

Before real callers use it:

- **Add a way to reach a person**, for callers who ask for one or whose words aren't understood twice.
- **Handle silence.** The bot waits for the caller and doesn't ask "are you there?". Pipecat has an `on_user_turn_idle` event for this.
- **Read plans and prices from your billing system**, so a price change takes effect at once.
- **Check your country's rules** for automated calls and recording.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `Error: No module named 'pipecat'. Run Step 2 again: ...` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `ERROR: No matching distribution found for pipecat-ai` during Step 2 | Your Python is older than 3.11. | Install 3.14 ([how](#1-python-311-to-314)), delete the `.venv` folder and start again from [Step 1](#step-1-make-a-private-python-space). |
| An error that mentions `loudness` during Step 2 | Your Python is 3.15 or newer, or your Mac has an Intel chip. That add-on has no ready-made version for either. | **Python 3.15:** install 3.14 ([how](#1-python-311-to-314)), delete the `.venv` folder and start again from [Step 1](#step-1-make-a-private-python-space) with the `3.14` command. **Intel Mac:** this cookbook can't run on it. Use a Mac with an Apple chip and macOS 14 or newer, or a Windows computer. |
| `ERROR: No matching distribution found for onnxruntime` during Step 2 (Mac) | Your Mac has an Intel chip, or its macOS is older than 14. | **Apple chip:** update to macOS 14 or newer, then run [Step 2](#step-2-install-the-add-ons) again. **Intel chip:** this cookbook can't run on it. Use a Mac with an Apple chip, or a Windows computer. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Error: Gnani refused the key (...)` | The key is wrong or has expired, or it can't use Evon yet. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai), or ask Gnani there to turn on LLM access. |
| `Error: Gnani is busy, or your key has reached its limit (...)` | Too many requests in a minute, or the day's Evon limit is used up. | Wait a minute and run it again. If it stays, try the next day. |
| `Error: The call stopped: ...` | Something else went wrong during the call. The rest of the line says what. | Check your internet connection and run it again. Add `--debug` to see Pipecat's own log. |
| `Error: The bot did not answer caller turn 2 in time. ...` | No speech was found in that recording, or a service was slow. | Run it again. If it repeats, listen to that recording. |
| `Check: WRONG, the sample caller should end with ...` | The sample call ended on another plan, usually because a number was misheard. | Run it again and read the `caller` and `noted` lines. |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file (see .env.example).` | The Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into `.env`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Timbre API returned 401` or `403` | `make-sample` was refused. The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Missing field 'days' in an input file. ...` | A name the program needs is missing or misspelled. | Compare your file with [Each plan](#each-plan). |
| `Error: my_plans.json is not valid JSON: Expecting ',' delimiter: line 12 column 5 ...` | A comma or quote is missing near that line. | Compare it with the [blank template](#a-blank-template-to-start-from). |
| `Error: File not found: ...` | The file name after `--plans` or `--sample` is wrong. | Check the spelling, and that the file is in this folder. |
| `Error: 'Shivni' (my_plans.json) is not a voice this cookbook uses. Choose one of: ...` | The voice is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: Unknown audio tag(s) [...]` | A tag is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Error: The greeting in ... must tell the caller they are talking to an AI (एआई).` | The greeting doesn't say it. | Add a sentence such as `मैं एक एआई असिस्टेंट हूँ।` |
| `Error: ... has no plans.` or `Two plans in ... have the id '...'` | The list is empty, or two plans share an `id`. | Add a plan, or give each its own `id`. |
| `Error: Plan '...': price_rupees must be a whole number ...` (or `days`, or `data_gb_per_day`) | The number is in quotes, has a ₹ or a decimal, or isn't in steps of 0.5 for data. | Fix it as [Each plan](#each-plan) shows. |
| `Error: gb_per_video_hour in ... must be a number from 0 to 10.` (or `gb_for_everything_else`) | The setting is in quotes or out of range. | See [The settings at the top](#the-settings-at-the-top). |
| `Error: Give --data ... or --hours ...` or `Data, hours and days must be more than 0.` | `pick` needs the usage. | Add `--data 1.5` or `--hours 2`, and `--days 28`. |
| `Error: No .wav files in ...` | The `--caller` folder is empty or misspelled. | Check the folder name. |
| `Error: t1.wav must be a 16-bit mono WAV at 16000 Hz. ...` or `t1.wav is 34.0 s. ...` | The recording has another format, or is too long or too short. | Convert or shorten it, as in [Use your own recordings](#use-your-own-recordings). |
| `Error: could not read a WAV file (...)` | The recording isn't a real WAV, for example an MP3 renamed to `.wav`. | Convert it with ffmpeg, as in [Use your own recordings](#use-your-own-recordings). |
| `Error: sample_caller is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was charged. | Add `--out out/sample_caller` ([Step 7](#step-7-optional-make-the-sample-caller-again)). |
| `Error: The browser page needs one more add-on. ...` | Pipecat's browser parts aren't installed. | Run the install command in [Step 8](#step-8-optional-talk-to-it-yourself). |
| `Retrying (1 of 3): ...` during `make-sample` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| A plan name sounds wrong, or is read like English | It is typed in English letters. | Write it in Hindi script. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[Caller:<br/>recordings, browser<br/>or phone] --> B[Pipecat notices<br/>the caller stopped]
  B --> C[Prisma turns<br/>speech into text]
  C --> D[Evon notes<br/>the numbers]
  D --> E[Python checks them<br/>and picks a plan]
  P[plans.json] --> E
  E --> F[Timbre 3 says<br/>the plan and price]
  F --> A
```

Reading it left to right:

1. **Caller** can be a folder of recordings, your browser, or a phone provider. The rest is the same.
2. **Pipecat notices the caller stopped** with a speech detector that runs on your own computer.
3. **Prisma turns speech into text.** Only the caller's speech is sent, not the silence.
4. **Evon notes the numbers** by filling in a form. It writes nothing the caller hears.
5. **Python checks them and picks a plan** from **plans.json**, or asks for what is missing.
6. **Timbre 3 says the plan and price**, and the caller answers or accepts.

## For developers: how the code works

Everything about the call is in [advise_plan.py](advise_plan.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. Only `make-sample` uses it here; the call speaks through the Pipecat plugin. If you change it, change it in the other cookbooks too. |
| `number_words()`, `gb_words()`, `heard_numbers()` | Numbers to Hindi words, and the numbers in a transcript: digits, Hindi, Hindi in English letters, or English. |
| `load_shop()`, `pick_plan()`, `plan_line()` | Read and check the plans, pick one, build the sentence with the price. |
| `Advisor` | One caller's state. `note()` takes the model's arguments and the caller's words, and returns the next line. No network. |
| `caller_said_tool()`, `SYSTEM` | The only tool Evon has, and its instructions. |
| `build_call()` | The Pipecat pipeline, for any transport. |
| `file_caller()` | A Pipecat transport that plays recordings in real time as the caller. |
| `run_call()` | Runs one file-driven call, records it and adds up usage. |
| [talk_in_browser.py](talk_in_browser.py) (separate file) | `build_call()` behind Pipecat's runner, for WebRTC and telephony. |
| [dry_run.py](dry_run.py) (separate file) | A local HTTP and WebSocket server that stands in for Prisma, Evon and Timbre 3. The plugin's real code runs against it. Requests are logged to `out/dry_run_requests.json`. |

### The Gnani plugin for Pipecat

The official package is [`pipecat-gnani`](https://pypi.org/project/pipecat-gnani/) (0.6.1 here), documented at [docs.gnani.ai](https://docs.gnani.ai/pipecat/introduction). It is maintained by Gnani, not by the Pipecat team, and needs Python 3.11 or newer. Pipecat 1.19.0 also needs `loudness`, which has no Python 3.15 wheel yet, so use 3.11 to 3.14. It covers speech only; Evon goes through Pipecat's `OpenAILLMService`, because its API is OpenAI-compatible.

| Class | What it is | Used here |
|---|---|---|
| `GnaniHttpSTTService` | Prisma over REST, one request per piece of speech | Yes |
| `GnaniSTTService` | Prisma over a WebSocket, streaming | No |
| `GnaniTTSService` | Timbre 3 over a WebSocket, stops when interrupted | Yes |
| `GnaniHttpTTSService`, `GnaniSSETTSService` | Timbre 3 over REST and SSE | No |

- **Name the models.** The plugin defaults to `timbre-v2.5`, and Prisma to the server's default.
- **The plugin needs `websockets` below 16**, so install it in its own environment.

### The pipeline

```python
    pipeline = Pipeline([transport.input(), stt, aggregators.user(), llm, FixedLinesOnly(), tts,
                         transport.output(), *extra, aggregators.assistant()])
```

`FixedLinesOnly` drops any `LLMTextFrame`, so text from the model can't reach the voice. If a model answers in text and skips the tool, the caller is asked to repeat.

### Hear with Prisma

`GnaniHttpSTTService` sends each piece of speech when Pipecat's detector (Silero) reports `PAUSE` seconds of quiet, and Pipecat's smart-turn model then decides whether the turn is over. Silence and the bot's own turns aren't sent, so they aren't billed. `format="transcribe"` writes numbers as digits.

`GnaniSTTService` streams all audio, including silence, and can return text sooner. Swap the class and pass the same `model`, `language` and `format`. **Not tested here.**

### One tool, always called

```python
    context = LLMContext(tools=[caller_said_tool(caller_said)],
                         tool_choice="required")
```

Evon accepts `tool_choice="required"` only when there is exactly one tool, so the action (`usage`, `accept`, `repeat`, `other`) is a field of that tool instead of four tools. The handler speaks a `TTSSpeakFrame` and returns with `run_llm=False`, so there is one Evon request per caller turn.

### Trust the caller's words, not the model's numbers

```python
            if round(value, 2) not in heard and value in known:
                continue
            per_month = field in ("data_gb_per_day", "video_hours_per_day") and not_per_day(caller_words)
            if round(value, 2) not in heard or per_month or not low <= value <= high:
                unsure = unsure or field
                continue
```

Evon often fills in numbers from earlier in the call. Those match what is already known and are skipped. A number that is neither in the caller's latest words nor known is asked again.

`heard_numbers()` decides what counts as said, and is generous on purpose: a strict list would make callers repeat themselves.

| The caller says | Numbers the model may use |
|---|---|
| `डेढ़ जीबी`, `dedh GB`, `one point five GB` | 1.5 |
| `साढ़े तीन सौ`, `थ्री फिफ्टी`, `₹350` | 350 |
| `दो-तीन घंटे`, `तीन-चार सौ` | both ends of the range |
| `28 नहीं, 84 दिन` | 28 and 84; the model picks the corrected one |
| `तीन महीने`, `दो हफ़्ते`, `एक साल` | 84, 14 and 365 days |
| `30 मिनट`, `500 एमबी` | 0.5 |
| `महीने में 40 जीबी` | none: the amount isn't per day, so the bot asks for the daily use |

A real number put in the wrong field can still pass, which is why the bot says the data and days back with every plan.

`accept` counts only for a plan whose price the caller has already heard.

### Other languages

Translate the number tables (`HINDI_0_99` to `JOINERS`), `OPENING`, `plan_line()`, `question()` and the plans file, set `Language` in `build_call()` for Prisma and Timbre 3, and change the examples in `SYSTEM`. Not tested.

### Commands and options

`pick`, the plan rules with no call:

| Option | Default | Meaning |
|---|---|---|
| `--data` | none | GB a day |
| `--hours` | none | Hours of video a day, used when `--data` is not given |
| `--days` | needed | How many days the recharge should last |
| `--budget` | none | The most the caller wants to pay |
| `--plans` | `plans.json` | The plans file |

`call`, one call with recordings as the caller:

| Option | Default | Meaning |
|---|---|---|
| `--caller` | `sample_caller` | A folder of `.wav` files, played in name order |
| `--plans` | `plans.json` | The plans file |
| `--out` | `out` | Where `call.wav` and `result.json` go |
| `--debug` | off | Shows Pipecat's own log |

`make-sample`, the sample caller's recordings:

| Option | Default | Meaning |
|---|---|---|
| `--sample` | `sample_caller.json` | What the caller says |
| `--out` | `sample_caller` | Where the recordings go |
| `--force` | off | Replaces the sample that comes with this cookbook |

Defaults are found next to the script, so it runs from any folder. With the sample caller and plans, `call` exits with code 1 if the call doesn't end with the plan in `expect`.

## Privacy

Tell callers at the start that they are talking to an AI and, if you record, that the call is recorded. `out/` holds the caller's voice and words, and Pipecat's log (`--debug`, or the browser version) prints what they say. Keep both on your own systems and delete them when you no longer need them. The bot asks for no name, number or payment. Farhan, Lehar Mobile and the plans are made up.

## Cost

You pay for three things in each call:

- **Timbre 3: what the bot says.** 752 billable characters in the sample call, tags included.
- **Prisma: what the caller says.** About 15 seconds. The plugin adds half a second of silence to each piece of speech, so the billed time is slightly longer.
- **Evon: one request per caller turn.** 4 requests and 3,778 tokens (tokens are the small pieces of text an AI model is billed by): 3,523 in and 255 out.

The rates:

| Service | What it does here | Price |
|---|---|---|
| Timbre 3 (`timbre-v3.0`) | Speaks the bot's lines | ₹18 per 10,000 characters (₹1.80 per 1,000) |
| Prisma (`prisma-v3.0`, REST) | Hears the caller | ₹20 per hour of audio (about ₹0.33 a minute) |
| Evon (`evon-v3.5`) | Notes the caller's numbers | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

At these rates, the sample call is about ₹1.50: ₹1.35 Timbre, ₹0.09 Prisma and ₹0.06 Evon. A phone line is charged separately by its provider. [Step 4](#step-4-test-it-for-free) tells you the characters before you spend anything.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 22 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, Pipecat 1.19.0, `pipecat-gnani` 0.6.1, Python 3.14 on Windows. The caller is a Timbre 3 voice, not a real person, and no phone line was used.

## Next steps

Other Gnani cookbooks that build on this one:

- **Realtime voice agent with interruption handling**, to see the same kind of call built without a framework, straight on Gnani's WebSockets
- **Restaurant voice ordering by phone**, for a longer conversation with several tools and a running total
- **Post-call QA scorecards**, to score the calls this bot takes

<details>
<summary><strong>Full script</strong> (the whole of advise_plan.py, for reading on the web)</summary>

```python advise_plan.py
"""Pipecat Hindi voice bot for a mobile operator: hears a caller's usage, picks a recharge plan, says the price.

Try the plan rules only (free, no key):
    python3 advise_plan.py pick --hours 2 --days 28 --budget 350
Make the sample caller's recordings once (Timbre 3 voices a made-up caller):
    python3 advise_plan.py make-sample
Run a whole call through Pipecat, with the recordings as the caller:
    python3 advise_plan.py call
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
import time
import unicodedata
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

RATE_IN = 16000  # what Prisma and the speech detector listen to
RATE_OUT = 24000  # clear enough for a laptop; Pipecat converts it for a phone line
STT_MODEL = "prisma-v3.0"
PAUSE = 0.6  # seconds of quiet that end a piece of speech; shorter cuts callers off at a comma
ANSWER_TIMEOUT = 25  # seconds the caller waits for the bot before the call is given up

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


def shown(text: str) -> str:
    """A spoken line as printed on screen: without the audio tags."""
    return " ".join(TAG_RE.sub("", text).split())


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


# ---------------------------------------------------------------------------
# Hindi numbers, by fixed rules. A price is never written by an AI model.
# ---------------------------------------------------------------------------
HINDI_0_99 = [
    "शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ",
    "दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस",
    "बीस", "इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस",
    "तीस", "इकतीस", "बत्तीस", "तैंतीस", "चौंतीस", "पैंतीस", "छत्तीस", "सैंतीस", "अड़तीस", "उनतालीस",
    "चालीस", "इकतालीस", "बयालीस", "तैंतालीस", "चवालीस", "पैंतालीस", "छियालीस", "सैंतालीस", "अड़तालीस", "उनचास",
    "पचास", "इक्यावन", "बावन", "तिरपन", "चौवन", "पचपन", "छप्पन", "सत्तावन", "अट्ठावन", "उनसठ",
    "साठ", "इकसठ", "बासठ", "तिरसठ", "चौंसठ", "पैंसठ", "छियासठ", "सड़सठ", "अड़सठ", "उनहत्तर",
    "सत्तर", "इकहत्तर", "बहत्तर", "तिहत्तर", "चौहत्तर", "पचहत्तर", "छिहत्तर", "सतहत्तर", "अठहत्तर", "उनासी",
    "अस्सी", "इक्यासी", "बयासी", "तिरासी", "चौरासी", "पचासी", "छियासी", "सत्तासी", "अट्ठासी", "नवासी",
    "नब्बे", "इक्यानवे", "बानवे", "तिरानवे", "चौरानवे", "पचानवे", "छियानवे", "सत्तानवे", "अट्ठानवे", "निन्यानवे",
]
# Other common spellings of the same words. A word that isn't here only means the bot asks again.
OTHER_SPELLINGS = {"छः": 6, "छे": 6, "पन्द्रह": 15, "अठाईस": 28, "अठ्ठाईस": 28, "चोरासी": 84, "चौरसी": 84,
                   "सड़सट": 67, "निन्यानबे": 99, "निन्यानवें": 99, "उन्नासी": 79}
FRACTIONS = {"आधा": 0.5, "आधे": 0.5, "आधी": 0.5, "पौन": 0.75, "पौना": 0.75, "सवा": 1.25, "डेढ़": 1.5,
             "ढाई": 2.5, "अढ़ाई": 2.5}
# Hindi typed in English letters: the numbers recharge callers use most.
ROMAN = {"ek": 1, "do": 2, "teen": 3, "tin": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5, "chhe": 6, "chah": 6,
         "saat": 7, "aath": 8, "nau": 9, "das": 10, "barah": 12, "pandrah": 15, "bees": 20, "pachees": 25,
         "atthais": 28, "athais": 28, "atthaees": 28, "tees": 30, "chalis": 40, "pachas": 50, "pachaas": 50,
         "chhappan": 56, "chappan": 56, "saath": 60, "chaurasi": 84, "nabbe": 90, "aadha": 0.5, "adha": 0.5,
         "sava": 1.25, "dedh": 1.5, "dhai": 2.5, "dhaai": 2.5, "adhai": 2.5}
ENGLISH = {"zero ज़ीरो": 0, "one वन": 1, "two टू टु": 2, "three थ्री": 3, "four फोर": 4, "five फाइव": 5, "six सिक्स": 6,
           "seven सेवन": 7, "eight एट ऐट": 8, "nine नाइन": 9, "ten टेन": 10, "eleven इलेवन": 11, "twelve ट्वेल्व": 12,
           "fifteen फिफ्टीन": 15, "twenty ट्वेंटी ट्वेन्टी": 20, "thirty थर्टी": 30, "forty फोर्टी": 40,
           "fifty फिफ्टी": 50, "sixty सिक्स्टी": 60, "seventy सेवेंटी सेवंटी": 70, "eighty एटी ऐटी": 80,
           "ninety नाइंटी नाइनटी": 90, "half हाफ": 0.5}
TIMES = {"सौ sau so hundred हंड्रेड हंड्रड": 100, "हज़ार hazaar hazar thousand थाउज़ेंड थाउजेंड": 1000}
JOINERS = {"साढ़े saadhe sadhe": 0.5, "पौने paune": -0.25}


def plain(text: str) -> str:
    """One spelling for what people and Prisma write in several ways: nukta dots, nasal marks, ट्ठाइस, digits."""
    text = unicodedata.normalize("NFD", text.lower()).replace("\u093c", "").replace("\u0901", "\u0902")
    text = re.sub("[\u200b-\u200d]", "", text).replace("ठ्ठ", "ट्ठ").replace("इस", "ईस").replace("छ:", "छः")
    return text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))


def spread(table: dict) -> dict:
    """{'one वन': 1} -> {'one': 1, 'वन': 1}, in plain spelling."""
    return {plain(word): value for words, value in table.items() for word in words.split()}


ENGLISH_VALUE, TIMES_VALUE, JOINER_VALUE = spread(ENGLISH), spread(TIMES), spread(JOINERS)
WORD_VALUE = (spread({w: n for n, w in enumerate(HINDI_0_99)}) | spread(OTHER_SPELLINGS) | spread(FRACTIONS)
              | spread(ROMAN) | ENGLISH_VALUE)
POINT = set(plain("point पॉइंट पॉइन्ट प्वाइंट दशमलव").split())


def number_words(n: int) -> str:
    """319 -> 'तीन सौ उन्नीस'. Works from 0 to 99,999."""
    if not 0 <= n <= 99999:
        raise ValueError(f"Can't say {n} in words. Use a whole number from 0 to 99999.")
    thousands, rest = divmod(n, 1000)
    hundreds, units = divmod(rest, 100)
    words = [HINDI_0_99[thousands], "हज़ार"] if thousands else []
    if hundreds:
        words += [HINDI_0_99[hundreds], "सौ"]
    if units or not words:
        words.append(HINDI_0_99[units])
    return " ".join(words)


def gb_words(gb: float) -> str:
    """1.5 -> 'डेढ़ जीबी', 2.5 -> 'ढाई जीबी', 3.5 -> 'साढ़े तीन जीबी'."""
    whole, half = int(gb), gb != int(gb)
    if not half:
        words = number_words(whole)
    else:
        words = {0: "आधा", 1: "डेढ़", 2: "ढाई"}.get(whole) or f"साढ़े {number_words(whole)}"
    return f"{words} जीबी"


def heard_numbers(text: str) -> set[float]:
    """Every number in what the caller said: digits (350), Hindi (साढ़े तीन सौ) or English (three fifty).

    Generous on purpose. It only decides whether the model may use a number, so both ends of "दो-तीन घंटे"
    and both halves of "28 नहीं, 84" are in it, and the model's choice between them stands.
    """
    found: set[float] = set()
    text = plain(text)
    for group in re.findall(r"\d+(?:,\d+)+", text):  # "1,299" is one number, "28,350" may be two
        if int(group.split(",")[0]) > 9:
            found |= {float(part) for part in group.split(",")}
    text = re.sub(r"(?<=\d),(?=\d)", "", text)
    text = re.sub("(and|एंड) (a |अ )?(half|हाफ)", "andahalf", text)
    words = re.findall(r"\d+(?:\.\d+)?|[\u0900-\u0963]+|[a-z]+", text)
    current, thousands, add, before, last = None, 0.0, 0.0, None, ""
    small, tens = None, None  # the last word's own value, and the last one that was an English 20, 30 ... 90

    def close() -> None:
        nonlocal current, thousands, add, before, last, tens
        if current is not None or thousands:
            found.add(round(thousands + (current or 0), 2))
        current, thousands, add, before, last, tens = None, 0.0, 0.0, None, "", None

    skip = 0
    for i, word in enumerate(words):
        if skip:
            skip -= 1
            continue
        value = float(word) if word[0].isdigit() else WORD_VALUE.get(word)
        following = words[i + 1] if i + 1 < len(words) else ""
        if word in JOINER_VALUE:
            close()
            add = JOINER_VALUE[word]
        elif word in POINT and last == "number":
            digits = ""
            for later in words[i + 1:]:
                digit = later if later.isdigit() else str(WORD_VALUE.get(later, ""))
                if not digit.isdigit() or len(digit) > 1:
                    break
                digits, skip = digits + digit, skip + 1
            current = float(f"{current:g}.{digits or 0}")
        elif value is not None:
            english = word in ENGLISH_VALUE
            if last == "number" and small == 1.25:  # "सवा दो" is 2.25
                current = value + 0.25
            elif last == "number" and english and tens and 0 < value < 10:  # "twenty eight"
                current, value = current + value, 0
            elif last == "number" and english and small in range(1, 10) and value >= 10:  # "three fifty"
                current = current * 100 + value
            elif last == "number":  # "तीन चार": two numbers, and "तीन चार सौ" is 300 and 400
                earlier = current
                close()
                current, before = value, earlier
            elif last == "hundred" and following in TIMES_VALUE:  # "तीन सौ चार सौ"
                close()
                current = value
            else:
                current = (current or 0) + value + add
            add, last, small = 0.0, "number", value
            tens = value if english and value in range(20, 100, 10) else None
        elif word in TIMES_VALUE:
            size = TIMES_VALUE[word]
            if before:
                found.add(before * size)
            if last == "hundred" and size == 100:
                close()
            amount = (current or 1) * size
            if size == 1000:
                thousands, current, last = amount, None, "thousand"
            else:
                current, last = amount, "hundred"
            before = None
        elif word == "andahalf" and last == "number":
            current += 0.5
        elif not (word == "and" and last in ("hundred", "thousand")):
            close()
    close()
    said = set(found)
    # The same amounts in the units the form uses. A recharge "month" is 28 days.
    if re.search("मही|महि|माह|मंथ|mahin|month", text):
        found |= {n * 28 for n in said if n <= 12} | {28.0}
    if re.search("हफ्त|सप्ताह|वीक|haft|week", text):
        found |= {n * 7 for n in said if n <= 52} | {7.0}
    if re.search(r"\bसाल|\bईयर|\bsaal|\byear", text):
        found |= {n * 365 for n in said if n in (1, 2)} | {365.0}
    if re.search("मिनट|minute|\\bmin", text):
        found |= {round(n / 60, 2) for n in said}
        found |= {round(h + m / 60, 2) for h in said for m in said if h < 24 and m < 60}  # "एक घंटा बीस मिनट"
    if re.search("एमबी|मेगाबाईट|\\bmb|\\dmb|megabyte", text):
        found |= {round(n / 1000, 2) for n in said}
    if len(re.findall("घंट|ghant|hour", text)) > 1 and not re.search("नही|nahi|\\bno", text):
        found.add(round(sum(said), 2))  # "दो घंटे सुबह और एक घंटा शाम" is 3 a day
    return found


def not_per_day(text: str) -> bool:
    """'महीने में 40 जीबी': an amount for a month or a week, not for a day."""
    return bool(re.search(r"(मही|महि|हफ्त|mahin|haft|month|week)\S*\s+(में|मे|mein|me)(\s|$)|(per|a) (month|week)|monthly|weekly",
                          plain(text)))


# ---------------------------------------------------------------------------
# The plans: read, checked, and picked by Python
# ---------------------------------------------------------------------------
def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} is not valid JSON: {err}") from None


def load_shop(path: Path) -> dict:
    """Read plans.json and check all of it before anything is paid for."""
    shop = load_json(path)
    check_voice(shop["voice"], path.name)
    for field in ("greeting", "goodbye"):
        check_tags(shop[field])
    if not re.search(r"एआई|ए आई|\bAI\b", shop["greeting"]):
        raise ValueError(f"The greeting in {path.name} must tell the caller they are talking to an AI (एआई).")
    for field in ("gb_per_video_hour", "gb_for_everything_else"):
        if not isinstance(shop[field], (int, float)) or not 0 <= shop[field] <= 10:
            raise ValueError(f"{field} in {path.name} must be a number from 0 to 10.")
    if not shop["plans"]:
        raise ValueError(f"{path.name} has no plans. Add at least one.")
    seen = set()
    for plan in shop["plans"]:
        pid, price, days, gb = plan["id"], plan["price_rupees"], plan["days"], plan["data_gb_per_day"]
        if pid in seen:
            raise ValueError(f"Two plans in {path.name} have the id '{pid}'. Give each plan its own id.")
        seen.add(pid)
        check_tags(plan["name_hi"])
        if type(price) is not int or not 1 <= price <= 99999:
            raise ValueError(f"Plan '{pid}': price_rupees must be a whole number from 1 to 99999, without quotes.")
        if type(days) is not int or not 1 <= days <= 999:
            raise ValueError(f"Plan '{pid}': days must be a whole number from 1 to 999, without quotes.")
        if type(gb) not in (int, float) or not 0.5 <= gb <= 99 or gb * 2 != int(gb * 2):
            raise ValueError(f"Plan '{pid}': data_gb_per_day must be a number in steps of 0.5, such as 1, 1.5 or 2.")
    return shop


def pick_plan(shop: dict, usage: dict) -> tuple[dict, str]:
    """The cheapest plan that covers the usage. Returns the plan and 'fits', 'over budget' or 'closest'."""
    plans = shop["plans"]
    need = usage["data_gb"] - 1e-9
    enough = [p for p in plans if p["data_gb_per_day"] >= need and p["days"] >= usage["days"]]
    if enough:
        plan = min(enough, key=lambda p: (p["price_rupees"], -p["data_gb_per_day"]))
        budget = usage.get("budget_rupees")
        return plan, "over budget" if budget and plan["price_rupees"] > budget else "fits"
    # No plan covers it: the longest ones that come close, then the most data, then the lowest price.
    days = min(usage["days"], max(p["days"] for p in plans))
    longest = [p for p in plans if p["days"] >= days]
    return min(longest, key=lambda p: (-p["data_gb_per_day"], p["price_rupees"])), "closest"


OPENING = {
    "fits": "आपके लिए {name} प्लान ठीक रहेगा।",
    "over budget": "इतने इस्तेमाल वाला प्लान आपके बजट से ऊपर है। ऐसा सबसे सस्ता प्लान {name} है।",
    "closest": "इतने इस्तेमाल वाला कोई प्लान हमारे पास नहीं है। सबसे नज़दीकी प्लान {name} है।",
}


def price_words(plan: dict) -> str:
    return f"{number_words(plan['price_rupees'])} रुपये"


def plan_line(plan: dict, fit: str) -> str:
    """The sentence the caller hears. Every number in it comes from plans.json."""
    return (f"{OPENING[fit].format(name=plan['name_hi'])} रोज़ {gb_words(plan['data_gb_per_day'])} डेटा, "
            f"{number_words(plan['days'])} दिन, और अनलिमिटेड कॉल। <pauses> कीमत है {price_words(plan)}। "
            "क्या यह प्लान ठीक है?")


class Advisor:
    """One caller's usage so far, and what the bot says next. No AI model and no network in here."""

    LIMITS = {"data_gb_per_day": (0.1, 50), "video_hours_per_day": (0.1, 24),
              "days": (1, 999), "budget_rupees": (10, 99999)}

    def __init__(self, shop: dict):
        self.shop = shop
        self.usage: dict = {}
        self.plan: dict | None = None
        self.fit = ""
        self.quoted: set[str] = set()  # plans whose price the caller has heard
        self.accepted = False

    def question(self, field: str) -> str:
        if field == "days":
            days = [number_words(d) for d in sorted({p["days"] for p in self.shop["plans"]})]
            choices = f"{', '.join(days[:-1])} या {days[-1]}" if len(days) > 1 else days[0]
            return f"रिचार्ज कितने दिन का चाहिए? {choices} दिन?"
        if field == "budget_rupees":
            return "आपका बजट कितने रुपये तक का है?"
        return "आप रोज़ कितने घंटे वीडियो देखते हैं, या कितने जीबी डेटा इस्तेमाल करते हैं?"

    def next_line(self) -> str:
        """Ask for what is missing, or say the plan and its price."""
        for field in ("data_gb", "days"):
            if field not in self.usage:
                return self.question(field)
        self.plan, self.fit = pick_plan(self.shop, self.usage)
        self.quoted.add(self.plan["id"])
        return plan_line(self.plan, self.fit)

    def note(self, args: dict, caller_words: str) -> str:
        """Take what the model noted from the caller's words. Returns the line to say."""
        heard, changed, unsure = heard_numbers(caller_words), False, ""
        known = {v for source in (self.usage, self.plan or {}) for v in source.values() if type(v) in (int, float)}
        for field, (low, high) in self.LIMITS.items():
            try:
                value = float(args.get(field) or 0)
            except (TypeError, ValueError):
                value = 0.0
            if not value:
                continue
            # A number the caller didn't say this time is never used. Evon often repeats numbers from
            # earlier in the call, which is harmless. Any other one is a mishearing, so it is asked again.
            if round(value, 2) not in heard and value in known:
                continue
            per_month = field in ("data_gb_per_day", "video_hours_per_day") and not_per_day(caller_words)
            if round(value, 2) not in heard or per_month or not low <= value <= high:
                unsure = unsure or field
                continue
            changed = True
            if field == "video_hours_per_day":
                self.usage["video_hours"] = value
                if not args.get("data_gb_per_day"):
                    self.usage["data_gb"] = round(value * self.shop["gb_per_video_hour"]
                                                  + self.shop["gb_for_everything_else"], 2)
            elif field == "data_gb_per_day":
                self.usage["data_gb"] = value
            else:
                self.usage[field] = int(value) if value == int(value) else value
        if unsure:
            return "माफ़ कीजिए, संख्या साफ़ सुनाई नहीं दी। " + self.question(unsure)
        action = args.get("action")
        if action == "accept" and self.plan:
            plan, fit = pick_plan(self.shop, self.usage)
            if plan["id"] in self.quoted:  # never close on a price the caller hasn't heard
                self.plan, self.fit, self.accepted = plan, fit, True
                return (f"ठीक है, {plan['name_hi']} प्लान, {number_words(plan['days'])} दिन, "
                        f"कीमत {price_words(plan)}। {self.shop['goodbye']}")
        if action == "other" and not changed:
            return "माफ़ कीजिए, यहाँ सिर्फ़ रिचार्ज प्लान चुनने में मदद मिलती है। " + self.next_line()
        return self.next_line()


# ---------------------------------------------------------------------------
# Evon: notes what the caller said, by calling one tool. It never writes a word the caller hears.
# ---------------------------------------------------------------------------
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


SYSTEM = (
    "A caller is choosing a mobile recharge plan in Hindi. After each caller turn, call caller_said once. "
    "Fill only what the caller said in the latest turn. Never guess a number, never repeat an old one. "
    "डेढ़ is 1.5, ढाई is 2.5, साढ़े तीन सौ is 350. One month (महीना) is 28 days. "
    "action: usage = gives or changes data, hours, days or budget, or asks about another plan; "
    "accept = agrees to take a plan; repeat = wants the plan or price again; other = anything else."
)


def caller_said_tool(handler):
    from pipecat.adapters.llm.schemas.function_schema import FunctionSchema

    return FunctionSchema(
        name="caller_said",
        description="Note what the caller said in the latest turn.",
        properties={
            "action": {"type": "string", "enum": ["usage", "accept", "repeat", "other"]},
            "data_gb_per_day": {"type": "number", "description": "GB of data a day"},
            "video_hours_per_day": {"type": "number", "description": "hours of video a day"},
            "days": {"type": "integer", "description": "how many days the recharge should last"},
            "budget_rupees": {"type": "integer", "description": "the most the caller wants to pay"},
        },
        required=["action"],
        handler=handler,
    )


# ---------------------------------------------------------------------------
# The Pipecat pipeline. It takes any Pipecat transport: the file caller below, a browser or a phone line.
# ---------------------------------------------------------------------------
def build_call(transport, shop: dict, session, on_turn=None, extra: tuple = ()):
    """transport -> Prisma -> turn detection -> Evon -> fixed lines only -> Timbre 3 -> transport."""
    from pipecat.audio.vad.silero import SileroVADAnalyzer
    from pipecat.audio.vad.vad_analyzer import VADParams
    from pipecat.frames.frames import (EndFrame, FunctionCallResultProperties, FunctionCallsStartedFrame,
                                       LLMFullResponseEndFrame, LLMFullResponseStartFrame, LLMTextFrame,
                                       TTSSpeakFrame)
    from pipecat.pipeline.pipeline import Pipeline
    from pipecat.pipeline.worker import PipelineParams, PipelineWorker
    from pipecat.processors.aggregators.llm_context import LLMContext
    from pipecat.processors.aggregators.llm_response_universal import (LLMContextAggregatorPair,
                                                                       LLMUserAggregatorParams)
    from pipecat.processors.frame_processor import FrameProcessor
    from pipecat.services.openai.llm import OpenAILLMService
    from pipecat.transcriptions.language import Language
    from pipecat_gnani import GnaniHttpSTTService, GnaniTTSService

    advisor = Advisor(shop)
    key = os.environ["GNANI_API_KEY"].strip()

    class FixedLinesOnly(FrameProcessor):
        """Drops any text the model writes, so only lines built by Python reach the voice."""

        noted = False

        async def process_frame(self, frame, direction):
            await super().process_frame(frame, direction)
            if isinstance(frame, LLMTextFrame):
                return
            if isinstance(frame, LLMFullResponseStartFrame):
                self.noted = False
            elif isinstance(frame, FunctionCallsStartedFrame):
                self.noted = True
            await self.push_frame(frame, direction)
            if isinstance(frame, LLMFullResponseEndFrame) and not self.noted:
                await self.push_frame(TTSSpeakFrame("माफ़ कीजिए, ठीक से सुनाई नहीं दिया। फिर से बोलिए।"))

    async def caller_said(params):
        words = [m["content"] for m in params.context.get_messages()
                 if m.get("role") == "user" and isinstance(m.get("content"), str)]
        args = dict(params.arguments)
        line = advisor.note(args, words[-1] if words else "")
        await params.llm.push_frame(TTSSpeakFrame(line))
        if on_turn:
            on_turn(words[-1] if words else "", args, line, advisor)
        # run_llm=False: the caller has their answer, so the model isn't asked to add to it.
        await params.result_callback({"noted": True}, properties=FunctionCallResultProperties(run_llm=False))
        if advisor.accepted:
            await params.llm.push_frame(EndFrame())  # hangs up after the goodbye has played

    # Segmented: only the caller's speech is sent to Prisma, so silence and the bot's own turns aren't billed.
    stt = GnaniHttpSTTService(
        api_key=key, aiohttp_session=session,
        settings=GnaniHttpSTTService.Settings(model=STT_MODEL, language=Language.HI_IN, format="transcribe"))
    llm = OpenAILLMService(
        api_key=llm_api_key(), base_url=os.environ["LLM_BASE_URL"].strip(),
        settings=OpenAILLMService.Settings(model=os.environ["LLM_MODEL"].strip(), system_instruction=SYSTEM,
                                           temperature=0.0, max_tokens=120, extra=thinking_off()))
    tts = GnaniTTSService(
        api_key=key,
        settings=GnaniTTSService.Settings(model=MODEL, voice=shop["voice"], language=Language.HI_IN))
    # Evon takes tool_choice "required" only when there is exactly one tool.
    context = LLMContext(tools=[caller_said_tool(caller_said)],
                         tool_choice="required")
    aggregators = LLMContextAggregatorPair(
        context, user_params=LLMUserAggregatorParams(vad_analyzer=SileroVADAnalyzer(
            params=VADParams(stop_secs=PAUSE))))
    pipeline = Pipeline([transport.input(), stt, aggregators.user(), llm, FixedLinesOnly(), tts,
                         transport.output(), *extra, aggregators.assistant()])
    worker = PipelineWorker(pipeline, params=PipelineParams(audio_in_sample_rate=RATE_IN,
                                                            audio_out_sample_rate=RATE_OUT))
    return worker, advisor


# ---------------------------------------------------------------------------
# A caller made of recordings, as a Pipecat transport. No microphone, account or phone line.
# ---------------------------------------------------------------------------
def read_clip(path: Path) -> bytes:
    with wave.open(str(path), "rb") as w:
        if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, RATE_IN):
            raise ValueError(f"{path.name} must be a 16-bit mono WAV at {RATE_IN} Hz. Convert it with: "
                             f"ffmpeg -i {path.name} -ac 1 -ar {RATE_IN} new.wav")
        seconds = w.getnframes() / RATE_IN
        if not 0.3 <= seconds <= 30:
            raise ValueError(f"{path.name} is {seconds:.1f} s. Each caller turn must be 0.3 to 30 seconds.")
        return w.readframes(w.getnframes())


def file_caller(clips: list[bytes], delays: list[float], hang_up):
    """Plays one clip each time the bot stops talking, and times how long the bot takes to answer."""
    from pipecat.frames.frames import (BotStartedSpeakingFrame, BotStoppedSpeakingFrame, InputAudioRawFrame,
                                       OutputAudioRawFrame)
    from pipecat.transports.base_input import BaseInputTransport
    from pipecat.transports.base_output import BaseOutputTransport
    from pipecat.transports.base_transport import BaseTransport, TransportParams

    chunk = RATE_IN // 50 * 2  # 20 ms of 16-bit audio, like a phone line sends

    class Caller(BaseInputTransport):
        async def start(self, frame):
            await super().start(frame)
            self.bot_done, self.spoke_at = asyncio.Event(), None
            await self.set_transport_ready(frame)
            self.playing = self.create_task(self.play())

        async def stop(self, frame):
            await self.cancel_task(self.playing)
            await super().stop(frame)

        async def cancel(self, frame):
            await self.cancel_task(self.playing)
            await super().cancel(frame)

        async def process_frame(self, frame, direction):
            await super().process_frame(frame, direction)
            if isinstance(frame, BotStartedSpeakingFrame) and self.spoke_at:
                delays.append(time.monotonic() - self.spoke_at)
                self.spoke_at = None
            elif isinstance(frame, BotStoppedSpeakingFrame) and not self.spoke_at:
                self.bot_done.set()

        async def play(self):
            """A steady stream in real time: the caller's words, or silence while the bot talks."""
            silence, queue, turn = bytes(chunk), b"", 0
            due = asked = time.monotonic()
            while True:
                if queue:
                    part, queue = queue[:chunk].ljust(chunk, b"\0"), queue[chunk:]
                    if not queue:
                        self.spoke_at = asked = time.monotonic()
                        self.bot_done.clear()  # an answer cut off by this clip doesn't count
                else:
                    part = silence
                    if self.bot_done.is_set():
                        self.bot_done.clear()
                        if turn == len(clips):
                            await hang_up(None)
                        else:
                            queue, turn = bytes(chunk * 25) + clips[turn], turn + 1  # half a second to think
                    elif time.monotonic() - asked > ANSWER_TIMEOUT + 30 * (self.spoke_at is None):
                        await hang_up(f"The bot did not answer caller turn {turn} in time. Run it again. If it "
                                      "happens every time, check that the recording has clear speech in it.")
                        asked = float("inf")
                await self.push_audio_frame(InputAudioRawFrame(audio=part, sample_rate=RATE_IN, num_channels=1))
                due += 0.02
                await asyncio.sleep(max(0, due - time.monotonic()))

    class Earpiece(BaseOutputTransport):
        due = 0.0

        async def start(self, frame):
            await super().start(frame)
            await self.set_transport_ready(frame)

        async def write_frame(self, frame) -> bool:
            if not isinstance(frame, OutputAudioRawFrame):
                return False
            # Take as long as a speaker would, or the whole reply would be "played" at once.
            self.due = max(self.due, time.monotonic()) + len(frame.audio) / 2 / frame.sample_rate
            await asyncio.sleep(max(0, self.due - time.monotonic()))
            return True

    class FileTransport(BaseTransport):
        def __init__(self):
            super().__init__()
            params = TransportParams(audio_in_enabled=True, audio_out_enabled=True)
            self._in, self._out = Caller(params), Earpiece(params)

        def input(self):
            return self._in

        def output(self):
            return self._out

    return FileTransport()


def explain(problem: str) -> str:
    """One plain sentence for an error from inside the pipeline."""
    problem = " ".join(problem.split())[:300]
    if re.search(r"\b(401|403)\b", problem):
        return f"Gnani refused the key ({problem}). Check GNANI_API_KEY, and that your key has LLM access."
    if re.search(r"\b429\b", problem):
        return f"Gnani is busy, or your key has reached its limit ({problem}). Try again in a minute."
    return f"The call stopped: {problem}"


async def run_call(clips: list[bytes], shop: dict, out: Path) -> dict:
    import aiohttp
    from pipecat.frames.frames import MetricsFrame, TTSSpeakFrame
    from pipecat.metrics.metrics import LLMUsageMetricsData, TTSUsageMetricsData
    from pipecat.observers.base_observer import BaseObserver
    from pipecat.processors.audio.audio_buffer_processor import AudioBufferProcessor
    from pipecat.workers.runner import WorkerRunner

    totals = {"evon_calls": 0, "evon_input_tokens": 0, "evon_output_tokens": 0, "timbre_characters": 0}
    turns, delays, problems = [], [], []

    class Meter(BaseObserver):
        """Adds up what the services report, for the summary line."""

        async def on_push_frame(self, data):
            for item in data.frame.data if isinstance(data.frame, MetricsFrame) else []:
                if isinstance(item, LLMUsageMetricsData):
                    totals["evon_calls"] += 1
                    totals["evon_input_tokens"] += item.value.prompt_tokens
                    totals["evon_output_tokens"] += item.value.completion_tokens
                elif isinstance(item, TTSUsageMetricsData):
                    totals["timbre_characters"] += item.value

    def on_turn(heard: str, noted: dict, line: str, advisor: Advisor) -> None:
        plan = advisor.plan
        turns.append({"heard": heard, "noted": noted, "said": line, "plan": plan and plan["id"]})
        print(f"  t{len(turns)}  caller  {heard}\n      noted   {json.dumps(noted, ensure_ascii=False)}\n"
              f"      bot     {shown(line)}", flush=True)

    async def hang_up(problem: str | None) -> None:
        if problem:
            problems.append(problem)
            await worker.cancel()
        else:
            await worker.stop_when_done()

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
        recorder = AudioBufferProcessor(sample_rate=RATE_OUT, num_channels=1, auto_start_recording=True)
        worker, advisor = build_call(file_caller(clips, delays, hang_up), shop, session, on_turn, (recorder,))
        worker.add_observer(Meter(observe_every_push=False))

        @recorder.event_handler("on_audio_data")
        async def save(_, audio, sample_rate, channels):
            with wave.open(str(out / "call.wav"), "wb") as w:
                w.setnchannels(channels)
                w.setsampwidth(2)
                w.setframerate(sample_rate)
                w.writeframes(audio)

        @worker.event_handler("on_pipeline_error")
        async def failed(_, frame):
            if not problems:
                problems.append(explain(frame.error))
                await worker.cancel()

        print(f"      bot     {shown(shop['greeting'])}", flush=True)
        await worker.queue_frame(TTSSpeakFrame(shop["greeting"]))
        runner = WorkerRunner(handle_sigint=False)
        await runner.add_workers(worker)
        await runner.run()
    if problems:
        raise ValueError(problems[0])
    for turn, delay in zip(turns, delays):
        turn["answered_after_s"] = round(delay, 1)
    return {"accepted": advisor.accepted, "plan": advisor.plan, "fit": advisor.fit, "usage": advisor.usage,
            "turns": turns, "billed": totals}


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def cmd_pick(args) -> None:
    shop = load_shop(args.plans)
    if args.data is None and args.hours is None:
        raise ValueError("Give --data (GB a day) or --hours (hours of video a day).")
    data = args.data if args.data is not None else round(
        args.hours * shop["gb_per_video_hour"] + shop["gb_for_everything_else"], 2)
    if data <= 0 or args.days <= 0 or (args.data is None and args.hours <= 0):
        raise ValueError("Data, hours and days must be more than 0.")
    plan, fit = pick_plan(shop, {"data_gb": data, "days": args.days, "budget_rupees": args.budget})
    print(f"  needs   {data:g} GB a day for {args.days} days" + (f", up to ₹{args.budget}" if args.budget else ""))
    print(f"  plan    {plan['id']}: {plan['data_gb_per_day']:g} GB a day, {plan['days']} days, "
          f"₹{plan['price_rupees']} ({fit})")
    print(f"  says    {shown(plan_line(plan, fit))}")


def cmd_make_sample(args) -> None:
    keep_sample(args.out, HERE / "sample_caller", args.force)
    script = load_json(args.sample)
    check_voice(script["voice"], args.sample.name)
    for turn in script["turns"]:
        check_tags(turn["text"])
    client, billable = TimbreClient(), 0
    for turn in script["turns"]:
        path = args.out / f"{turn['id']}.wav"
        client.synthesize(turn["text"], voice=script["voice"], language=script["language"],
                          audio_config=AudioConfig(sample_rate=RATE_IN), output_file=path)
        billable += len(turn["text"])
        with wave.open(str(path), "rb") as w:
            print(f"  {path.name:<10} {w.getnframes() / w.getframerate():>5.1f}s")
    print(f"Saved {len(script['turns'])} caller turns to {args.out}. Billable characters: {billable}.")


def cmd_call(args) -> None:
    shop = load_shop(args.plans)
    paths = sorted(args.caller.glob("*.wav"))
    if not paths:
        raise ValueError(f"No .wav files in {args.caller}. Run make-sample first, or check the --caller folder.")
    clips = [read_clip(p) for p in paths]
    missing = [name for name in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(name, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file (see .env.example).")
    TimbreClient()  # checks the key's shape before the call starts
    llm_api_key()
    try:
        from loguru import logger  # Pipecat's own log

        logger.remove()
        if args.debug:
            logger.add(sys.stderr, level="DEBUG")
        import pipecat_gnani  # noqa: F401
    except ImportError as err:
        raise ValueError(f"{err}. Run Step 2 again: python -m pip install -r requirements.txt") from None
    args.out.mkdir(parents=True, exist_ok=True)
    print(f"Calling {shop['operator']} with {len(clips)} caller turns. This runs in real time.")
    result = asyncio.run(run_call(clips, shop, args.out))
    result["billed"]["prisma_seconds"] = round(sum(len(c) for c in clips) / 2 / RATE_IN, 1)
    (args.out / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    billed, plan = result["billed"], result["plan"]
    if plan:
        state = "accepted" if result["accepted"] else "offered, not accepted"
        print(f"Plan: {plan['id']}, ₹{plan['price_rupees']} ({state}).")
    else:
        print("Plan: none, because the caller did not give their data use and days.")
    waits = [t["answered_after_s"] for t in result["turns"] if "answered_after_s" in t]
    if waits:
        print(f"Bot answered {min(waits):.1f} to {max(waits):.1f} s after the caller stopped.")
    print(f"Saved the call to {args.out}. Billable characters: {billed['timbre_characters']}. "
          f"Prisma audio: about {billed['prisma_seconds']} s. Evon: {billed['evon_calls']} call(s), "
          f"{billed['evon_input_tokens'] + billed['evon_output_tokens']} tokens.")
    expect = load_json(HERE / "sample_caller.json").get("expect")
    if expect and args.caller.resolve() == (HERE / "sample_caller").resolve() and args.plans == HERE / "plans.json":
        ok = result["accepted"] and [plan["id"], plan["price_rupees"]] == [expect["plan"], expect["price_rupees"]]
        print(f"Check: {'OK' if ok else 'WRONG'}, the sample caller should end with {expect['plan']} "
              f"at ₹{expect['price_rupees']}.")
        if not ok:
            sys.exit(1)


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Hindi and ₹ in any Windows terminal
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("pick", help="try the plan rules without a call (free)")
    p.add_argument("--data", type=float, help="GB of data a day")
    p.add_argument("--hours", type=float, help="hours of video a day, used when --data is not given")
    p.add_argument("--days", type=int, required=True, help="how many days the recharge should last")
    p.add_argument("--budget", type=int, help="the most the caller wants to pay, in rupees")
    p.add_argument("--plans", type=Path, default=HERE / "plans.json")
    p.set_defaults(run=cmd_pick)
    m = sub.add_parser("make-sample", help="voice the sample caller with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_caller.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_caller")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    m.set_defaults(run=cmd_make_sample)
    c = sub.add_parser("call", help="run one call through Pipecat, with recordings as the caller")
    c.add_argument("--caller", type=Path, default=HERE / "sample_caller", help="folder of .wav files, one per turn")
    c.add_argument("--plans", type=Path, default=HERE / "plans.json")
    c.add_argument("--out", type=Path, default=HERE / "out")
    c.add_argument("--debug", action="store_true", help="show Pipecat's own log")
    c.set_defaults(run=cmd_call)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    run(main)
```

</details>
