# Reading fluency assessment for schools

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Check how well every child in a class reads a passage aloud, and get a report the teacher can open in a browser.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 40 seconds: the start of the model reading in the voice Kalpana, then the sample child Priya reading the passage with two skipped words, one misread word and one repeat, then her practice clip.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹1.35 to assess the sample class of three (80 seconds of recordings, 494 characters spoken) |
| **Difficulty** | Intermediate. No coding, but you work with recordings and a settings file. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | Nothing for the sample: three sample recordings are included. For your own class, **one recording per child**, made on a phone or tablet ([how](#record-the-children)). |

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
11. [Privacy](#privacy)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

Reading aloud smoothly is one of the best early signs that a child is learning to read. Checking it by hand means timing 40 children one by one with a stopwatch and a marked-up sheet, which takes a teacher most of a week. **This program does the scoring for you.**

**You give it:**

| What | What's in it | Example |
|---|---|---|
| **A class file** ([class.json](class.json)) | The school, the passage the class reads, the teacher's voice, the target score, and the list of children. | A 55-word Hindi story for Class 3, *बारिश का दिन* ("A Rainy Day") |
| **One recording per child** | The child reading that passage aloud, made on a phone or tablet. | `sample_readings/s02.wav`: Priya reading the story |

**What happens:**

| Step | Who does it | What happens |
|---|---|---|
| 1. Model reading | **Timbre 3** (Gnani's text-to-speech) | Reads the passage aloud slowly in a teacher's voice, so children can hear it once before they read. |
| 2. Listen | **Prisma** (Gnani's speech-to-text) | Writes down exactly what each child said, **mistakes included**. |
| 3. Score | The program | Compares what each child said with the passage, word by word, and works out their **WCPM**: words correct per minute. This is the usual score for reading fluency. It also lists the words each child skipped or read wrongly. |
| 4. Practice clip | **Timbre 3** | Makes a short spoken clip for each child, with the teacher's voice reading the words they missed. |

**You get:**

| You get | What it is |
|---|---|
| **A class report** (`report.html`) | Opens in a web browser. A table of scores, then each child's passage marked up, with players for their recording and practice clip. |
| **A spreadsheet** (`report.csv`) | One row per child, for the register. Opens in Excel. |
| **A data file** (`results.json`) | Everything word by word, for an app. |
| **Audio clips** | The model reading, and one practice clip per child. |

The scoring is plain rules, not an AI model, so **the same recording always gets the same score**, and a teacher can see exactly why each word was marked.

## Why is the sample in Hindi?

**Why Hindi?** Early-grade reading checks are a big part of primary schooling in Hindi-speaking states, and Timbre 3 and Prisma are built for Indian languages. So the sample is a short Class 3 Hindi story, read by three pretend children.

**Why Hindi script and not English letters?** Children read the passage from a book, in Hindi script (देवनागरी). Prisma also writes Hindi speech in Hindi script, so the passage and what Prisma heard can be compared word by word. The program even treats small spelling differences as the same word (ज़ and ज, हँ and हं), because those are not reading mistakes. A word that only looks close, like बताकर for बजाकर, is counted as a misread and marked for the teacher to check.

**What was tested:** the Hindi sample class of three, with planted mistakes. Every planted mistake was found.

**What you can write, and what to expect:**

| Passage written in | Example | Set `language` in [class.json](class.json) to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `आज सुबह से बादल छाए थे।` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **Another Indian language, in its own script** | Marathi, Tamil, Bengali and so on | `mr-IN`, `ta-IN`, `bn-IN` ... | **Not tested.** The scoring should work, but the spelling folding was made for Hindi. The practice clips need sentences in your language: add `practice_lines` to class.json ([how](#practice-sentences-in-other-languages)), or add `--no-audio` to skip the clips ([how](#step-8-optional-score-again-for-free)). |
| **English** | `The sky was full of clouds.` | `en-IN` | **Not tested.** English practice sentences are built in. Capital letters don't matter: "The" and "the" count as the same word. |
| **Hindi, typed in English letters** | `Aaj subah se baadal chhaaye the.` | `hi-IN` | **Won't work well, and not tested.** Prisma writes Hindi speech in Hindi script, so almost nothing would match and nearly every word would be marked wrong. Retype the passage in Hindi script (tip below). |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `baadal` in English letters and it turns into `बादल` as you go. Or copy the passage from a digital copy of the textbook.

**Children's names** are spoken in their practice clip, so write each name the way it should be said, in the same script as the passage.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [reading_fluency.py](reading_fluency.py) | **The program itself.** You run this. It has two commands: `assess` (score the class) and `make-sample` (make pretend recordings). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [class.json](class.json) | **The class:** school name, the passage, the teacher's voice, the target score and the list of children with their recordings. | Yes, for your own class ([how](#describe-your-class-and-passage)) |
| [sample_script.json](sample_script.json) | What the three pretend sample children read, with planted mistakes. Only used to make the sample recordings. | No |
| [report_template.html](report_template.html) | The design of the report page. The program fills it with your results. | No |
| `sample_readings/` | **Three sample recordings** (`s01.wav`, `s02.wav`, `s03.wav`) of pretend children. They are Timbre 3 voices reading with planted mistakes, not real children. | No. Use your own recordings instead ([how](#record-the-children)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your report, scores, model reading and practice clips are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and speech-to-text, and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`27-reading-fluency`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

### 4. Later: recordings of your own class

To assess your own class, you also need **one recording per child**. A phone or tablet is enough. See [Record the children](#record-the-children). **You don't need any for the first run:** three sample recordings are included.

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

This runs the program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** It tells you how many characters and seconds of audio a real run would bill.

**4a. Test making the sample recordings.** The test recordings go into `out/test_readings`, so the real ones in `sample_readings/` are not touched:

**Windows:**

```powershell
python dry_run.py reading_fluency.py make-sample --out-dir out/test_readings
```

**Mac:**

```bash
python3 dry_run.py reading_fluency.py make-sample --out-dir out/test_readings
```

**You should see:**

```text
  s01  आरव       22.0s  none: a fluent reading
  s02  प्रिया    27.4s  skips 'ज़ोर से', reads 'बनाई' as 'बनाया', repeats 'नाव'
  s03  कबीर      40.5s  skips the sentence 'आँगन में पानी भर गया', skips 'एक' and 'धीरे धीरे', reads 'हँसने लगा' as 'हँसा', hesitates often
Saved 3 sample readings. Billable characters: 951
[dry run] 3 request(s), 951 billable characters
```

**4b. Test the assessment itself:**

**Windows:**

```powershell
python dry_run.py reading_fluency.py assess --out out/test
```

**Mac:**

```bash
python3 dry_run.py reading_fluency.py assess --out out/test
```

**You should see:**

```text
Passage 'बारिश का दिन': 55 words. Listening with prisma-v3.0:
  s01  आरव       17.8s  WCPM   0  correct 0/47  skipped 40  misread 7  extra 0  needs support
      heard: यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  ...
Model reading and 3 practice clips in out\test (Kalpana).
Saved report.html, report.csv and results.json to out\test. Prisma audio: 80.0 s. Billable characters: 587
[dry run] 8 request(s), 587 billable characters
```

**The scores of 0 are expected.** In a test run, the pretend Prisma hears the same placeholder sentence for every child (`यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।`, "this is a dry run sample transcript"), so every child seems to have missed almost every word. That also makes the practice clips longer, so the test shows 587 characters where a real run of the sample used 494. The audio files in `out/test` are just beeps. On a Mac, the folder names show `/` instead of `\`.

### Step 5: Assess the sample class for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The three sample recordings are already in `sample_readings/`, so you can go straight to the assessment:

**Windows:**

```powershell
python reading_fluency.py assess
```

**Mac:**

```bash
python3 reading_fluency.py assess
```

This takes about a minute and costs about ₹1.35. The program sends each recording to Prisma, scores it, then has Timbre 3 read the model passage and each child's practice clip.

**You should see** two lines per child, the first with their score and the second with what Prisma heard:

```text
Passage 'बारिश का दिन': 55 words. Listening with prisma-v3.0:
  s01  आरव       17.8s  WCPM 186  correct 55/55  skipped 0  misread 0  extra 0  on track
      heard: आज सुबह से बादल छाए थे। मीना ने खिड़की से बाहर देखा, तभी ज़ोर से बारिश होने लगी। आँगन में पानी भर गया। ...
  s02  प्रिया    22.0s  WCPM 142  correct 52/55  skipped 2  misread 1  extra 1  on track
      heard: आज सुबह से बादल छाए थे। मीना ने खिड़की से बाहर देखा, तभी बारिश होने लगी आंगन में। पानी भर गया। मीना ने कागज़ की एक नाव बनाया। उसने नाव, नाव को पानी में छोड़ दिया। ...
  s03  कबीर      34.0s  WCPM  79  correct 45/55  skipped 9  misread 1  extra 0  needs support
      heard: आज सुबह से बादल छाए थे। मीना ने खिड़की से... बाहर देखा, तभी ज़ोर से बारिश होने लगी। मीना ने। कागज़ की नाव बनाई। ...
Model reading and 3 practice clips in out (Kalpana).
Saved report.html, report.csv and results.json to out. Prisma audio: 80.0 s. Billable characters: 494
```

**How to read a score line:**

| Part | Example | What it means |
|---|---|---|
| Time | `17.8s` | How long the child read, from their first word to their last. |
| **WCPM** | `WCPM 142` | Words correct per minute. |
| correct | `correct 52/55` | 52 of the 55 words were read correctly. |
| skipped | `skipped 2` | Words that were not read. |
| misread | `misread 1` | Words read as a different word. If the word is nearly the same, the program also prints `listen again` with the pair, and the report shows a `?`: play the recording before you count it. |
| extra | `extra 1` | Words not in the passage, like a repeat or a self-correction. **Extras don't lower the score.** |
| Band | `on track` | `on track` (at or above the target), `nearly there` (at least three quarters of the target) or `needs support`. |

**Every planted mistake was found:** Priya's two skipped words, her misread and her repeat (the extra), and all of Kabir's skips and his misread.

### Step 6: Open the report and listen

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **report.html** | The class report: a table of scores, then each child's passage marked up. Skipped words are struck through, misread words are underlined with what was heard above them. Each child has players for their recording and practice clip. | Double-click it. It opens in your web browser. |
| **report.csv** | One row per child, for the register. Hindi shows correctly in Excel. | Double-click it to open in Excel, or open it in Google Sheets. |
| **results.json** | Everything in the report, word by word, for an app or a dashboard. | Any text editor. |
| **model_reading.wav** | The passage read slowly by the teacher's voice. Play it to the class before they read. | Double-click it. |
| **practice** (folder) | One practice clip per child, like `s01.wav`: their missed words read slowly, or praise if they read the whole story without a mistake. If a child stopped early, it has the next words of the story. | Double-click any file. |
| **transcripts.json** | What Prisma heard for each child, kept so you can score again for free ([Step 8](#step-8-optional-score-again-for-free)). | Any text editor. |
| **audio_manifest.json** | A note of the text and voice each clip was made from, so unchanged clips are not paid for twice. | You don't need to open it. |

You can also open the report from the terminal:

**Windows:**

```powershell
start out\report.html
```

**Mac:**

```bash
open out/report.html
```

### Step 7 (optional): Make the sample recordings again

You only need this if you change [sample_script.json](sample_script.json). With real recordings of real children, you never need this step. Test it for free first with [Step 4a](#step-4-test-it-for-free).

It has Timbre 3 read the passage as each pretend child, with their planted mistakes, and saves the recordings into `sample_readings/`, **replacing the ones there**. It costs 951 characters (about ₹1.71).

**Where to type this:** the same terminal, with the line starting `(.venv)`.

**Windows:**

```powershell
python reading_fluency.py make-sample
```

**Mac:**

```bash
python3 reading_fluency.py make-sample
```

**You should see** one line per child, like the test in [Step 4a](#step-4-test-it-for-free), ending `Saved 3 sample readings. Billable characters: 951`.

To make just one child again, name them:

**Windows:**

```powershell
python reading_fluency.py make-sample --students s03
```

**Mac:**

```bash
python3 reading_fluency.py make-sample --students s03
```

### Step 8 (optional): Score again for free

If you change the target score in [class.json](class.json), you can score the class again **without sending the recordings to Prisma again**:

**Windows:**

```powershell
python reading_fluency.py assess --reuse-transcripts
```

**Mac:**

```bash
python3 reading_fluency.py assess --reuse-transcripts
```

This reuses `out/transcripts.json`. Practice clips whose text has not changed are not made again, so they are not paid for again either.

If you only want the scores, and **no model reading or practice clips**, add `--no-audio`:

**Windows:**

```powershell
python reading_fluency.py assess --no-audio
```

**Mac:**

```bash
python3 reading_fluency.py assess --no-audio
```

## Make it your own

### Describe your class and passage

Open [class.json](class.json) in any text editor (Notepad, TextEdit, VS Code) and change it.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text.** Keep every comma, quote and bracket exactly as in the example, or the program can't read the file.

#### The fields

| Field | What it means | Rules |
|---|---|---|
| `school`, `class` | Shown at the top of the report. | Any text. Optional. |
| `language` | The language of the passage and the readings. `hi-IN` means Hindi. | **Required.** See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| `teacher_voice` | The voice that reads the model passage and the practice clips. | **Required.** One of [the 13 voices](#the-13-voices), spelled exactly, with the capital letter. |
| `target_wcpm` | The words correct per minute you expect for this grade. | **Required.** A number. Take it from your state or programme benchmark. The sample uses 110 because its readers are adult voices reading at an adult's pace. A real Class 3 benchmark is lower. |
| `passage` > `title` | The passage's title, read aloud before the passage in the model reading. | **Required.** |
| `passage` > `text` | The text the children read. It is also the **answer key**. | **Required.** **No audio tags** like `<slow>`: the program refuses them. Plain punctuation like `।`, `,` and `?` is fine; avoid unusual symbols. Write numbers as words. |
| `passage` > `id` | A short name for your own records. | Optional. |
| `students` | The class list, one line per child. | **Required.** |
| `students` > `id` | A short code, like `s04` or a roll number. It names their practice clip, like `practice/s04.wav`. | **Every child needs a different one.** |
| `students` > `name` | The child's first name. It is spoken in their practice clip. | Write it the way it should be said. |
| `students` > `recording` | Where their recording is, relative to this folder. | Like `my_class/s04.wav`. Must be a 16 kHz mono WAV ([how](#record-the-children)). |
| `practice_lines` | The two sentences the teacher's voice says in each practice clip. | Optional. Built in for `hi-IN` and `en-IN`. **Needed for any other language**, unless you use `--no-audio` ([how](#practice-sentences-in-other-languages)). |
| Anything starting with `_` | A note for you, like `_target_note`. | The program ignores it. |

#### Example: the sample class file, explained

The left side is what's in [class.json](class.json) (the passage is shortened here). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "school": "Government Primary School, Rampur",   -> shown at the top of the report
  "class": "Class 3 B",                           -> shown at the top of the report
  "language": "hi-IN",                            -> Hindi
  "teacher_voice": "Kalpana",                     -> reads the model passage and practice clips
  "target_wcpm": 110,                             -> at or above 110 is "on track"; no quotes around numbers
  "passage": {
    "id": "barish-ka-din",                        -> a name for your records
    "title": "बारिश का दिन",                        -> read aloud first in the model reading
    "text": "आज सुबह से बादल छाए थे। ..."              -> what the children read: the answer key
  },
  "students": [
    {"id": "s01", "name": "आरव", "recording": "sample_readings/s01.wav"},   -> one child per line
    {"id": "s02", "name": "प्रिया", "recording": "sample_readings/s02.wav"},  -> a comma after each line...
    {"id": "s03", "name": "कबीर", "recording": "sample_readings/s03.wav"}   -> ...except the last
  ]
}
```

#### A blank template to start from

Copy this into a new file, for example `my_class.json`, in this folder. Replace the school, passage and children. Put the recordings in a folder called `my_class`.

```json
{
  "school": "Your school name",
  "class": "Class 2 A",
  "language": "hi-IN",
  "teacher_voice": "Kalpana",
  "target_wcpm": 60,
  "passage": {
    "id": "my-passage",
    "title": "मेरा स्कूल",
    "text": "मेरा नाम राजू है। मैं रोज़ स्कूल जाता हूँ। मेरे स्कूल में एक बड़ा बगीचा है। मुझे किताबें पढ़ना अच्छा लगता है।"
  },
  "students": [
    {"id": "r01", "name": "अनु", "recording": "my_class/r01.wav"},
    {"id": "r02", "name": "रवि", "recording": "my_class/r02.wav"}
  ]
}
```

The target of 60 is only a placeholder. **Use your own state or programme benchmark.**

#### Practice sentences in other languages

Each child's practice clip is one of two sentences, spoken in the teacher's voice:

| Sentence | When it's used | Built-in Hindi (`hi-IN`) | Built-in English (`en-IN`) |
|---|---|---|---|
| `praise` | The child read the whole story without a mistake. | `<excited> शाबाश {name}! तुमने पूरी कहानी सही पढ़ी।` | `<excited> Well done, {name}! You read the whole story correctly.` |
| `retry` | The child missed some words, or didn't finish. | `{name}, ये शब्द मेरे साथ फिर से पढ़ो। <slow> {words}। <pauses> बहुत अच्छे!` | `{name}, let's read these words again together. <slow> {words}. <pauses> Very good!` |

`{name}` is replaced by the child's name, and `{words}` by up to six of their missed words. Keep both, with the curly brackets.

**For any other language**, add `practice_lines` to your class file, written in that language's own script. For example, for Marathi (`mr-IN`), add this after the `"target_wcpm"` line:

```json
  "practice_lines": {
    "praise": "<excited> शाब्बास {name}! तू संपूर्ण गोष्ट बरोबर वाचलीस.",
    "retry": "{name}, हे शब्द माझ्यासोबत पुन्हा वाचूया. <slow> {words}. <pauses> छान!"
  },
```

Have a speaker of the language check your sentences. If you leave `practice_lines` out for a language without built-in sentences, the program stops before sending anything and tells you. You can also add `practice_lines` for Hindi or English to change the built-in wording.

#### Run your own class

**Test it for free first.** This checks your file and recordings with the pretend service:

**Windows:**

```powershell
python dry_run.py reading_fluency.py assess --class-file my_class.json --out out/test_my_class
```

**Mac:**

```bash
python3 dry_run.py reading_fluency.py assess --class-file my_class.json --out out/test_my_class
```

Then assess for real. Your report is saved in `out/my_class`:

**Windows:**

```powershell
python reading_fluency.py assess --class-file my_class.json --out out/my_class
```

**Mac:**

```bash
python3 reading_fluency.py assess --class-file my_class.json --out out/my_class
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

The sample teacher is **Kalpana**. You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few before you pick one.

### Record the children

| Do this | Why |
|---|---|
| **Record each child for about a minute** in the quietest corner you have, with the tablet 30 to 50 cm from their mouth. | Less noise means a more accurate transcript. |
| **Start the recording before handing it over.** | The silence at either end is trimmed, so it doesn't lower the score. |
| **Save as a 16 kHz mono WAV.** | Other rates and stereo files are refused before anything is sent. |
| **For a timed one-minute probe, stop at 60 s.** | Words after the last one read are counted as not reached, not skipped. |
| **Listen before acting on a flagged word**, especially names. | A transcript can mishear a word the child read correctly. The teacher's ear is the final check. |

Phones usually record M4A or MP3. Convert each file with the free tool [ffmpeg](https://ffmpeg.org/download.html), then add it to `students` in your class file. Run this (the same command on Windows and Mac):

```bash
ffmpeg -i s04.m4a -ac 1 -ar 16000 my_class/s04.wav
```

### Change the sample children

[sample_script.json](sample_script.json) holds what each pretend child reads when you run `make-sample`. For each child id:

| Field | What it means | Example |
|---|---|---|
| `voice` | The Timbre 3 voice that plays the child. | `"Riyaa"` |
| `speed` | How fast they read. `1.0` is normal, `0.8` is slower, `1.2` is faster. | `0.8` |
| `text` | Exactly what they say, with the planted mistakes. Audio tags work here: `<slow>` slows the voice and `<pauses>` adds a hesitation. | `"<slow> आज सुबह से ..."` |
| `planted` | A note of the mistakes, printed when the recording is made. | `"skips 'ज़ोर से', ..."` |

| Child | Voice | What they do |
|---|---|---|
| आरव | Devansh, speed 1.0 | reads every word |
| प्रिया | Riyaa, `<slow>`, speed 1.0 | skips ज़ोर से, reads बनाई as बनाया, says नाव twice |
| कबीर | Shubham, `<slow>`, speed 0.8, many `<pauses>` | skips a whole sentence, एक and धीरे धीरे, reads हँसने लगा as हँसा |

A tag lasts until the next tag, so in Kabir's text each `<pauses>` is followed by a fresh `<slow>` to keep him slow and hesitant:

```json
"text": "<slow> आज सुबह <pauses> <slow> से बादल छाए थे। <pauses> <slow> मीना ने खिड़की से <pauses> <slow> बाहर देखा। ..."
```

**Every child id in [class.json](class.json) needs an entry here**, or `make-sample` stops.

### Audio tags

Tags only go in [sample_script.json](sample_script.json), never in the passage. **Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

`<pauses>` adds about half a second of silence. Tags count as characters you pay for, angle brackets included. If you make a typo, the program stops and tells you **before anything is charged**.

### Prisma tips for reading checks

- **Send no hints.** Prisma can be given key words, a topic, or earlier text to help it hear expected words. That hides the very mistakes you're measuring, so this program gives it only the language.
- **Use `verbatim`.** Prisma's other format writes numbers and dates in normal form (digits), which hides how the child said them and won't match a passage that spells them out. Keep numbers out of early-grade passages, or write them as words.
- **Keep each request under 30 s.** Readings longer than 28 s are split at a pause, and the next piece gets the child's own earlier words as context.
- **Fold spellings, not sounds.** The program treats ज़ and ज, and हँ and हं, as the same, and accepts the usual spelling differences: गये / गए, पन्द्रह / पंद्रह, a missing or extra nasal dot in words of 4 characters or more (बच्चों / बच्चो), and a long or short vowel sign in words of 5 characters or more (पकौड़े / पकोड़े). A different word (बनाई / बनाया, बजाकर / बताकर) is a misread. When the two are nearly the same, the teacher is asked to listen, because it can also be Prisma's mistake. In a long word, a child who really reads the vowel or the nasal sound wrong is not caught.

## If something goes wrong

The program checks your files before it sends anything to Timbre, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Error: No practice sentences for mr-IN.` | The class is in a language without built-in practice sentences. Nothing was charged. | Add `practice_lines` to your class file ([how](#practice-sentences-in-other-languages)), or add `--no-audio`. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 401: ...` or `403` | Prisma did not accept the key. | Check the key in `.env`, or copy a fresh one from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 429 on 3 tries. Try again in a minute.` | Prisma was busy and the program gave up after three tries. | Wait a minute and run it again. |
| `Error: File not found: ...s04.wav` | A recording named in [class.json](class.json) is not where it says. | Check the `recording` path for that child. It is relative to this folder. |
| `Expecting ',' delimiter`, `Expecting property name enclosed in double quotes` or another `Expecting ...` message | Your class file has a missing or extra comma, quote or bracket. | Compare it with the [blank template](#a-blank-template-to-start-from). A comma goes after every child's line except the last. |
| `Error: s04.wav must be 16-bit mono WAV.` | The recording is stereo or in another WAV format. | Convert it with ffmpeg ([how](#record-the-children)) and point your class file at the new file. |
| `Error: s04.wav is 44100 Hz; record or convert it to 16000 Hz ...` | The recording is at the wrong sample rate. | Convert it with ffmpeg ([how](#record-the-children)). |
| `Error: s04.wav is not a WAV file this program can read. Convert it first: ...` | The recording isn't a real WAV file, for example an M4A renamed to `.wav`. | Convert it with ffmpeg ([how](#record-the-children)). |
| `Error: class.json needs a 'target_wcpm' field.` | A required field is missing from [class.json](class.json). | Add the field it names. Compare with [the fields](#the-fields). |
| `Error: Missing field 'text' in an input file. ...` | A field inside `passage` or `students` is missing or misspelled. | Compare your file with [the fields](#the-fields). |
| `Error: 'Kalpna' is not a voice this cookbook uses. Choose one of: ...` | `teacher_voice`, or a voice in [sample_script.json](sample_script.json), is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Keep audio tags out of the passage text: ...` | The passage in [class.json](class.json) has a tag like `<slow>`. | Remove it. The program adds the tags for the model reading itself. |
| `Error: Student ids in class.json must be unique.` | Two children have the same `id`. | Give each child a different `id`. |
| `Error: Could not split the passage into words consistently; remove unusual symbols from it.` | The passage has a symbol the program can't handle. | Remove unusual symbols from the passage text. |
| `Error: Unknown audio tag(s) [...]` | A tag in [sample_script.json](sample_script.json) is misspelled or not supported. | Use only the [13 tags](#audio-tags). |
| `Error: Missing field 's04' in an input file.` (during `make-sample`) | A child in [class.json](class.json) has no entry in [sample_script.json](sample_script.json). | Use `--students s01 s02 s03` to make only the sample children, or add an entry for that child. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| Every child scores 0 in the free test | The pretend Prisma hears the same sentence for every child. | Nothing to fix. That's expected in [Step 4](#step-4-test-it-for-free). |
| Nearly every word is marked misread in a real run | The passage is in a different script from what Prisma writes, or `language` doesn't match the readings. | Write the passage in its own script and check `language`. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[class.json<br/>passage + students] --> B[Timbre 3: slow model reading]
  B --> C[child listens, then reads aloud]
  C --> D[recording per child]
  D --> E[Prisma: transcript,<br/>no passage hints]
  E --> F[align words with<br/>the passage]
  F --> G[WCPM, skipped,<br/>misread, extra]
  G --> H[report.html + report.csv<br/>+ results.json]
  G --> I[Timbre 3: practice clip<br/>of missed words]
```

Reading it left to right:

1. **class.json** is the file you give it: the passage and the list of children.
2. **Timbre 3: slow model reading.** The teacher's voice reads the title, pauses, then reads the passage slowly. It is saved as `out/model_reading.wav`.
3. **Child listens, then reads aloud.** Children read better after hearing the passage once. This part happens in the classroom, not in the program.
4. **Recording per child.** You record each child on a phone or tablet and list the files in `class.json`.
5. **Prisma: transcript, no passage hints.** Each recording goes to Prisma, which writes down exactly what the child said. It is not shown the passage, so it can't "correct" the child's mistakes.
6. **Align words with the passage.** The program lines up what the child said with the passage, word by word, and labels each word as read, skipped, misread or extra.
7. **WCPM, skipped, misread, extra.** It counts the correct words and divides by the reading time to get words correct per minute, then puts the child in a band against your target.
8. **report.html, report.csv and results.json** are written to the `out` folder.
9. **Timbre 3: practice clip of missed words.** The teacher's voice reads each child's missed words back slowly, or praises a child who read the whole story without a mistake.

## For developers: how the code works

Everything is in one file, [reading_fluency.py](reading_fluency.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake: Timbre requests get a beep as long as the text, Prisma requests get a fixed Hindi transcript. Runs `reading_fluency.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `load_class()` | Reads and checks `class.json`: required fields, the teacher voice, no tags in the passage, unique student ids. |
| `read_recording()`, `reading_span()`, `split_for_prisma()` | Read a 16 kHz recording, find where the reading starts and ends, and cut long readings into pieces under 30 s. |
| `transcribe()` | Sends one piece to Prisma's REST endpoint with no hints, and retries on a busy or temporary error. |
| `words()`, `spelling_key()`, `close_enough()`, `sounds_near()`, `align()` | Make the passage and transcript comparable, then label every word with a word-level edit distance. |
| `score()` | Counts correct, skipped, misread and extra words, and works out WCPM, accuracy and the band. |
| `model_reading_text()`, `PRACTICE_LINES`, `practice_text()`, `render_if_changed()` | Build the spoken texts (practice sentences from `practice_lines` in class.json, or the built-in Hindi and English ones) and only pay for clips whose text changed. |
| `write_report()` | Writes `report.csv`, `results.json` and `report.html` (from `report_template.html`). |
| `make_sample()`, `assess()`, `main()` | The two commands and the command-line options. |

### Describe the class and the passage

`class.json` holds one passage and the class list. The passage is a 55-word Hindi story written for Class 3. Each student points at their recording. `target_wcpm` is the words correct per minute you expect for the grade. The passage text is the answer key, so the script refuses audio tags in it. The tags for the model reading are added in code.

### Make sample readings with Timbre 3

So the cookbook runs without recording real children, `make-sample` voices three readers from `sample_script.json`, each with planted mistakes (see [Change the sample children](#change-the-sample-children)). The script adds a second of quiet before the reading, 0.8 s after it, and light background noise, like a tablet in a classroom. Re-voice one child with `--students s03`.

### Play the model reading

Children read better after hearing the passage once. Timbre 3 reads the title, pauses, then reads the passage slowly in the teacher's voice:

```python
def model_reading_text(passage: dict) -> str:
    return f"{passage['title']}। <pauses> <slow> {passage['text']}"
```

It is rendered once and saved as `out/model_reading.wav`. `out/audio_manifest.json` remembers the text, voice and language of every clip, so re-running the report only pays for a clip where one of them changed.

### Transcribe each reading with no hints

Each recording goes to Prisma's REST endpoint in `verbatim` format, so words are written as said and not tidied up:

```python
data = {"model": STT_MODEL, "language_code": language, "format": "verbatim"}
```

This recipe sends no `keyterms`, `topic` or passage text. Prisma's context options are built to steer the transcript towards expected words, which is right for names in a call but wrong here. With the passage as a hint, a skipped or misread word could come back as the passage says it, and the child would get credit for a word they didn't read.

Prisma's REST endpoint takes up to 30 s per request. Kabir's reading is 36 s, so `split_for_prisma()` cuts it at the quietest moment in the second half of the first 28 s and sends the second piece with the first piece's transcript as `previous_text`. That is the child's own words, not the passage.

### Align the transcript with the passage

`words()` makes the passage and the transcript comparable. It removes punctuation and folds the nukta (ज़ → ज) and chandrabindu (हँ → हं), because a transcript may spell a word either way and that is not a reading mistake.

`align()` then runs a word-level edit distance and labels every word:

| Label | Means | Counts as |
|---|---|---|
| ok | read as written | correct |
| close | the same word spelled differently (पकौड़े / पकोड़े, गये / गए) | correct |
| sub | another word read in its place. Nearly the same (बजाकर / बताकर) also sets `check` | error |
| skip | not read | error |
| extra | a word not in the passage (a repeat, a self-correction) | not an error |
| unread | after the last word the child read | not counted |

A word written as two (बजाकर / बजा कर), or two written as one, counts as correct. Similar words pair up first, so हँसने लगा read as हँसा is marked as हँसने misread and लगा skipped, not the other way round. Repeats and self-corrections are extras and don't lower the score, which is how most oral reading checks count them. Words after the last one read are "not reached", so a one-minute timed probe that stops a child mid-passage doesn't mark the rest as skipped.

### Score it and write the report

Words correct per minute divides the correct words by the reading time. `reading_span()` measures from the first loud 20 ms frame to the last, so the silence before the child starts and after they stop doesn't count, but pauses inside the reading do. Hesitation is part of fluency.

```python
wcpm = round(correct / (seconds / 60))
band = "on track" if wcpm >= target else "nearly there" if wcpm >= 0.75 * target else "needs support"
```

The script writes:

- `out/report.html`: the class table, then each child's passage marked up (skipped words struck through, misread words underlined with what was heard above them, and a `?` when the teacher should listen), their transcript, and players for their recording and practice clip. The page draws itself from the same data as `results.json`, from `report_template.html`.
- `out/report.csv`: one row per child for the register or a spreadsheet, saved so Excel shows Hindi correctly. `listen_again` holds the misreads to check by ear.
- `out/results.json`: everything above, word by word, for an app or a dashboard.
- `out/transcripts.json`: so `--reuse-transcripts` can score again (a new target, a changed rule) without sending audio to Prisma.

### Give each child a practice clip

Timbre 3 reads each child's missed words back slowly in the teacher's voice, misread words first because the child saw those and got them wrong:

```text
प्रिया, ये शब्द मेरे साथ फिर से पढ़ो। <slow> बनाई, ज़ोर। <pauses> बहुत अच्छे!
```

Short joining words like से and में are left out of the clip, since they're better practised in a sentence. A child with no mistakes hears `<excited> शाबाश आरव! तुमने पूरी कहानी सही पढ़ी।` instead.

### Commands and options

The program has two commands. Type the command name right after `reading_fluency.py`.

`make-sample`: voice the sample children's readings with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--class-file` | `class.json` | The class file |
| `--script` | `sample_script.json` | What each sample child reads |
| `--noise-db` | `-48` | Background noise level added to each recording (dBFS) |
| `--students` | all | Only these student ids, like `--students s03` |
| `--out-dir` | the paths in the class file | Save the recordings here instead |

`assess`: score every child's recording and write the report.

| Option | Default | Meaning |
|---|---|---|
| `--class-file` | `class.json` | The class file |
| `--out` | `out` | Where to save the report, scores and clips |
| `--no-audio` | off | Skip the model reading and practice clips |
| `--reuse-transcripts` | off | Score again from `out/transcripts.json` without sending audio to Prisma |

Defaults are found next to the script, so it runs from any folder.

## Privacy

These are recordings of children. Get consent from parents or guardians and follow your school's or state's data rules. Keep recordings and reports on school devices or your own storage, use first names or roll numbers in `class.json`, and delete recordings once the scores are recorded unless you need them to track progress. Prisma receives each recording to transcribe it, and Timbre receives only the passage, the child's first name and their missed words.

## Cost

You pay for two things:

- **Prisma: the audio it listens to, per child, per check.** The sample class sent 80.0 s for three children, about 27 s each. A class of 40 reading for a minute each is about 40 minutes of audio. At ₹20 per hour of audio, the sample class cost about ₹0.44 and a class of 40 about ₹13.33.
- **Timbre 3: the model reading once, and a practice clip per child.** Gnani charges ₹18 per 10,000 characters. The model reading cost 282 billable characters and is reused for every child and every class that reads the passage. The practice clips were 47 to 88 characters each, 212 for the sample class. Together that is 494 characters, about ₹0.89. `make-sample` used 951 characters, and you don't need it with real recordings.

`--reuse-transcripts` scores again for free, and unchanged clips are never made again. [Step 4](#step-4-test-it-for-free) tells you the characters and seconds before you spend anything.

The rates this cookbook uses:

| Service | What it does | Price |
|---|---|---|
| **Timbre 3** (`timbre-v3.0`) | Text to speech | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| **Prisma REST** (`prisma-v3.0`) | Speech to text from a file | ₹20 per hour of audio (about ₹0.33 a minute) |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 24 Nov 2026 with `prisma-v3.0` and `timbre-v3.0`, Python 3.14. The sample children are Timbre 3 voices reading with planted mistakes, not real children.

## Next steps

Other Timbre cookbooks that build on this one:

- **Hands-free data entry for field agents**, to have Timbre ask questions and Prisma take spoken answers, for oral quizzes
- **Audio host for a quiz app**, to voice the comprehension questions that follow the passage
- **Voice tutor for viva practice**, to mark older students' spoken answers against a rubric

<details>
<summary><strong>Full script</strong> (the whole of reading_fluency.py, for reading on the web)</summary>

```python reading_fluency.py
"""Reading fluency checks for a class: Timbre reads the model passage, Prisma hears each child, an alignment scores words correct per minute.

Make sample readings once (Timbre 3 voices three children with planted mistakes):
    python3 reading_fluency.py make-sample --class-file class.json --script sample_script.json

Assess the class: model reading, one transcript per child, the report and a practice clip each:
    python3 reading_fluency.py assess --class-file class.json --out out
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import random
import re
import time
import unicodedata
import wave
from array import array
from difflib import SequenceMatcher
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

AUDIO = AudioConfig(sample_rate=24000)  # the model reading and practice clips play in a classroom app
REC_RATE = 16000  # children's recordings: 16 kHz mono WAV, what a phone or tablet app records
REC_AUDIO = AudioConfig(sample_rate=REC_RATE)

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


def load_class(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("language", "teacher_voice", "target_wcpm", "passage", "students"):
        if key not in data:
            raise ValueError(f"{path.name} needs a {key!r} field.")
    if data["teacher_voice"] not in VOICES:
        raise ValueError(f"'{data['teacher_voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if TAG_RE.search(data["passage"]["text"]):
        raise ValueError("Keep audio tags out of the passage text: it is also the answer key the children are scored against.")
    ids = [s["id"] for s in data["students"]]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Student ids in {path.name} must be unique.")
    return data


# ---------------------------------------------------------------------------
# Audio helpers: read and write 16 kHz recordings, find where the reading starts and ends
# ---------------------------------------------------------------------------

def read_recording(path: Path) -> array:
    try:
        w = wave.open(str(path))
    except (wave.Error, EOFError):
        raise ValueError(f"{path.name} is not a WAV file this program can read. Convert it first: "
                         f"ffmpeg -i in.m4a -ac 1 -ar {REC_RATE} out.wav") from None
    with w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        if w.getframerate() != REC_RATE:
            raise ValueError(f"{path.name} is {w.getframerate()} Hz; record or convert it to {REC_RATE} Hz "
                             f"(ffmpeg -i in.m4a -ac 1 -ar {REC_RATE} out.wav).")
        return array("h", w.readframes(w.getnframes()))


def wav_bytes(samples: array) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(REC_RATE)
        w.writeframes(samples.tobytes())
    return buf.getvalue()


def frame_levels(samples: array, frame_ms: int = 20) -> list[float]:
    """Loudness (RMS) of each 20 ms frame."""
    n = REC_RATE * frame_ms // 1000
    levels = []
    for i in range(0, len(samples) - n + 1, n):
        frame = samples[i:i + n]
        levels.append((sum(s * s for s in frame) / n) ** 0.5)
    return levels


def reading_span(samples: array) -> tuple[float, float]:
    """Start and end of the reading in seconds, so silence before and after doesn't lower the score.

    Pauses inside the reading are kept: hesitation is part of fluency.
    """
    levels = frame_levels(samples)
    if not levels:
        return 0.0, 0.0
    floor = sorted(levels)[len(levels) // 10]  # the quietest tenth is room noise
    peak = max(levels)
    threshold = min(max(floor * 4, peak * 0.05), peak * 0.5)  # a steady signal still counts as reading
    loud = [i for i, level in enumerate(levels) if level > threshold]
    if not loud:
        return 0.0, 0.0
    return loud[0] * 0.02, (loud[-1] + 1) * 0.02


def split_for_prisma(samples: array, max_s: float = 28.0) -> list[array]:
    """Prisma REST takes up to 30 s per request: cut long readings at the quietest moment before 28 s."""
    pieces, limit = [], int(max_s * REC_RATE)
    while len(samples) > limit:
        levels = frame_levels(samples[:limit])
        search = levels[len(levels) // 2:]  # cut somewhere in the second half of the window
        cut_frame = len(levels) // 2 + min(range(len(search)), key=search.__getitem__)
        cut = (cut_frame + 1) * REC_RATE // 50
        pieces.append(samples[:cut])
        samples = samples[cut:]
    pieces.append(samples)
    return pieces


# ---------------------------------------------------------------------------
# Prisma: one transcript per child, with no passage context
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def transcribe(audio: bytes, language: str, previous_text: str = "") -> str:
    """Send one clip under 30 s. No keyterms or topic: context would nudge Prisma towards the passage and hide mistakes."""
    import requests

    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    data = {"model": STT_MODEL, "language_code": language, "format": "verbatim"}
    if previous_text:
        data["previous_text"] = previous_text  # only the child's own earlier words, when a reading is split
    for attempt in range(1, 4):
        response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                 files={"audio_file": ("reading.wav", audio, "audio/wav")}, data=data, timeout=(5, 60))  # 5 seconds to connect
        if response.status_code == 200:
            return response.json().get("transcript", "").strip()
        if response.status_code != 429 and response.status_code < 500:
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}")
        time.sleep(2 * attempt)  # rate limit or a temporary server error: wait and send it again
    raise ValueError(f"Prisma returned {response.status_code} on 3 tries. Try again in a minute.")


# ---------------------------------------------------------------------------
# Scoring: align what the child said with the passage, word by word
# ---------------------------------------------------------------------------

PUNCT_RE = re.compile(r"[।॥,.;:!?\"'“”‘’()\[\]{}…\-–—]")


def words(text: str) -> list[str]:
    """Passage or transcript to comparable words: no punctuation, nukta and chandrabindu folded.

    Folding keeps spelling choices (ज़/ज, हँस/हंस) from counting as reading mistakes.
    """
    text = unicodedata.normalize("NFC", TAG_RE.sub(" ", text))
    text = unicodedata.normalize("NFD", text).replace("़", "")  # nukta
    text = unicodedata.normalize("NFC", text).replace("ँ", "ं")  # chandrabindu -> anusvara
    return PUNCT_RE.sub(" ", text).casefold().split()  # casefold: "The" and "the" are the same word


def display_words(text: str) -> list[str]:
    """The passage's own spelling, one entry per word from words(), for the report and practice clips."""
    return PUNCT_RE.sub(" ", unicodedata.normalize("NFC", text)).split()


def spelling_key(word: str) -> str:
    """One key for the ways a word is spelled: गये/गए, पन्द्रह/पंद्रह, क्यूंकि/क्योंकि, चिठ्ठी/चिट्ठी, colour/color."""
    word = re.sub("[ः\u200c\u200d]", "", word)
    word = re.sub(r"[ङञणनम]्(?=[क-ह])", "ं", word)
    for old, new in (("ये", "ए"), ("यी", "ई"), ("क्यू", "क्यो"), ("ृ", "्रि"), ("ठ्ठ", "ट्ठ"), ("छ्छ", "च्छ"), ("ध्ध", "द्ध"), ("थ्थ", "त्थ")):
        word = word.replace(old, new)
    word = re.sub(r"(?<=[a-z]{3})our(?=s?$|ed$|ing$|ful$|ite)", "or", word)  # colour, not four
    return re.sub(r"(?<=[a-z]{3})is(?=(?:e[sd]?|ing)$)", "iz", word)  # realise, not wise


def same_but_vowel_length(a: str, b: str) -> bool:
    """पकौड़े / पकोड़े, ज़रूरत / ज़रुरत: only the long and short vowel signs differ."""
    short = str.maketrans("ीूैौॉईऊऐऔ", "िुेोाइउएओ")
    return spelling_key(a).translate(short) == spelling_key(b).translate(short)


def close_enough(a: str, b: str) -> bool:
    """Same word, spelled differently by the transcript (पकौड़े / पकोड़े).

    A long or short vowel sign is a spelling slip in a long word, but another word in a short one (पिता / पीता).
    The nasal dot is left out just as easily (बच्चों / बच्चो), but in a short word it matters (कहां / कहा)."""
    bare_a, bare_b, shorter = a.replace("ं", ""), b.replace("ं", ""), min(len(a), len(b))
    return (spelling_key(a) == spelling_key(b) or shorter >= 4 and spelling_key(bare_a) == spelling_key(bare_b)
            or shorter >= 5 and same_but_vowel_length(bare_a, bare_b))


def sounds_near(a: str, b: str) -> bool:
    """Another word that looks almost the same (बजाकर / बताकर): a misread, but the teacher should listen to it."""
    return same_but_vowel_length(a, b) or min(len(a), len(b)) >= 4 and SequenceMatcher(None, a, b).ratio() >= 0.8


def pair_cost(a: str, b: str) -> float:
    """0 for the same word, 0.4 for a spelling variant, just under 1 for a misread (similar words pair first)."""
    if a == b:
        return 0.0
    if close_enough(a, b):
        return 0.4
    return 1.0 - 0.1 * SequenceMatcher(None, a, b).ratio()


def align(passage: list[str], heard: list[str]) -> list[tuple[str, int | None, int | None]]:
    """Word-level edit distance. Returns (op, passage index, heard index); op is ok, close, sub, skip or extra.

    A word written as two (बजाकर / बजा कर), or two written as one, counts as read correctly.
    """
    n, m = len(passage), len(heard)
    cost = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        cost[i][0] = i
    for j in range(m + 1):
        cost[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            match = pair_cost(passage[i - 1], heard[j - 1])
            cost[i][j] = min(cost[i - 1][j - 1] + match, cost[i - 1][j] + 1, cost[i][j - 1] + 1)
            if j > 1 and passage[i - 1] == heard[j - 2] + heard[j - 1]:
                cost[i][j] = min(cost[i][j], cost[i - 1][j - 2])
            if i > 1 and passage[i - 2] + passage[i - 1] == heard[j - 1]:
                cost[i][j] = min(cost[i][j], cost[i - 2][j - 1])
    ops, i, j = [], n, m
    while i or j:
        if i and j > 1 and passage[i - 1] == heard[j - 2] + heard[j - 1] and cost[i][j] == cost[i - 1][j - 2]:
            ops.append(("ok", i - 1, j - 2))
            i, j = i - 1, j - 2
            continue
        if i > 1 and j and passage[i - 2] + passage[i - 1] == heard[j - 1] and cost[i][j] == cost[i - 2][j - 1]:
            ops += [("ok", i - 1, j - 1), ("ok", i - 2, j - 1)]
            i, j = i - 2, j - 1
            continue
        if i and j:
            match = pair_cost(passage[i - 1], heard[j - 1])
            if cost[i][j] == cost[i - 1][j - 1] + match:
                ops.append(("ok" if match == 0 else "close" if match == 0.4 else "sub", i - 1, j - 1))
                i, j = i - 1, j - 1
                continue
        if i and cost[i][j] == cost[i - 1][j] + 1:
            ops.append(("skip", i - 1, None))
            i -= 1
        else:
            ops.append(("extra", None, j - 1))
            j -= 1
    ops.reverse()
    # Words after the last one the child read were not reached (a timed probe stopped them); they are not skips.
    last_read = max((k for k, op in enumerate(ops) if op[0] in ("ok", "close", "sub")), default=-1)
    return [("unread", p, h) if k > last_read and op == "skip" else (op, p, h) for k, (op, p, h) in enumerate(ops)]


def score(passage_words: list[str], heard: list[str], ops: list, seconds: float, target: float) -> dict:
    count = {op: sum(1 for o in ops if o[0] == op) for op in ("ok", "close", "sub", "skip", "extra", "unread")}
    correct = count["ok"] + count["close"]
    attempted = len(passage_words) - count["unread"]
    wcpm = round(correct / (seconds / 60)) if seconds > 0 else 0
    missed = []  # misread words first (the child saw them and got them wrong), then skipped ones
    for wanted in ("sub", "skip"):
        for op, p, _ in ops:
            if op == wanted and passage_words[p] not in missed:
                missed.append(passage_words[p])
    band = "on track" if wcpm >= target else "nearly there" if wcpm >= 0.75 * target else "needs support"
    return {
        "words_in_passage": len(passage_words), "words_attempted": attempted, "correct": correct,
        "skipped": count["skip"], "substituted": count["sub"], "extra": count["extra"],
        "not_reached": count["unread"], "spelling_variants": count["close"],
        "reading_seconds": round(seconds, 1), "wcpm": wcpm,
        "accuracy_pct": round(100 * correct / attempted) if attempted else 0, "band": band,
        "missed_words": missed,
        # check: the two words are nearly the same, so it may be the transcript's mistake and not the child's
        "substitutions": [{"expected": passage_words[p], "heard": heard[q],
                           "check": sounds_near(words(passage_words[p])[0], words(heard[q])[0])}
                          for op, p, q in ops if op == "sub"],
        "skipped_words": [passage_words[p] for op, p, _ in ops if op == "skip"],
    }


# ---------------------------------------------------------------------------
# Timbre: the model reading and one practice clip per child
# ---------------------------------------------------------------------------

def model_reading_text(passage: dict) -> str:
    return f"{passage['title']}। <pauses> <slow> {passage['text']}"


PRACTICE_LINES = {  # what the teacher's voice says in each child's practice clip
    "hi-IN": {"praise": "<excited> शाबाश {name}! तुमने पूरी कहानी सही पढ़ी।",
              "retry": "{name}, ये शब्द मेरे साथ फिर से पढ़ो। <slow> {words}। <pauses> बहुत अच्छे!"},
    "en-IN": {"praise": "<excited> Well done, {name}! You read the whole story correctly.",
              "retry": "{name}, let's read these words again together. <slow> {words}. <pauses> Very good!"},
}


def practice_text(name: str, missed: list[str], language: str, custom: dict | None = None,
                  unread: list[str] | None = None) -> str:
    """Praise if the whole story was read without a mistake. Otherwise words to practise, read slowly: the longer
    missed words, or the short ones (से, में) if only those were missed, or the next words if the child stopped early.

    The sentences come from "practice_lines" in class.json if set, otherwise PRACTICE_LINES for the language.
    """
    lines = custom or PRACTICE_LINES.get(language)
    if not lines:
        raise ValueError(f"No practice sentences for {language}. Add \"practice_lines\" to class.json "
                         "(see the README), or run with --no-audio.")
    missed = [w for w in missed if len(w) > 3] or missed or unread
    if not missed:
        return lines["praise"].format(name=name)
    return lines["retry"].format(name=name, words=", ".join(missed[:6]))


def render_if_changed(client: TimbreClient, manifest: dict, key: str, text: str, path: Path,
                      voice: str, language: str) -> int:
    """Render only new or changed text, so re-running a report doesn't pay twice."""
    entry = {"text": text, "voice": voice, "language": language}  # a new voice needs a new clip too
    if manifest.get(key) == entry and path.exists():
        return 0
    client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=path)
    manifest[key] = entry
    return len(text)


# ---------------------------------------------------------------------------
# Report: CSV for the register, HTML for the teacher, JSON for an app
# ---------------------------------------------------------------------------

def marked_passage(passage_words: list[str], heard: list[str], ops: list) -> list[dict]:
    """The passage word by word, each with what happened to it, for the HTML report to colour."""
    return [{"word": passage_words[p] if p is not None else heard[q], "op": op,
             "heard": heard[q] if op == "sub" else None,
             "check": op == "sub" and sounds_near(words(passage_words[p])[0], words(heard[q])[0])} for op, p, q in ops]


def near_misses(result: dict) -> str:
    """'बजाकर > बताकर': misreads so close that the teacher should listen before trusting them."""
    return ", ".join(f"{s['expected']} > {s['heard']}" for s in result["substitutions"] if s["check"])


def write_report(cls: dict, rows: list[dict], out: Path) -> None:
    fields = ["student_id", "name", "wcpm", "accuracy_pct", "band", "correct", "words_attempted", "skipped",
              "substituted", "extra", "not_reached", "reading_seconds", "missed_words", "listen_again"]
    with open(out / "report.csv", "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel shows Hindi
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "missed_words": " ".join(row["missed_words"]), "listen_again": near_misses(row)})
    results = {k: cls.get(k) for k in ("school", "class", "target_wcpm")} | {"passage": cls["passage"], "students": rows}
    data = json.dumps(results, ensure_ascii=False, indent=2)
    (out / "results.json").write_text(data + "\n", encoding="utf-8")
    # The page draws itself from the same data, so the report and results.json never disagree.
    template = (HERE / "report_template.html").read_text(encoding="utf-8")
    safe = data.replace("</", "<\\/")  # nothing in a name or transcript can close the script block
    (out / "report.html").write_text(template.replace("/*RESULTS*/null", safe), encoding="utf-8")


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def make_sample(cls_path: Path, script_path: Path, noise_db: float, only: list[str], out_dir: Path | None) -> None:
    cls = load_class(cls_path)
    readings = json.loads(script_path.read_text(encoding="utf-8"))["readings"]
    for item in readings.values():
        check_tags(item["text"])
        if item["voice"] not in VOICES:
            raise ValueError(f"'{item['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
        if item["speed"] not in SPEEDS:
            raise ValueError(f"Speed {item['speed']} is not supported. Use {', '.join(map(str, SPEEDS))}.")
    client, billable = TimbreClient(), 0
    rng, sigma = random.Random(50), 32768 * 10 ** (noise_db / 20)
    students = [s for s in cls["students"] if not only or s["id"] in only]
    for student in students:
        item = readings[student["id"]]
        audio = client.synthesize(item["text"], voice=item["voice"], model=MODEL, language=cls["language"],
                                  speed=item["speed"], audio_config=REC_AUDIO)
        billable += len(item["text"])
        with wave.open(io.BytesIO(audio)) as w:
            clip = array("h", w.readframes(w.getnframes()))
        # A second of classroom quiet before the child starts and after they stop, plus light background noise.
        clip = array("h", bytes(REC_RATE * 2)) + clip + array("h", bytes(int(0.8 * REC_RATE) * 2))
        noisy = array("h", (max(-32768, min(32767, s + int(rng.gauss(0, sigma)))) for s in clip))
        path = Path(student["recording"])
        path = out_dir / path.name if out_dir else path if path.is_absolute() else cls_path.parent / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(wav_bytes(noisy))
        print(f"  {student['id']}  {student['name']:<8} {len(noisy) / REC_RATE:5.1f}s  {item['planted']}")
    print(f"Saved {len(students)} sample readings. Billable characters: {billable}")


def assess(cls_path: Path, out: Path, speak: bool, reuse: bool) -> None:
    cls = load_class(cls_path)
    passage_words = words(cls["passage"]["text"])  # compared with the transcript
    shown = display_words(cls["passage"]["text"])  # the same words as printed in the book
    if len(shown) != len(passage_words):
        raise ValueError("Could not split the passage into words consistently; remove unusual symbols from it.")
    language, target = cls["language"], cls["target_wcpm"]
    model_text = model_reading_text(cls["passage"])
    practice = {}  # filled after scoring; tags checked before any Timbre request
    if speak:  # check the practice sentences exist now, before any paid Prisma request
        practice_text("", [], language, cls.get("practice_lines"))
    recordings = {}
    for student in cls["students"]:  # every file is opened before the first paid request
        rec_path = Path(student["recording"])
        rec_path = rec_path if rec_path.is_absolute() else cls_path.parent / rec_path
        read_recording(rec_path)
        recordings[student["id"]] = rec_path
    out.mkdir(parents=True, exist_ok=True)
    cache_path = out / "transcripts.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if reuse and cache_path.exists() else {}

    if speak or any(student["id"] not in cache for student in cls["students"]):
        TimbreClient()  # a missing or mistyped key is reported here, before anything is sent
    print(f"Passage '{cls['passage']['title']}': {len(passage_words)} words. Listening with {STT_MODEL}:")
    rows, prisma_seconds = [], 0.0
    for student in cls["students"]:
        rec_path = recordings[student["id"]]
        samples = read_recording(rec_path)
        start, end = reading_span(samples)
        if student["id"] in cache:
            transcript = cache[student["id"]]
        else:
            texts = []
            for piece in split_for_prisma(samples):
                texts.append(transcribe(wav_bytes(piece), language, previous_text=" ".join(texts)[-1500:]))
                prisma_seconds += len(piece) / REC_RATE
            transcript = cache[student["id"]] = " ".join(t for t in texts if t)
        heard, heard_shown = words(transcript), display_words(TAG_RE.sub(" ", transcript))
        if len(heard_shown) != len(heard):
            heard_shown = heard  # an unusual symbol split differently: show the folded spelling instead
        ops = align(passage_words, heard)
        result = score(shown, heard_shown, ops, end - start, target)
        if speak:
            practice[student["id"]] = practice_text(student["name"], result["missed_words"], language,
                                                    cls.get("practice_lines"),
                                                    [shown[p] for op, p, _ in ops if op == "unread"])
        rows.append({"student_id": student["id"], "name": student["name"], **result, "transcript": transcript,
                     "words": marked_passage(shown, heard_shown, ops),
                     "recording_rel": os.path.relpath(rec_path, out), "practice_rel": f"practice/{student['id']}.wav"})
        print(f"  {student['id']}  {student['name']:<8} {result['reading_seconds']:5.1f}s  WCPM {result['wcpm']:>3}  "
              f"correct {result['correct']}/{result['words_attempted']}  skipped {result['skipped']}  "
              f"misread {result['substituted']}  extra {result['extra']}  {result['band']}")
        print(f"      heard: {transcript}")
        if near_misses(result):
            print(f"      listen again, nearly the same word: {near_misses(result)}")
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    billable = 0
    if speak:
        for text in [model_text, *practice.values()]:
            check_tags(text)
        client = TimbreClient(timeout=(5, 60))
        manifest_path = out / "audio_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
        billable += render_if_changed(client, manifest, "model_reading", model_text, out / "model_reading.wav",
                                      cls["teacher_voice"], language)
        for sid, text in practice.items():
            billable += render_if_changed(client, manifest, sid, text, out / "practice" / f"{sid}.wav",
                                          cls["teacher_voice"], language)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Model reading and {len(practice)} practice clips in {out} ({cls['teacher_voice']}).")
    write_report(cls, rows, out)
    print(f"Saved report.html, report.csv and results.json to {out}. "
          f"Prisma audio: {prisma_seconds:.1f} s. Billable characters: {billable}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sample = sub.add_parser("make-sample", help="voice sample children's readings with Timbre 3")
    sample.add_argument("--class-file", type=Path, default=HERE / "class.json")
    sample.add_argument("--script", type=Path, default=HERE / "sample_script.json")
    sample.add_argument("--noise-db", type=float, default=-48, help="background noise level (dBFS)")
    sample.add_argument("--students", nargs="*", default=[], help="only these student ids (default: all)")
    sample.add_argument("--out-dir", type=Path, help="save here instead of the paths in the class file")
    check = sub.add_parser("assess", help="score every child's recording and write the report")
    check.add_argument("--class-file", type=Path, default=HERE / "class.json")
    check.add_argument("--out", type=Path, default=HERE / "out")
    check.add_argument("--no-audio", action="store_true", help="skip the model reading and practice clips")
    check.add_argument("--reuse-transcripts", action="store_true",
                       help="score again from out/transcripts.json without sending audio to Prisma")
    args = parser.parse_args()
    if args.command == "make-sample":
        make_sample(args.class_file, args.script, args.noise_db, args.students, args.out_dir)
    else:
        assess(args.class_file, args.out, speak=not args.no_audio, reuse=args.reuse_transcripts)


if __name__ == "__main__":
    run(main)
```

</details>
