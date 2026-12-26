# Pension form by voice at a help desk

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Let someone who can't read or type fill in a government form by speaking: a voice asks each question in Hindi, repeats names, numbers and choices back for a yes or no, skips the questions that don't apply, and passes anything unclear to the staff at the counter.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 49 seconds from Raghunath's application: he gives his age as 62, hears it repeated, says "no, 72", and confirms 72. He names a bank that isn't on the form, hears the list of banks, still can't pick one, and the voice says the staff will fill that answer in with him. Then he hears his receipt number.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹2.53 for the two sample applicants (1,255 characters spoken, 48 seconds listened to). Running it again costs only the listening, about ₹0.27, because every sentence the voice said is kept and reused. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. No coding, but making your own form means editing a settings file. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | Nothing for the sample: recordings of two made-up applicants are included, **no microphone**. For your own recordings: the free tool ffmpeg to convert them ([how](#add-your-own-applicants)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Put it on a kiosk](#put-it-on-a-kiosk)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

At the Jan Seva Kendra (a government help desk) in Laharpur, a made-up centre in Sitapur district, most people applying for the old-age pension can't read the form. Today an operator reads every question aloud and types the answers, one applicant at a time, while the queue waits. This program **asks the questions for them, in a clear voice, and fills the form as the person answers.** The operator only checks what the program flags.

**You give it:**

| What | What's in it | Example |
|---|---|---|
| **The form** ([pension_form.json](pension_form.json)) | Each question, the kind of answer it expects, what to say if the answer isn't clear, and which questions to skip. Also the sentences the voice says at the start, the end, and when it hands over. | `"question": "आपकी उम्र कितने साल है?"` ("How old are you?"), a number from 60 to 110 |
| **Recorded answers** | What each applicant said, one short recording per answer. Two sample applicants are included. | `sample_applicants/ramvati/turn_3.wav` says "अड़सठ साल" ("sixty-eight years") |

**For each question:**

| Step | Who does it | What happens |
|---|---|---|
| 1. Ask | **Timbre 3** (Gnani's text-to-speech: it turns written text into speech) | Speaks the question. Each sentence is made once and kept, so the next applicant hears it for free. |
| 2. Listen | **Prisma** (Gnani's speech-to-text: it turns speech into written text) | Writes down the answer. The words this question expects go with it, like the village names or the banks, so Prisma spells them the way your form does. |
| 3. Understand | **Plain rules in the program, no AI model** | Turns the answer into a value: "अड़सठ साल" becomes `68`, "ढाई हज़ार" ("two and a half thousand") becomes `2500`, "नौ आठ तीन..." becomes a mobile number, "औरत हूँ" ("I'm a woman") becomes `Female`. It checks the value too: an age must be 60 to 110, a mobile number must have 10 digits. |
| 4. Repeat back | **Timbre 3** | "आपने कहा, 68 साल। सही है?" ("You said 68 years. Is that right?") The person says yes, or no, or no with the right answer ("नहीं, बहत्तर साल"). A yes-or-no answer isn't repeated, and neither is one with `confirm` set to `false`, like gender in the sample. |
| 5. Hand over | **The program** | An answer that isn't understood twice, or is corrected twice, is **left for the staff**, not guessed. The voice tells the person so and moves on. |

**You get:**

| You get | What it is |
|---|---|
| **A receipt** for each applicant (`receipts/LHP-1042.txt`) | Every answer, and which ones the staff still need to fill in. Ready to print. |
| **A spreadsheet** (`applications.csv`) | One row per applicant for the back office, with `TO CHECK` where the staff must fill in. Opens in Excel. |
| **The saved form** (`applications/LHP-1042.json`) | Every value, with exactly what Prisma heard each time. |
| **A recording of each session** | The voice and the applicant, question by question. |

**Why no AI model?** The answers on a form like this are short: a name, a number, yes or no, one of a few choices. Rules read them the same way every time, cost nothing, and can't invent an answer. Anything the rules can't read goes to a person.

## Why is the sample in Hindi?

The sample help desk is in a Hindi-speaking district of Uttar Pradesh. The questions, the sentences the voice says and the options are all written in Hindi script, and the program's rules read Hindi answers.

| What | Written in | What to expect |
|---|---|---|
| **Hindi, in Hindi script** (`"language": "hi-IN"`) | The questions, hints and sentences under `say`, and each option's `spoken` name | **Recommended.** This is what the sample uses and what was tested. |
| **Hindi typed in English letters** | `"question": "aapki umar kitne saal hai?"` | **Not recommended, and not tested.** The voice may read it like English. |
| **Another Indian language** | Tamil, Bengali, Marathi and so on | **Not tested, and it needs code changes.** The rules know Hindi number words and Hindi yes and no; a developer adds the new language's words ([how](#other-languages)). |

**Why Hindi script and not English letters?** The voice reads exactly what you write. When a word is written in Hindi script, like `बेहटा`, every letter tells the voice how it should sound. The same word in English letters, `Behta`, can be read in more than one way, so the voice may guess wrong. **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `gaanv` in English letters and it turns into `गाँव` as you go. Paste the result into [pension_form.json](pension_form.json).

**Numbers are written as digits** in what the voice says (`68 साल`, `2500 रुपये`), and the voice reads them as Hindi numbers. A mobile number is the exception: the program spells it out digit by digit in Hindi words, so it is never read as one big number.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [fill_form.py](fill_form.py) | **The program itself.** You run this. It has two commands: `fill` (fill in the form for each applicant) and `make-sample` (make pretend applicants). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [pension_form.json](pension_form.json) | **The form:** the questions, the kind of answer each expects, the options, which questions to skip, the voice, and what it says at the start and end. | **Yes**, for your own form ([how](#describe-your-form)) |
| [sample_applicants.json](sample_applicants.json) | The two made-up applicants: their voice and every answer they give, in order. | Only to add your own test applicants ([how](#add-your-own-applicants)) |
| `sample_applicants/` | **The recordings of those answers**, one folder per applicant with `turn_1.wav`, `turn_2.wav` and so on. Next to each is a `.txt` file with the words it was made from. Ramvati and Raghunath are Timbre 3 voices, not real people. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The receipts, spreadsheet, saved forms, session recordings and the kept sentences (`voice_cache/`) are saved here. | No |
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

- **Windows:** open this folder (`44-voice-pension-form`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This runs the program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** Instead of listening, the pretend Prisma returns the words each recording was made from (the `.txt` file next to it). So the free test runs the real rules: every number, yes and no, name and choice is read exactly as in a real run. It tells you how many characters a real run would bill.

**4a. Test making the sample applicants.** The test recordings go into `out/test_applicants`, so the real ones in `sample_applicants/` are not touched:

**Windows:**

```powershell
python dry_run.py fill_form.py make-sample --out out/test_applicants
```

**Mac:**

```bash
python3 dry_run.py fill_form.py make-sample --out out/test_applicants
```

**You should see:**

```text
  ramvati    turn  1   1.9s  मेरा नाम रामवती देवी है।
  ramvati    turn  2   0.3s  हाँ।
  ramvati    turn  3   0.8s  अड़सठ साल।
  ...
Saved 32 recorded answers to out\test_applicants. Billable characters: 444
[dry run] 32 request(s), 444 billable characters
```

**4b. Test filling the form with those answers:**

**Windows:**

```powershell
python dry_run.py fill_form.py fill --audio out/test_applicants --out out/test
```

**Mac:**

```bash
python3 dry_run.py fill_form.py fill --audio out/test_applicants --out out/test
```

**You should see** both applicants, ending:

```text
Applicant ramvati (16 recorded answers):
  kiosk      10.6s  नमस्ते। मैं वृद्धावस्था पेंशन का फ़ॉर्म भरने में आपकी मदद करूँगी। ...
  kiosk       1.6s  अपना पूरा नाम बताइए।
  applicant          मेरा नाम रामवती देवी है।
  kiosk       2.4s  आपने कहा, रामवती देवी। सही है?
  applicant          हाँ।
    = name: रामवती देवी
  ...
  -> receipt LHP-1042, 1 answer(s) for staff
Saved applications.csv, applications, receipts and sessions to out\test. 2 form(s), 1 answer(s) for staff. Billable characters: 1255 (11 sentence(s) reused). Audio sent to Prisma: 48.5 s
[dry run] 58 request(s), 1255 billable characters
```

The audio files in `out/test` are just beeps, so the seconds are a guess; the real recordings are a little longer. On a Mac, the folder names show `/` instead of `\`.

### Step 5: Fill the form for the sample applicants

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The two sample applicants are already recorded in `sample_applicants/`, so you can go straight to filling the form:

**Windows:**

```powershell
python fill_form.py fill
```

**Mac:**

```bash
python3 fill_form.py fill
```

This took about 2 and a half minutes and cost about ₹2.53 the first time. Run it again and it costs about ₹0.27, because every sentence is reused from `out/voice_cache/`.

**You should see:**

| Line starts with | What it shows |
|---|---|
| `kiosk` | What the voice said, and how long it took to say. `(reused)` means the sentence was already made, so it cost nothing. |
| `applicant` | What Prisma heard the applicant say. |
| `=` | An answer that was understood and confirmed, as it is saved. |
| `!` | An answer left for the staff. |
| `->` | At the end of each applicant: the receipt number, and how many answers the staff still need to fill in. |

From a real run (Raghunath's part):

```text
Applicant raghunath (16 recorded answers):
  kiosk      11.3s  नमस्ते। मैं वृद्धावस्था पेंशन का फ़ॉर्म भरने में आपकी मदद करूँगी। ...  (reused)
  kiosk       2.0s  अपना पूरा नाम बताइए।  (reused)
  applicant          रघुनाथ प्रसाद।
  kiosk       3.5s  आपने कहा, रघुनाथ प्रसाद। सही है?
  applicant          हाँ जी।
    = name: रघुनाथ प्रसाद
  kiosk       2.1s  आपकी उम्र कितने साल है?  (reused)
  applicant          बासठ साल
  kiosk       3.1s  आपने कहा, 62 साल। सही है?
  applicant          नहीं, 72 साल।
  kiosk       3.4s  आपने कहा, 72 साल। सही है?
  applicant          हाँ
    = age: 72
  ...
  kiosk       1.8s  आप किस गाँव से हैं?  (reused)
  applicant          सरैय्या
  kiosk       3.0s  आपने कहा, सरैया। सही है?
  applicant          हाँ।
    = village: Saraiya
  kiosk       4.0s  आपका या घर के किसी सदस्य का मोबाइल नंबर बताइए।  (reused)
  applicant          9, 8, 7, 6, 5, 4, 3, 2, 1, 0।
  kiosk       6.6s  आपने कहा, नौ आठ सात छह पाँच, चार तीन दो एक शून्य। सही है?  (reused)
  applicant          हाँ
    = mobile: 9876543210
  ...
  kiosk       2.2s  आपका खाता किस बैंक में है?  (reused)
  applicant          सहकारी बैंक में है।
  kiosk      10.1s  माफ़ कीजिए, मैं समझ नहीं पाई। इनमें से एक बोलिए: स्टेट बैंक, बड़ौदा यूपी बैंक, पंजाब नेशनल बैंक या डाकघर।
  applicant          वही गाँव वाला सहकारी बैंक।
  kiosk       4.6s  कोई बात नहीं, यह जवाब हमारे कर्मचारी आपके साथ भरेंगे।
    ! bank: for staff
  ...
  kiosk      11.2s  धन्यवाद रघुनाथ प्रसाद जी। आपकी रसीद का नंबर 1042 है। 1 जवाब कर्मचारी के साथ भरने बाकी हैं। रसीद लेकर काउंटर पर जाइए।
  -> receipt LHP-1042, 1 answer(s) for staff
Saved applications.csv, applications, receipts and sessions to out. 2 form(s), 1 answer(s) for staff. Billable characters: 1255 (11 sentence(s) reused). Audio sent to Prisma: 48.5 s
```

**Every answer came out right, and the one bank that isn't on the form was left for the staff.** Prisma wrote some answers differently from how they were spoken: "बासठ" as words but "बहत्तर" as `72`, the mobile number one digit at a time, "सरैया" as `सरैय्या`, "तीन हज़ार" as `3,000`. The rules read all of these. The village matched because `सरैय्या` is listed as a `heard_as` spelling in the form.

### Step 6: Look at the results

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **receipts/LHP-1041.txt**, **receipts/LHP-1042.txt** | The slip for each applicant to take to the counter. | Any text editor, or print it. |
| **applications.csv** | One row per applicant, for the back office. | Double-click to open in Excel, or open it in Google Sheets. Hindi names show correctly. |
| **applications/LHP-1042.json** and so on | The full form: each value, its status (`ok`, `for_staff`, `skipped` or `not_answered`) and everything Prisma heard for it. | Any text editor. |
| **sessions/LHP-1042_raghunath.wav** and so on | One applicant's whole session: each question, their answer, the repeat-back. | Double-click it. |
| **all_sessions.wav** | Both sessions, one after the other. | Double-click it. |
| **log.json** | Every sentence said and every answer heard, in order. | Any text editor. |
| **voice_cache/** | Every sentence the voice has said, kept so it is never paid for twice. | You don't need to open it. Delete it to make every sentence again. |

`receipts/LHP-1042.txt` from the run above:

```text
JAN SEVA KENDRA, LAHARPUR, SITAPUR
Old-age pension application
Receipt LHP-1042   25 Dec 2026   (raghunath)
----------------------------------------
Name                      रघुनाथ प्रसाद
Age                       72
Gender                    Male
Village                   Saraiya
Mobile                    9876543210
Has bank account          Yes
Bank                      TO CHECK
Family income per month   3000
Gets another pension      No
----------------------------------------
To fill in with staff: Bank
```

`applications.csv` from the same run:

| receipt | applicant | Name | Age | Gender | Village | Mobile | Has bank account | Bank | Family income per month (Rs) | Gets another pension | to_check |
|---|---|---|---|---|---|---|---|---|---|---|---|
| LHP-1041 | ramvati | रामवती देवी | 68 | Female | Behta | 9876543210 | Yes | Baroda UP Bank | 2500 | No | |
| LHP-1042 | raghunath | रघुनाथ प्रसाद | 72 | Male | Saraiya | 9876543210 | Yes | TO CHECK | 3000 | No | Bank |

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Make the sample applicants again

You only need this if you change [sample_applicants.json](sample_applicants.json). It has Timbre 3 speak every answer (444 characters, about ₹0.80). Test it for free first with [Step 4a](#step-4-test-it-for-free).

**7a. Make the recordings.** Save them to a new folder, so the recordings that come with this cookbook in `sample_applicants/` stay as they are:

**Windows:**

```powershell
python fill_form.py make-sample --out out/sample_applicants
```

**Mac:**

```bash
python3 fill_form.py make-sample --out out/sample_applicants
```

**You should see** one line per answer, like the test in [Step 4a](#step-4-test-it-for-free), ending `Saved 32 recorded answers to ... Billable characters: 444`.

If you leave out `--out`, the program stops before it sends anything and says `sample_applicants is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**7b. Fill the form with the new recordings:**

**Windows:**

```powershell
python fill_form.py fill --audio out/sample_applicants
```

**Mac:**

```bash
python3 fill_form.py fill --audio out/sample_applicants
```

## Make it your own

> **Save every file as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.** Keep every comma, quote and bracket exactly as in the examples, or the program can't read the file.

### Describe your form

Open [pension_form.json](pension_form.json) in any text editor (Notepad, TextEdit, VS Code). The sample is a made-up old-age pension application with nine questions.

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `form` | The form's name, printed on the receipt. | `"Old-age pension application"` |
| `office` | Your office, printed on the receipt. | `"Jan Seva Kendra, Laharpur, Sitapur"` |
| `office_code` | A short code before each receipt number. | `"LHP"`, so receipts are `LHP-1041`, `LHP-1042` |
| `next_ref` | The number the first receipt gets. The program doesn't change this file. If the `--out` folder already has receipts, the next run carries on after the highest one, so no applicant's form is replaced. | `1041` |
| `language` | The language applicants speak, for Prisma and the voice. | `"hi-IN"` |
| `voice` | The Timbre 3 voice that asks the questions. | `"Vasudha"` ([the 13 voices](#the-13-voices)) |
| `topic` | One sentence about the conversation. It helps Prisma hear the words that matter. | `"An elderly person applying for an old-age pension ..."` |
| `say` | What the voice says at the start, the end, and in between ([below](#the-sentences-under-say)). | `"welcome": "नमस्ते। ..."` |
| `fields` | The questions, in the order they are asked ([below](#the-fields-of-one-question)). | `{"id": "age", "type": "number", ...}` |

#### The kinds of answer

Each question has a `type`. It decides how the answer is read and checked:

| `type` | What it reads | Example answer | Saved as |
|---|---|---|---|
| `name` | One to four words in Hindi script. "मेरा नाम ... है" ("my name is ...") and "जी" are left out. | "मेरा नाम रामवती देवी है।" | `रामवती देवी` |
| `number` | Digits or Hindi number words, with हज़ार (thousand), सौ (hundred), लाख (lakh), ढाई (two and a half), डेढ़ (one and a half) and साढ़े (and a half). Must be between `min` and `max`. | "ढाई हज़ार रुपये", "2,500" | `2500` |
| `phone` | A 10-digit Indian mobile number, as digits or Hindi digit words, said one by one or in pairs. "डबल सात" is 77. | "नौ आठ सात छह पाँच, चार तीन दो एक शून्य" | `9876543210` |
| `yes_no` | हाँ, जी, सही, ठीक for yes; नहीं, ना, ग़लत for no. "जी नहीं", "खाता ना है", "नाहीं" and "नइखे" are no; "है ना" at the end ("isn't it") is not. "पता नहीं", "मालूम नहीं", "शायद" ("don't know", "maybe") and an answer with both हाँ and नहीं are not understood, nor is a yes about something that has stopped ("हाँ, पहले मिलती थी", "जी, अब बंद हो गई"), and neither is "सुनाई नहीं दिया", "मैं समझी नहीं", "जी, फिर से बोलिए" or "जी क्या?": the question is asked again, then left for the staff. | "नहीं, कोई पेंशन नहीं मिलती।" | `No` |
| `choice` | One of the listed `options`, by its `spoken` name or any `heard_as` spelling. Two options in one answer, or none, is not understood. | "औरत हूँ, महिला।" | `Female` |

#### The fields of one question

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the question. | Lowercase letters, numbers and `_` only, like `monthly_income`. Every question needs a different one. |
| `label` | The name on the receipt and the spreadsheet column. | Any text, usually English. |
| `type` | The kind of answer ([above](#the-kinds-of-answer)). | `name`, `number`, `phone`, `yes_no` or `choice`. |
| `question` | What the voice asks. | Hindi script. One short sentence. |
| `hint` | What the voice says after "माफ़ कीजिए, मैं समझ नहीं पाई" ("sorry, I didn't understand") when the answer isn't clear. | Say how to answer, like "हाँ या नहीं बोलिए।" For a choice, list the options. |
| `unit` | `number` only: said after the value in the repeat-back. | `"साल"` gives "68 साल". Use `""` for none. |
| `min`, `max` | `number` only: the smallest and biggest answer allowed. | Whole numbers, without quotes. An answer outside them is asked again, then left for staff. |
| `options` | `choice` only: the answers to choose from ([example](#example-one-question-explained)). | Each has `value` (saved, in English), `spoken` (said and listened for, in Hindi script) and `heard_as` (other spellings, or `[]`). |
| `confirm` (optional) | Whether the answer is repeated back for a yes or no. | `true` by default, `false` for `yes_no`. Set `false` when the answer is hard to get wrong, like gender. |
| `ask_if` (optional) | Ask this question only when an earlier answer was something. | `{"field": "has_bank_account", "is": true}`. The earlier question must be a `yes_no` (use `true` or `false`) or a `choice` (use one of its `value`s). |
| `keyterms` (optional) | More words for Prisma to listen for. | A list in Hindi script. Options and yes and no are sent already. |

#### Example: one question, explained

The left side is exactly what's in [pension_form.json](pension_form.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "id": "bank",                                     -> its short name
  "label": "Bank",                                  -> on the receipt and the spreadsheet
  "type": "choice",                                 -> one of the options below
  "question": "आपका खाता किस बैंक में है?",              -> "Which bank is your account in?"
  "hint": "इनमें से एक बोलिए: स्टेट बैंक, ...",           -> said when the answer isn't one of them
  "ask_if": {"field": "has_bank_account", "is": true},  -> only asked if they said they have an account
  "options": [
    {"value": "Baroda UP Bank",                     -> saved in the spreadsheet
     "spoken": "बड़ौदा यूपी बैंक",                       -> said back, and listened for
     "heard_as": ["बड़ौदा", "ग्रामीण बैंक"]},             -> other ways people say it
    ...
  ]
}
```

So "बड़ौदा UP बैंक में" and "ग्रामीण बैंक" are both saved as `Baroda UP Bank`, and "सहकारी बैंक" ("the cooperative bank") is not on the list, so it is asked once more and then left for staff.

#### The sentences under `say`

| Sentence | When it's said | Placeholders |
|---|---|---|
| `welcome` | At the start. | none |
| `confirm` | After an answer is understood, to check it. | `{value}`: the answer, as it is said back |
| `again` | When an answer isn't understood. The question's `hint` follows it. | `{hint}` |
| `ask_again` | When the applicant says no to the repeat-back. | `{question}` |
| `staff` | When an answer is left for the staff. | none |
| `done` | At the end. | `{name}` (" रामवती देवी जी", or nothing if the name wasn't filled in), `{ref}`, `{pending}` |
| `pending_none` | Inside `done`, when every answer is filled in. | none |
| `pending_some` | Inside `done`, when some answers are left for staff. | `{count}` |

**All of them are needed.** The program refuses to start if one is missing or uses a placeholder it doesn't know, so an applicant never gets silence. You can add [audio tags](#add-feelings-with-audio-tags) like `<pauses>`. **Have a native speaker approve every sentence**, and make the voice's verbs match it: the sample voice is a woman (`करूँगी`, `पाई`).

#### A blank template to start from

Copy this into a new file, for example `my_form.json`, then replace the details. It has three questions, one of each common kind.

```json
{
  "form": "YOUR FORM NAME",
  "office": "YOUR OFFICE, PLACE",
  "office_code": "ABC",
  "next_ref": 1,
  "language": "hi-IN",
  "voice": "Vasudha",
  "topic": "A person filling in a government form at a help desk",
  "say": {
    "welcome": "नमस्ते। मैं आपका फ़ॉर्म भरने में मदद करूँगी।",
    "confirm": "आपने कहा, {value}। सही है?",
    "again": "माफ़ कीजिए, मैं समझ नहीं पाई। {hint}",
    "ask_again": "ठीक है, फिर से बताइए। {question}",
    "staff": "कोई बात नहीं, यह जवाब हमारे कर्मचारी आपके साथ भरेंगे।",
    "done": "धन्यवाद{name}। आपकी रसीद का नंबर {ref} है। {pending}",
    "pending_none": "आपका फ़ॉर्म पूरा भर गया है।",
    "pending_some": "{count} जवाब कर्मचारी के साथ भरने बाकी हैं।"
  },
  "fields": [
    {"id": "name", "label": "Name", "type": "name", "question": "अपना पूरा नाम बताइए।", "hint": "बस अपना नाम बोलिए।"},
    {"id": "members", "label": "Family members", "type": "number", "question": "आपके परिवार में कितने लोग हैं?", "hint": "गिनती बोलिए, जैसे पाँच।", "unit": "लोग", "min": 1, "max": 30},
    {"id": "has_ration_card", "label": "Has ration card", "type": "yes_no", "question": "क्या आपके पास राशन कार्ड है?", "hint": "हाँ या नहीं बोलिए।"}
  ]
}
```

**A missing comma is the most common mistake.** A comma goes between two items, but not after the last one in a list or a `{ }` block.

#### Check your form for free

**Windows:**

```powershell
python dry_run.py fill_form.py fill --form my_form.json --audio out/test_applicants --out out/test_mine
```

**Mac:**

```bash
python3 dry_run.py fill_form.py fill --form my_form.json --audio out/test_applicants --out out/test_mine
```

This checks your file before anything else: the voice, every tag, every question and sentence. The sample answers don't match your questions, so expect some answers `for staff` and a line saying some recordings were not used. **That's fine**: it means your file loaded. For a real test, [add your own applicants](#add-your-own-applicants).

### Add your own applicants

The easiest way is a separate file, so the sample stays as it is. Copy this into `my_applicants.json`. Write **every answer in the order it will be needed**, including each "हाँ" to a repeat-back:

```json
{
  "applicants": [
    {
      "id": "my_first_applicant",
      "language": "hi-IN",
      "voice": "Harshad",
      "turns": [
        "मेरा नाम रवि कुमार है।",
        "हाँ।",
        "पाँच लोग।",
        "हाँ।",
        "हाँ, है।"
      ]
    }
  ]
}
```

| Field | What it means | Rules |
|---|---|---|
| `id` | A name for the applicant. Their recordings go in a folder with this name. | Letters, numbers and `_` only. **Every applicant needs a different one.** |
| `language` | The language they speak. | Used by `make-sample`. |
| `voice` | The Timbre 3 voice that plays the applicant. | One of [the 13 voices](#the-13-voices). Pick a different voice from the form's. |
| `turns` | Every answer, in order. | One short sentence per turn. |

**The recordings are used in order.** If an answer is understood differently from what you planned (asked again, or not repeated back), the rest of the answers arrive at the wrong questions. The program then says `recorded answer(s) were not used`. Run [the free test](#step-4-test-it-for-free) first: it reads the same words the real run will hear.

**Record the answers.** Either let Timbre 3 speak them (test it for free first):

**Windows:**

```powershell
python dry_run.py fill_form.py make-sample --applicants my_applicants.json --out out/test_mine_audio
```

**Mac:**

```bash
python3 dry_run.py fill_form.py make-sample --applicants my_applicants.json --out out/test_mine_audio
```

Then for real:

**Windows:**

```powershell
python fill_form.py make-sample --applicants my_applicants.json --out out/my_applicants
```

**Mac:**

```bash
python3 fill_form.py make-sample --applicants my_applicants.json --out out/my_applicants
```

Or record real speech yourself. Put each answer in `out/my_applicants/<id>/turn_1.wav`, `turn_2.wav` and so on:

| Rule for each recording | Why |
|---|---|
| **WAV file, 16-bit, mono** | Other types are refused before anything is sent. |
| **Up to 30 seconds per answer** | One Prisma request takes up to 30 seconds. |
| **Recorded at 24,000 Hz** (best) | Answers at any other rate are still read, but left out of the session recordings. |

To convert a phone recording with the free tool [ffmpeg](https://ffmpeg.org/download.html), run this (the same command on Windows and Mac):

```bash
ffmpeg -i in.m4a -ac 1 -ar 24000 -sample_fmt s16 out/my_applicants/my_first_applicant/turn_1.wav
```

**Fill the form with them:**

**Windows:**

```powershell
python fill_form.py fill --form my_form.json --applicants my_applicants.json --audio out/my_applicants --out out/my_run
```

**Mac:**

```bash
python3 fill_form.py fill --form my_form.json --applicants my_applicants.json --audio out/my_applicants --out out/my_run
```

**The two sample applicants:**

| Applicant | Voice | What happens |
|---|---|---|
| `ramvati` | Lakshmi | A 68-year-old woman from Behta. She first says her son has the mobile number, is asked again with a hint, and then says it digit by digit. Every answer is filled in. |
| `raghunath` | Yashraj | A 72-year-old man from Saraiya. His age is heard as 62, he says "no, 72" and confirms it. His bank isn't on the form, so after two tries it is left for the staff. |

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The sample help desk speaks as **Vasudha**; the applicants are Lakshmi and Yashraj.

### Add feelings with audio tags

Put a tag in angle brackets where the voice should change. The sample's welcome pauses before explaining how to answer: `... आपकी मदद करूँगी। <pauses> नाम, अंक और विकल्प ...`. The effect lasts until the next tag or the end of the sentence.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<pause>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Tips for a spoken form

- **Repeat every answer back.** Prisma heard "बासठ" ("62") correctly, but the applicant had meant 72. Only the repeat-back caught it. A "no" with the right answer in it is taken straight away.
- **Use choices wherever you can.** A list of villages or banks is read far more reliably than free text, and its names go to Prisma as words to listen for.
- **Add `heard_as` spellings from real runs.** Prisma wrote सरैया as `सरैय्या`. Look in `applications/*.json` at what was heard, and add the spellings you see.
- **Say how to answer in the hint.** "दस अंकों का मोबाइल नंबर, एक एक अंक करके बोलिए" ("the ten-digit mobile number, one digit at a time") turned "my son has the number" into a number on the next try.
- **Two tries, then a person.** Asking a third time only frustrates people. The staff fill in what's left, with the rest of the form already done.

## Put it on a kiosk

- **Use a tablet with a headset or a push-to-talk button.** Record from the press until the button is let go, or until about a second of silence, then run the same steps on that recording: `transcribe`, `parse`, then play the next sentence.
- **Make the voice's sentences once.** Every question, hint and fixed sentence is kept in `voice_cache/`. Copy that folder to the kiosk, and only the repeat-backs and the receipt number need Timbre during the day.
- **Print the receipt** on a small receipt printer, and send the `applications.csv` row or the JSON to your back-office system. Keep the receipt counter there instead of `next_ref`, so numbers carry on between days.
- **Let the operator fix `TO CHECK` answers** with the applicant at the counter, using `applications/<receipt>.json`, which shows what was heard each time.

This was tested on recorded answers, **not** on a live kiosk or a real microphone in a noisy room.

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
| `Retrying (1 of 3): the connection to Timbre dropped. Waiting 3s.` | The connection to Gnani dropped. | Nothing. The program sends the sentence again by itself. |
| `Error: Could not reach the Timbre API: ...` | The connection dropped four times in a row. Sentences already made are kept in `out/voice_cache/`, so they are not paid for again. | Check your internet and run the same command again. |
| `Error: Prisma returned 503 on all 4 tries. Try again in a minute.` (or `Could not reach Prisma`) | Prisma was busy, and the program gave up after four tries. | Wait a minute and run it again. |
| `Expecting ',' delimiter`, `Expecting property name enclosed in double quotes` or another `Expecting ...` message | One of your JSON files has a missing or extra comma, quote or bracket. The line and column are in the message. | Compare it with the [blank template](#a-blank-template-to-start-from). A comma goes between items, but not after the last one. |
| `Error: ...turn_1.wav is missing. Run make-sample first.` | An applicant in the applicants file has no recording in the `--audio` folder. | Run [Step 7](#step-7-optional-make-the-sample-applicants-again) and pass `--audio out/sample_applicants` to `fill`, or add the recording yourself ([how](#add-your-own-applicants)). |
| `Error: sample_applicants is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was sent or charged. | Add `--out out/sample_applicants` ([Step 7](#step-7-optional-make-the-sample-applicants-again)). To replace the sample on purpose, add `--force`. |
| `! the recordings ended before the form was finished` | An applicant ran out of recorded answers. The rest of the form is left for staff. | Check the order of `turns` against the questions ([why](#add-your-own-applicants)). On a real kiosk, this is someone walking away. |
| `! N recorded answer(s) were not used` | The questions went differently from the recordings, for example because an answer was asked again. | Read the `applicant` lines to see where it changed, and fix the answer or the form. |
| `Error: Two applicants share an id in my_applicants.json. ...` | Two applicants have the same `id`. | Give every applicant their own `id`. |
| `Error: Applicant id 'my applicant' must be letters, numbers and _ only.` | An applicant `id` has a space or another sign. | Use a name like `my_applicant`. |
| `Error: turn_1.wav must be 16-bit mono WAV.` | A recording is stereo or in another WAV format. | Convert it with ffmpeg ([how](#add-your-own-applicants)). |
| `Error: could not read a WAV file (...). Use a 16-bit PCM .wav file.` | A recording isn't a real WAV file, for example an MP3 or M4A renamed to `.wav`. | Convert it with ffmpeg ([how](#add-your-own-applicants)). |
| `Error: turn_1.wav is 34 s; one request takes up to 30 s. Split the answer at a pause.` | A single answer is too long. | Cut it into two at a pause. |
| `Error: 'Vasudhaa' (voice) is not a voice this cookbook uses. Choose one of: ...` | A voice in the form or the applicants file is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Unknown audio tag(s) ['pause'] in ...` | A tag is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). Here, `<pauses>`. |
| `Error: "say" has no staff sentence.` | One of the sentences under `say` is missing or empty. | Add it. See [The sentences under `say`](#the-sentences-under-say). |
| `Error: "say" -> confirm has an unknown placeholder 'answer'. It can use: {value}.` | A sentence uses a word in curly brackets that the program doesn't fill in. | Use only the placeholders in [the table](#the-sentences-under-say). |
| `Error: The form has no fields. ...` | There are no questions under `fields`. | Add at least one ([fields](#the-fields-of-one-question)). |
| `Error: Field id 'Monthly Income' must be lowercase letters, numbers and _ only.` | A question `id` has capitals or spaces. | Use an id like `monthly_income`. |
| `Error: Two fields share the id 'name'. ...` | Two questions have the same `id`. | Give every question its own `id`. |
| `Error: mobile: type 'mobile' is not one of name, number, phone, yes_no, choice.` | A `type` is misspelled or not supported. | Use one of [the five kinds](#the-kinds-of-answer). |
| `Error: age: "hint" is empty.` (or `question`, `label`) | A question has an empty text. | Fill it in. |
| `Error: age: min and max must be whole numbers, with min no bigger than max.` | `min` or `max` has quotes around it, a decimal point, or they are the wrong way round. | Write them like `"min": 60, "max": 110`. |
| `Error: village: heard_as must be a list, like ["औरत"], or [] for none.` | `heard_as` is written as text instead of a list. | Put square brackets around it, or use `[]`. |
| `Error: gender: every option needs a "value" and a "spoken" name.` | An option is missing its value or its Hindi name. | Fill in both. |
| `Error: bank: ask_if names 'has_bank', which is not a field before it.` | `ask_if` points at a question that doesn't exist, or comes later. | Use the `id` of an earlier question. |
| `Error: bank: ask_if must name a yes_no or choice field before it, with "is" set to one of its answers: ...` | The `is` value isn't a possible answer of that question. | For a yes or no question, use `true` or `false` without quotes. For a choice, use one of its `value`s. |
| `Error: gender: confirm must be true or false, without quotes.` | `confirm` is written as text. | Write `"confirm": false`. |
| `Error: next_ref must be a whole number above 0.` | `next_ref` has quotes around it, or is 0. | Write it like `"next_ref": 1041`. |
| `Error: Missing field 'unit' in an input file. ...` (or another name) | A field is missing or misspelled in the form or the applicants file. | Compare your file with the tables in [Make it your own](#make-it-your-own). |
| A number question is always left for staff | The answer is outside `min` and `max`, or isn't a whole number. | Check `min` and `max`, and the `applicant` line to see what was heard. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| A question sounds wrong, or is read like English | It's typed in English letters. | Write it in Hindi script. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[question, from<br/>voice_cache or Timbre 3] --> B[applicant's<br/>answer, WAV]
  B --> C[Prisma:<br/>words, with this<br/>question's options<br/>as key terms]
  C --> D[rules: number,<br/>phone, yes or no,<br/>name, choice]
  D -- not understood --> E[hint, then ask again]
  E --> B
  D -- understood --> F[repeat back:<br/>सही है?]
  F -- yes --> G[saved]
  F -- no, with the<br/>right answer --> F
  F -- no --> E
  E -- second miss --> H[left for staff]
  G --> I[next question,<br/>or skip it by ask_if]
  H --> I
  I --> J[receipt, applications.csv,<br/>session recording]
```

Reading it left to right:

1. **Question.** The voice asks. The sentence comes from `voice_cache` if it was made before, otherwise from Timbre 3, and is then kept.
2. **Applicant's answer.** One recording of what they said.
3. **Prisma.** Writes down the words. The options and yes and no go with it as words to listen for.
4. **Rules.** The program reads the answer as a number, a phone number, a yes or no, a name, or one of the options, and checks it is allowed.
5. **Hint, then ask again.** If it isn't understood, the voice says sorry and how to answer.
6. **Repeat back.** If it is understood, the voice says it back and asks if it is right.
7. **Saved.** A yes saves it. A no with the right answer in it is repeated back again. A plain no asks the question again.
8. **Left for staff.** A second miss on the same question goes to the staff, and the voice says so.
9. **Next question.** Questions with `ask_if` are skipped when the earlier answer doesn't match.
10. **Receipt, spreadsheet, recording.** At the end, the voice says the receipt number and how many answers the staff must fill in.

## For developers: how the code works

Everything is in one file, [fill_form.py](fill_form.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake: Timbre requests get a beep as long as the text, Prisma requests get the `.txt` script next to the recording (or a fixed Hindi sentence if there is none). Runs `fill_form.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `norm()`, `NUMBERS`, `parse_number()`, `parse_phone()`, `parse_yes_no()`, `parse_name()`, `parse_choice()`, `parse()` | The rules that turn a Hindi answer into a value. Two numbers ("पाँच छह हज़ार"), or a yearly or daily amount where the question asks for a month, are asked again. |
| `spoken_value()` | How a value is said back: a phone number digit by digit in Hindi words, a choice by its Hindi name, a number with its unit. |
| `load_form()`, `load_applicants()` | Read the form and applicants files and check every question, option, rule, voice, tag and sentence before anything is sent. |
| `keyterms_for()`, `transcribe()` | Send one answer to Prisma with the words this question expects, retried when Prisma is busy or the connection drops. |
| `synthesize()`, `Voice` | Make one sentence with Timbre 3, retried when the connection drops, and keep it in `voice_cache` by a hash of the voice, language, model and text. |
| `fill_one()` | One applicant: ask, listen, read, repeat back, retry or hand over, skip by `ask_if`, and say the receipt number. |
| `receipt()`, `fill()`, `make_sample()`, `main()` | The receipt text, the two commands and the command-line options. |

### Make test applicants with Timbre 3

`make-sample` voices two made-up applicants from `sample_applicants.json` into `<out>/<applicant>/turn_N.wav` (444 billable characters) at 24 kHz, the same rate as the questions, so each session joins into one WAV. It also writes `turn_N.txt` with the words of each recording, which the free test reads back as the transcript. The shipped `sample_applicants/` is only replaced with `--force`.

### Hear each answer

Each answer goes to Prisma in one REST request. The words the question expects go in as `keyterms`:

```python
def keyterms_for(field: dict) -> list[str]:
    terms = ["हाँ", "नहीं"]
    if field["type"] == "choice":
        terms += [t for o in field["options"] for t in [o["spoken"], *o["heard_as"]] if re.search(r"[\u0900-\u097F]", t)]
    return terms + list(field.get("keyterms", []))
```

Prisma writes numbers as words or digits, and not always the same way in one session: "बासठ साल" but "नहीं, 72 साल", "3,000 रुपये", and a mobile number as `9876543210` or `9, 8, 7, 6, 5, 4, 3, 2, 1, 0`. The rules accept all of these.

### Read the answer with rules

`norm()` makes Hindi spelling comparable: it removes the nukta (the dot in ड़ and ज़), treats the two nasal marks (ँ and ं) as one, and drops punctuation. Then:

- **Numbers:** a table of the 100 Hindi number words (Hindi has a separate word for every number to 99), plus सौ, हज़ार and लाख as multipliers, डेढ़ and ढाई, and साढ़े, सवा and पौने before a number. Digits, Devanagari digits and `2,500` work too.
- **Phone numbers:** every number in the answer is written down in order, so single digits ("नौ आठ") and pairs ("अट्ठानबे तिरासी") both work, and "डबल" repeats the next one. `+91` and a leading `0` are removed. It must be 10 digits starting with 6 to 9.
- **Yes or no:** "जी नहीं", "नहीं, सही नहीं है" and "जी, पेंशन ना मिलती है" are no, and so are the Awadhi and Bhojpuri words in `NO` (नाहीं, नइखे, नाय). "ना" is ignored only as the last word after हाँ, है, हैं or हूँ ("ठीक है ना"). `dont_know()` finds "पता नहीं", "मुझे मालूम नहीं", "कह नहीं सकती" and "don't know"; those, "शायद", and an answer with both हाँ and नहीं give `None`, which means ask again. So do an answer that shows the person did not hear or understand (`not_heard()`: "आवाज़ नहीं आ रही", "क्या कहा") and a yes word inside a question or a "go on" (`asking()`: "जी क्या", "हाँ बोलिए", "जी?"). None of these is stored as a name, number or choice either. The rules know common wordings, not every one: in a trial, read the `heard` texts next to the saved answers and add the wordings they miss.
- **Choices:** each option's `spoken` name and `heard_as` spellings are matched as whole words. Exactly one option must match.
- **Names:** filler words like मेरा, नाम, है and जी are dropped. What's left must be one to four words in Hindi script, and not just "हाँ".

A value outside `min` and `max` counts as not understood.

### Repeat back, correct, or hand over

```python
yes = parse_yes_no(reply)
if yes:
    break
misses += 1
corrected = parse(field, reply) if yes is False else None  # "नहीं, बहत्तर साल" corrects it
if misses < 2 and corrected is not None and corrected != value:
    value = corrected
    continue
```

An answer not understood and a "no" to the repeat-back both count as a miss. The second miss on a question sends it to the staff. An answer of the `yes_no` kind isn't repeated back, because the answer already is a yes or no. A choice with `confirm` set to `false` isn't either, so one that turns the option down ("महिला नहीं") counts as not understood. "नहीं, औरत हूँ" is still an answer.

### Keep the voice's sentences

Every sentence is saved in `out/voice_cache/<hash>.wav`, named by a hash of the voice, language, model and text. The second applicant heard the welcome and all the questions from the cache (`(reused)`), and a second run of the sample made no Timbre requests at all.

### Other languages

The rules know Hindi: the number words in `NUMBER_LIST` and `OTHER_SPELLINGS`, the multipliers in `TIMES`, `HALVES` and `BEFORE`, the words in `YES`, `NO` and `NAME_FILLERS`, the Hindi digit names in `DIGIT_WORDS`, and the Hindi script check in `parse_name()`. For another language, add its words to those, write the form in that language's script and set `language`. Not tested.

You get:

- `out/receipts/<receipt>.txt`: the slip for each applicant.
- `out/applications.csv`: one row per applicant, added to across runs. If its columns no longer match the form's questions, it is kept under a dated name and a new one is started. It starts with a UTF-8 byte-order mark, so Excel opens it directly.
- `out/applications/<receipt>.json`: every field with its value, status and everything heard for it.
- `out/sessions/<receipt>_<applicant>.wav`, and `out/all_sessions.wav` for the last run.
- `out/log.json`: every sentence said and every answer heard in the last run, in order.
- `out/voice_cache/`: every sentence the voice has said.

### Commands and options

The program has two commands. Type the command name right after `fill_form.py`.

`make-sample`: voice the sample applicants with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--applicants` | `sample_applicants.json` | The applicants and their answers |
| `--out` | `sample_applicants` | Where to save the recordings. If `sample_applicants` is already there, the program stops instead of replacing it, so pass a new folder |
| `--force` | off | Replace the sample that comes with this cookbook |

`fill`: fill the form for every applicant with Timbre 3, Prisma and the rules.

| Option | Default | Meaning |
|---|---|---|
| `--applicants` | `sample_applicants.json` | Who applied, and how many answers each recorded |
| `--audio` | `sample_applicants` | Folder with `APPLICANT_ID/turn_N.wav` for every answer (16-bit mono, up to 30 s each) |
| `--form` | `pension_form.json` | The form |
| `--out` | `out` | Where to save everything, including `voice_cache` |

Defaults are found next to the script, so it runs from any folder.

## Privacy

A pension form holds a person's name, age, mobile number, bank and income. Tell applicants the questions are asked by a machine and that their voice is recorded, keep `out/` and the recordings on the centre's own computers, and delete recordings once the application is processed. The sample applicants and their numbers are made up.

## Cost

You pay for two things:

- **Timbre 3: each sentence the voice says, once.** The first run of the sample made 1,255 billable characters: the welcome, the nine questions, the hints, and every repeat-back. The second applicant reused 11 sentences, and a second run reuses all of them.
- **Prisma: the audio it listens to.** The 32 sample answers were 48.5 seconds in all, about 1.5 seconds each.

At the rates below, the first run of the two sample applicants comes to about ₹2.53: ₹2.26 Timbre and ₹0.27 Prisma. Running the sample again costs about ₹0.27, because only the listening is paid for. `make-sample` used 444 Timbre characters (₹0.80), once, and you don't need it to run the included samples. There is no AI model to pay for.

[Step 4](#step-4-test-it-for-free) tells you the characters before you spend anything.

The rates this cookbook uses:

| Service | What it does here | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Asks the questions and repeats the answers | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| **Prisma REST** (`prisma-v3.0`) | Hears every answer | ₹20 per hour of audio (about ₹0.33 a minute) |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 20 Dec 2026 with `prisma-v3.0` and `timbre-v3.0`, Python 3.14. Tested on recorded answers, not on a live kiosk. The applicants are Timbre 3 voices, not real people.

## Next steps

Other Gnani cookbooks that build on this one:

- **Hands-free data entry for field agents**, the same idea for an agent in the field, with Prisma realtime and Evon turning free answers into values
- **Clinic appointment booking by phone**, for a conversation that needs an AI model to decide what to do next
- **Front-desk phrasebook**, for approved spoken replies at a counter in several languages

<details>
<summary><strong>Full script</strong> (the whole of fill_form.py, for reading on the web)</summary>

```python fill_form.py
"""Fill in a government form by voice, with no AI model: Timbre 3 asks, Prisma listens, plain rules check every answer.

Make the sample applicants (Timbre 3 voices two made-up people answering the pension form):
    python3 fill_form.py make-sample
Fill the form for each applicant: Timbre asks each question, Prisma hears the answer, rules turn
it into a value, Timbre repeats it back for a yes or no, and anything unclear twice goes to staff:
    python3 fill_form.py fill --form pension_form.json --out out
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import os
import re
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

RATE = 24000  # the applicant's recordings and the kiosk's voice share it, so a session joins into one file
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


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


# ---------------------------------------------------------------------------
# Reading Hindi answers with plain rules: numbers, phone numbers, yes or no, names, choices
# ---------------------------------------------------------------------------

def norm(text: str) -> str:
    """Spelling-proof form of Hindi text: no nukta, one kind of nasal mark, no punctuation, lowercase."""
    text = unicodedata.normalize("NFC", text).replace("\u093c", "").replace("\u0901", "\u0902")
    text = re.sub(r"[।॥,.?!;:\-–—'\"()₹/]", " ", text.lower())
    return " ".join(text.split())


# 0 to 99 in Hindi, in order. Hindi has a separate word for every number up to 100.
NUMBER_LIST = (
    "शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस "
    "बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस "
    "पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस "
    "सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ "
    "इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर "
    "पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी "
    "अट्ठासी नवासी नब्बे इक्यानबे बानबे तिरानबे चौरानबे पंचानबे छियानबे सत्तानबे अट्ठानबे निन्यानबे"
).split()
OTHER_SPELLINGS = {"छः": 6, "छे": 6, "छ": 6, "जीरो": 0, "सुन्न": 0, "तेइस": 23, "चौसठ": 64, "उन्नासी": 79,
                   "पचानबे": 95, "इक्कावन": 51, "चव्वन": 54, "बहात्तर": 72}
NUMBERS = {norm(w): n for n, w in enumerate(NUMBER_LIST)} | {norm(w): n for w, n in OTHER_SPELLINGS.items()}
HALVES = {norm("डेढ़"): 1.5, norm("ढाई"): 2.5}
BEFORE = {norm("साढ़े"): 0.5, norm("सवा"): 0.25, norm("पौने"): -0.25}  # "साढ़े तीन हज़ार" is 3,500
TIMES = {norm("सौ"): 100, norm("हज़ार"): 1000, norm("हजार"): 1000, norm("लाख"): 100000}
DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
DIGIT_WORDS = ["शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ"]


def tokens(text: str) -> list[str]:
    text = re.sub(r"(?<=\d)[,\s](?=\d{3}\b)", "", text.translate(DEVANAGARI_DIGITS))  # "2,500" -> "2500"
    return norm(text).split()


def word_value(tok: str) -> float | None:
    if tok.isdigit():
        return int(tok)
    return NUMBERS.get(tok, HALVES.get(tok))


def parse_number(text: str) -> float | None:
    """'अड़सठ' -> 68, 'ढाई हज़ार' -> 2500, 'दो हज़ार पाँच सौ' -> 2500, '3,000' -> 3000.

    None for two numbers, such as 'पाँच छह हज़ार' (five or six thousand): adding them up would give 11,000."""
    total, current, before, seen, smallest = 0.0, 0.0, 0.0, False, float("inf")
    for tok in tokens(text):
        if tok in BEFORE:
            before = BEFORE[tok]
            continue
        value = word_value(tok)
        if value is not None:
            if current and value == current:  # "अड़सठ, अड़सठ साल": said twice
                continue
            if current and (current % 100 or value >= 100):
                return None
            current, before, seen = current + value + before, 0.0, True
        elif tok in TIMES:
            seen = True
            if current >= 100 or TIMES[tok] >= smallest:  # "सौ दो सौ", "दो हज़ार तीन हज़ार"
                return None
            if TIMES[tok] == 100:
                current = (current or 1) * 100
            else:
                total, current, smallest = total + (current or 1) * TIMES[tok], 0.0, TIMES[tok]
    return total + current if seen else None


def parse_phone(text: str) -> str | None:
    """'नौ आठ सात छह पाँच...' or '98765 43210' -> '9876543210'. 'डबल सात' is 77."""
    digits, double = "", False
    for tok in tokens(text):
        if tok in (norm("डबल"), "double"):
            double = True
            continue
        value = word_value(tok)
        if value is None or value != int(value):
            continue
        part = str(int(value))
        digits += part * 2 if double else part
        double = False
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return digits if re.fullmatch(r"[6-9]\d{9}", digits) else None


YES = {norm(w) for w in ("हाँ", "हा", "हाँजी", "जीहाँ", "जी", "सही", "ठीक", "बिल्कुल", "बिलकुल", "yes", "ok", "हम्म", "haan", "ji")}
# नाहीं, नइखे and नाय are how people say it in Awadhi, Bhojpuri and Braj.
NO = {norm(w) for w in ("नहीं", "नही", "नहि", "नहिं", "ना", "न", "नाहीं", "नाही", "नाहि", "नाय", "नइखे", "नईखे", "नइखै", "नइखीं",
                        "ग़लत", "मत", "no", "nahi", "nahin", "naahi", "nahee", "na", "naa")}
CLEAR_YES = {norm(w) for w in ("हाँ", "हा", "हाँजी", "जीहाँ", "yes", "haan")}  # not जी, सही or ठीक: "जी नहीं" and "सही नहीं" are plain noes

NOT = f"(?:{'|'.join(sorted(NO - {norm('ग़लत'), norm('मत'), 'no'}, key=len, reverse=True))})"
KNOW = "(?:पता|मालूम|याद|ध्यान|pata|maloom|yaad)"
DONT_KNOW_RE = re.compile(rf"(?<!\S)(?:{KNOW}(?: (?:ही|भी|तो|कुछ|बिल्कुल))? {NOT}|{NOT} {KNOW}|का पता|क्या पता"
                          rf"|(?:कह|बता) {NOT} (?:सक|पा)\S*|{NOT} (?:कह|बता) (?:सक|पा)\S*|समझ(?: (?:में|ही|कुछ))? {NOT}|{NOT} समझ\S*"
                          r"|(?:don t|not|dont) (?:know|sure|remember)|no idea"
                          r"|शायद|maybe|हो सकता|क्यों)(?!\S)")
# "है ना" and "हाँ ना" end a yes, like "isn't it". Anywhere else "ना" is a no: "पेंशन ना मिलती है".
TAG_END_RE = re.compile(rf"(?<=\s)({norm('हाँ')}|हा|है|हैं|{norm('हूँ')}) ना((?: (?:जी|बेटा|बेटी|भैया|भाई|साहब|मैडम))*)$")
NOTHING_ELSE_RE = re.compile(rf"(?<!\S)(?:और|बाकी) (?:कुछ|कोई)(?: भी)? {NOT}(?: है)?$")
FILLERS = {norm(w) for w in ("जी", "हमें", "हमको", "हमका", "मुझे", "मुझको", "हमारे", "पास", "बेटा", "बेटी", "भैया", "भाई", "साहब",
                             "मैडम", "अभी", "तो", "अरे", "बस")}


def dont_know(text: str) -> bool:
    """'पता नहीं', 'मालूम नइखे', 'याद नहीं', 'शायद', "I don't know": not an answer, and not a no."""
    return bool(DONT_KNOW_RE.search(norm(text)))


# The person did not hear or understand the question: say it again. "नहीं, फिर से बोलती हूँ" is not that, it is a no.
SAY = r"(?:बोल|बता|कह|दोहरा|सुना|पूछ)(?:िए|िये|इए|इये|ो|ओ|ें|एं|ना)"
AGAIN = rf"(?:फिर से|फिर|दोबारा|दुबारा|{norm('एक बार')}(?: और| फिर| फिर से)?|ठीक से|{norm('ज़ोर')} से|जोर से|धीरे|साफ|साफ साफ)"
NOT_HEARD_RE = re.compile(
    rf"(?<!\S)(?:{AGAIN} (?:\S+ )?(?:{SAY}|(?:बोल|बता|कह|दोहरा|सुना|पूछ) (?:दीजिए|दीजिये|दो|दें|देना))|दोहरा\S*"
    rf"|(?:फिर से|दोबारा|दुबारा|{norm('एक बार')} (?:और|फिर))(?: (?:जी|बेटा|भैया))?$"
    r"|(?:क्या|का|के) (?:कह|बोल|पूछ)\S*|क्या (?:मतलब|बात)|मतलब क्या"
    rf"|(?:सुनाई|सुनात) (?:\S+ ){{0,2}}?(?:{NOT}|कम)|(?:{NOT}|कम) (?:सुनाई|सुनात)|{NOT} (?:\S+ )?(?:सुना|सुने|सुनी|सुन पा\S*|समझ\S*)|(?:सुन|समझ) (?:नहीं |नही |ना )?पा\S* {NOT}|सुन {NOT}"
    rf"|(?:सुना|सुने|सुनी)(?: (?:ही|कुछ|तो))? {NOT}(?: (?:है|जी|बेटा|भैया|हमने|{norm('मैंने')}))*$|समझ(?:ा|ी|े|त)(?: (?:ही|कुछ|तो))? {NOT}"
    rf"|{norm('आवाज़')} (?:\S+ ){{0,2}}?{NOT}|(?:can t|cannot|couldn t|didn t|did not) (?:hear|understand)|pardon|say (?:it |that )?again|repeat)(?!\S)")
# With no नहीं in the answer, these make it a question or an "I'm listening", not a yes: "जी क्या", "हाँ बोलिए".
ASKING_RE = re.compile(rf"(?<!\S)(?:क्या|कौन|किसका|किसकी|कैसा|कैसी|कैसे|{norm('कहाँ')}|काहे|what|which|{SAY}|सुनिए|रुकिए|रुको|रुकिये|एक मिनट)(?!\S)")
# "आपने ठीक नहीं सुना, बहत्तर" corrects us; the person did hear.
YOU_MISHEARD_RE = re.compile(rf"(?<!\S)(?:आप|आपने) (?:(?:ठीक|सही|गलत|से|कुछ|{NOT}) )*(?:सुन|समझ)\S*(?: {NOT})?(?!\S)")


def not_heard(text: str) -> bool:
    """'सुनाई नहीं दिया', 'मैं समझी नहीं', 'फिर से बोलिए', 'क्या कहा': the question has to be asked again."""
    return bool(NOT_HEARD_RE.search(YOU_MISHEARD_RE.sub(" ", norm(text))))


def asking(text: str) -> bool:
    """'जी क्या', 'हाँ बोलिए', and a yes said as a question: 'जी?'."""
    parts = [norm(p) for p in re.split(r"[,।.?!]", text)]
    if any(re.search(r"(?<!\S)(?:है|हैं)(?!\S)", p) and not ASKING_RE.search(p) for p in parts):
        return False  # "खाता है क्या, हाँ है": one part is a plain answer
    return any(ASKING_RE.search(re.sub(r"(?<!\S)आगे \S+", " ", p)) for p in parts) or bool(
        re.search(r"(?<!\S)(?:का|हैलो|हेलो)$", norm(text)) or text.strip().endswith("?") and set(tokens(text)) <= YES)


def without_tag(text: str) -> str:
    """The answer without an "isn't it" at its end: 'औरत हूँ ना' -> 'औरत हूँ'."""
    return TAG_END_RE.sub(r"\1\2", f" {norm(text)}").strip()


# "ठीक है" is a yes, but "ठीक कर दीजिए" and "correct it" ask for a change.
PLEASE_FIX_RE = re.compile(r"(?:ठीक|सही)(?: से)? (?:कर|करो|करें|करिए|करिये|करना|कीजिए|कीजिये|करवा\S*)(?!\S)|\b(?:correct|fix|change) (?:it|that|this|my)\b", re.I)


# "हाँ, पहले मिलती थी, अब बंद हो गई" starts with a yes, but it isn't so any more. "पहले से है" (since before) is a yes.
NO_LONGER_RE = re.compile(r"(?<!\S)(?:बंद|बन्द|रुक (?:गई|गयी|गया|गए)|कट (?:गई|गयी|गया|गए)|छूट (?:गई|गयी|गया|गए)|खत्म|समाप्त"
                          r"|(?:पहले|पहिले)(?! (?:से|ही से))|\S*[तन](?:ा|ी|े)? (?:था|थी|थे|रहल|रही|रहा|रहे|रहै)"
                          r"|used to|no longer|stopped|closed)(?!\S)")


def parse_yes_no(text: str) -> bool | None:
    """'जी नहीं' and 'पेंशन ना मिलती है' are no. None if the person doesn't know, said both yes and no, or says yes
    about something that has stopped."""
    if dont_know(text) or not_heard(text) or PLEASE_FIX_RE.search(" ".join(tokens(text))):
        return None
    said = without_tag(text)
    if re.search(r"(?<!\S)(?:बा|बाटे|हौ) ना$", said):  # Bhojpuri "is, isn't it?" or "is not": ask again
        return None
    if (rest := NOTHING_ELSE_RE.sub("", said)) != said:  # "और कुछ नहीं" at the end
        # On its own it is a no. After "a widow's pension", a person must read the answer.
        return None if set(rest.split()) - FILLERS - NO else False
    words = set(said.split())
    if words & NO:
        # "है ना" in the middle can be either: "मिलती है ना राशन", "खाता है ना कोई"
        doubt = words & CLEAR_YES or not words & NO - {"ना"} and re.search(r"(?<!\S)(?:है|हैं) ना (?!है)", said)
        return None if doubt else False
    return True if words & YES and not asking(text) and not NO_LONGER_RE.search(said) else None


NAME_FILLERS = {norm(w) for w in ("मेरा", "मेरी", "नाम", "है", "हैं", "हूँ", "जी", "मैं", "का", "की", "के", "तो",
                                   "जी", "उनका", "उनकी", "जी।", "बताइए", "पूरा")}


def parse_name(text: str) -> str | None:
    """'मेरा नाम रामवती देवी है' -> 'रामवती देवी'. One to four words in Hindi script, no digits."""
    words = [w for w in re.sub(r"[।॥,.?!;:\-'\"()]", " ", text).split() if norm(w) not in NAME_FILLERS]
    if not 1 <= len(words) <= 4 or any(not re.fullmatch(r"[\u0900-\u097F]+", w) for w in words):
        return None
    if all(norm(w) in YES | NO for w in words):  # "हाँ" is an answer, not a name
        return None
    return " ".join(words)


def parse_choice(text: str, field: dict) -> str | None:
    """The one option whose name (or a heard_as spelling) is in the answer. None if no option, or two, match."""
    said = f" {norm(text)} "
    hits = {o["value"] for o in field["options"]
            if any(f" {norm(term)} " in said for term in [o["spoken"], *o["heard_as"]] if term.strip())}
    return hits.pop() if len(hits) == 1 else None


def turned_down(text: str, field: dict) -> bool:
    """True for 'महिला नहीं' or 'ना महिला', where the option is named only to say it is wrong. 'नहीं, औरत हूँ' is an answer."""
    said, no = f" {without_tag(text)} ", "|".join(map(re.escape, NO))
    names = "|".join(re.escape(norm(t)) for o in field["options"] for t in [o["spoken"], *o["heard_as"]] if t.strip())
    return dont_know(text) or bool(re.search(rf" (?:{names}) (?:\S+ )*(?:{no}) | (?:ना|न) (?:{names}) ", said))


MONTHLY_RE = re.compile(r"(?<!\S)(?:महीने|माह|मासिक|month)")
OTHER_PERIOD_RE = re.compile(r"(?<!\S)(?:सालाना|वार्षिक|साल (?:में|भर|का|की|के)|रोज(?:ाना)?|दिहाड़ी|दिहाडी|दिन (?:में|का|की|के)|हफ्ते|हफ्ता|yearly|a year|per year|daily|a day|weekly)(?!\S)")


def parse(field: dict, text: str):
    """The answer as a value for this field, or None when the rules can't be sure."""
    kind = field["type"]
    if kind == "yes_no":
        return parse_yes_no(text)
    if not_heard(text) or kind == "name" and (dont_know(text) or asking(text)):  # "पता नहीं" and "क्या" are not names
        return None
    if kind == "name":
        return parse_name(text)
    if kind == "phone":
        return parse_phone(text)
    if kind == "choice":
        return parse_choice(text, field)
    if MONTHLY_RE.search(norm(field["question"])) and OTHER_PERIOD_RE.search(norm(text)):
        return None  # "बारह हज़ार सालाना" answers a question about a month: ask again
    value = parse_number(text)
    if value is None or value != int(value) or not field["min"] <= value <= field["max"]:
        return None  # out of range is treated like a mishearing: asked once more, then left for staff
    return int(value)


def spoken_value(field: dict, value) -> str:
    """How the kiosk repeats a value back: digits read one by one for a phone, the option's Hindi name for a choice."""
    if field["type"] == "phone":
        return f"{' '.join(DIGIT_WORDS[int(d)] for d in value[:5])}, {' '.join(DIGIT_WORDS[int(d)] for d in value[5:])}"
    if field["type"] == "choice":
        return next(o["spoken"] for o in field["options"] if o["value"] == value)
    if field["type"] == "number":
        return f"{value} {field['unit']}".strip()
    if field["type"] == "yes_no":
        return "हाँ" if value else "नहीं"
    return str(value)


# ---------------------------------------------------------------------------
# The form file: checked in full before anything is sent
# ---------------------------------------------------------------------------

TYPES = ("name", "number", "phone", "yes_no", "choice")
SAYINGS = {"welcome": {}, "confirm": {"value": "x"}, "again": {"hint": "x"}, "ask_again": {"question": "x"},
           "staff": {}, "done": {"name": "x", "ref": "x", "pending": "x"}, "pending_none": {},
           "pending_some": {"count": 1}}


def load_form(path: Path) -> dict:
    form = json.loads(path.read_text(encoding="utf-8"))
    check_voice(form["voice"], "voice")
    say = form["say"]
    for key, sample in SAYINGS.items():
        if not say.get(key, "").strip():  # an applicant must never get silence because one sentence is missing
            raise ValueError(f"\"say\" has no {key} sentence.")
        try:
            say[key].format(**sample)
        except (KeyError, IndexError) as err:
            raise ValueError(f"\"say\" -> {key} has an unknown placeholder {err}. "
                             f"It can use: {', '.join('{' + s + '}' for s in sample) or 'none'}.") from None
        check_tags(say[key])
    fields = form["fields"]
    if not fields:
        raise ValueError("The form has no fields. Add at least one under \"fields\".")
    seen: dict[str, dict] = {}
    for field in fields:
        fid = field["id"]
        if not re.fullmatch(r"[a-z0-9_]+", fid):
            raise ValueError(f"Field id '{fid}' must be lowercase letters, numbers and _ only.")
        if fid in seen:
            raise ValueError(f"Two fields share the id '{fid}'. Give every field its own id.")
        if field["type"] not in TYPES:
            raise ValueError(f"{fid}: type '{field['type']}' is not one of {', '.join(TYPES)}.")
        for key in ("question", "hint", "label"):
            if not str(field[key]).strip():
                raise ValueError(f"{fid}: \"{key}\" is empty.")
        check_tags(field["question"])
        check_tags(field["hint"])
        if field["type"] == "number":
            if not all(isinstance(field[k], int) for k in ("min", "max")) or field["min"] > field["max"]:
                raise ValueError(f"{fid}: min and max must be whole numbers, with min no bigger than max.")
            field["unit"] = str(field["unit"])
        if field["type"] == "choice":
            if not field["options"]:
                raise ValueError(f"{fid}: \"options\" is empty. List at least two answers to choose from.")
            for option in field["options"]:
                if not option["spoken"].strip() or not str(option["value"]).strip():
                    raise ValueError(f"{fid}: every option needs a \"value\" and a \"spoken\" name.")
                if not isinstance(option["heard_as"], list):
                    raise ValueError(f"{fid}: heard_as must be a list, like [\"औरत\"], or [] for none.")
        if "confirm" in field and not isinstance(field["confirm"], bool):
            raise ValueError(f"{fid}: confirm must be true or false, without quotes.")
        field.setdefault("confirm", field["type"] != "yes_no")  # a yes or no needs no second yes or no
        if "ask_if" in field:
            cond = field["ask_if"]
            earlier = seen.get(cond["field"])
            if earlier is None:
                raise ValueError(f"{fid}: ask_if names '{cond['field']}', which is not a field before it.")
            allowed = [True, False] if earlier["type"] == "yes_no" else \
                [o["value"] for o in earlier["options"]] if earlier["type"] == "choice" else None
            if allowed is None or cond["is"] not in allowed or (earlier["type"] == "yes_no") != isinstance(cond["is"], bool):
                answers = "true or false, without quotes" if earlier["type"] == "yes_no" else \
                    ", ".join(f'"{a}"' for a in allowed or [])
                raise ValueError(f"{fid}: ask_if must name a yes_no or choice field before it, with \"is\" "
                                 f"set to one of its answers: {answers or 'true or false'}.")
        seen[fid] = field
    if not isinstance(form["next_ref"], int) or form["next_ref"] < 1:
        raise ValueError("next_ref must be a whole number above 0.")
    form["form"], form["office"], form["office_code"], form["language"], form["topic"]  # read once: a typo stops here
    return form


# ---------------------------------------------------------------------------
# Prisma: one REST request per answer, with the words this question expects as keyterms
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def read_wav(path: Path) -> tuple[int, bytes]:
    with wave.open(str(path)) as w:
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


def keyterms_for(field: dict) -> list[str]:
    """What this question's answer is likely to contain: its options, or yes and no."""
    terms = ["हाँ", "नहीं"]
    if field["type"] == "choice":
        terms += [t for o in field["options"] for t in [o["spoken"], *o["heard_as"]] if re.search(r"[\u0900-\u097F]", t)]
    return terms + list(field.get("keyterms", []))


def transcribe(path: Path, form: dict, field: dict, key: str) -> str:
    """One answer, up to 30 s, sent with the words this question expects."""
    import requests

    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. Split the answer at a pause.")
    data = {
        "model": STT_MODEL,
        "language_code": form["language"],
        "format": "transcribe",
        "topic": form["topic"],
        "keyterms": json.dumps(keyterms_for(field), ensure_ascii=False),
    }
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f)}, data=data, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the answer again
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


# ---------------------------------------------------------------------------
# The kiosk's voice: every sentence is made once and kept, so the questions cost nothing after the first person
# ---------------------------------------------------------------------------

def synthesize(client: TimbreClient, text: str, voice: str, language: str, path: Path) -> None:
    """client.synthesize, sent again when the connection drops (the client already retries empty audio and 5xx)."""
    for attempt in range(1, TRIES + 1):
        try:
            client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=path)
            return
        except TimbreError as err:
            if "Could not reach" not in str(err) or attempt == TRIES:
                raise
            print(f"  Retrying ({attempt} of {TRIES - 1}): the connection to Timbre dropped. Waiting {3 * attempt}s.")
            time.sleep(3 * attempt)


class Voice:
    def __init__(self, form: dict, cache: Path):
        self.client, self.form, self.cache = TimbreClient(), form, cache
        self.billable, self.reused = 0, 0

    def say(self, text: str) -> tuple[Path, bool]:
        check_tags(text)
        name = hashlib.sha1(f"{self.form['voice']}|{self.form['language']}|{MODEL}|{text}".encode()).hexdigest()[:16]
        path = self.cache / f"{name}.wav"
        if path.exists():
            self.reused += 1
            return path, True
        synthesize(self.client, text, self.form["voice"], self.form["language"], path)
        self.billable += len(text)
        return path, False


# ---------------------------------------------------------------------------
# One applicant at the kiosk: ask, hear, check, repeat back, and hand over what isn't clear
# ---------------------------------------------------------------------------

class OutOfTurns(Exception):
    """The recordings ran out before the form was finished (on a real kiosk: the applicant walked away)."""


def fill_one(form: dict, person: dict, audio_dir: Path, voice: Voice, key: str, ref: int, stats: dict) -> dict:
    say, turns, events = form["say"], iter(range(1, len(person["turns"]) + 1)), []
    gap = bytes(int(0.5 * RATE) * 2)
    session = b""

    def speak(text: str) -> None:
        nonlocal session
        path, reused = voice.say(text)
        session += read_wav(path)[1] + gap
        events.append({"who": "kiosk", "text": text, "file": path.name})
        print(f"  kiosk     {seconds_of(path):5.1f}s  {' '.join(TAG_RE.sub('', text).split())}"
              f"{'  (reused)' if reused else ''}")

    def listen(field: dict) -> str:
        nonlocal session
        n = next(turns, None)
        if n is None:
            raise OutOfTurns
        path = audio_dir / person["id"] / f"turn_{n}.wav"
        heard = transcribe(path, form, field, key)
        stats["prisma_seconds"] += seconds_of(path)
        rate, pcm = read_wav(path)
        if rate == RATE:
            session += pcm + gap
        events.append({"who": "applicant", "turn": n, "heard": heard})
        print(f"  applicant          {heard}")
        return heard

    def ask(field: dict, entry: dict) -> None:
        """Ask until the answer is clear and confirmed. Two misses (not understood, or a 'no') go to staff."""
        prompt, misses = field["question"], 0
        while misses < 2:
            speak(prompt)
            heard = listen(field)
            entry["heard"].append(heard)
            value = parse(field, heard)
            if field["type"] == "choice" and not field["confirm"] and turned_down(heard, field):
                value = None  # "महिला नहीं" is not "महिला", and nobody would hear it repeated
            if value is None:
                misses += 1
                prompt = say["again"].format(hint=field["hint"])
                continue
            while field["confirm"]:
                speak(say["confirm"].format(value=spoken_value(field, value)))
                reply = listen(field)
                entry["heard"].append(reply)
                yes = parse_yes_no(reply)
                if yes:
                    break
                misses += 1
                corrected = parse(field, reply) if yes is False else None  # "नहीं, बहत्तर साल" corrects it
                if misses < 2 and corrected is not None and corrected != value:
                    value = corrected
                    continue
                value = None
                break
            if value is not None:
                entry.update(status="ok", value=value)
                print(f"    = {field['id']}: {value}")
                return
            prompt = say["ask_again"].format(question=field["question"])
        entry["status"] = "for_staff"
        speak(say["staff"])
        print(f"    ! {field['id']}: for staff")

    answers: dict[str, dict] = {}
    speak(say["welcome"])
    try:
        for field in form["fields"]:
            fid, cond = field["id"], field.get("ask_if")
            if cond and answers.get(cond["field"], {}).get("value") != cond["is"]:
                answers[fid] = {"status": "skipped", "value": None, "heard": []}
                continue
            answers[fid] = {"status": "not_answered", "value": None, "heard": []}
            ask(field, answers[fid])
    except OutOfTurns:
        print("    ! the recordings ended before the form was finished")
    for field in form["fields"]:  # anything never reached is left for staff
        answers.setdefault(field["id"], {"status": "not_answered", "value": None, "heard": []})

    pending = [f for f in form["fields"] if answers[f["id"]]["status"] in ("for_staff", "not_answered")]
    name = answers.get("name", {}).get("value")
    done = say["done"].format(name=f" {name} जी" if name else "", ref=ref,
                              pending=say["pending_some"].format(count=len(pending)) if pending else say["pending_none"])
    speak(done)
    left = len(person["turns"]) - sum(1 for e in events if e["who"] == "applicant")
    if left:
        print(f"    ! {left} recorded answer(s) were not used: the questions went differently from the recordings")
    return {"answers": answers, "pending": [f["label"] for f in pending], "events": events, "session": session}


# ---------------------------------------------------------------------------
# make-sample: two applicants, voiced by Timbre 3
# ---------------------------------------------------------------------------

def load_applicants(path: Path) -> list[dict]:
    people = json.loads(path.read_text(encoding="utf-8"))["applicants"]
    ids = [p["id"] for p in people]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Two applicants share an id in {path.name}. Give every applicant their own id.")
    for person in people:
        if not re.fullmatch(r"[A-Za-z0-9_]+", person["id"]):
            raise ValueError(f"Applicant id '{person['id']}' must be letters, numbers and _ only.")
        if not person["turns"]:
            raise ValueError(f"Applicant {person['id']} has no turns.")
    return people


def make_sample(path: Path, out: Path) -> None:
    people = load_applicants(path)
    for person in people:
        check_voice(person["voice"], person["id"])
        for text in person["turns"]:
            check_tags(text)
    client, billable = TimbreClient(), 0
    for person in people:
        for n, text in enumerate(person["turns"], start=1):
            wav = out / person["id"] / f"turn_{n}.wav"
            synthesize(client, text, person["voice"], person["language"], wav)
            wav.with_suffix(".txt").write_text(text + "\n", encoding="utf-8")  # what the recording says
            billable += len(text)
            print(f"  {person['id']:<10} turn {n:>2}  {seconds_of(wav):4.1f}s  {text}")
    print(f"Saved {sum(len(p['turns']) for p in people)} recorded answers to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# fill: every applicant, then the spreadsheet, the saved forms and the receipts
# ---------------------------------------------------------------------------

def shown(field: dict, entry: dict) -> str:
    """The value as the back office reads it: English option names, yes or no, digits."""
    if entry["status"] == "skipped":
        return "-"
    if entry["status"] != "ok":
        return "TO CHECK"
    value = entry["value"]
    return ("Yes" if value else "No") if field["type"] == "yes_no" else str(value)


def receipt(form: dict, code: str, person: str, result: dict) -> str:
    """The slip the kiosk prints for the applicant to take to the counter."""
    today = datetime.date.today().strftime("%d %b %Y")
    lines = [form["office"].upper(), form["form"], f"Receipt {code}   {today}   ({person})", "-" * 40]
    for field in form["fields"]:
        entry = result["answers"][field["id"]]
        if entry["status"] != "skipped":
            lines.append(f"{field['label'][:24]:<26}{shown(field, entry)}")
    lines += ["-" * 40, f"To fill in with staff: {', '.join(result['pending']) or 'nothing'}"]
    return "\n".join(lines) + "\n"


def open_list(path: Path, columns: list[str]) -> None:
    """Get a list such as applications.csv ready before the first paid request. Rows from earlier runs stay in it.
    If someone changed its columns, that file is kept under a new name and a new list is started."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        try:
            with open(path, newline="", encoding="utf-8-sig") as f:
                same = next(csv.reader(f), None) == columns
        except UnicodeDecodeError:  # saved by a spreadsheet program in another encoding
            same = False
        if same:
            ends_well = path.read_bytes().endswith(b"\n")
            with open(path, "ab") as f:  # also fails here, before anything is paid for, if the file is locked
                f.write(b"" if ends_well else b"\r\n")
            return
        kept, n = path.with_name(f"{path.stem}_{datetime.datetime.now():%Y%m%d-%H%M%S}{path.suffix}"), 1
        while kept.exists():
            n += 1
            kept = path.with_name(f"{path.stem}_{datetime.datetime.now():%Y%m%d-%H%M%S}_{n}{path.suffix}")
        path.rename(kept)
        print(f"Note: the columns of {path.name} were changed, so it is kept as {kept.name} and a new {path.name} is started.")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Hindi
        csv.writer(f).writerow(columns)


def add_row(path: Path, columns: list[str], row: dict) -> None:
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=columns).writerow(row)


def first_column(paths) -> list[str]:
    """The first value of every row in these lists, to see which numbers earlier runs gave out."""
    found = []
    for path in paths:
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
            found += [row[0].strip() for row in csv.reader(f) if row]
    return found


def next_receipt(form: dict, out: Path) -> int:
    """The number after the highest receipt already in this folder, so two people never hold the same receipt."""
    used = [p.stem for p in [*(out / "applications").glob("*.json"), *(out / "receipts").glob("*.txt")]]
    used += first_column(out.glob("applications*.csv"))
    office = re.escape(form["office_code"])
    used = [int(m[1]) for code in used if (m := re.fullmatch(office + r"-([0-9]+)", code))]
    if not used or max(used) < form["next_ref"]:
        return form["next_ref"]
    print(f"Note: {out} already has receipts up to {form['office_code']}-{max(used)}. They are kept, and this run starts at "
          f"{form['office_code']}-{max(used) + 1}. To start a separate list, use another --out folder.")
    return max(used) + 1


def fill(args) -> None:
    form = load_form(args.form)
    people = load_applicants(args.applicants)
    for person in people:
        for n in range(1, len(person["turns"]) + 1):
            if not (args.audio / person["id"] / f"turn_{n}.wav").exists():
                raise ValueError(f"{args.audio / person['id'] / f'turn_{n}.wav'} is missing. Run make-sample first.")

    voice = Voice(form, args.out / "voice_cache")
    stats = {"prisma_seconds": 0.0}
    rows, log, everything, ref = [], [], b"", next_receipt(form, args.out)
    columns = ["receipt", "applicant", *[f["label"] for f in form["fields"]], "to_check"]
    open_list(args.out / "applications.csv", columns)
    for person in people:
        print(f"Applicant {person['id']} ({len(person['turns'])} recorded answers):")
        result = fill_one(form, person, args.audio, voice, voice.client.api_key, ref, stats)
        code = f"{form['office_code']}-{ref}"
        answers = result["answers"]
        saved = {"receipt": code, "applicant": person["id"], "form": form["form"], "office": form["office"],
                 "date": datetime.date.today().isoformat(), "to_check": result["pending"],
                 "fields": {f["id"]: {"label": f["label"], **answers[f["id"]]} for f in form["fields"]}}
        (args.out / "applications").mkdir(parents=True, exist_ok=True)
        (args.out / "applications" / f"{code}.json").write_text(
            json.dumps(saved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (args.out / "receipts").mkdir(parents=True, exist_ok=True)
        (args.out / "receipts" / f"{code}.txt").write_text(receipt(form, code, person["id"], result), encoding="utf-8")
        rows.append({"receipt": code, "applicant": person["id"],
                     **{f["label"]: shown(f, answers[f["id"]]) for f in form["fields"]},
                     "to_check": "; ".join(result["pending"])})
        add_row(args.out / "applications.csv", columns, rows[-1])  # saved one by one, so a later failure loses no form
        log.append({"applicant": person["id"], "receipt": code, "events": result["events"]})
        write_wav(args.out / "sessions" / f"{code}_{person['id']}.wav", result["session"])
        everything += result["session"] + bytes(RATE * 2)
        print(f"  -> receipt {code}, {len(result['pending'])} answer(s) for staff")
        ref += 1

    (args.out / "log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_wav(args.out / "all_sessions.wav", everything)
    staff = sum(len(r["to_check"].split("; ")) for r in rows if r["to_check"])
    print(f"Saved applications.csv, applications, receipts and sessions to {args.out}. {len(rows)} form(s), "
          f"{staff} answer(s) for staff. Billable characters: {voice.billable} ({voice.reused} sentence(s) reused). "
          f"Audio sent to Prisma: {stats['prisma_seconds']:.1f} s")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample applicants with Timbre 3")
    m.add_argument("--applicants", type=Path, default=HERE / "sample_applicants.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_applicants")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    f = sub.add_parser("fill", help="fill the form for every applicant: Timbre asks, Prisma hears, rules check")
    f.add_argument("--applicants", type=Path, default=HERE / "sample_applicants.json")
    f.add_argument("--audio", type=Path, default=HERE / "sample_applicants",
                   help="folder with APPLICANT_ID/turn_N.wav for every answer (16-bit mono, up to 30 s each)")
    f.add_argument("--form", type=Path, default=HERE / "pension_form.json")
    f.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_applicants", args.force)
        make_sample(args.applicants, args.out)
    else:
        fill(args)


if __name__ == "__main__":
    run(main)
```

</details>
