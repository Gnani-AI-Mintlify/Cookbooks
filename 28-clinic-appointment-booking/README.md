# Clinic appointment booking by phone

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Let patients book, move and cancel clinic appointments by phone, in Hindi, Tamil or Bengali, with a voice that answers and keeps the calendar up to date.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 48 seconds: a Hindi caller asks for a 10 am slot that is taken, picks 10:30 from the two times offered and gets a confirmation, then a Bengali caller cancels an appointment.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | Under ₹4 to answer the four sample calls |
| **Difficulty** | Intermediate. No coding, but there are several settings files and three Gnani services working together. |
| **Language of the sample** | Hindi, Tamil and Bengali, each written in its own script. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A Gnani key with **LLM access**, so it can use Evon ([why](#2-a-gnani-api-key)). The free test and `--no-llm` work without it. |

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

A small clinic loses patients to a busy phone line at 9 am. This program **takes the routine calls (book, move, cancel) and hands anything medical to a person.**

**You give it:**

| What | What's in it | Example |
|---|---|---|
| **The clinic's details** ([clinic.json](clinic.json)) | Its doctors, their hours and days off, the languages it answers in, and the sentences it says after a change. | Dr Anita Mehta, General physician, Mon to Sat 9:00 to 13:00 |
| **The calendar** ([calendar.json](calendar.json)) | The appointments already booked. | `A-1042`: Dr Rao, 26 Nov, 17:00, மீனா சுந்தரம் |
| **Recorded calls** | What each caller said, one short audio file per thing they said. Four sample calls are included. | `sample_calls/hi_new_booking/turn_1.wav` |

**For each thing a caller says:**

| Step | Who does it | What happens |
|---|---|---|
| 1. Listen | **Prisma** (Gnani's speech-to-text) | Writes down what they said and notices **which language** they spoke. |
| 2. Decide | **Evon** (Gnani's AI writing model) | Works out what the caller wants and what to say back. |
| 3. Check the calendar | **Evon asks, the program does it** | Evon can't touch the calendar directly. Instead it is given six **tools**: small, safe actions it is allowed to ask for, like "find free slots for Dr Mehta tomorrow" or "cancel appointment A-1048". This is called **function calling**. The program carries out each request and checks every rule itself: the slot must exist and be free, the doctor must be in, and **a caller can only change their own bookings**. |
| 4. Answer | **Timbre 3** (Gnani's text-to-speech) | Speaks the reply in the caller's language. |

Once a booking is made, moved or cancelled, the caller hears **a fixed sentence the clinic approved**, filled in from the calendar. The change is saved to disk before that sentence is spoken, so the date and time they hear are always the ones that were saved, even if something fails later in the call.

**You get:**

| You get | What it is |
|---|---|
| **A spoken reply** to every caller turn | One audio file per reply. |
| **The updated calendar** (`out/calendar.json`) | Your original [calendar.json](calendar.json) is never changed. |
| **A list of changes** (`changes.csv`) | One row per booking, move or cancellation, for the front desk. Every run adds rows. Opens in Excel. |
| **A recording of each whole call** | Each caller turn followed by the clinic's reply. |

## Which languages does this work with?

**Why Hindi, Tamil and Bengali?** The sample is a made-up family clinic in Bengaluru, where patients call in many languages. Three languages show the main trick: the caller doesn't pick a language, Prisma works it out and the clinic answers in the same one.

**Why each language in its own script?** The voice reads exactly what you write. When the clinic's sentences are written in Hindi script (देवनागरी), Tamil script and Bengali script, every letter tells the voice exactly how the word should sound. The same words typed in English letters can be read in more than one way, so the voice may guess wrong.

**What was tested:** the four sample calls (two Hindi, one Tamil, one Bengali). Prisma named the language of every caller, and every reply came back in that language. Times are written as digits in the sentences (like `10:30`), and the voice read them correctly in all three languages.

**What you can write in [clinic.json](clinic.json), and what to expect:**

| Language of the clinic's sentences | Example | Code under `languages` | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `{patient} जी, आपका अपॉइंटमेंट ... पक्का हो गया है।` | `hi-IN` | **Recommended.** Tested. |
| **Tamil, in Tamil script** | `{patient}, உங்கள் அப்பாயிண்ட்மென்ட் ... உறுதி செய்யப்பட்டது.` | `ta-IN` | **Recommended.** Tested. |
| **Bengali, in Bengali script** | `{patient}, আপনার অ্যাপয়েন্টমেন্ট ... পাকা হয়ে গেছে।` | `bn-IN` | **Recommended.** Tested. |
| **Another Indian language, in its own script** | Telugu, Kannada, Malayalam, Marathi and so on | `te-IN`, `kn-IN`, `ml-IN`, `mr-IN` ... | **Not tested.** You write its day names, month names, morning/afternoon/evening words, four sentences and every doctor's spoken name. Try a short test call first. |
| **English** | `{patient}, your appointment with {doctor} is confirmed for {date}, {daypart} {time}.` | `en-IN` | **Not tested.** Same as above. Check with a short test call that Prisma names English callers correctly. |
| **Hindi, typed in English letters** | `{patient} ji, aapka appointment pakka ho gaya hai.` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype it in Hindi script (tip below). |

> **Tip: typing in an Indian script without that keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the keyboards built into Windows, Mac or your phone. You type `pakka` in English letters and it turns into `पक्का` as you go. Then **have a native speaker check every sentence.**

**Evon's own replies** (offering times, asking questions) are written by Evon in the caller's language. Only the confirmations and the hand-off are your fixed sentences.

**What if a caller speaks a language the clinic doesn't have?** The program answers in the `fallback_language` (Hindi in the sample).

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [book_appointments.py](book_appointments.py) | **The program itself.** You run this. It has two commands: `answer` (answer the calls) and `make-sample` (make pretend callers). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [clinic.json](clinic.json) | **The clinic:** its doctors, their hours and days off, the languages, the voice for each language, and the sentences it says after a change. | Yes, for your own clinic ([how](#describe-your-clinic)) |
| [calendar.json](calendar.json) | **The appointments already booked.** The program never changes this file: it saves the updated calendar in `out/`. | Yes, with your own appointments ([how](#fill-in-the-calendar)) |
| [sample_calls.json](sample_calls.json) | The four made-up callers: their phone number, language, voice and what they say. | Only to add your own test calls ([how](#add-your-own-test-calls)) |
| `sample_calls/` | **The recordings of those callers**, one folder per call with `turn_1.wav`, `turn_2.wav` and so on. They are Timbre 3 voices, not real patients. | No |
| [sample_evon_turns.json](sample_evon_turns.json) | What Evon decided on a real run of the sample calls, saved so you can replay it for free. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The updated calendar, the list of changes, the replies and the call recordings are saved here. | No |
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

**Your key needs LLM access, so it can use Evon.** If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). Without it, you can still replay the sample calls with `--no-llm` ([Step 8](#step-8-optional-run-it-without-evon)).

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`28-clinic-appointment-booking`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

No quotes and no spaces. The file also has two lines for Evon, `LLM_BASE_URL` and `LLM_MODEL`, already filled in. **Leave them as they are.** Evon uses the same Gnani key, so **leave `LLM_API_KEY` empty.** **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** The `--no-llm` option means Evon isn't asked either: the program replays what Evon decided on a real run, saved in [sample_evon_turns.json](sample_evon_turns.json). Everything else runs for real: the calendar rules, the approved sentences and the saved files.

**4a. Test making the sample callers.** The test recordings go into `out/test_calls`, so the real ones in `sample_calls/` are not touched:

**Windows:**

```powershell
python dry_run.py book_appointments.py make-sample --out out/test_calls
```

**Mac:**

```bash
python3 dry_run.py book_appointments.py make-sample --out out/test_calls
```

**You should see:**

```text
  hi_new_booking       turn 1   6.3s  नमस्ते, मुझे कल सुबह दस बजे डॉक्टर मेहता को दिखाना है। मेरा नाम राकेश कुमार है।
  hi_new_booking       turn 2   2.4s  ठीक है, साढ़े दस बजे कर दीजिए।
  ...
Saved 6 caller turns to out\test_calls. Billable characters: 409
[dry run] 6 request(s), 409 billable characters
```

**4b. Test answering those calls:**

**Windows:**

```powershell
python dry_run.py book_appointments.py answer --audio out/test_calls --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py book_appointments.py answer --audio out/test_calls --no-llm --out out/test
```

| Part of the command | Why it's there |
|---|---|
| `--audio out/test_calls` | Answers the test callers you made in 4a. |
| `--no-llm` | Replays the saved Evon decisions. The free test can only pretend to be Timbre 3 and Prisma, not Evon, so without this the Evon part would be real and would cost a little. |
| `--out out/test` | Keeps the test files apart from your real ones. |

**You should see** each call, ending:

```text
Note: today is set to 2026-11-24 in clinic.json. For a real clinic, set it to "auto".
Call hi_new_booking from +91 98450 11223:
  caller  hi-IN  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
    tool  find_slots(dr_mehta, 2026-11-25) -> ok ['10:30', '11:00', '11:30', '12:00', '12:30']
  clinic  hi-IN   8.9s  कल सुबह दस बजे डॉक्टर मेहता के लिए दो उपलब्ध समय हैं: 10:30 और 11:00 बजे। आप इनमें से कौन सा समय चुनना चाहेंगे?
  ...
  -> handed to staff
Saved calendar.json, changes.csv, calls.json and conversation.wav to out\test. 3 change(s) to the calendar. Billable characters: 773. Audio sent to Prisma: 32.7 s. Evon: 0 calls, 0 tokens
[dry run] 12 request(s), 773 billable characters
```

**The pretend Prisma hears the same placeholder sentence for every caller** (`यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।`, "this is a dry run sample transcript"). That's expected. The calendar still changes correctly, because the saved Evon decisions are replayed. The audio files in `out/test` are just beeps. On a Mac, the folder names show `/` instead of `\`.

### Step 5: Answer the sample calls for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The four sample calls are already recorded in `sample_calls/`, so you can go straight to answering them:

**Windows:**

```powershell
python book_appointments.py answer
```

**Mac:**

```bash
python3 book_appointments.py answer
```

This takes about 90 seconds and costs under ₹4.

**You should see**, for each caller turn:

| Line starts with | What it shows |
|---|---|
| `caller` | The language Prisma heard, and what the caller said. |
| `tool` | Each tool Evon asked for, and its result. |
| `clinic` | What the clinic said back, and how long the reply is. |
| `->` | At the end of each call, what happened: `booked`, `rescheduled`, `cancelled`, `handed to staff`, or `left open: staff should call back` if nothing was settled. |

From a real run:

```text
Note: today is set to 2026-11-24 in clinic.json. For a real clinic, set it to "auto".
Call hi_new_booking from +91 98450 11223:
  caller  hi-IN  नमस्ते, मुझे कल सुबह दस बजे डॉक्टर मेहता को दिखाना है, मेरा नाम राकेश कुमार है।
    tool  find_slots(dr_mehta, 2026-11-25, 10:00) -> ok ['10:30', '11:00', '11:30', '12:00', '12:30']
  clinic  hi-IN  15.1s  नमस्ते राकेश जी, कल बुधवार को डॉक्टर मेहता के लिए सुबह दस बजे कोई स्लॉट उपलब्ध नहीं है। उनके पास सुबह दस बजे के आसपास दो स्लॉट हैं: दस बजकर तीस मिनट और ग्यारह बजे। क्या आप इनमें से कोई एक समय चुनना चाहेंगे?
  caller  hi-IN  ठीक है, 10:30 बजे कर दीजिए।
    tool  book(dr_mehta, 2026-11-25, 10:30, राकेश कुमार) -> ok
  clinic  hi-IN  11.8s  राकेश कुमार जी, आपका अपॉइंटमेंट डॉक्टर अनीता मेहता के साथ बुधवार, 25 नवंबर, सुबह 10:30 बजे पक्का हो गया है। पंद्रह मिनट पहले आ जाइए।
  -> booked
Call ta_reschedule from +91 98860 44556:
  caller  ta-IN  வணக்கம், வியாழக்கிழமை டாக்டர் ராவ் கிட்ட என் அப்பாயிண்ட்மென்ட் இருக்கு, அதை வெள்ளிக்கிழமை சாயங்காலத்துக்கு மாத்த முடியுமா?
    tool  my_appointments() -> ok
    tool  find_slots(dr_rao, 2026-11-27, 17:00) -> ok ['17:30']
  clinic  ta-IN  16.6s  உங்கள் அப்பாயிண்ட்மென்ட் வியாழக்கிழமை 17:00 மணிக்கு உள்ளது. அதை வெள்ளிக்கிழமை சாயங்காலத்துக்கு மாற்ற முடியுமா என்று கேட்டீர்கள். வெள்ளிக்கிழமை 17:30 மணிக்கு ஒரு இடம் காலியாக உள்ளது. இதை மாற்ற விரும்புகிறீர்களா?
  caller  ta-IN  சரி, 5:30 மணிக்கு மாத்திடுங்க.
    tool  reschedule(A-1042, 2026-11-27, 17:30) -> ok
  clinic  ta-IN  12.7s  மீனா சுந்தரம், உங்கள் அப்பாயிண்ட்மென்ட் இப்போது டாக்டர் சுரேஷ் ராவ் அவர்களுடன் வெள்ளிக்கிழமை, 27 நவம்பர், மாலை 5:30 மணிக்கு. பழைய நேரம் ரத்து செய்யப்பட்டது.
  -> rescheduled
Call bn_cancel from +91 98300 77889:
  caller  bn-IN  নমস্কার, শনিবার ডাক্তার রাও এর সঙ্গে আমার যে অ্যাপয়েন্টমেন্টটা আছে সেটা বাতিল করতে চাই।
    tool  my_appointments() -> ok
    tool  cancel(A-1048) -> ok
  clinic  bn-IN  11.8s  সুব্রত দাস, শনিবার, 28 নভেম্বর-এর ডাক্তার সুরেশ রাও-এর সঙ্গে আপনার অ্যাপয়েন্টমেন্ট বাতিল করা হয়েছে। আবার বুক করতে চাইলে যেকোনো সময় ফোন করবেন।
  -> cancelled
Call hi_medical_question from +91 99723 40018:
  caller  hi-IN  मेरे बेटे को कल रात से तेज बुखार है, कौन सी दवा दे दूँ?
    tool  hand_to_staff(Medical emergency: child with high fever) -> ok
  clinic  hi-IN   8.8s  मैं आपको क्लिनिक के स्टाफ से जोड़ रही हूँ, एक मिनट रुकिए। अगर हालत गंभीर है, तो तुरंत 108 पर कॉल कीजिए।
  -> handed to staff
Saved calendar.json, changes.csv, calls.json and conversation.wav to out. 3 change(s) to the calendar. Billable characters: 992. Audio sent to Prisma: 26.2 s. Evon: 16 calls, 29506 tokens
```

**Prisma named the language of every caller, and every reply came back in that language.**

One thing in that run is worth knowing: the Tamil reply says the time as `17:00` and `17:30`, not the way a person would say it. **Evon's wording varies between runs, and now and then it doesn't finish the job.** The program never lets it break a clinic rule, and if a call ends with nothing booked, moved, cancelled or passed on, it is marked `left open: staff should call back`. Check for those at the end of the day.

### Step 6: Look at the results

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **conversation.wav** | All four calls, one after the other: each caller, then the clinic's reply. | Double-click it. |
| **calls/hi_new_booking/conversation.wav** and so on | One whole call each. | Double-click it. |
| **calls/hi_new_booking/reply_1.wav** and so on | Each single reply the clinic spoke. | Double-click it. |
| **changes.csv** | One row per booking, move or cancellation, for the front desk. It is a running list: every run adds its rows at the end. | Double-click to open in Excel, or open it in Google Sheets. Tamil and Bengali names show correctly. |
| **calendar.json** | The updated calendar. | Any text editor. |
| **calendar_20261124-153000.json** and so on | Only there if you ran the program again from another calendar. It is the calendar the earlier run saved, kept under a new name with the date and time. | Any text editor. |
| **calls.json** | Every turn of the last run in detail: what was heard, each tool and its result, Evon's reply and what was spoken. | Any text editor. |
| **evon_turns.json** | What Evon decided this time, in the same form as [sample_evon_turns.json](sample_evon_turns.json). | Any text editor. |

`changes.csv` from the run above:

| saved_at | call | action | appointment | patient | phone | doctor | from | to |
|---|---|---|---|---|---|---|---|---|
| 2026-12-24T02:30:17 | hi_new_booking | booked | A-1050 | राकेश कुमार | +91 98450 11223 | dr_mehta | | 2026-11-25 10:30 |
| 2026-12-24T02:30:26 | ta_reschedule | rescheduled | A-1042 | மீனா சுந்தரம் | +91 98860 44556 | dr_rao | 2026-11-26 17:00 | 2026-11-27 17:30 |
| 2026-12-24T02:30:33 | bn_cancel | cancelled | A-1048 | সুব্রত দাস | +91 98300 77889 | dr_rao | 2026-11-28 11:00 | |

### Step 7 (optional): Make the sample callers again

You only need this if you change [sample_calls.json](sample_calls.json). It has Timbre 3 speak every caller's lines (409 characters, under ₹1). Test it for free first with [Step 4a](#step-4-test-it-for-free).

**7a. Make the recordings.** Save them to a new folder, so the recordings that come with this cookbook in `sample_calls/` stay as they are:

**Windows:**

```powershell
python book_appointments.py make-sample --out out/sample_calls
```

**Mac:**

```bash
python3 book_appointments.py make-sample --out out/sample_calls
```

**You should see** one line per caller turn, like the test in [Step 4a](#step-4-test-it-for-free), ending `Saved 6 caller turns to ... Billable characters: 409`.

If you leave out `--out`, the program stops before it sends anything and says `sample_calls is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**7b. Answer the new recordings:**

**Windows:**

```powershell
python book_appointments.py answer --audio out/sample_calls
```

**Mac:**

```bash
python3 book_appointments.py answer --audio out/sample_calls
```

### Step 8 (optional): Run it without Evon

To hear real replies without paying for Evon, add `--no-llm`. Prisma and Timbre run for real, but Evon's decisions are replayed from [sample_evon_turns.json](sample_evon_turns.json):

**Windows:**

```powershell
python book_appointments.py answer --no-llm
```

**Mac:**

```bash
python3 book_appointments.py answer --no-llm
```

**This only works for the four sample calls**, because only they have saved Evon decisions.

### Step 9 (optional): Carry on from the last run

The program never changes [calendar.json](calendar.json). To start from the calendar a run left behind, point it at the saved one:

**Windows:**

```powershell
python book_appointments.py answer --calendar out/calendar.json
```

**Mac:**

```bash
python3 book_appointments.py answer --calendar out/calendar.json
```

`changes.csv` keeps the rows of every run. `calls.json` and the recordings are replaced by the new run, so add `--out` with a new folder if you want to keep those too.

**If you leave out `--calendar`**, the run starts again from the original [calendar.json](calendar.json). The calendar the last run saved is not lost: it stays in `out/` under a new name, and a `Note:` tells you which.

## Make it your own

> **Save every file as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.** Keep every comma, quote and bracket exactly as in the examples, or the program can't read the file.

### Describe your clinic

Open [clinic.json](clinic.json) in any text editor (Notepad, TextEdit, VS Code). The sample is a made-up family clinic in Bengaluru with two doctors and three languages.

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `clinic` | The clinic's name and area. Evon is told it is this clinic's receptionist. | `"Sanjeevani Family Clinic, Indiranagar, Bengaluru"` |
| `today` | The date the program treats as today, written `YYYY-MM-DD`. The sample fixes it so it gives the same result every time. **For a real clinic, write `"auto"`**: the program then uses the real date and time, and never offers or books a time that has already passed today. With another day's date it can't know the time, so every time that day counts as still to come. | `"2026-11-24"` |
| `utc_offset` | The clinic's time zone, as hours ahead of UTC (world time). It matters when the computer is set to another zone, as many servers are. | `"+05:30"` (all of India) |
| `slot_minutes` | How long each appointment is. `30` means slots at 9:00, 9:30, 10:00 and so on. | `30` |
| `book_ahead_days` | How far ahead callers can book. | `14` (two weeks) |
| `fallback_language` | The language to use when the program can't tell which one the caller spoke. It must be one of the `languages`. | `"hi-IN"` |
| `topic` | One sentence about the calls. It helps Prisma hear the words that matter. | `"Phone call to a clinic reception to book, move or cancel ..."` |
| `keyterms` | Words callers say, like the doctors' names and "appointment", in each language's script. They help Prisma hear them. | `["अपॉइंटमेंट", "डॉक्टर मेहता", "டாக்டர் ராவ்", ...]` |
| `doctors` | Each doctor under a short id ([fields below](#the-fields-of-one-doctor)). | `"dr_mehta": {...}` |
| `languages` | Each language the clinic answers in, under its code ([fields below](#the-fields-of-one-language)). | `"hi-IN": {...}` |

#### The fields of one doctor

| Field | What it means | Rules |
|---|---|---|
| id (the name before the `{`) | A short name for the doctor, used in the calendar. | Like `dr_mehta`. No spaces. |
| `name`, `speciality` | Told to Evon. | Any text. |
| `spoken` | How to say the doctor's name in each language. | **Every language needs one.** |
| `hours` | Working hours per day. | Use the short day names `Mon`, `Tue`, `Wed`, `Thu`, `Fri`, `Sat`, `Sun`, and 24-hour times, like `"Mon": ["09:00", "13:00"]`. Leave a day out if the doctor doesn't work then. |
| `away` | Days off. | A list of dates, like `["2026-11-28"]`. Use `[]` for none. |

#### The fields of one language

| Field | What it means | Rules |
|---|---|---|
| code (the name before the `{`) | The language. | `hi-IN` Hindi, `ta-IN` Tamil, `bn-IN` Bengali. See [Which languages](#which-languages-does-this-work-with). |
| `name` | The language's name in English. | Told to Evon. |
| `voice` | The Timbre 3 voice that speaks the replies. | One of [the 13 voices](#the-13-voices), spelled exactly. |
| `weekdays` | The day names in this language. | **All 7, Monday first.** |
| `months` | The month names in this language. | **All 12, January first.** |
| `dayparts` | The words for `morning`, `afternoon` and `evening`. | So 17:30 is said as "evening 5:30". |
| `say` | The four approved sentences: `booked`, `rescheduled`, `cancelled` and `handoff`. | **All four are needed.** |

#### Example: the Hindi part, explained

The left side is from [clinic.json](clinic.json) (the long sentences are shortened). The right side (after `->`) is an explanation and is **not** part of the file.

```text
"hi-IN": {                                                  -> the language code
  "name": "Hindi",                                          -> told to Evon
  "voice": "Shivani",                                       -> speaks every Hindi reply
  "weekdays": ["सोमवार", "मंगलवार", ..., "रविवार"],              -> 7 day names, Monday first
  "months": ["जनवरी", "फ़रवरी", ..., "दिसंबर"],                  -> 12 month names
  "dayparts": {"morning": "सुबह", "afternoon": "दोपहर", "evening": "शाम"},
                                                            -> said before the time: सुबह 10:30
  "say": {
    "booked": "<slow> {patient} जी, आपका अपॉइंटमेंट {doctor} के साथ {date}, {daypart} {time} बजे पक्का हो गया है। ...",
                                                            -> said after a new booking
    "rescheduled": "<slow> {patient} जी, आपका अपॉइंटमेंट अब ...",  -> said after a move
    "cancelled": "{patient} जी, {date} का आपका अपॉइंटमेंट ...",     -> said after a cancellation
    "handoff": "मैं आपको क्लिनिक के स्टाफ से जोड़ रही हूँ, ..."       -> said when a person must take over
  }
}
```

**The words in curly brackets are filled in from the calendar:**

| Placeholder | Filled in with | Example |
|---|---|---|
| `{patient}` | The patient's name from the booking | `राकेश कुमार` |
| `{doctor}` | The doctor's `spoken` name in this language | `डॉक्टर अनीता मेहता` |
| `{date}` | Weekday, day and month in this language | `बुधवार, 25 नवंबर` |
| `{daypart}` | Morning, afternoon or evening in this language | `सुबह` |
| `{time}` | The time on a 12-hour clock | `10:30` |

Keep them exactly as written. You can add [audio tags](#add-feelings-with-audio-tags) like `<slow>` and `<pauses>`. **Have a native speaker approve every sentence.**

The program refuses to start if a language is missing a sentence, a weekday list or a doctor's spoken name, so a caller never gets silence.

#### A blank template to start from

Copy this into a new file, for example `my_clinic.json`, then replace the details. It has one doctor and one language, so it's quick to check. To add a language, add a block under `languages` **and** a `spoken` name for every doctor.

```json
{
  "clinic": "Your Clinic Name, Area, City",
  "today": "auto",
  "utc_offset": "+05:30",
  "slot_minutes": 15,
  "book_ahead_days": 7,
  "fallback_language": "hi-IN",
  "topic": "Phone call to a clinic reception to book, move or cancel a doctor's appointment",
  "keyterms": ["अपॉइंटमेंट", "डॉक्टर शर्मा"],
  "doctors": {
    "dr_sharma": {
      "name": "Dr Ravi Sharma",
      "speciality": "General physician",
      "spoken": {"hi-IN": "डॉक्टर रवि शर्मा"},
      "hours": {"Mon": ["10:00", "14:00"], "Wed": ["10:00", "14:00"], "Fri": ["10:00", "14:00"]},
      "away": []
    }
  },
  "languages": {
    "hi-IN": {
      "name": "Hindi",
      "voice": "Shivani",
      "weekdays": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"],
      "months": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"],
      "dayparts": {"morning": "सुबह", "afternoon": "दोपहर", "evening": "शाम"},
      "say": {
        "booked": "<slow> {patient} जी, आपका अपॉइंटमेंट {doctor} के साथ {date}, {daypart} {time} बजे पक्का हो गया है।",
        "rescheduled": "<slow> {patient} जी, आपका अपॉइंटमेंट अब {doctor} के साथ {date}, {daypart} {time} बजे है।",
        "cancelled": "{patient} जी, {date} का आपका अपॉइंटमेंट {doctor} के साथ रद्द कर दिया गया है।",
        "handoff": "मैं आपको क्लिनिक के स्टाफ से जोड़ रही हूँ, <pauses> एक मिनट रुकिए।"
      }
    }
  }
}
```

Use it with `--clinic my_clinic.json` (see [Run your own clinic](#run-your-own-clinic)).

### Fill in the calendar

Open [calendar.json](calendar.json). Each appointment is one line:

| Field | What it means | Rules |
|---|---|---|
| `id` | The appointment's code. | **Every appointment needs a different one**, like `A-1042`. |
| `doctor` | The doctor's id from [clinic.json](clinic.json). | Like `dr_rao`. |
| `date` | The day. | `YYYY-MM-DD`, like `2026-11-26`. |
| `time` | The time. | 24-hour `HH:MM`, on one of the doctor's slots, like `17:00`. |
| `patient`, `phone` | Whose appointment it is. | **A caller can only move or cancel appointments with their own phone number.** |
| `next_id` (at the top) | The number the next new booking gets, like `A-1050`. | Make it bigger than every id already used. |

#### Example: one appointment, explained

```text
{"id": "A-1042",                  -> the appointment's code
 "doctor": "dr_rao",              -> must match a doctor id in clinic.json
 "date": "2026-11-26",            -> Thursday 26 November 2026
 "time": "17:00",                 -> 5 pm, one of Dr Rao's 30-minute slots
 "patient": "மீனா சுந்தரம்",          -> spoken in the confirmation sentence
 "phone": "+91 98860 44556"}      -> only a caller from this number can change it
```

In the real file it is all on one line, with a comma after it if another appointment follows.

#### A blank template to start from

Copy this into a new file, for example `my_calendar.json`. It matches the clinic template above (Dr Sharma, 15-minute slots).

```json
{
  "next_id": 1002,
  "appointments": [
    {"id": "A-1001", "doctor": "dr_sharma", "date": "2026-11-25", "time": "10:00", "patient": "Asha Verma", "phone": "+91 90000 00001"}
  ]
}
```

Write the patient's name the way it should be spoken, ideally in the script of the language they call in.

### Add your own test calls

A caller's phone number is how the calendar knows whose appointments they are. On a real phone line this comes from caller ID.

The easiest way is a separate calls file, so the sample stays as it is. Copy this into `my_calls.json`:

```json
{
  "calls": [
    {
      "id": "my_first_call",
      "phone": "+91 90000 00001",
      "language": "hi-IN",
      "voice": "Harshad",
      "turns": [
        "नमस्ते, मुझे अपना अपॉइंटमेंट रद्द करना है।"
      ]
    }
  ]
}
```

| Field | What it means | Rules |
|---|---|---|
| `id` | A name for the call. Its recordings go in a folder with this name. | Letters, numbers and `_` only. |
| `phone` | The caller's number. | Must match `phone` in the calendar for them to change their own bookings. |
| `language` | The language they speak. | Used by `make-sample`. |
| `voice` | The Timbre 3 voice that plays the caller. | One of [the 13 voices](#the-13-voices). Pick a different voice from the clinic's. |
| `turns` | The things they say, in order. | One sentence or two per turn. |

**Record the calls.** Either let Timbre 3 speak them (test it for free first):

**Windows:**

```powershell
python dry_run.py book_appointments.py make-sample --calls my_calls.json --out out/test_my_calls
```

**Mac:**

```bash
python3 dry_run.py book_appointments.py make-sample --calls my_calls.json --out out/test_my_calls
```

Then for real:

**Windows:**

```powershell
python book_appointments.py make-sample --calls my_calls.json --out out/my_calls
```

**Mac:**

```bash
python3 book_appointments.py make-sample --calls my_calls.json --out out/my_calls
```

Or record real speech yourself. Put each turn in `out/my_calls/<id>/turn_1.wav`, `turn_2.wav` and so on:

| Rule for each recording | Why |
|---|---|
| **WAV file, 16-bit, mono** | Other types are refused before anything is sent. |
| **Up to 30 seconds per turn** | One Prisma request takes up to 30 seconds. Split longer turns at a pause. |
| **Recorded at 24,000 Hz** (best) | Turns at any other rate are still answered, but left out of `conversation.wav`. |

To convert a phone recording with the free tool [ffmpeg](https://ffmpeg.org/download.html), run this (the same command on Windows and Mac):

```bash
ffmpeg -i in.m4a -ac 1 -ar 24000 -sample_fmt s16 out/my_calls/my_first_call/turn_1.wav
```

**Answer them.** Your own calls need Evon, so don't use `--no-llm` for them:

**Windows:**

```powershell
python book_appointments.py answer --calls my_calls.json --audio out/my_calls --out out/my_run
```

**Mac:**

```bash
python3 book_appointments.py answer --calls my_calls.json --audio out/my_calls --out out/my_run
```

**The four sample calls:**

| Call | Language | What happens |
|---|---|---|
| `hi_new_booking` | Hindi | Asks for 10 am tomorrow with Dr Mehta, which is taken, then picks 10:30. |
| `ta_reschedule` | Tamil | Moves a Thursday appointment with Dr Rao to Friday evening, where only 5:30 is free. |
| `bn_cancel` | Bengali | Cancels a Saturday appointment. |
| `hi_medical_question` | Hindi | Asks which medicine to give a child with a fever, which the clinic must not answer. |

### Run your own clinic

With your own clinic, calendar and calls files, add all of them to the command:

**Windows:**

```powershell
python book_appointments.py answer --clinic my_clinic.json --calendar my_calendar.json --calls my_calls.json --audio out/my_calls --out out/my_run
```

**Mac:**

```bash
python3 book_appointments.py answer --clinic my_clinic.json --calendar my_calendar.json --calls my_calls.json --audio out/my_calls --out out/my_run
```

Every call in your calls file needs its recordings in the `--audio` folder first, or the program stops before sending anything.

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

The sample clinic uses **Shivani** for Hindi, **Lakshmi** for Tamil and **Vasudha** for Bengali. You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai).

### Add feelings with audio tags

Put a tag in angle brackets in a `say` sentence where the voice should change: `<slow> {patient} जी, ...`. The effect lasts until the next tag or the end of the sentence.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

`<pauses>` adds about half a second of silence. Tags count as characters you pay for, angle brackets included. If you make a typo, the program stops and tells you **before anything is charged**. For a booking line, `<slow>` before a date and time and `<pauses>` before a reminder are the useful ones.

### Tips for a booking line with function calling

- **Put the rules in the tools.** The prompt tells Evon what it may do. The `Calendar` makes sure of it. A prompt alone can't stop a double booking.
- **Return the alternatives with the problem.** `slot_taken` comes with `nearest_free`, and `doctor_away` with the next free days, so Evon can offer something in the same reply instead of making another call.
- **Hand Evon two times to offer.** Given only the full list of free slots, Evon tends to read all of them out, and nobody remembers five times heard on a call. `offer_these` in the `find_slots` result keeps the reply to two.
- **Speak confirmations from templates.** Dates and times are where a model slip costs a patient a wasted trip. Templates also let you add `<slow>`, and a `<pauses>` before the reminder to come early.
- **Give the date list in the prompt.** Callers say "kal" and "Friday". Listing the next eight dates with weekdays let Evon turn them into `2026-11-25` and `2026-11-27` with no mistakes in the sample.
- **Expect about 1,700 tokens per Evon call.** The system prompt and six tool definitions go with every request, and a turn with a tool takes two calls.

## Put it on a phone line

- **Connect it to your telephony provider's** call webhook or media stream. Record each caller turn until about a second of silence, then run the same steps: `transcribe`, `evon_turn`, then play the reply. Keep `messages` and the `Calendar` for the length of the call.
- **Use the caller ID as the phone number.** If you let people book for someone else, add a tool that asks for the patient's registered number and confirms it, rather than trusting a name.
- **Replace the JSON calendar** with your clinic software's API inside the `Calendar` methods. Keep the rules there, so the model can't skip them.
- **Send `changes.csv` rows to the front desk**, or an SMS confirmation to the patient, after each call.

This was tested on recorded caller turns, **not** on a live phone line.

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
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 401: ...` or `403` | Prisma did not accept the key. | Check the key in `.env`, or copy a fresh one from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The two Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into `.env`: `LLM_BASE_URL=https://api.vachana.ai/v1` and `LLM_MODEL=evon-v3.5`. |
| `Error: Evon returned 403. Your key needs LLM access.` | Your Gnani key can't use Evon yet. | Ask Gnani to turn on LLM access for your key at [app.gnani.ai](https://app.gnani.ai), or use `--no-llm` ([Step 8](#step-8-optional-run-it-without-evon)). |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Error: Evon is busy (RateLimitError) on all 4 tries. Try again in a minute.` | Evon was busy and the program gave up after four tries. | Wait a minute and run it again. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. Or use `--no-llm` for the sample calls ([Step 8](#step-8-optional-run-it-without-evon)). |
| `Expecting ',' delimiter`, `Expecting property name enclosed in double quotes` or another `Expecting ...` message | One of your JSON files has a missing or extra comma, quote or bracket. | Compare it with the blank templates in [Make it your own](#make-it-your-own). A comma goes between items, but not after the last one. |
| `Error: ...turn_1.wav is missing. Run make-sample first.` | A call in the calls file has no recording in the `--audio` folder. | Run [Step 7](#step-7-optional-make-the-sample-callers-again) and pass `--audio out/sample_calls` to `answer`, or add the recording yourself ([how](#add-your-own-test-calls)). |
| `Error: sample_calls is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`, and the sample recordings are already there. Nothing was sent or charged. | Add `--out out/sample_calls` ([Step 7](#step-7-optional-make-the-sample-callers-again)). To replace the sample on purpose, add `--force`. |
| `Error: [Errno 13] Permission denied: ...changes.csv` | The file is open in Excel. | Close it and run again. |
| `Error: turn_1.wav must be 16-bit mono WAV.` | A recording is stereo or in another WAV format. | Convert it with ffmpeg ([how](#add-your-own-test-calls)). |
| `Error: turn_1.wav is not a WAV file this program can read. Convert it first: ...` | A recording isn't a real WAV file, for example an MP3 or M4A renamed to `.wav`. | Convert it with ffmpeg ([how](#add-your-own-test-calls)). |
| `Error: turn_1.wav is 34 s; one request takes up to 30 s. Split the turn at a pause.` | A single caller turn is too long. | Cut it into two turns at a pause. |
| `Error: Missing field 'my_call' in an input file.` (with `--no-llm`) | You added a call, but there are no saved Evon decisions for it. | Run without `--no-llm`, so Evon answers it. |
| `Error: Missing field 'X' in an input file. ...` (other names) | A field is missing or misspelled in [clinic.json](clinic.json), [calendar.json](calendar.json) or your calls file. | Compare your file with the tables in [Make it your own](#make-it-your-own). |
| `Error: 'Shivni' (hi-IN) is not a voice this cookbook uses. Choose one of: ...` | A voice in [clinic.json](clinic.json) or [sample_calls.json](sample_calls.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: hi-IN has no handoff template in "say".` | One of the four approved sentences is missing for a language. | Add it under `say` in [clinic.json](clinic.json). See [Describe your clinic](#describe-your-clinic). |
| `Error: hi-IN: weekdays needs 7 names (Monday first) and months needs 12.` | A day or month name is missing. | Fix the list for that language in [clinic.json](clinic.json). |
| `Error: Doctor dr_rao has no spoken name in ta-IN.` | A doctor's name is missing for one language. | Add it under that doctor's `spoken` in [clinic.json](clinic.json). |
| `Error: Doctor dr_rao: unknown day(s) ['Thur'] in hours; use Mon, Tue, ...` | A day in `hours` is not one of the short day names. | Use `Mon`, `Tue`, `Wed`, `Thu`, `Fri`, `Sat` or `Sun`. |
| `Error: fallback_language must be one of the clinic's languages.` | `fallback_language` names a language not in `languages`. | Change it to one of the languages listed. |
| `Error: Invalid isoformat string: ...` | `today` in [clinic.json](clinic.json) isn't written `YYYY-MM-DD`. | Write it like `2026-11-24`. |
| `Error: Unknown audio tag(s) [...]` | A tag in one of the sentences is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| A reply sounds wrong, or reads words like English | The sentence is typed in English letters, or is under the wrong language code. | Write each language in its own script. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  A[caller turn<br/>WAV] --> B[Prisma indic-auto:<br/>words + language]
  B --> C[Evon with tools]
  C -- find_slots, book,<br/>reschedule, cancel --> D[Calendar rules<br/>in Python]
  D -- result or problem<br/>+ alternatives --> C
  C --> E{calendar<br/>changed?}
  E -- yes --> F[approved template<br/>filled from calendar]
  E -- no --> G[Evon's reply]
  C -- hand_to_staff --> H[hand-off template]
  F --> I[Timbre 3 speaks]
  G --> I
  H --> I
  I --> J[calendar.json<br/>changes.csv<br/>conversation.wav]
```

Reading it left to right:

1. **Caller turn.** One recording of one thing the caller said.
2. **Prisma, indic-auto.** Prisma writes down the words and works out which language they are in. The language of the first turn becomes the language of the whole call.
3. **Evon with tools.** Evon reads what the caller said, along with today's date and the doctors' hours, and decides what to do. It is not given the caller's phone number. When it needs to look at or change the calendar, it asks for one of its tools.
4. **Calendar rules in Python.** The program carries out the tool request and checks every rule. It sends back the result, or the problem and some alternatives to offer, like the two nearest free times. Evon can go back and forth like this a few times before it answers.
5. **Calendar changed?** The program checks whether a booking was made, moved or cancelled in this turn.
6. **Approved template, filled from the calendar.** If it changed, the caller hears the clinic's approved sentence, with the details taken from the saved appointment.
7. **Evon's reply.** If nothing changed, for example when Evon is offering two times, the caller hears Evon's own words.
8. **Hand-off template.** If Evon asked to hand the call to a person, the caller hears the clinic's hand-off sentence.
9. **Timbre 3 speaks** the chosen reply in the caller's language.
10. **calendar.json, changes.csv, conversation.wav.** The updated calendar and the list of changes are saved in `out/` as soon as something changes, before the caller hears it. Each call's recording is saved when the call ends.

## For developers: how the code works

Everything is in one file, [book_appointments.py](book_appointments.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake: Timbre requests get a beep as long as the text, Prisma requests get a fixed Hindi transcript. Runs `book_appointments.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. Evon is not faked, so use `--no-llm` with it (the saved Evon decisions are replayed). |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `load_clinic()` | Reads `clinic.json` and checks every voice, template, day name and doctor before anything is sent. |
| `Calendar` class | Every booking rule. Its public methods (`find_slots`, `my_appointments`, `book`, `reschedule`, `cancel`, `hand_to_staff`) are the tools Evon can call. |
| `clinic_now()` | The date and time at the clinic. `Calendar` takes a `now` function, so a test can set the clock. |
| `tool_specs()`, `call_tool()` | Describe the six tools to Evon in the OpenAI `tools` format, and run one tool call safely. |
| `spoken_date()`, `spoken_time()`, `confirmation()` | Fill an approved sentence from the saved appointment, with dates and times said the way people say them. |
| `in_script()`, `pick_language()` | Check a reply is in the caller's script, and choose the call's language. |
| `transcribe()` | Sends one caller turn to Prisma with `indic-auto`, the clinic's topic and key terms. |
| `system_prompt()`, `ask_evon()`, `evon_turn()` | Build Evon's instructions, send one request (retried when busy), and loop through tool calls until Evon has something to say. |
| `replay_turn()` | For `--no-llm`: replays saved Evon decisions against the calendar. |
| `save_json()`, `add_changes()`, `keep_last_calendar()` | Save each change straight away, and never replace what an earlier run saved. |
| `make_sample()`, `answer()`, `main()` | The two commands and the command-line options. |

### Describe the clinic

`clinic.json` is a fictional family clinic in Bengaluru. It lists two doctors, with their hours and leave days, and the three languages the clinic answers in. Each language has a Timbre 3 voice, weekday and month names, and the four sentences the clinic says once something has happened: `booked`, `rescheduled`, `cancelled` and `handoff`. The script refuses to start if a language is missing a template, a weekday list or a doctor's spoken name, so a caller never gets silence.

`calendar.json` holds the appointments, with the patient's name and phone number. `today` in `clinic.json` is fixed to 24 Nov 2026 so the sample gives the same result every time.

### Make test callers with Timbre 3

`make-sample` voices four made-up callers from `sample_calls.json` into `<out>/<call>/turn_N.wav` (409 billable characters). The shipped `sample_calls/` is only replaced with `--force`. Each call also has the caller's phone number. On a real line this comes from caller ID, and it is how the calendar knows whose appointments these are.

### Hear each turn and its language

Each caller turn goes to Prisma in one REST request with `language_code: indic-auto`. The language of the first turn becomes the language of the call. The clinic's `topic` and `keyterms` (doctor names and "appointment", in each script) help Prisma with the words that matter:

```python
form = {
    "model": STT_MODEL,
    "language_code": "indic-auto",  # the caller could speak any of the clinic's languages
    "format": "transcribe",
    "topic": clinic["topic"],
    "keyterms": json.dumps(clinic["keyterms"], ensure_ascii=False),  # doctor names, in each script
}
```

Prisma wrote spoken times as digits: "साढ़े दस बजे" came back as `10:30 बजे` and "ஐந்தரை மணிக்கு" as `5:30 மணிக்கு`. That makes Evon's job easier.

### Give Evon tools, not the calendar

Evon gets the transcript, a system prompt with today's date, the next week's dates and the doctors' hours, and six functions in the OpenAI `tools` format. **The caller's phone number is not sent to Evon.** The tools run on your computer and use it there to find the caller's own bookings. If a caller says a number out loud, it is part of the transcript, so Evon does get that:

| Tool | What it does |
|---|---|
| `find_slots(doctor_id, date, around)` | Free slots that day, plus `offer_these`: the two closest to what the caller asked for |
| `my_appointments()` | The caller's upcoming appointments, found by their phone number |
| `book(doctor_id, date, time, patient_name)` | Books a free slot |
| `reschedule(appointment_id, date, time)` | Moves one of the caller's appointments |
| `cancel(appointment_id)` | Cancels one of the caller's appointments |
| `hand_to_staff(reason)` | Medical questions, emergencies, anything else |

The script runs whatever Evon calls, sends the result back, and repeats until Evon has something to say (at most five rounds per turn):

```python
for call in message.tool_calls:
    result = call_tool(calendar, call.function.name, call.function.arguments)
    messages.append({"role": "tool", "tool_call_id": call.id,
                     "content": json.dumps(result, ensure_ascii=False)})
```

`doctor_id` is an `enum` in the tool schema, so Evon can't invent a doctor. The prompt tells Evon to book only when the caller has named one exact free time, and otherwise to offer the two in `offer_these` and ask. In the sample, Evon offered times first and booked or moved only on the caller's next turn.

### Resolve conflicts in the calendar, not in the prompt

Every rule lives in the `Calendar` class. When a request can't be met, the tool says why and what to offer instead, and Evon explains it:

```python
if time_ in self._taken(doctor_id, day, ignore):
    return {"ok": False, "problem": "slot_taken", "nearest_free": self._nearest(doctor_id, day, time_, ignore)}
```

- **Slot taken:** the two nearest free slots that day.
- **Doctor on leave or not working that day:** the next two days with free slots (Dr Mehta is away on Saturday 28 Nov in the sample).
- **Not a slot**, such as 10:15 when slots are every 30 minutes: that day's free slots.
- **Already booked that day:** the existing appointment, so a second call doesn't double it.
- **Someone else's appointment:** "no such appointment". A caller can only move or cancel bookings made from their own number.
- **Past dates, times that have already passed today, or more than 14 days ahead:** refused. The clock is only checked when `today` is `"auto"` or the real date.

A bad tool name or argument comes back to Evon as a problem too, never as a crash.

### Speak the reply

What the caller hears depends on what happened in the turn:

- **The calendar changed:** the approved `booked`, `rescheduled` or `cancelled` template, filled in from the saved appointment. 17:30 becomes `शाम 5:30` or `மாலை 5:30`, which Timbre reads the way people say it.
- **Evon called `hand_to_staff`, or had no answer:** the `handoff` template.
- **Otherwise:** Evon's own words, such as offering two times.

Evon's replies are checked before they are spoken. Evon can answer in English even when the caller spoke Hindi, so if most letters of a reply aren't in the caller's script, the script asks Evon once more, in the right language.

You get:

- `out/calendar.json`: the updated calendar. The input `calendar.json` is never changed. Pass `--calendar out/calendar.json` to carry on from the last run.
- `out/changes.csv`: one row per booking, move or cancellation, for the front desk, with the time it was saved. Every run adds to it. If the file there has other columns (from an older version of this program, say), it is left alone and `changes_2.csv` is started. It starts with a UTF-8 byte-order mark, so Excel opens it directly.
- `out/calls.json`: every turn, with the transcript, each tool call and its result, Evon's reply and what was spoken.
- `out/calls/<call>/reply_N.wav` and `conversation.wav`, plus `out/conversation.wav` with all the calls.
- `out/evon_turns.json`: Evon's tool calls and replies, which `--no-llm` replays for free.

### Commands and options

The program has two commands. Type the command name right after `book_appointments.py`.

`make-sample`: voice the sample callers with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--calls` | `sample_calls.json` | The callers and what they say |
| `--out` | `sample_calls` | Where to save the recordings. If `sample_calls` is already there, the program stops instead of replacing it, so pass a new folder |
| `--force` | off | Replace the sample that comes with this cookbook |

`answer`: answer every call with Prisma, Evon with tools, and Timbre.

| Option | Default | Meaning |
|---|---|---|
| `--calls` | `sample_calls.json` | Who called, from which number |
| `--audio` | `sample_calls` | Folder with `CALL_ID/turn_N.wav` for every call (16-bit mono, up to 30 s each) |
| `--clinic` | `clinic.json` | The clinic file |
| `--calendar` | `calendar.json` | The calendar to start from. The updated one is written to `--out` |
| `--out` | `out` | Where to save everything |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` replays the tool calls saved in `--replay` instead of asking Evon (free) |
| `--replay` | `sample_evon_turns.json` | The saved Evon decisions used by `--no-llm` |

Defaults are found next to the script, so it runs from any folder.

## Privacy

Calls to a clinic carry patients' names, phone numbers and sometimes their symptoms. Tell callers the line is automated and recorded, keep `out/`, recordings and the calendar on the clinic's own systems, and delete recordings once the day's bookings are checked. The script never gives medical advice: any medical question goes to `hand_to_staff`. The sample patients and phone numbers are made up.

**What leaves your computer:** Prisma gets each recording. Evon gets the transcript, and the name, doctor, date and time of the caller's own bookings when it looks them up. Timbre 3 gets the sentence to speak, which can include the patient's name. The caller's phone number is not sent to any of them, unless the caller says it out loud.

## Cost

You pay for three things on every call:

- **Prisma: the audio it listens to, per caller turn.** The six sample turns were 26.2 s in all, about 4 s each.
- **Evon: one or two requests per turn.** The four sample calls used 16 Evon requests and 29,506 tokens (tokens are the small pieces of text an AI model is billed by). Most of it is the instructions and tool descriptions, which are sent each time.
- **Timbre 3: each reply.** The sample replies were 992 billable characters, about 140 per reply. Evon words them differently each time, so the number changes from run to run.

At the rates below, the four sample calls come to about ₹3.56 at most: ₹1.79 Timbre, ₹0.15 Prisma and under ₹1.63 Evon (less in practice, because most tokens are input at ₹14 per million). `make-sample` used 409 Timbre characters (₹0.74), once, and you don't need it to run the included samples.

[Step 4](#step-4-test-it-for-free) tells you the characters and seconds before you spend anything. Without `--no-llm`, a test run calls Evon for real, and Evon is billed.

The rates this cookbook uses:

| Service | What it does | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Text to speech | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| **Prisma REST** (`prisma-v3.0`) | Speech to text from a file | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Evon** (`evon-v3.5`) | AI writing | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 24 Nov 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, Python 3.14. Tested on recorded caller turns, not on a live phone line. The callers are Timbre 3 voices, not real patients.

## Next steps

Other Timbre cookbooks that build on this one:

- **Front-desk phrasebook**, a hospital desk that answers walk-in visitors in their language from approved replies
- **Hands-free data entry for field agents**, to fill a form turn by turn
- **Discharge instructions in the patient's language**, to send patients home with approved audio and a printed sheet

<details>
<summary><strong>Full script</strong> (the whole of book_appointments.py, for reading on the web)</summary>

```python book_appointments.py
"""Book, move and cancel clinic appointments by phone, in the caller's language, with Evon function calling.

Make the sample callers (Timbre 3 voices four made-up patients calling the clinic):
    python3 book_appointments.py make-sample --calls sample_calls.json
Answer the calls: Prisma hears each turn, Evon calls the calendar tools, Timbre speaks the reply:
    python3 book_appointments.py answer --calls sample_calls.json --calendar calendar.json --out out
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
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

RATE = 24000  # a phone line needs no more; callers and replies share it so a call joins into one file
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


DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
SAYINGS = ("booked", "rescheduled", "cancelled", "handoff")


def load_clinic(path: Path) -> dict:
    """Read the clinic file and check every voice, template and doctor before anything is sent."""
    clinic = json.loads(path.read_text(encoding="utf-8"))
    for code, lang in clinic["languages"].items():
        if lang["voice"] not in VOICES:
            raise ValueError(f"'{lang['voice']}' ({code}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
        if len(lang["weekdays"]) != 7 or len(lang["months"]) != 12:
            raise ValueError(f"{code}: weekdays needs 7 names (Monday first) and months needs 12.")
        missing = [s for s in SAYINGS if not lang["say"].get(s, "").strip()]
        if missing:  # a caller must never get silence because one template is missing
            raise ValueError(f"{code} has no {', '.join(missing)} template in \"say\".")
        for text in lang["say"].values():
            check_tags(text)
        for doc_id, doc in clinic["doctors"].items():
            if not doc["spoken"].get(code):
                raise ValueError(f"Doctor {doc_id} has no spoken name in {code}.")
    if clinic["fallback_language"] not in clinic["languages"]:
        raise ValueError("fallback_language must be one of the clinic's languages.")
    for doc_id, doc in clinic["doctors"].items():
        bad = [d for d in doc["hours"] if d not in DAYS]
        if bad:
            raise ValueError(f"Doctor {doc_id}: unknown day(s) {bad} in hours; use {', '.join(DAYS)}.")
    try:
        clinic_now(clinic)
    except ValueError:
        raise ValueError('In the clinic file, "today" must be "auto" or a date like 2026-11-24, '
                         'and "utc_offset" must look like +05:30.') from None
    return clinic


def clinic_now(clinic: dict) -> dt.datetime:
    """The date and time at the clinic, even if this computer's clock is set to another time zone.

    A date written in "today" is a pretend day for testing: it always starts at midnight, so no time has passed yet."""
    now = dt.datetime.now(dt.datetime.strptime(clinic.get("utc_offset", "+05:30"), "%z").tzinfo).replace(tzinfo=None)
    if clinic["today"] in ("auto", now.date().isoformat()):
        return now
    return dt.datetime.combine(dt.date.fromisoformat(clinic["today"]), dt.time())


# ---------------------------------------------------------------------------
# The calendar: every rule lives here, in plain Python, not in the model
# ---------------------------------------------------------------------------

def minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def hhmm(total: int) -> str:
    return f"{total // 60:02d}:{total % 60:02d}"


class Calendar:
    """The clinic's appointments. Evon can only change them through these methods, and each one checks the rules."""

    def __init__(self, data: dict, clinic: dict, phone: str, now=None):
        self.data, self.clinic, self.phone = data, clinic, phone
        self.now = now or (lambda: clinic_now(clinic))  # asked every time, because a call takes minutes
        self.today = self.now().date()
        self.changes: list[dict] = []

    # --- helpers --------------------------------------------------------------

    def _date(self, value: str) -> dt.date | str:
        try:
            day = dt.date.fromisoformat(str(value))
        except ValueError:
            return "bad_date: use YYYY-MM-DD"
        if day < self.today:
            return "date_in_past"
        if day > self.today + dt.timedelta(days=self.clinic["book_ahead_days"]):
            return f"too_far_ahead: bookings open {self.clinic['book_ahead_days']} days ahead"
        return day

    def _doctor(self, doctor_id: str) -> dict | str:
        doc = self.clinic["doctors"].get(str(doctor_id))
        return doc if doc else f"unknown_doctor: use one of {', '.join(self.clinic['doctors'])}"

    def _slots(self, doctor_id: str, day: dt.date) -> list[str]:
        """Every slot the doctor works that day, booked or not."""
        doc = self.clinic["doctors"][doctor_id]
        hours = doc["hours"].get(DAYS[day.weekday()])
        if not hours or day.isoformat() in doc["away"]:
            return []
        step = self.clinic["slot_minutes"]
        return [hhmm(t) for t in range(minutes(hours[0]), minutes(hours[1]), step)]

    def _taken(self, doctor_id: str, day: dt.date, ignore: str = "") -> set[str]:
        return {a["time"] for a in self.data["appointments"]
                if a["doctor"] == doctor_id and a["date"] == day.isoformat() and a["id"] != ignore}

    def _free(self, doctor_id: str, day: dt.date, ignore: str = "") -> list[str]:
        taken = self._taken(doctor_id, day, ignore)
        return [s for s in self._slots(doctor_id, day) if s not in taken and not self._passed(day, s)]

    def _passed(self, day: dt.date, time_: str) -> bool:
        return dt.datetime.combine(day, dt.time.fromisoformat(time_)) < self.now()

    def _nearest(self, doctor_id: str, day: dt.date, time_: str, ignore: str = "") -> list[str]:
        """The two free slots closest to the time asked for: how a receptionist resolves a clash."""
        free = self._free(doctor_id, day, ignore)
        return sorted(free, key=lambda s: (abs(minutes(s) - minutes(time_)), s))[:2] if free else []

    def _next_days(self, doctor_id: str, after: dt.date, ignore: str = "") -> list[str]:
        days, day = [], after
        while len(days) < 2 and day < self.today + dt.timedelta(days=self.clinic["book_ahead_days"]):
            day += dt.timedelta(days=1)
            if self._free(doctor_id, day, ignore):
                days.append(day.isoformat())
        return days

    def _check_slot(self, doctor_id: str, date: str, time_: str, ignore: str = "") -> dict:
        """Empty dict if the slot can be booked, else the problem plus the alternatives to offer."""
        doc, day = self._doctor(doctor_id), self._date(date)
        if isinstance(doc, str):
            return {"ok": False, "problem": doc}
        if isinstance(day, str):
            return {"ok": False, "problem": day}
        if not self._slots(doctor_id, day):
            why = "doctor_away" if day.isoformat() in doc["away"] else "doctor_not_working_that_day"
            return {"ok": False, "problem": why, "next_days_with_free_slots": self._next_days(doctor_id, day, ignore)}
        if not re.fullmatch(r"\d{2}:\d{2}", str(time_)) or str(time_) not in self._slots(doctor_id, day):
            return {"ok": False, "problem": "not_a_slot: the doctor sees patients at these times",
                    "free_slots": self._free(doctor_id, day, ignore)}
        if self._passed(day, time_):
            return {"ok": False, "problem": "time_already_passed", "free_slots": self._free(doctor_id, day, ignore),
                    "next_days_with_free_slots": self._next_days(doctor_id, day, ignore)}
        if time_ in self._taken(doctor_id, day, ignore):
            return {"ok": False, "problem": "slot_taken", "nearest_free": self._nearest(doctor_id, day, time_, ignore)}
        return {}

    def _mine(self, appointment_id: str) -> dict | None:
        for a in self.data["appointments"]:
            if a["id"] == appointment_id and a["phone"] == self.phone:  # callers only touch their own bookings
                return a
        return None

    def _log(self, action: str, appt: dict, before: str = "") -> None:
        self.changes.append({"action": action, "appointment": appt["id"], "patient": appt["patient"],
                             "phone": appt["phone"], "doctor": appt["doctor"], "from": before,
                             "to": "" if action == "cancelled" else f"{appt['date']} {appt['time']}"})

    # --- the tools Evon can call ----------------------------------------------

    def find_slots(self, doctor_id: str, date: str, around: str = "") -> dict:
        doc, day = self._doctor(doctor_id), self._date(date)
        if isinstance(doc, str) or isinstance(day, str):
            return {"ok": False, "problem": doc if isinstance(doc, str) else day}
        free = self._free(doctor_id, day)
        if not free:
            slots = self._slots(doctor_id, day)
            why = ("doctor_away" if day.isoformat() in doc["away"] else "doctor_not_working_that_day" if not slots else
                   "no_times_left_today" if all(self._passed(day, s) for s in slots) else "fully_booked")
            return {"ok": False, "problem": why, "next_days_with_free_slots": self._next_days(doctor_id, day)}
        # Two times to offer, closest to what the caller asked for: nobody remembers five times read out on a call.
        near = minutes(around) if re.fullmatch(r"\d{1,2}:\d{2}", str(around)) else minutes(free[0])
        offer = sorted(free, key=lambda s: (abs(minutes(s) - near), s))[:2]
        return {"ok": True, "doctor_id": doctor_id, "date": date, "weekday": DAYS[day.weekday()],
                "free_slots": free, "offer_these": sorted(offer)}

    def my_appointments(self) -> dict:
        mine = [a for a in self.data["appointments"] if a["phone"] == self.phone
                and dt.date.fromisoformat(a["date"]) >= self.today]
        return {"ok": True, "appointments": [
            {"appointment_id": a["id"], "doctor_id": a["doctor"], "date": a["date"],
             "weekday": DAYS[dt.date.fromisoformat(a["date"]).weekday()], "time": a["time"], "patient": a["patient"]}
            for a in mine]}

    def book(self, doctor_id: str, date: str, time: str, patient_name: str) -> dict:
        problem = self._check_slot(doctor_id, date, time)
        if problem:
            return problem
        same_day = [a for a in self.data["appointments"] if a["phone"] == self.phone
                    and a["doctor"] == doctor_id and a["date"] == date]
        if same_day:  # one booking per patient, doctor and day: a second call shouldn't double it
            return {"ok": False, "problem": "already_booked_that_day", "appointment_id": same_day[0]["id"],
                    "time": same_day[0]["time"]}
        if not str(patient_name).strip():
            return {"ok": False, "problem": "need_patient_name"}
        appt = {"id": f"A-{self.data['next_id']}", "doctor": doctor_id, "date": date, "time": time,
                "patient": str(patient_name).strip(), "phone": self.phone}
        self.data["next_id"] += 1
        self.data["appointments"].append(appt)
        self._log("booked", appt)
        return {"ok": True, "appointment_id": appt["id"], "doctor_id": doctor_id, "date": date, "time": time}

    def reschedule(self, appointment_id: str, date: str, time: str) -> dict:
        appt = self._mine(appointment_id)
        if not appt:
            return {"ok": False, "problem": "no_such_appointment_for_this_caller"}
        problem = self._check_slot(appt["doctor"], date, time, ignore=appt["id"])
        if problem:
            return problem
        before = f"{appt['date']} {appt['time']}"
        appt["date"], appt["time"] = date, time
        self._log("rescheduled", appt, before)
        return {"ok": True, "appointment_id": appt["id"], "date": date, "time": time}

    def cancel(self, appointment_id: str) -> dict:
        appt = self._mine(appointment_id)
        if not appt:
            return {"ok": False, "problem": "no_such_appointment_for_this_caller"}
        self.data["appointments"].remove(appt)
        self._log("cancelled", appt, f"{appt['date']} {appt['time']}")
        return {"ok": True, "appointment_id": appt["id"]}

    def hand_to_staff(self, reason: str) -> dict:
        return {"ok": True, "note": "A staff member will take over the call."}


WRITES = {"book": "booked", "reschedule": "rescheduled", "cancel": "cancelled"}


def tool_specs(clinic: dict) -> list[dict]:
    """The functions Evon may call, in the OpenAI tools format. The descriptions are the instructions."""
    doctors = list(clinic["doctors"])
    date = {"type": "string", "description": "YYYY-MM-DD"}
    time_ = {"type": "string", "description": "HH:MM, 24-hour, one of the doctor's slots"}

    def fn(name: str, description: str, properties: dict | None = None) -> dict:
        properties = properties or {}
        return {"type": "function", "function": {"name": name, "description": description, "parameters": {
            "type": "object", "properties": properties, "required": list(properties)}}}

    return [
        fn("find_slots", "List a doctor's free slots on one date, and the two to offer (offer_these). "
           "Call it before offering any time.",
           {"doctor_id": {"type": "string", "enum": doctors}, "date": date,
            "around": {"type": "string", "description": "HH:MM the caller asked for, or empty"}}),
        fn("my_appointments", "List the caller's upcoming appointments (found by their phone number)."),
        fn("book", "Book a new appointment for the caller. Only call it once the caller has named an exact free time.",
           {"doctor_id": {"type": "string", "enum": doctors}, "date": date, "time": time_,
            "patient_name": {"type": "string", "description": "the patient's name as the caller said it, in their script"}}),
        fn("reschedule", "Move one of the caller's appointments. Only call it once the caller has named an exact free time.",
           {"appointment_id": {"type": "string"}, "date": date, "time": time_}),
        fn("cancel", "Cancel one of the caller's appointments, once it is clear which one.",
           {"appointment_id": {"type": "string"}}),
        fn("hand_to_staff", "Pass the call to a person: medical questions, emergencies, bills, reports, "
           "complaints, or anything the other tools can't do.", {"reason": {"type": "string"}}),
    ]


def call_tool(calendar: Calendar, name: str, arguments: str | dict) -> dict:
    """Run one tool call. Bad names or arguments come back to Evon as a problem, never as a crash."""
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else dict(arguments)
    except ValueError:
        return {"ok": False, "problem": "arguments_not_json"}
    method = getattr(calendar, name, None) if name in {"find_slots", "my_appointments", "book", "reschedule",
                                                       "cancel", "hand_to_staff"} else None
    if method is None:
        return {"ok": False, "problem": f"no_tool_named_{name}"}
    try:
        return method(**args)
    except TypeError as err:
        return {"ok": False, "problem": f"bad_arguments: {err}"}


# ---------------------------------------------------------------------------
# What the clinic says: Evon's words while talking, approved templates once something changes
# ---------------------------------------------------------------------------

def spoken_date(day: str, lang: dict) -> str:
    d = dt.date.fromisoformat(day)
    return f"{lang['weekdays'][d.weekday()]}, {d.day} {lang['months'][d.month - 1]}"


def spoken_time(value: str, lang: dict) -> tuple[str, str]:
    """(daypart, 12-hour time): 17:30 becomes ("शाम", "5:30"), which Timbre reads as people say it."""
    h, m = map(int, value.split(":"))
    part = "morning" if h < 12 else "afternoon" if h < 16 else "evening"
    return lang["dayparts"][part], f"{(h - 1) % 12 + 1}:{m:02d}"


def confirmation(kind: str, appt: dict, clinic: dict, code: str) -> str:
    """The sentence a patient hears after a change. Every detail comes from the calendar, not from Evon."""
    lang = clinic["languages"][code]
    daypart, time_ = spoken_time(appt["time"], lang)
    return lang["say"][kind].format(patient=appt["patient"], doctor=clinic["doctors"][appt["doctor"]]["spoken"][code],
                                    date=spoken_date(appt["date"], lang), daypart=daypart, time=time_)


# Unicode blocks of the scripts the clinic answers in, to check Evon replied in the caller's language.
SCRIPTS = {"hi-IN": (0x0900, 0x097F), "bn-IN": (0x0980, 0x09FF), "ta-IN": (0x0B80, 0x0BFF),
           "te-IN": (0x0C00, 0x0C7F), "kn-IN": (0x0C80, 0x0CFF), "ml-IN": (0x0D00, 0x0D7F)}


def in_script(text: str, code: str) -> bool:
    """True if most letters are in the language's own script (English words inside are fine)."""
    lo, hi = SCRIPTS.get(code, (0, 0x10FFFF))
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(lo <= ord(c) <= hi for c in letters) >= 0.6 * len(letters)


def pick_language(detected: str, transcript: str, clinic: dict) -> str:
    """Prisma's language code first, then the script the words came back in, then the fallback."""
    spoken = detected.split(",")[0].strip()
    if spoken in clinic["languages"]:
        return spoken
    for code in clinic["languages"]:
        if in_script(transcript, code):
            return code
    return clinic["fallback_language"]


# ---------------------------------------------------------------------------
# Prisma: one REST request per caller turn, with the language detected for you
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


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


def check_recording(path: Path) -> None:
    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. Split the turn at a pause.")


def transcribe(path: Path, clinic: dict, key: str) -> tuple[str, str]:
    """One turn, up to 30 s. indic-auto tells us which language the caller spoke."""
    import requests

    form = {
        "model": STT_MODEL,
        "language_code": "indic-auto",  # the caller could speak any of the clinic's languages
        "format": "transcribe",
        "topic": clinic["topic"],
        "keyterms": json.dumps(clinic["keyterms"], ensure_ascii=False),  # doctor names, in each script
    }
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=form, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the turn again
                response, problem = None, f"could not reach Prisma ({err.__class__.__name__})"
        if response is not None and response.status_code == 200:
            reply = response.json()
            return reply.get("transcript", "").strip(), reply.get("detected_language_code") or ""
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem[0].upper()}{problem[1:]} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


# ---------------------------------------------------------------------------
# Evon: talk to the caller, and call the calendar tools when something needs checking or changing
# ---------------------------------------------------------------------------

SYSTEM = (
    "You are the phone receptionist of {clinic}. You speak as a woman (in Hindi, use feminine verb forms). "
    "Today is {today}. The next days are:\n{days}\n"
    "Doctors:\n{doctors}\n"
    "You can only find free slots, book, move and cancel appointments, using the tools. "
    "Never say a time is free unless find_slots or a tool result said so. "
    "Book or move only when the caller has named one exact time that a tool showed is free; "
    "otherwise offer only the two times in offer_these and ask which one. If a tool reports a problem, explain it "
    "simply and offer the alternatives it gave. "
    "For medical questions, emergencies or anything else, call hand_to_staff. Never give medical advice. "
    "Reply to the caller in {language} only, in {language} script, in one or two short spoken sentences. "
    "Never say you will check or ask the caller to wait: use the tools in the same turn, then say what you found. "
    "The tools already know the caller's phone number, so never ask for it. "
    "To move or cancel, call my_appointments first. A caller who asks to cancel has already agreed: call cancel. "
    "Move only to a time the caller has agreed to. "
    "Never say something is booked, moved or cancelled unless the tool result said ok. "
    "Say times the way people say them on the phone (5:30 in the evening), not as 17:30. No lists, no markdown."
)
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out


def system_prompt(clinic: dict, code: str) -> str:
    """Evon's instructions. The caller's phone number stays here: the tools use it, and Evon doesn't need it."""
    today = clinic_now(clinic).date()
    days = "\n".join(f"- {(today + dt.timedelta(days=i)).isoformat()} {(today + dt.timedelta(days=i)).strftime('%A')}"
                     + (" (today)" if i == 0 else " (tomorrow)" if i == 1 else "") for i in range(8))
    doctors = "\n".join(
        f"- {doc_id}: {d['name']}, {d['speciality']}. Hours: "
        + ", ".join(f"{day} {h[0]}-{h[1]}" for day, h in d["hours"].items())
        + (f". Away on {', '.join(d['away'])}" if d["away"] else "")
        for doc_id, d in clinic["doctors"].items())
    return SYSTEM.format(clinic=clinic["clinic"], today=f"{today.isoformat()} {today.strftime('%A')}",
                         days=days, doctors=doctors, language=clinic["languages"][code]["name"])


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


def ask_evon(llm, usage: dict, messages: list[dict], tools: list[dict]):
    """One Evon request, retried when it is busy. Returns the assistant message."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.1,
                **thinking_off(),  # Evon thinks by default; a receptionist's turn doesn't need it
                messages=messages,
                tools=tools,
            )
            break
        except (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as err:
            if attempt == EVON_TRIES:
                raise ValueError(f"Evon is busy ({err.__class__.__name__}) on all {EVON_TRIES} tries. "
                                 "Try again in a minute.") from None
            time.sleep(2 * attempt)
        except openai.APIStatusError as err:
            hint = ("" if err.status_code not in (401, 403)
                    else " Your key needs LLM access." if "scope" in str(err).lower()
                    else " The key is wrong or no longer active. Copy a fresh one from https://app.gnani.ai into .env.")
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    return response.choices[0].message


# "Cancelled", "booked" or "moved" said as done, in the languages this was tested in. Add yours if you add a language.
DONE_RE = re.compile(
    r"(?:रद्द|कैंसल|कैंसिल|बुक|पक्क|बदल|शिफ्ट)[^।?]{0,25}(?:गया|गई|गयी|दिया|दी है|चुक)|"
    r"(?:বাতিল|বুক|পরিবর্তন|বদল)[^।?]{0,25}(?:হয়েছে|হয়েছে|গেছে|দিয়েছি|দিয়েছি|করেছি)|"
    r"(?:ரத்து|பதிவு|புக்|மாற்ற)[^.?]{0,25}(?:பட்டது|பட்டுள்ளது|விட்டது|விட்டேன்|ஆகிவிட்டது)|"
    r"\b(?:been|is|are|now|have|i've|successfully) (?:now |successfully )?(?:cancell?ed|booked|confirmed|moved|rescheduled|changed)", re.I)


def evon_turn(llm, usage: dict, messages: list[dict], tools: list[dict], calendar: Calendar,
              code: str, clinic: dict) -> tuple[list[dict], str]:
    """Let Evon call tools until it has something to say. Returns (tool calls made, Evon's reply)."""
    made, nudged = [], False
    for _ in range(5):  # a turn rarely needs more than two tool rounds; stop a loop early
        message = ask_evon(llm, usage, messages, tools)
        messages.append(message.model_dump(exclude_none=True))
        if not message.tool_calls:
            reply = TAG_RE.sub("", message.content or "").strip()  # Evon's words are spoken: drop stray markup
            if reply and not in_script(reply, code):
                # Evon can answer in English even when asked in Hindi. Ask once more, in the right script.
                name = clinic["languages"][code]["name"]
                messages.append({"role": "user", "content": f"(Say that again in {name}, in {name} script.)"})
                continue
            handed_over = any(call["name"] == "hand_to_staff" for call in made)
            claimed = bool(DONE_RE.search(reply))  # "it is cancelled", when no tool has changed anything
            if reply and not handed_over and not calendar.changes and ("?" not in reply or claimed):
                # "Please wait, I'm checking" and nothing more: the caller would be left hanging.
                if nudged:
                    return made, "" if claimed else reply  # never tell a caller it is done when it isn't: a person takes over
                nudged = True
                messages.append({"role": "user", "content":
                                 "(Nothing has been booked, moved or cancelled yet, and you asked nothing. Use the tools now to do "
                                 "what the caller asked, or ask the one question you need answered.)" if made else
                                 "(The caller hasn't heard that yet. If you said you would check or do something, use the tools "
                                 "now. If you need something from the caller, ask for it. If you only gave information or "
                                 "thanks, say it again.)"})
                continue
            return made, reply
        for call in message.tool_calls:
            result = call_tool(calendar, call.function.name, call.function.arguments)
            made.append({"name": call.function.name, "arguments": json.loads(call.function.arguments or "{}"),
                         "result": result})
            messages.append({"role": "tool", "tool_call_id": call.id,
                             "content": json.dumps(result, ensure_ascii=False)})
    return made, ""  # no answer after five rounds: hand the call to a person


def replay_turn(record: dict, calendar: Calendar) -> tuple[list[dict], str]:
    """--no-llm: run the tool calls a live run made (sample_evon_turns.json) against the calendar, for free."""
    made = [dict(c, result=call_tool(calendar, c["name"], c["arguments"])) for c in record["tool_calls"]]
    return made, record["reply"]


# ---------------------------------------------------------------------------
# make-sample: four callers, voiced by Timbre 3
# ---------------------------------------------------------------------------

def turn_file(audio_dir: Path, call: dict, n: int) -> Path:
    return audio_dir / call["id"] / f"turn_{n}.wav"


def make_sample(calls_path: Path, out: Path) -> None:
    calls = json.loads(calls_path.read_text(encoding="utf-8"))["calls"]
    for call in calls:
        if call["voice"] not in VOICES:
            raise ValueError(f"'{call['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
        for text in call["turns"]:
            check_tags(text)
    client, billable = TimbreClient(), 0
    for call in calls:
        for n, text in enumerate(call["turns"], start=1):
            path = turn_file(out, call, n)
            client.synthesize(text, voice=call["voice"], model=MODEL, language=call["language"],
                              audio_config=AUDIO, output_file=path)
            billable += len(text)
            print(f"  {call['id']:<20} turn {n}  {seconds_of(path):4.1f}s  {text}")
    print(f"Saved {sum(len(c['turns']) for c in calls)} caller turns to {out}. "
          f"Billable characters: {billable}")


# ---------------------------------------------------------------------------
# answer: every call, turn by turn
# ---------------------------------------------------------------------------

CHANGE_COLUMNS = ["saved_at", "call", "action", "appointment", "patient", "phone", "doctor", "from", "to"]


def save_json(path: Path, value) -> None:
    """Write a new file, then swap it in, so stopping halfway can't leave a broken calendar."""
    new = path.with_name(path.name + ".new")
    new.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    new.replace(path)


def changes_file(out: Path) -> Path:
    """The list of changes only grows: every run adds rows. A file with other columns is left alone."""
    n, path = 1, out / "changes.csv"
    while path.exists():
        with path.open("r+", newline="", encoding="utf-8-sig", errors="replace") as f:  # r+ also finds out if Excel has it open
            if next(csv.reader(f), CHANGE_COLUMNS) == CHANGE_COLUMNS:
                break
        n += 1
        path = out / f"changes_{n}.csv"
    return path


def add_changes(path: Path, call_id: str, changes: list[dict]) -> None:
    new = not path.exists() or not path.stat().st_size
    with path.open("a", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Indian scripts
        writer = csv.DictWriter(f, fieldnames=CHANGE_COLUMNS)
        if new:
            writer.writeheader()
        for change in changes:
            writer.writerow({"saved_at": dt.datetime.now().isoformat(timespec="seconds"), "call": call_id, **change})


def keep_last_calendar(source: Path, target: Path) -> None:
    """This run starts from another calendar, so the one an earlier run saved gets a new name instead of being replaced."""
    if not target.exists() or target.resolve() == source.resolve() or target.read_bytes() == source.read_bytes():
        return
    kept, n = target.with_name(f"calendar_{dt.datetime.now():%Y%m%d-%H%M%S}.json"), 1
    while kept.exists():
        n += 1
        kept = target.with_name(f"calendar_{dt.datetime.now():%Y%m%d-%H%M%S}_{n}.json")
    kept.write_bytes(target.read_bytes())
    print(f"Note: this run starts from {source.name}. The calendar saved by the last run is kept as {kept.name}. "
          f"To carry on from it instead, use --calendar with that file.")


def answer(args) -> None:
    clinic = load_clinic(args.clinic)
    calls = json.loads(args.calls.read_text(encoding="utf-8"))["calls"]
    for call in calls:
        for n in range(1, len(call["turns"]) + 1):
            if not turn_file(args.audio, call, n).exists():
                raise ValueError(f"{turn_file(args.audio, call, n)} is missing. Run make-sample first.")
            check_recording(turn_file(args.audio, call, n))  # every file is opened before the first paid request
    data = json.loads(args.calendar.read_text(encoding="utf-8"))

    llm, replay, usage = None, {}, {"calls": 0, "tokens": 0}
    if args.llm:
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --no-llm.")
        import logging

        from openai import OpenAI
        logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
        llm_key = llm_api_key()
        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key, max_retries=0)
    else:
        replay = json.loads(args.replay.read_text(encoding="utf-8"))

    client = TimbreClient()
    tools = tool_specs(clinic)
    args.out.mkdir(parents=True, exist_ok=True)
    changes_path = changes_file(args.out)
    keep_last_calendar(args.calendar, args.out / "calendar.json")
    if clinic["today"] != "auto":
        print(f"Note: today is set to {clinic['today']} in {args.clinic.name}. For a real clinic, set it to \"auto\".")
    log, change_count, evon_turns = [], 0, {}
    billable, prisma_seconds, everything = 0, 0.0, b""
    gap = bytes(int(0.5 * RATE) * 2)
    for call in calls:
        calendar, saved = Calendar(data, clinic, call["phone"]), 0
        print(f"Call {call['id']} from {call['phone']}:")
        messages, code, conversation, status = [], "", b"", "open"
        for n in range(1, len(call["turns"]) + 1):
            audio = turn_file(args.audio, call, n)
            transcript, detected = transcribe(audio, clinic, client.api_key)
            prisma_seconds += seconds_of(audio)
            if not code:  # the language of the first turn is the language of the call
                code = pick_language(detected, transcript, clinic)
                messages = [{"role": "system", "content": system_prompt(clinic, code)}]
            messages.append({"role": "user", "content": transcript})
            if llm is not None:
                made, reply = evon_turn(llm, usage, messages, tools, calendar, code, clinic)
            else:
                record = replay[call["id"]][n - 1]
                code = record["language"]  # the dry run's fake Prisma always hears Hindi
                made, reply = replay_turn(record, calendar)
            evon_turns.setdefault(call["id"], []).append(
                {"language": code, "tool_calls": [{"name": c["name"], "arguments": c["arguments"]} for c in made],
                 "reply": reply})

            # Saved before the caller hears a word: a confirmation is only spoken for a change that is on disk.
            if len(calendar.changes) > saved:
                add_changes(changes_path, call["id"], calendar.changes[saved:])
                save_json(args.out / "calendar.json", data)
                change_count += len(calendar.changes) - saved
                saved = len(calendar.changes)

            # What the caller hears: a fixed template once the calendar changed, so dates and times can't drift.
            writes = [c for c in made if c["name"] in WRITES and c["result"].get("ok")]
            if any(c["name"] == "hand_to_staff" for c in made) or not reply and not writes:
                spoken, status = clinic["languages"][code]["say"]["handoff"], "handed to staff"
            elif writes:
                last = writes[-1]
                change = calendar.changes[-1]
                appt = next((a for a in data["appointments"] if a["id"] == change["appointment"]), None)
                if appt is None:  # cancelled: rebuild the details from the change log
                    day, time_ = change["from"].split()
                    appt = {"patient": change["patient"], "doctor": change["doctor"], "date": day, "time": time_}
                spoken, status = confirmation(WRITES[last["name"]], appt, clinic, code), WRITES[last["name"]]
            else:
                spoken = reply
            check_tags(spoken)
            reply_path = args.out / "calls" / call["id"] / f"reply_{n}.wav"
            client.synthesize(spoken, voice=clinic["languages"][code]["voice"], model=MODEL, language=code,
                              audio_config=AUDIO, output_file=reply_path)
            billable += len(spoken)

            print(f"  caller  {detected or '?':<6} {transcript}")
            for c in made:
                result = c["result"]
                outcome = "ok" if result.get("ok") else result.get("problem", "?")
                extra = result.get("free_slots") or result.get("nearest_free") or result.get("next_days_with_free_slots") or ""
                shown = ", ".join(str(v) for v in c["arguments"].values() if v != "")
                print(f"    tool  {c['name']}({shown}) -> {outcome} {extra}".rstrip())
            print(f"  clinic  {code:<6} {seconds_of(reply_path):4.1f}s  {' '.join(TAG_RE.sub('', spoken).split())}")
            log.append({"call": call["id"], "phone": call["phone"], "turn": n, "language": code, "detected": detected,
                        "transcript": transcript, "tool_calls": made, "evon_reply": reply, "spoken": spoken,
                        "reply_file": str(reply_path.relative_to(args.out)), "status": status})
            save_json(args.out / "calls.json", log)  # after every turn, so a stopped run keeps what happened
            save_json(args.out / "evon_turns.json", evon_turns)
            rate, pcm = read_wav(audio)
            if rate == RATE:  # caller, then the clinic's reply: one file to hear the whole call
                conversation += pcm + gap + read_wav(reply_path)[1] + gap
        if status == "open":  # the call ended with nothing booked, moved, cancelled or passed on
            status = log[-1]["status"] = "left open: staff should call back"
        write_wav(args.out / "calls" / call["id"] / "conversation.wav", conversation)
        everything += conversation + gap * 2
        print(f"  -> {status}")

    save_json(args.out / "calendar.json", data)
    save_json(args.out / "calls.json", log)
    if not changes_path.exists():
        add_changes(changes_path, "", [])  # no changes yet: just the headings
    write_wav(args.out / "conversation.wav", everything)
    print(f"Saved calendar.json, {changes_path.name}, calls.json and conversation.wav to {args.out}. "
          f"{change_count} change(s) to the calendar. Billable characters: {billable}. "
          f"Audio sent to Prisma: {prisma_seconds:.1f} s. Evon: {usage['calls']} calls, {usage['tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample callers with Timbre 3")
    m.add_argument("--calls", type=Path, default=HERE / "sample_calls.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_calls")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    a = sub.add_parser("answer", help="answer every call: Prisma, Evon with tools, Timbre")
    a.add_argument("--calls", type=Path, default=HERE / "sample_calls.json", help="who called, from which number")
    a.add_argument("--audio", type=Path, default=HERE / "sample_calls",
                   help="folder with CALL_ID/turn_N.wav for every call (16-bit mono, up to 30 s each)")
    a.add_argument("--clinic", type=Path, default=HERE / "clinic.json")
    a.add_argument("--calendar", type=Path, default=HERE / "calendar.json",
                   help="the calendar to start from; the updated one is written to --out")
    a.add_argument("--out", type=Path, default=HERE / "out")
    a.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays the tool calls saved in --replay instead of asking Evon (free)")
    a.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_calls", args.force)
        make_sample(args.calls, args.out)
    else:
        answer(args)


if __name__ == "__main__":
    run(main)
```

</details>
