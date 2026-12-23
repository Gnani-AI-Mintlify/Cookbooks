# Spoken English coach for Indian learners

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Give learners a patient partner who listens to their spoken English, says their answer back correctly, explains the rule in Hindi and checks the sounds they find hard.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 54 seconds: the coach's question, the learner Ravi's answer with two tense mistakes, the corrected reply, the Hindi tip, a fill/feel drill where he says "feel" for "fill", then the three/thank drill.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹2.10 for the sample lesson. The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. No coding, but you write a lesson in a settings file. |
| **Language of the sample** | English (Indian English) for the lesson, with tips in Hindi, written in Hindi script (देवनागरी). See [Which languages does this use?](#which-languages-does-this-use) |
| **What else you need** | Nothing for the first run. To coach a real learner later: a microphone (a phone or a laptop's built-in one is enough). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this use?](#which-languages-does-this-use)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Put it in a practice app](#put-it-in-a-practice-app)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

It is built for a skill-training centre whose trainees need English for front-office jobs, and who have nobody to practise with between classes.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| **A short lesson** ([lesson.json](lesson.json)) | Three questions the coach asks, the grammar point each one practises, a tip in Hindi the teacher approved, and a few words to practise saying. | Question: "What did you do at work yesterday?" Practice words: fill, feel, live, leave |
| **The learner's recordings** | For each question, two sound files: their spoken answer, and them repeating the practice words. A sample learner, Ravi, is included, so you don't need to record anything for the first run. | `t1_answer.wav`, `t1_repeat.wav` |

**For each question, it:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1. **Asks** | Reads the question aloud in the coach's voice. | **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech) |
| 2. **Listens** | Writes down exactly what the learner said. | **Prisma**, Gnani's speech-to-text service (it turns speech into written text) |
| 3. **Corrects** | Fixes the grammar. The coach says the corrected answer back, warmly, without ever saying "wrong". If the learner missed the lesson's grammar point, the coach also speaks the teacher's Hindi tip. | **Evon**, Gnani's AI writing model, then **Timbre 3** speaks |
| 4. **Drills** | The coach reads a few practice words slowly, and the learner repeats them. The program checks each word, then says "Well said" or names the words to practise again. | **Timbre 3** and **Prisma** |

The practice words are **minimal pairs**: words that differ by just one sound, like "fill" and "feel", or "three" and "tree".

**The pronunciation check uses a round trip.** The coach's own reading of the practice words also goes to Prisma. A word is only scored for the learner if Prisma heard it correctly from the coach, so a word Prisma can't tell apart is never blamed on the learner.

**You get:**

| You get | What it is |
|---|---|
| **A spoken reply to every answer** | The corrected answer, the Hindi tip when needed, and the drill feedback, as sound files. |
| **A report** (`report.md`) | One page for the learner or teacher: what they said, the better sentence, the tip, and the words to practise. |
| **The whole lesson** (`session.wav`) | One recording of the coach and the learner, in order. |

## Which languages does this use?

This cookbook uses two languages on purpose:

| Part | Language | Why |
|---|---|---|
| **The coach's questions, replies and practice words** | English (`en-IN`, Indian English) | This is what the learner is practising. |
| **What the learner says** | English | Prisma writes it down as it was said (`verbatim`), so the learner's own mistakes stay in. |
| **The teacher's tips** | Hindi (`hi-IN`), in Hindi script | A beginner understands a grammar rule faster in the language they think in. The same coach voice speaks them. |

**Why Hindi script for the tips, and not English letters?** The coach reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("past form boliye") can be read in more than one way, so the voice may guess wrong.

**What you can write in a tip (`tip_hi`), and what to expect:**

| What you write | Example | Set `tips_language` in [lesson.json](lesson.json) to | What to expect |
|---|---|---|---|
| **Hindi in Hindi script, with the English words the learner must say in English letters** | `जो काम कल हो चुका, उसके लिए past form बोलिए: go की जगह went ...` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. The English example words (go, went, checked) stay in English letters, because those are the exact words the learner should copy. |
| **Hindi, typed in English letters** ("Hinglish" typing) | `Jo kaam kal ho chuka, uske liye past form boliye ...` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the tip in Hindi script instead (tip below). |
| **Another Indian language, in its own script** | A tip in Tamil script | `ta-IN` (Tamil), `bn-IN` (Bengali), `mr-IN` (Marathi) and so on | **Not tested.** The program speaks the tip in whatever `tips_language` you set. The field is still called `tip_hi`. Try one turn first. |
| **English** | `For finished actions, say went, not go.` | `en-IN` | **Not tested**, but nothing in the program stops it. Useful for learners who already read simple English. |

**The coach's English** (`coach` > `language`) was tested only as `en-IN`. The instructions the program gives Evon are written for "Indian adults" and accept normal Indian English (like "prepone"), so the coach won't "correct" those.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `boliye` in English letters and it turns into `बोलिए` as you go. Paste the result into [lesson.json](lesson.json).

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [coach_english.py](coach_english.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [lesson.json](lesson.json) | **The lesson:** the coach's voice, the learner, the coach's fixed sentences, and for each turn the question, grammar point, Hindi tip and practice words. The sample is week 3 of a made-up hotel front-office course in Indore. | Yes, for your own lessons ([how](#write-your-own-lesson)) |
| [sample_learner.json](sample_learner.json) | What the pretend learner Ravi says, with planted mistakes. Only used to make the sample recordings. | No |
| `sample_learner/` | **Ravi's recordings:** for each turn, `t1_answer.wav` (his answer) and `t1_repeat.wav` (him repeating the practice words). Ravi is a Timbre 3 voice, not a real person. | No. Use your own recordings instead ([how](#use-your-own-recordings)) |
| [sample_evon_turns.json](sample_evon_turns.json) | How Evon corrected Ravi on a real run, saved so you can replay it for free. | No |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The report, the coach's clips and the whole lesson recording are saved here. | No |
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

- **Windows:** open this folder (`30-spoken-english-coach`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

To coach a real learner, you need a way to record them: a phone, or a laptop's built-in microphone, is enough. See [Use your own recordings](#use-your-own-recordings). **You don't need one for the first run.**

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

**4a. Test making the sample learner.** The test recordings go into `out/test_learner`, so the real ones in `sample_learner/` are not touched.

**Windows:**

```powershell
python dry_run.py coach_english.py make-sample --out out/test_learner
```

**Mac:**

```bash
python3 dry_run.py coach_english.py make-sample --out out/test_learner
```

**You should see** one line per clip, then a summary:

```text
  t1  answer  7.2s  Yesterday I go to hotel early, <pauses> and I am checking the guest list.
  t1  repeat  3.4s  Feel. Feel. Leave. Leave.
  ...
  t3  repeat  3.0s  Wait. West. Welcome.
Saved 6 learner clips to out\test_learner. Billable characters: 259
[dry run] 6 request(s), 259 billable characters
```

(On a Mac the folder is shown as `out/test_learner`.)

**4b. Test the lesson itself.** The `--no-llm` option means Evon isn't asked either: the program replays how Evon corrected Ravi on a real run, saved in [sample_evon_turns.json](sample_evon_turns.json).

**Windows:**

```powershell
python dry_run.py coach_english.py coach --audio out/test_learner --no-llm --out out/test
```

**Mac:**

```bash
python3 dry_run.py coach_english.py coach --audio out/test_learner --no-llm --out out/test
```

**You should see:**

```text
Lesson for Ravi (L07), coach Chetana, 3 turns:
  t1  coach     5.0s  Good morning, Ravi! Tell me, what did you do at work yesterday?
       learner   7.2s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
       better          Yesterday I went to the hotel early and I checked the guest list.
       reply     6.1s  You went to the hotel early and checked the guest list. That's a good start!
       tip       6.8s  जो काम कल हो चुका, उसके लिए past form बोलिए: go की जगह went, और check की जगह checked.
       drill     2.5s  Fill. Feel. Live. Leave.  (Prisma heard: यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।)
       repeat    3.4s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
       check           0/0 clear, not checked: Fill, Feel, Live, Leave
  ...
Saved report.md, report.json, evon_turns.json and session.wav (112 s) to out\test. Billable characters: 801. Prisma audio: 36.3 s. Evon: 0 call(s), 0 tokens.
[dry run] 22 request(s), 801 billable characters
```

In a test run, the pretend Prisma hears the same Hindi placeholder sentence for everything (`यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।`, "this is a dry run sample transcript"). So no practice word can be checked, and **every check says `not checked`. That's expected.** The audio files in `out/test` are just beeps.

> **Always keep `--no-llm` in a test run.** Without it, the test asks the real Evon, and Evon is billed.

### Step 5: Run the sample lesson for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

Ravi's recordings are already in `sample_learner/`, so you can go straight to the lesson:

**Windows:**

```powershell
python coach_english.py coach
```

**Mac:**

```bash
python3 coach_english.py coach
```

This takes about 30 seconds and costs about ₹2.10. For each turn **you should see** the coach's question, what Prisma heard from the learner, Evon's better sentence, the coach's reply and tip, the practice words (and what Prisma heard from the coach's own reading of them), what the learner repeated, and the check:

```text
Lesson for Ravi (L07), coach Chetana, 3 turns:
  t1  coach     3.3s  Good morning, Ravi! Tell me, what did you do at work yesterday?
       learner   6.5s  Yesterday I go to hotel early and I'm checking the guest list.
       better          Yesterday I went to the hotel early and I checked the guest list.
       reply     3.9s  You went to the hotel early and checked the guest list. That's a good start!
       tip       4.6s  जो काम कल हो चुका, उसके लिए past form बोलिए: go की जगह went, और check की जगह checked.
       drill     4.1s  Fill. Feel. Live. Leave.  (Prisma heard: Fill, feel, live, leave.)
       repeat    4.8s  Feel, feel, leave, leave.
       check           2/4 clear, practise: Fill, Live
  t2  coach     3.4s  That sounds busy. How many guests came to the front desk?
       learner   5.1s  Many guests was coming, around fifty peoples.
       better          Many guests were coming, around fifty people.
       reply     4.0s  You said many guests were coming, around fifty people. That's a good start.
       tip       7.7s  Many के बाद plural आता है, और plural के साथ were बोलिए। People पहले से plural है, इसलिए peoples नहीं।
       drill     3.8s  Three. Tree. Thank. Tank.  (Prisma heard: Three three thank tank.)
       repeat    4.4s  Tree, tree, tank, tank.
       check           1/3 clear, practise: Three, Thank, not checked: Tree
  t3  coach     2.2s  What is the most difficult part of your job?
       learner   5.3s  Sometimes guests talk very fast, so I am not understanding them.
       better          Sometimes guests talk very fast, so I don't understand them.
       reply     4.1s  You don't understand them. That's tough, but you're doing your best.
       tip       6.8s  आदत और समझने जैसी बातों के लिए simple present बोलिए: I don't understand, न कि I am not understanding.
       drill     2.4s  Wait. West. Welcome.  (Prisma heard: Wait West welcome)
       repeat    3.8s  Wait West, welcome
       check           3/3 clear
Saved report.md, report.json, evon_turns.json and session.wav (116 s) to out. Billable characters: 993. Prisma audio: 40.3 s. Evon: 3 call(s), 1698 tokens.
```

**How to read a check line:**

| Part | What it means |
|---|---|
| `2/4 clear` | 2 of the 4 checked words came out clearly. |
| `practise: Fill, Live` | The words to say again. |
| `not checked: Tree` | Prisma couldn't hear this word correctly even from the coach, so it isn't counted against the learner. |

Every grammar slip that reached Evon was fixed, and the drills flagged fill, live, three and thank. The t3 reply ("You don't understand them.") is short and a little flat. Evon's wording varies between runs, but the tips and the drill scoring don't, because they come from the lesson and the program.

### Step 6: Read the report and listen

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **session.wav** | The whole lesson in order: each question, the learner's answer, the reply, the tip, the drill and the learner's repeat. | Double-click to play. It should sound like [sample.mp3](sample.mp3). |
| **report.md** | One page for the learner or teacher: what they said, the better sentence, the tip, and the drill with the words to practise in bold. | Any text editor. It looks best in VS Code (press **Ctrl + Shift + V**, or **Cmd + Shift + V** on a Mac, to see it formatted). |
| **report.json** | The same, with every transcript and word result, for an app. | Any text editor. |
| **coach** (folder) | Every coach clip, like `t1_question.wav`, `t1_reply.wav`, `t1_tip.wav`, `t1_model.wav` (the practice words) and `listen.wav`. | Double-click any clip. |
| **coach/manifest.json** | A note of which text each coach clip was made from, so unchanged clips are not paid for again. | You don't need to open it. |
| **evon_turns.json** | How Evon corrected this learner, in the same form as [sample_evon_turns.json](sample_evon_turns.json). | Any text editor. |

The first turn of `out/report.md` from the run above:

```text
## t1: Good morning, Ravi! Tell me, what did you do at work yesterday?

- You said: Yesterday I go to hotel early and I'm checking the guest list.
- Better: Yesterday I went to the hotel early and I checked the guest list.
  - "go" → "went": simple past for finished actions (went, checked)
  - "I'm checking" → "I checked": simple past for finished actions (went, checked)
- टिप: जो काम कल हो चुका, उसके लिए past form बोलिए: go की जगह went, और check की जगह checked.
- Drill (short i and long ee): **Fill** Feel **Live** Leave
  - You said: Feel, feel, leave, leave.
  - Clear: 2 of 4 checked words. Practise: Fill, Live
```

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Make the sample learner again

You only need this if you change [sample_learner.json](sample_learner.json). It has Timbre 3 speak Ravi's answers and repeats, and costs about ₹0.47 (259 characters). Save them to a new folder, so the recordings that come with this cookbook in `sample_learner/` stay as they are.

**Where to type this:** the same terminal, line starting `(.venv)`.

**7a. Make the recordings:**

**Windows:**

```powershell
python coach_english.py make-sample --out out/sample_learner
```

**Mac:**

```bash
python3 coach_english.py make-sample --out out/sample_learner
```

**You should see** one line per clip, like the test in [Step 4](#step-4-test-it-for-free), ending `Saved 6 learner clips to ... Billable characters: 259`.

If you leave out `--out`, the program stops before it sends anything and says `sample_learner is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**7b. Run the lesson with the new recordings:**

**Windows:**

```powershell
python coach_english.py coach --audio out/sample_learner
```

**Mac:**

```bash
python3 coach_english.py coach --audio out/sample_learner
```

### Step 8 (optional): Run it without Evon

To hear the real coach without paying for Evon, add `--no-llm`. Prisma and Timbre run for real, but Evon's corrections are replayed from [sample_evon_turns.json](sample_evon_turns.json).

**Where to type this:** the same terminal, line starting `(.venv)`.

**Windows:**

```powershell
python coach_english.py coach --no-llm
```

**Mac:**

```bash
python3 coach_english.py coach --no-llm
```

This only makes sense for Ravi's sample recordings, because the saved corrections are for his answers. Coach clips already made in `out/coach/` are not made again, so a second run like this used 0 Timbre characters.

## Make it your own

### Write your own lesson

Open [lesson.json](lesson.json) in any text editor (Notepad, TextEdit, VS Code) and change it for your learners.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

The file has three parts: **the settings at the top**, **the coach's sentences** (`say`) and **the turns** (`turns`), one per question.

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `centre` | Your centre's name. Shown in the report. Optional. | `"Sahyog Skill Centre, Indore"` |
| `course` | The course name. Shown in the report. Optional. | `"Hotel front office, spoken English, week 3"` |
| `level` | Describes the learners to Evon, in plain English. | `"beginner: understands simple English, speaks in short sentences, thinks in Hindi"` |
| `coach` > `name` | The coach's name. | `"Chetana"` |
| `coach` > `voice` | The coach's voice. One of [the 13 voices](#the-13-voices), spelled exactly. | `"Chetana"` |
| `coach` > `language` | The language of the lesson. `en-IN` is Indian English. See [Which languages does this use?](#which-languages-does-this-use) | `"en-IN"` |
| `tips_language` | The language of the tips. `hi-IN` means Hindi. The same coach voice speaks them. | `"hi-IN"` |
| `learner` > `id` | The learner's id, for your records. | `"L07"` |
| `learner` > `name` | The learner's name, spoken by the coach. | `"Ravi"` |
| `learner` > `recordings` | The folder the learner's recordings are in, inside this folder. | `"sample_learner"` |

#### The coach's sentences (`say`)

All four are needed. Words in curly brackets are filled in by the program. **Keep them exactly as written**, and use only the ones listed for each sentence.

| Sentence | When it is said | Filled in for you | Sample |
|---|---|---|---|
| `listen` | Before each set of practice words. | nothing | `Now listen, and say these words after me.` |
| `well_said` | When every checked word was clear. | `{name}` the learner | `<excited> Well said, {name}! Every word was clear.` |
| `practise` | When some words need practice. | `{name}` the learner, `{words}` the words to say again | `Good try, {name}. Let's practise these again. <pauses> <slow> {words}.` |
| `not_heard` | When nothing was heard. | `{name}` the learner | `Sorry {name}, I couldn't hear you. <pauses> Please try once more, a little louder.` |

You can add audio tags like `<slow>` and `<pauses>` ([the full list](#add-feelings-with-audio-tags)).

#### Each turn

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the turn. | **Needed.** Every turn needs a different one. The learner's recordings for it are `ID_answer.wav` and `ID_repeat.wav`, like `t1_answer.wav`. |
| `question` | What the coach asks. | **Needed.** In English. The sample questions use Ravi's name, so change them if your learner has another name. |
| `grammar` | The grammar point this turn practises. Evon fixes this first. | Optional, but recommended. In English. |
| `tip_hi` | The teacher's tip, spoken when the learner misses the grammar point. | Optional. In the `tips_language`. **Have a teacher write and approve every tip.** |
| `drill` | The practice words. | **Needed.** A list of **single words**, each in quotes, separated by commas, like `["fill", "feel"]`. No phrases. |
| `focus` | The sound being practised. Shown in the report. | Optional. |

#### Example: one turn, explained

Here is the first sample turn. The left side is exactly what's in [lesson.json](lesson.json) (with the long tip shortened by `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{                                                             -> one turn starts
  "id": "t1",                                                 -> recordings: t1_answer.wav and t1_repeat.wav
  "question": "Good morning, Ravi! Tell me, what did ...",    -> what the coach asks
  "grammar": "simple past for finished actions (went, checked)",   -> what Evon fixes first
  "tip_hi": "जो काम कल हो चुका, उसके लिए past form बोलिए: ...",       -> spoken in Hindi if this point is missed
  "drill": ["fill", "feel", "live", "leave"],                 -> read as "Fill. Feel. Live. Leave."
  "focus": "short i and long ee"                              -> shown in the report (no comma: last field)
}                                                             -> put a comma here if another turn follows
```

The other two sample turns practise plurals with was/were and the th/t pair, then the simple present with a w drill.

#### A blank template to start from

Copy this into [lesson.json](lesson.json) (replacing everything), then replace each part in capitals. To add a turn, copy the block from `{"id": "t1", ...` to its closing `}`, put a comma after the previous one, and give it a new `id`.

```json
{
  "centre": "YOUR CENTRE",
  "course": "YOUR COURSE, WEEK",
  "level": "beginner: understands simple English, speaks in short sentences, thinks in Hindi",
  "coach": {"name": "Chetana", "voice": "Chetana", "language": "en-IN"},
  "tips_language": "hi-IN",
  "learner": {"id": "LEARNER ID", "name": "LEARNER NAME", "recordings": "my_learner"},
  "say": {
    "listen": "Now listen, and say these words after me.",
    "well_said": "<excited> Well said, {name}! Every word was clear.",
    "practise": "Good try, {name}. Let's practise these again. <pauses> <slow> {words}.",
    "not_heard": "Sorry {name}, I couldn't hear you. <pauses> Please try once more, a little louder."
  },
  "turns": [
    {
      "id": "t1",
      "question": "YOUR QUESTION, IN ENGLISH",
      "grammar": "THE GRAMMAR POINT, IN ENGLISH",
      "tip_hi": "THE TEACHER'S TIP, IN HINDI SCRIPT",
      "drill": ["WORD", "WORD", "WORD", "WORD"],
      "focus": "THE SOUND BEING PRACTISED"
    }
  ]
}
```

**Keep the punctuation exactly like the example:** quotes around every piece of text, a comma between items, and no comma after the last item in a list. If you break this, the program stops with a message like `Expecting ',' delimiter: line 12 column 5`, which tells you the line to look at.

#### Check your lesson for free

You need the learner's recordings first ([how](#use-your-own-recordings)). Then, with them in a folder called `my_learner` in this folder, run:

**Windows:**

```powershell
python dry_run.py coach_english.py coach --audio my_learner --no-llm --out out/test_mine
```

**Mac:**

```bash
python3 dry_run.py coach_english.py coach --audio my_learner --no-llm --out out/test_mine
```

This checks every voice, sentence, tag and drill in [lesson.json](lesson.json), and that every recording is there, without sending anything. Then:

| If your turns are called | What happens |
|---|---|
| **New ids** (like `t4`) | It stops with `sample_evon_turns.json has no saved correction for t4`. That message means **your lesson passed every check**: the saved corrections only cover Ravi's turns. |
| **`t1`, `t2`, `t3`**, like the sample | It runs to the end, but uses Ravi's saved corrections, so the `better` and `reply` lines are about Ravi's answers, not your learner's. |

Any other error tells you what to fix ([If something goes wrong](#if-something-goes-wrong)).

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

Put a tag in angle brackets where the voice should change, like `<excited> Well said, {name}!`. The effect lasts until the next tag or the end of the text.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<exited>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Use your own recordings

**1. Record the answer.** Play the question to the learner (after one run it is in `out/coach/`, like `t1_question.wav`, or just ask it yourself) and record their answer.

**2. Record the repeat.** Play `out/coach/t1_model.wav` (or say the practice words yourself) and record the learner repeating them.

**3. Save them with the right names and format:**

| Rule | Example |
|---|---|
| **The answer:** turn `id` + `_answer.wav` | `t1_answer.wav` |
| **The repeat:** turn `id` + `_repeat.wav` | `t1_repeat.wav` |
| **Two files for every turn** in [lesson.json](lesson.json) | `t1_answer.wav`, `t1_repeat.wav`, `t2_answer.wav` ... |
| **16-bit mono WAV, up to 30 seconds** | Convert with ffmpeg (below) |
| **All in one folder** inside this folder | `my_learner/` |

A phone usually records `.m4a`, not `.wav`. The free tool [ffmpeg](https://ffmpeg.org/download.html) converts it. Install ffmpeg, then run (the same command on Windows and Mac, in the folder where the recording is):

```bash
ffmpeg -i answer.m4a -ac 1 -ar 16000 t1_answer.wav
```

**4. Run the lesson.** Either set `recordings` in [lesson.json](lesson.json) to your folder's name and run [Step 5](#step-5-run-the-sample-lesson-for-real) as usual, or name the folder in the command. **Where to type this:** the same terminal, line starting `(.venv)`.

**Windows:**

```powershell
python coach_english.py coach --audio my_learner
```

**Mac:**

```bash
python3 coach_english.py coach --audio my_learner
```

To check everything for free first, see [Check your lesson for free](#check-your-lesson-for-free).

### Change the sample learner

[sample_learner.json](sample_learner.json) says what the pretend learner Ravi says. It is only used by `make-sample` ([Step 7](#step-7-optional-make-the-sample-learner-again)).

| Field | What it means |
|---|---|
| `voice` | Ravi's voice, one of [the 13 voices](#the-13-voices). The sample uses `Shubham`. |
| `language` | The language he speaks. `en-IN`. |
| `turns` | One entry per turn `id`, each with an `answer` and a `repeat` (what he says), and a `planted` note of his mistakes (a note to yourself, not spoken). |
| `_note` | A note to yourself. Ignored. |

```text
"t1": {                                                       -> Ravi's turn t1
  "answer": "Yesterday I go to hotel early, <pauses> ...",    -> his answer, with planted tense mistakes
  "repeat": "Feel. Feel. Leave. Leave.",                      -> he says "feel" for "fill" and "leave" for "live"
  "planted": "tense (go, am checking); ..."                   -> a note to yourself, not spoken
},
```

(The right side after `->` is an explanation, not part of the file.) The mistakes are planted on purpose:

| Turn | His answer | His repeat |
|---|---|---|
| **t1** | "Yesterday I go to hotel early, and I am checking the guest list." | "Feel. Feel. Leave. Leave." for fill, feel, live, leave |
| **t2** | "Many guest was coming. Around fifty peoples." | "Tree. Tree. Tank. Tank." for three, tree, thank, tank |
| **t3** | "Sometimes guests talks very fast, so I am not understanding them." | The w drill, said correctly |

### Prisma and Evon tips for a speaking coach

- **Drill single words, not sentences.** Prisma uses sentence context to hear the word that was meant: "Please feel this form" comes back as "Please fill this form", and "I check the guest list yesterday" as "I checked". Spoken one at a time, "Feel. Feel. Leave. Leave." comes back exactly as said.
- **Use minimal pairs where the slip makes another real word.** "Feel" for "fill" and "tree" for "three" are caught. "Ve velcome" comes back as "We welcome", because v/w and a dental t are normal in Indian English and Prisma understands them. This check measures whether a word is understood, not accent.
- **Trust the round trip over a fixed word list.** Prisma can hear Timbre's "Tree" as "three" right after "Three". Scoring only what came back clean from Timbre keeps those words from counting against the learner.
- **Give Evon the lesson's grammar point.** It keeps the corrections to the one or two fixes a beginner can use next time. Without one, Evon can leave common forms such as "I am not understanding" uncorrected.
- **Speak teacher-approved tips, not Evon's Hindi.** Evon's own Hindi grammar explanations can be wrong or unclear. Here Evon only decides whether the learner missed the point, and the coach speaks the approved `tip_hi`.
- **Expect small differences between Prisma requests.** The same recording can come back with a word more or less, such as "Feel, feel, leave" instead of "Feel, feel, leave, leave". Practise the words most learners miss over several sessions, not one score.

## Put it in a practice app

- Record each answer in the app until about a second of silence, as 16-bit mono WAV, and run the same steps per turn: `transcribe`, `correct_answer`, the reply and tip, then the drill and `round_trip`.
- Render the questions, the "listen" line and the model readings once per lesson and ship them with the app. Only the replies and drill feedback depend on the learner.
- Send `report.json` to the teacher's dashboard, so the next class starts with the sounds and grammar points most learners missed.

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
| `Error: Evon's correction could not be used (...). Run it again, or pass --no-llm.` | Evon's answer failed the checks twice, for the reason in brackets. | Run it again. Evon's wording varies between runs. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key in `LLM_API_KEY`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. Or use `--no-llm` for the sample recordings ([Step 8](#step-8-optional-run-it-without-evon)). |
| `Error: Missing field 'X' in an input file. Check that file for a missing or misspelled name.` | A name the program needs is missing from [lesson.json](lesson.json) or [sample_learner.json](sample_learner.json), or is misspelled. It also appears when a `say` sentence has a word in curly brackets the program doesn't know, such as `{Name}` instead of `{name}`. | Compare your file with [Write your own lesson](#write-your-own-lesson) or [Change the sample learner](#change-the-sample-learner). |
| `Error: ...t1_answer.wav is missing. Run make-sample first.` | A recording for a turn is not in the recordings folder. | Add it, named after the turn. See [Use your own recordings](#use-your-own-recordings). |
| `Error: t1_answer.wav must be 16-bit mono WAV.` | A recording is stereo or in another WAV format. | Convert it with ffmpeg, as shown in [Use your own recordings](#use-your-own-recordings). |
| `Error: could not read a WAV file (...). Use a 16-bit PCM .wav file.` | A recording isn't a real WAV file, for example an MP3 or M4A renamed to `.wav`. | Convert it with ffmpeg, as shown in [Use your own recordings](#use-your-own-recordings). |
| `Error: sample_learner is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`, and the sample recordings are already there. Nothing was sent or charged. | Add `--out out/sample_learner` ([Step 7](#step-7-optional-make-the-sample-learner-again)). To replace the sample on purpose, add `--force`. |
| `Error: t1_answer.wav is 34 s; one request takes up to 30 s. Keep each turn shorter.` | A recording is too long. | Record a shorter answer. |
| `Error: sample_evon_turns.json has no saved correction for t4.` | You used `--no-llm` with a turn that has no saved correction. In a free check of your own lesson, this means everything else passed ([Check your lesson for free](#check-your-lesson-for-free)). | For a real run, leave out `--no-llm`, so Evon corrects it. |
| `Error: lesson.json needs a 'tips_language' field.` | A required field is missing from [lesson.json](lesson.json). | Add the field it names. See [The settings at the top](#the-settings-at-the-top). |
| `Error: lesson.json has no 'well_said' sentence in "say".` | One of the coach's four fixed sentences is missing. | Add it under `say` in [lesson.json](lesson.json). See [The coach's sentences](#the-coachs-sentences-say). |
| `Error: Drill t1 must be a list of single words, such as ["fill", "feel"].` | A drill is empty, or has a phrase in it. | Use single words, each in quotes, separated by commas. |
| `Error: Turn ids in lesson.json must be unique.` | Two turns have the same `id`. | Give each turn a different `id`. |
| `Error: 'Chetna' (coach) is not a voice this cookbook uses. Choose one of: ...` | The coach's voice, or the learner's voice in [sample_learner.json](sample_learner.json), is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: Expecting ',' delimiter: line 12 column 5 ...` (or another `Expecting ...` message) | [lesson.json](lesson.json) or [sample_learner.json](sample_learner.json) has a punctuation mistake near that line: a missing comma or quote, or an extra comma after the last item. | Compare that line with the [blank template](#a-blank-template-to-start-from). |
| `Error: Unknown audio tag(s) [...]` | A tag in [lesson.json](lesson.json) or [sample_learner.json](sample_learner.json) is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The Hindi tip sounds wrong, or is read like English | The tip is Hindi typed in English letters, or `tips_language` doesn't match it. | Write Hindi in Hindi script and check `tips_language` in [lesson.json](lesson.json). See [Which languages does this use?](#which-languages-does-this-use) |

## How it works, in one picture

```mermaid
flowchart LR
  Q[coach question<br/>Timbre en-IN] --> A[learner answer<br/>WAV]
  A --> P1[Prisma en-IN<br/>verbatim]
  P1 --> E[Evon: corrected answer,<br/>mistakes, reply,<br/>missed_point]
  E --> R[reply in English<br/>+ approved Hindi tip]
  R --> M[drill words read slowly<br/>Timbre]
  M --> P2[Prisma hears<br/>the model reading]
  M --> L[learner repeats<br/>WAV]
  L --> P3[Prisma hears<br/>the learner]
  P2 --> C[score only words<br/>Prisma heard from Timbre]
  P3 --> C
  C --> F[well said, or<br/>practise these words]
  F --> O[report.md<br/>report.json<br/>session.wav]
```

Reading it left to right:

1. **Coach question.** Timbre 3 reads the question in Indian English.
2. **Learner answer.** The learner's recorded answer.
3. **Prisma, en-IN, verbatim.** Prisma writes down the answer as it was said, with no hints about what to expect, so the learner's own mistakes stay in.
4. **Evon: corrected answer, mistakes, reply, missed point.** Evon returns a corrected sentence, up to three mistakes with the fix and the rule, what the coach should say back, and whether the learner missed today's grammar point. The program checks all of this before anything is spoken.
5. **Reply in English, plus the approved Hindi tip.** The coach says the corrected answer back. If the grammar point was missed, the coach also speaks the teacher's Hindi tip.
6. **Drill words read slowly.** Timbre 3 reads the practice words slowly, with a pause after each.
7. **Prisma hears the model reading.** The coach's own reading goes to Prisma, to see which words Prisma can tell apart.
8. **Learner repeats.** The learner's recording of the same words.
9. **Prisma hears the learner.** The learner's repeat goes to Prisma too.
10. **Score only words Prisma heard from Timbre.** Each practice word is compared. A word Prisma got wrong even from the coach is `not checked`, so it can't count against the learner.
11. **Well said, or practise these words.** The coach praises the learner, or names the words to say again.
12. **report.md, report.json, session.wav** are saved in `out/`.

## For developers: how the code works

Everything is in one file, [coach_english.py](coach_english.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake: Timbre requests get a beep as long as the text, Prisma requests get a fixed Hindi placeholder transcript. Runs `coach_english.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. Evon is not faked, so use `--no-llm`. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `load_lesson()`, `drill_text()` | Read and check `lesson.json`, and turn a drill list into "Fill. Feel. Live. Leave." |
| `read_wav()`, `write_wav()`, `resample()` | Read and write recordings, and convert 16 kHz learner clips so they join the 24 kHz coach clips in one file. |
| `transcribe()` | Sends one clip to Prisma in `verbatim` format with no context, about one request per second. |
| `tokens()`, `words()`, `align()`, `round_trip()` | Compare the practice words with what Prisma heard, and score only words it heard clean from Timbre. |
| `SYSTEM`, `ask_evon()`, `check_feedback()`, `correct_answer()` | Ask Evon for a JSON correction, check it, and ask once more with what to fix. |
| `render()` | Makes a coach clip only when its text, voice or language changed. |
| `report_markdown()` | Writes `report.md`. |
| `make_sample()`, `coach()`, `main()` | The two commands and the command-line options. |

### Write the lesson

`lesson.json` is week 3 of a made-up hotel front-office course in Indore. Each turn has a question, the grammar point the teacher is working on, an approved Hindi tip for that point, and a drill of single words for one sound. The `say` block holds the coach's fixed lines: "Now listen, and say these words after me.", "Well said", "Let's practise these again" and "I couldn't hear you". The coach is the `Chetana` voice, in `en-IN` for English and `hi-IN` for the tips. Have a teacher write and approve every tip.

### Make a test learner with Timbre 3

`make-sample` voices Ravi (the `Shubham` voice) from `sample_learner.json` into `<out>/<turn>_answer.wav` and `<turn>_repeat.wav` (the shipped `sample_learner/` is only replaced with `--force`), at 16 kHz with a little silence around each clip, the way a phone app records (259 billable characters). The mistakes are planted, as listed in [Change the sample learner](#change-the-sample-learner).

### Hear the answer

Each answer goes to Prisma in one REST request with `language_code: en-IN` and `format: verbatim`, and no `keyterms` or `topic`. Context would nudge Prisma towards the words you expect and hide the learner's own:

```python
form = {"model": STT_MODEL, "language_code": language, "format": "verbatim"}
```

Prisma's English transcript is not a word-for-word record of grammar. It heard "Many guest was coming" as "Many guests was coming": the plural was tidied up and the "was" kept. Evon corrects what is left.

### Let Evon correct, and check what it sends back

Evon gets the question, the transcript and the lesson's grammar point, and returns JSON with `response_format: json_object`:

```json
{
  "corrected": "Yesterday I went to the hotel early and I checked the guest list.",
  "mistakes": [{"said": "go", "better": "went", "rule": "simple past for finished actions (went, checked)"}],
  "reply": "You went to the hotel early and checked the guest list. That's a good start!",
  "missed_point": true
}
```

The reply says the corrected answer back to the learner and adds one warm line. It never says "wrong", because that stops beginners from talking. Before anything is spoken, the script checks Evon's answer and asks once more if a check fails:

```python
fb["mistakes"] = [m for m in fb["mistakes"] if words(str(m.get("said", ""))) != words(str(m.get("better", "")))]
corrected = " ".join(words(fb["corrected"]))
for m in fb["mistakes"]:
    if " ".join(words(str(m.get("better", "")))) not in corrected:
        return f"corrected must include the fix \"{m.get('better', '')}\""
```

- **A "mistake" with the same words on both sides** (`"early"` → `"early"`) is dropped.
- **Every fix must be in `corrected`**, so the report never lists a fix the corrected sentence doesn't use.
- **The reply must be English only**, under 300 characters, and `missed_point` must be true or false.

When `missed_point` is true, the coach speaks the teacher's `tip_hi` in Hindi, in the same voice. Evon decides whether the learner needs the tip, but never writes it.

### Check pronunciation by round trip

The coach reads the drill words slowly, with a full stop after each one: `<slow> Fill. Feel. Live. Leave.` That clip goes to Prisma, then the learner's repeat does too. Both transcripts are aligned word by word against the drill:

```python
model_ops = align(expected, words(model_heard))
checkable = {p for op, p, _ in model_ops if op == "ok"}
```

A drill word is `ok`, `heard as` another word, `missed`, or `not checked` because Prisma didn't hear it from Timbre either. In the sample, Timbre's "Three. Tree. Thank. Tank." came back as "Three three thank tank". So `tree` isn't scored, and Ravi's "Tree, tree, tank, tank" is marked on three, thank and tank only. Near spellings get no partial credit, because "feel" for "fill" is exactly the slip to catch.

The coach then says "Well said, Ravi!" or "Let's practise these again. Fill, Live." Each model reading's transcript is stored in `out/coach/manifest.json`, so it is sent to Prisma once, not once per learner.

You get:

- `out/report.md`: one page per learner, with what they said, the better sentence, the tip and the drill with the words to practise in bold.
- `out/report.json`: the same with every transcript and word status, for your app.
- `out/session.wav`: the whole lesson in order, coach and learner.
- `out/coach/`: every coach clip, plus `manifest.json` so a re-run renders only changed text.
- `out/evon_turns.json`: Evon's corrections, which `--no-llm` replays for free.

### Commands and options

The program has two commands. Type the command name right after `coach_english.py`.

`make-sample`: voice the sample learner with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--sample` | `sample_learner.json` | What the sample learner says |
| `--out` | `sample_learner` | Where to save the recordings. If `sample_learner` is already there, the program stops instead of replacing it, so pass a new folder |
| `--force` | off | Replace the sample that comes with this cookbook |

`coach`: run the lesson with Prisma, Evon and Timbre, then write the report.

| Option | Default | Meaning |
|---|---|---|
| `--lesson` | `lesson.json` | The lesson file |
| `--audio` | the lesson's `recordings` folder | Folder with `TURN_answer.wav` and `TURN_repeat.wav` for every turn |
| `--out` | `out` | Where to save everything |
| `--llm` / `--no-llm` | `--llm` | `--no-llm` uses the corrections saved in `--replay` instead of asking Evon (free) |
| `--replay` | `sample_evon_turns.json` | The saved corrections used by `--no-llm` |

Defaults are found next to the script, so it runs from any folder.

## Privacy

A learner's voice and their mistakes are personal data. Get consent before recording, keep `out/` and the recordings on the centre's own systems, and delete raw recordings once the teacher has seen the report. Don't use the scores to rank or screen people for jobs; the check measures understandability on a few words, not overall English. The sample learner is a Timbre 3 voice.

## Cost

You pay for three things in each lesson:

- **Prisma: 2 clips per turn per learner, plus each model reading once.** The sample lesson sent 40.3 s: 30.0 s of learner audio and 10.3 s of model readings. Running it again sends only the 30.0 s of learner audio.
- **Evon: one request per answer.** 3 requests and 1,698 tokens (tokens are the small pieces of text an AI model is billed by) for the sample lesson, about 570 tokens each.
- **Timbre 3: the coach's lines.** 993 billable characters on the first run, about 330 per turn. The questions, tips and model readings are kept in `out/coach/manifest.json`, so another learner on the same lesson pays only for replies and drill feedback that differ. Running again with `--no-llm` used 0 characters.

The rates:

| Service | What it does here | Price |
|---|---|---|
| Timbre 3 (`timbre-v3.0`) | The coach's voice | ₹18 per 10,000 characters (₹1.80 per 1,000) |
| Prisma (`prisma-v3.0`, REST) | Hearing the learner and the model readings | ₹20 per hour of audio (about ₹0.33 a minute) |
| Evon (`evon-v3.5`) | Correcting the grammar | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |

At these rates, the sample lesson is about ₹2.10: ₹1.79 Timbre, ₹0.22 Prisma and under ₹0.09 Evon. `make-sample` used 259 Timbre characters (₹0.47), once, and you don't need it to run the included samples.

[Step 4](#step-4-test-it-for-free) tells you the characters and seconds before you spend anything. Without `--no-llm`, a test run calls Evon for real, and Evon is billed.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 24 Nov 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0`, Python 3.14. The learner is a Timbre 3 voice with planted mistakes, not a real person.

## Next steps

Other Timbre cookbooks that build on this one:

- **Reading fluency assessment for schools**, to score a whole passage read aloud, with words correct per minute
- **Brand pronunciation management**, to control how Timbre says names and terms in the model readings
- **Clinic appointment booking by phone**, a multi-turn Prisma, Evon and Timbre conversation with rules in code

<details>
<summary><strong>Full script</strong> (the whole of coach_english.py, for reading on the web)</summary>

```python coach_english.py
"""A patient spoken-English coach: Prisma hears the learner, Evon fixes the grammar, Timbre replies and checks pronunciation by round trip.

Make the sample learner once (Timbre 3 voices a hotel trainee with planted mistakes):
    python3 coach_english.py make-sample
Run the lesson: a reply, a Hindi tip and a pronunciation check for every turn, plus a report:
    python3 coach_english.py coach --lesson lesson.json --out out
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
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

RATE = 24000  # the coach's voice plays in a phone app: clear enough to copy sounds from, small to download
AUDIO = AudioConfig(sample_rate=RATE)
REC_RATE = 16000  # learner recordings: 16 kHz mono WAV, what a phone app records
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


def check_voice(voice: str, where: str) -> None:
    if voice not in VOICES:
        raise ValueError(f"'{voice}' ({where}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")


def load_lesson(path: Path) -> dict:
    """Read the lesson and check every voice, template and drill before anything is sent."""
    lesson = json.loads(path.read_text(encoding="utf-8"))
    for key in ("level", "coach", "tips_language", "learner", "say", "turns"):
        if key not in lesson:
            raise ValueError(f"{path.name} needs a {key!r} field.")
    check_voice(lesson["coach"]["voice"], "coach")
    for name in ("listen", "well_said", "practise", "not_heard"):
        if not lesson["say"].get(name, "").strip():
            raise ValueError(f"{path.name} has no {name!r} sentence in \"say\".")
        check_tags(lesson["say"][name])
    ids = [t["id"] for t in lesson["turns"]]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Turn ids in {path.name} must be unique.")
    for turn in lesson["turns"]:
        check_tags(turn["question"])
        check_tags(turn.get("tip_hi", ""))
        drill = turn.get("drill")
        # Single words, not a sentence: in a sentence Prisma uses the context to hear the word that was meant.
        if not isinstance(drill, list) or not drill or any(not isinstance(w, str) or len(words(w)) != 1 for w in drill):
            raise ValueError(f"Drill {turn['id']} must be a list of single words, such as [\"fill\", \"feel\"].")
    return lesson


def drill_text(drill: list[str]) -> str:
    """Fill. Feel. Live. Leave. A full stop after each word gives a clear gap the learner copies."""
    return " ".join(f"{w.capitalize()}." for w in drill)


# ---------------------------------------------------------------------------
# Audio helpers
# ---------------------------------------------------------------------------

def read_wav(path: Path) -> tuple[int, array]:
    with wave.open(str(path)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path.name} must be 16-bit mono WAV.")
        return w.getframerate(), array("h", w.readframes(w.getnframes()))


def write_wav(path: Path, samples: array, rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


def seconds_of(path: Path) -> float:
    rate, samples = read_wav(path)
    return len(samples) / rate


def resample(samples: array, src: int, dst: int) -> array:
    """Linear resampling, so 16 kHz learner turns and 24 kHz coach clips join into one session file."""
    if src == dst or not samples:
        return samples
    n = int(len(samples) * dst / src)
    out = array("h", bytes(2 * n))
    for i in range(n):
        x = i * src / dst
        j = int(x)
        k = min(j + 1, len(samples) - 1)
        out[i] = int(samples[j] + (samples[k] - samples[j]) * (x - j))
    return out


# ---------------------------------------------------------------------------
# Prisma: one REST request per learner turn, and one per model reading
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
LAST_PRISMA = [0.0]  # when the last Prisma request went out


def transcribe(path: Path, language: str, key: str) -> str:
    """One clip up to 30 s, verbatim and with no context.

    No keyterms or topic: context nudges Prisma towards the expected words and would hide the learner's mistakes.
    """
    import requests

    seconds = seconds_of(path)
    if seconds > 30:
        raise ValueError(f"{path.name} is {seconds:.0f} s; one request takes up to 30 s. Keep each turn shorter.")
    form = {"model": STT_MODEL, "language_code": language, "format": "verbatim"}
    for attempt in range(1, TRIES + 1):
        wait = LAST_PRISMA[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second per key
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_PRISMA[0] = time.monotonic()
        with open(path, "rb") as f:
            try:
                response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                         files={"audio_file": (path.name, f, "audio/wav")}, data=form, timeout=60)
                problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
            except requests.RequestException as err:  # a dropped connection: send the clip again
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
# Round trip: score only the words Prisma can hear correctly from Timbre's own reading
# ---------------------------------------------------------------------------

PUNCT_RE = re.compile(r"[.,;:!?\"“”‘’()\[\]{}…\-–—/।]")


def tokens(text: str) -> list[str]:
    """The sentence's own words, as written, for the report and the practice clip."""
    return [t.strip("'") for t in PUNCT_RE.sub(" ", TAG_RE.sub(" ", text)).split() if t.strip("'")]


def words(text: str) -> list[str]:
    """Comparable words: lower case, no punctuation. "Check-in" and "check in" both become two words."""
    return [t.lower().replace("'", "") for t in tokens(text)]


def pair_cost(a: str, b: str) -> float:
    """0 for the same word, just under 1 for a different one (similar words pair first).

    There is no partial credit for a near spelling: "velcome" for "welcome" is exactly the slip to catch.
    """
    return 0.0 if a == b else 1.0 - 0.1 * SequenceMatcher(None, a, b).ratio()


def align(expected: list[str], heard: list[str]) -> list[tuple[str, int | None, int | None]]:
    """Word-level edit distance. Returns (op, expected index, heard index); op is ok, sub, skip or extra.

    A word written as two (checkin / check in), or two written as one, counts as a match.
    """
    n, m = len(expected), len(heard)
    cost = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        cost[i][0] = i
    for j in range(m + 1):
        cost[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost[i][j] = min(cost[i - 1][j - 1] + pair_cost(expected[i - 1], heard[j - 1]),
                             cost[i - 1][j] + 1, cost[i][j - 1] + 1)
            if j > 1 and expected[i - 1] == heard[j - 2] + heard[j - 1]:
                cost[i][j] = min(cost[i][j], cost[i - 1][j - 2])
            if i > 1 and expected[i - 2] + expected[i - 1] == heard[j - 1]:
                cost[i][j] = min(cost[i][j], cost[i - 2][j - 1])
    ops, i, j = [], n, m
    while i or j:
        if i and j > 1 and expected[i - 1] == heard[j - 2] + heard[j - 1] and cost[i][j] == cost[i - 1][j - 2]:
            ops.append(("ok", i - 1, j - 2))
            i, j = i - 1, j - 2
        elif i > 1 and j and expected[i - 2] + expected[i - 1] == heard[j - 1] and cost[i][j] == cost[i - 2][j - 1]:
            ops += [("ok", i - 1, j - 1), ("ok", i - 2, j - 1)]
            i, j = i - 2, j - 1
        elif i and j and cost[i][j] == cost[i - 1][j - 1] + pair_cost(expected[i - 1], heard[j - 1]):
            ops.append(("ok" if expected[i - 1] == heard[j - 1] else "sub", i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i and cost[i][j] == cost[i - 1][j] + 1:
            ops.append(("skip", i - 1, None))
            i -= 1
        else:
            ops.append(("extra", None, j - 1))
            j -= 1
    ops.reverse()
    return ops


def round_trip(drill: str, model_heard: str, learner_heard: str) -> dict:
    """Check the learner's repeat word by word, but only on words Prisma got right from Timbre's model reading.

    A word Prisma mishears even from a clear model reading would be blamed on the learner otherwise.
    """
    shown, expected = tokens(drill), words(drill)
    model_ops = align(expected, words(model_heard))
    checkable = {p for op, p, _ in model_ops if op == "ok"}
    heard = tokens(learner_heard)
    learner = {p: (op, q) for op, p, q in align(expected, words(learner_heard)) if p is not None}
    result = []
    for p, word in enumerate(shown):
        op, q = learner.get(p, ("skip", None))
        if p not in checkable:
            status = "not checked"
        elif op == "ok":
            status = "ok"
        elif op == "sub":
            status = "heard as"
        else:
            status = "missed"
        result.append({"word": word, "status": status, "heard": heard[q] if status == "heard as" else None})
    checked = [w for w in result if w["status"] != "not checked"]
    clear = sum(1 for w in checked if w["status"] == "ok")
    return {"words": result, "checked": len(checked), "clear": clear,
            "practise": [w["word"] for w in checked if w["status"] != "ok"]}


# ---------------------------------------------------------------------------
# Evon: the patient partner who fixes grammar without lecturing
# ---------------------------------------------------------------------------

SYSTEM = (
    "You are a patient, warm spoken-English coach for Indian adults. Learner level: {level}. "
    "You get the question the coach asked and a speech-to-text transcript of the learner's spoken answer. "
    "Ignore punctuation, capital letters and spelling in the transcript: it was spoken, not written. "
    "The transcript can contain a misheard word that makes no sense; if the question makes the meant word clear, "
    "use that word and do not list it as a mistake. "
    "Correct grammar and word choice only, and change as little as possible. Use the simplest correct form "
    "a beginner can copy (simple past for a finished action: I went, I checked). Accept normal Indian English "
    "(prepone, out of station, my cousin-brother). Reply with one JSON object with these keys:\n"
    '"corrected": the learner\'s answer in correct, natural spoken English, with every fix from "mistakes" in it.\n'
    '"mistakes": up to 3 real errors, the most useful first, each {{"said": the learner\'s words, '
    '"better": the same words corrected, "rule": one short line in English}}. An empty list if the answer was correct.\n'
    '"reply": what the coach says next, in English, 1 or 2 short spoken sentences: first say the corrected answer '
    "back to the learner (\"You went to the hotel early...\"), keeping the corrected words so the learner hears them, "
    "then add one warm comment like a friendly colleague. Do not say 'wrong' or 'mistake'. Do not ask a question. "
    "No lists, quotes or markdown.\n"
    '"missed_point": true if the answer broke today\'s grammar point, else false.'
)
EVON_TRIES = 4
LAST_EVON = [0.0]  # when the last Evon call went out


def has_devanagari(text: str) -> bool:
    return any(0x0900 <= ord(c) <= 0x097F for c in text)


def parse_json(text: str) -> dict:
    """Evon's JSON, even with a code fence or a lead-in line around it."""
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        match = re.search(r"\{.*\}", text, re.S)
        if not match:
            raise ValueError("no JSON object") from None
        return json.loads(match.group(0))


def check_feedback(fb: dict) -> str:
    """Empty string if Evon's answer can be spoken as is, else what is wrong with it."""
    if not isinstance(fb.get("corrected"), str) or not fb["corrected"].strip():
        return "corrected is empty"
    if not isinstance(fb.get("mistakes"), list) or not all(isinstance(m, dict) for m in fb["mistakes"]):
        return "mistakes is not a list of objects"
    # Evon sometimes lists a "mistake" whose fix is the same words; drop those before checking the rest.
    fb["mistakes"] = [m for m in fb["mistakes"] if words(str(m.get("said", ""))) != words(str(m.get("better", "")))]
    corrected = " ".join(words(fb["corrected"]))
    for m in fb["mistakes"]:
        if " ".join(words(str(m.get("better", "")))) not in corrected:
            return f"corrected must include the fix \"{m.get('better', '')}\""
    reply = fb.get("reply", "")
    if not isinstance(reply, str) or not reply.strip():
        return "reply is empty"
    if has_devanagari(reply):
        return "reply must be in English only"
    if len(reply) > 300:
        return "reply is too long to speak"
    if not isinstance(fb.get("missed_point"), bool):
        return "missed_point must be true or false"
    return ""


def clean(text: str) -> str:
    """Evon's words are spoken: drop tags and markdown so nothing odd is read out."""
    return " ".join(TAG_RE.sub("", text).replace("*", "").replace("#", "").split())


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


def ask_evon(llm, usage: dict, messages: list[dict]) -> str:
    """One Evon request, retried when it is busy."""
    import openai

    for attempt in range(1, EVON_TRIES + 1):
        wait = LAST_EVON[0] + 1.1 - time.monotonic()  # Evon allows about 1 request per second per key
        if wait > 0:
            time.sleep(wait)
        LAST_EVON[0] = time.monotonic()
        try:
            response = llm.chat.completions.create(
                model=os.environ["LLM_MODEL"],
                temperature=0.2,
                **thinking_off(),  # a one-sentence correction doesn't need Evon to think first
                response_format={"type": "json_object"},  # without it Evon can close the JSON early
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
    return response.choices[0].message.content or ""


def correct_answer(llm, usage: dict, lesson: dict, question: str, grammar: str, transcript: str) -> dict:
    """Evon's correction, checked before it is spoken. One retry that says what to fix."""
    messages = [{"role": "system", "content": SYSTEM.format(level=lesson["level"])},
                {"role": "user", "content": f"Coach asked: {question}\nLearner said: {transcript}\n"
                                            f"Today's grammar point, fix this first: {grammar}"}]
    problem = ""
    for _ in range(2):
        content = ask_evon(llm, usage, messages)
        try:
            fb = parse_json(content)
            problem = check_feedback(fb)
        except ValueError:
            problem = "the answer was not one JSON object"
        if not problem:
            return {"corrected": fb["corrected"].strip(), "mistakes": fb["mistakes"][:3],
                    "reply": clean(fb["reply"]), "missed_point": fb["missed_point"]}
        messages += [{"role": "assistant", "content": content},
                     {"role": "user", "content": f"Fix this and send the whole JSON again: {problem}."}]
    raise ValueError(f"Evon's correction could not be used ({problem}). Run it again, or pass --no-llm.")


# ---------------------------------------------------------------------------
# Timbre: render only new or changed text, so re-running a lesson doesn't pay twice
# ---------------------------------------------------------------------------

def render(client: TimbreClient, manifest: dict, path: Path, text: str, voice: str, language: str) -> int:
    key = path.name
    entry = {"text": text, "voice": voice, "language": language}
    old = manifest.get(key, {})
    if {k: old.get(k) for k in entry} == entry and path.exists():
        return 0
    check_tags(text)
    client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=AUDIO, output_file=path)
    manifest[key] = entry
    return len(text)


# ---------------------------------------------------------------------------
# make-sample: the learner, voiced by Timbre 3
# ---------------------------------------------------------------------------

def make_sample(sample_path: Path, out: Path) -> None:
    sample = json.loads(sample_path.read_text(encoding="utf-8"))
    check_voice(sample["voice"], "learner")
    for turn in sample["turns"].values():
        check_tags(turn["answer"])
        check_tags(turn["repeat"])
    client, billable, count = TimbreClient(), 0, 0
    lead, tail = array("h", bytes(int(0.6 * REC_RATE) * 2)), array("h", bytes(int(0.8 * REC_RATE) * 2))
    for turn_id, turn in sample["turns"].items():
        for part in ("answer", "repeat"):
            audio = client.synthesize(turn[part], voice=sample["voice"], model=MODEL, language=sample["language"],
                                      audio_config=REC_AUDIO, output_file=out / f"{turn_id}_{part}.wav")
            billable += len(turn[part])
            count += 1
            rate, samples = read_wav(out / f"{turn_id}_{part}.wav")
            # Some silence before and after, as a phone app records it when the learner taps the mic.
            write_wav(out / f"{turn_id}_{part}.wav", lead + samples + tail, rate)
            print(f"  {turn_id}  {part:<6} {seconds_of(out / f'{turn_id}_{part}.wav'):4.1f}s  {turn[part]}")
    print(f"Saved {count} learner clips to {out}. Billable characters: {billable}")


# ---------------------------------------------------------------------------
# coach: every turn of the lesson
# ---------------------------------------------------------------------------

def report_markdown(lesson: dict, turns: list[dict]) -> str:
    name = lesson["learner"]["name"]
    lines = [f"# {name}: {lesson.get('course', 'spoken English')}", ""]
    for t in turns:
        lines += [f"## {t['id']}: {t['question']}", "", f"- You said: {t['heard'] or '(not heard)'}"]
        if t["feedback"]:
            lines.append(f"- Better: {t['feedback']['corrected']}")
            lines += [f"  - \"{m.get('said', '')}\" → \"{m.get('better', '')}\": {m.get('rule', '')}"
                      for m in t["feedback"]["mistakes"]]
        if t["tip_hi"]:
            lines.append(f"- टिप: {t['tip_hi']}")
        d = t["drill"]
        marked = " ".join(w["word"] if w["status"] in ("ok", "not checked") else f"**{w['word']}**" for w in d["words"])
        lines += [f"- Drill ({t['focus']}): {marked}", f"  - You said: {d['heard'] or '(not heard)'}",
                  f"  - Clear: {d['clear']} of {d['checked']} checked words"
                  + (f". Practise: {', '.join(d['practise'])}" if d["practise"] else ""), ""]
    return "\n".join(lines)


def coach(args) -> None:
    lesson = load_lesson(args.lesson)
    learner, coach_cfg = lesson["learner"], lesson["coach"]
    audio_dir = args.audio or args.lesson.parent / learner["recordings"]
    for turn in lesson["turns"]:
        for part in ("answer", "repeat"):
            if not (audio_dir / f"{turn['id']}_{part}.wav").exists():
                raise ValueError(f"{audio_dir / (turn['id'] + '_' + part + '.wav')} is missing. Run make-sample first.")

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
        missing = [t["id"] for t in lesson["turns"] if t["id"] not in replay]
        if missing:
            raise ValueError(f"{args.replay.name} has no saved correction for {', '.join(missing)}.")

    client = TimbreClient()
    voice, lang, tips = coach_cfg["voice"], coach_cfg["language"], lesson["tips_language"]
    name, say = learner["name"], lesson["say"]
    coach_dir = args.out / "coach"
    manifest_path = coach_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    billable, prisma_seconds, report, saved = 0, 0.0, [], {}
    session, gap = array("h"), array("h", bytes(int(0.6 * RATE) * 2))

    def add(path: Path) -> None:
        nonlocal session
        rate, samples = read_wav(path)
        session += resample(samples, rate, RATE) + gap

    def hear(path: Path) -> str:
        nonlocal prisma_seconds
        prisma_seconds += seconds_of(path)
        return transcribe(path, lang, client.api_key)

    billable += render(client, manifest, coach_dir / "listen.wav", say["listen"], voice, lang)
    print(f"Lesson for {name} ({learner['id']}), coach {voice}, {len(lesson['turns'])} turns:")
    for turn in lesson["turns"]:
        tid = turn["id"]
        answer_wav, repeat_wav = audio_dir / f"{tid}_answer.wav", audio_dir / f"{tid}_repeat.wav"
        q_wav = coach_dir / f"{tid}_question.wav"
        billable += render(client, manifest, q_wav, turn["question"], voice, lang)

        # 1. The answer: Prisma hears it, Evon corrects it, Timbre replies.
        heard = hear(answer_wav)
        if not heard:
            feedback, spoken = None, say["not_heard"].format(name=name)
        else:
            feedback = replay[tid] if llm is None else correct_answer(llm, usage, lesson, turn["question"],
                                                                      turn.get("grammar", "any"), heard)
            spoken = feedback["reply"]
            saved[tid] = feedback
        reply_wav, tip_wav = coach_dir / f"{tid}_reply.wav", coach_dir / f"{tid}_tip.wav"
        billable += render(client, manifest, reply_wav, spoken, voice, lang)
        # The Hindi tip is the teacher's approved sentence; Evon only decides whether this learner needs it.
        tip = turn.get("tip_hi", "") if feedback and feedback["missed_point"] else ""
        if tip:
            billable += render(client, manifest, tip_wav, tip, voice, tips)  # same coach, now in Hindi

        # 2. The drill: Timbre reads the words slowly; that reading goes to Prisma too, as the round-trip reference.
        drill = drill_text(turn["drill"])
        model_wav = coach_dir / f"{tid}_model.wav"
        billable += render(client, manifest, model_wav, f"<slow> {drill}", voice, lang)
        entry = manifest[model_wav.name]
        if "heard" not in entry:  # the same for every learner: transcribe each model reading once
            entry["heard"] = hear(model_wav)
        model_heard = entry["heard"]
        repeat_heard = hear(repeat_wav)
        check = round_trip(drill, model_heard, repeat_heard)
        if not repeat_heard:
            said = say["not_heard"].format(name=name)
        elif check["practise"]:
            said = say["practise"].format(name=name, words=", ".join(check["practise"]))
        elif check["checked"]:
            said = say["well_said"].format(name=name)
        else:
            said = ""  # Prisma couldn't hear any drill word from Timbre either: say nothing about pronunciation
        drill_wav = coach_dir / f"{tid}_drill.wav"
        if said:
            billable += render(client, manifest, drill_wav, said, voice, lang)

        print(f"  {tid}  coach    {seconds_of(q_wav):4.1f}s  {turn['question']}")
        print(f"       learner  {seconds_of(answer_wav):4.1f}s  {heard or '(nothing heard)'}")
        if feedback:
            print(f"       better          {feedback['corrected']}")
        print(f"       reply    {seconds_of(reply_wav):4.1f}s  {spoken}")
        if tip:
            print(f"       tip      {seconds_of(tip_wav):4.1f}s  {tip}")
        print(f"       drill    {seconds_of(model_wav):4.1f}s  {drill}  (Prisma heard: {model_heard})")
        print(f"       repeat   {seconds_of(repeat_wav):4.1f}s  {repeat_heard or '(nothing heard)'}")
        print(f"       check           {check['clear']}/{check['checked']} clear"
              + (f", practise: {', '.join(check['practise'])}" if check["practise"] else "")
              + (f", not checked: {', '.join(w['word'] for w in check['words'] if w['status'] == 'not checked')}"
                 if check["checked"] < len(check["words"]) else ""))

        for path in [q_wav, answer_wav, reply_wav] + ([tip_wav] if tip else []) + \
                    [coach_dir / "listen.wav", model_wav, repeat_wav] + ([drill_wav] if said else []):
            add(path)
        report.append({"id": tid, "question": turn["question"], "heard": heard, "feedback": feedback,
                       "reply": spoken, "tip_hi": tip, "focus": turn.get("focus", ""),
                       "drill": {"list": turn["drill"], "model_heard": model_heard, "heard": repeat_heard,
                                 **check, "coach_said": said}})

    args.out.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    result = {"centre": lesson.get("centre"), "course": lesson.get("course"), "learner": learner, "turns": report}
    (args.out / "report.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "report.md").write_text(report_markdown(lesson, report), encoding="utf-8")
    (args.out / "evon_turns.json").write_text(json.dumps(saved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_wav(args.out / "session.wav", session, RATE)
    print(f"Saved report.md, report.json, evon_turns.json and session.wav ({len(session) / RATE:.0f} s) to {args.out}. "
          f"Billable characters: {billable}. Prisma audio: {prisma_seconds:.1f} s. "
          f"Evon: {usage['calls']} call(s), {usage['tokens']} tokens.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("make-sample", help="voice the sample learner with Timbre 3")
    m.add_argument("--sample", type=Path, default=HERE / "sample_learner.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_learner")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    c = sub.add_parser("coach", help="run the lesson: Prisma, Evon, Timbre, then the report")
    c.add_argument("--lesson", type=Path, default=HERE / "lesson.json")
    c.add_argument("--audio", type=Path, help="folder with TURN_answer.wav and TURN_repeat.wav "
                                              "(default: the lesson's recordings folder)")
    c.add_argument("--out", type=Path, default=HERE / "out")
    c.add_argument("--llm", action=argparse.BooleanOptionalAction, default=True,
                   help="--no-llm uses the corrections saved in --replay instead of asking Evon (free)")
    c.add_argument("--replay", type=Path, default=HERE / "sample_evon_turns.json")
    args = parser.parse_args()
    if args.mode == "make-sample":
        keep_sample(args.out, HERE / "sample_learner", args.force)
        make_sample(args.sample, args.out)
    else:
        coach(args)


if __name__ == "__main__":
    run(main)
```

</details>
