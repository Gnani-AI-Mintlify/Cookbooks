# Voice tutor for viva practice

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Give students a patient examiner to practise their spoken exams (vivas) with, marked against the teacher's own marking scheme.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 63 seconds: the examiner asks about the meter bridge, the student misses one point and hears "2 of 3" with that point as a hint, then gives a wrong reason for the potentiometer and hears "0 of 2" and the model answer, read slowly.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹1.78 for the first practice with the sample answers. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. No coding, but you write a marking scheme in a settings file. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी), with English textbook words like "Wheatstone bridge". See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | Nothing for the first run. To practise with your own answers later: a microphone (a phone or a laptop's built-in one is enough). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Practise with a microphone](#practise-with-a-microphone)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

Students preparing for board practicals, university vivas or nursing orals rarely get a teacher's time to rehearse. This program plays the examiner.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| **A question set with a rubric** ([viva.json](viva.json)) | A **rubric** is a marking scheme: for each question, the points a good answer must make and how many marks each is worth. The teacher writes or approves it. | "Works on the principle of the Wheatstone bridge", 1 mark |
| **One recorded answer per question** | The student's spoken answer, saved as a sound file. Three sample answers are included, so you don't need to record anything for the first run. | `q2_meter_bridge.wav` |

**For each question, it:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1. **Asks** | Reads the question aloud in the examiner's voice. | **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech) |
| 2. **Listens** | Writes down what the student said. It keeps English textbook words like "Wheatstone bridge" in English, the way students mix them into Hindi. | **Prisma**, Gnani's speech-to-text service (it turns speech into written text) |
| 3. **Marks** | Checks the answer point by point against the rubric. For every point it gives, Evon must quote the student's own words that earn it, and the program checks those words really are in the answer. If they're not, the point doesn't count. | **Evon**, Gnani's AI writing model |
| 4. **Gives feedback** | Adds up the marks (the program does this, not Evon) and speaks the result. A student who missed a point hears the teacher's hint for it. A student who got less than half hears the model answer, read slowly. | **Timbre 3** |

**You get:**

| You get | What it is |
|---|---|
| **Spoken questions and feedback** | One sound file per question and per piece of feedback. |
| **A report** (`report.md`) | A mark for every rubric point, with the student's own words as evidence. |
| **The whole practice** (`session.wav`) | One recording of every question, answer and piece of feedback, in order. |

Everything the student hears comes from sentences the teacher approved: the hints and the model answer. Evon only decides which points were made.

## Why is the sample in Hindi?

**Why Hindi?** Many Indian students sit their practical vivas in Hindi, and they answer the way they learnt: in Hindi, with the English terms from their textbook ("potential difference", "Wheatstone bridge"). Timbre 3 and Prisma are built for Indian languages, so the sample is a Class 12 physics viva asked and answered that way.

**Why Hindi script and not English letters?** The examiner reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("doosra sawaal") can be read in more than one way, so the voice may guess wrong.

There are two kinds of text in this cookbook:

- **What you write** in [viva.json](viva.json): the questions, the model answers, the hints and the examiner's sentences. These are read aloud.
- **What the student says.** Prisma writes it down in `codemix` style: Hindi words in Hindi script, English words in English letters. You don't need to do anything for this.

**What you can write, and what to expect:**

| What you write | Example | Set `language` in [viva.json](viva.json) to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `"ask": "दूसरा सवाल। मीटर ब्रिज किस सिद्धांत पर काम करता है?"` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **Hindi with a short English term** | `"ask": "... सेल का emf नापने के लिए ..."` | `hi-IN` | Works. The sample's third question keeps `emf` in English letters. Longer English words are written in Hindi script in the sample (मीटर ब्रिज, पोटेंशियोमीटर), so the whole line is read in one smooth voice. |
| **English** | `"ask": "Second question. What principle does a meter bridge work on?"` | `en-IN` (Indian English) | **Not tested.** The program tells Evon the answer is in Indian English, so it marks it that way. Check the marking carefully on a few answers first. |
| **Hindi, typed in English letters** ("Hinglish" typing) | `"ask": "Doosra sawaal. Meter bridge kis siddhant par kaam karta hai?"` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the line in Hindi script instead (tip below). |

**The rubric `point` is always written in English**, in all of these cases. It is what Evon reads to decide whether the point was made. The student never hears it. They hear the `hint`, which you write in the student's language.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `doosra` in English letters and it turns into `दूसरा` as you go. Paste the result into [viva.json](viva.json).

Other Indian languages, such as Tamil (`ta-IN`), Bengali (`bn-IN`) or Marathi (`mr-IN`), are written the same way: in that language's own script, with the matching code in `language`. These have **not been tested** with this cookbook, so try one question first.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [viva_tutor.py](viva_tutor.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [viva.json](viva.json) | **The viva:** the questions, the model answers, the rubric with a spoken hint for each point, the examiner's voice, the student's name, the pass mark and the sentences the examiner says. The sample is a Class 12 physics practical viva. | Yes, for your own subject ([how](#write-your-own-questions-and-rubric)) |
| [sample_answers.json](sample_answers.json) | What the pretend student says for each question. Only used to make the sample recordings. | No |
| `sample_answers/` | **The sample student's recorded answers**, one per question (`q1_ohms_law.wav` and so on). The student is a Timbre 3 voice, not a real student. | No. Use your own recordings instead ([how](#practise-with-a-microphone)) |
| [sample_judgements.json](sample_judgements.json) | How Evon marked the sample answers on a real run, saved so you can replay it for free. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The report, the questions, the feedback and the whole practice recording are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key, with LLM access

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

Your key needs **LLM access**, so it can use Evon. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The free test in [Step 4](#step-4-test-it-for-free) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`29-viva-voice-tutor`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Later: a microphone

To practise with real answers, you need a way to record them: a phone, or a laptop's built-in microphone, is enough. See [Practise with a microphone](#practise-with-a-microphone). **You don't need one for the first run.**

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

No quotes and no spaces. The file also has two lines for Evon, `LLM_BASE_URL` and `LLM_MODEL`, already filled in. **Leave them as they are.** Evon uses the same Gnani key, so **leave `LLM_API_KEY` empty**. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

This runs the whole program against a pretend version of Gnani's services. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**4a. Test making the sample answers.** The test recordings go into `out/test_answers`, so the real ones in `sample_answers/` are not touched.

**Windows:**

```powershell
python dry_run.py viva_tutor.py make-sample --out out/test_answers
```

**Mac:**

```bash
python3 dry_run.py viva_tutor.py make-sample --out out/test_answers
```

**You should see** one line per answer, then a summary:

```text
  q1_ohms_law        18.2s  ओम के नियम के अनुसार, किसी conductor में बहने वाली current ...
  q2_meter_bridge    12.6s  सर, मीटर ब्रिज Wheatstone bridge के principle पर काम करता है। ...
  q3_potentiometer   13.0s  क्योंकि पोटेंशियोमीटर की wire बहुत लंबी होती है, ...
Saved 3 sample answers to out\test_answers. Billable characters: 503
[dry run] 3 request(s), 503 billable characters
```

(On a Mac the folder is shown as `out/test_answers`.)

**4b. Test the practice itself.** The `--no-llm` option means Evon isn't asked either: the program replays how Evon marked the sample on a real run, saved in [sample_judgements.json](sample_judgements.json).

**Windows:**

```powershell
python dry_run.py viva_tutor.py practise --answers out/test_answers --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py viva_tutor.py practise --answers out/test_answers --no-llm --out out/test
```

**You should see:**

```text
Class 12 Physics practical viva: 3 questions, 8 marks. Student: अनन्या. Examiner: Prakash.
  q1_ohms_law        question  5.0s  answer 18.2s
    heard: यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
    proportional  0/1  Not counted: the quoted words are not in the answer.
    condition     0/1  Not counted: the quoted words are not in the answer.
    formula       0/1  Not counted: the quoted words are not in the answer.
    -> 0/3  feedback 19.0s  अनन्या, इस सवाल में आपको 3 में से 0 अंक मिले। सही जवाब ध्यान से सुनिए। ...
  ...
Total 0/8 (0%): needs practice (pass mark 70%)
Saved report.md, report.json, evon_judgements.json and session.wav to out\test. Billable characters: 1067. Prisma audio: 43.8 s. Evon: 0 call(s), 0 tokens
[dry run] 10 request(s), 1067 billable characters
```

**The 0 out of 8 is expected.** In a test run, the pretend Prisma hears the same placeholder sentence for every answer (`यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।`, "this is a dry run sample transcript"). The student's words aren't in it, so the quote check rightly refuses every point. Because every answer then gets the full model answer as feedback, the test shows more characters than a real run. The audio files in `out/test` are just beeps.

> **Always keep `--no-llm` in a test run.** Without it, the test asks the real Evon, and Evon is billed.

### Step 5: Run a practice viva for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

The three sample answers are already recorded in `sample_answers/`, so you can go straight to the practice:

**Windows:**

```powershell
python viva_tutor.py practise
```

**Mac:**

```bash
python3 viva_tutor.py practise
```

This takes about 20 seconds and costs about ₹1.78. For each question **you should see** how long the question and answer were, what Prisma heard, one line per rubric point with the marks and the student's words that earned them (or Evon's note on why not), and the feedback spoken:

```text
Class 12 Physics practical viva: 3 questions, 8 marks. Student: अनन्या. Examiner: Prakash.
  q1_ohms_law        question  5.7s  answer 16.2s
    heard: ओम के नियम के अनुसार। किसी conductor में बहने वाली current उसके दोनों सिरों के बीच के potential difference के directly proportional होती है। अगर temperature... constant रहे, यानी V equal to IR, जहाँ R resistance है।
    proportional  1/1  "directly proportional"
    condition     1/1  "temperature constant"
    formula       1/1  "V equal to IR"
    -> 3/3  feedback  6.8s  अनन्या, इस सवाल में आपको 3 में से 3 अंक मिले। बहुत बढ़िया! आपने सारी ज़रूरी बातें कहीं।
  q2_meter_bridge    question  5.5s  answer 11.6s
    heard: सर, meter bridge wheatstone bridge के principle पर काम करता है। इससे हम unknown resistance निकालते हैं। उसमें एक meter लंबी wire होती है।
    principle     1/1  "meter bridge wheatstone bridge के principle पर काम करता है"
    null_point    0/1  Student does not mention galvanometer or null point
    use           1/1  "unknown resistance निकालते हैं"
    -> 2/3  feedback  9.5s  अनन्या, इस सवाल में आपको 3 में से 2 अंक मिले। अगली बार यह भी कहिए। संतुलन बिंदु पर गैल्वेनोमीटर में कोई विक्षेप नहीं होता।
  q3_potentiometer   question  6.0s  answer 11.0s
    heard: क्योंकि potentiometer की wire बहुत लंबी होती है, तो उसका resistance ज़्यादा होता है, इसलिए वो voltmeter से ज़्यादा accurate। reading देता है।
    no_current    0/1  Student mentions long wire and high resistance but does not state the null method or no current drawn.
    true_emf      0/1  Student does not mention measuring true emf or absence of internal resistance drop.
    -> 0/2  feedback 17.6s  अनन्या, इस सवाल में आपको 2 में से 0 अंक मिले। सही जवाब ध्यान से सुनिए। संतुलन बिंदु पर पोटेंशियोमीटर सेल से कोई धारा नहीं लेता। ...
Total 5/8 (62%): needs practice (pass mark 70%)
Saved report.md, report.json, evon_judgements.json and session.wav to out. Billable characters: 590. Prisma audio: 38.9 s. Evon: 3 call(s), 1522 tokens
```

This output is from a run where the question clips were already made, so the 231 characters for them are not in the 590. **On your first run you'll see 821.**

**How to read it:**

| Line | What it means |
|---|---|
| `heard:` | What Prisma wrote down from the student's answer. |
| `proportional  1/1  "directly proportional"` | The rubric point `proportional` earned 1 of 1 mark, and these are the student's words that earned it. |
| `null_point    0/1  Student does not mention ...` | No mark. Evon's one-line note says why. |
| `-> 2/3  feedback ...` | The mark for the question, and the feedback the student hears. |
| `Total 5/8 (62%)` | The total, compared with the pass mark in [viva.json](viva.json). |

Evon gave no credit for "the wire is long, so the resistance is high", the wrong answer the rubric warns about. Every quote it gave was found in the answer, so no answer needed a second Evon request. Its quote for `condition` was `temperature constant`, though Prisma heard `temperature... constant`. The quote check ignores punctuation, so that point counted.

### Step 6: Read the report and listen

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **session.wav** | The whole practice: each question, the student's answer and the feedback, in order, then the total. | Double-click to play. It should sound like [sample.mp3](sample.mp3). |
| **report.md** | The report for the student or teacher: for each question, what was heard, a table of marks with the student's words as evidence, and the feedback. If you edit it and run again, your version is kept under a dated name. | Any text editor. It looks best in VS Code (press **Ctrl + Shift + V**, or **Cmd + Shift + V** on a Mac, to see it formatted). |
| **report.json** | The same report as data, for an app. | Any text editor. |
| **questions** (folder) | The examiner asking each question, like `q1_ohms_law.wav`. | Double-click a file. |
| **feedback** (folder) | The spoken feedback for each answer, like `q1_ohms_law.wav`, and `total.wav`, the closing total. | Double-click a file. |
| **evon_judgements.json** | How Evon marked this run, in the same form as [sample_judgements.json](sample_judgements.json). | Any text editor. |
| **audio_manifest.json** | A note of the text and voice each question clip was made from, so unchanged questions are not paid for again. | You don't need to open it. |

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Make the sample answers again

You only need this if you change [sample_answers.json](sample_answers.json). It has Timbre 3 speak the pretend student's answers, and costs about ₹0.91 (503 characters). Save them to a new folder, so the answers that come with this cookbook in `sample_answers/` stay as they are.

**Where to type this:** the same terminal, line starting `(.venv)`.

**7a. Make the answers:**

**Windows:**

```powershell
python viva_tutor.py make-sample --out out/sample_answers
```

**Mac:**

```bash
python3 viva_tutor.py make-sample --out out/sample_answers
```

**You should see** one line per answer, like the test in [Step 4](#step-4-test-it-for-free), ending `Saved 3 sample answers to ... Billable characters: 503`.

If you leave out `--out`, the program stops before it sends anything and says `sample_answers is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**7b. Practise with the new answers:**

**Windows:**

```powershell
python viva_tutor.py practise --answers out/sample_answers
```

**Mac:**

```bash
python3 viva_tutor.py practise --answers out/sample_answers
```

The three answers are spoken the way students actually answer, in Hindi with the English terms from their textbook:

| Question | What the pretend student does |
|---|---|
| **Ohm's law** | A complete answer. |
| **Meter bridge** | The principle and the use, but not the null point. |
| **Potentiometer** | A wrong reason ("the wire is long, so its resistance is high"). |

### Step 8 (optional): Run it without Evon

To hear real feedback without paying for Evon, add `--no-llm`. Prisma and Timbre run for real, but Evon's marking is replayed from [sample_judgements.json](sample_judgements.json).

**Where to type this:** the same terminal, line starting `(.venv)`.

**Windows:**

```powershell
python viva_tutor.py practise --no-llm
```

**Mac:**

```bash
python3 viva_tutor.py practise --no-llm
```

This only makes sense for the three sample answers, because only they have saved marking.

## Make it your own

### Write your own questions and rubric

Open [viva.json](viva.json) in any text editor (Notepad, TextEdit, VS Code) and change it for your subject.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

The file has three parts: **the settings at the top**, **the examiner's sentences** (`say`) and **the questions** (`questions`).

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `subject` | The name of the viva. Shown in the report and told to Evon. | `"Class 12 Physics practical viva"` |
| `language` | The language of the questions and answers. `hi-IN` means Hindi. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) | `"hi-IN"` |
| `examiner_voice` | The voice that asks and gives feedback. One of [the 13 voices](#the-13-voices), spelled exactly. | `"Prakash"` |
| `student_name` | Spoken in the feedback, so write it the way it should be said. | `"अनन्या"` |
| `pass_percent` | The pass mark, in percent, as a number with no quotes. At or above it, the closing clip says the student is ready. | `70` |
| `topic` | Optional. One line about the subject, to help Prisma hear it. | `"Class 12 physics practical viva: ..."` |
| `keyterms` | Optional. The subject's technical words, so Prisma hears them correctly. | `["Ohm's law", "Wheatstone bridge", "emf"]` |

#### The examiner's sentences (`say`)

All seven are needed. Words in curly brackets, like `{name}`, are filled in by the program. **Keep them exactly as written**, and use only the ones listed for each sentence.

| Sentence | When it is said | Filled in for you | Sample |
|---|---|---|---|
| `score` | Before every piece of feedback: the mark for one question. | `{name}` the student, `{marks}` out of, `{got}` marks earned | `{name}, इस सवाल में आपको {marks} में से {got} अंक मिले।` |
| `full` | After full marks. | nothing | `<excited> बहुत बढ़िया! आपने सारी ज़रूरी बातें कहीं।` |
| `missed` | After half marks or more: before the hints for missed points. | `{hints}` the teacher's hints | `<pauses> अगली बार यह भी कहिए। <slow> {hints}` |
| `model` | After less than half: before the model answer. | `{answer}` the model answer | `<pauses> सही जवाब ध्यान से सुनिए। <slow> {answer}` |
| `total` | At the very end. | `{total}` out of, `{got}` marks earned, `{verdict}` the `pass` or `practise` sentence | `आज के अभ्यास में आपको {total} में से {got} अंक मिले। {verdict}` |
| `pass` | The verdict when the student reached `pass_percent`. | nothing | `वाइवा के लिए आप तैयार हैं।` |
| `practise` | The verdict when they didn't. | nothing | `<pauses> छूटे हुए बिंदु एक बार और दोहराइए, फिर से अभ्यास करेंगे।` |

You can add audio tags like `<slow>` and `<pauses>` ([the full list](#add-feelings-with-audio-tags)).

#### Each question

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the question. | Every question needs a different one. Letters, numbers and `_`, no spaces. The student's answer must be saved as `ID.wav`, like `q2_meter_bridge.wav`. |
| `ask` | What the examiner says. | In the student's language. |
| `model_answer` | The correct answer. Read slowly to a student who scored less than half. | In the student's language. |
| `rubric` | The list of points that earn marks. | At least one point. |
| `rubric` > `id` | A short name for the point. | Every point in one question needs a different one. |
| `rubric` > `marks` | How many marks the point is worth. | A whole number, 1 or more, with no quotes. |
| `rubric` > `point` | The idea Evon looks for. | **In English**, as one idea a student either states or doesn't. |
| `rubric` > `hint` | What the student hears if they miss this point. | In the student's language. |

The program refuses to start if a sentence, a hint or a voice is missing or wrong, so **nothing is paid for until the file is complete**.

#### Example: one question, explained

Here is the second sample question. The left side is exactly what's in [viva.json](viva.json) (with long lines shortened by `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{                                                   -> one question starts
  "id": "q2_meter_bridge",                          -> its name; the answer file is q2_meter_bridge.wav
  "ask": "दूसरा सवाल। मीटर ब्रिज किस सिद्धांत पर ...",      -> what the examiner says
  "model_answer": "मीटर ब्रिज व्हीटस्टोन ब्रिज के ...",       -> read slowly if the student gets under half
  "rubric": [                                       -> the points that earn marks
    {"id": "principle", "marks": 1,                 -> point 1, worth 1 mark
     "point": "Works on the principle of the Wheatstone bridge",   -> what Evon looks for (English)
     "hint": "यह व्हीटस्टोन ब्रिज के सिद्धांत पर काम करता है।"},       -> heard if this point is missed
    {"id": "null_point", "marks": 1, "point": "...", "hint": "..."},   -> point 2
    {"id": "use", "marks": 1, "point": "...", "hint": "..."}           -> point 3 (no comma after the last one)
  ]
}                                                   -> put a comma here if another question follows
```

#### A blank template to start from

Copy this into [viva.json](viva.json) (replacing everything), then replace each part in capitals. This one has one question with two points. To add a question, copy the block from `{"id": "q1_..."` to its closing `}`, put a comma after the previous one, and give it a new `id`.

```json
{
  "subject": "YOUR SUBJECT, FOR EXAMPLE Class 11 Chemistry viva",
  "language": "hi-IN",
  "examiner_voice": "Prakash",
  "student_name": "STUDENT NAME, IN HINDI SCRIPT",
  "pass_percent": 70,
  "topic": "ONE LINE ABOUT THE SUBJECT",
  "keyterms": ["TECHNICAL WORD 1", "TECHNICAL WORD 2"],
  "say": {
    "score": "{name}, इस सवाल में आपको {marks} में से {got} अंक मिले।",
    "full": "<excited> बहुत बढ़िया! आपने सारी ज़रूरी बातें कहीं।",
    "missed": "<pauses> अगली बार यह भी कहिए। <slow> {hints}",
    "model": "<pauses> सही जवाब ध्यान से सुनिए। <slow> {answer}",
    "total": "आज के अभ्यास में आपको {total} में से {got} अंक मिले। {verdict}",
    "pass": "वाइवा के लिए आप तैयार हैं।",
    "practise": "<pauses> छूटे हुए बिंदु एक बार और दोहराइए, फिर से अभ्यास करेंगे।"
  },
  "questions": [
    {
      "id": "q1_first_topic",
      "ask": "THE QUESTION, IN HINDI SCRIPT",
      "model_answer": "THE CORRECT ANSWER, IN HINDI SCRIPT",
      "rubric": [
        {"id": "first_point", "marks": 1, "point": "THE FIRST IDEA, IN ENGLISH", "hint": "THE HINT FOR IT, IN HINDI SCRIPT"},
        {"id": "second_point", "marks": 1, "point": "THE SECOND IDEA, IN ENGLISH", "hint": "THE HINT FOR IT, IN HINDI SCRIPT"}
      ]
    }
  ]
}
```

**Keep the punctuation exactly like the example:** quotes around every piece of text, a comma between items, no comma after the last item in a list, and numbers (`marks`, `pass_percent`) without quotes. If you break this, the program stops with a message like `Expecting ',' delimiter: line 12 column 5`, which tells you the line to look at.

#### Check your file for free

You need one recording per question first ([how](#practise-with-a-microphone)). Then, with your recordings in a folder called `my_answers` in this folder, run:

**Windows:**

```powershell
python dry_run.py viva_tutor.py practise --answers my_answers --no-llm --out out/test_mine
```

**Mac:**

```bash
python3 dry_run.py viva_tutor.py practise --answers my_answers --no-llm --out out/test_mine
```

This checks every voice, sentence, tag and rubric point in [viva.json](viva.json), and that every recording is there, without sending anything. **If your questions have new ids**, it then stops with `sample_judgements.json has no marking for ...`. That message means **your file passed every check**: the saved marking only covers the three sample questions. Any other error tells you what to fix ([If something goes wrong](#if-something-goes-wrong)).

To run it for real, see [Practise with a microphone](#practise-with-a-microphone).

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own lines before you pick one.

### Add feelings with audio tags

Put a tag in angle brackets where the voice should change, like `<slow> {hints}` in the `missed` sentence. The effect lasts until the next tag or the end of the text.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<paus>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Tips for marking spoken answers with a rubric

- **Make Evon quote the student.** Asking only whether a point was covered invites generous marking. A quote the program can check turns "I think they said it" into evidence a teacher can read in `report.md`.
- **One idea per rubric point.** "Principle, null point and use" as one 3-mark point gets vague marks. Three 1-mark points give clear ones, and a specific hint for each miss.
- **Name the common wrong answer in the point.** Students often say a potentiometer is better "because it has a high resistance". Saying in the rubric that this does not count makes the marking firm. The sample's potentiometer point adds "A long wire or a high resistance alone does not earn this point".
- **Give Prisma the subject's terms.** With `keyterms` and mixed-language transcripts, `Wheatstone bridge` and `potential difference` came through intact, in the student's own words.
- **Speak hints, not Evon's words.** The student hears only the teacher's approved hints and model answer. A model's explanation can be fluent and slightly wrong, which is the last thing a student should memorise the night before a viva.

### Change the sample student

[sample_answers.json](sample_answers.json) says what the pretend student says. It is only used by `make-sample` ([Step 7](#step-7-optional-make-the-sample-answers-again)).

| Field | What it means |
|---|---|
| `voice` | The pretend student's voice, one of [the 13 voices](#the-13-voices). The sample uses `Riyaa`. |
| `answers` | One line per question: the question `id` on the left, what the student says on the right. **Every question in [viva.json](viva.json) needs an answer here**, or `make-sample` stops. Tags are allowed. |
| `_note` | A note to yourself. Ignored. |

```text
{
  "voice": "Riyaa",                                        -> the student's voice
  "answers": {
    "q1_ohms_law": "ओम के नियम के अनुसार, ...",               -> answer to question q1_ohms_law
    "q2_meter_bridge": "सर, मीटर ब्रिज ... <pauses> ...",       -> a tag makes the student pause
    "q3_potentiometer": "<sigh> क्योंकि ..."                  -> no comma after the last answer
  }
}
```

(The right side after `->` is an explanation, not part of the file.)

## Practise with a microphone

**1. Hear the question.** After one run, the examiner's questions are in `out/questions/`, like `q1_ohms_law.wav`. Play one to the student.

**2. Record the answer** until about two seconds of silence. A phone's voice recorder app is fine. Keep each answer **under 30 seconds**, the limit for one Prisma request. Viva answers are short.

**3. Save it with the right name and format:**

| Rule | Example |
|---|---|
| **Named after the question `id`**, ending `.wav` | `q1_ohms_law.wav` |
| **One file for every question** in [viva.json](viva.json) | `q1_ohms_law.wav`, `q2_meter_bridge.wav`, `q3_potentiometer.wav` |
| **16-bit mono WAV** | Convert with ffmpeg (below) |
| **24,000 Hz** if you want the answer in `session.wav` | Answers at any other rate are still marked, but left out of the whole-practice recording. |
| **All in one folder** inside this folder | `my_answers/` |

A phone usually records `.m4a`, not `.wav`. The free tool [ffmpeg](https://ffmpeg.org/download.html) converts it. Install ffmpeg, then run (the same command on Windows and Mac, in the folder where the recording is):

```bash
ffmpeg -i answer.m4a -ac 1 -ar 24000 q1_ohms_law.wav
```

**4. Run the practice** with your folder. **Where to type this:** the same terminal, line starting `(.venv)`.

**Windows:**

```powershell
python viva_tutor.py practise --answers my_answers
```

**Mac:**

```bash
python3 viva_tutor.py practise --answers my_answers
```

To check everything for free first, see [Check your file for free](#check-your-file-for-free).

**More ideas:**

- A phone or browser app can upload each answer and play back `feedback/QUESTION_ID.wav` the same way.
- Add more questions by adding them to [viva.json](viva.json). Only new or changed questions are made into audio again.
- For a longer answer, split it at a pause into pieces under 30 seconds.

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
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. Or use `--no-llm` for the sample answers ([Step 8](#step-8-optional-run-it-without-evon)). |
| `Error: ...q1_ohms_law.wav is missing. Record it, or run make-sample first.` | A question has no recorded answer in the answers folder. | Add a recording named after the question id. See [Practise with a microphone](#practise-with-a-microphone). |
| `Error: q1_ohms_law.wav must be 16-bit mono WAV.` | A recording is stereo or in another WAV format. | Convert it with ffmpeg, as shown in [Practise with a microphone](#practise-with-a-microphone). |
| `Error: could not read a WAV file (...). Use a 16-bit PCM .wav file.` | A recording isn't a real WAV file, for example an MP3 or M4A renamed to `.wav`. | Convert it with ffmpeg, as shown in [Practise with a microphone](#practise-with-a-microphone). |
| `Error: sample_answers is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`, and the sample answers are already there. Nothing was sent or charged. | Add `--out out/sample_answers` ([Step 7](#step-7-optional-make-the-sample-answers-again)). To replace the sample on purpose, add `--force`. |
| `Error: q1_ohms_law.wav is 34 s; one request takes up to 30 s. Keep viva answers short, or split the answer at a pause.` | An answer is too long. | Record a shorter answer. |
| `Error: sample_judgements.json has no marking for q4_...` | You used `--no-llm` with a question that has no saved marking. In a free check of your own file, this means everything else passed ([Check your file for free](#check-your-file-for-free)). | For a real run, leave out `--no-llm`, so Evon marks it. |
| `Error: viva.json needs a 'pass_percent' field.` | A required field is missing from [viva.json](viva.json). | Add the field it names. See [The settings at the top](#the-settings-at-the-top). |
| `Error: viva.json has no full template in "say".` | One of the seven examiner sentences is missing. | Add it under `say` in [viva.json](viva.json). See [The examiner's sentences](#the-examiners-sentences-say). |
| `Error: Question q4_... needs a 'model_answer' field.` | A question is missing its `ask`, `model_answer` or `rubric`. | Add the field it names. See [Each question](#each-question). |
| `Error: q2_meter_bridge.use needs a 'point' (for marking) and a 'hint' (spoken when missed).` | A rubric point is missing its `point` or `hint`. | Add both. |
| `Error: q2_meter_bridge.use: marks must be a whole number of 1 or more.` | A rubric point's `marks` is 0, a fraction or text (for example `"1"` in quotes). | Use a whole number like `1` or `2`, with no quotes. |
| `Error: Question ids in viva.json must be unique.` or `Rubric point ids in ... must be unique.` | Two questions, or two points in one question, have the same `id`. | Give each a different `id`. |
| `Error: 'Prakas' is not a voice this cookbook uses. Choose one of: ...` | `examiner_voice`, or the voice in [sample_answers.json](sample_answers.json), is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: Missing field 'q4_...' in an input file.` (during `make-sample`) | A question in [viva.json](viva.json) has no answer in [sample_answers.json](sample_answers.json). | Add an answer for it, or record the answers yourself instead. |
| `Error: Missing field 'Name' in an input file.` (during `practise`) | A sentence in `say` has a word in curly brackets the program doesn't know, such as `{Name}` instead of `{name}`. | Use only the words listed in [The examiner's sentences](#the-examiners-sentences-say), spelled exactly. |
| `Error: Expecting ',' delimiter: line 12 column 5 ...` (or another `Expecting ...` message) | [viva.json](viva.json) or [sample_answers.json](sample_answers.json) has a punctuation mistake near that line: a missing comma or quote, or an extra comma after the last item. | Compare that line with the [blank template](#a-blank-template-to-start-from). |
| `Error: Unknown audio tag(s) [...]` | A tag in [viva.json](viva.json) or [sample_answers.json](sample_answers.json) is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The examiner reads Hindi words like English | The text is Hindi typed in English letters, or `language` doesn't match the text. | Write Hindi in Hindi script and check `language` in [viva.json](viva.json). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[viva.json<br/>questions + rubric] --> B[Timbre 3 asks<br/>cached per question]
  B --> C[student answers<br/>WAV]
  C --> D[Prisma codemix<br/>+ keyterms]
  D --> E[Evon: each rubric point<br/>covered? + quote]
  E --> F{quote in the<br/>transcript?}
  F -- yes --> G[marks added<br/>in code]
  F -- no: no mark --> G
  G --> H[feedback from templates<br/>and the teacher's hints]
  H --> I[Timbre 3 speaks]
  I --> J[report.md<br/>report.json<br/>session.wav]
```

Reading it left to right:

1. **viva.json** is the file you give it: the questions and the rubric.
2. **Timbre 3 asks.** The examiner's voice reads each question. Each question clip is made once and kept, so the next practice with the same questions and examiner voice costs nothing for them.
3. **Student answers.** One recording per question.
4. **Prisma, codemix, with keyterms.** Prisma writes down the answer, keeping English textbook words in English letters. The `keyterms` in `viva.json` help it hear the words that carry the marks.
5. **Evon: each rubric point covered, plus a quote.** Evon reads the question, the rubric, the model answer and what the student said. For each point it says whether it was made, quotes the words that earn it, and adds a one-line note.
6. **Quote in the transcript?** The program checks each quote really is in what the student said, allowing for punctuation and small spelling differences. If not, Evon is asked once more. After that, a point with no matching words doesn't count.
7. **Marks added in code.** The program adds up the marks itself.
8. **Feedback from templates and the teacher's hints.** Full marks get praise. Half or more get the hint for each missed point. Less than half gets the model answer.
9. **Timbre 3 speaks** the feedback, and a closing clip with the total.
10. **report.md, report.json, session.wav** are saved in `out/`.

## For developers: how the code works

Everything is in one file, [viva_tutor.py](viva_tutor.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake: Timbre requests get a beep as long as the text, Prisma requests get a fixed Hindi placeholder transcript. Runs `viva_tutor.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. Evon is not faked, so use `--no-llm`. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `load_viva()` | Reads `viva.json` and checks every voice, template and rubric point before anything is sent. |
| `render_if_changed()` | Makes a question clip only when its text is new or changed. |
| `transcribe()` | Sends one answer to Prisma in `codemix` format with the topic and key terms. |
| `JUDGE_PROMPT`, `SPOKEN`, `ask_evon()`, `judge_with_evon()` | Ask Evon for a JSON judgement of every rubric point, and ask once more if something needs fixing. `SPOKEN` tells Evon which language the answer is in, from `language` in viva.json. |
| `norm_words()`, `found_in()`, `problems_in()` | Check that each quote is really in the transcript, allowing small differences. |
| `mark()`, `feedback_text()` | Count the marks, and pick praise, hints or the model answer. |
| `write_report()` | Writes `report.json` and `report.md`. |
| `make_sample()`, `practise()`, `main()` | The two commands and the command-line options. |

### Write the questions and the rubric

`viva.json` is a Class 12 physics practical viva: Ohm's law, the meter bridge and the potentiometer, 8 marks in all. Each question has what the examiner says, a model answer and a rubric. Each rubric point has the marks, the idea Evon looks for, and a `hint` in Hindi that the student hears if they miss it.

Write each `point` in English, as one idea a student either states or doesn't. If a common wrong answer sounds close, say so in the point: the potentiometer rubric adds "A long wire or a high resistance alone does not earn this point". The file also holds the examiner's voice, the pass mark, the `say` templates, and a `topic` and `keyterms` for Prisma. The script refuses to start if a template, a hint or a voice is missing or wrong, so nothing is paid for until the file is complete.

### Make a test student with Timbre 3

`make-sample` voices three answers from `sample_answers.json` into `<out>/QUESTION_ID.wav` with the Riyaa voice (503 billable characters). The shipped `sample_answers/` is only replaced with `--force`. They are spoken the way students actually answer, in Hindi with the English terms from their textbook.

### Ask, and hear the answer

The examiner's question clips are rendered once and cached in `out/audio_manifest.json`, so the next practice with the same questions and examiner voice costs nothing for them. Each answer goes to Prisma in one REST request. `codemix` keeps English terms in Latin script, and `keyterms` from `viva.json` help with the words that carry the marks:

```python
form = {
    "model": STT_MODEL,
    "language_code": viva["language"],
    "format": "codemix",
    "topic": viva.get("topic", viva["subject"]),
    "keyterms": json.dumps(viva.get("keyterms", []), ensure_ascii=False),  # the subject's technical words
}
```

Prisma returned `Wheatstone bridge`, `potential difference` and `IR` in Latin script, and `मीटर ब्रिज` came back as `meter bridge`. An empty transcript is marked zero without an Evon call.

### Mark each point, with evidence

Evon gets the question, the rubric, the model answer and the transcript, and must reply with JSON: for every point, `covered`, a `quote` from the transcript, and a one-line `note`. Then the script checks each quote against the transcript, allowing for punctuation and small spelling differences:

```python
covered = j.get("covered") is True and found_in(quote, transcript)
if j.get("covered") is True and not covered:
    note = "Not counted: the quoted words are not in the answer."
```

- A point Evon gives with no matching words doesn't count. A model can be generous and say a point was made when it wasn't. A quote it has to copy from the answer is much harder to make up.
- If a point is missing or a quote isn't found, Evon is asked once more, with exactly what to fix. After that, the point counts as not made.
- `temperature: 0` and `reasoning_effort: "none"` keep the same answer getting the same marks. A practice tool that changes its mind each time loses students' trust.

### Speak the feedback

The marks are added in code. What the student hears depends on how they did:

- **Full marks:** the score and praise.
- **Half or more:** the score and the teacher's `hint` for each missed point, read with `<slow>`.
- **Less than half:** the score and the whole model answer, read slowly, so the student hears a correct answer once.

After the last question, a closing clip gives the total and either says the student is ready or asks them to go over the missed points again, using the pass mark in `viva.json`.

You get:

- `out/questions/` and `out/feedback/`: the examiner's clips, one per question, plus `feedback/total.wav`.
- `out/session.wav`: each question, the answer and the feedback, in order.
- `out/report.md` and `out/report.json`: the transcript, the marks, quotes and notes for every point, and what was said.
- `out/evon_judgements.json`: Evon's marking, which `--no-llm` replays for free.

### Commands and options

The program has two commands. Type the command name right after `viva_tutor.py`.

`make-sample`: voice the sample student's answers with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--viva` | `viva.json` | The questions and rubric |
| `--answers-script` | `sample_answers.json` | What the sample student says |
| `--out` | `sample_answers` | Where to save the recordings. If `sample_answers` is already there, the program stops instead of replacing it, so pass a new folder |
| `--force` | off | Replace the sample that comes with this cookbook |

`practise`: ask, hear, mark and give feedback for every question.

| Option | Default | Meaning |
|---|---|---|
| `--viva` | `viva.json` | The questions and rubric |
| `--answers` | `sample_answers` | Folder with `QUESTION_ID.wav` for every question (16-bit mono, up to 30 s each) |
| `--out` | `out` | Where to save everything |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` replays the marking saved in `--replay` instead of asking Evon (free) |
| `--replay` | `sample_judgements.json` | The saved marking used by `--no-llm` |

Defaults are found next to the script, so it runs from any folder.

## Privacy

Students' voices and marks are personal data, and many students are minors. Get consent from the student, or a parent where needed, before recording. Keep recordings and `out/` on the school's or the student's own device, and delete recordings once the practice is marked. Use this tool for practice, not for marks that count. The sample student is a Timbre 3 voice.

## Cost

You pay for three things in each practice:

- **Timbre 3: the questions, once, and the feedback, every time.** The three sample questions are 231 billable characters, kept after the first run. The feedback and closing clip were 590, about 150 per answer. A first run of the sample is 821 characters.
- **Prisma: the length of each answer.** The three sample answers were 38.9 s in all.
- **Evon: one request per answer,** plus one more only if a quote has to be fixed. The sample used 3 requests and 1,522 tokens (tokens are the small pieces of text an AI model is billed by), about 500 per answer.

The rates:

| Service | What it does here | Price |
|---|---|---|
| Timbre 3 (`timbre-v3.0`) | The examiner's voice | ₹18 per 10,000 characters (₹1.80 per 1,000) |
| Prisma (`prisma-v3.0`, REST) | Writing down the answers | ₹20 per hour of audio (about ₹0.33 a minute) |
| Evon (`evon-v3.5`) | Marking | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

At these rates, a first run of the sample is about ₹1.78: ₹1.48 Timbre, ₹0.22 Prisma and under ₹0.08 Evon. `make-sample` used 503 Timbre characters (₹0.91), once, and you don't need it to run the included samples.

[Step 4](#step-4-test-it-for-free) tells you the characters and seconds before you spend anything. Without `--no-llm`, a test run calls Evon for real, and Evon is billed.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 24 Nov 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, Python 3.14. The student is a Timbre 3 voice, not a real student.

## Next steps

Other Timbre cookbooks that build on this one:

- **Reading fluency assessment for schools**, to score children reading a passage aloud, word by word
- **Live lecture captions**, to caption the teacher's class as it happens
- **Hands-free data entry for field agents**, another question-and-spoken-answer loop, with typed and checked values

<details>
<summary><strong>Full script</strong> (the whole of viva_tutor.py, for reading on the web)</summary>

```python viva_tutor.py
"""Viva practice tutor: Timbre asks each question, Prisma hears the spoken answer, Evon marks it against a rubric, Timbre speaks feedback.

Make the sample answers once (Timbre 3 voices a student with one strong, one partial and one wrong answer):
    python3 viva_tutor.py make-sample

Run a practice viva: questions, transcripts, marks per rubric point, spoken feedback and a report:
    python3 viva_tutor.py practise --out out
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import time
import unicodedata
import wave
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

RATE = 24000  # questions, answers and feedback share one rate, so a practice session joins into one file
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


SAYINGS = ("score", "full", "missed", "model", "total", "pass", "practise")


def load_viva(path: Path) -> dict:
    """Read the viva file and check every voice, template and rubric before anything is sent."""
    viva = json.loads(path.read_text(encoding="utf-8"))
    for key in ("subject", "language", "examiner_voice", "student_name", "pass_percent", "say", "questions"):
        if key not in viva:
            raise ValueError(f"{path.name} needs a {key!r} field.")
    if viva["examiner_voice"] not in VOICES:
        raise ValueError(f"'{viva['examiner_voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    missing = [s for s in SAYINGS if not viva["say"].get(s, "").strip()]
    if missing:  # a student must never get silence because one template is missing
        raise ValueError(f"{path.name} has no {', '.join(missing)} template in \"say\".")
    for text in viva["say"].values():
        check_tags(text)
    ids = [q["id"] for q in viva["questions"]]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Question ids in {path.name} must be unique.")
    for q in viva["questions"]:
        for key in ("ask", "model_answer", "rubric"):
            if not q.get(key):
                raise ValueError(f"Question {q['id']} needs a {key!r} field.")
        check_tags(q["ask"])
        check_tags(q["model_answer"])
        points = [p["id"] for p in q["rubric"]]
        if len(points) != len(set(points)):
            raise ValueError(f"Rubric point ids in {q['id']} must be unique.")
        for p in q["rubric"]:
            if not isinstance(p.get("marks"), int) or p["marks"] < 1:
                raise ValueError(f"{q['id']}.{p['id']}: marks must be a whole number of 1 or more.")
            if not p.get("point") or not p.get("hint"):
                raise ValueError(f"{q['id']}.{p['id']} needs a 'point' (for marking) and a 'hint' (spoken when missed).")
            check_tags(p["hint"])
    return viva


# ---------------------------------------------------------------------------
# Audio helpers
# ---------------------------------------------------------------------------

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


def silence(seconds: float) -> bytes:
    return bytes(int(seconds * RATE) * 2)


def render_if_changed(client: TimbreClient, manifest: dict, key: str, text: str, path: Path,
                      voice: str, language: str) -> int:
    """Render only new or changed text, so the same questions don't cost anything on the next practice."""
    entry = {"text": text, "voice": voice, "language": language}  # a new voice needs a new clip too
    if manifest.get(key) == entry and path.exists():
        return 0
    client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=path)
    manifest[key] = entry
    return len(text)


# ---------------------------------------------------------------------------
# Prisma: one REST request per spoken answer
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"


def transcribe(path: Path, viva: dict, key: str) -> str:
    """One answer, up to 30 s. codemix keeps English terms (Wheatstone bridge, emf) in Latin script."""
    import requests

    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. "
                         "Keep viva answers short, or split the answer at a pause.")
    form = {
        "model": STT_MODEL,
        "language_code": viva["language"],
        "format": "codemix",
        "topic": viva.get("topic", viva["subject"]),
        "keyterms": json.dumps(viva.get("keyterms", []), ensure_ascii=False),  # the subject's technical words
    }
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f, "audio/wav")}, data=form, timeout=60)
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
# Evon: judge each rubric point, with the student's own words as evidence
# ---------------------------------------------------------------------------

JUDGE_PROMPT = (
    "You are a strict but fair examiner for a {subject}. You get one viva question, its rubric, and the "
    "speech-to-text transcript of a student's spoken answer in {spoken}. Ignore spelling, grammar "
    "and the script words are written in. For each rubric point, decide whether the student states that idea "
    "correctly, in any words. A wrong reason, a vague hint or a related fact does not earn the point. "
    "Reply with JSON only, in this shape: "
    '{{"points": {{"POINT_ID":{{"covered": true, "quote": "...", "note": "..."}}}}}}. '
    "Include every point id. quote is the shortest run of words from the transcript that earns the point, copied "
    "character for character, or an empty string when covered is false. note is one short English sentence on why."
)
# How the judge prompt describes the student's speech, from "language" in viva.json.
SPOKEN = {"hi-IN": "Hindi mixed with English", "en-IN": "Indian English", "ta-IN": "Tamil mixed with English",
          "te-IN": "Telugu mixed with English", "kn-IN": "Kannada mixed with English",
          "ml-IN": "Malayalam mixed with English", "mr-IN": "Marathi mixed with English",
          "bn-IN": "Bengali mixed with English", "gu-IN": "Gujarati mixed with English",
          "pa-IN": "Punjabi mixed with English"}
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out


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


def ask_evon(llm, usage: dict, messages: list[dict]) -> dict:
    """One Evon request, retried when it is busy. Returns the JSON object it sent."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0,  # the same answer should get the same marks every time
                **thinking_off(),  # Evon thinks by default; marking a short answer doesn't need it
                response_format={"type": "json_object"},  # without it Evon sometimes closes the JSON early
                messages=messages,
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
    reply = response.choices[0].message.content or ""
    messages.append({"role": "assistant", "content": reply})
    # Skip a ```json fence or a lead-in line, and merge the objects if Evon sends more than one.
    merged, pos, decoder = {}, reply.find("{"), json.JSONDecoder()
    while pos >= 0:
        try:
            part, end = decoder.raw_decode(reply, pos)
        except ValueError:
            break
        if isinstance(part, dict):
            merged.update(part)
        pos = reply.find("{", end)
    return merged


PUNCT_RE = re.compile(r"[।॥,.;:!?\"'“”‘’()\[\]{}…\-–—=]")


def norm_words(text: str) -> list[str]:
    """Lowercase words with no punctuation or tags, nukta folded, so a quote matches its transcript."""
    text = unicodedata.normalize("NFD", TAG_RE.sub(" ", text).lower()).replace("़", "")
    return PUNCT_RE.sub(" ", unicodedata.normalize("NFC", text)).split()


def found_in(quote: str, transcript: str) -> bool:
    """True if the quote is in the transcript, allowing small spelling differences."""
    q, t = norm_words(quote), norm_words(transcript)
    if not q:
        return False
    if " ".join(q) in " ".join(t):
        return True
    n = len(q)
    windows = (" ".join(t[i:i + n]) for i in range(max(1, len(t) - n + 1)))
    return max(SequenceMatcher(None, " ".join(q), w).ratio() for w in windows) >= 0.85


def problems_in(judgement: dict, question: dict, transcript: str) -> list[str]:
    """What is wrong with Evon's marking: missing points, or a quote the student never said."""
    points = judgement.get("points") if isinstance(judgement.get("points"), dict) else {}
    found = []
    for p in question["rubric"]:
        j = points.get(p["id"])
        if not isinstance(j, dict) or not isinstance(j.get("covered"), bool):
            found.append(f"point {p['id']} is missing or has no true/false 'covered'")
        elif j["covered"] and not found_in(str(j.get("quote", "")), transcript):
            found.append(f"the quote for {p['id']} is not in the transcript")
    return found


def judge_with_evon(llm, usage: dict, viva: dict, question: dict, transcript: str) -> dict:
    rubric = "\n".join(f"- {p['id']} ({p['marks']} mark{'s' if p['marks'] > 1 else ''}): {p['point']}"
                       for p in question["rubric"])
    messages = [
        {"role": "system", "content": JUDGE_PROMPT.format(
            subject=viva["subject"], spoken=SPOKEN.get(viva["language"], f"the language {viva['language']}"))},
        {"role": "user", "content": f"Question: {TAG_RE.sub('', question['ask'])}\nRubric:\n{rubric}\n"
                                    f"Model answer, for reference: {question['model_answer']}\n"
                                    f"Transcript of the student's answer: {transcript}"},
    ]
    judgement = ask_evon(llm, usage, messages)
    problems = problems_in(judgement, question, transcript)
    if problems:  # ask once more, saying exactly what to fix
        messages.append({"role": "user", "content": "Fix this and send the whole JSON again: " + "; ".join(problems)
                         + ". Quotes must be copied exactly from the transcript."})
        judgement = ask_evon(llm, usage, messages)
    return {"points": judgement.get("points") if isinstance(judgement.get("points"), dict) else {}}


# ---------------------------------------------------------------------------
# Marks and feedback: the arithmetic and the spoken words come from code and approved templates
# ---------------------------------------------------------------------------

def mark(question: dict, judgement: dict, transcript: str) -> list[dict]:
    """One row per rubric point. A point counts only if Evon said so and its quote is in the transcript."""
    rows = []
    for p in question["rubric"]:
        j = judgement["points"].get(p["id"])
        j = j if isinstance(j, dict) else {}
        quote, note = str(j.get("quote", "")).strip(), str(j.get("note", "")).strip()
        covered = j.get("covered") is True and found_in(quote, transcript)
        if j.get("covered") is True and not covered:
            note = "Not counted: the quoted words are not in the answer."
        elif not j:
            note = "Not marked."
        rows.append({"id": p["id"], "point": p["point"], "marks": p["marks"], "got": p["marks"] if covered else 0,
                     "quote": quote if covered else "", "note": note})
    return rows


def feedback_text(viva: dict, question: dict, rows: list[dict]) -> str:
    """Full marks: praise. Half or more: the hints for what was missed. Less: the model answer, read slowly."""
    say, got, total = viva["say"], sum(r["got"] for r in rows), sum(r["marks"] for r in rows)
    text = say["score"].format(name=viva["student_name"], marks=total, got=got)
    if got == total:
        return f"{text} {say['full']}"
    if 2 * got >= total:
        hints = " ".join(p["hint"] for p, r in zip(question["rubric"], rows) if not r["got"])
        return f"{text} {say['missed'].format(hints=hints)}"
    return f"{text} {say['model'].format(answer=question['model_answer'])}"


# --- keep-edits:start ---
def save_text(path: Path, text: str, newline: str | None = None, encoding: str = "utf-8") -> None:
    """Write a file that people may edit by hand. If someone changed it since this program wrote it, their version is
    first kept under a new name. .written.json, in the same folder, remembers a fingerprint of what was written."""
    import datetime
    import hashlib

    record = path.parent / ".written.json"
    written = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    old = path.read_bytes() if path.exists() else b""
    same = old.replace(b"\r\n", b"\n") == text.encode(encoding).replace(b"\r\n", b"\n")
    if old and not same and hashlib.sha256(old).hexdigest() != written.get(path.name):
        stamp, n = f"{datetime.datetime.now():%Y%m%d-%H%M%S}", 1
        kept = path.with_name(f"{path.stem}_{stamp}{path.suffix}")
        while kept.exists():
            n += 1
            kept = path.with_name(f"{path.stem}_{stamp}_{n}{path.suffix}")
        kept.write_bytes(old)
        print(f"Note: {path.name} was edited after the last run, so that version is kept as {kept.name}.")
    path.write_text(text, encoding=encoding, newline=newline)
    written[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    record.write_text(json.dumps(written, indent=2) + "\n", encoding="utf-8")
# --- keep-edits:end ---


def write_report(viva: dict, results: list[dict], got: int, total: int, out: Path) -> None:
    report = {"subject": viva["subject"], "student": viva["student_name"], "marks": got, "out_of": total,
              "percent": round(100 * got / total) if total else 0, "questions": results}
    save_text(out / "report.json", json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    lines = [f"# {viva['subject']}: {viva['student_name']}", "",
             f"**{got} / {total}** ({report['percent']}%)", ""]
    for r in results:
        lines += [f"## {TAG_RE.sub('', r['ask']).strip()}", "", f"Heard: {r['transcript'] or '(nothing)'}", "",
                  "| Point | Marks | Evidence | Note |", "|---|---|---|---|"]
        for row in r["points"]:
            evidence = f"\"{row['quote']}\"" if row["quote"] else ""
            lines.append(f"| {row['point']} | {row['got']}/{row['marks']} | {evidence} | {row['note']} |")
        lines += ["", f"Feedback: {' '.join(TAG_RE.sub('', r['feedback']).split())}", ""]
    save_text(out / "report.md", "\n".join(lines))


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def make_sample(viva_path: Path, answers_path: Path, out: Path) -> None:
    viva = load_viva(viva_path)
    sample = json.loads(answers_path.read_text(encoding="utf-8"))
    if sample["voice"] not in VOICES:
        raise ValueError(f"'{sample['voice']}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    for text in sample["answers"].values():
        check_tags(text)
    client, billable = TimbreClient(), 0
    for q in viva["questions"]:
        text = sample["answers"][q["id"]]
        audio = client.synthesize(text, voice=sample["voice"], model=MODEL, language=viva["language"],
                                  audio_config=AUDIO)
        billable += len(text)
        with wave.open(io.BytesIO(audio)) as w:
            pcm = w.readframes(w.getnframes())
        path = out / f"{q['id']}.wav"
        write_wav(path, silence(0.6) + pcm + silence(0.6))  # a moment before and after, as a phone recording has
        print(f"  {q['id']:<18} {seconds_of(path):4.1f}s  {' '.join(TAG_RE.sub('', text).split())}")
    print(f"Saved {len(viva['questions'])} sample answers to {out}. Billable characters: {billable}")


def practise(args) -> None:
    viva = load_viva(args.viva)
    for q in viva["questions"]:
        if not (args.answers / f"{q['id']}.wav").exists():
            raise ValueError(f"{args.answers / (q['id'] + '.wav')} is missing. Record it, or run make-sample first.")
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
        absent = [q["id"] for q in viva["questions"] if q["id"] not in replay]
        if absent:
            raise ValueError(f"{args.replay.name} has no marking for {', '.join(absent)}.")

    client = TimbreClient()
    out, voice, language = args.out, viva["examiner_voice"], viva["language"]
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "audio_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    billable, prisma_seconds, session = 0, 0.0, b""
    results, judgements, got_all, total_all = [], {}, 0, 0
    total_marks = sum(p["marks"] for q in viva["questions"] for p in q["rubric"])
    print(f"{viva['subject']}: {len(viva['questions'])} questions, {total_marks} marks. "
          f"Student: {viva['student_name']}. Examiner: {voice}.")

    for q in viva["questions"]:
        ask_path, answer_path = out / "questions" / f"{q['id']}.wav", args.answers / f"{q['id']}.wav"
        billable += render_if_changed(client, manifest, f"ask:{q['id']}", q["ask"], ask_path, voice, language)
        transcript = transcribe(answer_path, viva, client.api_key)
        prisma_seconds += seconds_of(answer_path)

        if not norm_words(transcript):  # nothing heard: nothing to mark, and no Evon call to pay for
            judgement = {"points": {}}
        elif llm is not None:
            judgement = judge_with_evon(llm, usage, viva, q, transcript)
        else:
            judgement = replay[q["id"]]
        judgements[q["id"]] = judgement
        rows = mark(q, judgement, transcript)
        got, total = sum(r["got"] for r in rows), sum(r["marks"] for r in rows)
        got_all, total_all = got_all + got, total_all + total

        spoken = feedback_text(viva, q, rows)
        check_tags(spoken)
        feedback_path = out / "feedback" / f"{q['id']}.wav"
        client.synthesize(spoken, voice=voice, model=MODEL, language=language, audio_config=AUDIO,
                          output_file=feedback_path)
        billable += len(spoken)

        print(f"  {q['id']:<18} question {seconds_of(ask_path):4.1f}s  answer {seconds_of(answer_path):4.1f}s")
        print(f"    heard: {transcript}")
        for r in rows:
            evidence = f"\"{r['quote']}\"" if r["quote"] else r["note"]
            print(f"    {r['id']:<13} {r['got']}/{r['marks']}  {evidence}")
        print(f"    -> {got}/{total}  feedback {seconds_of(feedback_path):4.1f}s  "
              f"{' '.join(TAG_RE.sub('', spoken).split())}")
        results.append({"id": q["id"], "ask": q["ask"], "transcript": transcript, "marks": got, "out_of": total,
                        "points": rows, "feedback": spoken,
                        "files": {"question": f"questions/{q['id']}.wav", "feedback": f"feedback/{q['id']}.wav"}})
        rate, pcm = read_wav(answer_path)
        if rate == RATE:  # question, answer, feedback: one file to hear the whole practice
            session += read_wav(ask_path)[1] + silence(0.4) + pcm + silence(0.4) + read_wav(feedback_path)[1] + silence(1.0)

    say = viva["say"]
    passed = 100 * got_all >= viva["pass_percent"] * total_all
    closing = say["total"].format(total=total_all, got=got_all, verdict=say["pass"] if passed else say["practise"])
    check_tags(closing)
    client.synthesize(closing, voice=voice, model=MODEL, language=language, audio_config=AUDIO,
                      output_file=out / "feedback" / "total.wav")
    billable += len(closing)
    session += read_wav(out / "feedback" / "total.wav")[1]
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    write_wav(out / "session.wav", session)
    write_report(viva, results, got_all, total_all, out)
    (out / "evon_judgements.json").write_text(json.dumps(judgements, ensure_ascii=False, indent=2) + "\n",
                                              encoding="utf-8")
    percent = round(100 * got_all / total_all) if total_all else 0
    print(f"Total {got_all}/{total_all} ({percent}%): {'ready' if passed else 'needs practice'} "
          f"(pass mark {viva['pass_percent']}%)")
    print(f"Saved report.md, report.json, evon_judgements.json and session.wav to {out}. "
          f"Billable characters: {billable}. Prisma audio: {prisma_seconds:.1f} s. "
          f"Evon: {usage['calls']} call(s), {usage['tokens']} tokens")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample student answers with Timbre 3")
    m.add_argument("--viva", type=Path, default=HERE / "viva.json")
    m.add_argument("--answers-script", type=Path, default=HERE / "sample_answers.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_answers")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    p = sub.add_parser("practise", help="ask, hear, mark and give feedback for every question")
    p.add_argument("--viva", type=Path, default=HERE / "viva.json")
    p.add_argument("--answers", type=Path, default=HERE / "sample_answers",
                   help="folder with QUESTION_ID.wav for every question (16-bit mono, up to 30 s each)")
    p.add_argument("--out", type=Path, default=HERE / "out")
    p.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm replays the marking saved in --replay instead of asking Evon (free)")
    p.add_argument("--replay", type=Path, default=HERE / "sample_judgements.json")
    args = parser.parse_args()

    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_answers", args.force)
        make_sample(args.viva, args.answers_script, args.out)
    else:
        practise(args)


if __name__ == "__main__":
    run(main)
```

</details>
