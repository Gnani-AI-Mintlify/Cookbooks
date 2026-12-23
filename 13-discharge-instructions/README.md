# Discharge instructions in the patient's language

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a doctor's discharge notes into slow, clear audio in the patient's own language, plus a printed sheet with a QR code that plays it.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 45 seconds: the opening and the first two medicines, each said twice. The full file is 90 seconds.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time, plus the time a clinician needs to read the translation |
| **Cost** | About ₹1.73 for the sample pack (₹1.68 for the voice, about ₹0.05 for the translation) |
| **Difficulty** | Intermediate. There are three separate commands, and a person checks the text between them. |
| **Language of the sample** | The notes are written in **English**. The patient hears and reads **Hindi**, in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | A **clinician who reads the patient's language**, to check and approve the translation, and a **web browser** to print the sheet. |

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
11. [Use it at the discharge desk](#use-it-at-the-discharge-desk)
12. [Safety and privacy](#safety-and-privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

Patients often go home with instructions in a language or handwriting they can't read. This gives them the same instructions to **hear again at home, as many times as they need.**

**You give it one small file:**

| File | What's in it | Example |
|---|---|---|
| **The discharge notes** ([discharge.json](discharge.json)), in English | The medicines (name, dose, morning/afternoon/night, before or after food, how many days), care steps, warning signs and the next visit. | `{"name": "Metformin 500 mg", "dose": "1 tablet", "times": ["morning", "night"], ...}` |

**Then it works in three stages, with a person in the middle:**

| Stage | Who | What happens |
|---|---|---|
| **1. Draft** | Nurse or discharge desk | The notes go to **Evon**, Gnani's AI writing model, which translates them into simple Hindi (or another Indian language). The program checks that every number in the translation matches the English, and flags any line where it doesn't. |
| **2. Approve** | Clinician | A clinician who reads that language opens the translation, fixes anything that reads wrong, and approves it with their name. The program records a "fingerprint" of the exact approved text. |
| **3. Render** | Discharge desk | **Only approved text is voiced.** Each line is sent to Gnani's text-to-speech service (called **Timbre 3**), which turns written text into speech. It reads slowly, and says each medicine twice. |

**You get:**

| You get | What it is |
|---|---|
| **Audio** | One file with everything (`discharge_audio.wav`), plus one short file per instruction, so a patient can replay just one medicine. |
| **A printable sheet** (`discharge_sheet.html`) | A web page you open in a browser and print. It has a medicine-time grid, care steps, warning signs in a red box, the next visit and a QR code that links to the audio. |
| **A list of every track** (`manifest.json`) | For an app or the hospital record. |

**No Evon access?** You can still try the render stage with an already-approved sample. See [Step 8](#step-8-make-the-audio-and-the-sheet).

## Why is the sample in Hindi?

**Why Hindi?** Hindi is spoken by patients across much of India, and Timbre 3 is built for Indian languages. So the sample is a typical discharge for a patient with diabetes and high blood pressure, translated into simple Hindi.

**Why are the notes in English?** Doctors in India usually write notes in English. The program builds every sentence from the English fields, so the doctor's numbers stay exact, and then has them translated.

**Why Hindi script and not English letters?** The voice reads exactly what it's given. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("subah aur raat ko") can be read in more than one way, so the voice may guess wrong. Evon is told to write in the patient's own script. **When the clinician fixes a line, they should keep it in that script too.**

**What was tested:** the whole pipeline (draft, approve, render) with **Hindi** only.

**Which patient languages you can choose, and what to expect:**

| Patient's language | Set `language` in [discharge.json](discharge.json) to | What to expect |
|---|---|---|
| **Hindi** | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **Indian English** | `en-IN` | The program accepts it. **Not tested.** |
| Tamil, Telugu, Kannada, Malayalam, Marathi, Bengali, Gujarati, Punjabi | `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `bn-IN`, `gu-IN`, `pa-IN` | The program accepts them, and Evon is asked to write in that language's script. **Not tested.** A clinician who reads the language must check every line, as always. Try one short set of notes first. |
| Any other language | | **Not accepted.** The program stops with `Language ... is not in LANGUAGE_NAMES`. |

**Numbers stay as digits.** Unlike most audio scripts, here every number is written with the digits 0 to 9 (`500`, not "five hundred"), in the English and in the translation. That's how the program checks that no dose or day count changed in translation.

> **Tip: fixing a line in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `subah` in English letters and it turns into `सुबह` as you go. Paste the result into the file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_discharge_pack.py](make_discharge_pack.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the render stage against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [discharge.json](discharge.json) | **The doctor's notes in English**, written as separate fields. Demo content, not medical advice. | **Yes, for each patient**, with a new `--out` folder each time ([how](#write-the-notes-for-a-patient)) |
| [sample_approved.json](sample_approved.json) | **A translated and approved example**, so you can try the render stage without Evon. Its approver is marked `DEMO ONLY`. | No |
| [sheet_template.html](sheet_template.html) | **The design of the printed sheet.** | Only to change how the sheet looks ([how](#change-the-printed-sheet)) |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the finished audio sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. `out/discharge/` holds the draft, the audio, the sheet and the manifest. | You edit `out/discharge/draft.json` in [Step 6](#step-6-a-clinician-reads-and-fixes-the-draft) |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things, plus a clinician and a browser. If you have already done points 1 to 3 for another cookbook, skip to [point 4](#4-a-clinician-and-a-web-browser).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **For the translation step, your key also needs Evon access.**

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`13-discharge-instructions`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

### 4. A clinician and a web browser

| What | Why |
|---|---|
| **A clinician who reads the patient's language** | To check and approve each set of instructions. **The program will not voice or print anything that hasn't been approved.** |
| **A web browser** (Chrome, Edge, Firefox or Safari) | To open and print the sheet. |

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

No quotes and no spaces. **Leave the Evon lines (`LLM_BASE_URL` and `LLM_MODEL`) as they are:** the same Gnani key works for Evon. To use a different AI service, see [Use another AI model instead of Evon](#use-another-ai-model-instead-of-evon). **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

**Where to type this:** in the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This runs the render stage against a pretend version of Gnani's service, using the approved sample ([sample_approved.json](sample_approved.json)). **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill. (The pretend service can't translate, so the draft stage isn't part of this test.)

**Windows:**

```powershell
python dry_run.py make_discharge_pack.py render --draft sample_approved.json --out out/test_discharge
```

**Mac:**

```bash
python3 dry_run.py make_discharge_pack.py render --draft sample_approved.json --out out/test_discharge
```

**You should see** one line per track, then:

```text
  intro                7.6s  ये आपके डिस्चार्ज निर्देश हैं। कृपया ध्यान स
  medicines_header     1.0s  आपकी दवाएं।
  medicine_1          16.4s  मेटफॉर्मिन 500 मिलीग्राम। सुबह और रात को, खा
  ...
  follow_up            6.5s  7 दिसंबर को मेडिसिन ओपीडी में आएं और अपनी शु
  QR points at https://hospital.example/discharge/Pt-1pmKu-DZY. Host discharge_audio there, or pass --audio-url.
Saved 13 tracks, discharge_audio.wav (94.2 s), discharge_sheet.html and manifest.json to out\test_discharge. Billable characters: 934
[dry run] 13 request(s), 934 billable characters
```

The code at the end of the `QR points at` address is random, so yours will differ. (On a Mac the folder in the `Saved` line is `out/test_discharge`.)

The audio files in `out/test_discharge` are just beeps, because nothing was really sent. That's expected. **The sheet is real, though:** open `out/test_discharge/discharge_sheet.html` in your browser to see what a patient gets.

### Step 5: Translate the notes (draft)

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This sends the notes in [discharge.json](discharge.json) to Evon and saves the translation in `out/discharge/draft.json`. A nurse or the discharge desk usually runs this.

**Windows:**

```powershell
python make_discharge_pack.py draft
```

**Mac:**

```bash
python3 make_discharge_pack.py draft
```

It takes a few seconds and costs about ₹0.05. **You should see** one line per piece of text, with `ok` or `CHECK`:

```text
  intro              ok          ये आपके डिस्चार्ज निर्देश हैं। कृपया ध्यान से सुने
  medicines_header   ok          आपकी दवाएं।
  medicine_1         ok          मेटफॉर्मिन 500 मिलीग्राम। सुबह और रात को, खाने के 
  ...
  follow_up          ok          7 दिसंबर को दवा ओपीडी में आएं और शुगर की रीडिंग ला
  ...
Saved out/discharge/draft.json with 21 lines, 0 to fix. Evon: 1 call(s), 945 tokens. Next: a clinician reads it and runs approve.
```

**`CHECK` means something is wrong with that line**, for example its numbers don't match the English. A clinician must fix it in the next step.

### Step 6: A clinician reads and fixes the draft

**6a. Open the draft** in a text editor (same terminal):

**Windows:**

```powershell
notepad out\discharge\draft.json
```

**Mac:**

```bash
open -e out/discharge/draft.json
```

**6b. Scroll down to `"lines"` and read every line.** What each part means is explained in [Read and fix the draft](#read-and-fix-the-draft). In short:

| Part | What to do |
|---|---|
| `en` | The English. **Don't change it.** |
| `text` | The translation: what the patient hears and reads. **Read it against its `en`** and change the words between the quotes if anything reads wrong. **Keep every number as digits.** |
| `check` | Whether the line passed the automatic check. You don't need to edit it. |

**The automatic check only catches changed numbers. It can't catch a wrong word.** In the live test, Evon translated "medicine OPD" (the internal medicine clinic) as "दवा ओपीडी", which means "drugs OPD". We changed it to "मेडिसिन ओपीडी" before approving. The included [sample_approved.json](sample_approved.json) is that edited draft.

**6c. Save the file and close the editor.**

### Step 7: Approve the text

The clinician runs this with **their own name** in place of `Dr. A. Sharma` (same terminal, line starts with `(.venv)`):

**Windows:**

```powershell
python make_discharge_pack.py approve --by "Dr. A. Sharma"
```

**Mac:**

```bash
python3 make_discharge_pack.py approve --by "Dr. A. Sharma"
```

This is free: nothing is sent anywhere. **You should see** every line, English and translation side by side, ending with:

```text
  intro              These are your discharge instructions.  ये आपके डिस्चार्ज निर्देश हैं। कृपया ध्यान से 
  medicines_header   Your medicines.                         आपकी दवाएं।
  ...
Approved by Dr. A. Sharma. Fingerprint 1a164c45e836. Any later edit to draft.json needs a new approval.
```

The **fingerprint** is a short code made from the whole approved draft, so yours will differ.

| What `approve` refuses | Why |
|---|---|
| A line with an empty `text` | Nothing to say. |
| A line with an audio tag such as `<slow>` | The program adds tags itself. |
| A line whose numbers still don't match the English | A dose or day count may have changed. |

It names the line to fix. **If anyone edits `draft.json` after approval, even one digit, the next step stops and asks for a new approval.**

### Step 8: Make the audio and the sheet

Same terminal, line starts with `(.venv)`. This voices the approved text and builds the sheet. Put the web address where you will host the audio after `--audio-url`, so the QR code points there:

**Windows:**

```powershell
python make_discharge_pack.py render --audio-url https://your-hospital.example/d/abc123
```

**Mac:**

```bash
python3 make_discharge_pack.py render --audio-url https://your-hospital.example/d/abc123
```

**No Evon access?** Try this step with the approved sample instead:

**Windows:**

```powershell
python make_discharge_pack.py render --draft sample_approved.json
```

**Mac:**

```bash
python3 make_discharge_pack.py render --draft sample_approved.json
```

It takes about a minute and costs about ₹1.68. **You should see** something like this (real output from the sample):

```text
  intro                6.5s  ये आपके डिस्चार्ज निर्देश हैं। कृपया ध्यान स
  medicines_header     1.1s  आपकी दवाएं।
  medicine_1          15.4s  मेटफॉर्मिन 500 मिलीग्राम। सुबह और रात को, खा
  medicine_2          14.6s  एम्लोडिपाइन 5 मिलीग्राम। सुबह, नाश्ते के बाद
  medicine_3          15.4s  पैंटोप्राज़ोल 40 मिलीग्राम। सुबह, नाश्ते से 
  care_header          1.4s  घर पर अपनी देखभाल।
  ...
  warning_2            5.4s  शुगर 70 से नीचे हो, और पसीना आए या शरीर कांप
  follow_up_header     1.2s  अगली जांच।
  follow_up            5.4s  7 दिसंबर को मेडिसिन ओपीडी में आएं और अपनी शु
  QR points at https://hospital.example/discharge/1Am9qD0AhwRT. Host discharge_audio there, or pass --audio-url.
Saved 13 tracks, discharge_audio.wav (90.0 s), discharge_sheet.html and manifest.json to out/discharge. Billable characters: 934
```

The `QR points at` line appears only when you leave out `--audio-url`. It is a reminder that the QR code points at a placeholder address.

### Step 9: Listen and print

Open the `out` folder inside this folder, then `discharge`:

| File | What it is | What to do with it |
|---|---|---|
| **discharge_audio.wav** | Everything in one file. | Double-click to play. It should sound like [sample.mp3](sample.mp3). |
| **audio** (folder) | One file per instruction, like `03_medicine_1.wav`. | Give a patient just the one they need to replay. |
| **discharge_sheet.html** | The printable sheet. | Double-click. It opens in your web browser. **To print, press Ctrl + P (Windows) or Cmd + P (Mac).** To save it as a PDF, choose "Save as PDF" as the printer. |
| **manifest.json** | A list of every track with its length and text. | For an app or the hospital record. |

## Make it your own

> **Save every file as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.**
>
> **JSON files are strict.** Keep the quotes around every name and text, a comma between items (but none after the last one), and the `{ }` and `[ ]` brackets exactly as in the examples.

### Write the notes for a patient

Open [discharge.json](discharge.json) in any text editor. **Doses, times and days are separate fields,** so the program builds each medicine sentence itself and no number is paraphrased.

| Field | What it means | Rules |
|---|---|---|
| `patient_ref` | A reference number. It is printed on the sheet. | **Never the patient's name.** |
| `language` | The patient's language. | One of the ten codes in [the language table](#why-is-the-sample-in-hindi). Only `hi-IN` was tested. |
| `voice` | The voice that reads it. | One of [the 13 voices](#the-13-voices), spelled exactly. Pick a calm, clear voice and keep it the same for every patient. |
| `medicines` | A list of medicines, each in `{ }`, separated by commas. | See the next table. |
| `care` | Things to do at home. | A list of sentences in `[ ]`, each in quotes. |
| `warning_signs` | When to come back at once. These go in the red box. | A list of sentences in `[ ]`, each in quotes. |
| `follow_up` | The next visit. | **One** sentence, in quotes (not a list). |

**Each medicine has five parts:**

| Part | What it means | Example |
|---|---|---|
| `name` | The medicine and strength. | `"Metformin 500 mg"` |
| `dose` | How much. | `"1 tablet"` |
| `times` | When to take it. **Use only `morning`, `afternoon` and `night`**, in small letters, at least one. | `["morning", "night"]` |
| `food` | Before or after food. | `"after food"` or `"before breakfast"` |
| `days` | How many days. **A number without quotes.** | `30` |

The program turns them into one English sentence: *"Metformin 500 mg. Take 1 tablet in the morning and at night, after food, for 30 days."* The same fields fill the medicine grid on the printed sheet, so the sheet and the audio can't disagree.

**Write every number as digits** (`20 minutes`, not "twenty minutes"), so the number check can compare them.

#### Example: the sample notes

The left side is exactly what's in [discharge.json](discharge.json) (some lines shortened with `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "patient_ref": "IP-26-04817",               -> a reference number, never the name
  "language": "hi-IN",                        -> the patient hears Hindi
  "voice": "Kalpana",                         -> one of the 13 voices
  "medicines": [
    {"name": "Metformin 500 mg", "dose": "1 tablet",
     "times": ["morning", "night"],           -> ticks in the Morning and Night columns
     "food": "after food", "days": 30},       -> 30 has no quotes; comma: more medicines follow
    {"name": "Amlodipine 5 mg", ...},
    {"name": "Pantoprazole 40 mg", ..., "days": 14}   -> no comma after the last medicine
  ],
  "care": [
    "Walk for 20 minutes every morning.",     -> read out and printed as a bullet
    "Check your sugar before breakfast and write it down."
  ],
  "warning_signs": [
    "Chest pain or trouble breathing.",       -> printed in the red box, read slowly
    "Sugar below 70, with sweating or shaking."
  ],
  "follow_up": "Come to the medicine OPD on 7 December and bring your sugar readings."  -> one sentence
}
```

#### A blank template to start from

Copy this into a new file (say `patient_2.json`) and replace every value:

```json
{
  "patient_ref": "IP-00-00000",
  "language": "hi-IN",
  "voice": "Kalpana",
  "medicines": [
    {"name": "Medicine name and strength", "dose": "1 tablet", "times": ["morning"], "food": "after food", "days": 7},
    {"name": "Second medicine", "dose": "1 tablet", "times": ["night"], "food": "after dinner", "days": 7}
  ],
  "care": [
    "First thing to do at home.",
    "Second thing to do at home."
  ],
  "warning_signs": [
    "First reason to come back at once."
  ],
  "follow_up": "Come to the OPD on 1 January."
}
```

#### Run your own file

To keep the sample and use a new file instead, save it as, say, `patient_2.json` in this folder. Then run these three commands, one at a time (same terminal, line starts with `(.venv)`).

**a. Draft** (a nurse or the discharge desk):

**Windows:**

```powershell
python make_discharge_pack.py draft --notes patient_2.json --out out/patient_2
```

**Mac:**

```bash
python3 make_discharge_pack.py draft --notes patient_2.json --out out/patient_2
```

**b. Approve** (the clinician, after reading and fixing `out/patient_2/draft.json`):

**Windows:**

```powershell
python make_discharge_pack.py approve --draft out/patient_2/draft.json --by "Dr. A. Sharma"
```

**Mac:**

```bash
python3 make_discharge_pack.py approve --draft out/patient_2/draft.json --by "Dr. A. Sharma"
```

**c. Render:**

**Windows:**

```powershell
python make_discharge_pack.py render --draft out/patient_2/draft.json --out out/patient_2
```

**Mac:**

```bash
python3 make_discharge_pack.py render --draft out/patient_2/draft.json --out out/patient_2
```

**To test the render for free first** (after **a** and **b**), put `dry_run.py` in front, the same way as in [Step 4](#step-4-test-it-for-free). The draft step can't be tested for free, because Evon is not pretended.

**Windows:**

```powershell
python dry_run.py make_discharge_pack.py render --draft out/patient_2/draft.json --out out/test_patient_2
```

**Mac:**

```bash
python3 dry_run.py make_discharge_pack.py render --draft out/patient_2/draft.json --out out/test_patient_2
```

### Read and fix the draft

`draft.json` is made by the program in [Step 5](#step-5-translate-the-notes-draft). The part the clinician works on is the list under `"lines"`. One line looks like this. The right side (after `->`) is **not** part of the file:

```text
{
  "id": "medicine_1",                -> which line this is; don't change
  "kind": "medicine",                -> what kind of line; don't change
  "en": "Metformin 500 mg. Take 1 tablet in the morning and at night, after food, for 30 days.",   -> the English; don't change
  "text": "मेटफॉर्मिन 500 मिलीग्राम। सुबह और रात को, खाने के बाद, 30 दिनों तक 1 गोली लें।",   -> the translation; check and fix this
  "check": "ok"                      -> "ok" or the reason it needs fixing
}
```

| `kind` | What it is | Spoken? |
|---|---|---|
| `intro`, `header` | The opening and the section headings ("Your medicines." and so on). | Yes |
| `medicine` | One medicine. | **Yes, slowly, and twice** |
| `care` | A care step. | Yes |
| `warning`, `follow_up` | A warning sign, and the next visit. | **Yes, slowly** |
| `label` | Words only printed on the sheet: the title, column names, "Once more:" and the QR caption. | No, but **check these too** |

**Rules for fixing `text`:**

- **Keep every number as digits**, the same numbers as in `en`.
- **Don't add audio tags** like `<slow>`. The program adds them itself.
- **Don't leave it empty.**
- **Keep the quotes** at the start and end, and don't use a plain `"` inside the text.
- Don't change the other parts of the file (the top section and `"notes"`).

### Change the reading speed

Every line is read at normal speed, and the medicines, warning signs and next visit are slowed down with `<slow>`. To read everything slower, add `--speed 0.8` to the render command. Timbre 3 supports `0.8`, `1.0` and `1.2`, nothing in between:

**Windows:**

```powershell
python make_discharge_pack.py render --speed 0.8
```

**Mac:**

```bash
python3 make_discharge_pack.py render --speed 0.8
```

### Change the printed sheet

[sheet_template.html](sheet_template.html) is the design of the sheet. Words starting with `$`, like `$title` or `$rows`, are filled in by the program. You can change colours, font sizes and layout around them, but **keep every `$` word exactly as it is.**

| `$` word | What goes there |
|---|---|
| `$title`, `$patient_ref` | The translated title and the patient reference |
| `$qr`, `$scan` | The QR code and its caption |
| `$medicines_header`, `$medicine`, `$morning`, `$afternoon`, `$night`, `$days`, `$rows` | The medicine grid: heading, column names and one row per medicine |
| `$care_header`, `$care` | Care steps |
| `$warning_header`, `$warnings` | Warning signs (in the red box) |
| `$follow_up_header`, `$follow_up` | The next visit |
| `$footer` | The approver's name, the date and the fingerprint |
| `$lang` | The language code, for the browser |

To show a real dollar sign on the sheet, write `$$`.

### Choose the voice

#### The 13 voices

Write the name in `voice` exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few before you pick one, then keep it the same for every patient, so the hospital's instructions always sound the same.

### Audio tag tips for patient instructions

**The program adds the audio tags itself, after translation, so you don't type any.** (`approve` refuses a line that has one.) It uses two of Timbre 3's 13 tags:

| Tag | Where the program adds it | Why |
|---|---|---|
| `<slow>` | Before every medicine, warning sign and the next visit | These are the lines people mishear. Headings and care steps stay at normal speed so the whole file doesn't drag. |
| `<pauses>` | Before the second reading of each medicine, which starts with the translation of "Once more:" ("एक बार फिर:") | It gives the listener a beat to take in the first reading. |

- **Repeat, don't reword.** Saying the same approved sentence twice is safer than a second phrasing the clinician didn't approve.
- **Avoid expressive tags** such as `<excited>` or `<laugh>` in clinical content. The program doesn't use them.
- Tags count as characters you pay for, angle brackets included. That is part of why the sample is 934 characters.

### Use another AI model instead of Evon

Evon is reached the same way as OpenAI, so any AI service with an "OpenAI-compatible" connection works for the draft step too. You don't need to change any code. Change these lines in your `.env` file:

| Line in `.env` | What to put |
|---|---|
| `LLM_BASE_URL` | The provider's OpenAI-compatible address (table below) |
| `LLM_MODEL` | A model name that provider offers, for example `gpt-4o-mini` |
| `LLM_API_KEY` | Your key for that provider |
| `LLM_REASONING_EFFORT` | Leave it empty (`LLM_REASONING_EFFORT=`) if the model rejects this setting |

| Provider | `LLM_BASE_URL` | Notes |
|---|---|---|
| Gnani Evon (default) | `https://api.vachana.ai/v1` | Uses your `GNANI_API_KEY`. Leave `LLM_API_KEY` empty. |
| OpenAI | `https://api.openai.com/v1` | Leave `LLM_REASONING_EFFORT` empty for models like `gpt-4o-mini` |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai/` | Gemini's OpenAI-compatible address |
| Ollama (runs on your own computer) | `http://localhost:11434/v1` | No key needed. Download the model first, for example `ollama pull llama3.1` |

- **Your Gnani key only goes to Gnani.** If `LLM_BASE_URL` isn't a Gnani address and `LLM_API_KEY` is empty, the program stops and asks for `LLM_API_KEY`.
- **The prompt was tuned on Evon.** Other models have **not been tested** with this cookbook. Patient notes are sensitive: check your hospital's rules before sending them to any outside AI service.

## If something goes wrong

The program checks everything before it sends anything for voicing, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `'requests'`, `'openai'` or `'qrcode'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file to translate with Evon.` | The Evon lines are missing from `.env`. | Copy them from [.env.example](.env.example) into your `.env`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another company's AI, and your Gnani key is never sent there. | Put that company's key after `LLM_API_KEY=`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error: Language xx-IN is not in LANGUAGE_NAMES at the top of the script.` | The `language` in your notes isn't one of the ten accepted. | Use one from [the language table](#why-is-the-sample-in-hindi). |
| `Error: Metformin 500 mg: times must be some of morning, afternoon, night` | A medicine's `times` has a misspelled, capitalised or empty time. | Use only `morning`, `afternoon` and `night`, in small letters ([rules](#write-the-notes-for-a-patient)). |
| `Error: Missing field 'days' in an input file.` | A field is missing from your notes. | Add the field named in the message. Compare with [the example](#example-the-sample-notes). |
| `Expecting ',' delimiter` or `Expecting property name enclosed in double quotes` | A JSON file has a missing comma or quote, or an extra comma after the last item. | Compare it with [the example](#example-the-sample-notes). The message says the line and column. In `draft.json`, check you didn't type a plain `"` inside a `text`. |
| `Error: File not found: ...` | A file name after `--notes` or `--draft` is wrong, or you skipped a step. | Check the spelling. For `out/discharge/draft.json`, run [Step 5](#step-5-translate-the-notes-draft) first. |
| `CHECK: numbers differ from the English (...)` | A translated line has different numbers from the English. | Fix that line's `text` in `draft.json` ([Step 6](#step-6-a-clinician-reads-and-fixes-the-draft)). |
| `CHECK: missing translation` | Evon didn't return that line. | Write the translation in its `text` yourself, or run `draft` again. |
| `Error: medicine_1: numbers differ from the English (1 30 500). Fix its text in ... and approve again.` | `approve` found a line that still doesn't pass. | Fix that line in `draft.json` and run `approve` again. |
| `has an audio tag; the script adds tags itself` | A translation contains something like `<slow>`. | Delete the tag from that `text`. |
| `the following arguments are required: --by` | `approve` needs the clinician's name. | Add `--by "Your Name"`. |
| `Error: draft.json has not been approved. A clinician must run: approve --by "Name"` | You ran `render` before `approve`. | Do [Step 7](#step-7-approve-the-text) first. |
| `Error: draft.json was edited after Dr. A. Sharma approved it. Approve it again before rendering.` | Someone changed the text after approval. | The clinician checks the change and runs [Step 7](#step-7-approve-the-text) again. |
| `Error: --speed must be 0.8, 1.0 or 1.2.` | Timbre 3 has only these three speeds. | Use one of them. |
| `Error: ... already holds another patient's files.` | The output folder was used for a different patient. | Give each patient their own folder, for example `--out out/patient_2`. |
| `Error: ... has been approved, so it is the record of what was approved and is not replaced.` | You ran `draft` again in a folder with an approved draft. | Save the new draft in another folder with `--out`. |
| `'Kalpana ' is not a voice this cookbook uses` | The voice name in your notes is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Missing field 'rows' in an input file.` (or another `$` word) after editing the sheet | A `$` word in [sheet_template.html](sheet_template.html) was changed or misspelled. | Put the `$` word back exactly ([list](#change-the-printed-sheet)). |
| `Error: Invalid placeholder in string` after editing the sheet | A lone `$` was added to [sheet_template.html](sheet_template.html), for example in a price. | Write `$$` for a real dollar sign. |

## How it works, in one picture

The program has three commands, and a person sits between the first and the last.

```mermaid
flowchart LR
  A[discharge.json<br/>English notes] -->|draft| B[Evon translates<br/>numbers checked]
  B --> C[draft.json]
  C -->|clinician edits,<br/>then approve| D[draft.json<br/>+ name + fingerprint]
  D -->|render| E[Timbre 3<br/>slow, repeated]
  E --> F[discharge_audio.wav<br/>tracks + manifest]
  D -->|render| G[discharge_sheet.html<br/>QR to the audio]
```

Reading it left to right:

1. **discharge.json** is the doctor's notes in English, as separate fields.
2. **Evon translates, numbers checked.** The `draft` command builds every sentence from the fields, sends them all to Evon in one go, and checks that each translation has exactly the same numbers. A line that fails is sent again on its own.
3. **draft.json** is the translation, saved for a person to read. Lines that still fail are marked `CHECK`.
4. **draft.json + name + fingerprint.** The clinician fixes the text and runs `approve`. Their name, the time and a fingerprint of the exact text are added to the file.
5. **Timbre 3, slow, repeated.** The `render` command first checks the fingerprint still matches. Then it voices each line slowly, with medicines said twice.
6. **discharge_audio.wav, tracks and manifest.** One file with everything, one file per instruction, and a list of the tracks.
7. **discharge_sheet.html** is the printable sheet, with a QR code pointing at the audio.

| Command | Who runs it | What it does |
|---|---|---|
| `draft` | Nurse or discharge desk | Translates the notes with Evon into `draft.json` and flags any line whose numbers changed |
| `approve --by "Name"` | Clinician | Re-checks every line, then records the name, time and a fingerprint of the exact text |
| `render` | Discharge desk | Refuses unless the fingerprint still matches, then voices the text and writes the sheet |

## For developers: how the code works

Everything is in one file, [make_discharge_pack.py](make_discharge_pack.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API (a plain web request per clip), shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the line (longer at a slower `speed`), runs `make_discharge_pack.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. It covers `render` only: Evon is not faked, so `draft` can't be dry-run. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `LANGUAGE_NAMES`, `SPOKEN`, `LABELS`, `PROMPT` | Supported languages, the fixed English phrases and sheet labels, and the instructions given to Evon. |
| `medicine_sentence()`, `build_lines()` | Build every English line from the structured notes. |
| `thinking_off()`, `llm_api_key()`, `ask_evon()` | Call Evon through the OpenAI-compatible chat API, without sending the Gnani key to any other provider. |
| `problems()`, `approval_hash()` | The number check, and the SHA-256 fingerprint of the approved text. |
| `cmd_draft()`, `cmd_approve()`, `cmd_render()` | The three commands. |
| `to_speech()` | Adds `<slow>`, `<pauses>` and the repeat after translation. |
| `qr_svg()`, `write_sheet()` | Make the QR code and fill the sheet template. |
| `main()` | Reads the command line and runs the chosen command. |

### Step 1: Write the notes as fields, not prose

Doses, times and days are separate fields, so the script builds each medicine sentence itself and no number is paraphrased.

```json discharge.json
{
  "patient_ref": "IP-26-04817",
  "language": "hi-IN",
  "voice": "Kalpana",
  "medicines": [
    {"name": "Metformin 500 mg", "dose": "1 tablet", "times": ["morning", "night"], "food": "after food", "days": 30},
    ...
  ],
  "care": ["Walk for 20 minutes every morning.", ...],
  "warning_signs": ["Chest pain or trouble breathing.", ...],
  "follow_up": "Come to the medicine OPD on 7 December and bring your sugar readings."
}
```

```python
when = " and ".join(TIME_WORDS[t] for t in med["times"])
return f"{med['name']}. Take {med['dose']} {when}, {med['food']}, for {med['days']} days."
```

`times` must be `morning`, `afternoon` or `night`. The same fields fill the medicine grid on the printed sheet, so the sheet and the audio can't disagree.

### Step 2: Translate with Evon and check the numbers

All the lines, including the sheet's labels, go to Evon in one JSON request, so the wording stays consistent. The prompt asks for simple everyday language, medicine names written as they sound, and every number as the digits 0 to 9. It also lists the numbers that must appear.

```python
def problems(line: dict) -> str:
    ...
    if digits(line["text"]) != digits(line["en"]):
        return f"numbers differ from the English ({' '.join(digits(line['en'])) or 'none'})"
```

A line whose numbers differ is sent again on its own. If it still differs, it is marked `CHECK` in `draft.json` and `approve` won't accept it until someone fixes it. A missing "500" or a "2" where the doctor wrote "1" is the mistake that matters most here.

### Step 3: A clinician reads, edits and approves

The clinician opens `out/discharge/draft.json`, reads each `text` against its `en`, fixes anything that reads wrong, and approves:

```bash
python make_discharge_pack.py approve --by "Dr. A. Sharma"
```

In the live test, Evon translated "medicine OPD" (the internal medicine clinic) as "दवा ओपीडी", which means "drugs OPD". Its own number check can't catch that kind of mistake, so a person has to. We changed it to "मेडिसिन ओपीडी" before approving. The included [sample_approved.json](sample_approved.json) is that edited draft. Its approver is marked `DEMO ONLY`.

`approve` stores a SHA-256 fingerprint of the whole draft: the patient, every line, the language, the medicine table and who approved it, and when. If anyone edits `draft.json` afterwards, even one digit, `render` stops:

```text
Error: draft.json was edited after Dr. A. Sharma approved it. Approve it again before rendering.
```

### Step 4: Read it slowly, and say each medicine twice

Every line is rendered at `speed=1.0`. Medicines, warning signs and the next visit also get `<slow>`, and each medicine is repeated after a pause, introduced by the approved translation of "Once more:".

```python
def to_speech(line: dict, again: str) -> str:
    text = line["text"]
    if line["kind"] == "medicine":
        return f"<slow> {text} <pauses> {again} {text}"
    if line["kind"] in {"warning", "follow_up"}:
        return f"<slow> {text}"
    return text
```

The script adds the tags after translation, so Evon never sees them and can't drop or translate them. Each line is its own request, so `<slow>` ends with the line. Tracks are saved one by one (a patient can replay just one medicine) and joined into `discharge_audio.wav` with a longer gap before each section heading.

### Step 5: Print the sheet with a QR code

`render` fills [sheet_template.html](sheet_template.html) with the approved text: a medicine grid (morning, afternoon, night, days) with the spoken sentence under each medicine, care steps, warning signs in a red box, the next visit, and a QR code. The footer names the approver and the fingerprint, so a printed sheet can be traced back to the approved text.

The QR code links to `--audio-url`, which is where you host the audio. Without it, the link is a placeholder with a random token, `https://hospital.example/discharge/<token>`, and the script reminds you to replace it. The token carries no name or record number.

### Command-line options

The script has three subcommands: `draft`, `approve` and `render`.

| Subcommand | Option | Default | Meaning |
|---|---|---|---|
| `draft` | `--notes` | `discharge.json` | The English notes |
| `draft` | `--out` | `out/discharge` | Where `draft.json` is saved |
| `approve` | `--draft` | `out/discharge/draft.json` | The draft to approve |
| `approve` | `--by` | (required) | Name of the approving clinician |
| `render` | `--draft` | `out/discharge/draft.json` | The approved draft |
| `render` | `--out` | `out/discharge` | Where the audio, sheet and manifest go |
| `render` | `--speed` | `1.0` | Reading speed: 0.8, 1.0 or 1.2 |
| `render` | `--template` | `sheet_template.html` | The sheet design |
| `render` | `--audio-url` | none | Where you will host `discharge_audio`; the QR code links here |

Defaults are found next to the script, so it runs from any folder.

## Use it at the discharge desk

- Host `discharge_audio.wav` (or an MP3 of it) at a link only the patient gets, and pass that link as `--audio-url` so the QR on the printed sheet plays it. A WhatsApp message with the same link works for patients without a printer.
- `manifest.json` lists every track with its length and text. An app can use it to offer "replay medicine 2" instead of the whole file.
- Keep `draft.json` with the approval as the record of what the patient was told.

## Safety and privacy

- This is a communication aid, not a clinical decision tool. The clinician's approval is the safeguard. The number check catches changed digits only, not a wrong word like "दवा ओपीडी".
- Only the patient reference, never the name, goes into the notes, the files or the QR link. Treat `out/` as part of the medical record: store it under your hospital's data-protection rules (DPDP Act 2023 in India), not in a shared folder.
- Have the fixed phrases (headings, "Once more:", the sheet labels) reviewed once per language by your nursing team, then reuse them.
- The sample notes are demo content only, not medical advice.
- Keep your key in `.env` or a secret manager and never share or upload it.

## Cost

Evon (the translation) is paid per draft: the sample's 21 lines took 1 call and 945 tokens. Timbre (the voice) is paid per render: 934 characters for three medicines, two care steps and two warning signs, because each medicine is spoken twice. Gnani charges ₹18 per 10,000 characters, and tags count as characters. A typical discharge with five or six medicines comes to about 1,500 characters. So the sample pack is about ₹1.73 (₹1.68 Timbre, about ₹0.05 Evon) and a typical discharge about ₹2.75. Each patient's audio is rendered once and replayed for free. [Step 4](#step-4-test-it-for-free) gives you the exact character count before you spend anything.

| Service | What it does | Price |
|---|---|---|
| Timbre 3 (`timbre-v3.0`) | Text to speech (the render step) | ₹18 per 10,000 characters (₹1.80 per 1,000) |
| Evon (`evon-v3.5`) | AI writing (the draft step) | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

A **token** is roughly a short word or part of a word. The approve step is free.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `evon-v3.5` and `timbre-v3.0`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Training modules for frontline staff**, to train ward staff on the same discharge process in their language
- **Game localisation pipeline**, for more on translating with Evon and checking the output before it is voiced
- **Front-desk phrasebook**, to answer patients at the hospital desk in the language they speak

<details>
<summary><strong>Full script</strong> (the whole of make_discharge_pack.py, for reading on the web)</summary>

```python make_discharge_pack.py
"""Turn a clinician's discharge notes into slow, repeated audio and a printed sheet with a QR code, in the patient's language.

Usage:
    python3 make_discharge_pack.py draft   --notes discharge.json --out out/discharge
    python3 make_discharge_pack.py approve --draft out/discharge/draft.json --by "Dr. A. Sharma"
    python3 make_discharge_pack.py render  --draft out/discharge/draft.json --out out/discharge

draft translates with Evon, approve records who checked the exact text, and render
refuses to voice or print anything that has not been approved or was edited afterwards.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import logging
import os
import re
import secrets
import wave
from datetime import datetime, timezone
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
logging.getLogger("httpx").setLevel(logging.WARNING)  # never log request URLs or headers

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

AUDIO = AudioConfig(sample_rate=24000)  # speech only, small files for a phone link
SPEED = 1.0  # 0.8, 1.0 or 1.2; medicines and warnings are also slowed with <slow>
GAP_MS = {"line": 700, "section": 1400}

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


LANGUAGE_NAMES = {
    "hi-IN": "Hindi", "en-IN": "Indian English", "ta-IN": "Tamil", "te-IN": "Telugu",
    "kn-IN": "Kannada", "ml-IN": "Malayalam", "mr-IN": "Marathi", "bn-IN": "Bengali",
    "gu-IN": "Gujarati", "pa-IN": "Punjabi",
}
TIMES = ("morning", "afternoon", "night")
TIME_WORDS = {"morning": "in the morning", "afternoon": "in the afternoon", "night": "at night"}

# Fixed English text around the clinician's notes. Spoken lines are read out; labels only go on the sheet.
SPOKEN = {
    "intro": "These are your discharge instructions. Please listen carefully. Each medicine is said twice.",
    "medicines_header": "Your medicines.",
    "care_header": "Looking after yourself at home.",
    "warning_header": "Come back to the hospital at once if you have any of these.",
    "follow_up_header": "Your next visit.",
}
LABELS = {
    "again": "Once more:",
    "title": "Discharge instructions",
    "medicine": "Medicine",
    "morning": "Morning",
    "afternoon": "Afternoon",
    "night": "Night",
    "days": "Days",
    "scan": "Scan this code with your phone to hear these instructions again.",
}

PROMPT = (
    "You translate hospital discharge instructions for a patient who will hear them read aloud and "
    "read them on a printed sheet. Translate into simple, warm, everyday {language}, as a nurse would "
    "say it to an elderly patient. Do not add, drop or change any medical fact. Write medicine names "
    "the way they sound, in {language} script. Write every number with the digits 0-9, exactly as in "
    "the English. Reply with one JSON object that has exactly the same keys, and nothing else."
)


def digits(text: str) -> list[str]:
    return sorted(re.findall(r"\d+", text))


def medicine_sentence(med: dict) -> str:
    """Build the English line from the structured fields, so the doctor's numbers stay exact."""
    bad = [t for t in med["times"] if t not in TIMES]
    if bad or not med["times"]:
        raise ValueError(f"{med['name']}: times must be some of {', '.join(TIMES)}, got {med['times']}.")
    when = " and ".join(TIME_WORDS[t] for t in med["times"])
    return f"{med['name']}. Take {med['dose']} {when}, {med['food']}, for {med['days']} days."


def build_lines(notes: dict) -> list[dict]:
    """Every piece of text the patient will hear or read, in order, in English."""
    lines = [{"id": "intro", "kind": "intro", "en": SPOKEN["intro"]},
             {"id": "medicines_header", "kind": "header", "en": SPOKEN["medicines_header"]}]
    for n, med in enumerate(notes["medicines"], start=1):
        lines.append({"id": f"medicine_{n}", "kind": "medicine", "en": medicine_sentence(med)})
    lines.append({"id": "care_header", "kind": "header", "en": SPOKEN["care_header"]})
    for n, text in enumerate(notes["care"], start=1):
        lines.append({"id": f"care_{n}", "kind": "care", "en": text})
    lines.append({"id": "warning_header", "kind": "header", "en": SPOKEN["warning_header"]})
    for n, text in enumerate(notes["warning_signs"], start=1):
        lines.append({"id": f"warning_{n}", "kind": "warning", "en": text})
    lines.append({"id": "follow_up_header", "kind": "header", "en": SPOKEN["follow_up_header"]})
    lines.append({"id": "follow_up", "kind": "follow_up", "en": notes["follow_up"]})
    lines += [{"id": f"label_{k}", "kind": "label", "en": v} for k, v in LABELS.items()]
    return lines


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


def ask_evon(llm, source: dict[str, str], language: str, usage: dict) -> dict[str, str]:
    system = PROMPT.format(language=LANGUAGE_NAMES[language])
    nums = sorted({d for text in source.values() for d in digits(text)})
    if nums:  # naming the numbers stops the model writing them as words or in another script
        system += f" These numbers must appear as digits: {', '.join(nums)}."
    response = llm.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        temperature=0.2,
        **thinking_off(),  # Evon thinks by default; translation does not need it
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": json.dumps(source, ensure_ascii=False, indent=1)}],
    )
    usage["calls"] += 1
    if response.usage:
        usage["tokens"] += response.usage.total_tokens
    reply = response.choices[0].message.content or ""
    match = re.search(r"\{.*\}", reply, re.S)
    try:
        data = json.loads(match.group(0)) if match else {}
    except json.JSONDecodeError:
        data = {}
    return {k: str(v).strip() for k, v in data.items() if k in source and str(v).strip()}


def problems(line: dict) -> str:
    """Why a translated line can't be approved yet, or '' if it is fine."""
    if not line.get("text", "").strip():
        return "missing translation"
    if TAG_RE.search(line["text"]):
        return "has an audio tag; the script adds tags itself"
    if digits(line["text"]) != digits(line["en"]):
        return f"numbers differ from the English ({' '.join(digits(line['en'])) or 'none'})"
    return ""


def approval_hash(draft: dict) -> str:
    """Fingerprint of the whole draft and who approved it, and when. Any edit changes it."""
    payload = {key: value for key, value in draft.items() if key != "approval"}
    payload["lines"] = [{k: v for k, v in line.items() if k != "check"} for line in draft["lines"]]
    payload["approved"] = [draft["approval"]["by"], draft["approval"]["at"]]
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def check_folder(out: Path, patient_ref: str) -> None:
    """Stop before one patient's files are mixed with another's."""
    for name in ("draft.json", "manifest.json"):
        path = out / name
        if path.exists() and json.loads(path.read_text(encoding="utf-8")).get("patient_ref") != patient_ref:
            raise ValueError(f"{out} already holds another patient's files. Give this patient their own folder, "
                             "for example --out out/patient_2.")


# ---------- draft ----------

def cmd_draft(args) -> None:
    notes = json.loads(args.notes.read_text(encoding="utf-8"))
    language = notes["language"]
    if language not in LANGUAGE_NAMES:
        raise ValueError(f"Language {language} is not in LANGUAGE_NAMES at the top of the script.")
    check_folder(args.out, notes["patient_ref"])
    old = args.out / "draft.json"
    if old.exists() and json.loads(old.read_text(encoding="utf-8")).get("approval"):
        raise ValueError(f"{old} has been approved, so it is the record of what was approved and is not replaced. "
                         "Save the new draft in another folder, for example --out out/version_2.")
    lines = build_lines(notes)

    llm_key = llm_api_key()
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if llm_key else ["GNANI_API_KEY"])
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file to translate with Evon.")
    from openai import OpenAI  # Evon speaks the OpenAI chat API

    llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)
    usage = {"calls": 0, "tokens": 0}
    translated = ask_evon(llm, {line["id"]: line["en"] for line in lines}, language, usage)
    for line in lines:
        line["text"] = translated.get(line["id"], "")
    retry = [line for line in lines if problems(line)]
    if retry:  # one more try for lines with missing or changed numbers, one line at a time
        for line in retry:
            again = ask_evon(llm, {line["id"]: line["en"]}, language, usage)
            line["text"] = again.get(line["id"], line["text"])

    for line in lines:
        issue = problems(line)
        line["check"] = issue or "ok"
        print(f"  {line['id']:<18} {'ok' if not issue else 'CHECK: ' + issue:<10}  {line['text'][:50]}")

    draft = {"patient_ref": notes["patient_ref"], "language": language, "voice": notes["voice"],
             "notes": notes, "lines": lines, "approval": None}
    path = args.out / "draft.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(draft, ensure_ascii=False, indent=2), encoding="utf-8")
    flagged = sum(line["check"] != "ok" for line in lines)
    print(f"Saved {path} with {len(lines)} lines, {flagged} to fix. "
          f"Evon: {usage['calls']} call(s), {usage['tokens']} tokens. Next: a clinician reads it and runs approve.")


# ---------- approve ----------

def cmd_approve(args) -> None:
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    for line in draft["lines"]:
        issue = problems(line)
        line["check"] = issue or "ok"
        print(f"  {line['id']:<18} {line['en'][:38]:<38}  {line['text'][:46]}")
        if issue:
            raise ValueError(f"{line['id']}: {issue}. Fix its text in {args.draft} and approve again.")
    if not args.by.strip():
        raise ValueError("Give the approving clinician's name with --by.")
    draft["approval"] = {"by": args.by.strip(), "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    draft["approval"]["sha256"] = approval_hash(draft)
    args.draft.write_text(json.dumps(draft, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Approved by {draft['approval']['by']}. Fingerprint {draft['approval']['sha256'][:12]}. "
          f"Any later edit to {args.draft.name} needs a new approval.")


# ---------- render ----------

def read_wav(data: bytes):
    with wave.open(io.BytesIO(data)) as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    if not frames and len(data) > 44:  # some streamed WAVs carry a zero data size
        frames = data[44:]
    return params, frames


def silence(params, ms: int) -> bytes:
    return b"\x00" * int(params.framerate * ms / 1000) * params.sampwidth * params.nchannels


def seconds(params, frames: bytes) -> float:
    return len(frames) / (params.framerate * params.sampwidth * params.nchannels)


def write_wav(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames)


def to_speech(line: dict, again: str) -> str:
    """Medicines are read slowly and twice; warnings and the next visit are read slowly."""
    text = line["text"]
    if line["kind"] == "medicine":
        return f"<slow> {text} <pauses> {again} {text}"
    if line["kind"] in {"warning", "follow_up"}:
        return f"<slow> {text}"
    return text


def qr_svg(url: str) -> str:
    import qrcode
    from qrcode.image.svg import SvgPathImage

    image = qrcode.make(url, image_factory=SvgPathImage, box_size=8, border=2)
    return image.to_string(encoding="unicode")


def el(name: str, body: str, cls: str = "") -> str:
    """One HTML element. Built from parts so the sample-tag check never mistakes HTML for audio tags."""
    return f"<{name}{f' class={cls!r}' if cls else ''}>{body}</{name}>"


def write_sheet(path: Path, template: Path, draft: dict, url: str) -> None:
    """A one-page printable sheet: medicine grid, care, warnings, next visit, QR to the audio."""
    from string import Template

    t = {line["id"]: html.escape(line["text"]) for line in draft["lines"]}
    rows = []
    for n, med in enumerate(draft["notes"]["medicines"], start=1):
        cells = [el("td", el("b", html.escape(med["name"])))]
        cells += [el("td", "&#9679;" if time in med["times"] else "", "tick") for time in TIMES]
        cells.append(el("td", str(med["days"]), "tick"))
        rows.append(el("tr", "".join(cells)) + el("tr", f"<td colspan='5'>{t[f'medicine_{n}']}</td>", "say"))
    bullets = lambda kind: "".join(el("li", t[line["id"]]) for line in draft["lines"] if line["kind"] == kind)
    approval = draft["approval"]
    fields = {key[len("label_"):]: value for key, value in t.items() if key.startswith("label_")}
    fields.update({key: t[key] for key in ("medicines_header", "care_header", "warning_header",
                                           "follow_up_header", "follow_up")})
    fields.update(lang=draft["language"].split("-")[0], patient_ref=html.escape(draft["patient_ref"]),
                  qr=qr_svg(url), rows="\n  ".join(rows), care=bullets("care"), warnings=bullets("warning"),
                  footer=f"Approved by {html.escape(approval['by'])} on {approval['at'][:10]}. "
                         f"Text fingerprint {approval['sha256'][:12]}.")
    path.write_text(Template(template.read_text(encoding="utf-8")).substitute(fields), encoding="utf-8")


def cmd_render(args) -> None:
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    approval = draft.get("approval")
    if not approval or not all(approval.get(k) for k in ("by", "at", "sha256")):
        raise ValueError(f"{args.draft.name} has not been approved. A clinician must run: approve --by \"Name\"")
    if approval["sha256"] != approval_hash(draft):
        raise ValueError(f"{args.draft.name} was edited after {approval['by']} approved it. Approve it again before rendering.")
    check_folder(args.out, draft["patient_ref"])

    again = next(line["text"] for line in draft["lines"] if line["id"] == "label_again")
    spoken = [line for line in draft["lines"] if line["kind"] != "label"]
    speech = [to_speech(line, again) for line in spoken]
    for text in speech:  # check every line before the first paid request
        check_tags(text)

    client = TimbreClient()
    params, frames_all, tracks, billable = None, [], [], 0
    for n, (line, text) in enumerate(zip(spoken, speech), start=1):
        audio = client.synthesize(text, voice=draft["voice"], model=MODEL, language=draft["language"],
                                  speed=args.speed, audio_config=AUDIO)
        billable += len(text)
        p, frames = read_wav(audio)
        params = params or p
        path = args.out / "audio" / f"{n:02d}_{line['id']}.wav"
        write_wav(path, params, frames)
        if frames_all:
            frames_all.append(silence(params, GAP_MS["section" if line["kind"] == "header" else "line"]))
        frames_all.append(frames)
        tracks.append({"id": line["id"], "file": str(path.relative_to(args.out)),
                       "seconds": round(seconds(params, frames), 1), "text": line["text"]})
        print(f"  {line['id']:<18} {tracks[-1]['seconds']:>5.1f}s  {line['text'][:44]}")

    new = {args.out / track["file"] for track in tracks}
    for old in (args.out / "audio").glob("[0-9][0-9]_*.wav"):  # tracks of an earlier version, once the new ones are all made
        if old not in new:
            old.unlink()
    joined = b"".join(frames_all)
    write_wav(args.out / "discharge_audio.wav", params, joined)
    token = secrets.token_urlsafe(9)  # the QR link carries no name or record number
    url = args.audio_url or f"https://hospital.example/discharge/{token}"
    write_sheet(args.out / "discharge_sheet.html", args.template, draft, url)
    manifest = {"patient_ref": draft["patient_ref"], "language": draft["language"], "voice": draft["voice"],
                "speed": args.speed, "approved_by": approval["by"], "approved_at": approval["at"],
                "fingerprint": approval["sha256"], "qr_url": url,
                "total_seconds": round(seconds(params, joined), 1), "tracks": tracks}
    (args.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    if not args.audio_url:
        print(f"  QR points at {url}. Host discharge_audio there, or pass --audio-url.")
    print(f"Saved {len(tracks)} tracks, discharge_audio.wav ({manifest['total_seconds']} s), "
          f"discharge_sheet.html and manifest.json to {args.out}. Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("draft", help="translate the notes with Evon into draft.json")
    p.add_argument("--notes", type=Path, default=HERE / "discharge.json")
    p.add_argument("--out", type=Path, default=HERE / "out/discharge")
    p = sub.add_parser("approve", help="record the clinician who checked the translated text")
    p.add_argument("--draft", type=Path, default=HERE / "out/discharge/draft.json")
    p.add_argument("--by", required=True, help="name of the approving clinician")
    p = sub.add_parser("render", help="voice the approved text and print the sheet")
    p.add_argument("--draft", type=Path, default=HERE / "out/discharge/draft.json")
    p.add_argument("--out", type=Path, default=HERE / "out/discharge")
    p.add_argument("--speed", type=float, default=SPEED, help="0.8, 1.0 or 1.2")
    p.add_argument("--template", type=Path, default=HERE / "sheet_template.html")
    p.add_argument("--audio-url", help="where you will host discharge_audio; the QR code links here")
    args = parser.parse_args()
    if args.command == "render" and args.speed not in SPEEDS:
        raise ValueError("--speed must be 0.8, 1.0 or 1.2.")
    {"draft": cmd_draft, "approve": cmd_approve, "render": cmd_render}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
