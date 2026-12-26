# LiveKit phone agent for hotel bookings

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Build a LiveKit Hindi voice agent that answers a hotel's booking calls in Hindi or English, reads each booking back, and saves it only after the caller says yes.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 60 seconds: the agent greets the caller and says it is an AI, a Hindi caller picks the deluxe room, hears the booking read back, says yes and gets booking number 1001, then an English caller says yes and gets booking number 1002.

| | |
|---|---|
| **Time needed** | About 30 minutes the first time |
| **Cost** | About ₹3 to answer the two sample calls (1,406 characters, 41 seconds of audio and about 4,900 Evon tokens). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Advanced. The sample calls need no coding, but real phone calls need a LiveKit project and a phone number. |
| **Language of the sample** | Hindi in Hindi script (देवनागरी), and Indian English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A Gnani key with **LLM access** ([why](#2-a-gnani-api-key)) and about 450 MB of free disk space. **No LiveKit account** for the sample calls. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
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

A small hotel in Udaipur gets booking calls all day, some in Hindi and some in English. This program answers them. It asks for the date, the number of nights and the number of guests, says which rooms are free and what they cost, and makes the booking.

It runs on **LiveKit Agents**, a free, open-source toolkit for voice agents. LiveKit carries the sound of the call and handles the turn-taking. Gnani's official LiveKit add-on does the hearing and speaking.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [hotel.json](hotel.json) | Rooms, prices, busy dates and the sentences the agent says | `"id": "deluxe", "sleeps": 3, "count": 3, "price": 4500` |
| A phone call | A recorded sample call, or a real call through LiveKit | "मुझे पच्चीस दिसंबर से दो रातों के लिए कमरा चाहिए।" |

**On every turn of the call:**

| Step | What happens | Who does it |
|---|---|---|
| 1. Hear | The caller's words become text, in Hindi or English | **Prisma**, Gnani's speech-to-text service |
| 2. Decide | It picks the next step: check rooms, or read the booking back | **Evon**, Gnani's AI writing model |
| 3. Look up | Free rooms, prices, dates and booking numbers are worked out | Plain Python, from `hotel.json` |
| 4. Speak | The answer is said aloud | **Timbre 3**, Gnani's text-to-speech service |

**The AI never makes up a price.** Evon only chooses which step comes next. Python does the sums and fills in ready-made sentences. If Evon writes a sentence with a price in it, or says a booking is confirmed, Python doesn't let it be spoken.

**Nothing is booked without a yes.** The agent reads back the name, room, dates, guests and total. Python, not the AI, then listens for a plain yes in Hindi or English. "That's correct" and "ठीक है" count as a yes; "please correct it" and "ठीक कर दीजिए" don't. A no, a change, a cut-short read-back or an unclear answer books nothing, and the agent asks again.

**You get:**

| You get | What it is |
|---|---|
| `hindi.wav`, `english.wav` | Recordings of both calls, caller and agent |
| `calls.json` | Every line said, every step taken and how long the caller waited |
| `sample_bookings.sqlite` | The bookings, in a small database file |

The same agent code answers the sample recordings and real LiveKit calls, so you can get the conversation right before you pay for a phone number.

## Which languages does this work with?

Hindi and English. The caller chooses by speaking, and can switch in the middle of a call.

| The caller speaks | The agent answers in | What to expect |
|---|---|---|
| Hindi (`hi-IN`) | Hindi | **Recommended.** Tested with one sample call. |
| Indian English (`en-IN`) | English | Tested with one sample call. |
| Hindi with English words | The language of most of the sentence | The sample callers do this a little ("25 December"). Longer mixed sentences are **not tested**. |
| Any other language | Hindi or English | Not supported. The program has no sentences for it. |

The agent switches language only when the caller says three or more words, because "OK" and "yes" are used in both.

**Why is the sample in Hindi?** Most of the sample hotel's callers speak Hindi, so the greeting is in Hindi, with one English line to tell callers they can use either.

**Why Hindi script and not English letters?** The voice reads `कमरा` correctly because the script says exactly how it sounds. `kamra` leaves it to guess. **Hindi typed in English letters is not recommended, and not tested.** There is one exception: Evon writes the guest's name, and it wrote "Rohan Mehta" in English letters inside the Hindi sentence. The voice still said it correctly.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `kamra` in English letters and it turns into `कमरा` as you go. Paste the result into `hotel.json`.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [hotel_agent.py](hotel_agent.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [hotel.json](hotel.json) | **The hotel:** a made-up one in Udaipur, with its rooms, prices, busy dates and sentences. | **Yes**, to use your own ([how](#describe-your-hotel)) |
| [sample_caller.json](sample_caller.json) | **The two sample callers** and what they say. | Only to change the test calls ([how](#add-your-own-test-calls)) |
| `sample_caller/` | **The callers' recordings,** three turns each. They are Timbre 3 voices, not real people. | No |
| [sample_evon_turns.json](sample_evon_turns.json) | What Prisma heard and what Evon decided on a real run, saved so the free test can replay it. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon and LiveKit settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Recordings, call reports and bookings are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** For the sample calls you don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, open a terminal in this folder and skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

**Your key needs LLM access, so it can use Evon.** If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`66-livekit-hotel-agent`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This reads [requirements.txt](requirements.txt) and downloads what's listed. LiveKit is a big add-on (about 400 MB), so this can take a few minutes.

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

No quotes and no spaces. The file also has two lines for Evon, `LLM_BASE_URL` and `LLM_MODEL`, already filled in. **Leave them as they are.** Evon uses the same Gnani key, so **leave `LLM_API_KEY` empty.** Leave the three `LIVEKIT_` lines empty too: they are only for [real phone calls](#put-it-on-a-phone-line). **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs both sample calls against a pretend version of Gnani's services on your own computer. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Windows:**

```powershell
python dry_run.py hotel_agent.py call --out out/test
```

**Mac:**

```bash
python3 dry_run.py hotel_agent.py call --out out/test
```

**You should see** both calls, line by line, and two bookings at the end:

```text
Call hindi from +91 00000 00001:
  agent   नमस्ते, होटल चाँदनी वाटिका, उदयपुर में आपका स्वागत है। मैं इस होटल की एआई असिस्टेंट हूँ, इंसान नहीं। I am an AI assistant, and you can also speak in English. बताइए, आप कब आना चाहते हैं, कितनी रातों के लिए, और कितने लोग हैं?
  caller  नमस्ते। मुझे 25 December से दो रातों के लिए कमरा चाहिए। हम दो लोग हैं।
    tool  check_rooms(2026-12-25, 2, 2) -> free: deluxe, family
  agent   शुक्रवार, 25 दिसंबर से, 2 रातें, 2 मेहमान। ये कमरे खाली हैं: डीलक्स कमरा, कुल 10,800 रुपये। या फ़ैमिली सुइट, कुल 17,280 रुपये। आप कौन सा कमरा लेंगे, और बुकिंग किस नाम से करूँ?
  caller  डीलक्स कमरा दे दीजिए। नाम रोहन मेहता।
    tool  read_back_booking(deluxe, 2026-12-25, 2, 2, Rohan Mehta) -> read back, waiting for a yes
  ...
  waited  0.8s, 0.8s, 1.6s for each answer
Call english from +91 00000 00002:
  ...
    tool  confirm_booking() -> booked, number 1002
  agent   Thank you! Your booking is confirmed. Your booking number is 1 0 0 2. Check-in is from two in the afternoon, and you pay at the hotel.
  waited  0.8s, 0.8s, 1.6s for each answer
2 booking(s):
  1001  deluxe    2026-12-25  2 night(s)  2 guest(s)  Rs 10,800  Rohan Mehta  +91 00000 00001
  1002  family    2026-12-29  1 night(s)  4 guest(s)  Rs 8,640  Anita Desai  +91 00000 00002
Saved the calls to out\test. Billable characters: 1406. Prisma audio: 25.3 s. Evon: 4 call(s), 0 tokens.
[dry run] 14 request(s), 1406 billable characters
```

(On a Mac the folder is shown as `out/test`.)

The recordings in `out/test` are quiet beeps in place of the agent's voice. The pretend Prisma and Evon replay their answers from a real run, saved in [sample_evon_turns.json](sample_evon_turns.json). **That's expected.** The LiveKit part, the prices, the read-back and the bookings are the real ones.

### Step 5: Answer the sample calls for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python hotel_agent.py call
```

**Mac:**

```bash
python3 hotel_agent.py call
```

This takes about a minute and costs about ₹3. **You should see** the calls appear line by line, at the speed of a real call:

```text
Call hindi from +91 00000 00001:
  agent   नमस्ते, होटल चाँदनी वाटिका, उदयपुर में आपका स्वागत है। मैं इस होटल की एआई असिस्टेंट हूँ, इंसान नहीं। I am an AI assistant, and you can also speak in English. बताइए, आप कब आना चाहते हैं, कितनी रातों के लिए, और कितने लोग हैं?
  caller  नमस्ते।
  caller  मुझे 25 December से दो रातों के लिए कमरा चाहिए। हम दो लोग हैं।
    tool  check_rooms(2026-12-25, 2, 2) -> free: deluxe, family
  agent   शुक्रवार, 25 दिसंबर से, 2 रातें, 2 मेहमान। ये कमरे खाली हैं: डीलक्स कमरा, कुल 10,800 रुपये। या फ़ैमिली सुइट, कुल 17,280 रुपये। आप कौन सा कमरा लेंगे, और बुकिंग किस नाम से करूँ?
  caller  डीलक्स कमरा दे दीजिए। नाम रोहन मेहता।
    tool  read_back_booking(deluxe, 2026-12-25, 2, 2, Rohan Mehta) -> read back, waiting for a yes
  agent   मैं बुकिंग दोहराती हूँ। Rohan Mehta जी के नाम से, डीलक्स कमरा, शुक्रवार, 25 दिसंबर से रविवार, 27 दिसंबर तक, 2 रातें, 2 मेहमान। कुल 10,800 रुपये। क्या मैं इसे पक्का कर दूँ?
  caller  जी हाँ। पक्का कर दीजिए।
    tool  confirm_booking() -> booked, number 1001
  agent   धन्यवाद! आपकी बुकिंग पक्की हो गई है। बुकिंग नंबर है 1 0 0 1। चेक-इन दोपहर दो बजे से है, और भुगतान होटल में करना है।
  waited  1.9s, 1.7s, 1.8s for each answer
Call english from +91 00000 00002:
  ...
    tool  confirm_booking() -> booked, number 1002
  agent   Thank you! Your booking is confirmed. Your booking number is 1 0 0 2. Check-in is from two in the afternoon, and you pay at the hotel.
  waited  1.7s, 1.8s, 1.8s for each answer
2 booking(s):
  1001  deluxe    2026-12-25  2 night(s)  2 guest(s)  Rs 10,800  Rohan Mehta  +91 00000 00001
  1002  family    2026-12-29  1 night(s)  4 guest(s)  Rs 8,640  Anita Desai  +91 00000 00002
Saved the calls to ...\66-livekit-hotel-agent\out. Billable characters: 1406. Prisma audio: 40.8 s. Evon: 4 call(s), 4890 tokens.
```

**How to read it:**

| Line | What it means |
|---|---|
| `agent` | What the agent said |
| `caller` | What Prisma heard the caller say. A short pause can split one turn into two lines. |
| `tool` | The step taken, its details, and what Python answered. Evon picks `check_rooms` and `read_back_booking`. Python alone does `confirm_booking`. |
| `waited` | The wait between the caller's last word and the agent's first sound, one number per turn |

The caller waited between 1.7 and 1.9 seconds for each answer. That is noticeable on a phone call. See [Tips for a LiveKit Hindi voice agent](#tips-for-a-livekit-hindi-voice-agent) for what affects it. Your waits, and small details of what Prisma hears, vary between runs.

### Step 6: Listen to the calls

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `hindi.wav`, `english.wav` | The two calls, with the real waits left in. About 70 seconds each. | Double-click to play. |
| `calls.json` | Every line, step, wait and cost figure | Any text editor |
| `sample_bookings.sqlite` | The bookings from this run. It starts empty each time you run `call`. | You've already seen what's in it: the `2 booking(s)` list in Step 5 |
| `evon_turns.json` | What Prisma heard and what Evon decided, in the same layout as `sample_evon_turns.json` | Any text editor |

This is one step in `calls.json`. Evon turned the caller's words into a date and two numbers, and Python answered with the free rooms:

```text
{
  "tool": "check_rooms",
  "arguments": {
    "check_in": "2026-12-25",
    "nights": 2,
    "guests": 2
  },
  "result": "free: deluxe, family"
}
```

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Test the conversation by text

This sends the callers' words to Evon as text, with no hearing and no voice. It is the cheapest way to check a change to your hotel file or test calls. Only Evon is billed: about 2,500 tokens for the Hindi call, which is under ₹0.15.

**Windows:**

```powershell
python hotel_agent.py call --text --only hindi --out out/text
```

**Mac:**

```bash
python3 hotel_agent.py call --text --only hindi --out out/text
```

**You should see** the same conversation, without the `waited` line. No recording is saved.

### Step 8 (optional): Make the sample callers again

You only need this if you change what the callers say. It uses 290 Timbre characters, about ₹0.52.

**Windows:**

```powershell
python hotel_agent.py make-sample --out out/sample_caller
```

**Mac:**

```bash
python3 hotel_agent.py make-sample --out out/sample_caller
```

Then answer the new recordings:

**Windows:**

```powershell
python hotel_agent.py call --audio out/sample_caller
```

**Mac:**

```bash
python3 hotel_agent.py call --audio out/sample_caller
```

Without `--out`, the program stops and says `sample_caller is the sample that comes with this cookbook, so it was not replaced`. To replace it on purpose, add `--force`.

## Make it your own

### Describe your hotel

Open [hotel.json](hotel.json) in any text editor (Notepad, TextEdit, VS Code) and change the values. Change this file itself, not a copy, because real calls always read `hotel.json`.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The settings at the top

All of them are **needed**.

| Setting | What it means | Example from the sample |
|---|---|---|
| `name` | The hotel's name, in both languages | `"en-IN": "Hotel Chandni Vatika, Udaipur"` |
| `today` | The date the agent thinks it is. The sample fixes it so the sample calls always work. **Set it to `""` for real calls**, and the agent uses the real date. | `"2026-12-22"` |
| `voice` | The agent's voice ([list](#the-13-voices)) | `"Shivani"` |
| `max_nights` | The longest stay a caller can book | `14` |
| `book_ahead_days` | How many days ahead bookings are open | `180` |
| `rooms` | One entry for each kind of room (next table) | |
| `busy_season` | Dates when prices go up, by how many percent. Use `[]` for none. | `"from": "2026-12-24", "to": "2027-01-02", "add_percent": 20` |
| `already_booked` | Rooms that are taken before the agent starts. Use `[]` for none. | `"room": "deluxe", "check_in": "2026-12-25", "nights": 2, "rooms": 1` |
| `listen_for` | Names and words Prisma should listen out for, such as your hotel and room names | `"Chandni Vatika"` |
| `greeting` | The first thing the caller hears. **Keep the line that says it is an AI.** | |
| `say` | The sentences with dates, prices and numbers, in both languages ([how](#change-what-the-agent-says)) | |

#### The fields of one room

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the program. Callers never hear it. | One English word, different for each room |
| `name` | What callers hear | Needed in both `hi-IN` and `en-IN` |
| `sleeps` | The most guests it takes | A whole number, no quotes |
| `count` | How many of these rooms you have | A whole number, no quotes |
| `price` | Rupees per night, tax included | A whole number, no quotes and no comma |

#### Example: how the price is worked out

The left side is what's in [hotel.json](hotel.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
"price": 4500                                 -> a normal night in the deluxe room is Rs 4,500
"from": "2026-12-24", "to": "2027-01-02",
"add_percent": 20                             -> a night in the busy season is Rs 5,400
                                              -> two nights from 25 December are Rs 10,800
```

#### A blank room to start from

```json
{"id": "YOUR_ID", "name": {"hi-IN": "YOUR NAME IN HINDI", "en-IN": "YOUR NAME IN ENGLISH"}, "sleeps": 2, "count": 4, "price": 3000}
```

**A missing comma is the most common mistake.** Put a comma between rooms, but not after the last one.

Check your changes with [Step 7](#step-7-optional-test-the-conversation-by-text), which costs very little. The program checks the whole file first, so a mistake in it costs nothing. The free test in Step 4 only knows the sample hotel's rooms.

### Change what the agent says

The sentences are under `say`, once for `hi-IN` and once for `en-IN`. Python fills in the words in curly brackets. You can move them around, but each sentence can only use its own:

| Sentence | When it is said | Words it can use |
|---|---|---|
| `night`, `guest` | Inside the other sentences | Two wordings: one for 1, then one with `{n}` for more |
| `room` | Once for each free room | `{room}` `{total}` |
| `or` | Between two free rooms | None |
| `offer` | When rooms are free | `{check_in}` `{nights}` `{guests}` `{rooms}` |
| `sold_out` | When nothing is free on those dates | `{check_in}` `{nights}` `{guests}` `{next_date}` |
| `read_back` | Before the booking is made | `{name}` `{room}` `{check_in}` `{check_out}` `{nights}` `{guests}` `{total}` |
| `ask_again` | When the answer to the read-back isn't clear | None |
| `ask_change` | When the caller says no, or wants a change | None |
| `booked` | After the booking is made | `{number}` |

**Keep all seven words in `read_back`.** It is the caller's one chance to catch a mistake.

### Change the voice

Set `voice` in [hotel.json](hotel.json). The sample sentences are written for a woman's voice (`दोहराती हूँ`). If you pick a man's voice, change them to match (`दोहराता हूँ`), and change "speak as a woman" in `INSTRUCTIONS` in [hotel_agent.py](hotel_agent.py).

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The agent uses one voice for both languages, so listen to it in Hindi and in English.

### Add feelings with audio tags

Put a tag in angle brackets in `greeting` or in a `say` sentence, where the voice should change: `<slow> {name} जी के नाम से, ...`. The effect lasts until the next tag or the end of the sentence. The sample uses none.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Add your own test calls

**1. Write the call.** Copy [sample_caller.json](sample_caller.json), name the copy `my_calls.json`, and replace what's inside with your own:

```json
{
  "calls": [
    {
      "id": "late_checkin",
      "phone": "+91 00000 00003",
      "language": "en-IN",
      "voice": "Prakash",
      "turns": [
        "Hello, I need a room for two people from the twenty eighth of December, for two nights.",
        "The deluxe room, please. My name is Vikram Rao.",
        "Yes, please book it."
      ]
    }
  ]
}
```

| Field | What it means |
|---|---|
| `id` | A short name with no spaces. It becomes the folder and file name. |
| `phone` | Stands in for the caller's number. Use a made-up one. |
| `language` | `hi-IN` or `en-IN` |
| `voice` | The Timbre 3 voice that plays the caller |
| `turns` | What the caller says, one line per turn |

**2. Test it by text**, to see whether the conversation works:

**Windows:**

```powershell
python hotel_agent.py call --calls my_calls.json --text --out out/my_text
```

**Mac:**

```bash
python3 hotel_agent.py call --calls my_calls.json --text --out out/my_text
```

**3. Record the caller** with Timbre:

**Windows:**

```powershell
python hotel_agent.py make-sample --calls my_calls.json --out out/my_caller
```

**Mac:**

```bash
python3 hotel_agent.py make-sample --calls my_calls.json --out out/my_caller
```

**4. Answer the call:**

**Windows:**

```powershell
python hotel_agent.py call --calls my_calls.json --audio out/my_caller --out out/my_calls
```

**Mac:**

```bash
python3 hotel_agent.py call --calls my_calls.json --audio out/my_caller --out out/my_calls
```

**To use a person's recording instead of step 3,** ask for their permission first. Save each turn as `out/my_caller/late_checkin/turn_1.wav`, `turn_2.wav` and so on, as a **16-bit mono WAV at 16000 Hz**. The free tool [ffmpeg](https://ffmpeg.org/download.html) converts other formats (the same command on Windows and Mac):

```text
ffmpeg -i answer.m4a -ac 1 -ar 16000 -c:a pcm_s16le turn_1.wav
```

### Tips for a LiveKit Hindi voice agent

- **Let the tool speak, not the AI.** Here the tool says the finished sentence itself, so Evon is asked once per turn. Asking it again to word the answer would add a second wait and could change a price.
- **Let code hear the yes.** On earlier live test calls, Evon once told the caller "your booking is confirmed" when nothing had been booked, and once read the booking back in its own words, in English, to a Hindi caller. Python now does both of those steps, and checks Evon's own sentences before they are spoken.
- **Don't cut the pause too short.** The agent waits 0.6 seconds of silence before it answers. A shorter wait feels faster, but cuts in on callers who stop to think. This wait is part of every number on the `waited` line.
- **Keep the sentences short.** Gnani's LiveKit add-on sends the whole reply to Timbre in one request, so nothing is heard until the full text is ready.
- **Give Prisma your names.** Put the hotel and room names in `listen_for`, in both scripts.
- **Expect some English in Hindi text, and the other way round.** Prisma wrote "25 December" in the Hindi call and "प्लीज़" in the English one. Evon understood both.

## Put it on a phone line

> **Not tested.** This section comes from LiveKit's own guides, read on 22 Dec 2026. The agent has answered recorded calls through LiveKit's session code, but it has not been run in a real LiveKit room, on LiveKit Cloud or on a phone line. Do each stage in order, and make test calls before you give the number to a guest.

**Before you start:** set `today` to `""` in [hotel.json](hotel.json), so the agent uses the real date.

### 1. Talk to it on your own computer

You need a microphone and headphones, but no LiveKit account. Gnani still bills you as usual.

**Windows:**

```powershell
python hotel_agent.py console
```

**Mac:**

```bash
python3 hotel_agent.py console
```

Press **Ctrl + C** to stop. LiveKit now recommends its own command-line tool for this (`lk agent console`), and may remove this version later. Bookings from this and every later stage are saved in `out/bookings.sqlite`. To list them:

**Windows:**

```powershell
python hotel_agent.py bookings
```

**Mac:**

```bash
python3 hotel_agent.py bookings
```

### 2. Connect it to LiveKit

1. Create a project at [cloud.livekit.io](https://cloud.livekit.io), or run LiveKit's open-source server yourself.
2. Copy the project's URL, API key and API secret into the three `LIVEKIT_` lines in your `.env` file.
3. Start the agent and leave the window open:

**Windows:**

```powershell
python hotel_agent.py dev
```

**Mac:**

```bash
python3 hotel_agent.py dev
```

The agent registers with LiveKit under the name `hotel-agent` and waits for calls. It answers only while this window is open and your computer is on.

### 3. Give it a phone number

| Your number | What LiveKit's guides say to do |
|---|---|
| **An Indian number** | Rent it from a phone company that offers SIP (phone calls over the internet). LiveKit lists Exotel, Plivo and Vobiz among the [providers it has tested](https://docs.livekit.io/telephony/start/providers). Point the number at your LiveKit project, then create an [inbound trunk](https://docs.livekit.io/telephony/accepting-calls/inbound-trunk), which tells LiveKit which number to expect. |
| **A US number**, for a quick trial | Rent one inside LiveKit under **Telephony > Phone Numbers**. [LiveKit Phone Numbers](https://docs.livekit.io/telephony/start/phone-numbers) are US only and take incoming calls only. They need no trunk. |

Then add a [dispatch rule](https://docs.livekit.io/telephony/accepting-calls/dispatch-rule), which sends each call to this agent. Save this as `dispatch-rule.json`:

```json
{
  "dispatch_rule": {
    "name": "Hotel bookings",
    "rule": {"dispatch_rule_individual": {"room_prefix": "call-"}},
    "room_config": {"agents": [{"agent_name": "hotel-agent"}]}
  }
}
```

Create the rule with LiveKit's command-line tool, [`lk`](https://docs.livekit.io/intro/basics/cli) (the same command on Windows and Mac):

```text
lk sip dispatch create dispatch-rule.json
```

`agent_name` must be exactly `hotel-agent`, or the phone rings and nobody answers.

### 4. Keep it running

On a server you control, run `hotel_agent.py start` in place of `dev`. To host it on LiveKit Cloud, follow their [deployment guide](https://docs.livekit.io/deploy/agents/quickstart). Two things to change for this cookbook:

- **The start command.** LiveKit's ready-made Dockerfile starts a file called `agent.py`. Change that line to `CMD ["python", "hotel_agent.py", "start"]`.
- **The bookings file.** Files saved inside a hosted container can disappear when it restarts. Before you take real bookings, replace the `Bookings` class with calls to your hotel's own booking system.

### Before real guests call

- Ask a Hindi speaker to call it, with background noise, a bad line and changes of mind. The sample callers are clear studio voices.
- Give callers a way to reach a person. This agent can't transfer a call.
- The agent can't change or cancel a saved booking, or take a payment.
- Try changing your mind. If a caller says "yes", stops for more than about a second, and then says "but change the date", the booking is already saved.
- Read [Privacy](#privacy).

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'livekit'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| A version conflict about `websockets` while installing | You are installing into a Python space shared with other cookbooks. The Gnani add-on needs an older `websockets`. | Make a separate space in this folder ([Step 1](#step-1-make-a-private-python-space)) and install there. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Error: Timbre returned 401. Check GNANI_API_KEY.` (also `Prisma`, `403`, or `Timbre API returned 401`) | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Evon returned 403. Check GNANI_API_KEY, and that it has LLM access.` (also `401`) | Your key is wrong, or can't use Evon yet. | Check the key, or ask Gnani to turn on LLM access for it at [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file. ...` | The Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example). |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error: Evon is busy (429) on every try. ...` | Too many requests at once. Prisma and Timbre can say this too. | Wait a minute and run it again. |
| `Error: Could not reach Prisma. ...` (also `Evon`, `Timbre`, or `Could not reach the Timbre API`) | No internet, or a firewall blocks the connection. | Check your connection, then run it again. |
| `Error: Evon failed: ...` (also `Prisma`, `Timbre`) | The service refused the request. The rest of the line says why. | Check the settings in `.env`, then run it again. |
| `Error: No answer to turn 1 within 30 seconds. ...` | The agent heard no speech, or a service was very slow. | Listen to that turn's recording. If it has speech in it, run it again. |
| `Error: Set LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET in your .env file. ...` | You ran `dev` or `start` without a LiveKit project. | Fill them in ([how](#2-connect-it-to-livekit)), or use `call`, which doesn't need them. |
| `failed to connect to LiveKit; retrying` | `LIVEKIT_URL` is wrong, or LiveKit can't be reached. | Press **Ctrl + C**, check the three `LIVEKIT_` lines in `.env`, then start it again. |
| `Error: hotel.json is not valid JSON: Expecting ',' delimiter: line 12 column 5 ...` | A comma, quote or bracket is missing or extra near that line. | Compare it with the [blank room](#a-blank-room-to-start-from). |
| `'utf-8' codec can't decode byte` | A file was saved in another format. | Save it again as plain text, UTF-8. |
| `Error: Missing field 'X' in an input file. ...` | A field is missing or misspelled in `hotel.json` or your calls file. | Compare it with [Describe your hotel](#describe-your-hotel). |
| `Error: 'Shivni' (hotel.json) is not a voice this cookbook uses. ...` | The voice name is misspelled. | Copy it from [the 13 voices](#the-13-voices). |
| `Error: Unknown audio tag(s) ['wisper'] in ...` | A tag is misspelled. | Use one of [the 13 tags](#add-feelings-with-audio-tags). |
| `Error: The 'offer' sentence in hi-IN has a {word} it can't use. ...` | A word in curly brackets is misspelled or belongs to another sentence. | Use the words the message lists ([table](#change-what-the-agent-says)). |
| `Error: 'night' in hi-IN needs two wordings: ...` | `night` or `guest` has only one wording. | Write two, like the sample: `["1 night", "{n} nights"]`. |
| `Error: today in hotel.json is '22-12-2026'. Write dates as YYYY-MM-DD, ...` | A date is in the wrong order. | Write the year first: `2026-12-22`. |
| `Error: Room 'standard': price must be a whole number above 0, with no quotes.` (also `sleeps`, `count`, `max_nights`, `book_ahead_days`, `add_percent`, `nights`, `rooms`) | A number has quotes, a comma or a decimal point. | Write it as `2800`, not `"2,800"`. |
| `Error: Two rooms in hotel.json have the same id. ...` | You copied a room and kept its `id`. | Give each room its own `id`. |
| `Error: Room 'deluxe' has no name in hi-IN.` | The room's name is missing in one language. | Add it under `name`. |
| `Error: already_booked has a room 'std' that is not in rooms.` | The room `id` doesn't match. | Use an `id` from your `rooms` list. |
| `No room is free on any date in hotel.json. ...` | `already_booked` fills every room for all the days you take bookings. | Check `already_booked` and each room's `count`. |
| `Error: ...turn_1.wav is missing. Run make-sample first, or pass --text.` | A test call has no recording. | Run `make-sample` for it ([how](#add-your-own-test-calls)), or add `--text`. |
| `Error: turn_1.wav must be a 16-bit mono WAV at 16000 Hz.` | The recording is in another format. | Convert it with ffmpeg ([how](#add-your-own-test-calls)). |
| `Error: No call 'tamil' in sample_caller.json. ...` | `--only` has a name that isn't in the file. | Use one of the names the message lists. |
| `Error: sample_caller is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was sent or charged. | Add `--out out/sample_caller` ([Step 8](#step-8-optional-make-the-sample-callers-again)). |
| `Error: No bookings yet: ...` | You ran `bookings` before any `console`, `dev` or `start` call. | The sample calls keep theirs in `out/sample_bookings.sqlite`. Add `--db out/sample_bookings.sqlite` to list those. |
| The agent keeps asking "Please say yes or no" | It heard a yes with other words it doesn't know, such as a date or a name. | Say just "yes" or "जी हाँ". To accept more words, add them to `YES`, `RIGHT` or `FILLER` in [hotel_agent.py](hotel_agent.py). |
| The caller spoke during the greeting and got no answer | The greeting can't be talked over, so LiveKit ignores what is said during it. | Say it again after the greeting. A shorter `greeting` helps. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The Hindi sounds like English, or a word is wrong | The text is in English letters. | Write it in Hindi script ([why](#which-languages-does-this-work-with)). |

## How it works, in one picture

```mermaid
flowchart LR
  A[Caller<br/>recording or phone] --> B[LiveKit Agents<br/>carries the sound,<br/>spots the end of a turn]
  B --> C[Prisma<br/>speech to text]
  C --> D[Evon<br/>picks the next step]
  D --> E[Python<br/>rooms, prices,<br/>dates, bookings]
  F[hotel.json] --> E
  E --> G[Timbre 3<br/>says the answer]
  G --> A
```

Reading it left to right:

1. **Caller** speaks, on a recording or a phone line.
2. **LiveKit Agents** carries the sound and notices when the caller has stopped talking.
3. **Prisma** turns the words into text and says which language they are in.
4. **Evon** reads the conversation and picks one step: check rooms or read back. If a detail is missing, it asks for it. It is not asked when the caller simply says yes.
5. **Python** checks that step against **hotel.json** and the bookings so far, and fills in the sentence. It also listens for the yes and saves the booking.
6. **Timbre 3** says the sentence, and the next turn begins.

## For developers: how the code works

Everything is in one file, [hotel_agent.py](hotel_agent.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. Here only `make-sample` uses it. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Starts a local server that speaks the Prisma, Timbre and Evon protocols, and points the program at it. The real LiveKit and Gnani plugin code runs. Logs every request to `out/dry_run_requests.json`. |
| `load_hotel()`, `check_tags()`, `check_voice()` | Check everything a caller could hear, before any paid request. |
| `Bookings` | Availability, prices, limits and the SQLite table. |
| `say_offer()`, `say_read_back()`, `say_date()` | Build every sentence that has a fact in it. |
| `HotelAgent` | The LiveKit `Agent`: greeting, language switch, two tools, and `llm_node()`, which handles the yes. |
| `yes_or_no()`, `says_it_is_right()` | Sort an answer into yes, no or unclear, from word lists and, for "correct" and "ठीक", the words around them. |
| `build_session()` | The `AgentSession` with Gnani's plugin for speech and Evon as the LLM. |
| `answer_phone()` | The LiveKit entry point for real calls. |
| `CallerLine`, `AgentLine`, `answer_call()` | Stand in for the phone line, so `call` runs the same agent on recordings. |

### Plug Gnani into LiveKit Agents

Gnani's official plugin, `livekit-plugins-gnani`, covers Prisma and Timbre. Evon has an OpenAI-compatible API, so it goes through LiveKit's OpenAI plugin (from `build_session()`, shortened):

```python
AgentSession(
    stt=gnani.STT(model="prisma-v3.0", language=["hi-IN", "en-IN"], format="transcribe", keyterms=hotel["listen_for"]),
    llm=openai.LLM(model="evon-v3.5", base_url="https://api.vachana.ai/v1", api_key=key,
                   max_completion_tokens=200, parallel_tool_calls=False, reasoning_effort="none"),
    tts=gnani.TTS(model="timbre-v3.0", voice="Shivani", language="hi-IN", synthesize_method="websocket"),
    vad=inference.VAD(model="silero"),
)
```

- **Language detection.** With a list of languages, the plugin uses Prisma's automatic detection and treats the list as the candidates. Each final transcript carries its language.
- **Final transcripts only.** Prisma sends no partial text through this plugin, so turn-taking relies on voice activity detection (VAD).
- **`websockets<16`.** The plugin needs it, which clashes with cookbooks that pin version 17. Keep a separate `.venv` for this folder.

### Keep turn-taking on your own machine

LiveKit's defaults can use models hosted on LiveKit Cloud. These settings run locally and need no account:

```python
turn_handling={
    "turn_detection": "vad",
    "interruption": {"mode": "vad"},
    "endpointing": {"min_delay": 0.6, "max_delay": 3.0},
    "preemptive_generation": {"enabled": False},
}
```

Preemptive generation asks the LLM before the turn has ended. It is off because each early guess costs tokens and counts towards Evon's limit of about one request a second. LiveKit's own turn detector supports Hindi and English and is worth trying on LiveKit Cloud. It is not tested here.

### Let tools speak, and skip the second LLM call

Normally a tool returns data and the LLM words the reply. Here each tool says its own sentence and raises `StopResponse` (from `check_rooms()`):

```python
self.session.say(say_offer(self.books, self.language, day, nights, guests))
raise StopResponse()  # the sentence above is the reply, so Evon isn't asked for another one
```

When the details are wrong (a past date, too many guests), the tool returns a short reason instead, and Evon asks the caller again. A caller who pauses after "नमस्ते" or "Hello" can cost one extra request: Prisma ends the turn early, LiveKit asks Evon, then drops that reply when the caller goes on.

### Keep the model out of the yes

Evon has no tool that books. `llm_node()` is the LiveKit step that normally calls the LLM. Here it looks at the caller's answer first:

```python
if answer == "yes" and draft["heard_in_full"] and not draft["refused"]:
    await asyncio.sleep(YES_GRACE)  # if the caller goes on talking, LiveKit cancels this reply here
    yield self._book(draft)
    return
```

`yes_or_no()` is strict on purpose:

| The caller says | Result | What happens |
|---|---|---|
| "जी हाँ, पक्का कर दीजिए", "Yes, please confirm it", "that's correct", "ठीक है" | yes | Booked |
| "नहीं", "Yes, but change the date", "हाँ, लेकिन तारीख बदल दीजिए" | no | Nothing is booked. The agent asks what to change, then reads the whole booking back again. |
| "हम्म", "yes, three nights", "yes?", "हाँ, 26 दिसंबर", "please correct it", "ठीक कर दीजिए" | unclear | Nothing is booked. The agent asks for a yes or no. |
| Nothing | | Nothing is booked. The agent waits. |

- **Any word that isn't on a list makes a yes unclear.** A date, number or name after "yes" could be a change, so the agent asks again.
- **"Correct", "ठीक" and "सही" can mean yes or "fix it".** `says_it_is_right()` looks at the words around them. If it isn't clearly a yes, the agent asks again, so "ठीक, कर दीजिए" (heard without its comma) costs one more question.
- **A cut-short read-back is read again,** even if the caller said yes over it.
- **`NOT_FOR_EVON` blocks Evon's own sentences** about prices or confirmed bookings, until Python has made one.
- **After a "no", the next request names the tool** with `tool_choice`, because Evon can talk about a change without passing it on. On a live test it then passed on a new date and kept the other details. Text that comes with a tool call is dropped, because Evon can add a stray `tool_call` marker to it.
- **`YES_GRACE` adds 0.8 seconds to a yes.** In a test with recorded audio, "yes", a 0.8-second pause and "but change the date" booked nothing. With a pause of 1.2 seconds or more, it booked. Raise the number to be safer, at the cost of a longer wait.

### Sell the last room once

LiveKit answers calls side by side, so two callers can want the last room at the same moment. `Bookings.book()` opens a `BEGIN IMMEDIATE` transaction, counts the free rooms again, and only then inserts. If the room has gone, the agent says which rooms are still free.

### Test an AgentSession without a room

`AgentSession` takes any audio input and output, so `call` swaps the phone line for two small classes:

```python
session.input.audio, session.output.audio = caller, line
await session.start(agent=agent)
```

`CallerLine` sends 20 ms frames at real-time speed, then silence, as a phone line would. `AgentLine` keeps the audio and reports it as played at once, so a test doesn't wait for the agent to finish talking. This means `call` doesn't test a caller who interrupts.

### What happens when a caller interrupts

This was tested apart from `call`, with the same session and agent, the recorded Hindi caller, and an `AudioOutput` that plays at real speed:

| Test | Result |
|---|---|
| The caller says yes 4 seconds into a 14-second read-back | The agent stopped within about a second, booked nothing and read the booking back again. The next yes booked it. |
| 15 seconds of silence after the read-back | Nothing was booked, and Evon wasn't asked. |
| The caller talks over the greeting | The greeting plays to the end. What the caller said is lost, and the call goes on when they repeat it. |

The first test ran with live Prisma, Evon and Timbre up to the second read-back, on an earlier version of the yes check. The current version passed all three against the pretend service. **This shows** that LiveKit's session stops the voice and that the booking rules hold. **It doesn't show** how it behaves with echo, background noise, a phone line's delay or a real person.

### Commands and options

**`call`** answers the sample calls, without a LiveKit account.

| Option | Default | Meaning |
|---|---|---|
| `--calls` | `sample_caller.json` | Who calls, and what they say |
| `--audio` | `sample_caller` | Folder with `CALL_ID/turn_N.wav` |
| `--hotel` | `hotel.json` | The hotel file |
| `--only` | all calls | Answer just this call `id` |
| `--text` | off | Send the words as text: no Prisma, no Timbre |
| `--out` | `out` | Where to save the results |

**`make-sample`** voices the callers with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--calls` | `sample_caller.json` | The callers and their lines |
| `--out` | `sample_caller` | Where to save the recordings |
| `--force` | off | Replace the sample that comes with this cookbook |

**`bookings`** lists the bookings from real calls.

| Option | Default | Meaning |
|---|---|---|
| `--db` | `out/bookings.sqlite` | The bookings file to read |

**`console`**, **`dev`** and **`start`** run the LiveKit worker. LiveKit reads their options itself; add `--help` to see them. They always use `hotel.json`.

Defaults are found next to the script, so it runs from any folder.

## Privacy

Booking calls carry names, phone numbers and travel dates.

- **Say it's an AI.** The greeting does this in both languages, and callers can't talk over it. Keep that line.
- **Ask before you record.** `call` saves recordings, but only of the sample callers. The program itself does not record real calls. LiveKit Cloud can: if **Agent observability** is on in your project, it keeps audio, transcripts and logs for 30 days by default. Turn it off, or tell callers.
- **Phone numbers show up in LiveKit.** With the dispatch rule above, each call's room name contains the caller's number.
- **Look after `out/`.** `bookings.sqlite` holds names and phone numbers. Keep it on the hotel's own systems.

### Indian rules to check

These points are from the official texts linked in each row, as of 22 Dec 2026. This is general information, not legal advice. Rules change, so check the latest version, and which rules apply to your hotel, before you take real calls.

| Rule | What it says | What it means for this agent |
|---|---|---|
| **Data protection: when it starts.** [DPDP Act, 2023](https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf) and its [start dates](https://www.meity.gov.in/static/uploads/2025/11/c56ceae6c383460ca69577428d36828b.pdf) | The main duties start 18 months after 13 Nov 2025, so in May 2027. | They are not in force yet. Plan for them now. |
| **Data protection: why you may use the data.** Sections 5 to 7 | You need consent, with a notice, or one of the listed uses. One of those is data a person gives you voluntarily for a stated purpose. | A caller who gives a name to book a room may fall under that use. Marketing to them later would not. Ask which one applies to you. |
| **Data protection: security and leaks.** Section 8 and [Rules 6 and 7](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf) | Protect the data, and tell the Data Protection Board and the people affected about a leak. | This covers names, phone numbers, recordings and transcripts, including those held for you by Gnani, LiveKit and your phone company. |
| **Data protection: how long to keep it.** Section 8(7) and Rule 8 | Erase data you no longer need, but keep the data and its logs for at least one year first. | **Don't delete booking records early** without checking this rule. |
| **Unwanted calls.** TRAI's [commercial communications rules](https://www.trai.gov.in/sites/default/files/2026-11/CR_10112026.pdf) (TCCCPR 2018, as amended) | They cover calls made to people to advertise or offer goods and services. An "application-to-person call" is one **started** by software and delivered to a subscriber. | This agent only answers calls, and the caller starts them, so these rules don't appear to be aimed at it. |
| **Calling back.** The same rules, as [amended in September 2026](https://www.trai.gov.in/sites/default/files/2026-09/Regulation_18092026.pdf) | A business must declare software-started calls to its phone company first. Undeclared ones count as unwanted calls. | **If you make the agent call people, even to confirm a booking, these rules can apply.** This cookbook doesn't do that. |
| **Call centres.** DoT's [Other Service Provider guidelines](https://pib.gov.in/PressReleasePage.aspx?PRID=1729725) (2021) | They are for outsourcing companies that give voice services to others. | A hotel answering its own calls is probably outside them. A company running this agent for many hotels should ask. Check DoT's site for newer rules. |

Ask your phone company too: whether its number may be connected to LiveKit's servers, and where the call is carried.

The sample hotel, callers and phone numbers are made up. The callers are Timbre 3 voices, not real people.

## Cost

You pay Gnani for three things on every call:

- **Prisma: the caller's side of the line, silence included.** The two sample calls sent 40.8 seconds. On a real call the line stays open while the agent talks, so expect to pay for the whole length of the call.
- **Evon: about one request per turn,** except a plain yes, which needs none. The two calls used 4 requests and 4,890 tokens (tokens are the small pieces of text an AI model is billed by). Most of that is the instructions, sent again each time. A reply that was dropped halfway may not be counted here.
- **Timbre 3: everything the agent says.** The two calls came to 1,406 characters, about 700 per call. The greeting is 446 of them.

The rates:

| Service | What it does here | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Speaks the agent's lines | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| **Prisma** (`prisma-v3.0`, realtime) | Hears the caller | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Evon** (`evon-v3.5`) | Picks the next step | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

At these rates, the two sample calls are about ₹3: ₹2.53 Timbre, ₹0.23 Prisma and under ₹0.27 Evon. That is about ₹1.50 a call. `make-sample` used 290 characters (₹0.52), once, and you don't need it to run the included samples.

[Step 4](#step-4-test-it-for-free) tells you the characters before you spend anything.

**LiveKit and the phone number are extra.** LiveKit Agents is free, open-source software. LiveKit Cloud and your phone company charge for their parts, so check [LiveKit's pricing](https://livekit.com/pricing) and your provider's.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 22 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, `livekit-agents` 1.9.6, `livekit-plugins-gnani` 1.9.6, Python 3.14 on Windows. Tested on recorded calls through LiveKit's `AgentSession`. Changing the date after the read-back was tested live by text. **Not tested:** a microphone, a LiveKit room, LiveKit Cloud or a phone line.

## Next steps

Other Gnani cookbooks that build on this one:

- **Realtime voice agent with interruption handling**, the same three services over plain WebSockets, to see what LiveKit does for you
- **Clinic appointment booking by phone**, for moving and cancelling bookings as well as making them
- **Brand pronunciation management**, for hotel and place names the voice gets wrong

<details>
<summary><strong>Full script</strong> (the whole of hotel_agent.py, for reading on the web)</summary>

```python hotel_agent.py
"""Answer hotel booking calls in Hindi or English with LiveKit Agents: Prisma hears, Evon decides, Timbre speaks.

Make the sample callers (Timbre 3 voices two made-up guests):
    python3 hotel_agent.py make-sample
Answer the sample calls from the recordings, with no LiveKit account:
    python3 hotel_agent.py call --out out
List the bookings made so far:
    python3 hotel_agent.py bookings
Run it as a LiveKit worker (the commands come from LiveKit Agents):
    python3 hotel_agent.py console | dev | start
"""

from __future__ import annotations

import argparse
import array
import asyncio
import dataclasses
import datetime as dt
import json
import logging
import os
import re
import sqlite3
import sys
import time
import unicodedata
import wave
from pathlib import Path

from livekit import rtc
from livekit.agents import (APIError, Agent, AgentServer, AgentSession, JobContext, StopResponse, cli, function_tool,
                            inference, io)
from livekit.agents.llm import LLMError
from livekit.plugins import gnani, openai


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

RATE = 16000  # phone audio needs no more, and Prisma and Timbre can share it
STT_MODEL = "prisma-v3.0"
LANGUAGES = ("hi-IN", "en-IN")
AGENT_NAME = "hotel-agent"  # the name a LiveKit dispatch rule uses to send calls here
SAYINGS = {  # the sentences in hotel.json, and the {words} Python can fill in for each
    "room": ("room", "total"),
    "or": (),
    "offer": ("check_in", "nights", "guests", "rooms"),
    "sold_out": ("check_in", "nights", "guests", "next_date"),
    "read_back": ("name", "room", "check_in", "check_out", "nights", "guests", "total"),
    "ask_again": (),
    "ask_change": (),
    "booked": ("number",),
}
REPLY_TIMEOUT = 30  # seconds to wait for the agent before giving up on a sample call


def gnani_url() -> str:
    """Gnani's address. dry_run.py points this at the pretend service on this computer."""
    return os.getenv("GNANI_BASE_URL", "").strip() or "https://api.vachana.ai"


# ---------------------------------------------------------------------------
# The hotel: rooms, prices, dates and bookings live here, in plain Python, not in the model
# ---------------------------------------------------------------------------

def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
                         "The API strips unknown tags without an error, so fix them first.")


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} is not valid JSON: {err}. Look for a missing comma or quote near there.") from None


def day_of(value: str, where: str) -> dt.date:
    try:
        return dt.date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"{where} is {value!r}. Write dates as YYYY-MM-DD, for example 2026-12-25.") from None


def load_hotel(path: Path) -> dict:
    """Read hotel.json and check everything a caller could hear, before any call is answered."""
    hotel = read_json(path)
    check_voice(hotel["voice"], path.name)
    if hotel["today"]:
        day_of(hotel["today"], f"today in {path.name}")
    for field in ("max_nights", "book_ahead_days"):
        if not isinstance(hotel[field], int) or hotel[field] < 1:
            raise ValueError(f"{field} in {path.name} must be a whole number above 0, with no quotes.")
    ids = [room["id"] for room in hotel["rooms"]]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Two rooms in {path.name} have the same id. Give each room its own.")
    for room in hotel["rooms"]:
        for field in ("sleeps", "count", "price"):
            if not isinstance(room[field], int) or room[field] < 1:
                raise ValueError(f"Room '{room['id']}': {field} must be a whole number above 0, with no quotes.")
        for code in LANGUAGES:
            if not room["name"].get(code):
                raise ValueError(f"Room '{room['id']}' has no name in {code}.")
    for season in hotel["busy_season"]:
        day_of(season["from"], "busy_season from")
        day_of(season["to"], "busy_season to")
        if not isinstance(season["add_percent"], int):
            raise ValueError("busy_season add_percent must be a whole number, with no quotes.")
    for entry in hotel["already_booked"]:
        if entry["room"] not in ids:
            raise ValueError(f"already_booked has a room '{entry['room']}' that is not in rooms.")
        day_of(entry["check_in"], "already_booked check_in")
        if not isinstance(entry["nights"], int) or not isinstance(entry["rooms"], int):
            raise ValueError("already_booked nights and rooms must be whole numbers, with no quotes.")
    check_tags(hotel["greeting"])
    for code in LANGUAGES:
        for key in ("night", "guest"):
            if not isinstance(hotel["say"][code][key], list) or len(hotel["say"][code][key]) != 2:
                raise ValueError(f"'{key}' in {code} needs two wordings: one for 1, and one with {{n}} for more.")
        for key, words in SAYINGS.items():
            text = hotel["say"][code][key]
            check_tags(text)
            try:
                text.format(**dict.fromkeys(words, "x"))
            except (KeyError, IndexError, ValueError):
                allowed = ", ".join(f"{{{w}}}" for w in words) or "none"
                raise ValueError(f"The '{key}' sentence in {code} has a {{word}} it can't use. "
                                 f"Allowed there: {allowed}.") from None
    return hotel


def today(hotel: dict) -> dt.date:
    """The sample pins a date so it always works. Set "today" to "" in hotel.json for real calls."""
    return dt.date.fromisoformat(hotel["today"]) if hotel["today"] else dt.date.today()


class Bookings:
    """Rooms, prices and bookings. SQLite, because LiveKit answers calls side by side:
    two calls that want the last room at the same moment must not both get it."""

    def __init__(self, hotel: dict, path: Path):
        self.hotel = hotel
        self.rooms = {room["id"]: room for room in hotel["rooms"]}
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        self.db.execute("CREATE TABLE IF NOT EXISTS bookings (id INTEGER PRIMARY KEY, room TEXT, check_in TEXT, "
                        "nights INTEGER, guests INTEGER, name TEXT, phone TEXT, total INTEGER, made_at TEXT)")

    def rooms_left(self, room_id: str, check_in: dt.date, nights: int) -> int:
        """Rooms of this kind free on every night of the stay."""
        taken = [(dt.date.fromisoformat(b["check_in"]), b["nights"], b["rooms"])
                 for b in self.hotel["already_booked"] if b["room"] == room_id]
        taken += [(dt.date.fromisoformat(day), n, 1) for day, n in
                  self.db.execute("SELECT check_in, nights FROM bookings WHERE room = ?", (room_id,))]
        left = []
        for i in range(nights):
            night = check_in + dt.timedelta(days=i)
            used = sum(rooms for start, n, rooms in taken if start <= night < start + dt.timedelta(days=n))
            left.append(self.rooms[room_id]["count"] - used)
        return max(0, min(left))

    def total(self, room_id: str, check_in: dt.date, nights: int) -> int:
        """The price of the whole stay, night by night, because a stay can cross into the busy season."""
        total = 0
        for i in range(nights):
            night, price = check_in + dt.timedelta(days=i), self.rooms[room_id]["price"]
            for season in self.hotel["busy_season"]:
                if dt.date.fromisoformat(season["from"]) <= night <= dt.date.fromisoformat(season["to"]):
                    price = price * (100 + season["add_percent"]) // 100
            total += price
        return total

    def options(self, check_in: dt.date, nights: int, guests: int) -> list[str]:
        return [r["id"] for r in self.hotel["rooms"]
                if r["sleeps"] >= guests and self.rooms_left(r["id"], check_in, nights)]

    def problem(self, check_in: str, nights: int, guests: int) -> str:
        """Why these details can't be used, in words Evon can act on. Empty if they are fine."""
        try:
            day = dt.date.fromisoformat(check_in)
        except ValueError:
            return "check_in must be a date like 2026-12-25. Ask the caller for the date."
        if day < today(self.hotel):
            return "That date is in the past. Ask the caller for the date again."
        if day > today(self.hotel) + dt.timedelta(days=self.hotel["book_ahead_days"]):
            return f"Bookings open only {self.hotel['book_ahead_days']} days ahead. Tell the caller."
        if not 1 <= nights <= self.hotel["max_nights"]:
            return f"A stay is 1 to {self.hotel['max_nights']} nights. Ask the caller how many nights."
        most = max(r["sleeps"] for r in self.hotel["rooms"])
        if not 1 <= guests <= most:
            return f"One booking is for 1 to {most} guests. Tell the caller, and ask how many guests."
        return ""

    def book(self, draft: dict, phone: str) -> int | None:
        """Save the booking if the room is still free. Returns its number, or None if someone else took it."""
        day = dt.date.fromisoformat(draft["check_in"])
        self.db.execute("BEGIN IMMEDIATE")  # one writer at a time, so the check and the insert belong together
        try:
            number = None
            if self.rooms_left(draft["room_id"], day, draft["nights"]):
                row = self.db.execute(
                    "INSERT INTO bookings (room, check_in, nights, guests, name, phone, total, made_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (draft["room_id"], draft["check_in"], draft["nights"], draft["guests"], draft["name"], phone,
                     draft["total"], dt.datetime.now().isoformat(timespec="seconds")))
                number = 1000 + row.lastrowid
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
        self.db.execute("COMMIT")
        return number

    def all(self) -> list[tuple]:
        return self.db.execute("SELECT id + 1000, room, check_in, nights, guests, name, phone, total "
                               "FROM bookings ORDER BY id").fetchall()


# ---------------------------------------------------------------------------
# Every sentence with a price, date or booking number: fixed wording, filled in by Python
# ---------------------------------------------------------------------------

DAYS = {"hi-IN": ("सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"),
        "en-IN": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")}
MONTHS = {"hi-IN": ("जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"),
          "en-IN": ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                    "November", "December")}


def say_date(day: dt.date, code: str) -> str:
    return f"{DAYS[code][day.weekday()]}, {day.day} {MONTHS[code][day.month - 1]}"


def say_count(words: list[str], n: int) -> str:
    return words[0] if n == 1 else words[1].format(n=n)


def say_offer(books: Bookings, code: str, check_in: dt.date, nights: int, guests: int) -> str:
    words, options = books.hotel["say"][code], books.options(check_in, nights, guests)
    facts = {"check_in": say_date(check_in, code), "nights": say_count(words["night"], nights),
             "guests": say_count(words["guest"], guests)}
    if options:
        rooms = words["or"].join(
            words["room"].format(room=books.rooms[r]["name"][code], total=f"{books.total(r, check_in, nights):,}")
            for r in options)
        return words["offer"].format(rooms=rooms, **facts)
    for i in range(1, books.hotel["book_ahead_days"]):
        later = check_in + dt.timedelta(days=i)
        if books.options(later, nights, guests):
            return words["sold_out"].format(next_date=say_date(later, code), **facts)
    raise ValueError("No room is free on any date in hotel.json. Check already_booked and count.")


def say_read_back(books: Bookings, code: str, draft: dict) -> str:
    words, check_in = books.hotel["say"][code], dt.date.fromisoformat(draft["check_in"])
    return words["read_back"].format(
        name=draft["name"], room=books.rooms[draft["room_id"]]["name"][code], total=f"{draft['total']:,}",
        check_in=say_date(check_in, code), check_out=say_date(check_in + dt.timedelta(days=draft["nights"]), code),
        nights=say_count(words["night"], draft["nights"]), guests=say_count(words["guest"], draft["guests"]))


# ---------------------------------------------------------------------------
# Was that a yes? Python decides, from these word lists. Evon has no way to make a booking
# ---------------------------------------------------------------------------

# The spelling is simplified first (see plain_words): हाँ, हां and हॉं all become हा.
YES = set("yes yeah yep yup sure ok okay confirm confirmed haan han ji book "
          "हाँ हां जी यस ओके बिल्कुल बिलकुल पक्का पक्की कन्फर्म कंफर्म बुक".split())
# "That's correct" and "ठीक है" are a yes. "Please correct it" and "ठीक कर दीजिए" ask for a change. See says_it_is_right.
RIGHT = set("correct theek thik sahi ठीक सही करेक्ट".split())
NO = set("no nope not don't dont do'nt never wait stop but change changed instead actually cancel wrong different "
         "another other later maybe think hold nahi nahin mat ruko "
         "नहीं नही मत नो रुको रुकिए रुकिये ठहरिए लेकिन मगर पर परंतु किंतु बदल बदलो बदलना बदलिए बदलकर चेंज कैंसल कैंसिल रद्द "
         "गलत दूसरा दूसरी दूसरे अलग बजाय जगह बाद शायद सोच सोचकर सोचना".split())
# Words that change nothing. A word on none of these lists (a date, a number, a room) means: ask again.
FILLER = set("please thank thanks you it's its it that that's is the this my booking room go ahead and do i would like to "
             "want for me all right fine good great perfect absolutely definitely of course hello sir madam ma'am um uh oh "
             "kar dijiye do hai "
             "कर दो दें दे दीजिए दीजिये करिए करिये कीजिए कीजिये करो करें है हैं हो सब यह ये इसे इसको मेरी मेरा बुकिंग कमरा रूम प्लीज़ प्लीज कृपया "
             "धन्यवाद शुक्रिया थैंक यू थैंक्यू मैडम सर तो बहुत अच्छा एकदम रहेगा".split())


def plain_words(text: str) -> list[str]:
    """Words without punctuation, with the spellings of Hindi nasal sounds and dots made the same."""
    text = re.sub(r"[\u0901\u0902\u093C\u200c\u200d]", "", unicodedata.normalize("NFD", text.lower().replace("’", "'")))
    return re.findall(r"[a-z']+|[\u0903-\u0963]+|[0-9\u0966-\u096F]+", text.replace("ॉ", "ा"))


def simplified(words: set[str]) -> set[str]:
    return {part for word in words for part in plain_words(word)}


YES, RIGHT, NO, FILLER = simplified(YES), simplified(RIGHT), simplified(NO), simplified(FILLER)
IS_RIGHT = simplified({"है", "हैं", "रहेगा", "hai"})  # ठीक है, सही रहेगा
BEFORE_RIGHT = simplified(set("is that's it's all absolutely perfect यह ये सब बुकिंग एकदम तो".split()))  # that's correct, सब ठीक
AFTER_RIGHT = simplified(set("thank thanks sir madam ma'am धन्यवाद शुक्रिया थैंक थैंक्यू सर मैडम".split()))


def says_it_is_right(words: list[str], i: int) -> bool:
    """Is words[i] ("correct", "ठीक") a yes, as in "that's correct"? Not in "please correct it" or "ठीक कर दीजिए"."""
    before, after = words[i - 1] if i else "", words[i + 1:]
    if after and after[0] in IS_RIGHT:
        return True
    if before and before not in YES | RIGHT | BEFORE_RIGHT | IS_RIGHT:
        return False  # please correct, to correct, इसे ठीक
    if not after or after[0] in YES | RIGHT | AFTER_RIGHT:
        return True
    return after[0] in ("please", "go") and any(w in YES or w == "ahead" for w in after)  # correct, please book it


def yes_or_no(text: str) -> str:
    """"yes" only for a plain yes. "no" if any word refuses or changes something. Everything else is "unclear"."""
    words = plain_words(text)
    if any(w in NO for w in words):
        return "no"
    if "?" in text or words[:1] == ["is"] or words[:2] in (["do", "you"], ["do", "i"], ["would", "you"]):
        return "unclear"  # a question, even when the question mark is lost
    if not all(w in YES or w in RIGHT or w in FILLER for w in words):
        return "unclear"
    if not all(says_it_is_right(words, i) for i, w in enumerate(words) if w in RIGHT):
        return "unclear"  # "please correct it": ask again
    return "yes" if any(w in YES or w in RIGHT for w in words) else "unclear"


# ---------------------------------------------------------------------------
# The LiveKit agent: Evon talks and picks a tool, the tool does the work and speaks the result
# ---------------------------------------------------------------------------

INSTRUCTIONS = (
    "You are the phone booking assistant of {name}. You are an AI and speak as a woman. "
    "Today is {today}. Next days: {days}.\nRooms: {rooms}.\n"
    "Your tools speak to the caller themselves. Never say a price, a total, a free room or a booking number yourself.\n"
    "1. Once you know the check-in date, nights and guests, call check_rooms. If one is missing, ask only for that.\n"
    "2. Once the caller has picked a room and given a name, call read_back_booking.\n"
    "3. If the caller changes anything after that, call read_back_booking again with every detail. "
    "You can't confirm bookings, so never say that one is confirmed.\n"
    "For anything else, say you can only book rooms and the hotel's front desk can help. "
    "Reply in the caller's language, Hindi in Devanagari or English, in one short sentence without lists."
)


def instructions(hotel: dict) -> str:
    day = today(hotel)
    days = ", ".join(f"{d:%a} {d}" for d in (day + dt.timedelta(days=i) for i in range(1, 8)))
    rooms = ", ".join(f"{r['id']} (sleeps {r['sleeps']})" for r in hotel["rooms"])
    return INSTRUCTIONS.format(name=hotel["name"]["en-IN"], today=f"{day:%A} {day}", days=days, rooms=rooms)


# What only Python may say: prices, and that a booking is made. Evon sometimes writes such a sentence itself.
NOT_FOR_EVON = re.compile(r"tool_call|confirmed|booked|rupee|₹|\bRs\b|पक्की|पक्का|कन्फ|कंफ|बुक हो|बुक कर दि|रुपये|रुपए", re.IGNORECASE)
YES_GRACE = 0.8  # seconds to wait after a yes, in case the caller goes on: "Yes ... but change the date"


class HotelAgent(Agent):
    def __init__(self, books: Bookings, phone: str = ""):
        super().__init__(instructions=instructions(books.hotel))
        self.books, self.phone = books, phone
        self.language = "hi-IN"
        self.draft: dict | None = None  # what was read back to the caller, waiting for a yes
        self.booked = False             # True once this caller has a booking
        self.log: list[dict] = []       # tool calls and their results, for the call report
        self.evon: list[dict] = []      # Evon's raw replies, so dry_run.py can replay them

    async def on_enter(self) -> None:
        self.session.on("user_input_transcribed", self._heard)
        # The caller must hear that this is an AI, so the greeting can't be talked over.
        self.session.say(self.books.hotel["greeting"], allow_interruptions=False)

    def _heard(self, event) -> None:
        if event.is_final:
            self.set_language(event.transcript, str(event.language or ""))

    def set_language(self, text: str, detected: str = "") -> None:
        """Follow the caller's language. One or two words ("OK", "yes") are too short to switch on."""
        if len(text.split()) < 3:
            return
        if detected not in LANGUAGES:
            detected = "hi-IN" if re.search(r"[\u0900-\u097F]", text) else "en-IN"
        self.language = detected
        if self.session.tts is not None:
            self.session.tts.update_options(language=detected)

    async def llm_node(self, chat_ctx, tools, model_settings):
        """Runs when the caller has finished a turn. Python deals with a yes; everything else goes to Evon,
        and Evon's own words are checked before they are spoken."""
        draft, words = self.draft, self.books.hotel["say"][self.language]
        answer = self._answer(chat_ctx, draft["turn"]) if draft else ""
        if answer == "yes" and draft["heard_in_full"] and not draft["refused"]:
            await asyncio.sleep(YES_GRACE)  # if the caller goes on talking, LiveKit cancels this reply here
            yield self._book(draft)
            return
        if answer == "yes":  # to a read-back that was cut short, or after a "no": the caller must hear it all first
            self._note("confirm_booking", "not booked: the caller hasn't heard it all since the last change, reading it again")
            yield self._read_back(draft, self.session.current_speech)
            return

        if draft and draft["refused"] and answer and draft.get("asked") != self._turn():
            # The caller is saying what to change. Naming the tool makes Evon pass it on instead of only talking about it.
            draft["asked"] = self._turn()  # once a turn, so a problem with the new details can still be explained
            model_settings = dataclasses.replace(
                model_settings, tool_choice={"type": "function", "function": {"name": "read_back_booking"}})
        chunks, reply = [], {"text": "", "tools": []}
        async for chunk in Agent.default.llm_node(self, self._with_draft(chat_ctx), tools, model_settings):
            delta = getattr(chunk, "delta", None)
            if delta is not None:
                reply["text"] += delta.content or ""
                reply["tools"] += [{"name": c.name, "arguments": c.arguments} for c in delta.tool_calls]
            chunks.append(chunk)
        self.evon.append(reply)  # reached only if the caller didn't talk over it

        if reply["tools"]:
            for chunk in chunks:
                if chunk.delta is not None:
                    chunk.delta.content = None  # the tool speaks; text beside it can be a stray tool_call marker
                yield chunk
        elif answer == "no" and not draft["refused"]:
            draft["refused"] = True  # this read-back can't be confirmed any more
            self._note("confirm_booking", "not booked: the caller said no or wants a change")
            yield words["ask_change"]
        elif answer and not draft["refused"]:
            self._note("confirm_booking", "not booked: no clear yes, asking again")
            yield words["ask_again"] if draft["heard_in_full"] else self._read_back(draft, self.session.current_speech)
        elif NOT_FOR_EVON.search(reply["text"]) and not self.booked:
            self._note("blocked", f"Evon tried to say: {reply['text'][:80]}")
            yield self._read_back(draft, self.session.current_speech) if draft else words["ask_change"]
        else:
            for chunk in chunks:
                yield chunk

    def _with_draft(self, chat_ctx):
        """Remind Evon of the booking so far, so it keeps the other details when the caller changes one."""
        if self.draft is None:
            return chat_ctx
        d, chat_ctx = self.draft, chat_ctx.copy()
        note = (f"\nThe booking so far: room_id {d['room_id']}, check_in {d['check_in']}, nights {d['nights']}, "
                f"guests {d['guests']}, guest_name {d['name']}. When the caller gives a new detail, call "
                "read_back_booking with that detail changed and the others the same. Don't ask for them again.")
        for i, item in enumerate(chat_ctx.items):
            if item.type == "message" and item.role in ("system", "developer"):
                chat_ctx.items[i] = item.model_copy(update={"content": [*item.content, note]})
                break
        return chat_ctx

    def _turn(self) -> str:
        """The id of the caller's latest message."""
        return next((m.id for m in reversed(self.session.history.messages()) if m.role == "user"), "")

    def _answer(self, chat_ctx, turn: str) -> str:
        """What the caller has said about the read-back: "yes", "no", "unclear", or "" for nothing yet."""
        messages = chat_ctx.messages()
        start = next((i for i, m in enumerate(messages) if m.id == turn), -1)
        latest, every = [], []
        for m in messages[start + 1:]:
            if m.role == "user":
                latest.append(m.text_content or "")
                every.append(latest[-1])
            elif m.role == "assistant":
                latest = []  # a yes must answer the last thing the agent said
        answer = yes_or_no(" ".join(latest)) if latest else ""
        # An earlier "no" still counts, until the booking is read back again.
        return "no" if answer and not self.draft["refused"] and any(yes_or_no(t) == "no" for t in every) else answer

    def _note(self, tool: str, result: str, **arguments) -> str:
        self.log.append({"tool": tool, "arguments": arguments, "result": result})
        return result

    @function_tool
    async def check_rooms(self, check_in: str, nights: int, guests: int) -> str:
        """Tell the caller which rooms are free and what the stay costs.

        Args:
            check_in: Check-in date, YYYY-MM-DD
            nights: Number of nights
            guests: Number of people
        """
        facts = {"check_in": check_in, "nights": nights, "guests": guests}
        self.booked, self.draft = False, None  # a new enquiry: a yes must never book the details read back before it
        if problem := self.books.problem(check_in, nights, guests):
            return self._note("check_rooms", problem, **facts)
        day = dt.date.fromisoformat(check_in)
        self.session.say(say_offer(self.books, self.language, day, nights, guests))
        free = self.books.options(day, nights, guests)
        self._note("check_rooms", f"free: {', '.join(free) or 'none'}", **facts)
        raise StopResponse()  # the sentence above is the reply, so Evon isn't asked for another one

    @function_tool
    async def read_back_booking(self, room_id: str, check_in: str, nights: int, guests: int, guest_name: str) -> str:
        """Read the whole booking back to the caller and ask for a yes. This does not book anything yet.

        Args:
            room_id: Room id from the list
            check_in: Check-in date, YYYY-MM-DD
            nights: Number of nights
            guests: Number of people
            guest_name: Name as the caller said it
        """
        facts = {"room_id": room_id, "check_in": check_in, "nights": nights, "guests": guests, "guest_name": guest_name}
        problem = self.books.problem(check_in, nights, guests)
        name = " ".join(TAG_RE.sub("", guest_name).split())
        if not problem and room_id not in self.books.rooms:
            problem = f"room_id must be one of {', '.join(self.books.rooms)}."
        elif not problem and not name:
            problem = "Ask the caller what name to book under."
        elif not problem and guests > self.books.rooms[room_id]["sleeps"]:
            problem = "That room is too small for this many guests. Call check_rooms and let the caller pick again."
        elif not problem and not self.books.rooms_left(room_id, dt.date.fromisoformat(check_in), nights):
            problem = "That room is not free on those dates. Call check_rooms and let the caller pick again."
        if problem:
            return self._note("read_back_booking", problem, **facts)
        details = {"room_id": room_id, "check_in": check_in, "nights": nights, "guests": guests, "name": name,
                   "total": self.books.total(room_id, dt.date.fromisoformat(check_in), nights)}
        if self.draft and self.draft["refused"] and details.items() <= self.draft.items():
            self.session.say(self.books.hotel["say"][self.language]["ask_change"])
            self._note("read_back_booking", "nothing has changed, asking again what to change", **facts)
            raise StopResponse()
        text = self._read_back(details)
        self._watch(self.session.say(text))
        self._note("read_back_booking", "read back, waiting for a yes", **facts)
        raise StopResponse()

    def _read_back(self, details: dict, speech=None) -> str:
        """The sentence with every detail of the booking. Remembers them until the caller answers."""
        self.booked = False
        self.draft = {**details, "turn": self._turn(), "heard_in_full": False, "refused": False}
        if speech is not None:
            self._watch(speech)
        return say_read_back(self.books, self.language, self.draft)

    def _watch(self, speech) -> None:
        """Note whether the caller heard the read-back to the end."""
        draft = self.draft
        speech.add_done_callback(lambda s: draft.update(heard_in_full=not s.interrupted))

    def _book(self, draft: dict) -> str:
        """Save the booking after a plain yes. Returns what to tell the caller."""
        number, self.draft = self.books.book(draft, self.phone), None
        if number is None:  # another call took the last room since the read-back
            self._note("confirm_booking", "not booked: someone else just took the last one")
            return say_offer(self.books, self.language, dt.date.fromisoformat(draft["check_in"]), draft["nights"], draft["guests"])
        self.booked = True
        self._note("confirm_booking", f"booked, number {number}")
        self.session.current_speech.allow_interruptions = False  # the caller needs to hear the number
        # Digits with spaces between them are read out one by one.
        return self.books.hotel["say"][self.language]["booked"].format(number=" ".join(str(number)))


# ---------------------------------------------------------------------------
# The session: Gnani's LiveKit plugin for hearing and speaking, Evon through LiveKit's OpenAI plugin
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


def check_settings() -> str:
    """Every key and setting a call needs. Returns the Gnani key."""
    key = TimbreClient().api_key  # the shared client checks that the key is there and looks right
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file. Copy the lines from .env.example.")
    llm_api_key()
    return key


def build_session(hotel: dict, text_only: bool = False) -> AgentSession:
    key = check_settings()
    return AgentSession(
        stt=None if text_only else gnani.STT(
            model=STT_MODEL,
            language=list(LANGUAGES),  # Prisma tells the two apart, turn by turn
            format="transcribe",       # dates and numbers come back as digits
            sample_rate=RATE,
            keyterms=hotel["listen_for"],
            topic="Phone call to a hotel to book a room",
            api_key=key,
            base_url=gnani_url(),
        ),
        llm=openai.LLM(
            model=os.environ["LLM_MODEL"],
            base_url=os.environ["LLM_BASE_URL"],
            api_key=llm_api_key(),
            temperature=0.1,
            max_completion_tokens=200,  # a tool call or one sentence; also stops a runaway reply
            parallel_tool_calls=False,  # one step at a time: never read back and confirm together
            **thinking_off(),
        ),
        tts=None if text_only else gnani.TTS(
            model=MODEL,
            voice=hotel["voice"],
            language="hi-IN",
            sample_rate=RATE,
            synthesize_method="websocket",
            api_key=key,
            base_url=gnani_url(),
        ),
        vad=None if text_only else inference.VAD(model="silero"),  # runs on this computer, comes with livekit-agents
        turn_handling={
            # LiveKit's defaults can use its cloud models. These two run locally and need no account.
            "turn_detection": "vad",
            "interruption": {"mode": "vad"},
            "endpointing": {"min_delay": 0.6, "max_delay": 3.0},
            # Off: it asks Evon before the caller has finished, which costs tokens and trips the
            # one-request-a-second limit. It would also run llm_node, which makes the booking, too early.
            "preemptive_generation": {"enabled": False},
        },
    )


# ---------------------------------------------------------------------------
# The LiveKit worker: what runs when a real call comes in (console, dev and start)
# ---------------------------------------------------------------------------

server = AgentServer()


@server.rtc_session(agent_name=AGENT_NAME)
async def answer_phone(ctx: JobContext) -> None:
    hotel = load_hotel(HERE / "hotel.json")
    phone = ""
    if not ctx.is_fake_job():  # console mode has no room and no caller to wait for
        await ctx.connect()
        caller = await ctx.wait_for_participant()
        phone = caller.attributes.get("sip.phoneNumber", "")  # LiveKit fills this in for phone calls
    session = build_session(hotel)
    await session.start(room=ctx.room, agent=HotelAgent(Bookings(hotel, HERE / "out" / "bookings.sqlite"), phone))


def run_worker(command: str) -> None:
    load_hotel(HERE / "hotel.json")
    check_settings()
    if command in ("dev", "start", "connect"):
        missing = [k for k in ("LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file. They come from your LiveKit project. "
                             "To try the agent without LiveKit, run: hotel_agent.py call")
    cli.run_app(server)


# ---------------------------------------------------------------------------
# call: the same agent and session, with recordings in place of a phone line
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> bytes:
    with wave.open(str(path)) as w:
        if (w.getsampwidth(), w.getnchannels(), w.getframerate()) != (2, 1, RATE):
            raise ValueError(f"{path.name} must be a 16-bit mono WAV at {RATE} Hz.")
        return w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def trim_end(pcm: bytes) -> bytes:
    """Drop the quiet tail, so waiting time is counted from the caller's last word."""
    samples = array.array("h", pcm)
    end = next((i for i in range(len(samples) - 1, -1, -1) if abs(samples[i]) > 400), len(samples) - 1)
    return samples[:end + 1].tobytes()


class CallerLine(io.AudioInput):
    """The caller's side of the line: 20 ms frames at the speed a phone would send them."""

    def __init__(self) -> None:
        super().__init__(label="Recorded caller")
        self.frames: asyncio.Queue[rtc.AudioFrame] = asyncio.Queue()
        self.seconds = 0.0

    async def __anext__(self) -> rtc.AudioFrame:
        return await self.frames.get()

    async def play(self, pcm: bytes) -> None:
        samples = RATE // 50
        started = time.monotonic()
        for n, i in enumerate(range(0, len(pcm), samples * 2)):
            chunk = pcm[i:i + samples * 2].ljust(samples * 2, b"\0")
            self.frames.put_nowait(rtc.AudioFrame(chunk, RATE, 1, samples))
            self.seconds += 0.02
            await asyncio.sleep(max(0, started + (n + 1) * 0.02 - time.monotonic()))


class AgentLine(io.AudioOutput):
    """The agent's side of the line: keeps the audio, and reports it as played at once so a test runs quickly."""

    def __init__(self) -> None:
        super().__init__(label="Recorder", capabilities=io.AudioOutputCapabilities(pause=False), sample_rate=RATE)
        self.pcm, self.first_at, self.length = b"", 0.0, 0.0

    async def capture_frame(self, frame: rtc.AudioFrame) -> None:
        await super().capture_frame(frame)
        if not self.length:
            self.first_at = self.first_at or time.monotonic()
            self.on_playback_started(created_at=time.time())
        self.pcm += bytes(frame.data)
        self.length += frame.duration

    def flush(self) -> None:
        super().flush()
        if self.length:
            self.on_playback_finished(playback_position=self.length, interrupted=False)
            self.length = 0.0

    def clear_buffer(self) -> None:
        self.flush()


def plain_error(error) -> str:
    """One readable line for a failure inside the session."""
    who = {"stt_error": "Prisma", "llm_error": "Evon", "tts_error": "Timbre"}.get(getattr(error, "type", ""), "The call")
    cause = getattr(error, "error", error)
    code = getattr(cause, "status_code", None)
    if code in (401, 403):
        return f"{who} returned {code}. Check GNANI_API_KEY" + (", and that it has LLM access." if who == "Evon" else ".")
    if type(cause).__name__ in ("APIConnectionError", "APITimeoutError"):
        return f"Could not reach {who}. Check your internet connection, then run it again."
    if code == 429:
        return f"{who} is busy (429) on every try. Wait a minute, then run it again."
    return f"{who} failed: {str(cause).splitlines()[0][:200]}"


async def answer_call(call: dict, turns: list[bytes], hotel: dict, books: Bookings, text_only: bool) -> dict:
    """Run one sample call from greeting to goodbye. Returns everything the report needs."""
    session, agent = build_session(hotel, text_only), HotelAgent(books, call["phone"])
    caller, line = CallerLine(), AgentLine()
    failed: asyncio.Future = asyncio.get_running_loop().create_future()
    lines, waits, recording, shown, turn = [], [], b"", 0, 0

    def show_tools() -> None:
        nonlocal shown
        for step in agent.log[shown:]:
            print(f"    tool  {step['tool']}({', '.join(map(str, step['arguments'].values()))}) -> {step['result']}")
        shown = len(agent.log)

    def on_error(event) -> None:
        if not getattr(event.error, "recoverable", False) and not failed.done():
            failed.set_result(plain_error(event.error))

    def on_item(event) -> None:
        item = event.item
        if getattr(item, "role", "") in ("user", "assistant") and item.text_content:
            who = "caller" if item.role == "user" else "agent"
            lines.append({"who": who, "turn": turn, "text": item.text_content})
            show_tools()  # the tool ran before the sentence it speaks
            print(f"  {who:<7} {item.text_content}")

    async def within_limits(work, what: str) -> None:
        """Wait for the agent, but stop as soon as a service fails or stays silent."""
        task = asyncio.ensure_future(work)
        await asyncio.wait({task, failed}, timeout=REPLY_TIMEOUT, return_when=asyncio.FIRST_COMPLETED)
        if task.done() and not failed.done():
            if isinstance(task.exception(), APIError):  # text mode raises Evon's failure here
                raise ValueError(plain_error(LLMError(timestamp=0, label="", error=task.exception(), recoverable=False)))
            return task.result()
        task.cancel()
        raise ValueError(failed.result() if failed.done() else
                         f"No answer to {what} within {REPLY_TIMEOUT} seconds. Check the recording has speech in it, then run it again.")

    async def reply_after(count: int) -> None:
        """Send silence, as a quiet phone line would, until the agent has answered and finished."""
        while len([x for x in lines if x["who"] == "agent"]) <= count:
            await caller.play(bytes(RATE // 5))  # 0.1 s
        await session.wait_for_idle()

    session.on("error", on_error)
    session.on("conversation_item_added", on_item)
    if not text_only:
        session.input.audio, session.output.audio = caller, line
    try:
        await session.start(agent=agent)
        await within_limits(session.wait_for_idle(), "the greeting")
        recording += line.pcm
        for n, pcm in enumerate(turns, start=1):
            turn = n
            line.pcm, line.first_at = b"", 0.0
            agent_lines = len([x for x in lines if x["who"] == "agent"])
            if text_only:
                agent.set_language(call["turns"][n - 1])

                async def typed() -> None:
                    await session.run(user_input=call["turns"][n - 1])

                await within_limits(typed(), f"turn {n}")
            else:
                await caller.play(pcm)
                spoke_until = time.monotonic()
                await within_limits(reply_after(agent_lines), f"turn {n}")
                waits.append(round(line.first_at - spoke_until, 2))
                recording += bytes(RATE) + pcm + bytes(int(RATE * max(0, waits[-1])) * 2) + line.pcm
    finally:
        await session.aclose()
    usage = {u.type: u for u in session.usage.model_usage}
    evon, timbre = usage.get("llm_usage"), usage.get("tts_usage")
    return {"id": call["id"], "phone": call["phone"], "language": agent.language, "lines": lines, "tools": agent.log,
            "wait_seconds": waits, "evon": agent.evon, "recording": recording,
            "prisma_seconds": round(caller.seconds, 1),
            "timbre_characters": timbre.characters_count if timbre else 0,
            "evon_requests": len(agent.evon),
            "evon_tokens": (evon.input_tokens + evon.output_tokens) if evon else 0}


def heard_by_turn(lines: list[dict]) -> list[str]:
    """What Prisma heard, one text per caller turn. A pause inside a turn can split it into two transcripts."""
    turns: dict[int, list[str]] = {}
    for line in lines:
        if line["who"] == "caller":
            turns.setdefault(line["turn"], []).append(line["text"])
    return [" ".join(parts) for parts in turns.values()]


def turn_file(folder: Path, call: dict, n: int) -> Path:
    return folder / call["id"] / f"turn_{n}.wav"


def load_calls(path: Path, only: str = "") -> list[dict]:
    calls = read_json(path)["calls"]
    for call in calls:
        check_voice(call["voice"], call["id"])
        for text in call["turns"]:
            check_tags(text)
    if only and only not in [c["id"] for c in calls]:
        raise ValueError(f"No call '{only}' in {path.name}. Choose one of: {', '.join(c['id'] for c in calls)}.")
    return [c for c in calls if only in ("", c["id"])]


def answer_calls(args) -> None:
    hotel, calls = load_hotel(args.hotel), load_calls(args.calls, args.only)
    audio: dict[str, list[bytes]] = {}
    for call in calls:
        audio[call["id"]] = [b""] * len(call["turns"])
        for n in range(1, len(call["turns"]) + 1):
            path = turn_file(args.audio, call, n)
            if args.text:
                continue
            if not path.exists():
                raise ValueError(f"{path} is missing. Run make-sample first, or pass --text.")
            audio[call["id"]][n - 1] = trim_end(read_wav(path))
    check_settings()
    for noisy in ("livekit", "asyncio"):  # failures are printed as one plain line instead
        logging.getLogger(noisy).setLevel(logging.CRITICAL)

    args.out.mkdir(parents=True, exist_ok=True)
    database = args.out / "sample_bookings.sqlite"
    database.unlink(missing_ok=True)  # every sample run starts from the rooms in hotel.json
    books, done = Bookings(hotel, database), []
    for call in calls:
        print(f"Call {call['id']} from {call['phone']}:")
        done.append(asyncio.run(answer_call(call, audio[call["id"]], hotel, books, args.text)))
        if done[-1]["wait_seconds"]:
            print("  waited  " + ", ".join(f"{s:.1f}s" for s in done[-1]["wait_seconds"]) + " for each answer")

    for result in done:
        recording = result.pop("recording")
        if recording:
            write_wav(args.out / f"{result['id']}.wav", recording)
    (args.out / "evon_turns.json").write_text(json.dumps(
        {r["id"]: {"language": r["language"], "heard": heard_by_turn(r["lines"]), "evon": r.pop("evon")} for r in done}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "calls.json").write_text(json.dumps(done, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    show_bookings(books)
    print(f"Saved the calls to {args.out}. "
          f"Billable characters: {sum(r['timbre_characters'] for r in done)}. "
          f"Prisma audio: {sum(r['prisma_seconds'] for r in done):.1f} s. "
          f"Evon: {sum(r['evon_requests'] for r in done)} call(s), {sum(r['evon_tokens'] for r in done)} tokens.")


def show_bookings(books: Bookings) -> None:
    rows = books.all()
    print(f"{len(rows)} booking(s):")
    for number, room, check_in, nights, guests, name, phone, total in rows:
        print(f"  {number}  {room:<9} {check_in}  {nights} night(s)  {guests} guest(s)  Rs {total:,}  {name}  {phone}")


def make_sample(calls_path: Path, out: Path) -> None:
    calls = load_calls(calls_path)
    client, billable = TimbreClient(), 0
    for call in calls:
        for n, text in enumerate(call["turns"], start=1):
            path = turn_file(out, call, n)
            client.synthesize(text, voice=call["voice"], language=call["language"],
                              audio_config=AudioConfig(sample_rate=RATE), output_file=path)
            billable += len(text)
            print(f"  {call['id']:<8} turn {n}  {len(read_wav(path)) / 2 / RATE:4.1f}s  {text}")
    print(f"Saved the callers to {out}. Billable characters: {billable}")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] in ("console", "dev", "start", "connect"):
        run_worker(sys.argv[1])  # LiveKit reads the rest of the command line itself
        return
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make-sample", help="voice the sample callers with Timbre 3")
    m.add_argument("--calls", type=Path, default=HERE / "sample_caller.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_caller")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    c = sub.add_parser("call", help="answer the sample calls, without a LiveKit account")
    c.add_argument("--calls", type=Path, default=HERE / "sample_caller.json", help="who calls, and what they say")
    c.add_argument("--audio", type=Path, default=HERE / "sample_caller",
                   help="folder with CALL_ID/turn_N.wav (16-bit mono, 16000 Hz)")
    c.add_argument("--hotel", type=Path, default=HERE / "hotel.json")
    c.add_argument("--only", default="", help="answer just this call id")
    c.add_argument("--text", action="store_true", help="send the caller's words as text: no Prisma, no Timbre")
    c.add_argument("--out", type=Path, default=HERE / "out")
    b = sub.add_parser("bookings", help="list the bookings made on real calls (console, dev and start)")
    b.add_argument("--db", type=Path, default=HERE / "out" / "bookings.sqlite")
    for name in ("console", "dev", "start"):
        sub.add_parser(name, help="run as a LiveKit worker", add_help=False)
    args = parser.parse_args()

    if args.command == "make-sample":
        keep_sample(args.out, HERE / "sample_caller", args.force)
        make_sample(args.calls, args.out)
    elif args.command == "call":
        answer_calls(args)
    else:
        if not args.db.exists():
            raise ValueError(f"No bookings yet: {args.db} does not exist. It appears after the first real call.")
        show_bookings(Bookings(load_hotel(HERE / "hotel.json"), args.db))


if __name__ == "__main__":
    run(main)
```

</details>
