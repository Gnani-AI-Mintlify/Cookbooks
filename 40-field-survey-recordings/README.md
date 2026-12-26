# Field survey answers from offline recordings

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Let survey enumerators record each household interview on a phone, even with no network, and get a filled questionnaire per household later, with every answer that needs a second look listed with its time in the recording.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 43 seconds from the three sample interviews: Ramesh Bhuria gives his name, village and household size; Sunita Damor says "four... no, no, five" and then names two ages for her one child; Kamla Bai isn't sure which ration card she has and has no mobile phone. In the filled questionnaire, the corrected "five" is saved, and the other three moments are listed for a supervisor to check.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹1.06 to fill in the three sample questionnaires (192.2 seconds of audio). The test in [Step 4](#step-4-test-it-for-free) and the answer check in [Step 7](#step-7-optional-check-the-answers-against-the-right-ones) are free. |
| **Difficulty** | Intermediate. No coding, but you write your questionnaire in a settings file. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी), with a few English words. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. For your own interviews: the recordings, and the free tool ffmpeg if they are too big to upload ([how](#prepare-your-recordings)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Use it in the field](#use-it-in-the-field)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

It is built for a made-up nutrition NGO in Dhar district, Madhya Pradesh. Its enumerators (the field staff who go door to door asking survey questions) visit villages where the phone shows no signal. Typing answers into a form on a doorstep is slow, and in wind or a crowd of neighbours it is easy to mistype a number. So they simply **record the whole interview** on the phone. Back at the block office, where there is Wi-Fi, they copy the recordings into one folder, and this program fills in the questionnaire for them.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| **The questionnaire** ([survey.json](survey.json)) | Each question: how the enumerator asks it, a few words that show it was asked, and what kind of answer it takes (a name, a number, one of a few options, yes or no, or a mobile number). | `"ask": "घर में कुल कितने लोग रहते हैं?"` ("How many people live in the house?"), `"listen_for": ["कितने लोग"]` |
| **The recordings** | One audio file per household, named after the household. Three made-up sample interviews are included, so you don't need any for the first run. | `HH-0141.wav` |

**For each recording it hasn't seen before, it:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1. **Listens** | Writes down every word with times, after cleaning up background noise. It works out which voice is the enumerator and which is the household. The questionnaire's own words are given to Prisma as **keyterms** (words to expect), so it spells them the way the rules look for them. | **Prisma**, Gnani's speech-to-text service (it turns speech into written text) |
| 2. **Finds each question** | Looks for each question's `listen_for` words in what the enumerator said. A question that never comes up is marked **not asked**. | Your computer |
| 3. **Reads each answer** | Takes what the household said next, turns spoken numbers into digits ("साढ़े सात हज़ार" becomes `7500`), and matches options ("बीपीएल वाला" becomes `BPL`). | Your computer |
| 4. **Flags what to check** | Marks an answer **check** if it heard no answer, more than one number, a number out of range, no option it knows, or an unsure word like "शायद" (maybe). | Your computer |
| 5. **Saves** | One row per household in a spreadsheet, and a list of what to check. | Your computer |

Gnani's text-to-speech service, **Timbre 3**, is only used to make the sample interviews, so no real person's voice is in this folder.

**It never guesses quietly.** If Sunita says "चार... नहीं नहीं, पाँच" ("four... no, no, five"), the program keeps the number after the correction. If she says "एक है, तीन साल की बेटी" ("one, a three-year-old daughter"), it saves the first number but lists the answer for checking, because a rule can't be sure which number answers the question. An age, a weekly amount where the question is monthly, or "it used to be ours" is listed for checking too. A supervisor listens to just those few seconds of the recording, not the whole interview.

**It only sends each recording once.** It remembers which recordings it has filled in, so you can copy new interviews into the same folder every evening and run it again. Only the new ones are sent and paid for.

**You get:**

| You get | What it is |
|---|---|
| **The answers** (`answers.csv`) | One row per household, one column per question, and a `to_check` column. Opens in Excel or Google Sheets. |
| **The list to check** (`review.md`) | Every answer that needs a second look: the time in the recording, what was heard, what was saved and why it was flagged. |
| **One file per interview** (`interviews/HH-0141.json` …) | Each answer with what was heard and when, and the whole interview written out, labelled enumerator or household. |

Plain rules fill in the answers, not an AI writing model, so a household's details only go to Prisma, and you can predict exactly what each rule does.

## Which languages does this work with?

The words come from your recordings. Prisma writes them down in the languages you set in [survey.json](survey.json), and the program then matches them against your questionnaire, which you write in the same language.

| Set `language_code` in [survey.json](survey.json) to | For interviews in | What to expect |
|---|---|---|
| `hi-IN,en-IN` | **Hindi, with a few English words** | **Recommended.** This is what the sample uses and what was tested. Hindi comes back in Hindi script; English words like "BPL", "survey" or "center" often come back in English letters, so list both spellings in `listen_for` and `say`. Numbers spoken as Hindi words are read. |
| `mr-IN,hi-IN`, `gu-IN`, `ta-IN` and so on | **Marathi, Gujarati, Tamil or another Indian language** | **Not tested.** Questions, options and yes/no words work if you write them in that language in [survey.json](survey.json) (`yes_words` and `no_words` for yes/no). But the program only knows Hindi and English number words, so number and phone answers spoken in another language come out **check: no number heard**. |
| `indic-auto` | Interviews where you don't know the language | **Not tested.** Prisma works out the language. The same number-word limit applies. |

**Why is the sample in Hindi?** Hindi is the language of most household surveys in Madhya Pradesh, and a survey team there writes its questionnaire in Hindi. The enumerator reads the questions from it word for word, which is what lets the program find each question in the recording.

**Why Hindi script, and not English letters?** Prisma writes Hindi in Hindi script, so the program can only match words written the same way. Write your questions, `listen_for` words and options in Hindi script (`"कितने लोग"`, not `"kitne log"`). **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `kitne log` in English letters and it turns into `कितने लोग` as you go. Paste the result into [survey.json](survey.json).

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [fill_survey_forms.py](fill_survey_forms.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [survey.json](survey.json) | **The questionnaire:** nine questions of a household nutrition survey, and where the recordings are. | **Yes**, for your own survey ([how](#write-your-own-questionnaire)) |
| [sample_interviews.json](sample_interviews.json) | **The sample interviews, word for word**, and the answers each one should give. Used to make the sample recordings and by the free check in [Step 7](#step-7-optional-check-the-answers-against-the-right-ones). | No |
| `sample_recordings/` | **The three sample recordings**, 16 kHz mono like a phone's voice recorder, with wind, voices or microphone hiss added. Every voice is a Timbre 3 voice, not a real person, and every name, village and phone number is made up. | No. Use your own recordings instead ([how](#prepare-your-recordings)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the sample interviews sound like, so you know what to expect. | No |
| `out/` | Appears after your first run. The answers, the list to check and one file per interview are saved here. | No |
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

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`40-field-survey-recordings`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Later: your interview recordings

To fill in real questionnaires, you need the recordings from the enumerators' phones. See [Prepare your recordings](#prepare-your-recordings). **You don't need any for the first run.**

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

This runs the whole program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** It tells you how many seconds of audio a real run would send.

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The `--poll 0` option means the test doesn't wait between checks on the pretend service.

**Windows:**

```powershell
python dry_run.py fill_survey_forms.py fill --poll 0 --out out/test_survey
```

**Mac:**

```bash
python3 dry_run.py fill_survey_forms.py fill --poll 0 --out out/test_survey
```

**You should see** each recording, then every question of every interview, then a summary:

```text
पोषण सर्वे 2026, धार ब्लॉक (Narmada Gram Vikas Samiti): 3 recording(s) in sample_recordings, 3 not sent before.
  HH-0141.wav     61.2 s  new
  HH-0142.wav     70.1 s  new
  HH-0143.wav     60.8 s  new
  Waiting for 3 Prisma job(s)...
  3 job(s) finished in 0s
  HH-0141  head_name        -                         not asked
  HH-0141  village          -                         not asked
  HH-0141  members          -                         not asked
  ...
Saved 3 questionnaire(s) to answers.csv, and 27 answer(s) to check to review.md, in out\test_survey. Prisma audio: 192.2 s. Billable characters: 0
[dry run] 12 request(s), 0 billable characters
```

(On a Mac the folder is shown as `out/test_survey`.)

In a test run, the pretend Prisma sends back the same short placeholder transcript for every recording (a meeting about a "payment API", not your interview). None of your questions are in it, so **every answer comes out `not asked`. That's expected.** What the test does check is your [survey.json](survey.json), every recording and the output files. `Prisma audio: 192.2 s` is what a real run would send.

If you run the same test again, it says `0 not sent before` and `Nothing new to send`, because it remembers which recordings it has already done. That is the same thing a real run does. Delete the `out/test_survey` folder to test again from the start.

### Step 5: Fill in the sample questionnaires for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The three sample recordings are already in `sample_recordings/`, so you can go straight to filling them in:

**Windows:**

```powershell
python fill_survey_forms.py fill
```

**Mac:**

```bash
python3 fill_survey_forms.py fill
```

This takes under a minute and costs about ₹1.06. **You should see** every answer of every interview, with `ok` or the reason to check it:

```text
पोषण सर्वे 2026, धार ब्लॉक (Narmada Gram Vikas Samiti): 3 recording(s) in sample_recordings, 3 not sent before.
  HH-0141.wav     61.2 s  new
  HH-0142.wav     70.1 s  new
  HH-0143.wav     60.8 s  new
  Waiting for 3 Prisma job(s)...
  3 job(s) finished in 22s
  HH-0141  head_name        रमेश भूरिया               ok
  HH-0141  village          जामली                     ok
  HH-0141  members          6                         ok
  ...
  HH-0141  monthly_income   7500                      ok
  HH-0141  mobile           9876543210                ok
  HH-0142  head_name        मुकेश डामोर               ok
  HH-0142  village          कुंडी                     ok
  HH-0142  members          5                         ok
  HH-0142  children_under5  1                         check: heard more than one number: 1, 3
  ...
  HH-0143  ration_card      BPL                       check: the answer sounds unsure
  HH-0143  anganwadi        yes                       ok
  HH-0143  water_source     -                         not asked
  HH-0143  monthly_income   10000                     ok
  HH-0143  mobile           -                         check: no phone number heard
Saved 3 questionnaire(s) to answers.csv, and 4 answer(s) to check to review.md, in C:\...\40-field-survey-recordings\out\survey. Prisma audio: 192.2 s. Billable characters: 0
```

**How to read an answer line:**

| Part | What it means |
|---|---|
| `HH-0142` | The household: the recording's file name. |
| `members` | The question's `id` in [survey.json](survey.json). |
| `5` | The answer that was saved. `-` means nothing was saved. |
| `ok` | The answer was clear. |
| `check: ...` | Saved or not, a person should listen to it. The reason follows. |
| `not asked` | The enumerator never asked this question in the recording. |

Prisma told the enumerator and the household apart correctly in every turn of all three interviews, through the wind, the background voices and the hiss. 23 of the 27 answers came out `ok`, and all 23 are right, including Sunita's corrected "पाँच" (five) and both mobile numbers read out digit by digit. The four flagged answers are the moments planted in the sample: two numbers for one question, an unsure "शायद" (maybe), a skipped question and a household with no phone. If a village comes back as a word that isn't on the list, it is flagged instead of guessed. A line may show `Retrying (1 of 3): Prisma returned 429` if your key is busy; the program waits and carries on.

### Step 6: Read the answers and the list to check

Open the `out` folder inside this folder, then the `survey` folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **answers.csv** | One row per household, one column per question. `to_check` lists the questions to listen to again. | Double-click to open in Excel. |
| **review.md** | The list to check: for each flagged answer, the time in the recording, what was heard, what was saved and why. | Any text editor. It looks best in VS Code (press **Ctrl + Shift + V**, or **Cmd + Shift + V** on a Mac, to see it formatted). |
| **interviews** (folder) | `HH-0141.json` and so on: every answer with what was heard and when, and the whole interview written out. | Any text editor. |
| **synced.json** | Which recordings have already been filled in, so they aren't sent again. | You don't need to open it. Delete it to send everything again. |
| **jobs.json** | Recordings Prisma is still working on, so a run that stopped early can collect them later. | You don't need to open it. |

`answers.csv` from the run above:

```text
household,recording,seconds,head_name,village,members,children_under5,ration_card,anganwadi,water_source,monthly_income,mobile,to_check
HH-0141,HH-0141.wav,61.2,रमेश भूरिया,जामली,6,2,BPL,yes,handpump,7500,9876543210,
HH-0142,HH-0142.wav,70.1,मुकेश डामोर,कुंडी,5,1,AAY,no,well,6000,9876543210,children_under5
HH-0143,HH-0143.wav,60.8,कमलाबाई,मोहनपुर,3,1,BPL,yes,,10000,,ration_card water_source mobile
```

And part of `review.md`:

```text
## HH-0142 (HH-0142.wav)

| At | Question | Heard | Saved | Why |
|---|---|---|---|---|
| 00:34 | Children under 5 | एक है तीन साल की बेटी। | 1 | heard more than one number: 1, 3 |

## HH-0143 (HH-0143.wav)

| At | Question | Heard | Saved | Why |
|---|---|---|---|---|
| 00:35 | Ration card | पता नहीं भैया शायद BPL वाला है। | BPL | the answer sounds unsure |
| - | Drinking water | - | - | not asked |
| 00:55 | Mobile number | नहीं, हमारे पास मोबाइल नहीं है। | - | no phone number heard |
```

To check an answer, play the recording from `00:34` and listen for a few seconds, then correct `answers.csv` by hand. Your corrections are kept (in `corrections.json`) when you run the program again. If you use Excel, save as **CSV UTF-8**. A column you add, or a row whose household number was changed, can't be put back; the program says so and keeps your file under a dated name. Put a letter in household numbers (`HH-0141`), because Excel shortens long plain numbers. Here the saved `1` is right: Sunita has one child, aged three.

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

**Run it again** (the same command as Step 5) and nothing is sent: it says `0 not sent before`, `Nothing new to send`, and `Prisma audio: 0.0 s`. Copy a new recording into `sample_recordings/` and only that one is sent. Add `--again` to send every recording again.

### Step 7 (optional): Check the answers against the right ones

[sample_interviews.json](sample_interviews.json) has the right answer for every question of the three sample interviews. `check` compares them with what the program saved. It reads only files on your computer, so it is free and works without the internet.

**Where to type this:** the same terminal, line starting `(.venv)`.

**Windows:**

```powershell
python fill_survey_forms.py check
```

**Mac:**

```bash
python3 fill_survey_forms.py check
```

**You should see:**

```text
  HH-0141  9 of 9 right
  HH-0142  9 of 9 right
  HH-0143  8 of 9 right
      head_name: expected कमला बाई, got कमलाबाई (ok)
26 of 27 answers match sample_interviews.json. 4 were flagged for checking; 1 wrong answer(s) were not flagged.
```

The one "wrong" answer that wasn't flagged is a spacing difference: Prisma wrote "कमला बाई" as one word, "कमलाबाई". It is the same name, but `check` compares text exactly. To check your own interviews the same way, see [Measure it on your own interviews](#measure-it-on-your-own-interviews).

### Step 8 (optional): Make the sample interviews again

You only need this if you change [sample_interviews.json](sample_interviews.json). Timbre 3 speaks every line, the program places them one after another like a single phone recording, makes the household's voice a little quieter (they stand further from the phone), and adds the background noise. It costs about ₹3.27 (1,818 characters) and takes under a minute. Save them to a new folder, so the recordings that come with this cookbook in `sample_recordings/` stay as they are.

**Where to type this:** the same terminal, line starting `(.venv)`.

**8a. Make the recordings:**

**Windows:**

```powershell
python fill_survey_forms.py make-sample --out out/sample_recordings
```

**Mac:**

```bash
python3 fill_survey_forms.py make-sample --out out/sample_recordings
```

**You should see** one line per turn and one per interview, ending like this:

```text
  HH-0141  enumerator  7.7s  नमस्ते, मैं नर्मदा ग्राम विकास समिति से पूजा हूँ। हम पोष
  HH-0141  respondent  1.3s  हाँ जी, ठीक है।
  ...
  -> HH-0141.wav  61.2 s, 16 kHz mono, wind noise at 10 dB
  ...
  -> HH-0143.wav  60.8 s, 16 kHz mono, hiss noise at 14 dB
Saved 3 interview(s) to out\sample_recordings. Billable characters: 1814
```

If you leave out `--out`, the program stops before it sends anything and says `sample_recordings is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**8b. Fill in the new recordings:**

**Windows:**

```powershell
python fill_survey_forms.py fill --audio out/sample_recordings --out out/survey_new
```

**Mac:**

```bash
python3 fill_survey_forms.py fill --audio out/sample_recordings --out out/survey_new
```

## Make it your own

### Write your own questionnaire

Open [survey.json](survey.json) in any text editor (Notepad, TextEdit, VS Code) and change it to your survey.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

The file has two parts: **the settings at the top**, and **the questions** (`questions`), one entry per question, in the order the enumerator asks them.

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `survey` | The survey's name. Shown at the top of the list to check. Optional. | `"पोषण सर्वे 2026, धार ब्लॉक (Narmada Gram Vikas Samiti)"` |
| `recordings` | The folder the recordings are in, inside this folder. | `"sample_recordings"` |
| `language_code` | The languages spoken, main one first, separated by commas. | `"hi-IN,en-IN"`. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `format` | How Prisma writes the words. `codemix` keeps English words in English letters. `transcribe` and `verbatim` also work. | `"codemix"` |
| `keyterms` | Extra words for Prisma to expect, like your organisation's name or local words. Every `listen_for` and option word is added for you. Up to 200 in all. Optional. | `["नर्मदा ग्राम विकास समिति", "पोषण", "फलिया"]` |
| `unsure_words` | Words that mean the person isn't sure. An answer containing one is flagged. Optional. | `["शायद", "पता नहीं", "याद नहीं"]` |
| `correction_words` | Words a person says when correcting themselves. For a number, the number after the last one is kept. Optional. | `["नहीं नहीं", "मतलब", "sorry"]` |
| `speakers` | The most voices in one recording. Optional, default `2`. Use `3` if another family member often answers too. | not set |
| `yes_words`, `no_words` | The words that mean yes and no, for yes/no questions. Optional. The defaults are Hindi and English, like `हाँ`, `जी हाँ`, `नहीं`, `yes`, `no`. | not set |

#### Each question

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the question. It is the column name in `answers.csv`. | **Needed.** Every question needs a different one. Use English letters and `_`, like `children_under5`. |
| `label` | The question's name in the list to check. | Optional. |
| `type` | What kind of answer it takes. See [the five kinds of answer](#the-five-kinds-of-answer). | **Needed.** `text`, `number`, `choice`, `yes_no` or `phone`. |
| `ask` | The question, exactly as the enumerator reads it out. | **Needed.** It is what enumerators read from, and what the sample voices. |
| `listen_for` | One or more words from the question that show it was asked. The program looks for them in what the enumerator said. | **Needed.** Pick words only this question uses: `"कितने लोग"` for household size, `"साल से कम"` for children under five. A list in square brackets. |
| `options` | For a `choice` question: each answer's `value` (what goes in the spreadsheet) and `say` (the words people use for it, as whole words: list "नलके" as well as "नल"). | **Needed for `choice`.** At least 2. |
| `min`, `max` | For a `number` question: the smallest and biggest sensible answer. A number outside is flagged. | Optional. |
| `drop` | For a `text` question: words to remove from the answer, like "मेरा नाम ... है" ("my name is"). | Optional. |

#### The five kinds of answer

| `type` | Use it for | What is saved | When it is flagged |
|---|---|---|---|
| `text` | Names and anything free-form | What the household said, minus the `drop` words: "मेरा नाम रमेश भूरिया है" becomes `रमेश भूरिया` | Nothing left after dropping words |
| `number` | Counts and amounts | The number as digits: "लगभग साढ़े सात हज़ार रुपये" becomes `7500`. So do "7.5 हज़ार" and "Rs.7500" | No number; more than one number without a correction word; outside `min` to `max`; a rough amount ("कुछ हज़ार"); a decimal on its own ("2.5"); an age ("तीन साल का") when the question isn't about age; a day, week or year when the question asks for a month; a limit ("दस से कम"); people named one by one ("मैं, पत्नी और दो बच्चे") |
| `choice` | One of a few answers | The option's `value`: "कुएँ से लाते हैं" becomes `well` | No option matched, more than one, or only part of a longer word: "नलजल" is not saved as "नल" |
| `yes_no` | Yes or no questions | `yes` or `no` | Neither, or both; something that has stopped ("पहले था", "बंद हो गया") |
| `phone` | A 10-digit mobile number | The digits: "नौ आठ सात छह पाँच, ..." becomes `9876543210` | No digits, or not 10 digits starting with 6, 7, 8 or 9; two different numbers; extra digits; "नहीं" with a number. A number after a correction word replaces the one before it |

Every kind is also flagged if the answer has an `unsure_words` word in it, and every question the enumerator never asked is marked `not asked`.

#### Example: one question, explained

Here is the ration card question. The left side is exactly what's in [survey.json](survey.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{                                                  -> one question starts
  "id": "ration_card",                             -> the column in answers.csv
  "label": "Ration card",                          -> its name in review.md
  "type": "choice",                                -> one of the options below
  "ask": "आपके पास कौन सा राशन कार्ड है?",            -> what the enumerator reads out
  "listen_for": ["राशन", "ration"],                -> either word means it was asked
  "options": [                                     -> the possible answers
    {"value": "AAY", "say": ["अंत्योदय", "antyodaya"]},  -> "अंत्योदय कार्ड है" saves AAY
    {"value": "BPL", "say": ["बीपीएल", "BPL", "गरीबी रेखा"]},
    {"value": "APL", "say": ["एपीएल", "APL"]},
    {"value": "none", "say": ["कोई कार्ड नहीं", "कार्ड नहीं है", "no card"]}  -> no comma: last option
  ]
}                                                  -> put a comma here if another question follows
```

#### A blank template to start from

Copy this into [survey.json](survey.json) (replacing everything), then replace each part in capitals. To add a question, copy a block from `{"id": ...` to its closing `}`, put a comma after the previous one, and give it a new `id`.

```json
{
  "survey": "YOUR SURVEY NAME",
  "recordings": "my_recordings",
  "language_code": "hi-IN,en-IN",
  "format": "codemix",
  "keyterms": ["YOUR ORGANISATION"],
  "unsure_words": ["शायद", "पता नहीं"],
  "correction_words": ["नहीं नहीं", "मतलब"],
  "questions": [
    {
      "id": "QUESTION_ID",
      "label": "WHAT IT ASKS",
      "type": "number",
      "ask": "THE QUESTION, AS THE ENUMERATOR SAYS IT?",
      "listen_for": ["WORDS FROM THE QUESTION"],
      "min": 0,
      "max": 20
    },
    {
      "id": "QUESTION_ID_2",
      "label": "WHAT IT ASKS",
      "type": "choice",
      "ask": "THE QUESTION?",
      "listen_for": ["WORDS FROM THE QUESTION"],
      "options": [
        {"value": "ANSWER_1", "say": ["WORDS FOR ANSWER 1"]},
        {"value": "ANSWER_2", "say": ["WORDS FOR ANSWER 2"]}
      ]
    }
  ]
}
```

**Keep the punctuation exactly like the example:** quotes around every piece of text, a comma between items, and no comma after the last item in a list. If you break this, the program stops with a message like `Expecting ',' delimiter: line 12 column 5`, which tells you the line to look at.

#### Check your questionnaire for free

Put the recordings in a folder called `my_recordings` in this folder, then run:

**Windows:**

```powershell
python dry_run.py fill_survey_forms.py fill --poll 0 --out out/test_mine
```

**Mac:**

```bash
python3 dry_run.py fill_survey_forms.py fill --poll 0 --out out/test_mine
```

This checks every question in [survey.json](survey.json) and every recording, without sending anything, and the `Prisma audio:` line tells you what a real run would cost. Then fill them in for real with `python fill_survey_forms.py fill --out out/my_survey` (Mac: `python3`).

#### Measure it on your own interviews

1. **Pick 5 to 10 real interviews** that look like your survey: the same villages, enumerators and noise.
2. **Write down the right answers** for each one, in a file shaped like [sample_interviews.json](sample_interviews.json): each interview needs its `id` (the recording's name without `.wav`) and `expected`, with the right answer for each question `id`. Use `null` for a question that wasn't asked or answered. The `voices`, `noise` and `turns` fields are only for making sample interviews, so leave them out.
3. **Fill them in, then check** with your file:

**Windows:**

```powershell
python fill_survey_forms.py check --answers out/my_survey/interviews --expected my_answers.json
```

**Mac:**

```bash
python3 fill_survey_forms.py check --answers out/my_survey/interviews --expected my_answers.json
```

Look hardest at **wrong answers that were not flagged**: those are the ones a supervisor would never listen to. Add the spellings Prisma used to `say` or `listen_for` until that number is 0.

### Prepare your recordings

| Rule | Why |
|---|---|
| **One recording per household, named after the household**, like `HH-0141.m4a` | The name becomes the household's row in `answers.csv`. Two files with the same name (`HH-0141.wav` and `HH-0141.m4a`) stop the program. |
| **The phone's own voice recorder is fine.** M4A, MP3, WAV, OGG, OPUS, AMR, AAC, FLAC, MP4 and WEBM all work | Prisma reads them all. A WAV must be 16-bit. |
| **Up to 10 MB per file** | Prisma's upload limit. That is about 5 minutes of 16 kHz WAV, but about 20 minutes of a voice recorder's M4A at 64 kbps. |
| **The enumerator reads each question as written** | The program finds questions by their `listen_for` words. A question asked in quite different words is marked `not asked`. |
| **The phone close to both people, out of the wind** | Less noise means fewer misheard answers. Noise clean-up helps, but can't recover a word lost in a gust. |
| **All in one folder** inside this folder, named in `recordings` | `my_recordings/` |

If a recording is too big, shrink it to a small MP3 with the free tool [ffmpeg](https://ffmpeg.org/download.html). Install it, then run (the same command on Windows and Mac, in the folder where the recording is):

```bash
ffmpeg -i HH-0141.wav -ac 1 -ar 16000 -b:a 32k HH-0141.mp3
```

At 32 kbps, a 10 MB file holds about 40 minutes of speech, and Prisma hears it just as well. Then delete or move the big original, so the folder doesn't have two files called `HH-0141`.

### Change the sample interviews

[sample_interviews.json](sample_interviews.json) is what the made-up enumerators and households say. `make-sample` voices it ([Step 8](#step-8-optional-make-the-sample-interviews-again)), and `check` compares with its `expected` answers.

| Field | What it means |
|---|---|
| `id` | The household's name. The recording is saved as `ID.wav`. |
| `language` | The language Timbre 3 speaks the lines in: `hi-IN`. |
| `voices` | Exactly two people, `enumerator` and `respondent`, each with one of [the 13 voices](#the-13-voices). |
| `noise` | Background noise: `kind` is `wind` (gusts), `voices` (people talking nearby) or `hiss` (a cheap microphone); `snr_db` is how much louder speech is than the noise, from 0 to 40 (lower is noisier). Leave it out for a clean recording. |
| `turns` | Each line, in order: `speaker` (`enumerator` or `respondent`) and `text`. Write numbers as words, the way people say them. |
| `expected` | The right answer for each question `id`, or `null` if it wasn't asked or answered. |

What the sample interviews test:

| Interview | Voices and noise | What happens in it |
|---|---|---|
| **HH-0141** | Pooja (Shivani) and Ramesh (Harshad), wind at 10 dB | Clear answers to all nine questions: "साढ़े सात हज़ार" (seven and a half thousand) for income, and a mobile number read in groups of digits. |
| **HH-0142** | Pooja (Shivani) and Sunita (Kalpana), voices at 12 dB | Two women's voices to tell apart. Sunita corrects herself ("चार... नहीं नहीं, पाँच") and names two numbers for her one child ("एक है, तीन साल की बेटी"). |
| **HH-0143** | Dinesh (Prakash) and Kamla Bai (Lakshmi), hiss at 14 dB | Kamla isn't sure of her ration card ("पता नहीं, शायद बीपीएल"), Dinesh forgets the drinking water question, and the household has no mobile. |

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Two voices of the same gender, as in HH-0142, are the harder test for telling voices apart; Prisma got every turn right there too.

### Add feelings with audio tags

Tags only matter in [sample_interviews.json](sample_interviews.json), where they change how Timbre 3 speaks a line, like `<sigh> पता नहीं भैया, शायद बीपीएल वाला है।`. The effect lasts until the next tag or the end of the line. Prisma doesn't write tags down, so they never reach the answers.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Prisma tips for survey recordings

- **Short and local words are the hardest.** Every number, name and option word the questionnaire needed came through in the run above, but a single-word answer is the easiest to mishear: in an earlier run "जामली" came back as "जाम लें", even though it was a keyterm. The other slips were local words the answers didn't depend on: "फलिया" (a hamlet) as "थलिया", and the greeting "राम राम" as "रामदा". When you find a mishearing like this in `review.md`, add Prisma's spelling to that option's `say` list (`"say": ["जामली", "जाम लें"]`), so it is matched next time. Asking enumerators to let people answer in a sentence ("हमारा गाँव जामली है") helps too.
- **Expect English words in English letters.** In `codemix`, Prisma wrote "survey", "record", "center" and "BPL" in English letters, but "मोबाइल" and "राशन कार्ड" in Hindi script. List both spellings in `listen_for` and `say` for any word that could go either way.
- **Let Prisma tell the voices apart, then find the enumerator by the questions.** Prisma numbers the voices but doesn't know who is who, so the program picks the voice that asks the most questions. It labelled every turn of all three interviews correctly, including the two women in HH-0142.
- **Leave noise clean-up on.** It is always on in this program (`with_denoise`), and it adds processing time on Gnani's side, not cost. Through wind, background voices and hiss, every numeric answer and both mobile numbers came back right.
- **Hindi numbers come back as words.** Prisma wrote "साढ़े सात हज़ार" and every mobile number as Hindi words, which the program turns into digits on your computer.
- **Names can lose or gain a space.** "कमला बाई" came back as "कमलाबाई". It is saved as `ok`, because it is the same name, so match names loosely when you join `answers.csv` with another list.

## Use it in the field

- **Each enumerator records on their own phone**, in the voice recorder app, and names each file with the household id from the sampling list (`HH-0141`) before moving to the next house. At the start of each recording, they say they are recording and ask for permission, as the sample interviews do.
- **Each evening, at the block office**, they copy the day's recordings into the same folder (by USB cable, or from a shared drive once there is Wi-Fi), and the supervisor runs `python fill_survey_forms.py fill --out out/my_survey`. Only the new recordings are sent. With 10 enumerators and 8 households each, that is 80 recordings a day, in one run.
- **The supervisor works through `review.md`**, listening only to the flagged seconds, and corrects `answers.csv`. Questions marked `not asked` are worth a word with that enumerator.
- **Load `answers.csv` into your survey database or dashboard.** Every column is one question `id`, and every row one household, so it imports like a spreadsheet export from a form app. For a quick count in Python:

```python
import csv

with open("out/my_survey/answers.csv", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
no_anganwadi = [r["household"] for r in rows if r["anganwadi"] == "no" and r["children_under5"] not in ("", "0")]
print(f"{len(no_anganwadi)} of {len(rows)} households have young children who don't go to the anganwadi: {no_anganwadi}")
```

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
| `Timbre API returned 401` or `403` | The key is wrong or has expired (only when making sample interviews). | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 401: ...` or `403` | Prisma did not accept the key. | Check the key in `.env`, or copy a fresh one from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): Prisma returned 429. Waiting 10s.` | Your key is sending requests faster than Prisma allows, often because another program is using the same key. | Nothing. The program waits and tries again by itself. |
| `NOT FILLED  HH-0141.m4a: Prisma could not transcribe it (FAILED): ...` | Prisma could not read one recording. The rest of the line says why. The other interviews are saved. | Play the file to check it isn't empty or damaged, then convert it ([how](#prepare-your-recordings)) and run the same command again. Only the missing ones are sent. |
| `NOT FILLED  HH-0141.m4a: still running after 900s` | Gnani was slow to finish. | Run it again later, or add `--timeout 1800` to wait longer. The next run collects the finished transcript, so you don't pay for it twice. |
| `Error: Missing field 'listen_for' in an input file. Check that file for a missing or misspelled name.` | A field the program needs is missing from [survey.json](survey.json) or [sample_interviews.json](sample_interviews.json), or is misspelled. | Compare your file with [Each question](#each-question) or [Change the sample interviews](#change-the-sample-interviews). |
| `Error: survey.json needs a 'questions' list.` | The `questions` list is missing. | Use the [blank template](#a-blank-template-to-start-from). |
| `Error: survey.json has no questions. Add at least one under "questions".` | The `questions` list is empty. | Add a question, using the [blank template](#a-blank-template-to-start-from). |
| `Error: Question ids in survey.json must be unique.` | Two questions have the same `id`. | Give each question a different `id`. |
| `Error: Question head_name: 'type' must be one of: text, number, choice, yes_no, phone.` | A `type` is misspelled. | Use one of [the five kinds of answer](#the-five-kinds-of-answer). |
| `Error: Question head_name: 'ask' must be the question as the enumerator says it.` | `ask` is empty. | Write the question as the enumerator reads it. |
| `Error: Question head_name: 'listen_for' must be a list of words in square brackets, like ["राशन"].` | `listen_for` is missing its square brackets, or is empty. | Write it as `"listen_for": ["मुखिया"]`. |
| `Error: Question head_name: 'drop' has an empty or non-text entry.` (or `'listen_for'`, `'say'`, `'keyterms'`) | A list has an empty `""` or a number in it. | Remove the empty entry, and put quotes around every word. |
| `Error: Question village: a choice question needs at least 2 options.` | A `choice` question has fewer than two `options`. | Add another option, or make it a `text` question. |
| `Error: Question village: every option needs a 'value'.` | An option's `value` is empty. | Give every option a `value`, like `"well"`. |
| `Error: Question members: 'min' and 'max' must be numbers, with min no bigger than max.` | `min` or `max` is in quotes, or `min` is bigger than `max`. | Write them without quotes, like `"min": 1, "max": 30`. |
| `Error: language_code 'hindi' in survey.json must be 1 to 4 of: ...` | A language code is wrong. | Use codes like `hi-IN,en-IN`. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `Error: 'format' in survey.json must be one of: codemix, transcribe, verbatim.` | `format` is misspelled. | Use one of the three. |
| `Error: 'speakers' in survey.json must be a whole number from 2 to 6.` | `speakers` is wrong. | Leave it out, or use `2` or `3`. |
| `Error: survey.json has 205 keyterms, counting every listen_for and option word; Prisma takes up to 200. Remove some.` | The questionnaire has too many words for Prisma to expect. | Remove `keyterms` you don't need, or shorten long `say` lists. |
| `Error: ...sample_recordings is missing. Run make-sample first, or check 'recordings' in survey.json.` | The recordings folder isn't where [survey.json](survey.json) says. | Check the folder name in `recordings` (or `--audio`). |
| `Error: There are no recordings in ...my_recordings. Copy the interviews from the phones into it.` | The folder has no audio files. | Copy the recordings in. Only the types in [Prepare your recordings](#prepare-your-recordings) count. |
| `Error: HH-0141.mp3 and HH-0141.wav have the same name. Each household needs one recording with its own name.` | Two recordings would fill the same row. | Delete or rename one. |
| `Error: HH-0141.wav must be a 16-bit mono or stereo WAV.` | The WAV is 8-bit, 24-bit or has more than two channels. | Convert it with the ffmpeg line in [Prepare your recordings](#prepare-your-recordings). |
| `Error: could not read a WAV file (...). Use a 16-bit PCM .wav file.` | A file named `.wav` isn't really a WAV, for example a renamed M4A. | Name it with its real extension (`.m4a`), or convert it ([how](#prepare-your-recordings)). |
| `Error: HH-0141.wav is over 10 MB. Convert it to MP3 or split it first.` | The recording is too big to upload. | Shrink it with the ffmpeg line in [Prepare your recordings](#prepare-your-recordings). |
| `Nothing new to send. Add --again to send every recording again.` | Every recording in the folder has been filled in already. Nothing was sent or charged. | Copy new recordings in, or add `--again` to redo them all. |
| `Error: ...out\survey\interviews is missing. Run fill first.` | `check` has no answers to compare yet. | Run [Step 5](#step-5-fill-in-the-sample-questionnaires-for-real) first, or give the right folder with `--answers`. |
| `Error: None of the interviews in ... are in sample_interviews.json. Run fill on the sample first.` | The filled interviews and the right answers have different `id`s. | Check that each `id` in your answers file is the recording's name without the extension. |
| `Error: sample_recordings is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`, and the sample recordings are already there. Nothing was sent or charged. | Add `--out out/sample_recordings` ([Step 8](#step-8-optional-make-the-sample-interviews-again)). To replace the sample on purpose, add `--force`. |
| `Error: 'Shivanee' (HH-0141 enumerator) is not a voice this cookbook uses. Choose one of: ...` | A voice in [sample_interviews.json](sample_interviews.json) is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: HH-0141: 'voices' needs exactly an enumerator and a respondent.` | A sample interview's `voices` doesn't list exactly those two. | Use `"voices": {"enumerator": "Shivani", "respondent": "Harshad"}`. |
| `Error: HH-0141: speaker 'Enumerator' must be enumerator or respondent.` | A turn's `speaker` is misspelled (capitals matter). | Use `enumerator` or `respondent`. |
| `Error: HH-0141: 'noise' needs kind hiss, wind or voices, and snr_db from 0 to 40.` | The `noise` setting of a sample interview is wrong. | See [Change the sample interviews](#change-the-sample-interviews). |
| `Error: Expecting ',' delimiter: line 12 column 5 ...` (or another `Expecting ...` message) | [survey.json](survey.json) or [sample_interviews.json](sample_interviews.json) has a punctuation mistake near that line: a missing comma or quote, or an extra comma after the last item. | Compare that line with the [blank template](#a-blank-template-to-start-from). |
| `Error: Unknown audio tag(s) [...]` | A tag in [sample_interviews.json](sample_interviews.json) is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end while making sample interviews. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| Every answer says `not asked` in a real run | The `listen_for` words don't match what Prisma wrote, or the enumerator asks in different words. | Open the interview's file in `out/.../interviews/`, look at the `transcript`, and add the words Prisma wrote to `listen_for`. |
| An answer is flagged `heard 'नलजल', which is close to an option but not the same word` | The household used a longer word that contains one of your `say` words. | Listen, then add the whole word to the right option's `say` list, or add a new option. |
| A clear answer is flagged `none of the options heard` | Prisma spelled the answer differently from your `say` words. | Add Prisma's spelling (shown under "Heard" in `review.md`) to that option's `say` list. See [Prisma tips](#prisma-tips-for-survey-recordings). |
| The transcript is in the wrong script, or mostly wrong words | `language_code` doesn't match the interviews. | Check the language in [survey.json](survey.json). See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  R[recordings folder<br/>+ survey.json] --> N{sent<br/>before?}
  N -- yes --> K[skip, free]
  N -- no --> P[Prisma Batch<br/>denoise, diarization,<br/>keyterms]
  P --> E[find the enumerator:<br/>the voice that<br/>asks the questions]
  E --> Q[find each question<br/>by its listen_for words]
  Q --> A[the household's reply<br/>until the next question]
  A --> V[read the answer:<br/>number, option,<br/>yes/no, phone, text]
  V --> F[ok, or check<br/>with the reason]
  F --> O[answers.csv<br/>review.md<br/>interviews/]
```

Reading it left to right:

1. **Recordings folder + survey.json.** The interviews copied from the phones, and the questionnaire.
2. **Sent before?** The program remembers each recording it has filled in.
3. **Skip, free.** Recordings already done aren't sent again.
4. **Prisma Batch: denoise, diarization, keyterms.** Each new recording goes to Prisma as its own job, all at once, with noise clean-up, voice separation and the questionnaire's words.
5. **Find the enumerator.** Of the voices Prisma found, the one that says the most question words is the enumerator.
6. **Find each question** in the enumerator's speech, by its `listen_for` words.
7. **The household's reply until the next question** is the answer.
8. **Read the answer** according to its kind: digits, an option, yes or no, a phone number or text.
9. **Ok, or check with the reason.** Anything unclear is flagged, not guessed.
10. **answers.csv, review.md, interviews/** are saved in `out/survey/`.

## For developers: how the code works

Everything is in one file, [fill_survey_forms.py](fill_survey_forms.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. Here it voices the sample interviews, and its `run()` and key checks are reused for Prisma. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` and `requests.get` for fakes: Timbre requests get a beep as long as the text, and Prisma Batch jobs finish at once with a fixed three-speaker transcript. Runs `fill_survey_forms.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `fold()`, `HINDI_0_99`, `word_kind()`, `piece_value()`, `ends_run()`, `numbers_in()` | Number words (Hindi and English) to digits. The same rules as the call-archive cookbook. |
| `load_survey()`, `find_recordings()` | Read and check `survey.json` and every recording; build the keyterm list; hash each file. |
| `prisma()`, `prisma_config()`, `run_jobs()` | Prisma Batch: upload and start every job, then poll until all finish. |
| `fill_interview()`, `asks()`, `parse_answer()`, `after_last()` | Find the enumerator, find each question, take the reply, and turn it into a value and a status. |
| `write_tables()`, `fill()`, `check()`, `make_sample()`, `main()` | The outputs, the three commands and the command-line options. |

### The input

`survey.json` holds the settings and one entry per question:

```json survey.json
{
  "id": "members",
  "label": "People in the household",
  "type": "number",
  "ask": "घर में कुल कितने लोग रहते हैं?",
  "listen_for": ["कितने लोग"],
  "min": 1,
  "max": 30
}
```

`sample_interviews.json` is both the script `make-sample` voices and the ground truth `check` compares against: per interview, `turns` (`speaker`, `text`) and `expected` (question id to value, or `null`).

### Sending only new recordings

`find_recordings()` takes a SHA-1 of every file. `synced.json` in the output folder maps each household id to the hash it was filled from, so a recording is sent again only if it is new or its content changed:

```python
synced = load_json(synced_file) if synced_file.exists() else {}
new = [r for r in recordings if args.again or synced.get(r["id"]) != r["sha1"]]
```

Each interview and `synced.json` are saved as soon as that recording's job finishes. If one recording fails or times out, the others are kept, the program ends with an error that lists what is missing, and the next run deals only with those. The ids of started jobs are kept in `jobs.json`, so a recording that Prisma was still working on is collected, not sent and paid for again. `answers.csv` and `review.md` are rebuilt from every `interviews/*.json` on each run, plus any cell you changed by hand (found by comparing with `answers_saved.json`, kept in `corrections.json`), so they always cover the whole folder.

### The Prisma config

```python
{
    "model": STT_MODEL,
    "language_code": survey.get("language_code", "hi-IN,en-IN"),
    "format": survey.get("format", "codemix"),
    "with_denoise": True,
    "with_diarization": True,
    "num_speakers": survey.get("speakers", 2),
    "keyterms": survey["all_keyterms"],
}
```

- `all_keyterms` is `keyterms` plus every `listen_for` phrase and every option's `say` words, de-duplicated, up to 200. That nudges Prisma to spell question words the way `asks()` looks for them. It doesn't guarantee it: in an earlier run the one-word answer "जामली" came back as "जाम लें".
- `keyterms` can't be combined with `speaker_names`, so speakers are identified afterwards instead.
- `num_speakers` is an upper bound. Every voice that isn't the enumerator counts as the household, so a third family member answering is fine.
- `run_jobs()` creates and starts every job first, then polls them all, so Gnani processes the recordings in parallel. The three sample jobs finished in 22 s. Calls are spaced 1.1 s apart, and 429s are retried after 10, 20 and 30 s.

### Finding questions and answers

Prisma's segments carry a `speaker_id` but no role. The enumerator is the speaker whose segments match the most `listen_for` phrases:

```python
counts: dict = {}
for seg in segs:
    counts[seg["speaker"]] = counts.get(seg["speaker"], 0) + sum(asks(q, seg["text"]) for q in questions)
enumerator = max(counts, key=counts.get) if counts else None
```

Then each enumerator segment is matched to the first question not yet asked whose `listen_for` phrase it contains (folded, punctuation removed, substring match). Questions can come in any order; each counts once. The answer is every non-enumerator segment up to the next matched question. If diarization put both voices in one segment, the text after the question's `?` is used instead. `at` is the start of the first reply segment, which is the time shown in `review.md`.

### Turning replies into values

- **Numbers:** `numbers_in()` returns every number in the reply as digits. `after_last()` finds the last `correction_words` phrase; if numbers follow it, those win ("चार नहीं नहीं ... पाँच" gives 5). Otherwise the first number is saved, and more than one distinct number is flagged.
- **Choices:** `match_options()` looks for each option's `say` words as whole words in the folded reply, allowing plural endings ("टैंकरों"). Where two overlap, the longer wins, so "bore well" is `borewell` and not `well`. Exactly one match is saved. A longer word that only contains an option ("नलजल" contains "नल") is flagged, not saved.
- **Yes/no:** whole-phrase matches of `yes_words` and `no_words`; exactly one side must match.
- **Phone:** a 10-digit number if one is present, else all digits joined; it must be 10 digits starting with 6 to 9. After a correction word, the later number wins. Two numbers, extra digits or a "नहीं" are flagged.
- **Something else was counted:** `period_doubt()` and `people_doubt()` flag ages, the wrong period, limits and people listed one by one. `no_longer()` flags an answer about something that has stopped. All keep the value.
- **Unsure:** any `unsure_words` phrase turns an `ok` into `check: the answer sounds unsure`, keeping the value.

On the sample, these rules gave 25 of 27 right, and the 5 flagged answers included the one real mishearing. The only unflagged difference was "कमलाबाई" for "कमला बाई".

You get:

- `out/survey/answers.csv`: one row per household (UTF-8 with BOM, so Excel shows Hindi), with `to_check`.
- `out/survey/review.md`: every answer that isn't `ok`, with its time in the recording.
- `out/survey/interviews/<household>.json`: per question `value`, `status`, `heard` and `at`, plus the labelled `transcript`.
- `out/survey/synced.json`: household id to file hash.
- `out/survey/jobs.json`: jobs that were started but not collected yet.

### Commands and options

The program has three commands. Type the command name right after `fill_survey_forms.py`.

`fill`: send new recordings to Prisma and fill one questionnaire per household.

| Option | Default | Meaning |
|---|---|---|
| `--survey` | `survey.json` | The questionnaire |
| `--audio` | the `recordings` folder in `survey.json` | Folder with the recordings |
| `--out` | `out/survey` | Where to save everything, and where `synced.json` is kept |
| `--again` | off | Send every recording again, not just new ones |
| `--poll` | `10` | Seconds between status checks (the docs ask for 10 or more) |
| `--timeout` | `900` | Give up waiting after this many seconds |

`check`: compare the filled answers with the right ones (free, no network).

| Option | Default | Meaning |
|---|---|---|
| `--answers` | `out/survey/interviews` | The filled interviews |
| `--expected` | `sample_interviews.json` | The right answers |

`make-sample`: voice the sample interviews with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--sample` | `sample_interviews.json` | What the sample enumerators and households say |
| `--out` | `sample_recordings` | Where to save the recordings. If `sample_recordings` is already there, the program stops instead of replacing it, so pass a new folder |
| `--force` | off | Replace the sample that comes with this cookbook |

Defaults are found next to the script, so it runs from any folder.

## Privacy

Survey recordings and answers are personal data about households, often including children, income and phone numbers. Ask for consent at the start of every recording, and tell people what the survey is for. Keep the recordings, `out/` and `answers.csv` on your organisation's own systems, delete recordings once the answers have been checked, and follow your organisation's data-protection policy and India's Digital Personal Data Protection Act. Recordings go to Gnani's Prisma service to be transcribed; check that your data agreement with Gnani covers that. Don't use the `not asked` count to rank enumerators without talking to them first: a skipped question can also be a sensible choice on a doorstep. The sample enumerators and households are Timbre 3 voices, and every name, village and phone number in them is made up.

## Cost

You pay for one thing when you fill in questionnaires, and Timbre 3 only for the sample:

- **Prisma: the length of every new recording.** The three sample interviews are 192.2 s in all. Recordings already filled in aren't sent again, so a second run costs nothing.
- **Timbre 3: only to make the sample interviews.** 1,818 billable characters, once. You don't need it to run the included samples, or for your own interviews.

Finding questions, reading answers and the free `check` happen on your computer and cost nothing.

The rates:

| Service | What it does here | Price |
|---|---|---|
| Prisma (`prisma-v3.0`, Batch) | Hearing the interviews | ₹20 per hour of audio (about ₹0.33 a minute) |
| Timbre 3 (`timbre-v3.0`) | Voicing the sample interviews | ₹18 per 10,000 characters (₹1.80 per 1,000) |

At these rates, filling in the sample questionnaires is about ₹1.06, and `make-sample` about ₹3.27. A survey of 1,000 households with 12-minute interviews is 200 hours of audio, about ₹4,000, or ₹4 a household.

[Step 4](#step-4-test-it-for-free) tells you the seconds of audio before you spend anything, if your recordings are WAV files. It can't measure MP3, M4A and the others, so it shows `?` for those, leaves them out of the total and tells you how many there were.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 3 Dec 2026 with `prisma-v3.0` and `timbre-v3.0`, Python 3.14. The enumerators and households are Timbre 3 voices with made-up details, not real people.

## Next steps

Other Gnani cookbooks that build on this one:

- **Hands-free data entry for field agents**, to fill a form live, one spoken question at a time, with a read-back, when there is a network
- **Multilingual call-archive pipeline for banks and call centres**, the same Prisma Batch and number rules applied to phone calls, with personal details masked and an accuracy test with and without noise clean-up
- **Searchable voice-note archive**, for free-form voice notes from the field that don't follow a questionnaire

<details>
<summary><strong>Full script</strong> (the whole of fill_survey_forms.py, for reading on the web)</summary>

```python fill_survey_forms.py
"""Turn household survey interviews, recorded offline, into filled questionnaires with Prisma Batch.

Make the sample interviews once (Timbre 3 voices the enumerators and the households):
    python3 fill_survey_forms.py make-sample
Fill the questionnaire from every recording not sent before (Prisma Batch with noise clean-up,
then answers matched to questions on your computer):
    python3 fill_survey_forms.py fill
Compare the filled answers with the right answers for the sample (free, no network):
    python3 fill_survey_forms.py check
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import random
import re
import shutil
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

AUDIO = AudioConfig(sample_rate=16000)  # what a phone's voice recorder keeps: plenty for speech, small files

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


BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
AUDIO_TYPES = {".aac", ".amr", ".flac", ".m4a", ".mp3", ".mp4", ".ogg", ".opus", ".wav", ".webm"}
MAX_UPLOAD_MB = 10  # direct upload limit per file
FORMATS = ("codemix", "transcribe", "verbatim")
LANGUAGES = {"hi-IN", "en-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "pa-IN", "ta-IN", "te-IN",
             "indic-auto", "auto"}
TYPES = ("text", "number", "choice", "yes_no", "phone")
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
LAST_CALL = [0.0]  # when the last Prisma call went out
YES_WORDS = ["हाँ", "हां", "हा", "जी हाँ", "बिल्कुल", "ज़रूर", "yes", "haan"]
NO_WORDS = ["नहीं", "नही", "ना", "जी नहीं", "no"]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Words to digits: Prisma's codemix format writes Hindi numbers as words
# ---------------------------------------------------------------------------

def fold(text: str) -> str:
    """One spelling for matching: drop the nukta dot and chandrabindu, lower-case Latin letters.

    Prisma can write हज़ार or हजार and गाँव or गांव for the same word.
    """
    text = unicodedata.normalize("NFC", text)  # also splits ड़ into ड + nukta, so the next line removes it
    return text.replace("़", "").replace("ँ", "ं").lower()


# Hindi 0 to 99, one entry per number, spelling variants separated by "/". Every one is a separate word.
HINDI_0_99 = (
    "शून्य/जीरो/ज़ीरो एक दो तीन चार पाँच/पांच छह/छः/छे/छै सात आठ नौ "
    "दस ग्यारह बारह तेरह चौदह पंद्रह/पन्द्रह सोलह सत्रह/सत्तरह अठारह/अट्ठारह उन्नीस "
    "बीस इक्कीस बाईस/बाइस तेईस/तेइस चौबीस पच्चीस छब्बीस सत्ताईस/सत्ताइस अट्ठाईस/अठाईस/अट्ठाइस उनतीस/उन्तीस "
    "तीस इकतीस/इकत्तीस बत्तीस तैंतीस/तेंतीस चौंतीस/चौतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस/उन्तालीस "
    "चालीस इकतालीस बयालीस/ब्यालीस तैंतालीस/तिरालीस चवालीस/चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास/उन्चास "
    "पचास इक्यावन/इकयावन बावन तिरपन/तिरेपन चौवन/चौव्वन पचपन छप्पन सत्तावन अट्ठावन/अठावन उनसठ "
    "साठ इकसठ बासठ तिरसठ/तिरेसठ चौंसठ पैंसठ छियासठ सड़सठ/सरसठ अड़सठ उनहत्तर "
    "सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर/सतत्तर अठहत्तर उन्यासी/उनासी "
    "अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी/अठासी नवासी "
    "नब्बे इक्यानवे बानवे/बानबे तिरानवे/तिरानबे चौरानवे/चौरानबे पचानवे/पंचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे"
).split()
ENGLISH_UNITS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                 "fifteen sixteen seventeen eighteen nineteen").split()
ENGLISH_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
                "eighty": 80, "ninety": 90}

NUMBER_WORDS: dict[str, int] = {fold(w): n for n, words in enumerate(HINDI_0_99) for w in words.split("/")}
NUMBER_WORDS.update({w: n for n, w in enumerate(ENGLISH_UNITS)})
NUMBER_WORDS.update(ENGLISH_TENS)
MULTIPLIERS = {fold(w): m for w, m in [("सौ", 100), ("हज़ार", 1000), ("लाख", 100_000), ("करोड़", 10_000_000),
                                        ("hundred", 100), ("thousand", 1000), ("lakh", 100_000), ("lakhs", 100_000),
                                        ("lac", 100_000), ("crore", 10_000_000), ("crores", 10_000_000)]}
FRACTIONS = {fold("डेढ़"): 1.5, fold("ढाई"): 2.5}
PLUS_PART = {fold("साढ़े"): 0.5, fold("साढे"): 0.5, fold("सवा"): 0.25, fold("पौने"): -0.25}  # साढ़े सात हज़ार = 7,500
NEGATIVES = {fold(w) for w in ("नहीं", "नही", "बिना", "not", "no", "without")}
REPEAT = {"double": 2, "triple": 3, fold("डबल"): 2, fold("ट्रिपल"): 3}
CURRENCY = {fold(w) for w in ("रुपये", "रुपए", "रुपया", "रुपयों", "रूपये", "रूपए", "रु", "rupees", "rupee", "rs", "inr")}
DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
DIGITS_RE = re.compile(r"₹?(\d[\d,]*(?:\.\d+)?)(?:/-)?")
PUNCT = ".,!?;:।\"'()[]{}…–—-"
SENTENCE_END = set(".?!।")


def word_kind(core: str) -> tuple[str, float] | None:
    """What a single word is, if it is part of a number."""
    key = fold(core)
    digits = DIGITS_RE.fullmatch(key.translate(DEVANAGARI_DIGITS))
    if digits:
        number = digits.group(1).replace(",", "")
        return "digits", float(number) if "." in number else int(number)
    if key in NUMBER_WORDS:
        return "unit", NUMBER_WORDS[key]
    if key in MULTIPLIERS:
        return "mult", MULTIPLIERS[key]
    if key in FRACTIONS:
        return "frac", FRACTIONS[key]
    if key in PLUS_PART:
        return "half", PLUS_PART[key]
    if key in REPEAT:
        return "repeat", REPEAT[key]
    if key == "and":
        return "and", 0
    return None

POINT_WORDS = {fold(w) for w in ("point", "पॉइंट", "पॉइन्ट", "प्वाइंट", "दशमलव")}
SOME_WORDS = {fold(w) for w in ("कुछ", "कई", "चंद", "few", "some", "several", "many", "couple", "of")}  # 'कुछ हज़ार' is not 1,000


def split_money(text: str) -> str:
    """'Rs.500' -> 'Rs 500' and '2.5lakh' -> '2.5 lakh', so the amount is a word of its own."""
    text = re.sub(r"(?<![A-Za-z\u0900-\u097f])(rs|inr|रु)\.? ?(?=\d)", lambda m: m[1] + " ", text, flags=re.I)
    return re.sub(r"(?<=\d)(?=(?:rs|rupees?|lakhs?|lac|crores?|thousand|रुपये|रुपए|लाख|हज़ार|हजार|करोड़)(?![A-Za-z]))", " ", text, flags=re.I)


def join_points(tokens: list[str]) -> list[str]:
    """'दो दशमलव पाँच लाख' and 'two point five lakh' -> '2.5 लाख'. Only before a word like lakh or rupees."""
    out, i = [], 0
    while i < len(tokens):
        whole = word_kind(out[-1]) if out and fold(tokens[i]) in POINT_WORDS else None
        digits, j = "", i + 1
        while whole and j < len(tokens) and (kind := word_kind(tokens[j])) and (kind[0] == "digits" or kind[0] == "unit" and kind[1] < 10):
            digits, j = digits + str(int(kind[1])), j + 1
        following = fold(tokens[j].strip(PUNCT)) if j < len(tokens) else ""
        if whole and whole[0] in ("unit", "digits") and digits and (following in MULTIPLIERS or following in CURRENCY):
            value = int(whole[1])
            out.pop()
            if out and value < 10 and fold(out[-1]) in ENGLISH_TENS:  # 'twenty two point five'
                value += ENGLISH_TENS[fold(out.pop())]
            out.append(f"{value}.{digits}")
            i = j
        else:
            out.append(tokens[i])
            i += 1
    return out


def is_compound(prev: tuple, word: tuple) -> bool:
    """English 'twenty five' is one number. Hindi has a word for each of 0 to 99, so it never needs this."""
    return prev[2] in ENGLISH_TENS and word[0] == "unit" and 0 < word[1] < 10 and word[2] in ENGLISH_UNITS


def piece_value(words: list[tuple]) -> str:
    """Digits for one number: added up if it has a सौ/हज़ार-type word, else digits said one after another."""
    if any(w[0] in ("mult", "frac", "half") for w in words):
        total, current, part = 0.0, 0.0, 0.0
        for kind, value, *_ in words:
            if kind in ("unit", "digits"):
                current += value + part
                part = 0.0
            elif kind == "frac":
                current += value
            elif kind == "half":
                part = value
            elif kind == "mult" and value == 100:
                current = ((current or 1) + part) * 100
                part = 0.0
            elif kind == "mult":
                total += ((current or 1) + part) * value
                current = part = 0.0
        return str(int(round(total + current)))
    out, i = "", 0  # no multiplier: a phone number read digit by digit
    while i < len(words):
        kind, value = words[i][:2]
        if kind == "repeat" and i + 1 < len(words) and words[i + 1][0] == "unit":
            out += str(int(words[i + 1][1])) * int(value)
            i += 2
            continue
        if i + 1 < len(words) and is_compound(words[i], words[i + 1]):
            out += str(int(value + words[i + 1][1]))
            i += 2
            continue
        if kind in ("unit", "digits"):
            out += str(int(value))
        i += 1
    return out


def ends_run(word: dict, nxt: dict) -> bool:
    """A full stop ends a number. A comma does too, except between single digits read out one by one."""
    if set(word["trail"]) & SENTENCE_END:
        return True
    if "," not in word["trail"]:
        return False
    single = [bool(w["kind"]) and (w["kind"][0] == "repeat" or (w["kind"][0] == "unit" and w["kind"][1] < 10))
              for w in (word, nxt)]
    return not all(single)


NONE_RE = re.compile("|".join(fold(w) for w in ("एक भी नहीं", "एक भी नही", "कोई नहीं", "कोई नही")))  # 'not even one' is 0
SPLIT_HYPHEN_RE = re.compile(r"(?<=[^\s/])-(?=[^\s-])")


NOTHING_ELSE_RE = re.compile("|".join(fold(w) for w in ("और कुछ नहीं", "कुछ और नहीं", "nothing else")))


def number_doubt(text: str) -> str | None:
    """Why a number that was found may not be what the household meant, or None."""
    tokens = join_points(split_money(SPLIT_HYPHEN_RE.sub(" ", text)).split())
    keys = [fold(t.strip(PUNCT)) for t in tokens]
    kinds = [word_kind(k) if k else None for k in keys]
    for t in text.split():
        parts = [word_kind(fold(p.strip(PUNCT))) for p in t.split("-") if p.strip(PUNCT)]
        if len(parts) > 1 and all(parts):
            return "heard a range, like 'two-three'"
    if NEGATIVES & set(keys):
        return "heard a 'no' or 'not' with the number"
    for i in range(1, len(keys)):  # 'दो तीन' is "two or three", not 23
        a, b = kinds[i - 1], kinds[i]
        if a and b and a[0] in ("unit", "digits") and b[0] in ("unit", "digits") and not is_compound((*a, keys[i - 1]), (*b, keys[i])):
            return "heard two numbers together, like 'two three'"
        if a and b and (a[0] in ("unit", "digits") and b[0] in ("half", "frac")  # 'दो सवा दो सौ' is 200 to 225
                        or a[0] == "frac" and b[0] in ("unit", "digits")):  # 'ढाई तीन हज़ार'
            return "heard two numbers together, like 'two three'"
    for i, k in enumerate(kinds):
        whole = k and k[0] == "digits" and float(k[1]).is_integer()
        if k and k[0] == "digits" and not whole and (i + 1 == len(kinds) or not kinds[i + 1] or kinds[i + 1][0] != "mult"):
            return "heard a decimal number, like 2.5"  # '2.5 लाख' is 2,50,000, but 2.5 children is a mistake
        if k and k[0] == "mult" and i and not kinds[i - 1] and (keys[i - 1] in SOME_WORDS or re.search(r"\d", keys[i - 1])):
            return "heard a rough number, like 'a few thousand'"
    sizes = [k[1] for k in kinds if k and k[0] == "mult"]
    if len(sizes) != len(set(sizes)):  # 'सौ दो सौ', 'हज़ार दो हज़ार'
        return "heard two numbers together, like 'two three'"
    if any(k and k[0] in ("half", "frac") for k in kinds) and not any(k and k[0] == "mult" for k in kinds):
        return "heard a fraction, like 'two and a half'"
    return None


def word_re(words: str) -> re.Pattern:
    """Matches any of these as whole words, in the spelling norm() gives."""
    return re.compile(r"(?<!\S)(?:" + "|".join(fold(w).replace("_", " ") for w in words.split()) + r")(?!\S)")


# Lengths of time. "तीन साल" is an age, not three children, and "रोज़ का चार सौ" is not a month's income.
PERIODS = {
    "day": word_re("दिन दिनों रोज़ रोज़ाना दिहाड़ी दैनिक प्रतिदिन day days daily"),
    "week": word_re("हफ़्ता हफ़्ते हफ़्तों सप्ताह साप्ताहिक week weeks weekly"),
    "month": word_re("महीना महीने महीनों माह मासिक month months monthly"),
    "season": word_re("फ़सल सीज़न season"),
    "year": word_re("साल सालों सालाना वर्ष वर्षों वार्षिक year years yearly annual annually"),
}
AGE_ASKED_RE = re.compile(r"उम्र (?:कितनी|क्या)|कितनी उम्र|कब से|कितने समय|how old|how long|(?:कितन\S*|how many) (?:\S+ )?"
                          r"(?:साल|वर्ष|महीन|माह|दिन|हफ्त|year|month|week|day)")
LIMIT_RE = re.compile(r"से (?:भी )?(?:कम|ज्यादा|अधिक|ऊपर|नीचे)|(?<!\S)तक(?!\S)|(?:less|more|fewer) than|\b(?:under|over|below|above|up to|at least)\b")
GROUPS = word_re("दर्जन दर्जनों जोड़ी जोड़े कोड़ी dozen dozens pair pairs")
PEOPLE = word_re("पति पत्नी घरवाले घरवाली सास ससुर माँ माता पिता पापा मम्मी बाप दादा दादी नाना नानी भाई बहन भाभी देवर ननद जेठ जेठानी देवरानी बहू "
                 "बेटा बेटे बेटी बेटियाँ लड़का लड़के लड़की लड़कियाँ बच्चा बच्चे बच्ची बच्चियाँ बच्चों पोता पोते पोती दामाद चाचा चाची दोनों "
                 "husband wife son sons daughter daughters mother father brother sister child children")
IN_ALL = word_re("कुल टोटल मिलाकर मिलाके मिला_के मिला_कर समेत सहित total altogether including")
# "बीपीएल था, कट गया" and "नल सूख गया है": the card or the tap is named, but the household may not have it now.
NO_LONGER = word_re("था थे थी पहले बंद बन्द कट_गया कट_गयी कट_गई खराब ख़राब सूख_गया सूख_गई सूख_गयी सूखा टूट_गया टूट_गई टूटा रद्द खो_गया गुम "
                    "closed stopped cancelled broken used_to no_longer")
HEADS = word_re("लोग जने जन सदस्य people members")
SINCE_BEFORE_RE = re.compile(r"(?<!\S)पहले (?:ही )?से(?!\S)")


def period_doubt(q: dict, heard: str) -> str | None:
    """Why the number may count years, or be for a day or a year instead of what the question asks, or None."""
    said, ask = norm(heard), norm(q.get("ask", ""))
    if AGE_ASKED_RE.search(ask):
        return None
    for period in PERIODS.values():
        if (match := period.search(said)) and not period.search(ask):
            return f"heard '{match[0]}', which is not what the question asks for"
    words = said.split()
    for before, word in zip(words, words[1:]):  # "तीन साल", but not "बारह हज़ार महीना"
        kind = word_kind(before)
        if kind and kind[0] in ("unit", "digits", "frac") and kind[1] < 100 and any(p.fullmatch(word) for p in PERIODS.values()):
            return f"heard '{before} {word}', which may be an age or a length of time"
    return None


def people_doubt(heard: str) -> str | None:
    """'पति-पत्नी और दो बच्चे' is four people, not two. Someone named without a number means the total isn't clear."""
    said = norm(heard.replace("-", " "))
    if IN_ALL.search(said):
        return None
    words = said.split()
    first = next((i for i, w in enumerate(words) if HEADS.fullmatch(w)), len(words))
    if first < len(words) and not any(PEOPLE.fullmatch(w) for w in words[:first]) and words[first + 1:first + 2] != ["और"] \
            and fold("भी") not in words:
        return None  # "तीन लोग: मैं, बेटा और बहू" gives the total first, then names them
    named = {w for i, w in enumerate(words) if PEOPLE.fullmatch(w) and words[i + 1:i + 2] not in (["के"], ["की"], ["का"])}
    if fold("मैं") in words and (i := words.index(fold("मैं"))) + 1 < len(words) and words[i + 1] in ("और", "मेरे", "मेरी", "मेरा"):
        named.add("मैं")
    return "heard people named one by one, so the number may be only some of them" if len(named) > 1 else None


def no_longer(heard: str) -> str | None:
    match = NO_LONGER.search(SINCE_BEFORE_RE.sub(" ", norm(heard)))
    return f"heard '{match[0]}', so it may not be true any more" if match else None


def nothing_there(q: dict, heard: str) -> bool:
    """'बच्चे हैं ही नहीं' to "do the children go to the anganwadi?" is not a no: there are no children."""
    if not re.search(r"\S+(?:ता|ती|ते) (?:है|हैं)(?!\S)", norm(q.get("ask", ""))) and not re.search(r"^(?:do|does) ", norm(q.get("ask", ""))):
        return False
    said = norm(heard)
    there = re.search(r"(\S+) (?:(?:तो|अभी|कोई|ही) )*(?:नहीं|नही) (?:है|हैं)(?!\S)", said)
    return bool(re.search(r"(?:है|हैं) ही (?:नहीं|नही)(?!\S)|\bno (?:children|kids)\b", said)
                or there and not re.search(r"(?:ता|ती|ते)$|^(?:जी|नहीं|नही|हां)$", there[1]))


def numbers_in(text: str) -> list[str]:
    """Every number in a sentence, as digits: 'साढ़े सात हज़ार रुपये' -> ['7500'], 'नौ आठ सात छह, ...' -> ['9876...']."""
    parsed = []
    for tok in join_points(split_money(SPLIT_HYPHEN_RE.sub(" ", text)).split()):  # 'दो-तीन हज़ार' is two numbers
        core = tok.strip(PUNCT)
        trail = tok[len(tok.rstrip(PUNCT)):]
        parsed.append({"key": fold(core), "trail": trail, "kind": word_kind(core) if core else None})
    for i, p in enumerate(parsed):  # "and" and "double" only count between number words
        if p["kind"] and p["kind"][0] in ("and", "repeat"):
            nxt = parsed[i + 1]["kind"] if i + 1 < len(parsed) else None
            prev = parsed[i - 1]["kind"] if i > 0 else None
            if not nxt or nxt[0] not in ("unit", "digits") or (p["kind"][0] == "and" and (not prev or prev[0] != "mult")):
                p["kind"] = None
    found, i = [], 0
    while i < len(parsed):
        if not parsed[i]["kind"]:
            i += 1
            continue
        j = i  # a run of number words, ended by a full stop or a non-number word
        while j + 1 < len(parsed) and parsed[j + 1]["kind"] and not ends_run(parsed[j], parsed[j + 1]):
            j += 1
        run = [(p["kind"][0], p["kind"][1], p["key"]) for p in parsed[i:j + 1]]
        has_mult = any(w[0] in ("mult", "frac", "half") for w in run)
        pieces, current = [], []
        for w in run:  # 'एक पच्चीस हज़ार' is two numbers: a unit straight after a unit starts a new one
            if (has_mult and current and w[0] in ("unit", "digits") and current[-1][0] in ("unit", "digits")
                    and not is_compound(current[-1], w)):
                pieces.append(current)
                current = []
            current.append(w)
        pieces.append(current)
        found += [d for d in (piece_value(p) for p in pieces) if d]
        i = j + 1
    return found


# ---------------------------------------------------------------------------
# Check survey.json and the recordings before anything is sent
# ---------------------------------------------------------------------------

def norm(text: str) -> str:
    """Text for matching phrases: one spelling, no tags or punctuation, single spaces."""
    text = fold(TAG_RE.sub(" ", text))
    return " ".join(w.strip(PUNCT) for w in text.split() if w.strip(PUNCT))


def text_list(value, where: str, allow_empty: bool = True) -> list[str]:
    if not isinstance(value, list) or (not value and not allow_empty):
        raise ValueError(f"{where} must be a list of words in square brackets, like [\"राशन\"].")
    if any(not isinstance(v, str) or not v.strip() for v in value):
        raise ValueError(f"{where} has an empty or non-text entry.")
    return value


def load_survey(path: Path) -> dict:
    survey = load_json(path)
    if "questions" not in survey:
        raise ValueError(f"{path.name} needs a 'questions' list.")
    questions = survey["questions"]
    if not isinstance(questions, list) or not questions:
        raise ValueError(f"{path.name} has no questions. Add at least one under \"questions\".")
    if survey.get("format", "codemix") not in FORMATS:
        raise ValueError(f"'format' in {path.name} must be one of: {', '.join(FORMATS)}.")
    codes = [c.strip() for c in survey.get("language_code", "hi-IN,en-IN").split(",")]
    if len(codes) > 4 or any(c not in LANGUAGES for c in codes):
        raise ValueError(f"language_code {survey.get('language_code')!r} in {path.name} must be 1 to 4 of: "
                         f"{', '.join(sorted(LANGUAGES))}, separated by commas.")
    speakers = survey.get("speakers", 2)
    if not isinstance(speakers, int) or not 2 <= speakers <= 6:
        raise ValueError(f"'speakers' in {path.name} must be a whole number from 2 to 6.")
    for field in ("keyterms", "unsure_words", "correction_words"):
        text_list(survey.get(field, []), f"'{field}' in {path.name}")
    ids = [q["id"] for q in questions]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Question ids in {path.name} must be unique.")
    terms = list(survey.get("keyterms", []))
    for q in questions:
        if q["type"] not in TYPES:
            raise ValueError(f"Question {q['id']}: 'type' must be one of: {', '.join(TYPES)}.")
        if not isinstance(q["ask"], str) or not q["ask"].strip():
            raise ValueError(f"Question {q['id']}: 'ask' must be the question as the enumerator says it.")
        terms += text_list(q["listen_for"], f"Question {q['id']}: 'listen_for'", allow_empty=False)
        text_list(q.get("drop", []), f"Question {q['id']}: 'drop'")
        if q["type"] == "choice":
            options = q["options"]
            if not isinstance(options, list) or len(options) < 2:
                raise ValueError(f"Question {q['id']}: a choice question needs at least 2 options.")
            for opt in options:
                if not str(opt["value"]).strip():
                    raise ValueError(f"Question {q['id']}: every option needs a 'value'.")
                terms += text_list(opt["say"], f"Question {q['id']}, option {opt['value']}: 'say'", allow_empty=False)
        if q["type"] == "number":
            low, high = q.get("min", 0), q.get("max", 10**9)
            if not all(isinstance(v, (int, float)) for v in (low, high)) or low > high:
                raise ValueError(f"Question {q['id']}: 'min' and 'max' must be numbers, with min no bigger than max.")
    # Every word the questionnaire listens for is also a keyterm, so Prisma spells it the way the rules expect.
    survey["all_keyterms"] = list(dict.fromkeys(t for t in terms if "<|" not in t and "|>" not in t))
    if len(survey["all_keyterms"]) > 200:
        raise ValueError(f"{path.name} has {len(survey['all_keyterms'])} keyterms, counting every listen_for and "
                         "option word; Prisma takes up to 200. Remove some.")
    return survey


def find_recordings(folder: Path, survey_name: str) -> list[dict]:
    if not folder.is_dir():
        raise ValueError(f"{folder} is missing. Run make-sample first, or check 'recordings' in {survey_name}.")
    files = sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in AUDIO_TYPES)
    if not files:
        raise ValueError(f"There are no recordings in {folder}. Copy the interviews from the phones into it.")
    seen, recordings = {}, []
    for path in files:
        if path.stem in seen:
            raise ValueError(f"{seen[path.stem]} and {path.name} have the same name. "
                             "Each household needs one recording with its own name.")
        seen[path.stem] = path.name
        seconds = 0.0
        if path.suffix.lower() == ".wav":
            with wave.open(str(path)) as w:
                if w.getsampwidth() != 2 or w.getnchannels() not in (1, 2):
                    raise ValueError(f"{path.name} must be a 16-bit mono or stereo WAV.")
                seconds = w.getnframes() / w.getframerate()
        if path.stat().st_size > MAX_UPLOAD_MB * 1024 * 1024:
            raise ValueError(f"{path.name} is over {MAX_UPLOAD_MB} MB. Convert it to MP3 or split it first.")
        recordings.append({"id": path.stem, "path": path, "seconds": seconds,
                           "sha1": hashlib.sha1(path.read_bytes()).hexdigest()})
    return recordings


# ---------------------------------------------------------------------------
# Prisma Batch: one job per recording, all started at once, then polled
# ---------------------------------------------------------------------------

def prisma(method: str, url: str, key: str | None, **kwargs):
    """One Batch API call, spaced to about 1 per second and retried on 429 and 5xx."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_CALL[0] = time.monotonic()
        try:
            response = getattr(requests, method)(url, headers=headers, timeout=(5, 120), **kwargs)  # 5 seconds to connect
        except requests.RequestException as err:
            raise ValueError(f"Could not reach Prisma: {err.__class__.__name__}") from None
        if response.status_code in (200, 201, 202):
            return response.json()
        if response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"Prisma returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {10 * attempt}s.")
        time.sleep(10 * attempt)


def prisma_config(survey: dict) -> dict:
    return {
        "model": STT_MODEL,
        "language_code": survey.get("language_code", "hi-IN,en-IN"),  # up to 4 hints, main language first
        "format": survey.get("format", "codemix"),  # codemix: English words like BPL stay in English letters
        "with_denoise": True,  # wind, livestock and neighbours: Prisma cleans the noise up before it listens
        "with_diarization": True,  # one phone, two people: Prisma tells the voices apart
        "num_speakers": survey.get("speakers", 2),  # an upper bound, not a target
        "keyterms": survey["all_keyterms"],
    }


def run_jobs(jobs: list[dict], key: str, poll: float, timeout: float, finished, remember) -> list[str]:
    """Upload and start every recording, then poll until each job finishes.

    finished(job) runs as each transcript arrives (in job['doc']), so one bad recording never throws away the others.
    remember(job) keeps the job's id, so a run that stops early collects it next time instead of paying again.
    A job that already has a 'job_id' was started by an earlier run. Returns what went wrong, one line per problem."""
    problems, waiting = [], []
    for job in jobs:
        if job.get("job_id"):
            waiting.append(job)
            continue
        try:
            with open(job["path"], "rb") as f:
                made = prisma("post", BATCH_URL, key, files=[
                    ("config", (None, json.dumps(job["config"], ensure_ascii=False), "application/json")),
                    ("files", (job["path"].name, f.read())),  # the extension tells Prisma the format
                ])
            job["job_id"] = made["job_id"]
            prisma("post", f"{BATCH_URL}/{job['job_id']}/start", key)  # a job does nothing until it is started
            remember(job)
        except ValueError as err:
            problems.append(f"{job['path'].name}: {err}")
            if "GNANI_API_KEY" in str(err) or "Could not reach" in str(err):  # the rest would fail the same way
                if not waiting:
                    raise
                problems += [f"{later['path'].name}: not sent" for later in jobs[jobs.index(job) + 1:]]
                break
            continue
        waiting.append(job)
    print(f"  Waiting for {len(waiting)} Prisma job(s)...")
    began, started = time.monotonic(), len(waiting)
    while waiting:
        for job in list(waiting):
            try:
                status = prisma("get", f"{BATCH_URL}/{job['job_id']}", key)["status"]
                if status not in DONE:
                    continue
                files = prisma("get", f"{BATCH_URL}/{job['job_id']}/files", key)["data"]
                if not files or files[0]["status"] != "COMPLETED":
                    detail = files[0].get("error_message") if files else "no files in the job"
                    raise ValueError(f"Prisma could not transcribe it ({status}): {detail}")
                job["doc"] = prisma("get", files[0]["transcript_url"], None)  # the link works for 1 hour
            except ValueError as err:
                if "Could not reach" in str(err) or " tries" in str(err):  # the job is still running at Gnani: ask again
                    print(f"  {err} Still waiting for {job['path'].name}.")
                    continue
                job["job_id"] = None  # this job is no use: send the recording again next time
                remember(job)
                problems.append(f"{job['path'].name}: {err}")
            else:
                finished(job)
            waiting.remove(job)
        if waiting:
            if time.monotonic() - began > timeout:
                problems += [f"{job['path'].name}: still running after {timeout:.0f}s" for job in waiting]
                break
            time.sleep(poll)  # the docs ask for 10 s or more between polls
    print(f"  {started - len(waiting)} job(s) finished in {time.monotonic() - began:.0f}s")
    return problems


# ---------------------------------------------------------------------------
# Answers: find each question in the enumerator's speech, take what the household says next
# ---------------------------------------------------------------------------

def asks(question: dict, text: str) -> bool:
    said = f" {norm(text)}"  # from the start of a word: "ration" is not in "registration"
    return any(f" {norm(p)}" in said for p in question["listen_for"])


def has_phrase(phrases: list[str], text: str) -> bool:
    said = f" {norm(text)} "
    return any(f" {norm(p)} " in said for p in phrases)


def after_last(phrases: list[str], text: str) -> str | None:
    """The words after the last correction phrase ('चार... नहीं नहीं, पाँच' -> 'पाँच'), or None if there is none."""
    words = text.split()
    keys = [fold(w.strip(PUNCT)) for w in words]
    best = None
    for phrase in phrases:
        p = norm(phrase).split()
        for i in range(len(keys) - len(p) + 1):
            if keys[i:i + len(p)] == p and (best is None or i + len(p) > best):
                best = i + len(p)
    return None if best is None else " ".join(words[best:])


ENDINGS = ("", fold("ों"), fold("ें"), fold("यों"), "s", "es")  # टैंकरों, taps


def match_options(options: list[dict], heard: str) -> tuple[list[str], list[str]]:
    """(options said as whole words, longer words that only contain one). "नल" (tap) is inside "नलकूप", a borewell.

    Where two options overlap, the longer phrase counts: "bore well" is not also "well"."""
    words = [w for w in re.split(r"[\s\-–—/]+", norm(heard)) if w]
    hits, partial = [], []
    for option in options:
        for phrase in option["say"]:
            p = [w for w in re.split(r"[\s\-–—/]+", norm(phrase)) if w]
            for i in range(len(words) - len(p) + 1):
                if words[i:i + len(p) - 1] == p[:-1] and words[i + len(p) - 1] in [p[-1] + end for end in ENDINGS]:
                    hits.append((i, i + len(p), option["value"]))
            partial += [(i, w) for i, w in enumerate(words) if len(p) == 1 and p[0] in w]
    hits = [h for h in hits if not any(o[0] <= h[0] and h[1] <= o[1] and o[1] - o[0] > h[1] - h[0] for o in hits)]
    used = {i for a, b, _ in hits for i in range(a, b)}
    values = {value for _, _, value in hits}
    return ([o["value"] for o in options if o["value"] in values],
            list(dict.fromkeys(w for i, w in partial if i not in used)))


def parse_answer(q: dict, heard: str, survey: dict) -> tuple:
    """(value, status) for one answer. status is 'ok', or 'check: ' and the reason."""
    if not norm(heard):
        return None, "check: no answer heard"
    value, why = None, None
    if q["type"] == "text":
        drop = {norm(w) for w in q.get("drop", [])}
        kept = [w.strip(PUNCT) for w in TAG_RE.sub(" ", heard).split() if norm(w) and norm(w) not in drop]
        value = " ".join(kept) or None
        why = None if value else "nothing left after the dropped words"
    elif q["type"] == "number":
        corrected = after_last(survey.get("correction_words", []), heard)
        used = corrected if corrected is not None and numbers_in(corrected) else heard
        numbers = numbers_in(NONE_RE.sub(" ", fold(used))) or (["0"] if NONE_RE.search(fold(used)) else [])
        distinct = list(dict.fromkeys(int(n) for n in numbers))
        if not distinct:
            why = "no number heard"
        else:
            value = distinct[0]
            if len(distinct) > 1 and corrected is None:
                why = "heard more than one number: " + ", ".join(str(n) for n in distinct)
            elif not q.get("min", 0) <= value <= q.get("max", 10**9):
                why = f"{value} is outside {q.get('min', 0)} to {q.get('max', 10**9)}"
            else:
                why = number_doubt(used) or period_doubt(q, used)
                if why is None and LIMIT_RE.search(norm(used)):
                    why = "heard a limit, like 'less than 10,000', not a number"
                if why is None and GROUPS.search(norm(used)):
                    why = "heard a number of dozens or pairs"
                if why is None and value < 100:
                    why = people_doubt(used)
    elif q["type"] == "choice":
        found, partial = match_options(q["options"], heard)
        if len(found) == 1:
            value = found[0]
            said = next(o["say"] for o in q["options"] if o["value"] == value)
            in_option = any(norm(s) in norm(heard) and NEGATIVES & set(norm(s).split()) for s in said)
            if NEGATIVES & set(NOTHING_ELSE_RE.sub(" ", norm(heard)).split()) and not in_option:
                why = "heard a 'no' or 'not' with the option"
            elif partial:
                why = f"also heard '{partial[0]}', which may be another answer"
            else:
                why = no_longer(heard)
        elif partial and not found:
            why = f"heard '{partial[0]}', which is close to an option but not the same word"
        else:
            why = "heard more than one option: " + ", ".join(found) if found else "none of the options heard"
    elif q["type"] == "yes_no":
        yes = has_phrase(survey.get("yes_words", YES_WORDS), heard)
        no = has_phrase(survey.get("no_words", NO_WORDS), heard)
        value = "yes" if yes and not no else "no" if no and not yes else None
        why = None if value else ("heard both yes and no" if yes else "no yes or no heard")
        if value == "yes":
            why = no_longer(heard)
        elif value == "no" and nothing_there(q, heard):
            why = "the household may have nobody or nothing the question asks about"
    elif q["type"] == "phone":
        corrected = after_last(survey.get("correction_words", []), heard)
        if corrected is not None and any(len(n) == 10 for n in numbers_in(corrected)):
            heard = corrected  # "90000 00001, नहीं नहीं, 90000 00002": the second one
        numbers = numbers_in(heard)
        full = [n for n in numbers if len(n) == 10]
        whole = full[0] if full else "".join(numbers)
        value = whole or None
        if not whole:
            why = "no phone number heard"
        elif len(whole) != 10 or whole[0] not in "6789":
            why = f"heard {len(whole)} digits, not a 10-digit mobile number"
        elif len(set(full)) > 1:
            why = "heard more than one phone number: " + ", ".join(dict.fromkeys(full))
        elif full and any(len(n) > 1 for n in numbers[numbers.index(whole) + 1:] if n != whole):
            why = "heard more digits after the phone number"
        elif NEGATIVES & set(norm(heard).split()):
            why = "heard a 'no' or 'not' with the number"
    if (why is None or why.startswith("heard a 'no'")) and has_phrase(survey.get("unsure_words", []), heard):
        why = "the answer sounds unsure"
    return value, ("ok" if why is None else f"check: {why}")


def fill_interview(survey: dict, doc: dict) -> tuple[dict, list[dict]]:
    """Prisma's segments -> {question id: answer}, and the transcript with enumerator/household labels."""
    segs = sorted(({"start": float(s.get("start_time", 0)), "end": float(s.get("end_time", 0)),
                    "speaker": s.get("speaker_id"), "text": (s.get("text") or "").strip()}
                   for s in doc.get("segments", []) if (s.get("text") or "").strip()), key=lambda s: s["start"])
    questions = survey["questions"]
    # The enumerator is the voice that asks the questions, whichever speaker id Prisma gave them.
    counts: dict = {}
    for seg in segs:
        counts[seg["speaker"]] = counts.get(seg["speaker"], 0) + sum(asks(q, seg["text"]) for q in questions)
    enumerator = max(counts, key=counts.get) if counts else None
    marks, asked = [], set()
    for i, seg in enumerate(segs):
        if seg["speaker"] != enumerator:
            continue
        for q in questions:  # questions can be asked in any order, but each counts once
            if q["id"] not in asked and asks(q, seg["text"]):
                asked.add(q["id"])
                marks.append((i, q))
                break
    answers = {q["id"]: {"value": None, "status": "not asked", "heard": "", "at": None} for q in questions}
    for n, (i, q) in enumerate(marks):
        end = marks[n + 1][0] if n + 1 < len(marks) else len(segs)
        replies = [s for s in segs[i + 1:end] if s["speaker"] != enumerator]
        heard = " ".join(s["text"] for s in replies)
        at = replies[0]["start"] if replies else segs[i]["start"]
        if not replies and "?" in segs[i]["text"]:  # both voices in one segment: the answer follows the question
            heard = segs[i]["text"].split("?", 1)[1].strip()
        value, status = parse_answer(q, heard, survey)
        answers[q["id"]] = {"value": value, "status": status, "heard": heard, "at": round(at, 1)}
    transcript = [{"start": round(s["start"], 1), "end": round(s["end"], 1),
                   "speaker": "enumerator" if s["speaker"] == enumerator else "household", "text": s["text"]}
                  for s in segs]
    return answers, transcript


def stamp(seconds: float | None) -> str:
    return "" if seconds is None else f"{int(seconds // 60):02d}:{int(seconds % 60):02d}"


def shown(value) -> str:
    return "-" if value is None else str(value)


# ---------------------------------------------------------------------------
# fill: new recordings in, one filled questionnaire per household out
# ---------------------------------------------------------------------------

NOT_ASKED = {"value": None, "status": "not asked", "heard": "", "at": None}


def saved_value(item: dict, qid: str) -> str:
    value = item["answers"].get(qid, NOT_ASKED)["value"]
    return "" if value is None else str(value)


def read_corrections(survey: dict, interviews: list[dict], out: Path) -> dict:
    """What the supervisor changed in answers.csv, so rebuilding the file never loses it.

    A cell that differs from what this program last wrote there was changed by hand. Kept in corrections.json."""
    table, kept = out / "answers.csv", out / "corrections.json"
    corrections = load_json(kept) if kept.exists() else {}
    rows, readable = [], True
    if table.exists():
        try:
            with open(table, newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows, readable = list(reader), "household" in (reader.fieldnames or [])
        except UnicodeDecodeError:
            readable = False
    if not readable:
        raise ValueError(f"Can't read your corrections in {table}, so it was not replaced. In Excel, save it as "
                         "'CSV UTF-8 (Comma delimited)', then run again.")
    saved = out / "answers_saved.json"
    before = load_json(saved) if saved.exists() else {
        i["id"]: {q["id"]: saved_value(i, q["id"]) for q in survey["questions"]} for i in interviews}
    heard = {i["id"]: {q["id"]: saved_value(i, q["id"]) for q in survey["questions"]} for i in interviews}
    lost = {name for name in (rows[0] if rows else {}) if name} - {
        "household", "recording", "seconds", "to_check", *(q["id"] for q in survey["questions"])}  # columns added by hand
    for row in rows:
        if row["household"] not in before:  # Excel turns 0141 into 141
            same = [hh for hh in before if hh.lstrip("0") == (row["household"] or "").strip().lstrip("0")]
            if len(same) == 1:
                row["household"] = same[0]
            elif any(isinstance(cell, str) and cell.strip() for cell in row.values()):
                lost.add(f"household {row['household']}")
        for qid, was in before.get(row["household"], {}).items():
            now = (row.get(qid) or "").strip()
            if qid not in row or now == was.strip():
                continue
            if "??" in now and "??" not in was:  # Excel's plain CSV turns Hindi into ?????
                raise ValueError(f"The Hindi in {table} was lost when it was saved, so nothing was changed. In Excel, save it "
                                 "as 'CSV UTF-8 (Comma delimited)'. To start again from the recordings, delete answers.csv; "
                                 "corrections from earlier runs are kept.")
            if re.fullmatch(r"\d(?:\.\d+)?E\+\d+", now):
                print(f"  {row['household']} {qid}: Excel shortened the number to {now}, so it was not kept. Widen the column "
                      "in Excel until every digit shows, type it again and save.")
                continue
            fixed = corrections.setdefault(row["household"], {})
            fixed[qid] = {"value": now, "instead_of": fixed[qid]["instead_of"] if qid in fixed else was}
    for hh, fixed in corrections.items():
        for qid, fix in list(fixed.items()):
            if hh in heard and heard[hh].get(qid) != fix["instead_of"]:  # filled again, and the answer came out different
                print(f"  {hh} {qid}: the recording now gives {shown(heard[hh].get(qid) or None)}, so your earlier correction "
                      f"{fix['value']!r} was dropped. Check it again.")
                del fixed[qid]
            elif fix["value"] == fix["instead_of"]:  # changed back by hand
                del fixed[qid]
    if lost:
        copy = out / f"answers_{time.strftime('%Y-%m-%d_%H%M%S')}.csv"
        shutil.copyfile(table, copy)
        print(f"  Note: answers.csv has something this program can't put back: {', '.join(sorted(lost))}. "
              f"Your file is kept as {copy.name}. Copy any corrections from it by hand.")
    corrections = {hh: fixed for hh, fixed in corrections.items() if fixed}
    if corrections or kept.exists():
        kept.write_text(json.dumps(corrections, ensure_ascii=False, indent=2), encoding="utf-8")
    if corrections:
        print(f"  Kept {sum(map(len, corrections.values()))} answer(s) corrected by hand in answers.csv.")
    return corrections


def write_tables(survey: dict, out: Path) -> tuple[int, int]:
    """answers.csv and review.md from every interview filled so far. Returns (interviews, answers to check)."""
    interviews = [load_json(p) for p in sorted((out / "interviews").glob("*.json"))]
    questions = survey["questions"]
    corrections = read_corrections(survey, interviews, out)
    rows, review, to_check = [], [f"# Answers to check: {survey.get('survey', '')}", "",
                                  "Each row is an answer the program was not sure about. Listen to the recording "
                                  "at the time shown, then correct answers.csv by hand.", ""], 0
    for item in interviews:
        fixed = {qid: fix["value"] for qid, fix in corrections.get(item["id"], {}).items()}
        flagged = [(q, item["answers"].get(q["id"], NOT_ASKED)) for q in questions
                   if item["answers"].get(q["id"], NOT_ASKED)["status"] != "ok" and q["id"] not in fixed]
        to_check += len(flagged)
        row = {"household": item["id"], "recording": item["recording"], "seconds": item["seconds"]}
        row.update({q["id"]: fixed.get(q["id"], saved_value(item, q["id"])) for q in questions})
        row["to_check"] = " ".join(q["id"] for q, _ in flagged)
        rows.append(row)
        if flagged:
            review += [f"## {item['id']} ({item['recording']})", "",
                       "| At | Question | Heard | Saved | Why |", "|---|---|---|---|---|"]
            for q, a in flagged:
                why = a["status"].removeprefix("check: ")
                review.append(f"| {stamp(a['at']) or '-'} | {q.get('label', q['id'])} | {a['heard'] or '-'} | "
                              f"{shown(a['value'])} | {why} |")
            review.append("")
    if not to_check:
        review.append("Nothing to check.")
    with open(out / "answers.csv", "w", newline="", encoding="utf-8-sig") as f:  # -sig: Excel shows Hindi
        writer = csv.DictWriter(f, fieldnames=["household", "recording", "seconds",
                                               *[q["id"] for q in questions], "to_check"])
        writer.writeheader()
        writer.writerows(rows)
    written = {row["household"]: {q["id"]: str(row[q["id"]]) for q in questions} for row in rows}
    (out / "answers_saved.json").write_text(json.dumps(written, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "review.md").write_text("\n".join(review), encoding="utf-8")
    return len(interviews), to_check


def fill(args) -> None:
    survey = load_survey(args.survey)
    folder = args.audio or args.survey.parent / survey.get("recordings", "sample_recordings")
    recordings = find_recordings(folder, args.survey.name)
    synced_file = args.out / "synced.json"
    synced = load_json(synced_file) if synced_file.exists() else {}
    test = "test:" if os.getenv("TIMBRE_DRY_RUN") else ""  # a free test must not make a real run skip the recording
    if test and any(not str(saved).startswith("test:") for saved in synced.values()):
        raise ValueError(f"{args.out} holds real results. Give the free test its own folder, for example --out out/test.")
    new = [r for r in recordings if args.again or synced.get(r["id"]) != test + r["sha1"]]
    print(f"{survey.get('survey', args.survey.stem)}: {len(recordings)} recording(s) in {folder.name}, "
          f"{len(new)} not sent before.")
    for r in recordings:
        state = "new" if r in new else "already filled"
        length = f"{r['seconds']:5.1f}" if r["seconds"] else "    ?"  # only a WAV can be measured before it is sent
        print(f"  {r['path'].name:<14} {length} s  {state}")
    seconds, problems, unmeasured = 0.0, [], []
    if new:
        key = TimbreClient().api_key  # same GNANI_API_KEY and the same checks as Timbre
        config = prisma_config(survey)
        jobs = [{"path": r["path"], "config": config, "rec": r} for r in new]
        (args.out / "interviews").mkdir(parents=True, exist_ok=True)
        jobs_file = args.out / "jobs.json"  # jobs that an earlier run started and never collected
        started = load_json(jobs_file) if jobs_file.exists() and not args.again else {}
        settings = hashlib.sha1(json.dumps(config, sort_keys=True).encode()).hexdigest()
        for job in jobs:
            saved = started.get(job["rec"]["id"], {})
            if saved.get("sha1") == job["rec"]["sha1"] and saved.get("settings") == settings:
                job["job_id"] = saved["job_id"]
                print(f"  {job['path'].name:<14} already sent: collecting it, not paying again")

        def remember(job: dict) -> None:
            r = job["rec"]
            started[r["id"]] = {"job_id": job["job_id"], "sha1": r["sha1"], "settings": settings}
            if not job["job_id"]:
                del started[r["id"]]
            jobs_file.write_text(json.dumps(started, indent=2), encoding="utf-8")

        def finished(job: dict) -> None:  # saved one by one, so a later problem never costs a finished interview
            nonlocal seconds
            r = job["rec"]
            if not r["seconds"] and os.getenv("TIMBRE_DRY_RUN"):  # a free test: nothing was heard, so nothing to measure
                unmeasured.append(r["id"])
            else:
                r["seconds"] = r["seconds"] or float(job["doc"].get("duration_seconds") or 0)  # non-WAV: Prisma's measure
            seconds += r["seconds"]
            answers, transcript = fill_interview(survey, job["doc"])
            item = {"id": r["id"], "recording": r["path"].name, "seconds": round(r["seconds"], 1),
                    "answers": answers, "transcript": transcript}
            (args.out / "interviews" / f"{r['id']}.json").write_text(
                json.dumps(item, ensure_ascii=False, indent=2), encoding="utf-8")
            for q in survey["questions"]:
                a = answers[q["id"]]
                print(f"  {r['id']}  {q['id']:<16} {shown(a['value'])[:24]:<24}  {a['status']}")
            synced[r["id"]] = test + r["sha1"]
            synced_file.write_text(json.dumps(synced, ensure_ascii=False, indent=2), encoding="utf-8")
            job["job_id"] = None  # collected
            remember(job)

        problems = run_jobs(jobs, key, args.poll, args.timeout, finished, remember)
    else:
        args.out.mkdir(parents=True, exist_ok=True)
        print("  Nothing new to send. Add --again to send every recording again.")
    if unmeasured:
        print(f"  The length of {len(unmeasured)} recording(s) can't be measured in a free test, because only WAV files can be. "
              "They are not in the total below: a real run costs more than it says.")
    count, to_check = write_tables(survey, args.out) if (args.out / "interviews").exists() else (0, 0)
    print(f"Saved {count} questionnaire(s) to answers.csv, and {to_check} answer(s) to check to review.md, "
          f"in {args.out}. Prisma audio: {seconds:.1f} s. Billable characters: 0")
    if problems:
        for problem in problems:
            print(f"  NOT FILLED  {problem}")
        raise ValueError(f"{len(problems)} recording(s) were not filled (listed above). The others are saved. "
                         "Run the same command again: it picks up only the ones that are missing.")


# ---------------------------------------------------------------------------
# check: the filled answers against the right ones (free)
# ---------------------------------------------------------------------------

def same(expected, got) -> bool:
    if expected is None or got is None:
        return expected is None and got is None
    if isinstance(expected, (int, float)):
        return str(got).isdigit() and int(got) == expected
    return norm(str(expected)) == norm(str(got))


def check(args) -> None:
    expected = {i["id"]: i["expected"] for i in load_json(args.expected)["interviews"]}
    folder = args.answers
    if not folder.is_dir():
        raise ValueError(f"{folder} is missing. Run fill first.")
    filled = {p.stem: load_json(p) for p in sorted(folder.glob("*.json")) if p.stem in expected}
    if not filled:
        raise ValueError(f"None of the interviews in {folder} are in {args.expected.name}. Run fill on the sample first.")
    right = total = flagged = flagged_wrong = 0
    for hh, item in filled.items():
        wrong = []
        for qid, want in expected[hh].items():
            got = item["answers"].get(qid, {})
            ok = same(want, got.get("value"))
            total += 1
            right += ok
            if got.get("status", "not asked") != "ok":
                flagged += 1
            if not ok:
                wrong.append(f"{qid}: expected {shown(want)}, got {shown(got.get('value'))} ({got.get('status', 'missing')})")
                flagged_wrong += got.get("status", "not asked") != "ok"
        print(f"  {hh}  {len(expected[hh]) - len(wrong)} of {len(expected[hh])} right")
        for line in wrong:
            print(f"      {line}")
    print(f"{right} of {total} answers match {args.expected.name}. {flagged} were flagged for checking; "
          f"{total - right - flagged_wrong} wrong answer(s) were not flagged.")


# ---------------------------------------------------------------------------
# make-sample: voice the sample interviews with Timbre 3, as a phone on a doorstep would record them
# ---------------------------------------------------------------------------

TURN_GAP_S = 0.7  # silence between turns


def noise(n: int, kind: str, rng: random.Random, rate: int) -> list[float]:
    """Background noise with an RMS of 1: hiss (a cheap microphone), wind (gusts) or voices (people nearby)."""
    out, low = [], 0.0
    phase = rng.random() * 6.28
    for i in range(n):
        white = rng.gauss(0, 1)
        if kind == "hiss":
            out.append(white)
            continue
        low = 0.97 * low + 0.03 * white  # low rumble
        t = i / rate
        if kind == "wind":  # gusts that rise and fall every few seconds
            out.append(low * (0.5 + 0.5 * abs(math.sin(6.28 * t / 4.3 + phase))) + 0.1 * white)
        else:  # voices: muffled talk that rises and falls a few times a second
            out.append(low * (0.4 + 0.6 * abs(math.sin(6.28 * 2.3 * t + phase))) + 0.1 * white)
    rms = math.sqrt(sum(x * x for x in out) / max(n, 1)) or 1
    return [x / rms for x in out]


def add_noise(track: array, spec: dict | None, rng: random.Random, rate: int) -> array:
    if not spec:
        return track
    voiced = [s for s in track if s]
    speech_rms = math.sqrt(sum(s * s for s in voiced) / max(len(voiced), 1)) or 1000
    level = speech_rms / 10 ** (spec["snr_db"] / 20)  # snr_db: how much louder the speech is than the noise
    bed = noise(len(track), spec["kind"], rng, rate)
    return array("h", (max(-32768, min(32767, int(s + level * b))) for s, b in zip(track, bed)))


def make_sample(args) -> None:
    keep_sample(args.out, HERE / "sample_recordings", args.force)
    interviews = load_json(args.sample)["interviews"]
    for item in interviews:  # check every interview before the first paid request
        if set(item["voices"]) != {"enumerator", "respondent"}:
            raise ValueError(f"{item['id']}: 'voices' needs exactly an enumerator and a respondent.")
        for role, voice in item["voices"].items():
            check_voice(voice, f"{item['id']} {role}")
        spec = item.get("noise")
        if spec and (spec.get("kind") not in ("hiss", "wind", "voices") or not 0 <= spec.get("snr_db", -1) <= 40):
            raise ValueError(f"{item['id']}: 'noise' needs kind hiss, wind or voices, and snr_db from 0 to 40.")
        for turn in item["turns"]:
            if turn["speaker"] not in item["voices"]:
                raise ValueError(f"{item['id']}: speaker {turn['speaker']!r} must be enumerator or respondent.")
            check_tags(turn["text"])

    client, rate, billable = TimbreClient(), AUDIO["sample_rate"], 0
    args.out.mkdir(parents=True, exist_ok=True)
    for item in interviews:
        track = array("h", bytes(int(0.6 * rate) * 2))
        for turn in item["turns"]:
            audio = client.synthesize(turn["text"], voice=item["voices"][turn["speaker"]], model=MODEL,
                                      language=item["language"], audio_config=AUDIO)
            billable += len(turn["text"])
            with wave.open(io.BytesIO(audio)) as w:
                if w.getframerate() != rate or w.getsampwidth() != 2:
                    raise ValueError(f"Expected {rate} Hz 16-bit audio, got {w.getframerate()} Hz.")
                clip = array("h", w.readframes(w.getnframes()))
            if turn["speaker"] == "respondent":  # further from the phone than the enumerator holding it
                clip = array("h", (int(s * 0.7) for s in clip))
            track.extend(clip)
            track.extend(array("h", bytes(int(TURN_GAP_S * rate) * 2)))
            print(f"  {item['id']}  {turn['speaker']:<10} {len(clip) / rate:4.1f}s  {turn['text'][:56]}")
        spec = item.get("noise")
        track = add_noise(track, spec, random.Random(item["id"]), rate)
        out = args.out / f"{item['id']}.wav"
        with wave.open(str(out), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(track.tobytes())
        where = f", {spec['kind']} noise at {spec['snr_db']} dB" if spec else ""
        print(f"  -> {out.name}  {len(track) / rate:.1f} s, {rate // 1000} kHz mono{where}")
    print(f"Saved {len(interviews)} interview(s) to {args.out}. Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    m = sub.add_parser("make-sample", help="voice the sample interviews with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_interviews.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_recordings")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")

    f = sub.add_parser("fill", help="send new recordings to Prisma and fill one questionnaire per household")
    f.add_argument("--survey", type=Path, default=HERE / "survey.json")
    f.add_argument("--audio", type=Path, help="folder with the recordings (default: 'recordings' in survey.json)")
    f.add_argument("--out", type=Path, default=HERE / "out" / "survey")
    f.add_argument("--again", action="store_true", help="send every recording again, not just new ones")
    f.add_argument("--poll", type=float, default=10, help="seconds between status checks")
    f.add_argument("--timeout", type=float, default=900, help="give up waiting after this many seconds")

    c = sub.add_parser("check", help="compare the filled answers with the right ones (free)")
    c.add_argument("--answers", type=Path, default=HERE / "out" / "survey" / "interviews")
    c.add_argument("--expected", type=Path, default=HERE / "sample_interviews.json")

    args = parser.parse_args()
    {"make-sample": make_sample, "fill": fill, "check": check}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
