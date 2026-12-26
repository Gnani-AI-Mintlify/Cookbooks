# Hands-free data entry for field agents

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Let a field agent fill in a form by speaking: the phone asks each question aloud, the agent answers, and the answers are typed into the form for them.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the 76-second sample crop-loss survey: the app asks eight questions in Shivani's voice, the agent answers in Prakash's voice with outdoor noise behind him, and then the app reads back what it saved.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹1 to run the sample (26.7 seconds of audio listened to, 391 characters spoken, about 1,500 Evon tokens) |
| **Difficulty** | Intermediate. The sample runs with one command, but making your own form means editing a longer settings file. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | Nothing for the sample: it uses ready-made recordings, **no microphone**. For your own recordings: the free tool ffmpeg to convert them ([how](#use-your-own-recordings)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Use it on a phone](#use-it-on-a-phone)
9. [Prisma tips for spoken forms](#prisma-tips-for-spoken-forms)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Privacy](#privacy)
14. [Cost](#cost)
15. [Next steps](#next-steps)

## What this does, in plain words

A crop-insurance surveyor standing in a paddy field, a microfinance officer at a borrower's door, or a ration-shop inspector often has no free hand to type. With this program, the phone asks, they answer, and the form fills itself. **Anything the program isn't sure about is flagged for them to check, not quietly saved.**

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| **The form** ([form.json](form.json)) | Each question, what kind of answer it expects (a name, a phone number, a number, one of a few options, or a date), and the special words to listen for. | `"prompt": "गाँव का नाम बताइए।"` ("Tell me the village name.") |
| **The agent's spoken answers** | One short recording per question, named after the question. The sample answers are in `sample_answers/`. | `village.wav` says "खेड़ी कलां" |

**It then:**

1. **Speaks each question** with Gnani's text-to-speech service (called **Timbre 3**). These question clips are made once and reused.
2. **Listens to the answers**, one after another, with Gnani's live speech-to-text service (called **Prisma realtime**). It sends the sound as it happens, like a phone call, and gets back the words a moment later. For each question it gives Prisma a short list of words to expect, called **keyterms**: village names while the agent names a village, rice varieties while they name the crop.
3. **Turns each answer into a clean value** with **Evon**, Gnani's AI writing model: "साढ़े तीन एकड़" ("three and a half acres") becomes `3.5`, "बारह नवंबर" ("twelfth of November") becomes `2026-11-12`. The program then **checks every value itself**: a mobile number must have 10 digits, a percentage must be 0 to 100, and so on.
4. **Saves and reads back** the filled form, so the agent can hear any mistakes on the spot.

**You get:**

| You get | What it is |
|---|---|
| **record.json** | The filled form: each value, what was heard, and `ok` or what to check. |
| **A spreadsheet row** (`crop_loss_survey.csv`) | One row per filled form, ready for the back office. It opens in Excel or Google Sheets. |
| **readback.wav** | The phone reading back what it saved. |
| **session.wav** | The whole form as the agent heard it: question, answer, question, answer, read-back. |

This program uses **recordings, not a live microphone**. It plays them at normal speaking speed, exactly as a phone would send a live voice, so you can try the whole idea at your desk. See [Use it on a phone](#use-it-on-a-phone) for what a real app needs.

## Why is the sample in Hindi?

**Why Hindi?** The sample is a crop-loss survey for a made-up insurer in Punjab, and field agents there often work in Hindi. Timbre 3 and Prisma are built for Indian languages. So the questions, the agent's answers and the read-back are all in Hindi, the way a real survey would be.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("gaanv ka naam bataiye") can be read in more than one way, so the voice may guess wrong. Prisma also writes down Hindi answers in Hindi script, so village and farmer names come back in Hindi script.

**What you can write in [form.json](form.json), and what to expect:**

| What you write | Example | Set `language` in [form.json](form.json) to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `"prompt": "गाँव का नाम बताइए।"` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **Hindi with English names** in options and keyterms | `"label": "Pusa Basmati 1121"` | `hi-IN` | **Works, and tested.** The crop field in the sample does this. |
| **English** | `"prompt": "What is the village name?"` | `en-IN` (Indian English) | **Not tested.** The questions and listening should work, but the read-back's fixed words ("फ़ॉर्म भर गया", month names, "प्रतिशत") are written in Hindi inside the program, so the read-back would mix Hindi and English. |
| **Hindi, typed in English letters** | `"prompt": "Gaanv ka naam bataiye."` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. |
| **Another Indian language** (Tamil `ta-IN`, Marathi `mr-IN` and so on) | in that language's own script | that code | **Not tested.** Same note as English: the read-back's fixed words stay in Hindi. |

**One exception: `topic` must be in English letters.** It is sent in a way that can't carry Hindi letters, and the program stops with a clear message if it finds any.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `gaanv` in English letters and it turns into `गाँव` as you go. Paste the result into your form.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [voice_form_filler.py](voice_form_filler.py) | **The program itself.** You run this. It has two commands: `fill` (fill the form) and `make-sample` (make test answers). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [form.json](form.json) | **The form:** a crop-loss survey for a made-up insurer, Kisan Suraksha Bima, in Punjab. Eight questions, with their types, options and keyterms, plus the words for the sample answers. | Yes, to make your own form ([how](#make-your-own-form)) |
| `sample_answers/` | **The agent's eight sample answers**, one WAV recording per question, named by question (`village.wav`, `mobile.wav` and so on). Made up and spoken by Timbre 3, with light outdoor noise added. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What a whole filled form sounds like: questions, answers and read-back. | No |
| `out/` | Appears after your first run. The filled form, the spreadsheet file, the question clips and the read-back are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.11 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

Your key also needs **Evon access** (LLM access) to turn answers into values. Without it, the program still writes down what was said, but marks every answer for a person to type in.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`24-hands-free-field-forms`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

**You don't need a microphone:** the program uses the recordings in `sample_answers/`.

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

No quotes and no spaces. **Leave the other lines** (the ones starting with `LLM_`) as they are: they tell the program to use Evon with the same key. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

**Where to type this:** the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder and run [Step 1b](#step-1-make-a-private-python-space) first.

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.**

**Windows:**

```powershell
python dry_run.py voice_form_filler.py fill --no-llm --out out/test_fill
```

**Mac:**

```bash
python3 dry_run.py voice_form_filler.py fill --no-llm --out out/test_fill
```

| Part of the command | Why it's there |
|---|---|
| `--no-llm` | Skips Evon. The free test can only pretend to be Timbre 3 and Prisma, not Evon, so without this the Evon part would be real and would cost a little. |
| `--out out/test_fill` | Keeps the test files apart from your real ones. |

It takes about 40 seconds, because it plays the answers at normal speaking speed. **You should see:**

```text
Questions: out\test_fill\prompts (192 new billable characters)
Listening to 8 answers in one prisma-v3.0 session, keyterms swapped per field:
  village         यह ड्राई रन का नमूना ट्रांसक्रिप्ट ह ->                      check: not converted (--no-llm)
  farmer_name     यह ड्राई रन का नमूना ट्रांसक्रिप्ट ह ->                      check: not converted (--no-llm)
  mobile          यह ड्राई रन का नमूना ट्रांसक्रिप्ट ह ->                      check: not converted (--no-llm)
  ...
  loss_date       यह ड्राई रन का नमूना ट्रांसक्रिप्ट ह ->                      check: not converted (--no-llm)
Saved out\test_fill\record.json, a row in crop_loss_survey.csv, readback.wav and session.wav to out\test_fill. 0/8 fields filled. Billable characters: 312. Audio streamed to Prisma: 26.7 s. Evon: 0 calls, 0 tokens
[dry run] 10 request(s), 312 billable characters, 26.7 s of audio streamed to Prisma
```

(On a Mac the paths show with `/` instead of `\`.)

Every answer comes back as the same made-up sentence ("this is a sample dry-run transcript"), and every field says `check: not converted (--no-llm)`. That's expected: the pretend service doesn't really listen, and Evon was skipped. The test only checks that everything on your computer is set up right. The last two lines tell you how many characters and seconds a real run would use. The files in `out/test_fill` are just beeps.

### Step 5: Fill the form for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python voice_form_filler.py fill
```

**Mac:**

```bash
python3 voice_form_filler.py fill
```

This takes about a minute and costs about ₹1. First the questions are made, then each answer is played to Prisma. **You should see** one line per question: the question's name, what Prisma heard, the value it became, and `ok` or `check: ...`. From a real run:

```text
Questions: out/prompts (192 new billable characters)
Listening to 8 answers in one prisma-v3.0 session, keyterms swapped per field:
  village         खेड़ी कलां                           -> kheri_kalan          ok
  farmer_name     हरप्रीत सिंह ढिल्लों                 -> हरप्रीत सिंह ढिल्लों ok
  mobile          9, 8, 7, 6, 5, 4, 3, 2, 1, 0।        -> 9876543210           ok
  crop            धान है, पूसा बासमती 1121।            -> pusa_basmati_1121    ok
  area_acres      साढ़े 3 एकड़।                        -> 3.5                  ok
  damage_cause    भूरा फुदका लगा है। आधे से ज्यादा खेत -> pest                 ok
  damage_percent  लगभग साठ प्रतिशत                     -> 60                   ok
  loss_date       12 November को पहली बार दिखा।        -> 2026-11-12           ok
Saved out/record.json, a row in crop_loss_survey.csv, readback.wav and session.wav to out. 8/8 fields filled. Billable characters: 391. Audio streamed to Prisma: 26.7 s. Evon: 8 calls, 1461 tokens
```

**All eight answers were filled.** Prisma writes numbers and dates as digits, as words or as a mix (`साढ़े 3`, `साठ प्रतिशत`, `12 November`), and Evon turns each one into the value the form needs. The agent paused in the middle of the mobile number and Prisma wrote it one digit at a time; the program joined the digits into one number.

The questions are only made the first time. Run `fill` again and the first line says `0 new billable characters`.

> **No Evon access on your key?** Add `--no-llm` to the end of the command. Every field is then saved as the words that were heard and marked `check: not converted (--no-llm)`, for a person to type in later.

### Step 6: Look at and listen to your results

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **session.wav** | The whole form as the agent heard it: question, answer, question, answer, then the read-back. | Double-click to play. It should sound like [sample.mp3](sample.mp3). |
| **readback.wav** | Just the read-back of what was saved. | Double-click to play. |
| **crop_loss_survey.csv** | The spreadsheet file the back office imports. Every run adds one row. | Double-click to open in Excel, or open it in Google Sheets. Hindi names show correctly. |
| **record.json** | The filled form in full: each value, what was heard, `ok` or what to check, and how fast Prisma answered. The next form filled into the same folder replaces it; the row in the spreadsheet stays. | Any text editor. |
| `heard.json` | Exactly what Prisma heard for each question. Lets you convert again without listening again. | Any text editor. You don't need it. |
| `prompts/` | One spoken question per field (`village.wav` and so on), and `manifest.json`, a list of the words, voice and language of each clip. A real app plays these. | Double-click any WAV to play. |

The spreadsheet row from the real run looks like this:

| filled_at | complete | village | farmer_name | mobile | crop | area_acres | damage_cause | damage_percent | loss_date |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-25T14:08:26 | True | kheri_kalan | हरप्रीत सिंह ढिल्लों | 9876543210 | pusa_basmati_1121 | 3.5 | pest | 60 | 2026-11-12 |

- **complete** is `True` only when every field on the form is `ok`. A field with no recording is saved as `no recording`.
- **If you change the form's fields,** the next record goes into a new file, such as `crop_loss_survey_2.csv`, so old and new columns never mix.
- **choice** fields (village, crop, damage_cause) save the option's `id`, not the words that were said.

> The file opens directly in Excel, with Hindi names shown correctly. If you made `crop_loss_survey.csv` with an older version of this program, delete it once. New rows are added to the end of the old file, so it would keep showing strange symbols.

The read-back says: फ़ॉर्म भर गया। गाँव: खेड़ी कलां। किसान: हरप्रीत सिंह ढिल्लों। मोबाइल: 9 8 7 6 5, 4 3 2 1 0। फ़सल: Pusa Basmati 1121। ...

The mobile number is read **digit by digit in two groups of five**, so a zero at the start of a group is never lost. If any field needs checking, the read-back ends with "ये दोबारा जाँच लीजिए" ("check these again") and names them.

### Step 7: Convert again without listening again

**Where to type this:** the same terminal, with `(.venv)` at the start of the line.

If you change a field's options or rules in [form.json](form.json), you can redo the conversion from what Prisma already heard, without playing the answers to Prisma again (so **without paying for Prisma again**):

**Windows:**

```powershell
python voice_form_filler.py fill --reuse-heard
```

**Mac:**

```bash
python3 voice_form_filler.py fill --reuse-heard
```

**You should see** `Reusing what Prisma heard from heard.json (no audio streamed).` and then the same kind of lines as Step 5. This costs only Evon tokens and the read-back.

### Step 8 (optional): Make new sample answers

The folder already has the sample answers, so you only need this if you change the sample answer words in [form.json](form.json). `make-sample` speaks the agent's eight answers in Prakash's voice at 16 kHz (the sound quality of a phone microphone) and adds light background noise, so you never need a real farmer's details to test.

**Where to type this:** the same terminal, with `(.venv)` at the start of the line.

**8a. Test it for free first.** This writes beep files to `out/test_answers`, so your real `sample_answers` folder is not touched:

**Windows:**

```powershell
python dry_run.py voice_form_filler.py make-sample --out out/test_answers
```

**Mac:**

```bash
python3 dry_run.py voice_form_filler.py make-sample --out out/test_answers
```

**You should see:**

```text
  village          1.6s  खेड़ी कलां।
  farmer_name      2.4s  हरप्रीत सिंह ढिल्लों।
  mobile           4.5s  नौ आठ सात छह पाँच, <pauses> चार तीन दो एक शून्य।
  ...
  loss_date        2.9s  बारह नवंबर को पहली बार दिखा।
Saved 8 answers to out\test_answers. Billable characters: 232
[dry run] 8 request(s), 232 billable characters
```

**8b. Make them for real.** This costs 232 characters, under ₹0.50. Save them to a new folder, so the sample answers that come with this cookbook stay as they are:

**Windows:**

```powershell
python voice_form_filler.py make-sample --out out/my_answers
```

**Mac:**

```bash
python3 voice_form_filler.py make-sample --out out/my_answers
```

From the real run that made the sample (yours names the folder you gave `--out`):

```text
  village          1.8s  खेड़ी कलां।
  farmer_name      2.1s  हरप्रीत सिंह ढिल्लों।
  mobile           6.2s  नौ आठ सात छह पाँच, <pauses> चार तीन दो एक शून्य।
  ...
  loss_date        3.0s  बारह नवंबर को पहली बार दिखा।
Saved 8 answers to sample_answers. Billable characters: 232
```

> **The program keeps `sample_answers` safe.** If you leave out `--out`, it stops before it sends anything and says `sample_answers is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**8c. Fill the form from your new answers:**

**Windows:**

```powershell
python voice_form_filler.py fill --answers out/my_answers
```

**Mac:**

```bash
python3 voice_form_filler.py fill --answers out/my_answers
```

The `<pauses>` in the mobile number is a real test. People stop halfway through a number to read the rest off a passbook.

## Make it your own

### Make your own form

Open [form.json](form.json) in any text editor (Notepad, TextEdit, VS Code).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The top of the file: the whole form

| Setting | What it means | Example from the sample |
|---|---|---|
| `form` | A short name with no spaces. The spreadsheet file is named after it. | `crop_loss_survey` (makes `crop_loss_survey.csv`) |
| `title` | The form's full name, for you. | `Kisan Suraksha Bima: crop-loss survey` |
| `language` | The language of the questions and answers. | `hi-IN` (Hindi). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| `topic` | A sentence or two about the form, which helps Prisma guess unclear words. **Write it in English letters**: it is sent in a way that can't carry Hindi letters. | `A crop insurance field agent in Punjab fills ...` |
| `prompt_voice` | The voice that asks the questions and reads back. If you change it, the next run makes the questions again in the new voice. | `Shivani`. Use one of [the 13 voices](#the-13-voices). |
| `fields` | The list of questions, in the order they are asked. [Explained below.](#each-question-one-field) | |
| `sample_answers` | The words `make-sample` speaks: `voice` is the agent's voice, and `answers` has one sentence per field `id`. Only needed for `make-sample`. | `"voice": "Prakash"` |

#### Each question: one field

Here is the crop field from the sample. The left side is exactly what's in [form.json](form.json) (shortened with `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "id": "crop",                                  -> short name: the CSV column, and the recording is crop.wav
  "label": "Crop variety",                       -> English name, for the record
  "label_hi": "फ़सल",                             -> the name the read-back says aloud
  "type": "choice",                              -> one of a few answers
  "prompt": "कौन सी फ़सल और किस्म?",                -> the question the phone asks aloud
  "options": [                                   -> the answers allowed (choice fields only)
    {"id": "pusa_basmati_1121", "label": "Pusa Basmati 1121"},   -> id is saved, label is what the agent might say
    {"id": "pr_126", "label": "PR 126"},
    ...
  ],
  "keyterms": ["धान", "Pusa Basmati 1121", "PR 126", "Pusa 44", "PR 121"]   -> words Prisma listens for during this question
}
```

| Part | What it means | Rules |
|---|---|---|
| `id` | A short name. It is the column name in the spreadsheet, and the answer recording must be named after it (`crop.wav`). | No spaces. Each `id` must be different. |
| `label` | The English name of the question, for the record. | Required. |
| `label_hi` | The name the read-back says aloud, like "फ़सल". | **Every field needs one.** |
| `type` | What kind of answer it is. [The five types are below.](#the-five-kinds-of-answer) | Exactly one of `text`, `phone`, `number`, `choice`, `date`. |
| `prompt` | The question the phone asks aloud. | You can add [audio tags](#audio-tags) like `<pauses>`. If you change a question, only that one clip is made again. |
| `options` | For `choice` fields only: the allowed answers. Each has an `id` (what is saved) and a `label` (what the agent might say). | Required for `choice`. |
| `keyterms` | The words Prisma should listen for while this question is open: village names for the village, the farmer list for the name, rice varieties for the crop. | Up to 200. Use an empty list `[]` for a phone number, so a list of names can't pull a number towards a name. |

#### The five kinds of answer

| `type` | Use it for | Extra settings | What is saved | What gets flagged as `check: ...` |
|---|---|---|---|---|
| `text` | Names and other words | none | The words, in the script they were spoken | Empty, or longer than 80 characters |
| `phone` | A 10-digit Indian mobile number | none | 10 digits, like `9876543210` | Not 10 digits starting with 6 to 9 |
| `number` | Amounts, areas, percentages | `min` and `max` (allowed range), optionally `unit` (English) and `unit_hi` (what the read-back says, like "एकड़") | A number, like `3.5` | Not a number, or outside `min` to `max` |
| `choice` | One of a few answers | `options` | The option's `id`, like `pest` | Not one of the option ids |
| `date` | A day | none | `YYYY-MM-DD`, like `2026-11-12`. A date said without a year is taken as the most recent one. | In the future, or more than 120 days ago |

#### A blank template to start from

Copy this into a new file called `my_form.json` in this folder, then replace each part with your own form. It is a short ration-shop inspection with one field of each kind. It was tested with the free dry run.

```json
{
  "form": "shop_visit",
  "title": "Ration shop inspection",
  "language": "hi-IN",
  "topic": "A ration shop inspector records a shop visit by voice: the owner's name, a mobile number, the wheat stock in quintals, whether the shop was open, and the date of the last delivery.",
  "prompt_voice": "Shivani",
  "fields": [
    {
      "id": "owner_name",
      "label": "Owner name",
      "label_hi": "दुकानदार",
      "type": "text",
      "prompt": "दुकानदार का पूरा नाम बताइए।",
      "keyterms": []
    },
    {
      "id": "mobile",
      "label": "Mobile number",
      "label_hi": "मोबाइल",
      "type": "phone",
      "prompt": "दुकानदार का मोबाइल नंबर बोलिए।",
      "keyterms": []
    },
    {
      "id": "wheat_quintals",
      "label": "Wheat stock (quintals)",
      "label_hi": "गेहूँ का स्टॉक",
      "type": "number",
      "min": 0,
      "max": 500,
      "unit": "quintals",
      "unit_hi": "क्विंटल",
      "prompt": "गेहूँ का स्टॉक कितने क्विंटल है?",
      "keyterms": ["क्विंटल"]
    },
    {
      "id": "shop_status",
      "label": "Shop status",
      "label_hi": "दुकान",
      "type": "choice",
      "prompt": "दुकान खुली थी या बंद?",
      "options": [
        {"id": "open", "label": "खुली"},
        {"id": "closed", "label": "बंद"}
      ],
      "keyterms": ["खुली", "बंद"]
    },
    {
      "id": "last_delivery",
      "label": "Date of last delivery",
      "label_hi": "पिछली सप्लाई",
      "type": "date",
      "prompt": "पिछली सप्लाई कब आई थी?",
      "keyterms": ["नवंबर", "अक्टूबर"]
    }
  ],
  "sample_answers": {
    "voice": "Prakash",
    "answers": {
      "owner_name": "रमेश कुमार गुप्ता।",
      "mobile": "नौ आठ सात छह पाँच, चार तीन दो एक शून्य।",
      "wheat_quintals": "लगभग बयालीस क्विंटल।",
      "shop_status": "दुकान खुली थी।",
      "last_delivery": "पाँच नवंबर को आई थी।"
    }
  }
}
```

**Rules for the file:** keep the curly and square brackets, the quotes around every name and value, and the commas between items (but not after the last item in a list). Numbers like `0` and `500` have no quotes.

#### Run your own form

**Where to type this:** the same terminal, with `(.venv)` at the start of the line. Pass `--form my_form.json` to both commands.

**Test it for free first.** This makes test answers from your `sample_answers` words, then fills the form from them:

**Windows:**

```powershell
python dry_run.py voice_form_filler.py make-sample --form my_form.json --out out/test_my_answers
```

**Mac:**

```bash
python3 dry_run.py voice_form_filler.py make-sample --form my_form.json --out out/test_my_answers
```

**Windows:**

```powershell
python dry_run.py voice_form_filler.py fill --form my_form.json --answers out/test_my_answers --no-llm --out out/test_my_form
```

**Mac:**

```bash
python3 dry_run.py voice_form_filler.py fill --form my_form.json --answers out/test_my_answers --no-llm --out out/test_my_form
```

**You should see** (for the template above) a line for each of the 5 fields, then `Saved out\test_my_form\record.json, a row in shop_visit.csv, ...` and the characters a real run would use.

**Then make the answers for real** (or [use your own recordings](#use-your-own-recordings)) **and fill the form:**

**Windows:**

```powershell
python voice_form_filler.py make-sample --form my_form.json --out out/my_answers
```

**Mac:**

```bash
python3 voice_form_filler.py make-sample --form my_form.json --out out/my_answers
```

**Windows:**

```powershell
python voice_form_filler.py fill --form my_form.json --answers out/my_answers --out out/my_form
```

**Mac:**

```bash
python3 voice_form_filler.py fill --form my_form.json --answers out/my_answers --out out/my_form
```

#### The 13 voices

Use these for `prompt_voice` and for the `voice` in `sample_answers`. Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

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

#### Audio tags

Put a tag in angle brackets in a `prompt` or a sample answer where the way of speaking should change, like the `<pauses>` in the sample mobile number. The effect lasts until the next tag or the end of the text. Tags count as characters you pay for, angle brackets included.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<pause>`, the program stops and tells you **before anything is charged**.

### Use your own recordings

Put one recording per question in a new folder inside this folder, for example `my_answers`, and **name each file after its field `id`**: `village.wav`, `farmer_name.wav` and so on. A question with no file is skipped.

| Rule | Details |
|---|---|
| **File type** | WAV |
| **Channels** | Mono (one channel) |
| **Sound quality** | 16-bit, at 16,000 Hz (16 kHz) |
| **Name** | Exactly the field `id`, then `.wav` |

Phone recordings are usually another type (like `.m4a`). The free tool [ffmpeg](https://ffmpeg.org/download.html) converts them. Run this once per recording (the same command on Windows and Mac):

```bash
ffmpeg -i village.m4a -ac 1 -ar 16000 -sample_fmt s16 my_answers/village.wav
```

**Then fill the form from them:**

**Windows:**

```powershell
python voice_form_filler.py fill --answers my_answers --out out/my_form
```

**Mac:**

```bash
python3 voice_form_filler.py fill --answers my_answers --out out/my_form
```

To test the recordings for free first, put `dry_run.py` in front and add `--no-llm`, the same way as in [Step 4](#step-4-test-it-for-free):

**Windows:**

```powershell
python dry_run.py voice_form_filler.py fill --answers my_answers --no-llm --out out/test_my_form
```

**Mac:**

```bash
python3 dry_run.py voice_form_filler.py fill --answers my_answers --no-llm --out out/test_my_form
```

### Change the background noise in the test answers

`make-sample` adds light noise like wind and traffic. `--noise-db` sets how loud. The default is `-46`; a number closer to 0 is louder.

**Make noisier answers:**

**Windows:**

```powershell
python voice_form_filler.py make-sample --noise-db -36 --out out/noisy_answers
```

**Mac:**

```bash
python3 voice_form_filler.py make-sample --noise-db -36 --out out/noisy_answers
```

**Fill the form from them:**

**Windows:**

```powershell
python voice_form_filler.py fill --answers out/noisy_answers --out out/noisy
```

**Mac:**

```bash
python3 voice_form_filler.py fill --answers out/noisy_answers --out out/noisy
```

## Use it on a phone

This program shows the idea at a desk. A real phone app works like this:

- The app plays `out/prompts/<field id>.wav`, opens the microphone at 16 kHz mono, and sends the sound to **your own server**, which holds the Prisma connection and the key. A browser or phone app can't send the key the way Prisma needs, and the key must never be stored on the phone.
- Send the next field's keyterms (`update_settings`) as soon as the question starts playing. Prisma applies them from the next thing the agent says, so they are in place before the agent speaks.
- Send `commit` (meaning "this answer is finished") when the agent taps "next" or says nothing for a second, so the answer is written down at once.
- Play a short confirmation per field if your agents prefer it ("खेड़ी कलां, ठीक है?"), or the one read-back at the end as here. Both cost Timbre characters every time, so save and reuse the parts that never change.
- One Prisma session lasts up to 15 minutes. For a longer form, open a new session per section.

This was tested on recorded answers played at real-time speed, **not on a live phone microphone**.

## Prisma tips for spoken forms

- **Keep keyterms per field**, not one big list for the whole form. Names, varieties and places that look alike can pull each other's words in; a short list for the field being answered avoids that.
- **Put the exact spelling you want in keyterms** (`Pusa Basmati 1121`, `खेड़ी कलां`), then map to option ids in code or with Evon. Don't ask the agent to say an id.
- **Use `format: transcribe` for forms** (the program already does). Numbers, percentages and dates come back as digits, which makes the checks simple.
- **Wait longer for silence when people dictate.** The program waits 800 ms of silence before it treats an answer as finished, because people pause while reading a number or a name off a document. A shorter wait splits the answer. The program joins the pieces either way.
- **Check numbers in code, not by trusting any model.** A phone number, an amount or an ID is either valid or flagged.

## If something goes wrong

The program checks your form and recordings before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `'requests'`, `'openai'` or `'websockets'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Error: File not found: ...` | A file name in your command is misspelled. | Check the spelling, and that the file is in this folder. |
| `Error: Expecting ',' delimiter` or `Expecting property name enclosed in double quotes` | A comma, quote or bracket is missing or extra in your form file. | Compare it with the [blank template](#a-blank-template-to-start-from). No comma after the last item in a list. |
| `Error: No answer WAVs in my_answers. Run make-sample first, or record one WAV per field, named by its id.` | No recording in the folder is named after a field `id`. | Name each file exactly like its field `id`, ending in `.wav` ([how](#use-your-own-recordings)). |
| `Error: village.wav must be 16-bit mono WAV at 16000 Hz.` | A recording is in the wrong format. | Convert it with ffmpeg ([how](#use-your-own-recordings)). |
| `Error: could not read a WAV file (...). Use a 16-bit PCM .wav file.` | A recording isn't a real WAV file, for example an MP3 or M4A renamed to `.wav`. | Convert it with ffmpeg ([how](#use-your-own-recordings)). |
| `Error: sample_answers is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`, and the sample answers are already there. Nothing was sent or charged. | Add `--out out/my_answers` ([how](#step-8-optional-make-new-sample-answers)). To replace the sample on purpose, add `--force`. |
| `Error: Missing field 'X' in an input file. Check that file for a missing or misspelled name.` | A name the program needs is missing from [form.json](form.json) or your own form file, or is misspelled. | Compare that part of your file with [Make your own form](#make-your-own-form). |
| `Error: Field id 'crop' is used twice.` | Two fields have the same `id`. | Give each field a different `id`. |
| `Error: Field 'crop' has type 'option'; use one of text, phone, number, choice, date.` | A field's `type` is misspelled. | Use one of [the five types](#the-five-kinds-of-answer). |
| `Error: Choice field 'crop' needs 'options'.` | A `choice` field has no list of options. | Add an `options` list ([how](#each-question-one-field)). |
| `Error: Field 'crop' needs 'label_hi': the read-back says it aloud.` | A field has no `label_hi`. | Add one, like `"label_hi": "फ़सल"`. |
| `Error: Field 'crop' has more than 200 keyterms; Prisma takes up to 200.` | A keyterms list is too long. | Keep only the words Prisma gets wrong. |
| `Error: 'topic' is sent as a connection header, so write it in English letters.` | Your `topic` has Hindi or other non-English letters. | Rewrite `topic` in English. |
| `Error: 'Shivan' is not a voice this cookbook uses.` | `prompt_voice` or the sample `voice` is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Unknown audio tag(s) ['pause']` | A tag in a question or sample answer is misspelled. | Use one of the [13 tags](#audio-tags). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --no-llm.` | The Evon lines are missing from `.env`. | Copy the `LLM_` lines from [.env.example](.env.example) into `.env`, or add `--no-llm`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points to another AI provider, which needs its own key. | Put that provider's key after `LLM_API_KEY=`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Timbre API returned 401` or `403`, or `Prisma refused the stream with HTTP 401. Check GNANI_API_KEY.` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Evon returned 403. Your key needs LLM access.` | Your key can't use Evon. | Ask Gnani to turn on LLM access, or add `--no-llm`. |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Error: Could not open the Prisma stream: ...` or `Error: Prisma closed the stream: ...` | The live connection to Prisma failed or dropped. | Check your internet connection and run the same command again. |
| `Error: Prisma did not accept the stream: ...` or `Error: Prisma: ...` | Prisma refused the settings. The rest of the line says why. | Read the message; it usually names the setting to fix in [form.json](form.json). |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `Error: Evon is busy ... on all 4 tries. Try again in a minute.` | Evon stayed busy. | Wait a minute, then run `fill --reuse-heard` so Prisma isn't paid for twice. |
| `Error: Evon did not reply with JSON` | Evon sent back an answer the program couldn't read. | Run `fill --reuse-heard`. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. Then run `fill --reuse-heard`, or add `--no-llm`. |
| `check: nothing heard` | Prisma heard no words in that answer. | Listen to that recording; it may be silent or too quiet. |
| `check: no value heard` | Evon found no value for this question in what was said. | Listen to that recording, or type the value in by hand. |
| `check: not a 10-digit mobile number` | The number heard doesn't have 10 digits starting with 6 to 9. | Ask the agent to say it again, or fix it by hand. |
| `check: outside 0 to 100` | A number is outside the field's `min` to `max`. | Check what was said, or change `min` and `max` if the range is wrong. |
| `check: not one of the options` | The answer didn't match any option. | Add the missing option, or add its name to `keyterms`. |
| `check: in the future or more than 120 days ago` | The date heard is too new or too old to be right. | Check what was said. |
| `check: not converted (--no-llm)` | Evon was skipped, so the words were kept as they were. | Run `fill --reuse-heard` without `--no-llm` once Evon works, or type the value in by hand. |
| The read-back mixes Hindi and another language | `language` isn't `hi-IN`. The read-back's fixed words are in Hindi. | Expected for now. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[form.json] --> B[Timbre 3: one question clip per field]
  B --> C[app plays the question]
  C --> D[agent answers]
  D --> E[Prisma realtime<br/>one session, keyterms<br/>swapped per field]
  E --> F[Evon: answer to typed value]
  F --> G[code checks digits,<br/>ranges, options, dates]
  G --> H[record.json + CSV row]
  G --> I[Timbre 3 read-back]
```

Reading it left to right:

1. **form.json** is the form you give it: the questions, their types and their keyterms.
2. **Timbre 3: one question clip per field.** Each question is spoken once and saved in `out/prompts`. It is only made again if you change its words.
3. **App plays the question.** In a real app, the phone plays the clip. Here, the clips go into `session.wav`.
4. **Agent answers.** Here, the answers are the recordings in `sample_answers/`.
5. **Prisma realtime, one session, keyterms swapped per field.** One live connection to Prisma stays open for the whole form. Just before each answer, the program swaps in that question's keyterms. The village list helps only while the agent names a village, and it is gone by the time they read out a mobile number.
6. **Evon: answer to typed value.** Evon turns each spoken answer into a clean value of the right type.
7. **Code checks digits, ranges, options, dates.** The program checks every value itself and marks anything doubtful as `check: ...` instead of saving it as correct.
8. **record.json and CSV row.** The filled form, and one new row in the spreadsheet file.
9. **Timbre 3 read-back.** What was saved is read aloud, ending with any fields to check again.

## For developers: how the code works

Everything is in one file, [voice_form_filler.py](voice_form_filler.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake Timbre that returns a beep as long as the text, and `websockets.connect` for a fake Prisma realtime stream with a simple loudness-based VAD that answers each segment with a fixed Hindi transcript. Runs `voice_form_filler.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable characters and streamed seconds. Evon is not faked, so use `--no-llm`. |
| `check_tags()`, `load_form()` | Check every field, tag and voice before anything is sent. |
| `read_pcm()`, `write_wav()`, `wav_pcm()` | Read and write 16 kHz mono WAV audio. |
| `make_sample()` | The `make-sample` command: voices the sample answers and adds noise. |
| `render_prompts()` | Makes one question clip per field, only for new or changed questions. |
| `stream_headers()`, `field_settings()`, `listen_form()` | The Prisma realtime session: fixed settings, a keyterm swap per field, and the answers streamed at real-time pace. |
| `TYPE_RULES`, `SYSTEM`, `ask_evon()` | The Evon instructions for each field type, and the call itself. |
| `check_value()`, `to_value()` | Turn one answer into a value and check it in code. |
| `say_value()`, `readback_text()` | Build the words of the read-back. |
| `write_record()` | Save `record.json` and add a row to the CSV. |
| `fill()`, `main()` | The `fill` command, and the command line. |

### Step 1: Describe the form

`form.json` is a crop-loss survey for a fictional insurer, Kisan Suraksha Bima, in Punjab. Each field has a type, the question the phone asks, and the words Prisma should listen for while that field is open (see [Make your own form](#make-your-own-form) for an example).

Five types cover most field forms: `text` (names), `phone`, `number` (with `min` and `max`), `choice` (with `options`) and `date`. `label_hi` is what the read-back says aloud. The form-wide `topic` is sent once, when the session opens. Keyterms are per field: village names for the village, the block's farmer register for the name, rice varieties for the crop, and pests such as भूरा फुदका (brown planthopper) for the cause of damage.

### Step 2: Make test answers with Timbre 3

You need recordings to test with, and you shouldn't use a real farmer's details. `make-sample` voices the agent's eight answers in Prakash's voice at 16 kHz, a phone microphone's rate, and adds light background noise (see [Step 8](#step-8-optional-make-new-sample-answers) for the output). The `<pauses>` in the mobile number is a real test. People stop halfway through a number to read the rest off a passbook. This folder already includes `sample_answers/`, so you can skip this step.

### Step 3: Ask the questions

`fill` first renders each question with Timbre 3 into `out/prompts/<field id>.wav`, with a `manifest.json` of the text, voice and language of each clip. Clips are only rendered again when one of those changes, so the app pays for its questions once and plays them offline in the field:

```python
wanted = {"text": field["prompt"], "voice": form["prompt_voice"], "language": form["language"]}
if manifest.get(field["id"]) == wanted and path.exists():
    continue
client.synthesize(field["prompt"], voice=form["prompt_voice"], model=MODEL, language=form["language"],
                  audio_config=AUDIO, output_file=path)
```

### Step 4: Listen with one session and swap keyterms per field

The session opens with the settings that stay fixed: `format: transcribe` so numbers and dates come back as digits, the form's `topic`, and VAD (voice activity detection: how Prisma decides when someone has started and stopped speaking) settings for a phone held close in a noisy field. `x-min-silence-ms` is 800, longer than for a call, because people pause while reading out numbers.

Then, before each answer, one control frame replaces the keyterms:

```python
def field_settings(field: dict) -> dict:
    return {"type": "update_settings", "bias": {"list": field.get("keyterms", [])}}

await ws.send(json.dumps(field_settings(field), ensure_ascii=False))
```

On `prisma-v3.0`, `bias.list` replaces the session's keyterms, and the change applies from the next speech segment. An empty list (the mobile field) turns them off, so a list of names can't pull a spoken number towards a name. The server answers each update with `settings_updated`. The script records that as `keyterms_confirmed` for the field.

The answer is sent at real-time pace in 1,024-byte frames, then a `commit` closes it straight away, as if the agent tapped "next". The script keeps reading until every utterance Prisma opened (`speech_start`) has its `transcript`. A pause inside an answer can split it into two transcripts, such as `98765` and `43210`. The script joins every transcript for the field before converting it.

A transcript is filed under the field whose answer was streaming when that speech started, not the field being asked when the transcript arrives. Each `speech_start` carries `t_ms`, its position in the session's audio, and its `transcript` carries the same `utterance_id`. The script knows where each answer starts and ends in that audio, so it looks the field up from `t_ms`:

```python
def field_at(t_ms) -> str:
    """The field whose answer was streaming at t_ms (Prisma's speech_start time, in session audio)."""
    if isinstance(t_ms, (int, float)):
        for start, end, fid in spans:
            if start <= t_ms < end:
                return fid
    return spans[-1][2]  # no usable time: the answer being streamed now
```

This matters on a slow mobile connection. If a transcript arrives a couple of seconds late, after the next question has started, the script still files it under the right field. Filing by arrival time would shift every answer one field down the form: the village name typed into "Farmer name", the phone number into "Crop".

One socket has one reader. A background task reads every message into a queue, and the field loop takes from that queue, so a transcript that arrives while the next answer is streaming is never lost.

### Step 5: Turn each answer into a value

Evon gets one field at a time, with rules for its type: spoken fractions for numbers (साढ़े तीन is 3.5), the option ids for a choice, today's date for a date said without a year. JSON mode keeps the reply parseable:

```python
"number": 'Return the number as a JSON number. Spoken fractions count: "साढ़े तीन" is 3.5, ...',
"choice": 'Return the id of the one option the answer means. Options (id: label): {options}.',
```

Code then checks every value instead of trusting it. A mobile number must be 10 digits starting with 6 to 9, and if Prisma's transcript already holds exactly 10 digits, those digits win over any rewrite. Numbers must be inside the field's `min` and `max`, a choice must be one of the option ids, and a date can't be in the future or more than 120 days old. Any field that fails is saved with `status: "check: ..."` and named in the read-back, so the agent fixes it on the spot.

### Step 6: Save the record and read it back

`out/record.json` holds the typed values plus, for each field, the transcript, the status, whether the keyterm swap was confirmed and Prisma's latency. `out/crop_loss_survey.csv` gets one row per filled form, ready for a back-office import. A new CSV starts with a UTF-8 byte-order mark, so Excel opens it directly with Hindi intact. Timbre 3 then reads back what was saved, with the mobile number read digit by digit in two groups of five, so a leading zero in a group isn't lost, and ends with any fields to check again. `out/session.wav` strings the questions, answers and read-back together for demos and QA.

In the live run, every keyterm swap was confirmed by the server, and Prisma's latency per transcript was 132 to 247 ms.

### Command-line options

[voice_form_filler.py](voice_form_filler.py) has two commands. `fill` options:

| Option | Default | Meaning |
|---|---|---|
| `--form` | `form.json` | The form |
| `--answers` | `sample_answers` | Folder with one 16 kHz mono WAV per field, named by field id |
| `--out` | `out` | Where to save the record, CSV, question clips and audio |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` keeps the transcripts and marks every field for checking |
| `--reuse-heard` | off | Convert the transcripts saved in `OUT/heard.json` again, without streaming to Prisma |

`make-sample` options:

| Option | Default | Meaning |
|---|---|---|
| `--form` | `form.json` | Where the sample answer words and voice come from |
| `--out` | `sample_answers` | Where to save the answer recordings. If `sample_answers` is already there, the program stops instead of replacing it, so pass a new folder |
| `--force` | off | Replace the sample that comes with this cookbook |
| `--noise-db` | `-46.0` | Background noise level in dBFS (closer to 0 is louder) |

Defaults are found next to the script, so it runs from any folder.

## Privacy

Forms like this hold farmers' names and phone numbers. Keep `out/` off shared drives, delete the answer recordings once the record is checked, and tell the person being surveyed that the agent's answers are recorded and written down by a computer. The sample answers here are made up and voiced by Timbre 3.

## Cost

You pay for three things:

- **Prisma: the audio listened to, per form.** The sample form sent 26.7 seconds for eight answers. A 20-field form with longer answers is about a minute. At ₹20 per hour of audio, the sample form cost about ₹0.15.
- **Timbre 3: the questions once, the read-back every form.** The eight questions cost 192 characters once, and are reused for every form. The read-back was 199 characters for the sample form, and depends on the answers. `make-sample` used 232 characters, and you don't need it for real forms.
- **Evon: one short request per field.** The sample form used 8 requests and 1,456 tokens (small pieces of words), about 180 per field. A 20-field form is about 3,600 tokens. `--reuse-heard` converts again without listening again, so changing a rule costs only Evon tokens and the read-back.

[Step 4](#step-4-test-it-for-free) is free, and tells you how many characters and seconds a real run would use.

| Service | What it's used for here | Price |
|---|---|---|
| **Prisma realtime** (`prisma-v3.0`) | Listening to the answers | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Timbre 3** (`timbre-v3.0`) | The questions (once) and the read-back (every form) | ₹18 per 10,000 characters (₹1.80 per 1,000) |
| **Evon** (`evon-v3.5`) | Turning each answer into a value | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

For the sample form that is about ₹0.15 for Prisma, about ₹0.70 for Timbre 3 (391 characters) and well under ₹0.10 for Evon (1,461 tokens), so about ₹1 in all.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `prisma-v3.0` (realtime), `evon-v3.5` and `timbre-v3.0`, Python 3.14. Tested on recorded answers streamed in real time, not on a phone microphone.

## Next steps

Other Timbre cookbooks that build on this one:

- **Live call captions for agents**, to stream a whole phone call to Prisma, both sides at once
- **Meeting minutes for code-mixed teams**, to turn a long recording into structured notes with Prisma Batch and Evon
- **Field survey answers from offline recordings**, for areas with no network: record whole interviews and fill the questionnaire later

<details>
<summary><strong>Full script</strong> (the whole of voice_form_filler.py, for reading on the web)</summary>

```python voice_form_filler.py
"""Hands-free form filling for field agents: Timbre asks each question, Prisma listens with that field's keyterms, Evon types the answer.

Make the sample answers once (Timbre 3 voices a field agent answering each question):
    python3 voice_form_filler.py make-sample --form form.json --out sample_answers

Fill the form from those answers, as if the agent were speaking now (one Prisma session for the whole form):
    python3 voice_form_filler.py fill --form form.json --answers sample_answers --out out
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import datetime as dt
import io
import json
import os
import random
import re
import time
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

RATE = 16000  # a phone app records 16 kHz mono; prompts, answers and the stream all use it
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


TYPES = ("text", "phone", "number", "choice", "date")


def load_form(path: Path) -> dict:
    """Read the form and check every field before anything is sent."""
    form = json.loads(path.read_text(encoding="utf-8"))
    ids = set()
    for field in form["fields"]:
        fid = field["id"]
        if fid in ids:
            raise ValueError(f"Field id {fid!r} is used twice.")
        ids.add(fid)
        if field["type"] not in TYPES:
            raise ValueError(f"Field {fid!r} has type {field['type']!r}; use one of {', '.join(TYPES)}.")
        if field["type"] == "choice" and not field.get("options"):
            raise ValueError(f"Choice field {fid!r} needs 'options'.")
        if len(field.get("keyterms", [])) > 200:
            raise ValueError(f"Field {fid!r} has more than 200 keyterms; Prisma takes up to 200.")
        if not field.get("label_hi"):
            raise ValueError(f"Field {fid!r} needs 'label_hi': the read-back says it aloud.")
        check_tags(field["prompt"])
    if form["prompt_voice"] not in VOICES:
        raise ValueError(f"'{form['prompt_voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    return form


def read_pcm(path: Path) -> bytes:
    with wave.open(str(path)) as w:
        if w.getframerate() != RATE or w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV at {RATE} Hz.")
        return w.readframes(w.getnframes())


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def wav_pcm(audio: bytes) -> bytes:
    with wave.open(io.BytesIO(audio)) as w:
        if w.getframerate() != RATE or w.getsampwidth() != 2:
            raise ValueError(f"Expected {RATE} Hz 16-bit audio, got {w.getframerate()} Hz.")
        return w.readframes(w.getnframes())


# ---------------------------------------------------------------------------
# make-sample: an agent's spoken answers, one WAV per field, with light outdoor noise
# ---------------------------------------------------------------------------

def make_sample(form_path: Path, out: Path, noise_db: float) -> None:
    form = load_form(form_path)
    sample = form["sample_answers"]
    if sample["voice"] not in VOICES:
        raise ValueError(f"'{sample['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    for text in sample["answers"].values():
        check_tags(text)

    client, billable = TimbreClient(), 0
    rng, sigma = random.Random(42), 32768 * 10 ** (noise_db / 20)
    for field in form["fields"]:
        text = sample["answers"].get(field["id"])
        if not text:
            continue
        clip = array("h", wav_pcm(client.synthesize(text, voice=sample["voice"], model=MODEL,
                                                    language=form["language"], audio_config=AUDIO)))
        billable += len(text)
        clip = array("h", bytes(int(0.3 * RATE) * 2)) + clip + array("h", bytes(int(0.4 * RATE) * 2))
        noisy = array("h", (max(-32768, min(32767, s + int(rng.gauss(0, sigma)))) for s in clip))  # wind, traffic
        write_wav(out / f"{field['id']}.wav", noisy.tobytes())
        print(f"  {field['id']:<15} {len(noisy) / RATE:4.1f}s  {text}")
    print(f"Saved {len(sample['answers'])} answers to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# fill, part 1: the spoken questions (Timbre 3), rendered once and reused
# ---------------------------------------------------------------------------

def render_prompts(form: dict, out: Path, client: TimbreClient) -> int:
    """One clip per question. Only sent again if its words, voice or language changed, so the app pays once."""
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    billable = 0
    out.mkdir(parents=True, exist_ok=True)
    try:
        for field in form["fields"]:
            path = out / f"{field['id']}.wav"
            wanted = {"text": field["prompt"], "voice": form["prompt_voice"], "language": form["language"]}
            if manifest.get(field["id"]) == wanted and path.exists():
                continue
            client.synthesize(field["prompt"], voice=form["prompt_voice"], model=MODEL, language=form["language"],
                              audio_config=AUDIO, output_file=path)
            manifest[field["id"]] = wanted
            billable += len(field["prompt"])
    finally:  # keep what was voiced, so a re-run after an error doesn't pay again
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return billable


# ---------------------------------------------------------------------------
# fill, part 2: one Prisma realtime session, keyterms swapped per field with update_settings
# ---------------------------------------------------------------------------

STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_BYTES = 1024  # 512 samples of 16-bit PCM: 32 ms at 16 kHz
FRAME_S = 512 / RATE
SETTLE_S = 1.2  # after an answer, how long to wait for its last transcript


def stream_headers(form: dict, key: str) -> dict:
    if not form["topic"].isascii():
        raise ValueError("'topic' is sent as a connection header, so write it in English letters.")
    return {
        "x-api-key-id": key,
        "model": STT_MODEL,
        "language_code": form.get("language", "hi-IN"),
        "format": "transcribe",       # digits for numbers and dates, which the form needs
        "topic": form["topic"],       # fixed for the session: what the whole form is about
        "x-sample-rate": str(RATE),
        "x-vad-threshold": "0.6",     # outdoors on a phone mic: wind and traffic, but the speaker is close
        "x-min-silence-ms": "800",    # people pause while reading out a number; don't cut them off
        "x-idle-timeout-sec": "120",  # the agent may look something up between fields
    }


def field_settings(field: dict) -> dict:
    """The update_settings frame for one field: only its keyterms, so a village list can't turn a mobile number into a name."""
    return {"type": "update_settings", "bias": {"list": field.get("keyterms", [])}}


async def listen_form(form: dict, answers: dict[str, bytes], key: str) -> tuple[dict[str, dict], float]:
    """Stream every answer through one session and return what Prisma heard for each field."""
    import websockets.exceptions

    try:
        ws = await websockets.connect(STT_STREAM_URL, additional_headers=stream_headers(form, key),
                                      open_timeout=15, max_size=2**20)
    except websockets.exceptions.InvalidStatus as err:
        code = err.response.status_code
        hint = " Check GNANI_API_KEY." if code in (401, 403) else ""
        raise ValueError(f"Prisma refused the stream with HTTP {code}.{hint}") from None
    except (websockets.exceptions.WebSocketException, TimeoutError) as err:
        raise ValueError(f"Could not open the Prisma stream: {err}") from None

    inbox: asyncio.Queue = asyncio.Queue()
    heard: dict[str, dict] = {}
    # Which field a transcript belongs to is decided by where its speech started in the session's audio,
    # not by when the transcript arrives. On a slow link a transcript can land after the next answer has
    # started streaming; filing it under "the current field" would shift every answer down the form.
    spans: list[tuple[float, float, str]] = []  # (start_ms, end_ms, field id) of each answer in the streamed audio
    owner: dict[str, str] = {}                  # utterance_id -> field id
    open_ids: set = set()                       # utterances Prisma opened (speech_start) that have no transcript yet
    unconfirmed: list[str] = []                 # fields whose update_settings has not been echoed yet, in send order

    def field_at(t_ms) -> str:
        """The field whose answer was streaming at t_ms (Prisma's speech_start time, in session audio)."""
        if isinstance(t_ms, (int, float)):
            for start, end, fid in spans:
                if start <= t_ms < end:
                    return fid
        return spans[-1][2]  # no usable time: the answer being streamed now

    def handle(msg: dict) -> None:
        kind = msg.get("type")
        if kind == "settings_updated" and unconfirmed:
            heard[unconfirmed.pop(0)]["keyterms_confirmed"] = True  # echoes come back in the order they were sent
        elif kind == "speech_start":
            uid = msg.get("utterance_id")
            open_ids.add(uid)
            owner[uid] = field_at(msg.get("t_ms"))
        elif kind == "transcript":
            uid = msg.get("utterance_id")
            open_ids.discard(uid)
            if msg.get("text", "").strip():
                h = heard[owner.get(uid) or field_at(None)]
                h["texts"].append(msg["text"].strip())
                h["latency_ms"].append(msg.get("latency"))
        elif kind == "error":
            raise ValueError(f"Prisma: {msg.get('message', msg)}")

    async def drain(quiet_s: float) -> None:
        """Read until every open utterance has its transcript and the line has been quiet for quiet_s."""
        deadline = loop.time() + 10
        while loop.time() < deadline:
            try:
                msg = await asyncio.wait_for(inbox.get(), 0.05 if open_ids or inbox.qsize() else quiet_s)
            except TimeoutError:
                if not open_ids:
                    return
                continue
            handle(msg)

    async def receive() -> None:  # the only reader of the socket; everything goes through the inbox
        async for raw in ws:
            if isinstance(raw, str):
                await inbox.put(json.loads(raw))

    seconds, receiver = 0.0, None
    try:
        hello = json.loads(await asyncio.wait_for(ws.recv(), 15))  # read the greeting before the reader starts
        if hello.get("type") != "connected":
            raise ValueError(f"Prisma did not accept the stream: {hello.get('message', hello)}")
        receiver = asyncio.create_task(receive())
        loop = asyncio.get_running_loop()
        for field in form["fields"]:
            pcm = answers.get(field["id"])
            if pcm is None:
                continue
            heard[field["id"]] = {"texts": [], "latency_ms": [], "keyterms_confirmed": False}
            # Swap keyterms before the answer starts. The change applies from the next speech segment.
            unconfirmed.append(field["id"])
            await ws.send(json.dumps(field_settings(field), ensure_ascii=False))
            audio = pcm + bytes(-len(pcm) % FRAME_BYTES)
            start_ms = spans[-1][1] if spans else 0.0
            spans.append((start_ms, start_ms + len(audio) / 2 / RATE * 1000, field["id"]))
            t0 = loop.time()
            for i in range(0, len(audio), FRAME_BYTES):  # real-time pace, like a live microphone
                delay = t0 + (i // FRAME_BYTES) * FRAME_S - loop.time()
                if delay > 0:
                    await asyncio.sleep(delay)
                await ws.send(audio[i:i + FRAME_BYTES])
            await ws.send(json.dumps({"type": "commit"}))  # the agent tapped "next" or went quiet: close the answer now
            seconds += len(audio) / 2 / RATE
            # Wait for this answer's transcripts before asking the next question. Anything later than that
            # is still filed under the right field by its speech_start time.
            await drain(SETTLE_S)
        await drain(3 * SETTLE_S)  # last call for late transcripts before closing the session
    except websockets.exceptions.ConnectionClosed as err:
        raise ValueError(f"Prisma closed the stream: {err}") from None
    finally:
        await ws.close()
        if receiver:
            receiver.cancel()
    return heard, seconds


# ---------------------------------------------------------------------------
# fill, part 3: Evon turns each spoken answer into a typed value; code checks it
# ---------------------------------------------------------------------------

EVON_TRIES = 4

TYPE_RULES = {
    "text": 'Return the name or text only, in the script it was spoken, without filler such as "नाम है". '
            '"value" is a string.',
    "phone": 'Return the 10-digit Indian mobile number as a string of digits only, no spaces or +91.',
    "number": 'Return the number as a JSON number. Spoken fractions count: "साढ़े तीन" is 3.5, "ढाई" is 2.5, '
              '"सवा दो" is 2.25, "पौने दो" is 1.75. Unit: {unit}.',
    "choice": 'Return the id of the one option the answer means. Options (id: label): {options}.',
    "date": 'Return the date as YYYY-MM-DD. Today is {today}. A date without a year is the most recent '
            'one on or before today.',
}

SYSTEM = (
    "You fill one field of a form from a field agent's spoken answer (a speech transcript, usually Hindi). "
    "Field: {label}. {rule} If the answer does not give a value for this field, use null. "
    'Reply with JSON only: {{"value": ..., "note": "a few English words on anything unclear, or empty"}}'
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
                **thinking_off(),  # Evon thinks by default; one field doesn't need it
                response_format={"type": "json_object"},  # without it Evon sometimes closes the JSON early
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
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    reply = response.choices[0].message.content or ""
    start = reply.find("{")
    try:
        parsed, _ = json.JSONDecoder().raw_decode(reply, max(start, 0))
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None
    return parsed if isinstance(parsed, dict) else {}


def check_value(field: dict, value, transcript: str, today: dt.date):
    """Return (value, problem). Numbers and digits are checked in code, never taken on trust."""
    kind = field["type"]
    if kind == "phone" and not value and re.fullmatch(r"[\d\s,.।-]*\d[\d\s,.।-]*", transcript):
        value = transcript  # nothing but digits was heard ("9, 8, 7, ..."), so Evon's empty answer doesn't lose them
    if value in (None, "", []):
        return None, "no value heard"
    if kind == "phone":
        spoken = re.sub(r"\D", "", transcript)
        if len(spoken) == 10:
            value = spoken  # Prisma wrote the digits itself: trust them over a rewrite
        value = re.sub(r"\D", "", str(value))
        if not re.fullmatch(r"[6-9]\d{9}", value):
            return value, "not a 10-digit mobile number"
        return value, ""
    if kind == "number":
        try:
            number = float(value)
        except (TypeError, ValueError):
            return value, "not a number"
        number = int(number) if number.is_integer() else number
        if not field.get("min", float("-inf")) <= number <= field.get("max", float("inf")):
            return number, f"outside {field.get('min')} to {field.get('max')}"
        return number, ""
    if kind == "choice":
        ids = [o["id"] for o in field["options"]]
        return (value, "") if value in ids else (value, "not one of the options")
    if kind == "date":
        try:
            day = dt.date.fromisoformat(str(value))
        except ValueError:
            return value, "not a date"
        if day > today or (today - day).days > 120:
            return day.isoformat(), "in the future or more than 120 days ago"
        return day.isoformat(), ""
    value = str(value).strip()
    return (value, "") if 0 < len(value) <= 80 else (value, "empty or too long")


def to_value(field: dict, transcript: str, llm, usage: dict, today: dt.date) -> tuple[object, str, str]:
    """Return (value, status, note) for one field."""
    if not transcript:
        return None, "check: nothing heard", ""
    if llm is None:  # --no-llm: keep the words, a person types the value later
        return transcript, "check: not converted (--no-llm)", ""
    rule = TYPE_RULES[field["type"]].format(
        unit=field.get("unit", "as asked"), today=today.isoformat(),
        options="; ".join(f"{o['id']}: {o['label']}" for o in field.get("options", [])))
    reply = ask_evon(llm, usage, SYSTEM.format(label=field["label"], rule=rule), transcript)
    value, problem = check_value(field, reply.get("value"), transcript, today)
    return value, ("ok" if not problem else f"check: {problem}"), str(reply.get("note") or "")


# ---------------------------------------------------------------------------
# fill, part 4: the record, a CSV row and a spoken read-back
# ---------------------------------------------------------------------------

def say_value(field: dict, value) -> str:
    """How the read-back says a value: option labels, digits in groups, dates in words."""
    if field["type"] == "choice":
        label = next((o["label"] for o in field["options"] if o["id"] == value), str(value))
        return label.split(" (")[0]
    if field["type"] == "phone":
        # Digit by digit, in two groups of five: "02763" read as a number would lose its zero.
        return " ".join(value[:5]) + ", " + " ".join(value[5:])
    if field["type"] == "date":
        months = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
        day = dt.date.fromisoformat(value)
        return f"{day.day} {months[day.month - 1]}"
    if field["type"] == "number" and field["id"] == "damage_percent":
        return f"{value} प्रतिशत"
    if field["type"] == "number":
        return f"{value} {field.get('unit_hi', '')}".strip()
    return str(value)


def readback_text(form: dict, rows: list[dict]) -> str:
    fields = {f["id"]: f for f in form["fields"]}
    said = [f"{fields[r['id']]['label_hi']}: {say_value(fields[r['id']], r['value'])}"
            for r in rows if r["status"] == "ok"]
    unsure = [fields[r["id"]]["label_hi"] for r in rows if r["status"] != "ok"]
    text = "फ़ॉर्म भर गया। " + "। ".join(said) + "।"
    if unsure:
        text += " <pauses> ये दोबारा जाँच लीजिए: " + ", ".join(unsure) + "।"
    return text


def csv_header(path: Path) -> list[str]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return next(csv.reader(f), [])


def write_record(form: dict, rows: list[dict], out: Path) -> tuple[Path, Path]:
    out.mkdir(parents=True, exist_ok=True)
    record = {
        "form": form["form"],
        "filled_at": dt.datetime.now().isoformat(timespec="seconds"),
        "complete": all(r["status"] == "ok" for r in rows),
        "values": {r["id"]: r["value"] for r in rows},
        "fields": rows,
    }
    record_path = out / "record.json"
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    columns = ["filled_at", "complete"] + [f["id"] for f in form["fields"]]
    csv_path, n = out / f"{form['form']}.csv", 1  # one row per filled form; the back office imports this
    while csv_path.exists() and csv_header(csv_path) != columns:  # the form's fields changed: start a new file
        n += 1
        csv_path = out / f"{form['form']}_{n}.csv"
    new = not csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Indian scripts
        writer = csv.DictWriter(f, fieldnames=columns)
        if new:
            writer.writeheader()
        writer.writerow({"filled_at": record["filled_at"], "complete": record["complete"], **record["values"]})
    return record_path, csv_path


def fill(form_path: Path, answers_dir: Path, out: Path, use_llm: bool, reuse_heard: bool) -> None:
    import websockets  # noqa: F401  (fail here, before anything is spent, if it is not installed)

    form = load_form(form_path)
    answers = {f["id"]: read_pcm(answers_dir / f"{f['id']}.wav")
               for f in form["fields"] if (answers_dir / f"{f['id']}.wav").exists()}
    if not answers:
        raise ValueError(f"No answer WAVs in {answers_dir}. Run make-sample first, or record one WAV per field, named by its id.")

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
    billable = render_prompts(form, out / "prompts", client)
    print(f"Questions: {out / 'prompts'} ({billable} new billable characters)")

    heard_path = out / "heard.json"
    if reuse_heard and heard_path.exists():  # change the form's rules or prompts and re-convert, without re-streaming
        heard, seconds = json.loads(heard_path.read_text(encoding="utf-8")), 0.0
        print(f"Reusing what Prisma heard from {heard_path.name} (no audio streamed).")
    else:
        print(f"Listening to {len(answers)} answers in one {STT_MODEL} session, keyterms swapped per field:")
        heard, seconds = asyncio.run(listen_form(form, answers, client.api_key))
        out.mkdir(parents=True, exist_ok=True)
        heard_path.write_text(json.dumps(heard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    today, rows = dt.date.today(), []
    for field in form["fields"]:
        if field["id"] not in heard:  # still a field on the form, so the form isn't complete without it
            rows.append({"id": field["id"], "label": field["label"], "transcript": "", "value": None,
                         "status": "no recording", "note": f"{field['id']}.wav is not in the answers folder",
                         "keyterms_sent": 0, "keyterms_confirmed": 0, "prisma_latency_ms": None})
            print(f"  {field['id']:<15} {'(no ' + field['id'] + '.wav)':<36} -> {'':<20} no recording")
            continue
        h = heard[field["id"]]
        transcript = " ".join(h["texts"])
        value, status, note = to_value(field, transcript, llm, usage, today)
        rows.append({"id": field["id"], "label": field["label"], "transcript": transcript, "value": value,
                     "status": status, "note": note, "keyterms_sent": len(field.get("keyterms", [])),
                     "keyterms_confirmed": h["keyterms_confirmed"], "prisma_latency_ms": h["latency_ms"]})
        shown = "" if value is None or not use_llm else str(value)[:20]
        print(f"  {field['id']:<15} {transcript[:36]:<36} -> {shown:<20} {status}")

    text = readback_text(form, rows)
    check_tags(text)
    readback = out / "readback.wav"
    client.synthesize(text, voice=form["prompt_voice"], model=MODEL, language=form["language"],
                      audio_config=AUDIO, output_file=readback)
    billable += len(text)

    # What the agent heard, end to end: question, answer, question, answer, ... read-back. For demos and QA.
    gap = bytes(int(0.4 * RATE) * 2)
    session = b"".join(read_pcm(out / "prompts" / f"{r['id']}.wav") + gap + answers[r["id"]] + gap
                       for r in rows if r["id"] in answers)
    write_wav(out / "session.wav", session + read_pcm(readback))

    record_path, csv_path = write_record(form, rows, out)
    done = sum(r["status"] == "ok" for r in rows)
    print(f"Saved {record_path}, a row in {csv_path.name}, readback.wav and session.wav to {out}. "
          f"{done}/{len(rows)} fields filled. Billable characters: {billable}. "
          f"Audio streamed to Prisma: {seconds:.1f} s. Evon: {usage['calls']} calls, {usage['tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample answers with Timbre 3")
    m.add_argument("--form", type=Path, default=HERE / "form.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_answers")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    m.add_argument("--noise-db", type=float, default=-46.0, help="background noise level in dBFS")
    f = sub.add_parser("fill", help="ask, listen, convert and save one filled form")
    f.add_argument("--form", type=Path, default=HERE / "form.json")
    f.add_argument("--answers", type=Path, default=HERE / "sample_answers",
                   help="folder with one 16 kHz mono WAV per field, named by field id")
    f.add_argument("--out", type=Path, default=HERE / "out")
    f.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm keeps the transcripts and marks every field for checking")
    f.add_argument("--reuse-heard", action="store_true",
                   help="convert the transcripts saved in OUT/heard.json again, without streaming to Prisma")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_answers", args.force)
        make_sample(args.form, args.out, args.noise_db)
    else:
        fill(args.form, args.answers, args.out, args.llm, args.reuse_heard)


if __name__ == "__main__":
    run(main)
```

</details>
