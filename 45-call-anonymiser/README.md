# Anonymise recorded calls for sharing

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn real customer calls into recordings you can share for training: every turn is written down, names, phone numbers, account numbers and OTPs are swapped for made-up ones, each person is re-voiced in a different voice, and the result is checked so that no real detail can still be heard.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 31 seconds: first 15 seconds of an original call, where a customer gives his name, Rajesh Kumar, and his mobile number; then a pause; then the same moment from the anonymised call, in two new voices, with the name Manoj Singh and a different mobile number.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹1.90 for the two sample calls (707 characters spoken, 112 seconds listened to). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. No coding, but you list each call and the names you know in a settings file. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | Nothing for the sample: two made-up calls are included. Your own calls must be **stereo**, with the agent on one side and the customer on the other ([why](#add-your-own-calls)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [What it can't catch](#what-it-cant-catch)
9. [Put it in your call pipeline](#put-it-in-your-call-pipeline)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Privacy](#privacy)
14. [Cost](#cost)
15. [Next steps](#next-steps)

## What this does, in plain words

The training team at a made-up bank's call centre wants new agents to hear real calls: a lost card, a loan question, an angry customer. But real calls carry the customer's voice, name, mobile number and account number, so they can't be passed around. This program **makes a copy of each call that sounds like the original conversation but belongs to nobody.**

**You give it:**

| What | What's in it | Example |
|---|---|---|
| **Recorded calls** | Stereo WAV files, agent on the left, customer on the right, as most call-centre recorders save them. Two sample calls are included. | `sample_calls/call_01.wav` |
| **A list of the calls** ([calls.json](calls.json)) | Each call's file, the names you already know from your CRM (the customer and the agent), which new voice each person gets, and the made-up names to use instead of real ones. | `{"name": "राजेश कुमार", "gender": "male"}` |

**For each call:**

| Step | Who does it | What happens |
|---|---|---|
| 1. Split | **The program** | Finds each turn: where the agent talks on the left channel and the customer on the right. |
| 2. Write down | **Prisma** (Gnani's speech-to-text: it turns speech into written text) | Writes down every turn. The names you know go with it, so Prisma spells them the way your list does. |
| 3. Replace | **Plain rules in the program, no AI model** | Finds names, mobile numbers, account numbers, OTPs, Aadhaar-length numbers, emails and PAN numbers, said as Hindi words or written as digits, and swaps each for a made-up one of the same kind. The same real detail always gets the same fake, so the conversation still makes sense. Amounts are kept. |
| 4. Re-voice | **Timbre 3** (Gnani's text-to-speech: it turns written text into speech) | Speaks every turn again in a new voice, one voice per person, with the same pauses between turns. The result is a stereo call again. |
| 5. Check | **Prisma again** | Listens to the new call. If any real detail can still be heard, the call is **held back**, not marked shareable. |

**You get:**

| You get | What it is |
|---|---|
| **anonymised.wav** for each call | The new call: same conversation, new voices, made-up details. Agent left, customer right. |
| **transcript.txt** | What is said in the new call, with every made-up detail marked in `[brackets]`. |
| **report.csv** | One row per call: how many details of each kind were replaced, how many could still be heard, and whether it's shareable. |

**The real details are never saved.** The program keeps them in memory just long enough to check the new call, and writes only the made-up ones to disk.

## Why is the sample in Hindi?

The sample calls are from a made-up bank and loan company in north India, where many customers call in Hindi. The rules that find numbers know Hindi number words (शून्य to निन्यानबे) and English digit words (zero to nine), and the made-up names are Hindi names.

| What | What to expect |
|---|---|
| **Calls in Hindi** (`"language": "hi-IN"`) | **Recommended.** This is what the sample uses and what was tested. |
| **Calls in Hinglish**, with English words and digits mixed in | **Should work**, because digits and English digit words are read too. Not tested on real Hinglish calls. |
| **Calls in Marathi, Tamil, Telugu, Kannada, Malayalam, Bengali or Gujarati** | **Not tested.** Digits said one by one are found, and made-up numbers are spoken in that language. Name phrases like "मेरा नाम ... है" are Hindi only, so list names in `known_names` ([more](#other-languages)). |

Write the made-up names and the known names in **Hindi script** (`राजेश कुमार`, not `Rajesh Kumar`), because that's how Prisma writes them down in a Hindi call. The voice reads exactly what it is given, so a name in Hindi script is said the right way. If Prisma writes a name in English letters instead ("Rajesh"), it is usually caught, because names are matched by how they sound. For a name with an unusual English spelling, add that spelling to the known names too, or to `ENGLISH_SPELLINGS` in the program.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `rajesh` in English letters and it turns into `राजेश` as you go.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [anonymise_calls.py](anonymise_calls.py) | **The program itself.** You run this. It has two commands: `anonymise` (make the shareable copies) and `make-sample` (make pretend calls). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [calls.json](calls.json) | **The calls to anonymise:** each file, the names you know, the new voices, and the made-up names to use. | **Yes**, for your own calls ([how](#list-your-calls)) |
| [sample_calls.json](sample_calls.json) | The script of the two made-up calls: who says what, in which voice. | Only to make your own pretend calls |
| `sample_calls/` | **The two sample calls**, stereo, at phone quality. Every person in them is a Timbre 3 voice, not a real person. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The shareable calls, the calls held back and the report are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. The free test in [Step 4](#step-4-test-it-for-free) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`45-call-anonymiser`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This runs the program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** Instead of listening, the pretend Prisma "hears" a short made-up call, one sentence per turn, with a name, a mobile number and an OTP in it, so the free test runs the real rules: finding the turns, replacing the details and re-voicing every turn. It tells you how many characters a real run would bill.

**4a. Test making the sample calls.** The test calls go into `out/test_calls`, so the real ones in `sample_calls/` are not touched:

**Windows:**

```powershell
python dry_run.py anonymise_calls.py make-sample --out out/test_calls
```

**Mac:**

```bash
python3 dry_run.py anonymise_calls.py make-sample --out out/test_calls
```

**You should see:**

```text
  call_01  agent      7.2s  नमस्ते, सिटी फ़र्स्ट बैंक से मैं प्रिया बोल रही हूँ। बताइए, मैं आपकी क्या मदद कर सकती हूँ?
  ...
Saved 2 stereo call(s) to out\test_calls (left: agent, right: customer). Billable characters: 725
[dry run] 14 request(s), 725 billable characters
```

**4b. Test anonymising those calls:**

**Windows:**

```powershell
python dry_run.py anonymise_calls.py anonymise --audio out/test_calls --out out/test
```

**Mac:**

```bash
python3 dry_run.py anonymise_calls.py anonymise --audio out/test_calls --out out/test
```

**You should see**, for the first call:

```text
Call call_01 (stereo, 40.5 s, 8 turns):
  00:00 agent     नमस्ते, मैं [रेखा] बोल रही हूँ। बताइए, क्या मदद करूँ?
  00:04 customer  मेरा नाम [मनोज] [सिंह] है। मेरा कार्ड खो गया है।
  00:08 agent     ठीक है [मनोज] जी। अपना मोबाइल नंबर बताइए।
  00:12 customer  [85893 00687]
  00:15 agent     मैंने ओटीपी भेजा है, बताइए।
  00:18 customer  ओटीपी है [305 790]।
  00:21 agent     कार्ड बंद हो गया है, फ़ीस 200 रुपये है।
  00:25 customer  ठीक है, धन्यवाद।
  replaced: 3 name, 1 otp, 1 phone
  leak check: 0 of 5 real details heard in the anonymised call -> shareable
  ...
Saved report.csv and 2 anonymised call(s) to out\test (2 shareable, 0 held back). Details replaced: 10. Billable characters: 523. Audio sent to Prisma: 102.4 s (60.6 s of calls, 41.8 s for the leak check)
[dry run] 42 request(s), 523 billable characters
```

**The pretend Prisma hears the same made-up call for both sample calls**, so the second call's lines are the same sentences with different fakes. That's expected. In the free test, the re-voiced turns are "heard" as a fixed sentence, so the leak check always passes; the real check happens in [Step 5](#step-5-anonymise-the-sample-calls). The audio files in `out/test` are just beeps. On a Mac, the folder names show `/` instead of `\`.

### Step 5: Anonymise the sample calls

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The two sample calls are already in `sample_calls/`, so you can go straight to anonymising them:

**Windows:**

```powershell
python anonymise_calls.py anonymise
```

**Mac:**

```bash
python3 anonymise_calls.py anonymise
```

This takes about a minute and costs about ₹1.90.

**You should see** each turn of the new call, with the time it starts and the made-up details in `[brackets]`, then what was replaced and the leak check. From a real run:

```text
Call call_01 (stereo, 36.3 s, 8 turns):
  00:00 agent     नमस्ते, CitiFirst Bank से मैं [रेखा] बोल रही हूँ, बताइये मैं आपकी क्या मदद कर सकती हूँ?
  00:06 customer  मेरा नाम [मनोज] [सिंह] है, मेरा डेबिट कार्ड खो गया है, उसे बंद करवाना है।
  00:11 agent     ठीक है [मनोज] जी, अपना रजिस्टर्ड मोबाइल नंबर बताइये।
  00:15 customer  [85893 00687]।
  00:22 agent     धन्यवाद, मैंने आपके नंबर पर एक ओटीपी भेजा है, कृपया बताइये।
  00:28 customer  ओ टी पी है [305 790]।
  00:32 agent     आपका कार्ड बंद कर दिया गया है, नया कार्ड सात दिन में पहुँच जाएगा, इसकी फीस दो सौ रुपये है।
  00:39 customer  ठीक है, धन्यवाद।
  replaced: 3 name, 1 otp, 1 phone
  leak check: 0 of 5 real details heard in the anonymised call -> shareable
Call call_02 (stereo, 25.2 s, 6 turns):
  00:00 agent     नमस्ते, ASALON लोन से मैं [मनोज] बोल रहा हूँ।
  00:04 customer  हाँ, मैं [अनीता] [यादव] बोल रही हूँ। मेरे लोन की अगली किस्त कितनी है?
  00:09 agent     [अनीता] जी, अपना लोन अकाउंट नंबर बताइये।
  00:13 customer  [6164 3237 06]
  00:19 agent     आपकी अगली किस्त 4,200 रुपये की है जो 15 January को कटेगी।
  00:25 customer  ठीक है, धन्यवाद।
  replaced: 1 account, 3 name
  leak check: 0 of 4 real details heard in the anonymised call -> shareable
Saved report.csv and 2 anonymised call(s) to out (2 shareable, 0 held back). Details replaced: 9. Billable characters: 707. Audio sent to Prisma: 112.4 s (52.5 s of calls, 59.9 s for the leak check)
```

**Every name, the mobile number, the OTP and the account number were replaced, and none of them could be heard in the new calls.** The fee and the instalment amount were kept, because `keep_amounts` is on. Some things to notice:

- **Prisma wrote "OTP" as three letters** ("ओ टी पी"). The number after it was still marked as an OTP, because the agent's question in the turn before said "ओटीपी".
- **The account number had no "account" word in the customer's own turn.** The agent's question before it did ("अपना लोन अकाउंट नंबर बताइए"), so it was marked as an account number.
- **The company names were kept** ("CitiFirst Bank", "ASALON लोन"). Only people's details are replaced. Prisma spelled the made-up company "आसान लोन्स" as "ASALON".
- **"name" counts name parts:** call_01 has three, प्रिया, राजेश and कुमार. Each part gets its own fake, so "राजेश जी" later in the call becomes "[मनोज] जी".

### Step 6: Look at the results

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **shareable/call_01/anonymised.wav** and so on | The new call, agent left and customer right. Safe to share. | Double-click it. With headphones you hear the two people on different sides. |
| **shareable/call_01/transcript.txt** | What is said in the new call, with the made-up details in `[brackets]`. | Any text editor. |
| **shareable/call_01/replacements.json** | Each made-up detail, its kind and the turn it's in. **The real values are not in it.** | Any text editor. |
| **held_back/...** | The same files for any call where a real detail could still be heard. **Don't share these.** | Listen, find the detail, and fix it ([how](#if-something-goes-wrong)). |
| **report.csv** | One row per call. | Double-click to open in Excel, or open it in Google Sheets. |

`report.csv` from the run above:

| call | turns | seconds | name | phone | account | otp | aadhaar | number | email | pan | details_replaced | details_heard_after | shareable | folder |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| call_01 | 8 | 40.8 | 3 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 5 | 0 | yes | shareable/call_01 |
| call_02 | 6 | 27.1 | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | yes | shareable/call_02 |

`details_heard_after` is the leak check: how many of the real details Prisma could still hear in the new call. A call is shareable only when it is 0.

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Make the sample calls again

You only need this if you change [sample_calls.json](sample_calls.json). It has Timbre 3 speak both calls (725 characters, about ₹1.30). Test it for free first with [Step 4a](#step-4-test-it-for-free).

**7a. Make the calls.** Save them to a new folder, so the calls that come with this cookbook in `sample_calls/` stay as they are:

**Windows:**

```powershell
python anonymise_calls.py make-sample --out out/sample_calls
```

**Mac:**

```bash
python3 anonymise_calls.py make-sample --out out/sample_calls
```

**You should see** one line per turn, like the test in [Step 4a](#step-4-test-it-for-free), ending `Saved 2 stereo call(s) to ... Billable characters: 725`.

If you leave out `--out` and the sample calls are already there, the program stops before it sends anything and says `sample_calls is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**7b. Anonymise the new calls:**

**Windows:**

```powershell
python anonymise_calls.py anonymise --audio out/sample_calls
```

**Mac:**

```bash
python3 anonymise_calls.py anonymise --audio out/sample_calls
```

## Make it your own

> **Save every file as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.** Keep every comma, quote and bracket exactly as in the examples, or the program can't read the file.

### List your calls

Open [calls.json](calls.json) in any text editor (Notepad, TextEdit, VS Code).

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `language` | The language of the calls, for Prisma and the new voices. | `"hi-IN"` |
| `keep_amounts` | Keep money amounts as they were (`true`), or replace them too (`false`). An amount is a number followed by रुपये or rupees, or starting with ₹. | `true` |
| `fake_names` | The made-up names to use: `female` and `male` first names, and `last` names. A real name is swapped for one of the same gender when it's known. | `"male": ["अजय", "विनोद", ...]` |
| `calls` | One entry per call ([fields below](#the-fields-of-one-call)). | |

#### The fields of one call

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the call. Its files go in a folder with this name. | Letters, numbers and `_` only. **Every call needs a different one.** |
| `file` | The call's WAV file, inside the `--audio` folder. | 16-bit **stereo** WAV, one person on each side. |
| `channels` | Who is on the left and who is on the right, in that order. | Two different names, like `["agent", "customer"]`. |
| `voices` | The new Timbre 3 voice for each person. | One of [the 13 voices](#the-13-voices) for each name in `channels`, and two different voices. Match the person's gender, so the Hindi verbs (`बोल रही हूँ`, `बोल रहा हूँ`) still sound right. |
| `known_names` | Names you already know for this call, from your CRM or the agent roster. | A list of `{"name": "...", "gender": "male"}` or `"female"`, in Hindi script. Use `[]` for none. |

**Why list names you already know?** Rules can't tell a name from any other word. The program also catches a name when someone says "मेरा नाम ... है" ("my name is ...") or "मैं ... बोल रहा/रही हूँ" ("this is ... speaking"), or "my name is ..." in English, but a name said any other way is caught only if it's in `known_names`. See [What it can't catch](#what-it-cant-catch).

#### A blank template to start from

Copy this into a new file, for example `my_calls.json`, then replace the details:

```json
{
  "language": "hi-IN",
  "keep_amounts": true,
  "fake_names": {
    "female": ["अनीता", "कविता", "मीना"],
    "male": ["अजय", "विनोद", "संजय"],
    "last": ["वर्मा", "सिंह", "गुप्ता"]
  },
  "calls": [
    {
      "id": "my_call",
      "file": "my_call.wav",
      "channels": ["agent", "customer"],
      "voices": {"agent": "Shivani", "customer": "Prakash"},
      "known_names": [{"name": "CUSTOMER NAME IN HINDI", "gender": "male"}]
    }
  ]
}
```

**A missing comma is the most common mistake.** A comma goes between two items, but not after the last one in a list or a `{ }` block.

### Add your own calls

Put your calls in a folder, for example `my_calls/`, and list them in your calls file.

| Rule for each call | Why |
|---|---|
| **Stereo WAV, 16-bit**, the agent on one side and the customer on the other | Each side is one person, so the program knows who said what without guessing. A mono call (both people on one track) is refused before anything is sent. |
| **Any sample rate** | The new call is made at the same rate as the original. Phone calls are usually 8,000 Hz. |
| **Each person's turns under 28 seconds, or with a pause in them** | A turn is sent to Prisma in one request, and one request takes up to 30 seconds. A longer turn is cut into 28-second pieces. |

Most call recorders can export stereo. To convert another file with the free tool [ffmpeg](https://ffmpeg.org/download.html), run this (the same command on Windows and Mac):

```bash
ffmpeg -i call.mp3 -ac 2 -sample_fmt s16 my_calls/my_call.wav
```

That only works if the original keeps the two people on separate channels. Converting a mono call to stereo puts both people on both sides.

**Anonymise them:**

**Windows:**

```powershell
python anonymise_calls.py anonymise --calls my_calls.json --audio my_calls --out out/my_run
```

**Mac:**

```bash
python3 anonymise_calls.py anonymise --calls my_calls.json --audio my_calls --out out/my_run
```

**Noisy lines.** A turn is any stretch where one side is louder than `--threshold` (400 by default), and it ends after `--pause` seconds of quiet (0.7 by default). If background noise becomes extra turns, raise `--threshold`, for example `--threshold 800`. If quiet speech is missed, lower it. If turns are cut in the middle of a sentence, raise `--pause`.

### The 13 voices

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). In the sample, the original calls use Tarika, Harshad, Devansh and Lakshmi, and the anonymised calls use **Chetana, Shubham, Avinash and Vasudha**, so no one keeps their voice.

## What it can't catch

The leak check proves that **the details the program found** can't be heard in the new call. It can't prove the program found every detail. Rules miss:

- **Names said any other way**, like "हाँ, राजेश यहाँ से" ("yes, Rajesh here"), unless the name is in `known_names`.
- **Addresses, dates of birth, employers and places.** These are kept as they were said.
- **A name with the company right after it**, like "मैं प्रिया सिटी बैंक से बोल रही हूँ", because a rule can't tell where the name ends. List your agents in `known_names`. (With a pause, "मैं प्रिया, सिटी बैंक से...", it is caught.)
- **Numbers shorter than four digits**, like a PIN said in two parts ("पहले दो अंक बयालीस, फिर..."). They are caught only when the agent had just asked for a number or OTP and the turn is little more than digits. One digit per turn is missed.
- **Codes with letters in them, and passwords**: IFSC codes, and passport, voter ID, driving licence and vehicle numbers. Listen for them, and don't share a call that has one.
- **English tens written in Hindi script** ("फोर्टी सेवन"). Single digits ("फोर सेवन वन नाइन") are caught.
- **An email split over two turns**, with only the name in the first one ("अनीता शर्मा", then "at example dot com"). The name stays.
- **An email spelled letter by letter**, or said without "at" (unless the turn before asked for an email), or said with a plain "at" so that it looks like a website ("anita at company.co.in").
- **A sentence that only looks like someone giving a name.** "मैं X बोल रहा हूँ" is taken as a name unless X is in the list of everyday words (`NOT_SAID_NAMES`). If an ordinary word is swapped for a name, add it to that list.
- **Numbers said with सौ, हज़ार or लाख** ("नौ लाख बयालीस हज़ार..."). Only digits said one after another count as one number, so these are kept, like amounts.
- **Anything Prisma didn't hear clearly.** A detail written down wrongly is replaced wrongly, or not at all.

So **listen to every call before you share it**, at least until you trust it on your own calls. `transcript.txt` shows what was said, so it's quicker to read first.

## Put it in your call pipeline

- **Run it on a schedule** over the day's calls exported from your recorder, with `known_names` filled in from your CRM for each call.
- **Share only `out/shareable/`.** Treat `out/held_back/` as private, and delete the original recordings on your usual schedule.
- **Keep `report.csv`** as a record of what was replaced in each call, without the real values.

This was tested on the two made-up sample calls, **not** on real recorded calls with background noise and people talking over each other.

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
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 401: ...` or `403` | Prisma did not accept the key. | Check the key in `.env`, or copy a fresh one from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): the connection to Timbre dropped. Waiting 3s.` | The connection to Gnani dropped. | Nothing. The program sends the turn again by itself. |
| `Error: Could not reach the Timbre API: ...` | The connection dropped four times in a row. | Check your internet and run it again. |
| `Error: Prisma returned 503 on all 4 tries. Try again in a minute.` (or `Could not reach Prisma`) | Prisma was busy, and the program gave up after four tries. | Wait a minute and run it again. |
| `leak check: 1 of 5 real details heard ... -> HELD BACK` | A real detail can still be heard in the new call, usually because it was said in two places and Prisma wrote it differently the second time. The call is saved in `out/held_back/`. | Read its `transcript.txt` and listen to `anonymised.wav` to find it. If it's a name, add it to `known_names` and run again. |
| `Expecting ',' delimiter`, `Expecting property name enclosed in double quotes` or another `Expecting ...` message | One of your JSON files has a missing or extra comma, quote or bracket. The line and column are in the message. | Compare it with the [blank template](#a-blank-template-to-start-from). A comma goes between items, but not after the last one. |
| `Error: ...call_01.wav is missing. Run make-sample first, or check the file name in calls.json.` | A call's file isn't in the `--audio` folder. | Check the `file` name and the `--audio` folder, or run [Step 7](#step-7-optional-make-the-sample-calls-again). |
| `Error: call_01.wav must be a 16-bit stereo WAV, with one person on each channel.` | The call is mono, or not 16-bit. | Export it as stereo from your call recorder ([why](#add-your-own-calls)). |
| `Error: could not read a WAV file (...). Use a 16-bit PCM .wav file.` | A file isn't a real WAV, for example an MP3 renamed to `.wav`. | Convert it with ffmpeg ([how](#add-your-own-calls)). |
| `Error: No speech found in call_01.wav. If the call is quiet, lower --threshold (now 400).` | Neither side was ever louder than `--threshold`. | Add `--threshold 150`, for example. |
| `Error: sample_calls is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was sent or charged. | Add `--out out/sample_calls` ([Step 7](#step-7-optional-make-the-sample-calls-again)). To replace the sample on purpose, add `--force`. |
| `Error: 'Chetna' (call_01 agent) is not a voice this cookbook uses. Choose one of: ...` | A voice is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: call_01: give the two people different voices, so listeners can tell them apart.` | Both people in a call have the same new voice. | Pick two different voices. |
| `Error: call_01: 'channels' needs two different names, left first, like ["agent", "customer"].` | `channels` has one name, three names, or the same name twice. | Write `"channels": ["agent", "customer"]`. |
| `Error: call_01: every known name needs a "name" and a "gender" of "male" or "female".` | A known name has an empty name, or a gender like `"M"`. | Write `{"name": "राजेश कुमार", "gender": "male"}`. |
| `Error: fake_names.last is empty. ...` (or `female`, `male`) | A list of made-up names is empty. | Add at least one name. |
| `Error: keep_amounts must be true or false, without quotes.` | `keep_amounts` has quotes around it. | Write `"keep_amounts": true`. |
| `Error: Two calls share an id in my_calls.json. ...` | Two calls have the same `id`. | Give every call its own `id`. |
| `Error: Call id 'my call' must be letters, numbers and _ only.` | A call `id` has a space or another sign. | Use a name like `my_call`. |
| `Error: There are no calls under "calls".` | The `calls` list is empty. | Add at least one call. |
| `Error: Unknown audio tag(s) ['pause'] in ...` | A tag in [sample_calls.json](sample_calls.json) is misspelled or not supported. | Use only the 13 tags listed in the main README of this repository. Here, `<pauses>`. |
| `Error: Missing field 'keep_amounts' in an input file. ...` (or another name) | A field is missing or misspelled. | Compare your file with the tables in [Make it your own](#make-it-your-own). |
| A detail you can see in `transcript.txt` was not replaced | The rules didn't recognise it ([what it can't catch](#what-it-cant-catch)). | For a name, add it to `known_names`. For anything else, don't share that call. |
| Background noise shows up as extra turns, or turns are cut in half | The turn-finding settings don't suit your calls. | Change `--threshold` or `--pause` ([how](#add-your-own-calls)). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[stereo call<br/>agent left,<br/>customer right] --> B[find each turn<br/>on each side]
  B --> C[Prisma:<br/>words, with the<br/>known names<br/>as key terms]
  C --> D[rules: names,<br/>phone, account,<br/>OTP, email, PAN]
  D --> E[same fake for<br/>the same detail]
  E --> F[Timbre 3:<br/>new voice<br/>per person]
  F --> G[Prisma again:<br/>leak check]
  G -- nothing real heard --> H[shareable/]
  G -- a real detail heard --> I[held_back/]
  H --> J[report.csv]
  I --> J
```

Reading it left to right:

1. **Stereo call.** One recording, with each person on their own side.
2. **Find each turn.** On each side, a turn is a stretch of speech that ends with a pause. The turns from both sides are put in time order.
3. **Prisma.** Writes down each turn. The names you know go with it, so they are spelled as in your list.
4. **Rules.** Find the personal details: names, and long numbers by their length and the words near them (मोबाइल, अकाउंट, ओटीपी), in the turn or in the question just before it.
5. **Same fake for the same detail.** Each real detail gets one made-up value for the whole call, so "राजेश" and later "राजेश जी" become the same new name.
6. **Timbre 3.** Speaks each turn in the new voice for that person. Made-up numbers are spelled out digit by digit.
7. **Leak check.** Prisma listens to each new turn, and the program looks for every real detail in what it hears.
8. **Shareable or held back.** A call with no real detail heard goes to `shareable/`, any other call to `held_back/`.
9. **report.csv.** One row per call, with how many details were replaced and heard.

## For developers: how the code works

Everything is in one file, [anonymise_calls.py](anonymise_calls.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake: Timbre requests get a beep as long as the text, Prisma requests get one sentence of a made-up call per turn (a fixed sentence for re-voiced turns). Runs `anonymise_calls.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `norm()`, `number_run()`, `number_kind()`, `names_said()` | The rules that find numbers and names in a Hindi or English transcript. |
| `join_emails()`, `join_pan()`, `last_ask()` | Write a spoken email or PAN as one word, and find the turn that asked for a number. |
| `Redactor` | One call's details: which name parts to replace, the fake for each real detail, the replaced transcript and spoken text, and the leak check. |
| `load_settings()` | Reads `calls.json` and checks every call, voice, name and file before anything is sent. |
| `read_stereo()`, `find_turns()` | Split a stereo call into each person's turns by loudness. |
| `transcribe()`, `synthesize()` | One Prisma REST request and one Timbre request, each retried when the service is busy or the connection drops. |
| `anonymise_call()`, `anonymise()` | One call from start to finish, then the report. |
| `make_sample()`, `main()` | The sample calls and the command-line options. |

### Find the turns

Each side of a stereo call is one person. `find_turns()` measures the loudness of every 20 ms of each side and keeps stretches louder than `--threshold`, joined across pauses shorter than `--pause`. Stretches shorter than 0.25 s (a click, a cough) are dropped, and a turn longer than 28 s is cut, because one Prisma REST request takes up to 30 seconds. The turns from both sides are then put in time order.

### Find the details

`number_run()` reads a run of digits however they were written: `9876543210`, `98765 43210`, "नौ आठ सात...", "डबल नौ", or "अट्ठानबे" (98). `number_kind()` then decides what a run of four or more digits is:

```python
if after in CURRENCY or tokens[start].lstrip().startswith("₹"):
    return "amount"
if len(digits) <= 8 and (before & OTP_WORDS or kind == "OTP"):  # kind: what the turn before asked for
    return "otp"
if len(digits) == 10 and digits[0] in "6789" and not before & ACCOUNT_WORDS:
    return "phone"
if len(digits) == 12:
    return "aadhaar"
return "account" if before & ACCOUNT_WORDS else "number"
```

`before` holds the ten words before the number, **including the end of the turn that asked**. The agent asks "अपना लोन अकाउंट नंबर बताइए", and the customer answers with only the digits. `last_ask()` finds that turn, looking back past short ones like "एक मिनट". A warning like "OTP किसी को मत बताइए" doesn't count as asking, and the question is over once it was answered.

Names come from `known_names` and from `names_said()`, which reads "मेरा नाम X Y Z है", "मैं X बोल रहा/रही हूँ" (and takes the gender from रहा or रही), "my name is X" and "this is X speaking", with up to four words in the name. In "मैं सिटी बैंक से प्रिया बोल रही हूँ" the name is what follows the last everyday word (`NOT_SAID_NAMES`). Each part of a name is replaced on its own, so a first name said alone later in the call is caught too. `name_key()` turns a name into a rough sound-alike key (`सुनीता` and `Sunita` both become `sunit`), so a name Prisma writes in English letters is caught too. Emails and PANs are joined into one word first (`join_emails()`, `join_pan()`), so "sunita @ example.com", "sunita dot sharma at the rate example dot com", "सुनीता एट द रेट एग्ज़ाम्पल डॉट कॉम", "ABCDE 1234 F" and "ए बी सी डी ई एक दो तीन चार एफ" are replaced whole. Six digits after "पिन कोड" or "pin code" count as a PIN code, not an OTP.

### Replace and re-voice

`Redactor.fake_for()` gives each real detail one fake for the whole call, seeded by the call's `id`, so the same call always gets the same fakes. A fake number has the same number of digits; a fake mobile number starts with 6 to 9. The transcript shows numbers grouped (`98765 43210`); Timbre is given them as digit words in the call's language ("नौ आठ सात छह पाँच, ..." in Hindi, "ஒன்பது எட்டு ..." in Tamil), so a mobile number is never read as one huge number.

Each turn is spoken in the new voice for that person and placed on that person's side, after the same pause as in the original (at least 0.15 s, at most 1.2 s).

### The leak check

```python
back = transcribe(path, settings["language"], [], client.api_key)  # the leak check
leaked |= redactor.leaks(back)
```

Every new turn goes to Prisma again, without key terms, and `leaks()` looks for every real detail in what was heard: real numbers inside any run of digits, real name parts as whole words, real emails and PAN numbers anywhere. The real values exist only in memory during the run. `replacements.json` holds the kind, turn and fake of each replacement, never the real value.

### Other languages

`SPOKEN_DIGITS` has 0 to 9 in Hindi, English, Marathi, Tamil, Telugu, Kannada, Malayalam, Bengali and Gujarati. Those words are also used to find numbers, and a fake number is spoken in the language set in `language`; for a language not in the list, it is given as numerals. The other rules know Hindi and English only: the number words in `HINDI_NUMBERS`, the cue words in `OTP_WORDS`, `ACCOUNT_WORDS` and `CURRENCY`, the name phrases in `names_said()` and the words that are never names in `NOT_NAMES`. For another language, add its words to those. Not tested on real calls in those languages.

### Commands and options

The program has two commands. Type the command name right after `anonymise_calls.py`.

`make-sample`: voice the sample calls with Timbre 3, in stereo at 8,000 Hz.

| Option | Default | Meaning |
|---|---|---|
| `--script` | `sample_calls.json` | Who says what in each call, in which voice |
| `--out` | `sample_calls` | Where to save the calls. If `sample_calls` is already there, the program stops instead of replacing it, so pass a new folder |
| `--force` | off | Replace the sample that comes with this cookbook |

`anonymise`: anonymise every call in the calls file.

| Option | Default | Meaning |
|---|---|---|
| `--calls` | `calls.json` | The calls, the known names, the new voices and the made-up names |
| `--audio` | `sample_calls` | The folder with the calls' stereo WAV files |
| `--out` | `out` | Where to save everything |
| `--threshold` | `400` | How loud 20 ms must be to count as speech. Raise it for noisy lines |
| `--pause` | `0.7` | Seconds of quiet that end a turn |

Defaults are found next to the script, so it runs from any folder.

## Privacy

The original calls and everything Prisma hears from them are personal data. The program sends each turn to Gnani's Prisma service, keeps the real details only in memory, and never writes them to disk. Keep the original recordings and `out/held_back/` on your own systems, share only `out/shareable/`, and get the sign-off your organisation needs before sharing any call, even an anonymised one. The sample calls, names and numbers are made up.

## Cost

You pay for two things:

- **Prisma: the audio it listens to, twice.** Once for the original turns (52.5 s for the two sample calls), and once for the leak check on the new turns (59.9 s).
- **Timbre 3: every turn, spoken again.** The two sample calls came to 707 billable characters.

At the rates below, the two sample calls come to about ₹1.90: ₹1.27 Timbre and ₹0.62 Prisma, or about ₹0.95 a call of half a minute. `make-sample` used 725 Timbre characters (₹1.31), once, and you don't need it to anonymise the included calls. There is no AI model to pay for.

[Step 4](#step-4-test-it-for-free) tells you the characters before you spend anything.

The rates this cookbook uses:

| Service | What it does here | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Speaks every turn in a new voice | ₹18 per 10,000 characters (₹1.80 per 1,000) |
| **Prisma REST** (`prisma-v3.0`) | Writes down every turn, then checks the new one | ₹20 per hour of audio (about ₹0.33 a minute) |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 20 Dec 2026 with `prisma-v3.0` and `timbre-v3.0`, Python 3.14. Tested on two made-up calls voiced by Timbre 3, not on real recorded calls.

## Next steps

Other Gnani cookbooks that build on this one:

- **Multilingual call-archive pipeline for banks and call centres**, to turn many calls into a searchable archive with details masked, including mono calls
- **Live call captions for agents**, to caption a call while it's happening, with each person on their own channel
- **Real-time compliance monitor for calls**, to check calls for required disclosures and banned phrases

<details>
<summary><strong>Full script</strong> (the whole of anonymise_calls.py, for reading on the web)</summary>

```python anonymise_calls.py
"""Make recorded calls safe to share: Prisma transcribes each turn, rules replace personal details with fakes,
Timbre 3 re-voices every turn in a different voice, and Prisma checks no real detail can still be heard.

Make the sample calls (Timbre 3 voices two made-up bank and loan calls, agent left, customer right):
    python3 anonymise_calls.py make-sample
Anonymise them:
    python3 anonymise_calls.py anonymise --calls calls.json --out out
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import re
import tempfile
import time
import unicodedata
import wave
from array import array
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


# ---------------------------------------------------------------------------
# Finding personal details with plain rules: long numbers and names
# ---------------------------------------------------------------------------

PLUS_91_RE = re.compile(r"\+91[ -]?(?=[\d(])")  # "+919876543210" and "9876543210" are the same phone number


# What can follow a name in one word: "Neha's", "राजेशजी", "Rameshbhai"
NAME_END_RE = re.compile(r"(?:bhai|ben|behen|bhen|kumari|kumar|jee|ji|भाई|बेन|कुमार|जी)?(?:['’]s)?[।,.?!]*$", re.I)


def norm(text: str) -> str:
    """Spelling-proof form of a word: no nukta, one kind of nasal mark, no punctuation, lowercase."""
    text = unicodedata.normalize("NFC", text).replace("\u093c", "").replace("\u0901", "\u0902")
    text = re.sub(r"(?<=\d)[,.](?=\d)", "", text.translate(str.maketrans("०१२३४५६७८९", "0123456789")))
    return re.sub(r"[।॥,.?!;:\-–—'\"()₹/]", "", text.lower()).strip()


# 0 to 99 in Hindi, in order, with spelling variants: a number said as words ("अट्ठानवे") is written down as its digits ("98").
HINDI_NUMBERS = (
    "शून्य/जीरो/ज़ीरो एक दो तीन चार पाँच/पांच छह/छः/छे/छै सात आठ नौ "
    "दस ग्यारह बारह तेरह चौदह पंद्रह/पन्द्रह सोलह सत्रह/सत्तरह अठारह/अट्ठारह उन्नीस "
    "बीस इक्कीस बाईस/बाइस तेईस/तेइस चौबीस पच्चीस छब्बीस सत्ताईस/सत्ताइस अट्ठाईस/अठाईस/अट्ठाइस उनतीस/उन्तीस "
    "तीस इकतीस/इकत्तीस बत्तीस तैंतीस/तेंतीस चौंतीस/चौतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस/उन्तालीस "
    "चालीस इकतालीस बयालीस/ब्यालीस तैंतालीस/तिरालीस चवालीस/चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास/उन्चास "
    "पचास इक्यावन/इकयावन बावन तिरपन/तिरेपन चौवन/चौव्वन पचपन छप्पन सत्तावन अट्ठावन/अठावन उनसठ "
    "साठ इकसठ बासठ तिरसठ/तिरेसठ चौंसठ/चौसठ पैंसठ छियासठ सड़सठ/सरसठ अड़सठ उनहत्तर "
    "सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर/सतत्तर अठहत्तर उन्यासी/उनासी "
    "अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी/अठासी नवासी "
    "नब्बे इक्यानवे/इक्यानबे बानवे/बानबे तिरानवे/तिरानबे चौरानवे/चौरानबे पचानवे/पंचानवे/पचानबे/पंचानबे छियानवे/छियानबे "
    "सत्तानवे/सत्तानबे अट्ठानवे/अट्ठानबे/अठानवे/अठानबे निन्यानवे/निन्यानबे"
).split()
ENGLISH_DIGITS = "zero one two three four five six seven eight nine".split()
NUMBER_WORDS = {norm(w): str(n) for n, words in enumerate(HINDI_NUMBERS) for w in words.split("/")} | {w: str(n) for n, w in enumerate(ENGLISH_DIGITS)}
NUMBER_WORDS["oh"] = "0"
ENGLISH_TENS = {"twenty": "20", "thirty": "30", "forty": "40", "fifty": "50", "sixty": "60", "seventy": "70", "eighty": "80", "ninety": "90"}
ENGLISH_TEENS = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
NUMBER_WORDS |= ENGLISH_TENS | {w: str(n) for n, w in enumerate(ENGLISH_TEENS, 10)}
REPEAT = {norm("डबल"): 2, "double": 2, norm("ट्रिपल"): 3, "triple": 3}
CURRENCY = {norm(w) for w in ("रुपये", "रुपए", "रुपया", "रूपये", "rupees", "rupee", "rs", "inr")}
OTP_WORDS = {norm(w) for w in ("ओटीपी", "otp", "पिन", "pin", "cvv", "सीवीवी")}
PINCODE_WORDS = {norm(w) for w in ("कोड", "code", "pincode", "पिनकोड")}  # "पिन कोड" is an address, not an OTP
ACCOUNT_WORDS = {norm(w) for w in ("अकाउंट", "खाता", "खाते", "account", "कार्ड", "card", "लोन", "loan")}
EMAIL_RE = re.compile(r"[^\s@,;:।?!()\"]*@[^\s@,;:।?!()\"]*[^\s@,;:।?!().\"]|[^\s@,;:।?!()\"]+@")  # whole or half of one
# Transcripts often space an email out or spell it: "sunita @ example.com", "sunita at the rate example dot com".
SPACED_EMAIL_RE = re.compile(r"(?<![\w.+-])([\w.+-]+) ?(?:@|at the rate) ?([\w-]+)((?: ?(?:\.|dot) ?(?:com|in|co|org|net|edu|gov|io))+)(?![\w])",
                             re.IGNORECASE)
PAN_RE = re.compile(r"^[a-z]{5}\d{4}[a-z]$")
PAN_DIGITS = {w: str(n) for some in (HINDI_NUMBERS[:10], ENGLISH_DIGITS) for n, words in enumerate(some) for w in words.split("/")}
LETTER_NAMES = {hindi: "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i] for i, names in enumerate(
    "ए बी सी डी ई एफ/एफ़ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी डब्ल्यू एक्स वाई ज़ेड/जेड/ज़ैड".split()) for hindi in names.split("/")}
_LETTER = r"(?:[A-Z]|" + "|".join(sorted(LETTER_NAMES, key=len, reverse=True)) + r")"
_DIGIT = r"(?:\d|" + "|".join(PAN_DIGITS) + r")"
SPACED_PAN_RE = re.compile(r"(?<!\S)(?:[A-Z]{5}|[A-Z]{3}[ -]?[A-Z]{2}|" + _LETTER + r"(?:[ ,-]+" + _LETTER + r"){4})[ ,-]*" + _DIGIT +
                           r"(?:[ ,-]*" + _DIGIT + r"){3}[ ,-]*" + _LETTER + r"(?=[\s।,.?!]|$)")
NAMED_PAN_RE = re.compile(r"((?:\bpan\b|पैन)\D{0,25}?)\b([A-Z]{5}[ -]?\d{4}[ -]?[A-Z])\b", re.I)
NOT_PAN_RE = re.compile(r"(?:BLOCK|CLASS|FLOOR|PHASE|TOWER|HOUSE|ROUTE|GRADE|MODEL|MARCH|APRIL|INDIA|DELHI|TRAIN|ORDER)\b")


def one_word_email(said: str) -> str:
    said = re.sub(r"\s+" + DOT + r"\s+", ".", said, flags=re.I)
    said = re.sub(r"\s+" + LINE + r"\s+", "_", said, flags=re.I)
    said = re.sub(r"(?:^|\s+)(?:" + AT_RATE + r"|at|एट|ऐट)\s+", "@", said, flags=re.I)
    said = re.sub(r"\s+", "", said)
    return said if "@" in said else said + "@"


def join_emails(text: str, asked: str = "") -> str:
    """Write a spaced-out or spoken email as one word, so it is found like any other email."""
    for start, end in reversed(spoken_emails(text, asked)):
        text = text[:start] + one_word_email(text[start:end]) + text[end:]
    text = SPACED_EMAIL_RE.sub(lambda m: f"{m[1]}@{m[2]}" + re.sub(r" ?(?:\.|dot) ?", ".", m[3], flags=re.I), text)
    if "@" not in text:
        for start, end in reversed(half_emails(text, asked)):
            text = text[:start] + one_word_email(text[start:end]) + text[end:]
    return text


def join_pan(text: str) -> str:
    """'ABCDE 1234 F' and 'ए बी सी डी ई एक दो तीन चार एफ' -> 'ABCDE1234F'."""
    def join(m) -> str:
        if NOT_PAN_RE.match(m[0]):  # 'BLOCK 1234 A' is an address
            return m[0]
        return "".join(LETTER_NAMES.get(p) or PAN_DIGITS.get(p) or p for p in re.split(r"[ ,-]+", m[0]))
    text = NAMED_PAN_RE.sub(lambda m: m[1] + re.sub(r"[ -]", "", m[2]), text)
    return SPACED_PAN_RE.sub(join, text)


def said_digits(word: str) -> str:
    """'सात' -> '7', 'सैंतालीस' -> '47', '4719' -> '4719', and '' for any other word."""
    word = norm(word)
    return word if word.isdigit() else NUMBER_WORDS.get(word, "")


# --- how people say an email, a PAN or a code ---

# An email read out: "anita dot sharma at the rate example dot com", "राकेश डॉट वर्मा एट द रेट एग्ज़ाम्पल डॉट कॉम".
# Every repeat below is limited, and a word never contains the signs that join words, so odd text can't slow the search down.
WORD = r"[^\s@।,.?!;:()\[\]\"'’|/_-]+"
DOT = r"(?:dot|डॉट|डाट|डौट|डोट)"
LINE = r"(?:underscore|अंडरस्कोर|hyphen|हाइफ़न|हाइफन|dash|डैश)"
JOIN = r"(?:[._-]{1,3}|\s{1,3}(?:" + DOT + "|" + LINE + r")\s{1,3})"
AT_RATE = r"(?:(?:at|एट|ऐट|अट)\s{1,3}(?:(?:the|द|दि|दी|डी)\s{1,3})?(?:rate|रेट))"
MAILBOX = r"(?:gmail|yahoo|hotmail|outlook|rediffmail|जीमेल|जी\s?मेल|याहू|हॉटमेल|आउटलुक|रेडिफमेल|रेडिफ़मेल)"
AT_SITE_RE = re.compile(r"\s{1,3}(?:(?:the|द|दि|दी|डी)\s|rate|रेट|" + MAILBOX + "|" + WORD + r"\s{1,3}" + DOT + r"\s)", re.I)  # "एट" is "at" before these
EMAIL_SHAPE_RE = re.compile(r"(?<![^\s(\"'])(?P<local>" + WORD + "(?:" + JOIN + WORD + r"){0,8})(?:\s{1,3}(?P<rate>" + AT_RATE + r")\s{1,3}|\s{0,3}(?P<sign>@)\s{0,3}"
                            r"|\s{1,3}(?:at|एट|ऐट)\s{1,3})(?P<site>(?:" + MAILBOX + "|" + WORD + ")(?:" + JOIN + WORD + r"){0,6})(?=[\s।,.?!;:)\"']|$)", re.I)
# Half an email, when the turn before asked for one: "anita dot sharma", then "at the rate example dot com".
HALF_EMAIL_RE = re.compile(r"(?<!\S)(?:(?:" + AT_RATE + r"|at|एट|ऐट|" + WORD + r")\s{1,3})?" + MAILBOX + "(?:" + JOIN + WORD + r"){0,6}(?!\w)"
                           r"|(?<!\S)" + WORD + r"(?:(?:_|\.(?=[A-Za-z]{2})|\s{1,3}(?:" + DOT + r"|underscore|अंडरस्कोर)\s{1,3})" + WORD + "){1,8}", re.I)
EMAIL_CUE_RE = re.compile(r"(?:e-?mail|ईमेल|ई-मेल|मेल आईडी|mail id)(?:\s(?:id|address|आईडी|आइडी|एड्रेस))?(?:\s(?:is|है))?[\s:,]{1,3}(?!(?:is|है|id|address|आईडी)\s)"
                          r"((?:" + WORD + r"\s{1,3}){1,4})$", re.I)
SITE_ENDS = {"com", "in", "co", "org", "net", "edu", "gov", "io", "info", "biz"}
# "Pay me at ...", "The rate is at ...": the word before "at" is not half of an address.
NOT_LOCAL = set("in me us it them him her you i we is am are was were be been now here there today tomorrow back online home office loan rate rates interest "
                "available buy bought order ordered live lives living stay staying work working look arrive reach reached call visit shop "
                "shopping meet meeting due open opens closes start starts login account booked price fixed flat house branch store stopped"
                .split())


# English digits that Prisma wrote in Hindi script: "फोर सेवन वन नाइन"
LOAN_DIGITS = {"जीरो": "शून्य", "वन": "एक", "टू": "दो", "थ्री": "तीन", "थ्रि": "तीन", "फोर": "चार", "फाइव": "पाँच", "फाईव": "पाँच", "सिक्स": "छह",
               "सेवन": "सात", "सेवेन": "सात", "एट": "आठ", "ऐट": "आठ", "नाइन": "नौ", "नाईन": "नौ"}
LOAN_REPEATS = {"डबल": 2, "ट्रिपल": 3, "double": 2, "triple": 3}


def loan_digit(word: str) -> str:
    """'फ़ोर' and 'फोर' -> 'चार', and '' for any other word."""
    return LOAN_DIGITS.get(word.replace("\u095b", "ज").replace("\u095e", "फ").replace("\u093c", ""), "")


def loan_digits(text: str, asked: str = "", least: int = 4) -> str:
    """'फोर सेवन वन नाइन' -> 'चार सात एक नौ', so the rules for Hindi digits find it.

    Only in a run of 4 digits or more (3 after a question, 2 if the answer is nothing else), because एट also means 'at'."""
    words = list(re.finditer(r"[^\s,।.?!-]+", text))
    if asked and asked_kinds(asked)[0]:
        least = 2 if all(loan_digit(w[0]) or said_digits(w[0].lower()) or w[0] in LOAN_REPEATS for w in words) else 3
    out, pos, i = [], 0, 0
    while i < len(words):
        j, count, sure, times = i, 0, False, 1
        while j < len(words) and (j == i or re.fullmatch(r"[\s,-]{1,3}", text[words[j - 1].end():words[j].start()])):
            word = words[j][0]
            digits = said_digits(word.lower())
            if word in LOAN_REPEATS:
                times = LOAN_REPEATS[word]
            elif loan_digit(word) and not (word in ("एट", "ऐट") and AT_SITE_RE.match(text, words[j].end())):
                count, times, sure = count + times, 1, sure or word not in ("एट", "ऐट")
            elif digits:
                count, times = count + len(digits) * times, 1
            else:
                break
            j += 1
        if sure and count >= least:
            for w in words[i:j]:
                if loan_digit(w[0]):
                    out += [text[pos:w.start()], loan_digit(w[0])]
                    pos = w.end()
        i = max(j, i + 1)
    return "".join(out) + text[pos:]


# Words that come before an email but are not part of it: "जी लिखिए राहुल सिंह एट एग्ज़ाम्पल डॉट कॉम"
NOT_IN_EMAIL = set("to on is at it its it's the a my your his id mail email e-mail address write contact send sent mailed and or for from please sure yes yeah ok okay "
                   "so hello hi sir madam इस को का की के पर से है हैं मेरा मेरी आपका आपकी उनका उनकी ईमेल ई-मेल मेल आईडी आइडी एड्रेस और या तो लिखिए लिखो भेजिए भेज भेजो दीजिए मुझे मैं "
                   "जी हाँ हां ओके ठीक अच्छा सर मैडम नोट कीजिए ये यह वो वह हैलो नमस्ते".split())


def email_start(text: str, start: int, asked: str) -> int:
    """Where a spoken email really begins: 'rahul dot singh 92 at example dot com' begins at rahul, not at 92."""
    def is_digits(word: str) -> bool:
        return bool(word.isdigit() or said_digits(word.lower()) or loan_digit(word))
    for _ in range(12):  # back over digits, and over a word with "dot" or "underscore" after it
        before = text[max(0, start - 100):start]
        first = re.match(WORD, text[start:])
        back = re.search(r"(?<!\S)" + WORD + r"\s{1,3}(?:" + DOT + "|" + LINE + r")\s{1,3}$", before, re.I)
        if not back and first and is_digits(first[0]):
            back = re.search(r"(?<!\S)" + WORD + r"(?:[._-]" + WORD + r"){0,4},?\s{1,3}$", before)
            if back and back[0].strip(" ,").lower() in NOT_IN_EMAIL | NOT_LOCAL:
                back = None
        if not back:
            break
        start -= len(back[0])
    cue = EMAIL_CUE_RE.search(text[max(0, start - 120):start])  # "my email is anita sharma at example dot com": the whole of it
    if cue:
        return start - len(cue[1])
    # "राहुल सिंह एट एग्ज़ाम्पल डॉट कॉम": the words before it too, if an email was asked for or they are all the turn says
    clause = re.split(r"[।,.?!;:]", text[max(0, start - 200):start])[-1]
    said = list(re.finditer(r"\S+", clause))
    words = [w[0].lower() for w in said]
    take = 0
    while take < min(6, len(words)) and words[-take - 1] not in NOT_IN_EMAIL | NOT_LOCAL:
        take += 1
    if take and ("EMAIL" in asked_kinds(asked)[0] or take == len(words) == 1):
        start -= len(clause) - said[-take].start()
    return start


def spoken_emails(text: str, asked: str = "") -> list[tuple[int, int]]:
    """(start, end) of every email in the text, however it was written down."""
    found, pos = [], 0
    while m := EMAIL_SHAPE_RE.search(text, pos):
        local, site = m["local"], m["site"].lower()
        ends = re.split(r"\s+" + DOT + r"\s+|\.", site)[1:]  # what follows each dot: "com", or "5" in "8.5 percent"
        real = bool(ends) and all(len(e) > 1 and not re.search(r"\d", e) and not said_digits(e) for e in ends)
        mailbox = re.match(MAILBOX, site)
        cue = EMAIL_CUE_RE.search(text[max(0, m.start() - 120):m.start()] + local + " ")
        if m["rate"] or m["sign"]:
            good = real or mailbox
        elif local.split()[-1].lower() in NOT_LOCAL and not cue or not real:
            good = False
        elif mailbox or re.search(r"\s" + DOT + r"\s", site):
            good = True
        else:  # "at amazon.in" is a website, "anita.sharma at example.com" an email
            good = ends[-1] in SITE_ENDS and (cue or re.search(r"[\d._-]", local) or m[0].strip() == text.strip(" ।.,?!"))
        if not good:
            pos = m.start("site")
            continue
        tight = m["sign"] and text[m.start("sign") - 1] != " "  # "sure anita@example.com": "sure" is not part of it
        found.append((m.start() if tight else email_start(text, m.start(), asked), m.end()))
        pos = m.end()
    return found


def half_emails(text: str, asked: str) -> list[tuple[int, int]]:
    """(start, end) of the parts of an email said over two turns, if the turn before asked for one."""
    found = []
    for m in HALF_EMAIL_RE.finditer(text) if "EMAIL" in asked_kinds(asked)[0] else ():
        start = max(email_start(text, m.start(), asked), found[-1][1] if found else 0)
        end = m.end()
        while (more := re.match(r"\s{1,3}(" + WORD + ")", text[end:end + 40])) and (more[1].isdigit() or said_digits(more[1].lower()) or loan_digit(more[1])):
            end += more.end()  # "rahul dot singh 92"
        found.append((start, end))
    return found


# --- which turn asked: "4719" on its own is an OTP only because the agent said "OTP बताइए" ---

ASK_WORDS = [(kind, re.compile(words, re.I)) for kind, words in (
    ("PINCODE", r"\bpin ?code|पिन ?कोड"),
    ("OTP", r"\botp\b|\bo\.? ?t\.? ?p\b|ओ ?टी ?पी|पासकोड|passcode|verification code|वेरिफिकेशन कोड|\bpin\b(?! ?code)|(?<!\S)पिन(?!\S)(?! ?कोड)|\bcvv\b|सीवीवी"),
    ("AADHAAR", r"aadh?aa?r|आधार"),
    ("PAN", r"\bpan\b|(?<!\S)पैन(?!\S)"),
    ("EMAIL", r"e-?mail|ईमेल|ई-मेल|मेल आईडी|mail id"),
    ("ACCOUNT", r"\baccount|a/c|अकाउंट|अकाउण्ट|अकाउन्ट|एकाउंट|खाता|खाते|\bloan\b|लोन"),
    ("CARD", r"\bcard\b|कार्ड"),
    ("PHONE", r"mobile|phone|मोबाइल|फ़ोन|फोन|व्हाट्सएप|whatsapp"))]
# A request, not just a mention. "मैंने OTP बता दिया" is a mention.
REQUEST_RE = re.compile(r"\btell\b|\bshare|\bgive\b|confirm|provide|\bwhat\b|have your|\bhave the\b|\bneed\b|\benter\b|\bread\b|\bsay\b|please|verify|repeat|\bsend me\b|"
                        r"बता(?! ?(?:दिया|चुक|रह))|बोलिए|कहिए|दीजिए|दीजिये|दे दो|दे दें|दे सकत|भेजिए|डालिए|लिखवा|पढ़|चाहिए|क्या है|क्या हैं|क्या था|कृपया|प्लीज", re.I)
SENT_RE = re.compile(r"\bsent\b|received|\bgot\b|\bcome\b|\bget\b|भेजा|भेजी|आया|आई होगी|मिला|गया होगा", re.I)  # "मैंने OTP भेजा है" waits for an answer
WARNING_RE = re.compile(r"never|don.?t|do not|not (?:to )?(?:share|tell|give|ask)|no ?one|any ?one|anybody|(?<!\S)मत(?!\S)|किसी (?:को|से|के)|किसी और|"
                        r"नहीं (?:माँग|मांग|पूछ|बता|दे)|(?<!\S)(?:न|ना) (?:बता|दे|दी|कर)", re.I)
# Then the answer is a count, a date, a name or money, which should stay readable.
OTHER_QUESTION_RE = re.compile(r"कितन|(?<!\S)कब(?!\S)|तारीख|जन्म|रकम|राशि|किस्त|how (?:many|much|long|old)|\bwhen\b|\bdate\b|birth|amount|salary|instal|"
                               r"help|मदद|सहायता|your (?:full |good )?name|आपका (?:पूरा |शुभ )?नाम|address|आपका पता|बजट|budget|\bbill\b", re.I)
CLOSED_RE = re.compile(r"thank|धन्यवाद|शुक्रिया|verified|\bdone\b|वेरिफ\S* हो|हो (?:गया|चुका)", re.I)
LAST_FOUR_RE = re.compile(r"last|ending|आखिरी|आख़िरी|अंतिम", re.I)  # "कार्ड के आखिरी चार अंक", not the whole card number
FULL_ANSWER = {"OTP": 4, "CARD": 4, "PINCODE": 6, "ACCOUNT": 8, "PHONE": 10, "AADHAAR": 12}  # digits
FILLERS = set("जी हाँ हां है हैं और फिर उसके बाद ओके ठीक अच्छा सर मैडम मेरा मेरी ये यह वो वह जो वही नंबर नम्बर नोट कीजिए लिखिए लीजिए सही आया आई मिला मिल गया "
              "लिखा ओटीपी कोड कार्ड अकाउंट खाता मोबाइल फ़ोन फोन पिन आखिरी आख़िरी अंक "
              "yes yeah ok okay and then it's its it is the my number sir madam please so ji haan hai right correct otp code card account phone mobile pin last digits".split())
# A number close to one of these is money, a count, a time, an address or a reference, not a code.
PLAIN_BEFORE = re.compile(r"(?:₹|rs|rupees|रु|रुपये|रुपए|बैलेंस|balance|बकाया|due|किस्त|emi|ईएमआई|reference|रेफरेंस|रेफ़रेंस|ticket|टिकट|complaint|शिकायत|order|ऑर्डर|"
                          r"invoice|amount|रकम|राशि|limit|लिमिट|in|since|by|सन|साल|bill|बिल|paid|pay|payment|पेमेंट|भुगतान|transferred|recharge|रिचार्ज|plan|प्लान|"
                          r"price|cost|कीमत|charges?|चार्ज|fee|fees|फीस|फ़ीस|flat|house|room|gate|shop|flight|train|मकान|फ्लैट|दुकान|रूम|कमरा|"
                          r"january|february|march|april|may|june|july|august|september|october|november|december|"
                          r"जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर)", re.I)
PLAIN_AFTER = re.compile(r"(?:₹|/-|%|:|रुप|रूप|रु$|টাকা|ரூபா|రూపా|ರೂಪಾ|രൂപ|રૂપિ|ਰੁਪ|rupee|rs$|सौ$|हज़ार|हजार|लाख|करोड़|hundred|thousand|lakh|crore|percent|प्रतिशत|परसेंट|"
                         r"बजे|मिनट|minute|घंट|hour|दिन|days?$|हफ्त|हफ़्त|week|महीन|month|साल|year|तारीख|लोग|people|बार$|times?$|वाल|का$|की$|के$|में$|तक$|से$|am$|pm$|"
                         r"जन|फर|फ़र|मार्च|अप्रै|मई$|जून$|जुल|अग|सित|अक्टू|नव|दिस|jan|feb|mar|apr|may$|jun|jul|aug|sep|oct|nov|dec)", re.I)


def bare(word: str) -> str:
    return word.strip("।,.?!;:()\"'-").lower()


def asked_kinds(said: str) -> tuple[list[str], bool]:
    """(what a turn asks for, whether it really asks). A mention of an OTP counts too, but only as a weak ask (False).

    "OTP किसी को मत बताइए" is a warning, and "OTP भेजा है। कितनी किस्तें चाहिए?" ends with another question: neither asks."""
    kinds, strong = [], False
    for sentence, end in re.findall(r"([^।?!.]+(?:\.(?=\S)[^।?!.]*)*)([।?!.]*)", said):
        found, last = [], 0
        for kind, words in ASK_WORDS:
            spots = list(words.finditer(sentence))
            if spots:
                found.append(kind)
                last = max(last, spots[-1].end())
        if found:
            short = len(sentence.split()) <= 5  # "account number?", "और खाता?"

            def requests(part: str) -> bool:
                return bool(REQUEST_RE.search(part) or short and ("?" in end or re.search(r"number|नंबर|नम्बर", part, re.I)))
            if not WARNING_RE.search(sentence):
                asks = requests(sentence) or "OTP" in found and bool(SENT_RE.search(sentence))
                if asks or "OTP" in found and not CLOSED_RE.search(sentence):
                    kinds, strong = found, asks
            else:  # "OTP मुझे बताइए, और किसी को मत बताइए": one part asks
                parts = re.split(r",| but | and |लेकिन|(?<!\S)और(?!\S)", sentence)
                if any(any(words.search(p) for _, words in ASK_WORDS) and REQUEST_RE.search(p) and not WARNING_RE.search(p) for p in parts):
                    kinds, strong = found, True
        if OTHER_QUESTION_RE.search(sentence, last):
            kinds, strong = [], False
    return kinds, strong


def last_ask(earlier: list[str]) -> str:
    """The turn that the next one may be answering. If nothing is still being asked, simply the turn before.

    Looks back past short turns ("एक मिनट", "जी") and digits already given. An ask is over once it was answered in
    full and the talk went on, so a bill said later is not taken for an OTP."""
    digits, talk_since, heard = 0, False, set()
    for n, said in enumerate(reversed(earlier[-8:])):
        kinds, strong = asked_kinds(said)
        if kinds and (strong or n == 0):
            whole_card = kinds == ["CARD"] and not LAST_FOUR_RE.search(said)  # often read out in four pieces
            over = talk_since and digits >= (16 if whole_card else min(FULL_ANSWER.get(k, 99) for k in kinds))
            return earlier[-1] if over else said
        words = loan_digits(said, least=2).split()
        number = "".join(said_digits(bare(w)) for w in words)
        given = len(number)
        if OTHER_QUESTION_RE.search(said) or CLOSED_RE.search(said) or len(words) > 12 and given < len(words) / 2 \
                or re.search(DOT + r"\s+(?:com|in|कॉम|इन)(?!\w)", said):
            break  # the talk has moved on
        if given >= 2:
            digits += given if number not in heard else 0  # the agent often says each piece back
            heard.add(number)
        elif not digits:
            talk_since = True
    return earlier[-1] if earlier else ""


def answer_kind(words: list[str], start: int, end: int, digits: str, asked: str) -> str:
    """What the number in words[start:end] is, if the turn answers 'asked'. "" for money, dates, counts and ordinary talk."""
    kinds, strong = asked_kinds(asked)
    kinds = [k for k in kinds if k in FULL_ANSWER]
    if not kinds or not 2 <= len(digits) <= 19:
        return ""
    rest = [bare(w) for w in words[:start] + words[end:]]
    others = sum(bool(w) and w not in FILLERS and not said_digits(w) for w in rest)
    if others and (not strong or others > 3 or len(digits) < 4) or len(digits) < 4 and not strong:
        return ""
    if any(PLAIN_BEFORE.fullmatch(bare(w)) for w in words[max(0, start - 3):start]):
        return ""
    if end < len(words) and PLAIN_AFTER.match(words[end].lower().strip("।,.?!")):
        return ""
    said = " ".join(words[start:end])
    if re.search(r"₹|\d[:.%]\d|\d,\d{2,3}(?!\d)|/-", said) or others and len(digits) < 7 and digits.endswith("000"):
        return ""
    if re.fullmatch(r"[0-3]?\d[-/.][01]?\d[-/.](?:(?:19|20)\d\d|\d\d)|(?:19|20)\d\d[-/][01]?\d[-/][0-3]?\d", said.strip("।,.?!;:()\"'")):
        return ""
    return "OTP" if "OTP" in kinds and len(digits) <= 8 else next((k for k in kinds if k != "OTP"), "OTP")


FILLERS |= set(REPEAT)

# 0 to 9 in each language, so a fake number is spoken (and a real one found) in the call's own language.
SPOKEN_DIGITS = {"hi": ["शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ"],
                 "en": ENGLISH_DIGITS,
                 "mr": "शून्य एक दोन तीन चार पाच सहा सात आठ नऊ".split(),
                 "ta": "பூஜ்ஜியம் ஒன்று இரண்டு மூன்று நான்கு ஐந்து ஆறு ஏழு எட்டு ஒன்பது".split(),
                 "te": "సున్నా ఒకటి రెండు మూడు నాలుగు ఐదు ఆరు ఏడు ఎనిమిది తొమ్మిది".split(),
                 "kn": "ಸೊನ್ನೆ ಒಂದು ಎರಡು ಮೂರು ನಾಲ್ಕು ಐದು ಆರು ಏಳು ಎಂಟು ಒಂಬತ್ತು".split(),
                 "ml": "പൂജ്യം ഒന്ന് രണ്ട് മൂന്ന് നാല് അഞ്ച് ആറ് ഏഴ് എട്ട് ഒമ്പത്".split(),
                 "bn": "শূন্য এক দুই তিন চার পাঁচ ছয় সাত আট নয়".split(),
                 "gu": "શૂન્ય એક બે ત્રણ ચાર પાંચ છ સાત આઠ નવ".split()}
for _words in SPOKEN_DIGITS.values():
    NUMBER_WORDS |= {norm(w): str(n) for n, w in enumerate(_words) if norm(w) not in NUMBER_WORDS}

# A name listed in Hindi script must also be found when Prisma writes it in English letters ("सुनीता" / "Sunita").
_CONSONANTS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह",
                       "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h".split()))
_VOWEL_SIGNS = dict(zip("ािीुूृेैोौ", "a i i u u ri e ai o au".split()))
_VOWELS = dict(zip("अआइईउऊऋएऐओऔ", "a a i i u u ri e ai o au".split()))


def name_key(word: str) -> str:
    """A rough sound-alike key, the same for 'सुनीता' and 'Sunita' or 'शर्मा' and 'Sharma'."""
    word = norm(word)
    if re.search(r"[\u0900-\u097f]", word):
        out = ""
        for i, ch in enumerate(word):
            nxt = word[i + 1] if i + 1 < len(word) else ""
            if ch in _CONSONANTS:
                out += _CONSONANTS[ch] + ("" if nxt in _VOWEL_SIGNS or nxt == "्" else "a")
            else:
                out += _VOWEL_SIGNS.get(ch) or _VOWELS.get(ch) or ("n" if ch == "ं" else "")
        word = out
    # Spellings differ mostly in 'a', 'h', long vowels and w/v: leave those out of the key.
    word = word.replace("w", "v").replace("ee", "i").replace("oo", "u").replace("f", "ph")
    return re.sub(r"(.)\1+", r"\1", re.sub(r"[ah]|[^a-z]", "", word))


def short_name_key(word: str) -> str:
    """For names whose rough key is too short to be safe ('नेहा'/'Neha', 'खान'/'Khan'): every sound but the last 'a'."""
    word = norm(word)
    if re.search(r"[\u0900-\u097f]", word):
        out = ""
        for i, ch in enumerate(word):
            nxt = word[i + 1] if i + 1 < len(word) else ""
            if ch in _CONSONANTS:  # the last consonant has no 'a' after it: 'अमन' is Aman
                out += _CONSONANTS[ch] + ("" if not nxt or nxt in _VOWEL_SIGNS or nxt == "्" else "a")
            else:
                out += _VOWEL_SIGNS.get(ch) or _VOWELS.get(ch) or ("n" if ch == "ं" else "")
        word = out
    word = word.replace("w", "v").replace("ee", "i").replace("oo", "u").replace("f", "ph").replace("ngh", "nh")
    return re.sub(r"[^a-z]", "", re.sub(r"(.)\1+", r"\1", word))


# Names whose usual English spelling doesn't follow the sounds. Add more here if your calls need them.
ENGLISH_SPELLINGS = {norm(hindi): english.split() for hindi, english in {
    "वर्मा": "verma", "जय": "jai", "राव": "rao", "रॉय": "roy", "राय": "rai roy", "नायर": "nair", "अय्यर": "iyer", "दुबे": "dubey",
    "ज़ैनब": "zainab", "सोनिया": "sonia", "सौरभ": "sourabh saurabh", "चौधरी": "chaudhary choudhary chowdhury",
    "मुखर्जी": "mukherjee", "बनर्जी": "banerjee", "चटर्जी": "chatterjee"}.items()}
ENGLISH_WORDS = {"man", "may", "sun", "ran", "tan", "main", "hum", "are"}  # everyday words that sound like a short name


NOT_NAMES = {norm(w) for w in ("से", "की", "का", "के", "ही", "भी", "तो", "अभी", "यहाँ", "वहाँ", "आपकी", "आपका",
                                "आपके", "बैंक", "कंपनी", "ऑफिस", "जी", "है", "हूँ", "और", "the", "from", "bank")}


def number_run(tokens: list[str], i: int) -> tuple[str, int]:
    """Digits said from tokens[i] on, as one string, and where they stop: 'नौ आठ, सात' -> '987'."""
    digits, j, times = "", i, 1
    while j < len(tokens):
        core = norm(tokens[j])
        if core in REPEAT:
            times = REPEAT[core]
        elif core.isdigit():
            digits, times = digits + core * times, 1
        elif j > i and norm(tokens[j - 1]) in ENGLISH_TENS and core in ENGLISH_DIGITS[1:]:  # "forty seven" is 47, not 407
            digits = digits[:-1] + NUMBER_WORDS[core]
        elif core in NUMBER_WORDS:
            digits, times = digits + NUMBER_WORDS[core] * times, 1
        else:
            break
        j += 1
    return digits, j


YEAR_WORDS = {norm(w) for w in ("में", "से", "साल", "सन", "तक", "in", "since", "year", "until", "till")}


def number_kind(digits: str, tokens: list[str], start: int, end: int, asked: list[str]) -> str | None:
    """What a long number is, from its length and the words around it. None: not a personal detail.

    asked is the turn that asked, so 'अपना अकाउंट नंबर बताइए' makes the next turn's number an account number."""
    kind = answer_kind(tokens, start, end, digits, " ".join(asked))
    if len(digits) < 4:  # "चार सात" is half a code if the turn is nothing else and answers "OTP बताइए". Otherwise it is kept
        return {"OTP": "otp", "": None}.get(kind, "number")
    english = any(norm(t) in ENGLISH_TENS or norm(t) in ENGLISH_TEENS for t in tokens[start:end])
    if re.fullmatch(r"(?:19|20)\d\d", digits) and not kind and not {norm(t) for t in tokens[:start][-6:]} & (OTP_WORDS | ACCOUNT_WORDS):
        around = {norm(t) for t in tokens[max(0, start - 1):start] + tokens[end:end + 1]}
        if around & YEAR_WORDS:
            return None  # "2019 में", "since 2021"
    if english and len(digits) < 8 and not kind and not {norm(t) for t in tokens[:start][-6:]} & (OTP_WORDS | ACCOUNT_WORDS):
        return None  # "nineteen eighty five" is a year and "eleven thirty" a time
    before = {norm(t) for t in (asked + tokens[:start])[-10:]}
    after = norm(tokens[end]) if end < len(tokens) else ""
    if after in CURRENCY or tokens[start].lstrip().startswith("₹"):
        return "amount"
    if len(digits) == 6 and before & PINCODE_WORDS:
        return "pincode"
    if len(digits) <= 8 and (before & OTP_WORDS or kind == "OTP"):
        return "otp"
    if len(digits) == 10 and digits[0] in "6789" and not before & ACCOUNT_WORDS:
        return "phone"
    if len(digits) == 12:
        return "aadhaar"
    return "account" if before & ACCOUNT_WORDS else "number"


# Words that show "मेरा नाम ..." or "... बोल रहा हूँ" is not giving a name: "मैं सच बोल रहा हूँ", "मेरा नाम अपडेट करना है".
NOT_SAID_NAMES = NOT_NAMES | {norm(w) for w in (
    "में पर को ने नहीं क्या कौन क्यों कैसे सच सचमुच झूठ सही ठीक गलत ग़लत साफ़ हिंदी हिन्दी अंग्रेज़ी इंग्लिश English तमिल मराठी गुजराती बंगाली पंजाबी तेलुगु कन्नड़ "
    "उर्दू भाषा यही वही यह ये वो वह जो जब तब इसलिए लेकिन मगर क्योंकि मुझे मुझको फिर फ़ोन मोबाइल नंबर स्पीकर माइक कुछ बहुत ज़ोर धीरे तेज़ ज़्यादा कम "
    "लिए बारे तरफ़ तरह बजाय पत्नी पति बेटा बेटी भाई बहन पिता पापा मम्मी माँ माता दोस्त पड़ोसी चाचा मामा सर मैडम साहब मैनेजर एजेंट कस्टमर ग्राहक वकील मालिक ओनर "
    "डॉक्टर इंजीनियर टीचर स्टूडेंट ड्राइवर एग्ज़ीक्यूटिव अधिकारी टीम सपोर्ट कर्मचारी उनकी उनका उनके उन्हें इनकी इनका उसका उसकी उसे मैं मेरा मेरी मेरे हम हमारा आप आपको आपसे "
    "सिर्फ़ केवल अब एक दो तीन आख़िरी आखिरी अंतिम पहली पहले दूसरी तीसरी बार बाद लगातार दोबारा दुबारा जल्दी सीधे सीधा हमेशा रोज़ कभी आज कल परसों देर घंटे घंटा मिनट दिन महीने "
    "साल सुबह शाम रात बाहर घर दुकान दूर पास यहीं वहीं ख़ुद खुद स्वयं अकेला अकेली शांति आराम प्यार मज़ाक ईमानदारी दिल मन बिल्कुल एकदम वास्तव इतना उतना कितना ऐसा ऐसे वैसे जैसे "
    "बात बातें शब्द सब सबको सबसे साथ बिना ब्रांच शाखा ऊँचा ऊंचा").split()}
# With these around, "मेरा नाम" is about the name, not the name itself.
ABOUT_THE_NAME = {norm(w) for w in ("में पर को से नहीं क्या गलत ग़लत सही ठीक अपडेट चेंज बदल बदलना बदलवाना बदला करना करवाना कराना कर करो करें कीजिए करके दिया दीजिए लिखा लिखना "
                                    "लिखिए नोट गया गई हटा हटाना हटाओ हटवाना जोड़ जोड़ना जुड़वाना डाल डालना डालिए दर्ज छपा आ आया आना आता कट कटा दिख दिखा दिखता लिस्ट स्पेलिंग होना चाहिए रहा रही "
                                    "update change correct wrong").split()}
GREETINGS = {norm(w) for w in ("जी", "हाँ", "हां", "हैलो", "हेलो", "नमस्ते", "नमस्कार", "अच्छा", "ओके", "hello", "hi", "yes", "ji", "haan")}
# "S. Kumar" and "A.K. Verma" are one name; "Rohan. My card is lost" is a name and a new sentence.
LATIN_NAME = r"([A-Z][A-Za-z'’]*(?:(?:\s+|(?<=\b[A-Z])\.\s*)[A-Z][A-Za-z'’]*){0,3})"
ENGLISH_NAME_RE = re.compile(r"\b[Mm]y (?:full |good )?name(?: is|['’]s)\s+" + LATIN_NAME + r"|\b[Tt]his is\s+" + LATIN_NAME + r"(?=,?\s+(?:speaking|here|calling|from)\b)")
ENGLISH_NOT_NAMES = NOT_NAMES | set("a an the and or but so i im my mine me we our us you your he she it its they this that these those there here is am are was were be been do does did "
                                    "have has had can could will would should may might must please need want wanted not no yes ok okay sir madam mam hello hi thanks thank what when "
                                    "where why how which who calling speaking regarding about for from with in on at to of as if then now just also because since still "
                                    "wrong correct updated misspelled spelled spelt missing changed registered account card loan number phone bank customer".split())


def names_said(text: str) -> list[tuple[str, str]]:
    """Names people give for themselves: 'मेरा नाम राजेश कुमार शर्मा है', 'मैं प्रिया बोल रही हूँ', 'my name is Rohan'. (name, gender)"""
    tokens = [t for t in text.split() if norm(t)]
    words = [norm(w) for w in tokens]
    stops = [bool(re.search(r"[।,.?!]$", t)) for t in tokens]  # the words before a pause belong together
    is_, am, say = norm("है"), norm("हूँ"), norm("बोल")
    found = []
    for i, w in enumerate(words):
        if w == norm("नाम") and i > 0 and words[i - 1] in (norm("मेरा"), norm("मेरी")) and not stops[i]:
            j = i + 1
            while j < len(words) and words[j] in (is_, norm("तो"), norm("जी")) and not stops[j]:  # "मेरा नाम है राजेश"
                j += 1
            start = j
            while j < len(words) and words[j] not in NOT_SAID_NAMES and words[j] != say and words[j] not in NUMBER_WORDS:
                j += 1
                if stops[j - 1]:
                    break
            span, after = words[start:j], words[j] if j < len(words) and not stops[j - 1] else ""
            if span and after not in ABOUT_THE_NAME and not set(span) & ABOUT_THE_NAME:
                ended = after in ("", is_, am, say, norm("और")) and len(span) <= 4
                found.append((" ".join(span if ended else span[:2]), ""))
        if w == say and words[i + 1:i + 2] in ([norm("रहा")], [norm("रही")]):
            gender = "female" if words[i + 1] == norm("रही") else "male"
            j = i  # back to the start of the name: 'मैं सिटी बैंक से प्रिया शर्मा बोल रही हूँ' -> 'प्रिया शर्मा'
            while j > 0 and i - j < 5 and words[j - 1] not in NOT_SAID_NAMES | GREETINGS and not stops[j - 1] \
                    and words[j - 1] not in NUMBER_WORDS:
                j -= 1
            span = words[j:i]
            about_self = norm("मैं") in words[max(0, j - 6):j] or words[i + 2:i + 3] == [am]
            if 1 <= len(span) <= 4 and about_self and all(
                    re.fullmatch(r"[\u0900-\u097f]+", x) or tokens[j + n][0].isupper() for n, x in enumerate(span)):
                found.append((" ".join(span), gender))
            me = max([k for k in range(max(0, i - 9), i) if words[k] == norm("मैं")], default=None)
            pause = next((k for k in range(me + 1, i) if stops[k]), None) if me is not None else None
            if pause and pause - me <= 4 and not set(words[me + 1:pause + 1]) & NOT_SAID_NAMES:  # 'मैं प्रिया, सिटी बैंक से बोल रही हूँ'
                found.append((" ".join(words[me + 1:pause + 1]), gender))
        elif w == say and i == len(words) - 1:  # 'मैं राजेश कुमार बोल...', cut off
            for size in (1, 2):
                span = words[max(0, i - size):i]
                if i > size and words[i - size - 1] == norm("मैं") and not set(span) & NOT_SAID_NAMES:
                    found.append((" ".join(span), ""))
    for m in ENGLISH_NAME_RE.finditer(text):
        span = []
        for word in re.findall(r"[A-Za-z'’]+", m[1] or m[2]):
            if norm(word) in ENGLISH_NOT_NAMES and len(word) > 1:  # "My name is Neha Verma And I need a loan"
                break
            span.append(norm(word))
        whole = m[1] or not {norm(w) for w in m[2].split()} & ENGLISH_NOT_NAMES  # "This is City Bank calling" gives no name
        if span and whole and max(map(len, span)) > 1:
            found.append((" ".join(span), ""))
    return found


class Redactor:
    """Every personal detail in one call, each replaced by the same fake every time it comes up."""

    def __init__(self, settings: dict, call: dict):
        self.rng = random.Random(call["id"])  # the same call always gets the same fakes
        self.lang = settings["language"].split("-")[0]  # no digit words for it: digits are written as numerals
        self.name_keys: dict[str, str] = {}  # sound-alike key -> name part, for names written in English letters
        self.short_keys: dict[str, str] = {}  # the same for short names, where only a full match is safe
        self.keep_amounts, self.fakes_from = settings["keep_amounts"], settings["fake_names"]
        self.name_parts: dict[str, tuple[str, str]] = {}  # spelling-proof name part -> (role, gender)
        self.fake: dict[tuple[str, str], str] = {}  # (kind, real value) -> fake value
        self.found: list[dict] = []  # kind, turn and fake of every replacement; real values stay in memory
        for person in call["known_names"]:
            self.add_name(person["name"], person["gender"])

    def add_name(self, name: str, gender: str) -> None:
        for n, part in enumerate(norm(w) for w in name.split()):
            if len(part) > 1 and part not in NOT_NAMES:
                role = "first" if n == 0 else "last"
                old = self.name_parts.get(part)
                self.name_parts[part] = (role, gender or (old[1] if old else ""))
                if len(name_key(part)) >= 3:  # very short keys would match ordinary words
                    self.name_keys.setdefault(name_key(part), part)
                for spelling in [part, *ENGLISH_SPELLINGS.get(part, [])]:
                    self.short_keys.setdefault(short_name_key(spelling), part)

    def name_part(self, core: str) -> str | None:
        """The listed name part this word is, in either script, or None."""
        if core in self.name_parts:
            return core
        if not re.fullmatch(r"[a-z]+", core) or len(core) < 3 or core in ENGLISH_WORDS:
            return None
        found = self.name_keys.get(name_key(core)) if len(name_key(core)) >= 3 else None
        return found or self.short_keys.get(short_name_key(core))

    def name_in(self, token: str) -> tuple[str, str] | None:
        """(listed name part, what follows it) for 'Neha', 'Neha's,' or 'राजेशजी', or None."""
        for end in (re.search(r"[।,.?!]*$", token), NAME_END_RE.search(token)):  # as it is first: Balaji is a whole name
            if part := self.name_part(norm(token[:end.start()])):
                return part, token[end.start():]
        return None

    def split_names(self, text: str) -> str:
        """'Neha/Rajesh' and 'Rajesh-ji' become separate words, but 'km/h' and 'follow-up' stay as they are."""
        def split(token: str) -> str:
            if "@" in token:  # an email is one detail, even with a name in it
                return token
            parts = re.split(r"([/,-])(?=\S)", token)
            return " ".join(parts) if len(parts) > 1 and any(self.name_in(p) for p in parts[::2]) else token
        return " ".join(split(t) for t in text.split())

    def fake_for(self, kind: str, real: str) -> str:
        key = (kind if kind in ("first", "last", "email", "pan") else "digits", real)  # one fake per number, however it's called
        if key not in self.fake:
            used = set(self.fake.values())
            if kind in ("first", "last"):
                role, gender = self.name_parts[real]
                pool = self.fakes_from["last"] if role == "last" else self.fakes_from.get(gender) or \
                    self.fakes_from["female"] + self.fakes_from["male"]
                choices = [p for p in pool if norm(p) != real and p not in used] or pool
                value = self.rng.choice(choices)
            elif kind == "email":
                value = f"user{len(self.fake) + 1}@example.com"
            elif kind == "pan":
                value = "".join(self.rng.choice("ABCDEFGHJKLMNPRSTUVWXYZ") for _ in range(5)) + \
                    "".join(self.rng.choice("0123456789") for _ in range(4)) + self.rng.choice("ABCDEFGHJKLMNPRSTUVWXYZ")
            else:  # same number of digits; a phone number still looks like a phone number
                while True:
                    value = (self.rng.choice("6789") if kind == "phone" else str(self.rng.randint(1, 9))) + \
                        "".join(self.rng.choice("0123456789") for _ in range(len(real) - 1))
                    if value != real and value not in used:
                        break
            self.fake[key] = value
        return self.fake[key]

    def say_digits(self, digits: str, kind: str) -> tuple[str, str]:
        """A fake number as written ('98765 43210') and as spoken, digit by digit, so it's never read as one big number."""
        size = 5 if kind == "phone" else 3 if len(digits) == 6 else 4
        groups = [digits[i:i + size] for i in range(0, len(digits), size)]
        words = SPOKEN_DIGITS.get(self.lang, list("0123456789"))
        return " ".join(groups), ", ".join(" ".join(words[int(d)] for d in g) for g in groups)

    def redact(self, text: str, turn: int, asked: str = "") -> tuple[str, str]:
        """(transcript line with [fakes] marked, the same line as Timbre should say it). asked: the turn that asked."""
        text = self.split_names(join_pan(loan_digits(join_emails(PLUS_91_RE.sub("", text), asked), asked)))
        tokens, written, spoken, i = text.split(), [], [], 0
        while i < len(tokens):
            token, core = tokens[i], norm(tokens[i])
            digits, end = number_run(tokens, i)
            kind = number_kind(digits, tokens, i, end, asked.split()) if end > i else None
            if kind and kind != "amount" or kind == "amount" and not self.keep_amounts:
                fake = self.fake_for(kind, digits)
                shown, said = self.say_digits(fake, kind)
                tail = re.search(r"[।,.?!]+$", tokens[end - 1])
                tail = tail.group() if tail else ""
                written.append(f"[{shown}]{tail}")
                spoken.append(f"{said}{tail}")
                self.found.append({"kind": kind, "turn": turn, "fake": shown, "real": digits})
                i = end
                continue
            if end > i:  # a short number or an amount: kept as it was said
                written += tokens[i:end]
                spoken += tokens[i:end]
                i = end
                continue
            if EMAIL_RE.search(token) or PAN_RE.match(core):
                kind = "email" if "@" in token else "pan"
                real = EMAIL_RE.search(token).group().lower() if kind == "email" else core
                fake = self.fake_for(kind, real)
                written.append(f"[{fake}]")
                spoken.append(fake)
                self.found.append({"kind": kind, "turn": turn, "fake": fake, "real": real})
            elif self.name_in(token):
                core, tail = self.name_in(token)
                role = self.name_parts[core][0]
                fake = self.fake_for(role, core)
                written.append(f"[{fake}]{tail}")
                spoken.append(f"{fake}{tail}")
                self.found.append({"kind": "name", "turn": turn, "fake": fake, "real": core})
            else:
                written.append(token)
                spoken.append(token)
            i += 1
        return " ".join(written), " ".join(spoken)

    def leaks(self, heard: str) -> set[str]:
        """Real details that can still be heard in a re-voiced turn: the measurement that makes a call shareable."""
        heard = self.split_names(join_pan(loan_digits(join_emails(heard), least=3)))
        tokens, found, i = heard.split(), set(), 0
        while i < len(tokens):
            digits, end = number_run(tokens, i)
            if end > i:
                found |= {f["real"] for f in self.found if f["kind"] not in ("name", "email", "pan") and f["real"] in digits}
                i = end
            else:
                i += 1
        lowered = heard.lower()
        heard_names = {self.name_in(t)[0] for t in tokens if self.name_in(t)}
        found |= {f["real"] for f in self.found if f["kind"] == "name" and f["real"] in heard_names}
        found |= {f["real"] for f in self.found if f["kind"] in ("email", "pan") and f["real"].strip("@") in lowered}
        return found


# ---------------------------------------------------------------------------
# The calls file: checked in full before anything is sent
# ---------------------------------------------------------------------------

def load_settings(path: Path, audio_dir: Path) -> dict:
    settings = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(settings["keep_amounts"], bool):
        raise ValueError("keep_amounts must be true or false, without quotes.")
    for key in ("female", "male", "last"):
        if not settings["fake_names"][key]:
            raise ValueError(f"fake_names.{key} is empty. List at least one name to use instead of real ones.")
    settings["language"]
    ids = [c["id"] for c in settings["calls"]]
    if not ids:
        raise ValueError("There are no calls under \"calls\".")
    if len(set(ids)) != len(ids):
        raise ValueError(f"Two calls share an id in {path.name}. Give every call its own id.")
    for call in settings["calls"]:
        if not re.fullmatch(r"[A-Za-z0-9_]+", call["id"]):
            raise ValueError(f"Call id '{call['id']}' must be letters, numbers and _ only.")
        roles = call["channels"]
        if len(roles) != 2 or roles[0] == roles[1]:
            raise ValueError(f"{call['id']}: 'channels' needs two different names, left first, like [\"agent\", \"customer\"].")
        for role in roles:
            check_voice(call["voices"][role], f"{call['id']} {role}")
        if call["voices"][roles[0]] == call["voices"][roles[1]]:
            raise ValueError(f"{call['id']}: give the two people different voices, so listeners can tell them apart.")
        for person in call["known_names"]:
            if person["gender"] not in ("male", "female") or not person["name"].strip():
                raise ValueError(f"{call['id']}: every known name needs a \"name\" and a \"gender\" of \"male\" or \"female\".")
        audio = audio_dir / call["file"]
        if not audio.exists():
            raise ValueError(f"{audio} is missing. Run make-sample first, or check the file name in {path.name}.")
        with wave.open(str(audio)) as w:
            if w.getsampwidth() != 2 or w.getnchannels() != 2:
                raise ValueError(f"{audio.name} must be a 16-bit stereo WAV, with one person on each channel.")
    return settings


# ---------------------------------------------------------------------------
# Splitting a call into turns: each channel is one person, and a turn ends where they stop talking
# ---------------------------------------------------------------------------

FRAME_S = 0.02


def read_stereo(path: Path) -> tuple[int, array, array]:
    with wave.open(str(path)) as w:
        rate, frames = w.getframerate(), array("h", w.readframes(w.getnframes()))
    return rate, frames[0::2], frames[1::2]


def find_turns(samples: array, rate: int, threshold: int, pause_s: float) -> list[tuple[int, int]]:
    """(start, end) sample positions where this person is talking: loud frames, with pauses under pause_s inside a turn."""
    size = int(rate * FRAME_S)
    loud = []
    for i in range(0, len(samples) - size + 1, size):
        frame = samples[i:i + size]
        loud.append((sum(s * s for s in frame) / size) ** 0.5 > threshold)
    turns, start, quiet = [], None, 0
    for n, is_loud in enumerate(loud + [False] * int(pause_s / FRAME_S + 1)):
        if is_loud:
            start, quiet = (n if start is None else start), 0
        elif start is not None:
            quiet += 1
            if quiet * FRAME_S >= pause_s:
                end = n - quiet + 1
                if (end - start) * FRAME_S >= 0.25:  # a click or a cough is not a turn
                    turns.append((max(0, start * size - int(0.1 * rate)), min(len(samples), end * size + int(0.1 * rate))))
                start = None
    pieces = []  # one Prisma request takes up to 30 s, so a long turn is sent in pieces
    for s, e in turns:
        while e - s > 28 * rate:
            pieces.append((s, s + 28 * rate))
            s += 28 * rate
        pieces.append((s, e))
    return pieces


def write_wav(path: Path, samples: array, rate: int, channels: int = 1) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


def read_mono(path: Path) -> array:
    with wave.open(str(path)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        return array("h", w.readframes(w.getnframes()))


# ---------------------------------------------------------------------------
# Prisma: one REST request per turn, then again on the re-voiced turn for the leak check
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def transcribe(path: Path, language: str, keyterms: list[str], key: str) -> str:
    import requests

    data = {"model": STT_MODEL, "language_code": language, "format": "transcribe"}
    if keyterms:
        data["keyterms"] = json.dumps(keyterms, ensure_ascii=False)
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=data, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the turn again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            return response.json().get("transcript", "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


def synthesize(client: TimbreClient, text: str, voice: str, language: str, rate: int) -> array:
    """One re-voiced turn, sent again when the connection drops (the client already retries empty audio and 5xx)."""
    for attempt in range(1, TRIES + 1):
        try:
            audio = client.synthesize(text, voice=voice, model=MODEL, language=language,
                                      audio_config=AudioConfig(sample_rate=rate))
            break
        except TimbreError as err:
            if "Could not reach" not in str(err) or attempt == TRIES:
                raise
            print(f"  Retrying ({attempt} of {TRIES - 1}): the connection to Timbre dropped. Waiting {3 * attempt}s.")
            time.sleep(3 * attempt)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "clip.wav"
        path.write_bytes(audio)
        return read_mono(path)


# ---------------------------------------------------------------------------
# anonymise: every call, turn by turn
# ---------------------------------------------------------------------------

def stamp(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{int(seconds % 60):02d}"


def anonymise_call(settings: dict, call: dict, args, client: TimbreClient, totals: dict) -> dict:
    rate, left, right = read_stereo(args.audio / call["file"])
    roles = call["channels"]
    turns = sorted([(s, e, roles[0]) for s, e in find_turns(left, rate, args.threshold, args.pause)] +
                   [(s, e, roles[1]) for s, e in find_turns(right, rate, args.threshold, args.pause)])
    print(f"Call {call['id']} (stereo, {len(left) / rate:.1f} s, {len(turns)} turns):")
    if not turns:
        raise ValueError(f"No speech found in {call['file']}. If the call is quiet, lower --threshold (now {args.threshold}).")
    redactor = Redactor(settings, call)
    keyterms = [p["name"] for p in call["known_names"]]
    heard = []
    with tempfile.TemporaryDirectory() as tmp:
        for n, (s, e, role) in enumerate(turns, start=1):
            clip = Path(tmp) / f"turn_{n:02d}.wav"
            write_wav(clip, (left if role == roles[0] else right)[s:e], rate)
            heard.append(transcribe(clip, settings["language"], keyterms, client.api_key))
            totals["prisma_original"] += (e - s) / rate
        for text in heard:  # names people give for themselves count on every turn, before and after
            for name, gender in names_said(text):
                redactor.add_name(name, gender)

        tracks = {role: array("h") for role in roles}
        lines, leaked, previous_end = [], set(), None
        for n, ((s, e, role), text) in enumerate(zip(turns, heard), start=1):
            written, spoken = redactor.redact(text, n, last_ask(heard[:n - 1]))
            if not spoken.strip():
                continue
            check_tags(spoken)
            clip = synthesize(client, spoken, call["voices"][role], settings["language"], rate)
            totals["billable"] += len(spoken)
            gap = 0.15 if previous_end is None else min(1.2, max(0.15, (s - previous_end) / rate))
            previous_end = e
            start = max(len(t) for t in tracks.values()) + int(gap * rate)
            for name, track in tracks.items():  # both channels move on together; only the speaker's has sound
                track.extend(array("h", bytes(2 * (start - len(track)))))
                track.extend(clip if name == role else array("h", bytes(2 * len(clip))))
            path = Path(tmp) / f"anon_{n:02d}.wav"
            write_wav(path, clip, rate)
            back = transcribe(path, settings["language"], [], client.api_key)  # the leak check
            totals["prisma_check"] += len(clip) / rate
            leaked |= redactor.leaks(back)
            lines.append(f"[{stamp(start / rate)}] {role}: {written}")
            print(f"  {stamp(start / rate)} {role:<9} {written}")
    longest = max(len(t) for t in tracks.values())
    for track in tracks.values():
        track.extend(array("h", bytes(2 * (longest - len(track)))))
    stereo = array("h", bytes(4 * longest))
    stereo[0::2], stereo[1::2] = tracks[roles[0]], tracks[roles[1]]

    details = {f["real"]: f for f in redactor.found}  # each real detail once, however often it was said
    kinds = {}
    for f in details.values():
        kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
    shareable = not leaked
    for place in ("shareable", "held_back"):  # an earlier run's copy may still hold a detail this run caught
        for name in ("anonymised.wav", "transcript.txt", "replacements.json"):
            (args.out / place / call["id"] / name).unlink(missing_ok=True)
    folder = args.out / ("shareable" if shareable else "held_back") / call["id"]
    write_wav(folder / "anonymised.wav", stereo, rate, channels=2)
    (folder / "transcript.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (folder / "replacements.json").write_text(json.dumps(  # the fakes and where they are; real values are never saved
        [{k: f[k] for k in ("kind", "turn", "fake")} for f in redactor.found], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    summary = ", ".join(f"{v} {k}" for k, v in sorted(kinds.items())) or "nothing"
    verdict = "shareable" if shareable else f"HELD BACK, {len(leaked)} real detail(s) still heard"
    print(f"  replaced: {summary}")
    print(f"  leak check: {len(leaked)} of {len(details)} real details heard in the anonymised call -> {verdict}")
    return {"call": call["id"], "turns": len(lines), "seconds": round(longest / rate, 1),
            **{k: kinds.get(k, 0) for k in ("name", "phone", "account", "otp", "aadhaar", "number", "email", "pan")},
            "details_replaced": len(details), "details_heard_after": len(leaked),
            "shareable": "yes" if shareable else "no", "folder": folder.relative_to(args.out).as_posix()}


def anonymise(args) -> None:
    settings = load_settings(args.calls, args.audio)
    client = TimbreClient()
    totals = {"billable": 0, "prisma_original": 0.0, "prisma_check": 0.0}
    rows = [anonymise_call(settings, call, args, client, totals) for call in settings["calls"]]
    args.out.mkdir(parents=True, exist_ok=True)
    with open(args.out / "report.csv", "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel opens it
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    held = sum(r["shareable"] == "no" for r in rows)
    print(f"Saved report.csv and {len(rows)} anonymised call(s) to {args.out} ({len(rows) - held} shareable, "
          f"{held} held back). Details replaced: {sum(r['details_replaced'] for r in rows)}. "
          f"Billable characters: {totals['billable']}. Audio sent to Prisma: "
          f"{totals['prisma_original'] + totals['prisma_check']:.1f} s ({totals['prisma_original']:.1f} s of calls, "
          f"{totals['prisma_check']:.1f} s for the leak check)")


# ---------------------------------------------------------------------------
# make-sample: two made-up calls, voiced by Timbre 3, agent left and customer right
# ---------------------------------------------------------------------------

SAMPLE_RATE = 8000  # narrowband telephony, what a call-centre recorder keeps


def make_sample(args) -> None:
    calls = json.loads(args.script.read_text(encoding="utf-8"))["calls"]
    for call in calls:
        if not re.fullmatch(r"[A-Za-z0-9_]+", call["id"]):
            raise ValueError(f"Call id '{call['id']}' must be letters, numbers and _ only.")
        for turn in call["turns"]:
            if turn["speaker"] not in call["voices"]:
                raise ValueError(f"{call['id']}: speaker {turn['speaker']!r} is not in 'voices'.")
            check_tags(turn["text"])
        for role, voice in call["voices"].items():
            check_voice(voice, f"{call['id']} {role}")
        if len(call["voices"]) != 2:
            raise ValueError(f"{call['id']}: 'voices' needs exactly two people, like agent and customer.")
    client, billable = TimbreClient(), 0
    for call in calls:
        roles = list(call["voices"])
        tracks = {role: array("h") for role in roles}
        for turn in call["turns"]:
            clip = synthesize(client, turn["text"], call["voices"][turn["speaker"]], call["language"], SAMPLE_RATE)
            billable += len(turn["text"])
            for role, track in tracks.items():
                track.extend(array("h", bytes(int(0.6 * SAMPLE_RATE) * 2)))
                track.extend(clip if role == turn["speaker"] else array("h", bytes(2 * len(clip))))
            print(f"  {call['id']}  {turn['speaker']:<9} {len(clip) / SAMPLE_RATE:4.1f}s  {turn['text']}")
        stereo = array("h", bytes(4 * len(tracks[roles[0]])))
        stereo[0::2], stereo[1::2] = tracks[roles[0]], tracks[roles[1]]
        write_wav(args.out / f"{call['id']}.wav", stereo, SAMPLE_RATE, channels=2)
    print(f"Saved {len(calls)} stereo call(s) to {args.out} (left: {roles[0]}, right: {roles[1]}). "
          f"Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample calls with Timbre 3, agent left and customer right")
    m.add_argument("--script", type=Path, default=HERE / "sample_calls.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_calls")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    a = sub.add_parser("anonymise", help="transcribe, replace personal details, re-voice and leak-check every call")
    a.add_argument("--calls", type=Path, default=HERE / "calls.json")
    a.add_argument("--audio", type=Path, default=HERE / "sample_calls", help="folder with the calls' stereo WAV files")
    a.add_argument("--out", type=Path, default=HERE / "out")
    a.add_argument("--threshold", type=int, default=400,
                   help="how loud a 20 ms frame must be to count as speech (raise it for noisy lines)")
    a.add_argument("--pause", type=float, default=0.7, help="seconds of quiet that end a turn")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_calls", args.force)
        make_sample(args)
    else:
        anonymise(args)


if __name__ == "__main__":
    run(main)
```

</details>
