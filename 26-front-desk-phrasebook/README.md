# A speaking phrasebook for hospital and office front desks

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Answer a visitor out loud in their own language when nobody at the desk speaks it, using only replies your staff have approved.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 40 seconds of four visitors at a hospital desk, speaking Bengali, Hindi and Tamil, each followed by the desk's spoken reply in the same language.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹2 to run the sample, almost all of it for making the 15 reply clips once (1,105 characters) |
| **Difficulty** | Intermediate. The sample runs with one command, but your own phrasebook needs replies written and checked in every language. |
| **Language of the sample** | Hindi, Tamil and Bengali, each written in its own script. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the sample. Optional: Evon access on your key for the best matching ([why](#2-a-gnani-api-key)), and speakers to hear replies as they are chosen ([Step 7](#step-7-optional-play-replies-on-the-speaker)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Put it on a desk](#put-it-on-a-desk)
9. [Tips for a front-desk phrasebook](#tips-for-a-front-desk-phrasebook)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Privacy](#privacy)
14. [Cost](#cost)
15. [Next steps](#next-steps)

## What this does, in plain words

A Bengaluru hospital sees patients from Tamil Nadu, Bengal and the Hindi belt every day. A passport office or a bank branch does too. Often nobody at the desk speaks the visitor's language.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| **A phrasebook** ([phrasebook.json](phrasebook.json)) | The questions visitors usually ask, and **one approved reply** to each, written in every language the desk supports. | "Where do I collect reports?" -> `<slow> रिपोर्ट काउंटर नंबर पाँच पर...` |
| **Recordings of visitors** | Short WAV files, one question each. Four sample visitors are included. | `ta_reports.wav`: a visitor asking in Tamil where to collect an X-ray report |

**What happens:**

| Step | Who does it | What happens |
|---|---|---|
| 1. Before the desk opens | **Timbre 3** (Gnani's text-to-speech) | Every reply is turned into speech in every language, **once**. After that, no visitor ever waits for a voice to be made. |
| 2. A visitor speaks | **Prisma** (Gnani's speech-to-text) | Writes down what they said and **tells you which language it was**. You don't have to choose. |
| 3. Pick the reply | **Evon** (Gnani's AI writing model) | Decides which approved reply answers the question, and writes what the visitor asked in English for staff. **Evon never writes what the desk says.** It only picks one of your replies. |
| 4. Answer | The program | **Plays that reply** in the visitor's language. If no reply fits, or Evon isn't sure, it plays "Please wait a minute. Someone who speaks your language is being called." and flags the visit for staff. |

> **This program calls nobody.** It has no link to a phone, a pager or a bell. It plays a reply and writes the visit on the desk page and in the log. **Someone at the desk must watch for yellow and red rows** and fetch the nurse or the person who speaks the language. If nobody will be watching, change the "please wait" and emergency replies so they don't promise help, or connect the log to your own alarm.

**You get:**

| You get | What it is |
|---|---|
| **The reply clips** | Every reply in every language, as audio files. |
| **A desk page** (`desk.html`) | A tablet-friendly web page where staff can tap any reply to play it themselves, and see every visitor this session. |
| **A visitor log** (`desk_log.csv`) | One row per visitor, in English, for the desk supervisor. |
| **A recording of the whole exchange** (`conversation.wav`) | Each visitor followed by the desk's reply. |

The desk only ever says sentences a person approved, so **nothing an AI model makes up is ever said to a patient**. Anything the phrasebook can't answer is handed to a person.

There's no live microphone in this cookbook. Instead you use short recordings of visitors. The four sample visitors were made with Timbre 3, so no real patient is recorded.

## Which languages does this work with?

**Why Hindi, Tamil and Bengali?** The sample is a made-up hospital in Bengaluru, which sees many visitors from the Hindi belt, Tamil Nadu and Bengal. Three languages also show the main trick: the visitor doesn't pick a language, Prisma works it out.

**Why each language in its own script?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), Tamil in Tamil script and Bengali in Bengali script, every letter tells the voice exactly how the word should sound. The same words typed in English letters can be read in more than one way, so the voice may guess wrong.

**What was tested:** the four sample visitors (one Tamil, one Bengali, two Hindi) and the 15 reply clips (5 replies in Hindi, Tamil and Bengali). Prisma named the right language for all four visitors. One Hindi visitor said the English word "doctor" in the middle of a Hindi sentence, and was still understood and answered.

**What you can write in a reply, and what to expect:**

| What you write | Example | Language code in `languages` and `reply` | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `रिपोर्ट काउंटर नंबर पाँच पर...` | `hi-IN` | **Recommended.** Tested. |
| **Tamil, in Tamil script** | `ரிப்போர்ட் மாலை நான்கு மணிக்குப் பிறகு...` | `ta-IN` | **Recommended.** Tested. |
| **Bengali, in Bengali script** | `রিপোর্ট বিকেল চারটের পরে...` | `bn-IN` | **Recommended.** Tested. |
| **Another Indian language, in its own script** | Telugu, Kannada, Malayalam, Marathi, Gujarati and so on | `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `gu-IN` ... | **Not tested.** Should work the same way. Make a two-reply test phrasebook first and listen. |
| **English** | `Reports are given at counter 5 after 4 pm.` | `en-IN` | **Not tested.** Prisma is asked to listen for Indian languages (`indic-auto`), so check with a short test that it names English visitors correctly. |
| **Hindi typed in English letters** | `Report counter number paanch par milti hai.` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the reply in Hindi script (tip below). |

> **Tip: typing in an Indian script without that keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the keyboards built into Windows, Mac or your phone. You type `report` in English letters and it turns into `रिपोर्ट` as you go. Paste the result into the phrasebook. Then **have a native speaker check every reply.**

**What if a visitor speaks a language the desk doesn't have?** The desk answers in the `fallback_language` (Hindi in the sample), and marks the visit `check: spoke te-IN, not in phrasebook` so staff step in. If it was an emergency, the visit is still marked `ALERT`.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [front_desk_phrasebook.py](front_desk_phrasebook.py) | **The program itself.** You run this. It has three commands: `listen` (answer visitors), `build` (make the reply clips and desk page) and `make-sample` (make test visitors). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [phrasebook.json](phrasebook.json) | **The phrasebook** for a made-up hospital front desk in Bengaluru: the languages and voices, four replies in Hindi, Tamil and Bengali, the "please wait" reply, and the words for the sample visitors. | Yes, for your own desk ([how](#write-your-own-phrasebook)) |
| `sample_visitors/` | **Four sample visitor recordings:** asking about reports in Tamil, a ward in Bengali, registration in Hindi, and parking in Hindi (which the phrasebook doesn't cover). | No |
| [desk_template.html](desk_template.html) | The design of the desk page. The program fills it in and saves it as `out/desk.html`. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the four sample visits sound like, so you know what to expect. | No |
| `out/` | Appears after your first run. The reply clips, the desk page, the visitor log and a recording of the whole exchange are saved here. | No |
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

**Your key also needs Evon access (LLM access) for the best matching.** Without it, the program can match by keywords instead (`--no-llm`), which is free but cruder, and doesn't write the English line for staff. **It can miss an emergency** said in words that are not in the list, so use it for testing, not at a real desk.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`26-front-desk-phrasebook`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

### 4. Optional: speakers

To hear each reply play as soon as it is chosen, you need speakers (see [Step 7](#step-7-optional-play-replies-on-the-speaker)). This works on Windows, Mac, Linux and Raspberry Pi. **Without speakers, you listen to the saved files instead**, which works just as well for trying it out.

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

No quotes and no spaces. **Leave the other lines (the ones starting with `LLM_`) as they are:** they tell the program to use Evon with the same key. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters and seconds a real run would use.

**Windows:**

```powershell
python dry_run.py front_desk_phrasebook.py listen --no-llm --out out/test_desk
```

**Mac:**

```bash
python3 dry_run.py front_desk_phrasebook.py listen --no-llm --out out/test_desk
```

| Part of the command | Why it's there |
|---|---|
| `--no-llm` | Skips Evon and matches by keywords instead. The free test can only pretend to be Timbre 3 and Prisma, not Evon, so without this the Evon part would be real and would cost a little. |
| `--out out/test_desk` | Keeps the test files apart from your real ones. |

**You should see** each reply clip being made, then each visitor, then a summary:

```text
  register   hi-IN   5.5s  <slow> रजिस्ट्रेशन काउंटर नंबर दो, बाईं तरफ़ है। पहचान पत्र साथ रखिए।
  register   ta-IN   5.9s  <slow> பதிவு கவுண்டர் எண் இரண்டு, இடது பக்கம். அடையாள அட்டை வைத்திருங்கள்.
  register   bn-IN   5.8s  <slow> রেজিস্ট্রেশন কাউন্টার দুই নম্বর, বাঁ দিকে। পরিচয়পত্র সঙ্গে রাখুন।
  ...
  no_match   bn-IN   5.6s  এক মিনিট অপেক্ষা করুন। <pauses> আপনার ভাষা জানেন এমন কাউকে ডাকা হচ্ছে।
Reply clips: 15 rendered, 0 already up to date, in out\test_desk\clips
Listening to 4 visitors with prisma-v3.0 (indic-auto):
  bn_ward.wav      hi-IN  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
                   -> no_match   hi-IN  check: no keyterm matched | 
  ...
  ta_reports.wav   hi-IN  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
                   -> no_match   hi-IN  check: no keyterm matched | 
Saved desk.html, desk_log.csv, visits.json and conversation.wav to out\test_desk. 0/4 answered from the phrasebook, the rest handed to staff. Billable characters: 1105. Audio sent to Prisma: 11.0 s. Evon: 0 calls, 0 tokens
[dry run] 19 request(s), 1105 billable characters
```

**Every visitor "says" the same made-up Hindi sentence** ("this is a sample dry-run transcript"), so every visit is handed to staff. That's expected: the pretend service doesn't really listen, and the reply clips are just beeps. The test only checks that everything on your computer is set up right. On a Mac, the folder names show `/` instead of `\`.

### Step 5: Answer the sample visitors for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python front_desk_phrasebook.py listen
```

**Mac:**

```bash
python3 front_desk_phrasebook.py listen
```

This takes about a minute the first time and costs about ₹2, because it makes all 15 reply clips first (each reply in Hindi, Tamil and Bengali). Then it hears each visitor.

**You should see** the reply clips, then for each visitor: the file name, the language Prisma heard and what they said, and underneath, the reply chosen, the language it is played in, `ok` or what to check, and what they asked in English. From a real run:

```text
  register   hi-IN   5.6s  <slow> रजिस्ट्रेशन काउंटर नंबर दो, बाईं तरफ़ है। पहचान पत्र साथ रखिए।
  register   ta-IN   5.3s  <slow> பதிவு கவுண்டர் எண் இரண்டு, இடது பக்கம். அடையாள அட்டை வைத்திருங்கள்.
  register   bn-IN   6.0s  <slow> রেজিস্ট্রেশন কাউন্টার দুই নম্বর, বাঁ দিকে। পরিচয়পত্র সঙ্গে রাখুন।
  ...
  no_match   bn-IN   5.3s  এক মিনিট অপেক্ষা করুন। <pauses> আপনার ভাষা জানেন এমন কাউকে ডাকা হচ্ছে।
Reply clips: 15 rendered, 0 already up to date, in out/clips
Listening to 4 visitors with prisma-v3.0 (indic-auto):
  bn_ward.wav      bn-IN  আমার বাবা এখানে ভর্তি আছেন, ওনার ওয়ার্ডটা কোথায়?
                   -> find_ward  bn-IN  ok     | my father is admitted here, where is his ward?
  hi_parking.wav   hi-IN  गाड़ी पार्क करनी है, पार्किंग किधर है?
                   -> no_match   hi-IN  check: no phrase fits | where to park the car
  hi_register.wav  hi-IN  भैया, doctor को दिखाना है, पर्ची कहाँ बनेगी?
                   -> register   hi-IN  ok     | brother, I need to see the doctor, where will the slip be made?
  ta_reports.wav   ta-IN  எக்ஸ்ரே ரிப்போர்ட் எங்கே வாங்கணும்?
                   -> reports    ta-IN  ok     | Where do I collect test, blood, X-ray or scan reports?
Saved desk.html, desk_log.csv, visits.json and conversation.wav to out. 3/4 answered from the phrasebook, the rest handed to staff. Billable characters: 1105. Audio sent to Prisma: 11.0 s. Evon: 4 calls, 1297 tokens
```

The reply clips were made on the first real `listen` run, and a second run reused them for the visitors, so this output combines the two.

| What happened | Why |
|---|---|
| **Three visitors got an answer** in their own language | Prisma named the language of all four, and Evon matched three questions to a reply. |
| **The parking visitor heard "please wait"** in Hindi | The phrasebook has no parking reply. Staff can see "where to park the car" on the desk page. |
| **Run it again:** `Reply clips: 0 rendered, 15 already up to date` | The clips are kept, so they are never paid for twice. |

**If your key has no Evon access,** run this instead. Replies are then matched by keywords: free and offline, but cruder, and without the English line for staff.

**Windows:**

```powershell
python front_desk_phrasebook.py listen --no-llm
```

**Mac:**

```bash
python3 front_desk_phrasebook.py listen --no-llm
```

### Step 6: Listen to and look at your results

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **conversation.wav** | Each visitor followed by the desk's reply. | Double-click to play. It should sound like [sample.mp3](sample.mp3). |
| **desk.html** | The desk page for staff. | Double-click to open it in your web browser. It works without the internet. |
| **desk_log.csv** | One row per visitor, in English, for the desk supervisor. Every run adds rows; nothing is deleted. | Double-click to open in Excel, or open it in Google Sheets. Bengali and Tamil words show correctly. |
| **visits.json** | The same visits, for other programs. | You don't need it. |
| **clips** (folder) | Every reply in every language, named like `reports.ta-IN.wav`, and `manifest.json`, which notes the words and voice of each clip. | Double-click any WAV to play. |

**The desk page** has two tables:

| Table | What's in it |
|---|---|
| **Tap to answer in the visitor's language** | One row per reply, with its English meaning, and a play button for each language with the words underneath. Staff can play any reply themselves, for example "please wait" in Bengali before the visitor has finished. |
| **Visitors this session** | The time, the language, what the visitor asked in English, the reply chosen, the status, and a play button for the reply. Rows that need a person are **yellow**. An emergency, or what may be one, is **red**. |

> If you made `desk_log.csv` with an older version of this program, delete it once. New rows are added to the end of the old file, so it would keep showing strange symbols in Excel.

### Step 7 (optional): Play replies on the speaker

**Where to type this:** the same terminal, with the line starting `(.venv)`.

Add `--play` to hear each reply through the computer's speakers as soon as it is chosen, like a real desk:

**Windows:**

```powershell
python front_desk_phrasebook.py listen --play
```

**Mac:**

```bash
python3 front_desk_phrasebook.py listen --play
```

Each reply finishes playing before the next visitor is heard. The program uses the computer's own sound player:

| Computer | Sound player | Anything to install? |
|---|---|---|
| **Windows** | The one built into Windows | No |
| **Mac** | `afplay`, which every Mac has | No |
| **Linux or Raspberry Pi** | `aplay`, which most have | If it isn't there, the program prints `(no audio player found, ...)` and carries on. Install `aplay`, or play `out/conversation.wav` afterwards. |

In the free test (`dry_run.py`), nothing is played.

### Step 8 (optional): Make the reply clips and desk page only

After you change [phrasebook.json](phrasebook.json), you can make the new clips and the desk page without hearing any visitors. **Test it for free first:**

**Windows:**

```powershell
python dry_run.py front_desk_phrasebook.py build --out out/test_build
```

**Mac:**

```bash
python3 dry_run.py front_desk_phrasebook.py build --out out/test_build
```

**You should see** each clip, then:

```text
Reply clips: 15 rendered, 0 already up to date, in out\test_build\clips
Saved out\test_build\desk.html. Billable characters: 1105
[dry run] 15 request(s), 1105 billable characters
```

**Then run it for real:**

**Windows:**

```powershell
python front_desk_phrasebook.py build
```

**Mac:**

```bash
python3 front_desk_phrasebook.py build
```

**Only new or changed replies are sent**, so fixing one Tamil sentence costs one Tamil sentence. `listen` does this step first anyway, so you only need `build` to get the desk page ready before the first visitor. It ends with a line starting `Saved` that names the desk page and the characters used (0 when nothing changed).

### Step 9 (optional): Make new sample visitors

The folder already has the four sample visitors, so you only need this if you change `sample_visitors` in [phrasebook.json](phrasebook.json). Each visitor is spoken in a different voice from the desk's, so the conversation is easy to follow by ear.

**9a. Test it for free.** This writes beep files to `out/test_visitors`, so your real `sample_visitors` folder is not touched:

**Windows:**

```powershell
python dry_run.py front_desk_phrasebook.py make-sample --out out/test_visitors
```

**Mac:**

```bash
python3 dry_run.py front_desk_phrasebook.py make-sample --out out/test_visitors
```

**You should see:**

```text
  ta_reports.wav    2.8s  எக்ஸ்ரே ரிப்போர்ட் எங்கே வாங்கணும்?
  bn_ward.wav       4.0s  আমার বাবা এখানে ভর্তি আছেন, ওনার ওয়ার্ডটা কোথায়?
  hi_register.wav   3.5s  भैया, डॉक्टर को दिखाना है, पर्ची कहाँ बनेगी?
  hi_parking.wav    3.0s  गाड़ी पार्क करनी है, पार्किंग किधर है?
Saved 4 visitor clips to out\test_visitors. Billable characters: 167
[dry run] 4 request(s), 167 billable characters
```

**9b. Make them for real.** This costs 167 characters (under ₹1). Save them to a new folder, so the sample visitors that come with this cookbook stay as they are:

**Windows:**

```powershell
python front_desk_phrasebook.py make-sample --out out/my_visitors
```

**Mac:**

```bash
python3 front_desk_phrasebook.py make-sample --out out/my_visitors
```

From the real run that made the sample (yours names the folder you gave `--out`):

```text
  ta_reports.wav    1.4s  எக்ஸ்ரே ரிப்போர்ட் எங்கே வாங்கணும்?
  bn_ward.wav       3.3s  আমার বাবা এখানে ভর্তি আছেন, ওনার ওয়ার্ডটা কোথায়?
  hi_register.wav   3.9s  भैया, डॉक्टर को दिखाना है, पर्ची कहाँ बनेगी?
  hi_parking.wav    2.4s  गाड़ी पार्क करनी है, पार्किंग किधर है?
Saved 4 visitor clips to sample_visitors. Billable characters: 167
```

If you leave out `--out`, the program stops before it sends anything and says `sample_visitors is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**9c. Answer your new visitors:**

**Windows:**

```powershell
python front_desk_phrasebook.py listen --audio out/my_visitors
```

**Mac:**

```bash
python3 front_desk_phrasebook.py listen --audio out/my_visitors
```

## Make it your own

### Write your own phrasebook

Open [phrasebook.json](phrasebook.json) in any text editor (Notepad, TextEdit, VS Code) and change it.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.** Keep every comma, quote and bracket exactly as in the example, or the program can't read the file.

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `desk` | The desk's name, shown at the top of the desk page. | `"Arogya Multispeciality Hospital, OPD front desk, Bengaluru"` |
| `topic` | One sentence about the desk. It helps Prisma with the words that matter here. | `"A visitor at a hospital front desk in Bengaluru asks for help: ..."` |
| `languages` | Every language the desk answers in. Each has a code (like `ta-IN`), a `name` shown on the desk page, and the `voice` that speaks it, one of [the 13 voices](#the-13-voices). | `"ta-IN": {"name": "Tamil", "voice": "Lakshmi"}` |
| `fallback_language` | The language used when a visitor speaks one you have no replies for. It must be one of the `languages`. The visit is then flagged for staff. | `"hi-IN"` |
| `phrases` | The list of replies ([fields below](#the-fields-of-one-reply)). | |
| `no_match` | The "please wait" reply, with `reply_en` and `reply` like the others, but no `id`. | |
| `sample_visitors` | Only used by `make-sample`. Each has a `file` name, a `voice`, a `language` and the `text` the visitor says. You can leave it out if you don't use `make-sample`. | `{"file": "ta_reports.wav", "voice": "Harshad", "language": "ta-IN", "text": "..."}` |

#### The fields of one reply

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the reply. The clip files are named after it. | No spaces. **Each must be different.** An `id` of exactly `emergency` is marked `ALERT` and shown in red on the desk page. |
| `visitor_means` | In English, what a visitor wants when this reply fits. Evon reads it to decide. | One plain sentence. |
| `reply_en` | The reply in English, for staff. | Shown on the desk page. |
| `keyterms` | Words visitors say for this question, in each script they use (ward, report, X-ray, token). They help Prisma hear them, and `--no-llm` matches on them. | Optional. **Up to 200 across the whole phrasebook.** |
| `reply` | The reply in every language in `languages`. | **Every reply must have every language**, or the program won't start, so a visitor never gets silence. You can add [audio tags](#add-feelings-with-audio-tags) like `<slow>` and `<pauses>`. |

#### Example: one reply from the sample, explained

The left side is exactly what's in [phrasebook.json](phrasebook.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "id": "reports",                                           -> short name; clips are reports.hi-IN.wav and so on
  "visitor_means": "Where do I collect test, blood, X-ray or scan reports?",
                                                             -> what Evon compares the visitor's question with
  "reply_en": "Reports are given at counter 5 after 4 pm. Please bring your receipt.",
                                                             -> shown to staff on the desk page
  "keyterms": ["रिपोर्ट", "एक्स-रे", "ரிப்போர்ட்", "எக்ஸ்ரே", "রিপোর্ট"],
                                                             -> words visitors say, in Hindi, Tamil and Bengali script
  "reply": {
    "hi-IN": "<slow> रिपोर्ट काउंटर नंबर पाँच पर, ...",          -> spoken to Hindi visitors, slowly (it has numbers)
    "ta-IN": "<slow> ரிப்போர்ட் மாலை நான்கு மணிக்குப் பிறகு, ...",  -> spoken to Tamil visitors
    "bn-IN": "<slow> রিপোর্ট বিকেল চারটের পরে, ..."              -> spoken to Bengali visitors
  }
}                                                            -> a comma goes here if another reply follows
```

#### A blank template to start from

Copy this into a new file, for example `my_desk.json`, then replace the words. It has two languages and one reply, so it's quick to test. **Replace every reply with words a native speaker has approved.**

```json
{
  "desk": "City Passport Office, enquiry desk",
  "topic": "A visitor at a passport office asks where to submit documents or collect a passport.",
  "languages": {
    "hi-IN": {"name": "Hindi", "voice": "Shivani"},
    "ta-IN": {"name": "Tamil", "voice": "Lakshmi"}
  },
  "fallback_language": "hi-IN",
  "phrases": [
    {
      "id": "submit_documents",
      "visitor_means": "Where do I submit my documents or application?",
      "reply_en": "Please go to counter 3 with your token.",
      "keyterms": ["दस्तावेज़", "டாக்குமெண்ட்"],
      "reply": {
        "hi-IN": "<slow> अपना टोकन लेकर काउंटर नंबर तीन पर जाइए।",
        "ta-IN": "<slow> உங்கள் டோக்கனுடன் கவுண்டர் மூன்றுக்குச் செல்லுங்கள்."
      }
    }
  ],
  "no_match": {
    "reply_en": "Please wait a minute. Someone who speaks your language is being called.",
    "reply": {
      "hi-IN": "कृपया एक मिनट रुकिए। <pauses> आपकी भाषा जानने वाले को बुलाया जा रहा है।",
      "ta-IN": "ஒரு நிமிடம் காத்திருங்கள். <pauses> உங்கள் மொழி தெரிந்தவரை அழைக்கிறோம்."
    }
  }
}
```

To add another reply, copy everything from the `{` before `"id"` to the matching `}`, put a comma after the first one, and paste. To add a language, add a line to `languages` **and** a line to every `reply`, including `no_match`.

**Have a native speaker approve every reply before it goes on the desk.** These are directions in a hospital or an office, and the words should be checked by a person once, not made up per visitor.

#### Run your own phrasebook

To keep the sample and use a new file, save it as, say, `my_desk.json` in this folder and add `--phrasebook my_desk.json` to every command. **Test it for free first:**

**Windows:**

```powershell
python dry_run.py front_desk_phrasebook.py build --phrasebook my_desk.json --out out/test_my_desk
```

**Mac:**

```bash
python3 dry_run.py front_desk_phrasebook.py build --phrasebook my_desk.json --out out/test_my_desk
```

Then make the clips and desk page for real:

**Windows:**

```powershell
python front_desk_phrasebook.py build --phrasebook my_desk.json --out out/my_desk
```

**Mac:**

```bash
python3 front_desk_phrasebook.py build --phrasebook my_desk.json --out out/my_desk
```

And answer visitors with it:

**Windows:**

```powershell
python front_desk_phrasebook.py listen --phrasebook my_desk.json --audio my_visitors --out out/my_desk
```

**Mac:**

```bash
python3 front_desk_phrasebook.py listen --phrasebook my_desk.json --audio my_visitors --out out/my_desk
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

The sample desk uses **Shivani** for Hindi, **Lakshmi** for Tamil and **Vasudha** for Bengali. You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own replies before you pick one.

### Add feelings with audio tags

Put a tag in angle brackets where the voice should change: `<slow> रिपोर्ट काउंटर नंबर पाँच पर...`. The effect lasts until the next tag or the end of the reply.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

`<pauses>` adds about half a second of silence. Tags count as characters you pay for, angle brackets included. If you make a typo like `<pause>`, the program stops and tells you **before anything is charged**. At a front desk you will mostly use `<slow>` and `<pauses>` ([tips](#tips-for-a-front-desk-phrasebook)).

### Use your own visitor recordings

Put the recordings in a folder in this folder, for example `my_visitors`. Then answer the whole folder:

**Windows:**

```powershell
python front_desk_phrasebook.py listen --audio my_visitors
```

**Mac:**

```bash
python3 front_desk_phrasebook.py listen --audio my_visitors
```

Or just one file:

**Windows:**

```powershell
python front_desk_phrasebook.py listen --audio my_visitors/visitor1.wav
```

**Mac:**

```bash
python3 front_desk_phrasebook.py listen --audio my_visitors/visitor1.wav
```

| Rule for each recording | Why |
|---|---|
| **WAV file, 16-bit, mono** | Other types are refused before anything is sent. |
| **Up to 30 seconds**, with just the question | One Prisma request takes up to 30 seconds. |
| **Recorded at 24,000 Hz** (best) | Any rate works for answering, but `conversation.wav` only includes visitors recorded at 24,000 Hz, to match the reply clips. If none is, `conversation.wav` isn't made. The other files always include every visitor. |

If you have another type of file (MP3, M4A from a phone), the free tool [ffmpeg](https://ffmpeg.org/download.html) converts it. Run this (the same command on Windows and Mac):

```bash
ffmpeg -i visitor1.m4a -ac 1 -ar 24000 -sample_fmt s16 my_visitors/visitor1.wav
```

## Put it on a desk

- **Run it on a laptop or a Raspberry Pi** with a USB speaker and a desk microphone. Record while a button is held (or until a second of silence), save the WAV, and call `listen --audio visitor.wav --play`.
- **Keep the Prisma and Evon requests** on the desk computer or your server, with the key in `.env`. The desk page needs no key: it only plays files.
- **Open `out/desk.html` on the desk tablet.** Staff can play any reply by hand, which also works when the network is down.
- **Add a phrase** when the same "check" question shows up in `desk_log.csv` a few times. Write the English, have a native speaker write and approve each language, run `build`, and only the new clips are made.

This was tested on recorded visitor clips, **not** on a live desk microphone or a Raspberry Pi.

## Tips for a front-desk phrasebook

- **Use `<slow>` for replies with numbers and directions.** Counter numbers and times are what a visitor has to remember, and the sample's replies with numbers start with `<slow>`. Leave it off the emergency reply, which should sound urgent.
- **Put a `<pauses>` after the first instruction.** "Tell me the patient's name. `<pauses>` Wards are on the third floor" gives the visitor a moment to understand the first part before the second.
- **Keep replies to one or two short sentences.** Each sample reply is about 5 seconds. A visitor at a busy desk won't follow a long explanation in any language.
- **Use a different voice for the desk than the voices you test with.** The sample desk speaks in Shivani, Lakshmi and Vasudha, and the test visitors in Harshad, Chetana, Prakash and Avinash, so the conversation is easy to follow by ear.
- **Give Prisma your desk's words.** Put the names of counters, departments and wards in `keyterms`, in each script your visitors use, and describe the desk in `topic`.

## If something goes wrong

The program checks your phrasebook and recordings before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `'requests'` or `'openai'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: File not found: ...` | A file name in your command is misspelled. | Check the spelling, and that the file is in this folder. |
| `Expecting ',' delimiter`, `Expecting property name enclosed in double quotes` or another `Expecting ...` message | Your phrasebook has a missing or extra comma, quote or bracket. | Compare it with the [blank template](#a-blank-template-to-start-from). A comma goes between replies, but not after the last one. |
| `(no audio player found, so ... was not played; install aplay or open the file yourself)` (Linux) | `--play` couldn't find `aplay` on this computer. Everything else works. | Install `aplay` (on Raspberry Pi OS and Ubuntu it comes in the `alsa-utils` package), or play `out/conversation.wav` ([Step 7](#step-7-optional-play-replies-on-the-speaker)). |
| `--play` plays nothing in the free test | `dry_run.py` makes beeps, not real replies, so nothing is played. | Nothing to fix. Run without `dry_run.py` to hear the replies. |
| `Error: sample_visitors is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`, and the sample visitors are already there. Nothing was sent or charged. | Add `--out out/my_visitors` ([how](#step-9-optional-make-new-sample-visitors)). To replace the sample on purpose, add `--force`. |
| `Error: Missing field 'X' in an input file. Check that file for a missing or misspelled name.` | A name the program needs is missing from [phrasebook.json](phrasebook.json) or your own phrasebook, or is misspelled. For `'sample_visitors'`, you ran `make-sample` with a phrasebook that has none. | Compare your file with [Write your own phrasebook](#write-your-own-phrasebook). |
| `Error: Phrase 'reports' has no reply in bn-IN.` | A reply is missing one of the desk's languages. | Add the missing language to that reply's `reply`, or remove the language from `languages`. |
| `Error: Phrase id 'reports' is used twice.` | Two replies have the same `id`. | Give each reply a different `id`. |
| `Error: fallback_language 'en-IN' must be one of the phrasebook's languages.` | `fallback_language` isn't in `languages`. | Set it to one of the codes in `languages`. |
| `Error: 'Lakshmi ' (ta-IN) is not a voice this cookbook uses.` or `Error: 'Harshd' is not a voice this cookbook uses.` | A voice name is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Unknown audio tag(s) ['pause']` | A tag in a reply or sample visitor is misspelled. | Use one of the [13 tags](#add-feelings-with-audio-tags). |
| `Error: The phrasebook has more than 200 keyterms in all; Prisma takes up to 200.` | Too many keyterms across all replies. | Keep only the words visitors really say. |
| `Error: No WAV files in my_visitors. Run make-sample first, or record a visitor.` | The folder has no `.wav` files. | Put your recordings in the folder, as WAV ([how](#use-your-own-visitor-recordings)). |
| `Error: visitor1.wav must be 16-bit mono WAV.` | A recording is in the wrong format. | Convert it with ffmpeg ([how](#use-your-own-visitor-recordings)). |
| `Error: visitor1.wav is not a WAV file this program can read. Convert it first: ...` | A recording isn't a real WAV file, for example an MP3 or M4A renamed to `.wav`. | Convert it with ffmpeg ([how](#use-your-own-visitor-recordings)). |
| `Error: visitor1.wav is 45 s; one request takes up to 30 s. Trim it to the question.` | The recording is too long. | Cut it to just the visitor's question. |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The Evon lines are missing from `.env`. | Copy the `LLM_` lines from [.env.example](.env.example) into `.env`, or add `--no-llm`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points to another AI provider, which needs its own key. | Put that provider's key after `LLM_API_KEY=`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Timbre API returned 401` or `403`, or `Prisma returned 401` ... `Check GNANI_API_KEY.` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Evon returned 403. Your key needs LLM access.` | Your key can't use Evon. | Ask Gnani to turn on LLM access, or add `--no-llm`. |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Retrying (1 of 3): ...` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `!! Prisma returned 429 on all 4 tries.` or `!! Evon is busy ... on all 4 tries.` | The service stayed busy, so this visitor was handed to staff. | Go to that visitor. If it keeps happening, wait a minute before the next one. |
| `!! Could not reach Prisma: ...` or `Could not reach the Timbre API` | Your computer can't reach Gnani. | Check your internet connection and try again. |
| `!! Prisma returned 500 ...`, `!! Evon did not reply with JSON` or another line starting `!!` | Gnani couldn't be used for this one visitor, so they heard "please wait" and were handed to staff. The next visitors are still answered. | Go to that visitor. If the desk page shows a red row, go at once: their words may be an emergency. |
| `Error: 1 of 4 visitors could not be answered and were handed to staff. ...` | One or more visitors had a `!!` line. Every visitor, answered or not, is in `desk.html`, `desk_log.csv` and `visits.json`. | Look at the `status` column of `desk_log.csv` to see who they are. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. Or add `--no-llm`. |
| `check: no phrase fits` | No reply answers what the visitor asked, so they heard "please wait". | If the question comes up often, add a reply for it. |
| `check: unsure, maybe reports` | Evon thought a reply might fit but wasn't sure, so the visitor heard "please wait". | Staff can play the suggested reply from the desk page. |
| `check: no keyterm matched` (`--no-llm`) | None of the replies' keyterms were heard. In the free test this is expected for every visitor. | Add the words visitors use to `keyterms`, or use Evon. |
| `check: spoke te-IN, not in phrasebook` | The visitor spoke a language the desk has no replies in, so they heard the fallback language. | Add that language to `languages` and every reply ([how](#which-languages-does-this-work-with)). |
| `check: nothing heard` | Prisma heard no words in the recording. | Listen to it; it may be silent or too quiet. |
| `ALERT: emergency, CALL A NURSE NOW` | The visitor described an emergency. The reply played at once, and the row is red on the desk page. **The program has not called anyone.** | Call a nurse, and go to the visitor. |
| `ALERT: emergency, CALL A NURSE NOW (spoke te-IN, not in phrasebook)` | The same, but the visitor heard the reply in the fallback language and may not have understood it. | Call a nurse, and show the visitor the way yourself. |
| `ALERT: maybe an emergency, GO TO THE VISITOR NOW` | It sounded like an emergency but wasn't clear, so the visitor only heard "please wait". | Go to the visitor at once. |
| A reply sounds wrong, or reads words like English | The reply is typed in English letters, or is under the wrong language code. | Write each reply in its own script, under the matching code. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  A[phrasebook.json<br/>approved replies] --> B[Timbre 3: every reply<br/>in every language, once]
  V[visitor speaks] --> C[Prisma indic-auto:<br/>words + language]
  C --> D[Evon: which phrase?<br/>English gloss for staff]
  D --> E{match and sure?}
  E -- yes --> F[play that reply<br/>in their language]
  E -- no --> G[play 'please wait,<br/>calling someone' + flag staff]
  B --> F
  B --> G
  F --> H[desk.html + desk_log.csv]
  G --> H
```

Reading it:

1. **phrasebook.json** holds the replies your staff approved, in every language.
2. **Timbre 3: every reply in every language, once.** Before any visitor, each reply is spoken and saved as a clip. Nothing is made while a visitor waits.
3. **Visitor speaks.** Their recording is the input.
4. **Prisma indic-auto.** Prisma writes down the words and names the language. `indic-auto` means "work out which Indian language this is".
5. **Evon: which phrase? English gloss for staff.** Evon picks which approved reply answers the question, says whether it is sure, and writes the visitor's words in English (a "gloss").
6. **Match and sure?** The program decides which way to go.
7. **Play that reply in their language.** If Evon found a reply and is sure, that clip plays.
8. **Play "please wait, calling someone" and flag staff.** If not, the visitor hears the "please wait" reply, and the visit is marked for a person. A wrong direction in a hospital is worse than a short wait.
9. **desk.html and desk_log.csv.** Every visit is shown on the desk page and added to the log as soon as the visitor has been answered, so a problem with a later visitor can't lose it.

## For developers: how the code works

Everything is in one file, [front_desk_phrasebook.py](front_desk_phrasebook.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake: Timbre requests get a beep as long as the line, Prisma requests get a fixed Hindi transcript. Runs `front_desk_phrasebook.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. Evon is not faked, so use `--no-llm` with it. |
| `load_phrasebook()`, `replies()` | Check every voice, language, id, tag and keyterm before anything is sent, and list every reply the desk can say. |
| `build_clips()`, `write_desk_page()` | Make new or changed reply clips only, and fill [desk_template.html](desk_template.html) into `out/desk.html`. |
| `make_sample()` | The `make-sample` command: voice the sample visitors. |
| `transcribe()`, `pick_language()` | Send one visitor to Prisma with `indic-auto`, and choose the reply language (Prisma's code first, then the script of the words). |
| `SYSTEM`, `ask_evon()`, `match_evon()` | Ask Evon which reply fits, and fall back to "please wait" when it says none or isn't sure. |
| `match_keyterms()` | The `--no-llm` matcher: the reply whose keyterms appear most. |
| `play()` | Plays a clip and waits for it to finish: `winsound` on Windows, `afplay` on Mac, `aplay` on Linux. Prints a note if no player is found, and plays nothing in a dry run. |
| `listen()`, `main()` | The `listen` command, and the command line. |

### Step 1: Write the phrasebook

`phrasebook.json` is the front desk of a fictional hospital in Bengaluru. Each entry says what the visitor means (in English, for Evon), what the desk replies (in English, for staff), and the reply in every language the desk supports (see [Write your own phrasebook](#write-your-own-phrasebook) for an example).

The sample has four entries (registration, a patient's ward, reports, emergency) and a `no_match` reply: "Please wait a minute. Someone who speaks your language is being called." `languages` gives each language a name and a Timbre 3 voice (Shivani for Hindi, Lakshmi for Tamil, Vasudha for Bengali). `fallback_language` is used when a visitor speaks a language you have no clips for.

The script refuses to start if any entry is missing a language, so a visitor never gets silence. Have a native speaker approve every reply before it goes on the desk. These are directions in a hospital, and the words should be checked by a person once, not generated per visitor.

### Step 2: Render every reply once

`build` voices every reply in every language (15 clips for the sample) into `out/clips/`, named `<phrase>.<language>.wav`, and records the text and voice of each in `out/clips/manifest.json`. On the next run only replies with new words or a new voice are sent, so fixing one Tamil sentence costs one Tamil sentence. `listen` runs the same step first, so you can skip `build` if you like.

It also writes `out/desk.html`, a page for the desk tablet: one row per reply, one player per language, with the text under each. Staff can tap a reply themselves, for example to say "please wait" in Bengali before the visitor has finished. The page is drawn from `desk_template.html` and works offline, straight from the folder.

### Step 3: Make test visitors with Timbre 3

You need recordings to test with, and you shouldn't use a real patient's voice. `make-sample` voices four visitors from `sample_visitors` in the phrasebook, each in a different Timbre 3 voice from the desk's. Three ask something the phrasebook covers, in Tamil, Bengali and Hindi. The fourth asks where to park, which it doesn't, to show the hand-off to staff.

### Step 4: Hear the visitor and their language

Each clip goes to Prisma in one REST request with `language_code: indic-auto`, so you don't tell it the language; it tells you, in `detected_language_code`:

```python
form = {
    "model": STT_MODEL,
    "language_code": "indic-auto",  # the visitor could speak anything; Prisma tells us what it was
    "format": "transcribe",
    "topic": book["topic"],  # a desk conversation: wards, reports, counters
    "keyterms": json.dumps([t for p in book["phrases"] for t in p.get("keyterms", [])], ensure_ascii=False),
}
```

The `topic` and the phrasebook's `keyterms` (ward, report, X-ray, token, in each script) help Prisma with the words that matter at this desk. If Prisma's reply has no language code, the script counts which Indian script the transcript is written in instead. If the visitor spoke a language you have no clips for, the reply comes in the fallback language and the visit is flagged for staff.

### Step 5: Match the question with Evon

Evon gets the transcript and the list of entries (id and `visitor_means`) and replies with JSON: the phrase id or `none`, a `sure` flag, and `heard_en`, the visitor's own words in English. Evon never writes what the desk says. It only picks which approved reply to play:

```python
if phrase not in {p["id"] for p in book["phrases"]}:  # "none", or an id Evon made up
    return NO_MATCH, heard_en, "check: no phrase fits"
if reply.get("sure") is not True:
    return NO_MATCH, heard_en, f"check: unsure, maybe {phrase}"
```

If Evon isn't sure, the visitor hears the `no_match` reply and staff see what Evon thought it might be. A wrong direction in a hospital is worse than a short wait. An `emergency` match still plays at once, and is marked `ALERT` and in red on the desk page, even if Evon isn't sure or the visitor's language isn't in the phrasebook. The program calls nobody: the status tells staff to.

`--no-llm` matches by keyterms instead: free and offline, but cruder, and without the English gloss. It only knows the words in `keyterms`, so **it can miss an emergency** ("मेरी माँ गिर गई हैं"), and it raises the alert for "इमरजेंसी नहीं है" too. Add the words your visitors use, and keep a person near the desk.

### Step 6: Answer, log and show staff

For each visitor the script picks `<phrase>.<language>.wav`, plays it with `--play`, and records the visit. You get:

- `out/desk.html`: the tap-to-play phrasebook, plus this session's visitors (time, language, what they asked in English, the phrase played, and the status, with "check" rows in yellow).
- `out/desk_log.csv`: one row per visitor, appended across sessions, for the desk supervisor. Rows the phrasebook couldn't answer show which phrases to add next. A new log starts with a UTF-8 byte-order mark, so Excel opens it directly; a log made by an older version keeps its old start, so delete it once.
- `out/visits.json`: the same, for your app.
- `out/conversation.wav`: each visitor followed by the desk's reply, for demos and checking by ear. It is only written when at least one visitor was recorded at 24 kHz, and the final `Saved` line only names it then.

`--play` uses `winsound.PlaySound` on Windows (built into Python), and otherwise looks for `afplay` (macOS) and then `aplay` (Linux, Raspberry Pi). Each call blocks until the reply has finished. If no player is found, it prints a one-line note and carries on. Under `dry_run.py` nothing is played.

### Command-line options

[front_desk_phrasebook.py](front_desk_phrasebook.py) has three commands. `listen` options:

| Option | Default | Meaning |
|---|---|---|
| `--phrasebook` | `phrasebook.json` | The phrasebook |
| `--audio` | `sample_visitors` | A visitor's WAV, or a folder of them (16-bit mono, up to 30 s each) |
| `--out` | `out` | Where to save the clips, desk page, log and conversation |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` matches by keyterms instead of Evon (free, cruder, no English gloss) |
| `--play` | off | Play each reply on this computer's speaker, waiting for it to finish (Windows, Mac and Linux) |

`build` options:

| Option | Default | Meaning |
|---|---|---|
| `--phrasebook` | `phrasebook.json` | The phrasebook |
| `--out` | `out` | Where to save the clips and desk page |

`make-sample` options:

| Option | Default | Meaning |
|---|---|---|
| `--phrasebook` | `phrasebook.json` | Where the sample visitors' words and voices come from |
| `--out` | `sample_visitors` | Where to save the visitor recordings. If `sample_visitors` is already there, the program stops instead of replacing it, so pass a new folder |
| `--force` | off | Replace the sample that comes with this cookbook |

Defaults are found next to the script, so it runs from any folder.

## Privacy

A hospital desk hears patients' names and conditions. Keep `out/` and the recordings on the desk computer, delete visitor recordings once the day's log is checked, and put up a sign saying that questions at the desk are recorded to answer them in your language. The sample visitors here are made up and voiced by Timbre 3.

## Cost

You pay for three things:

- **Timbre 3: once per phrasebook.** The sample's 15 reply clips cost 1,105 characters (about ₹2), once, and every visitor after that costs nothing on the Timbre side. A 30-phrase book in four languages is about 7,500 characters (about ₹13.50), once. `make-sample` used 167 characters (about ₹0.30), and you don't need it at a real desk.
- **Prisma: the audio of each visitor.** The four sample visitors were 11.0 seconds in all, about 3 seconds each. At ₹20 per hour of audio, that is about ₹0.06 for the four visitors.
- **Evon: one short request per visitor.** The sample used 4 requests and about 1,300 tokens (small pieces of words), about 320 per visitor, which is well under ₹0.10. It grows a little with the number of replies in the phrasebook. `--no-llm` skips Evon.

The rates this cookbook uses:

| Service | What it does | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Text to speech | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| **Prisma REST** (`prisma-v3.0`) | Speech to text from a file | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Evon** (`evon-v3.5`) | AI writing | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

[Step 4](#step-4-test-it-for-free) is free, and tells you how many characters and seconds a real run would use.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 24 Nov 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, Python 3.14. Tested on recorded visitor clips, not on a live desk microphone.

## Next steps

Other Timbre cookbooks that build on this one:

- **Discharge instructions in the patient's language**, to send a patient home with approved instructions as audio and a printed sheet
- **Railway and bus station announcements**, to announce the same message in several languages on a PA system
- **Clinic appointment booking by phone**, to let patients book, move and cancel appointments by phone, with Evon calling calendar tools

<details>
<summary><strong>Full script</strong> (the whole of front_desk_phrasebook.py, for reading on the web)</summary>

```python front_desk_phrasebook.py
"""A speaking phrasebook for a front desk: Prisma hears the visitor's language, Evon matches their question, Timbre answers.

Render every reply once, in every language, plus a desk page staff can tap:
    python3 front_desk_phrasebook.py build --phrasebook phrasebook.json --out out
Make the sample visitors (Timbre 3 voices four visitors asking at the desk):
    python3 front_desk_phrasebook.py make-sample --out sample_visitors
Listen to visitors and answer each one in their own language:
    python3 front_desk_phrasebook.py listen --audio sample_visitors --out out
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import time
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

RATE = 24000  # a desk tablet or kiosk speaker; replies and sample visitors share it so they join cleanly
AUDIO = AudioConfig(sample_rate=RATE)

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


NO_MATCH = "no_match"


def load_phrasebook(path: Path) -> dict:
    """Read the phrasebook and check every reply before anything is sent."""
    book = json.loads(path.read_text(encoding="utf-8"))
    languages = book["languages"]
    for code, lang in languages.items():
        if lang["voice"] not in VOICES:
            raise ValueError(f"'{lang['voice']}' ({code}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if book["fallback_language"] not in languages:
        raise ValueError(f"fallback_language {book['fallback_language']!r} must be one of the phrasebook's languages.")
    ids = set()
    for entry in book["phrases"] + [dict(book["no_match"], id=NO_MATCH)]:
        if entry["id"] in ids:
            raise ValueError(f"Phrase id {entry['id']!r} is used twice.")
        ids.add(entry["id"])
        missing = [code for code in languages if not entry["reply"].get(code, "").strip()]
        if missing:  # a visitor must never get silence because one translation is missing
            raise ValueError(f"Phrase {entry['id']!r} has no reply in {', '.join(missing)}.")
        for text in entry["reply"].values():
            check_tags(text)
    if sum(len(p.get("keyterms", [])) for p in book["phrases"]) > 200:
        raise ValueError("The phrasebook has more than 200 keyterms in all; Prisma takes up to 200.")
    return book


def replies(book: dict):
    """Every (phrase id, language, text) the desk can say, the no-match reply included."""
    for entry in book["phrases"] + [dict(book["no_match"], id=NO_MATCH)]:
        for code in book["languages"]:
            yield entry["id"], code, entry["reply"][code]


def clip_name(phrase_id: str, code: str) -> str:
    return f"{phrase_id}.{code}.wav"


def read_wav(path: Path) -> tuple[int, bytes]:
    try:
        w = wave.open(str(path))
    except (wave.Error, EOFError):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it first: "
                         "ffmpeg -i in.m4a -ac 1 -ar 24000 out.wav") from None
    with w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        return w.getframerate(), w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes, rate: int = RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def seconds_of(path: Path) -> float:
    rate, pcm = read_wav(path)
    return len(pcm) / 2 / rate


# ---------------------------------------------------------------------------
# build: every reply in every language, rendered once (Timbre 3), and the desk page
# ---------------------------------------------------------------------------

def build_clips(book: dict, out: Path, client: TimbreClient) -> int:
    """Render new or changed replies only, so editing one phrase costs one phrase."""
    clips = out / "clips"
    manifest_path = clips / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    billable, rendered = 0, 0
    for phrase_id, code, text in replies(book):
        name = clip_name(phrase_id, code)
        entry = {"text": text, "voice": book["languages"][code]["voice"]}  # a new voice needs a new clip too
        if manifest.get(name) == entry and (clips / name).exists():
            continue
        client.synthesize(text, voice=entry["voice"], model=MODEL, language=code,
                          audio_config=AUDIO, output_file=clips / name)
        manifest[name] = entry
        billable += len(text)
        rendered += 1
        print(f"  {phrase_id:<10} {code:<6} {seconds_of(clips / name):4.1f}s  {text}")
    clips.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total = sum(1 for _ in replies(book))
    print(f"Reply clips: {rendered} rendered, {total - rendered} already up to date, in {clips}")
    return billable


def write_desk_page(book: dict, out: Path, visits: list[dict]) -> Path:
    """One page for the desk tablet: tap a phrase to play it in any language, and see who asked what.

    desk_template.html draws the page from this JSON, so the page works offline from out/ with no server.
    """
    data = {
        "desk": book["desk"],
        "languages": {code: lang["name"] for code, lang in book["languages"].items()},
        "phrases": [{"id": entry["id"], "reply_en": entry["reply_en"],
                     "clips": {c: clip_name(entry["id"], c) for c in book["languages"]},
                     "text": {c: TAG_RE.sub("", entry["reply"][c]).strip() for c in book["languages"]}}
                    for entry in book["phrases"] + [dict(book["no_match"], id=NO_MATCH)]],
        "visits": visits,
    }
    # Escape "<" so no transcript can close the script element the data sits in.
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    page = (HERE / "desk_template.html").read_text(encoding="utf-8").replace("/*DATA*/null", blob)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "desk.html"
    path.write_text(page, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# make-sample: four visitors at the desk, voiced by Timbre 3
# ---------------------------------------------------------------------------

def make_sample(book: dict, out: Path) -> None:
    visitors = book["sample_visitors"]
    for v in visitors:
        check_tags(v["text"])
        if v["voice"] not in VOICES:
            raise ValueError(f"'{v['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    client, billable = TimbreClient(), 0
    for v in visitors:
        client.synthesize(v["text"], voice=v["voice"], model=MODEL, language=v["language"],
                          audio_config=AUDIO, output_file=out / v["file"])
        billable += len(v["text"])
        print(f"  {v['file']:<16} {seconds_of(out / v['file']):4.1f}s  {v['text']}")
    print(f"Saved {len(visitors)} visitor clips to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# listen, part 1: Prisma hears the visitor and says which language they spoke
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"

# Unicode blocks of Indian scripts. Used only when Prisma doesn't return a language code.
SCRIPTS = [(0x0900, 0x097F, "hi-IN"), (0x0980, 0x09FF, "bn-IN"), (0x0A00, 0x0A7F, "pa-IN"),
           (0x0A80, 0x0AFF, "gu-IN"), (0x0B00, 0x0B7F, "or-IN"), (0x0B80, 0x0BFF, "ta-IN"),
           (0x0C00, 0x0C7F, "te-IN"), (0x0C80, 0x0CFF, "kn-IN"), (0x0D00, 0x0D7F, "ml-IN")]


class KeyProblem(ValueError):
    """The key was refused. Every visitor would fail the same way, so the program stops instead of carrying on."""


def check_recording(path: Path) -> None:
    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. Trim it to the question.")


def transcribe(path: Path, book: dict, key: str) -> tuple[str, str]:
    """One REST request (clips up to 30 s). indic-auto detects the language for you."""
    import requests

    form = {
        "model": STT_MODEL,
        "language_code": "indic-auto",  # the visitor could speak anything; Prisma tells us what it was
        "format": "transcribe",
        "topic": book["topic"],  # a desk conversation: wards, reports, counters
        "keyterms": json.dumps([t for p in book["phrases"] for t in p.get("keyterms", [])], ensure_ascii=False),
    }
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=form, timeout=60)
            except requests.RequestException as err:
                raise ValueError(f"Could not reach Prisma: {err.__class__.__name__}") from None
        if response.status_code == 200:
            reply = response.json()
            return reply.get("transcript", "").strip(), reply.get("detected_language_code") or ""
        if response.status_code != 429 and response.status_code < 500:
            if response.status_code in (401, 403):
                raise KeyProblem(f"Prisma returned {response.status_code}: {response.text[:200]} Check GNANI_API_KEY.")
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}")
        if attempt == TRIES:
            raise ValueError(f"Prisma returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


def pick_language(detected: str, transcript: str, book: dict) -> tuple[str, str]:
    """Return (language to reply in, problem). Prisma's code first, then the script the words came back in."""
    spoken = detected.split(",")[0].strip()
    if not re.fullmatch(r"[a-z]{2}-IN", spoken):
        counts: dict[str, int] = {}
        for ch in transcript:
            for lo, hi, code in SCRIPTS:
                if lo <= ord(ch) <= hi:
                    counts[code] = counts.get(code, 0) + 1
        spoken = max(counts, key=counts.get) if counts else ""
    if spoken in book["languages"]:
        return spoken, ""
    # A language the desk has no clips for: answer in the fallback and ask staff to step in.
    return book["fallback_language"], f"check: spoke {spoken or 'unknown'}, not in phrasebook"


# ---------------------------------------------------------------------------
# listen, part 2: Evon matches what they asked to one phrase (or to none)
# ---------------------------------------------------------------------------

EVON_TRIES = 4
SYSTEM = (
    "You help at a hospital front desk. The user message is a speech transcript of a visitor, in an Indian "
    "language. Pick the one phrasebook entry that answers what the visitor wants. Entries (id: what the "
    "visitor means):\n{entries}\n"
    'If no entry fits, or the visitor wants something else, use "none". Set "sure" to false if you are '
    "guessing: a wrong direction in a hospital is worse than asking a person. "
    '"heard_en" is a translation of the visitor\'s own words into English, with any names, numbers or '
    "details they gave, so staff who don't speak the language know exactly what was asked. Never copy the "
    "entry's text into it. "
    'Reply with JSON only: {{"phrase": "the id, or none", "heard_en": "...", "sure": true}}'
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

    for attempt in range(1, EVON_TRIES + 1):
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.0,
                **thinking_off(),  # Evon thinks by default; one short match doesn't need it
                response_format={"type": "json_object"},
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:  # one request at a time per key, so a short wait usually works
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            problem = KeyProblem if err.status_code in (401, 403) else ValueError
            raise problem(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    reply = response.choices[0].message.content or ""
    start = reply.find("{")
    try:
        parsed, _ = json.JSONDecoder().raw_decode(reply, max(start, 0))
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None
    return parsed if isinstance(parsed, dict) else {}


def match_evon(book: dict, transcript: str, llm, usage: dict) -> tuple[str, str, str]:
    """Return (phrase id or no_match, English gloss for staff, problem)."""
    entries = "\n".join(f"- {p['id']}: {p['visitor_means']}" for p in book["phrases"])
    reply = ask_evon(llm, usage, SYSTEM.format(entries=entries), transcript)
    phrase, heard_en = str(reply.get("phrase") or "none"), str(reply.get("heard_en") or "").strip()
    if phrase not in {p["id"] for p in book["phrases"]}:  # "none", or an id Evon made up
        return NO_MATCH, heard_en, "check: no phrase fits"
    if reply.get("sure") is not True:
        return NO_MATCH, heard_en, f"check: unsure, maybe {phrase}"
    return phrase, heard_en, ""


def match_keyterms(book: dict, transcript: str) -> tuple[str, str, str]:
    """--no-llm: the phrase whose keyterms appear most in what was heard. Cruder, but free and offline."""
    heard = transcript.lower()
    hits = {p["id"]: sum(t.lower() in heard for t in p.get("keyterms", [])) for p in book["phrases"]}
    best = max(hits, key=hits.get, default=None)
    if hits.get("emergency") and best != "emergency":  # words from both: never let the other reply hide an emergency
        return NO_MATCH, "", "check: unsure, maybe emergency"
    if not best or hits[best] == 0 or list(hits.values()).count(hits[best]) > 1:
        return NO_MATCH, "", "check: no keyterm matched"
    return best, "", ""


# ---------------------------------------------------------------------------
# listen, part 3: answer, log and play
# ---------------------------------------------------------------------------

def status_of(phrase: str, match_problem: str, language_problem: str) -> str:
    """What the desk log and page say. An emergency comes before every other problem.

    This program can't call anyone, so the words tell the staff what to do."""
    if phrase == "emergency":
        alert = "ALERT: emergency, CALL A NURSE NOW"
    elif "maybe emergency" in match_problem:  # not sure, so the visitor only heard "please wait"
        alert = "ALERT: maybe an emergency, GO TO THE VISITOR NOW"
    else:
        return language_problem or match_problem or "ok"
    return alert + (f" ({language_problem.removeprefix('check: ')})" if language_problem else "")


def without_evon(book: dict, transcript: str) -> tuple[str, str, str]:
    """Evon failed for this visitor: hand them to staff, and say so loudly if their words sound like an emergency."""
    emergency = any(p["id"] == "emergency" and any(t.lower() in transcript.lower() for t in p.get("keyterms", []))
                    for p in book["phrases"])
    return NO_MATCH, "", "check: Evon failed, maybe emergency" if emergency else "check: Evon failed, ask the visitor"


LOG_COLUMNS = ["date", "time", "file", "language", "detected", "transcript", "heard_en", "phrase", "status", "reply"]


def save_visit(book: dict, out: Path, visits: list[dict]) -> Path:
    """Save after every visitor, so a later failure never loses who was here. desk_log.csv keeps every session's visitors."""
    (out / "visits.json").write_text(json.dumps(visits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    page = write_desk_page(book, out, visits)
    with (out / "desk_log.csv").open("a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=LOG_COLUMNS, extrasaction="ignore").writerow(
            {"date": dt.date.today().isoformat(), **visits[-1]})
    return page


def play(path: Path) -> None:
    if os.getenv("TIMBRE_DRY_RUN"):
        return  # dry-run audio is a placeholder tone
    if sys.platform == "win32":
        import winsound  # built into Python on Windows; plays WAV files and waits until done

        winsound.PlaySound(str(path), winsound.SND_FILENAME)
        return
    player = shutil.which("afplay") or shutil.which("aplay")  # macOS, or Linux / Raspberry Pi
    if player:
        subprocess.run([player, str(path)], check=False)
    else:
        print(f"  (no audio player found, so {path.name} was not played; install aplay or open the file yourself)")


def listen(book_path: Path, audio: Path, out: Path, use_llm: bool, do_play: bool) -> None:
    book = load_phrasebook(book_path)
    files = sorted(audio.glob("*.wav")) if audio.is_dir() else [audio]
    if not files:
        raise ValueError(f"No WAV files in {audio}. Run make-sample first, or record a visitor.")
    for path in files:  # every file is opened before the first paid request
        check_recording(path)
    llm, usage = None, {"calls": 0, "tokens": 0}
    if use_llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm_key = llm_api_key()
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)

    client = TimbreClient()
    billable = build_clips(book, out, client)  # replies are pre-rendered: a visitor never waits on Timbre
    replies_by_id = {p["id"]: p for p in book["phrases"]} | {NO_MATCH: book["no_match"]}
    visits, seconds, conversation, failed = [], 0.0, b"", 0
    if not (log_path := out / "desk_log.csv").exists():
        with log_path.open("w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Indian scripts
            csv.writer(f).writerow(LOG_COLUMNS)
    else:
        log_path.open("a").close()  # if the log is locked, stop here, before any visitor is heard
    gap = bytes(int(0.6 * RATE) * 2)
    print(f"Listening to {len(files)} visitors with {STT_MODEL} (indic-auto):")
    for path in files:
        transcript, detected, trouble = "", "", ""
        try:
            transcript, detected = transcribe(path, book, client.api_key)
            seconds += seconds_of(path)
        except KeyProblem:
            raise
        except ValueError as err:  # this visitor goes to staff, and the next one is still heard
            trouble = str(err)
        code, problem = pick_language(detected, transcript, book) if not trouble else (book["fallback_language"], "")
        if trouble:
            phrase, heard_en, match_problem = NO_MATCH, "", "check: Prisma failed, ask the visitor"
        elif not transcript:
            phrase, heard_en, match_problem = NO_MATCH, "", "check: nothing heard"
        elif llm is not None:
            try:
                phrase, heard_en, match_problem = match_evon(book, transcript, llm, usage)
            except KeyProblem:
                raise
            except ValueError as err:
                trouble = str(err)
                phrase, heard_en, match_problem = without_evon(book, transcript)
        else:
            phrase, heard_en, match_problem = match_keyterms(book, transcript)
        status = status_of(phrase, match_problem, problem)
        clip = clip_name(phrase, code)
        visits.append({
            "time": dt.datetime.now().strftime("%H:%M:%S"), "file": path.name, "language": code,
            "language_name": book["languages"][code]["name"], "detected": detected, "transcript": transcript,
            "heard_en": heard_en, "phrase": phrase, "reply": replies_by_id[phrase]["reply"][code],
            "reply_en": replies_by_id[phrase]["reply_en"], "clip": clip, "status": status,
        })
        page = save_visit(book, out, visits)
        print(f"  {path.name:<16} {detected or '?':<6} {transcript}")
        if trouble:
            failed += 1
            print(f"  {'':<16} !! {trouble}")
        print(f"  {'':<16} -> {phrase:<10} {code:<6} {status:<6} | {heard_en}")
        if status.startswith("ALERT"):
            print(f"\a  !!!!!!!!!!!!!!!! {status}")  # \a: a beep, where the terminal allows it
        if do_play:
            play(out / "clips" / clip)
        rate, pcm = read_wav(path)
        if rate == RATE:  # visitor, then the desk's reply: one file to hear the whole exchange
            conversation += pcm + gap + read_wav(out / "clips" / clip)[1] + gap + gap

    if conversation:
        write_wav(out / "conversation.wav", conversation)
    answered = sum(v["status"] == "ok" for v in visits)
    saved = "desk_log.csv, visits.json and conversation.wav" if conversation else "desk_log.csv and visits.json"
    print(f"Saved {page.name}, {saved} to {out}. "
          f"{answered}/{len(visits)} answered from the phrasebook, the rest handed to staff. "
          f"Billable characters: {billable}. Audio sent to Prisma: {seconds:.1f} s. "
          f"Evon: {usage['calls']} calls, {usage['tokens']} tokens")
    if failed:
        raise ValueError(f"{failed} of {len(visits)} visitors could not be answered and were handed to staff. "
                         f"Everything is saved in {out}: the status column of desk_log.csv shows who they are.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    b = sub.add_parser("build", help="render every reply in every language, and the desk page")
    b.add_argument("--phrasebook", type=Path, default=HERE / "phrasebook.json")
    b.add_argument("--out", type=Path, default=HERE / "out")
    m = sub.add_parser("make-sample", help="voice the sample visitors with Timbre 3")
    m.add_argument("--phrasebook", type=Path, default=HERE / "phrasebook.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_visitors")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    li = sub.add_parser("listen", help="hear each visitor and answer in their language")
    li.add_argument("--phrasebook", type=Path, default=HERE / "phrasebook.json")
    li.add_argument("--audio", type=Path, default=HERE / "sample_visitors",
                    help="a visitor's WAV, or a folder of them (16-bit mono, up to 30 s each)")
    li.add_argument("--out", type=Path, default=HERE / "out")
    li.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                    help="--no-llm matches by keyterms instead of Evon (free, cruder, no English gloss)")
    li.add_argument("--play", action="store_true", help="play each reply on this computer's speaker")
    args = parser.parse_args()

    if args.mode == "build":
        book = load_phrasebook(args.phrasebook)
        billable = build_clips(book, args.out, TimbreClient())
        page = write_desk_page(book, args.out, [])
        print(f"Saved {page}. Billable characters: {billable}")
    elif args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_visitors", args.force)
        make_sample(load_phrasebook(args.phrasebook), args.out)
    else:
        listen(args.phrasebook, args.audio, args.out, args.llm, args.play)


if __name__ == "__main__":
    run(main)
```

</details>
