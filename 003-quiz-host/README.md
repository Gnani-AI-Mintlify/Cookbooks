# Create an audio host for a quiz app

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a list of quiz questions into a folder of short spoken clips for a quiz host, with suspense pauses and real laughter, ready for an app to play.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 53 seconds of the host: the welcome, two questions, a lock-in, a correct and a wrong reaction, and the final line. All of it is made from [questions.json](questions.json).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Beginner, no coding needed to make the clips |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). The host also has English lines built in. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing to make the clips. Playing them inside your own quiz app needs a developer ([how](#use-it-in-your-app)). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Use it in your app](#use-it-in-your-app)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Next steps](#next-steps)

## What this does, in plain words

A **quiz host** is the voice that reads the questions, builds suspense and reacts to each answer, like the host of a TV quiz show.

**You give it one small file:**

| File | What's in it | Example |
|---|---|---|
| **The questions** | For each question: the question, the options, which option is right, and an optional fun fact. Also the language and the host's voice. | `"question": "भारत का राष्ट्रीय पक्षी कौन सा है?"` |

It sends every line the host needs to Gnani's text-to-speech service (called **Timbre 3**) and saves each one as its own short audio file, called a **clip**. **You get:**

| You get | What it is |
|---|---|
| **A welcome clip** | The host greets the players. |
| **A question clip for each question** | The question, then the options read out as A, B, C and so on, with a pause between each. |
| **A reveal clip for each question** | "The right answer is ..." plus your fun fact. |
| **Suspense clips** | Short lines for when a player locks in an answer ("Let's see..."). |
| **Reaction clips** | Several "correct" and "wrong" reactions, so players don't hear the same one twice in a row. |
| **Two goodbye clips** | One for a high score and one for a low score. |
| **A manifest** (`manifest.json`) | A small list of every clip and how long it is. A quiz app reads it to know which clip to play when. |

You make the clips once and ship them with your app, so the game never has to call Gnani while people are playing.

The host's lines use **audio tags**, like `<laugh>` and `<pauses>`, so the host laughs and pauses for suspense.

## Which languages does this work with?

The words come from two places: **your questions** (in [questions.json](questions.json)) and **the host's ready-made lines** (the welcome, reactions and goodbyes, which are inside the program). Both have to be in the same language, and the program has host lines for two languages:

| Set `language` in [questions.json](questions.json) to | Host lines | Write your questions in | What to expect |
|---|---|---|---|
| `hi-IN` | Hindi | **Hindi, in Hindi script**, like `भारत का राष्ट्रीय पक्षी कौन सा है?` | **Recommended.** This is what the sample uses and what was tested. |
| `en-IN` | Indian English | **English**, like `Which is the national bird of India?` | The English host lines are built in, but have **not been tested** with a real run. Listen to a short test first ([how](#try-a-one-question-test-first)). |
| Anything else, like `ta-IN` | None yet | | The program stops with `Add host lines for ta-IN to HOST_LINES first.` before anything is sent. A developer can add them ([how](#change-what-the-host-says)). **Not tested.** |

**Why is the sample in Hindi?** Quiz apps are popular with Hindi-speaking players, and Timbre 3 is built for Indian languages. So the sample is three easy Hindi general-knowledge questions, and the host reacts in Hindi with laughs, giggles and sighs.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("Bharat ka rashtriya pakshi kaun sa hai?") can be read in more than one way, so the voice may guess wrong. **Hindi typed in English letters is not recommended, and not tested.** If a Hindi question has an English word in it, write that word in Hindi script too (क्रिकेट, not "cricket").

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `mor` in English letters and it turns into `मोर` as you go. Paste the result into your questions.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_quiz_host.py](make_quiz_host.py) | **The program itself.** You run this. It also holds the host's lines (welcome, reactions and so on) in Hindi and English. | No, unless you want to change what the host says ([how](#change-what-the-host-says)) |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [questions.json](questions.json) | **The quiz:** three Hindi general-knowledge questions, the language and the host's voice. | **Yes**, to use your own questions ([how](#write-your-own-questions)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the host sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your clips and manifest are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`003-quiz-host`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**Windows:** PowerShell blocks this command by default, so first run **one** of these two. If you already chose Option B, skip this part.

**Option A: allow scripts in this window only.** Nothing changes for good. Run it again in every new window.

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
```

**Option B: allow scripts in general.** You run it once and it covers every PowerShell window you open from now on, for your Windows account only. Unsigned scripts downloaded from the internet stay blocked. To undo it later, run `Set-ExecutionPolicy -Scope CurrentUser Undefined -Force`.

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force
```

Then switch it on:

```powershell
.venv\Scripts\activate
```

**Mac:**

```bash
source .venv/bin/activate
```

**You should see** `(.venv)` at the start of the line. That means it worked.

> **Important:** every time you open a **new** terminal to use this cookbook, run **1b** again (on Windows, with Option A first, unless you chose Option B). You don't need to repeat 1a.
>
> **Windows:** if you still see "running scripts is disabled on this system", see [If something goes wrong](#if-something-goes-wrong).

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

### Step 4: Do a test run

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent to Gnani.** It tells you how many characters a real run would use.

**Windows:**

```powershell
python dry_run.py make_quiz_host.py --out out/test_quiz_host
```

**Mac:**

```bash
python3 dry_run.py make_quiz_host.py --out out/test_quiz_host
```

**You should see** one line per clip with its length in seconds, then a summary:

```text
  welcome_0          7.0s
  lock_0             4.3s
  ...
  q3_reveal          1.7s
Saved 16 clips and manifest.json to out\test_quiz_host. Characters: 990
[dry run] 16 request(s), 990 characters
```

On a Mac the folder is shown as `out/test_quiz_host`, with `/` instead of `\`. The clips in `out/test_quiz_host` are just beeps, because nothing was really sent. That's expected. The lengths are close to a real run but not exact.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python make_quiz_host.py
```

**Mac:**

```bash
python3 make_quiz_host.py
```

This takes about a minute. **You should see** one line per clip as it's made, with its length, then a summary:

```text
  welcome_0          5.8s
  lock_0             3.8s
  lock_1             4.3s
  correct_0          1.9s
  ...
Saved 16 clips and manifest.json to out/quiz_host. Characters: 990
```

### Step 6: Listen to your result

Open the `out` folder inside this folder, then the `quiz_host` folder. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **clips** (folder) | 16 short WAV files, one per clip. | Double-click any of them to play it. The names are explained below. |
| **manifest.json** | The list of clips and their lengths, for your app. | Open it in Notepad or TextEdit to look at it. Give it to your app developer with the `clips` folder. |

The clip names tell you what each one is:

| Clip name | What the host says |
|---|---|
| `welcome_0` | The welcome |
| `q1_question`, `q2_question`, ... | Question 1, 2, ... with its options |
| `lock_0`, `lock_1` | Suspense lines after the player locks in an answer |
| `correct_0` to `correct_2` | Reactions to a right answer |
| `wrong_0`, `wrong_1` | Reactions to a wrong answer |
| `q1_reveal`, `q2_reveal`, ... | "The right answer is ..." plus the fun fact |
| `final_high`, `final_low` | The goodbye for a high score and for a low score |

## Make it your own

### Write your own questions

Open [questions.json](questions.json) in any text editor (Notepad, TextEdit, VS Code) and replace the questions with your own.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The settings and fields

The file has three settings at the top, then a list of questions:

| Field | What it means | Rules |
|---|---|---|
| `language` | The language of the questions and the host. | `hi-IN` (Hindi) or `en-IN` (Indian English). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `voice` | The host's voice. | One of the [13 voices](#the-13-voices). Spelling and capital letters matter. |
| `questions` | The list of questions, inside `[` and `]`. | One `{ ... }` block per question, with a comma between blocks. |

Each question block has these fields:

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the question, like `q1`. | Used in the clip names, so give **each question a different one**, with no spaces. If two questions share an `id`, the program stops and tells you before anything is sent. |
| `question` | The question, as the host should read it. | In quotes. |
| `options` | The choices. | In quotes, separated by commas, inside `[` and `]`. Use **2 to 6** options. The host reads them as A, B, C and so on. |
| `answer` | Which option is right. | A plain number with no quotes, **counting from 0**: the first option is `0`, the second is `1`, and so on. |
| `fact` | A fun fact the host reads after the answer. | Optional. Leave it as `""` (or leave the line out) if you don't want one. |

#### Example: what the first sample question becomes

The left side is exactly what's in [questions.json](questions.json) (the first question only). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "language": "hi-IN",                                   -> Hindi host lines, Hindi voice settings
  "voice": "Harshad",                                    -> the host's voice
  "questions": [
    {
      "id": "q1",                                        -> clips are named q1_question.wav and q1_reveal.wav
      "question": "भारत का राष्ट्रीय पक्षी कौन सा है?",        -> "Question number 1." then this question
      "options": ["तोता", "मोर", "कबूतर", "मैना"],            -> read as "A. तोता", "B. मोर", "C. कबूतर", "D. मैना"
      "answer": 1,                                       -> counting from 0, so option B (मोर) is right
      "fact": "मोर को 1963 में राष्ट्रीय पक्षी घोषित किया गया था।"   -> read after "the right answer is B. मोर"
    }
  ]
}
```

The host then says, in the `q1_question` clip: "सवाल नंबर 1। *(pause)* भारत का राष्ट्रीय पक्षी कौन सा है? *(pause)* A. तोता *(pause)* B. मोर *(pause)* C. कबूतर *(pause)* D. मैना".

#### A blank template to start from

Copy this into a new file, then replace each part. This one is in English, so it uses `"language": "en-IN"`.

```json
{
  "language": "en-IN",
  "voice": "Harshad",
  "questions": [
    {
      "id": "q1",
      "question": "Which is the national bird of India?",
      "options": ["Parrot", "Peacock", "Pigeon", "Myna"],
      "answer": 1,
      "fact": "The peacock was declared the national bird in 1963."
    },
    {
      "id": "q2",
      "question": "How many things are there in a dozen?",
      "options": ["Ten", "Twelve"],
      "answer": 1,
      "fact": ""
    }
  ]
}
```

To add a question, copy one whole `{ ... }` block, put a comma after the previous block's `}`, and change the values. Keep the quotes, commas and brackets exactly as they are. **A missing comma is the most common mistake.** There is no comma after the last block or after the last field in a block.

#### Run your own quiz

To keep the sample and use a new file instead, save your quiz as, say, `my_quiz.json` in this folder and run:

**Windows:**

```powershell
python make_quiz_host.py --questions my_quiz.json --out out/my_quiz
```

**Mac:**

```bash
python3 make_quiz_host.py --questions my_quiz.json --out out/my_quiz
```

Your clips and manifest are saved in `out/my_quiz`.

To test your quiz first, put `dry_run.py` before `make_quiz_host.py`, the same way as in [Step 4](#step-4-do-a-test-run):

**Windows:**

```powershell
python dry_run.py make_quiz_host.py --questions my_quiz.json --out out/test_my_quiz
```

**Mac:**

```bash
python3 dry_run.py make_quiz_host.py --questions my_quiz.json --out out/test_my_quiz
```

#### Try a one-question test first

Before a full quiz in English or with a new voice, make a quiz with just one question, run it for real (the host's welcome, reactions and goodbyes are always made too), and listen. If it sounds right, write the rest.

### Change what the host says

The welcome, suspense, reaction, reveal and goodbye lines are inside [make_quiz_host.py](make_quiz_host.py), in a part called `HOST_LINES`. There is one set for Hindi (`hi-IN`) and one for Indian English (`en-IN`). Each moment has several versions so players don't hear the same line twice in a row:

```python
"lock": [
    "<slow> आपने जवाब लॉक कर दिया है। <pauses> देखते हैं...",
    "<slow> क्या ये सही जवाब है? <pauses> चलिए पता करते हैं।",
],
"correct": ["<laugh> बिल्कुल सही जवाब!", "<giggle> वाह! एकदम सही!", "<excited> सही जवाब! शानदार!"],
"wrong": ["<sigh> ओह, ये सही जवाब नहीं है।", "<whispers> इस बार नहीं। कोई बात नहीं, अगला सवाल आपका है।"],
```

| Moment | Name in `HOST_LINES` | Clips it makes |
|---|---|---|
| Welcome | `welcome` | `welcome_0`, `welcome_1`, ... (one per version) |
| Start of each question | `question` | Part of every `q1_question` clip. `{n}` becomes the question number and `{question}` the question. |
| Lock-in suspense | `lock` | `lock_0`, `lock_1`, ... |
| Right answer | `correct` | `correct_0`, `correct_1`, ... |
| Wrong answer | `wrong` | `wrong_0`, `wrong_1`, ... |
| The reveal | `reveal` | Every `q1_reveal` clip. `{letter}`, `{answer}` and `{fact}` are filled in from your question. |
| Goodbyes | `final_high`, `final_low` | `final_high` (`{total}` becomes the number of questions) and `final_low` |

You can change the words inside the quotes, or add another version to a list. **Keep the words in curly brackets** like `{n}` exactly as they are. To host in another language, a developer can add a new set, such as `"ta-IN"`, with the same structure. This means editing the program, so **make a copy of the file first.**

### Change the host's voice

Change `voice` in [questions.json](questions.json) to another name from this list.

#### The 13 voices

Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). A host carries a whole session, so pick an expressive voice and test a few questions before you commit.

### Add feelings with audio tags

The host's lines use tags in angle brackets, like `<laugh>`. The effect lasts until the next tag or the end of the clip. Each question also gets a `<pauses>` between its options, so players have time to think. You can put tags in your own questions and facts too.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is sent**.

### Audio tag tips for a quiz host

- **`<pauses>` inside the lock-in line is the suspense.** It adds roughly half a second, so use it twice in a row for a longer beat.
- **Rotate reaction tags** (`<laugh>`, `<giggle>`, `<excited>`) across versions so the host sounds fresh across a session.
- **Keep wrong-answer lines kind.** `<whispers>` and `<sigh>` land as encouragement, while a loud reaction to a wrong answer feels like mockery.

## Use it in your app

This part is for whoever builds the quiz app. Copy the `clips` folder and `manifest.json` into the app. The app plays clips in this order: question, a suspense line, then a correct or wrong reaction, then the reveal. To pick a different reaction each time, it chooses any clip whose name starts with, say, `correct_`:

```javascript
const pick = (prefix) => {
  const keys = Object.keys(manifest.clips).filter((k) => k.startsWith(prefix));
  return manifest.clips[keys[Math.floor(Math.random() * keys.length)]].file;
};

play(manifest.clips[`${q.id}_question`].file);
// player answers
play(pick("lock_"));
play(isCorrect ? pick("correct_") : pick("wrong_"));
play(manifest.clips[`${q.id}_reveal`].file);
```

## If something goes wrong

The program checks your files before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Add host lines for ta-IN to HOST_LINES first.` | The `language` in [questions.json](questions.json) has no host lines yet. | Use `hi-IN` or `en-IN`, or [add host lines](#change-what-the-host-says) for that language. |
| `Error: Question q1 has 7 options; use 2 to 6.` | A question has too many or too few options. | Give it between 2 and 6 options. |
| `Error: Question q1: "answer" must be the 0-based position of the right option.` | `answer` points past the end of the options. | Count from 0: the first option is `0`. See [the fields](#the-settings-and-fields). |
| `Error: Question q1: "answer" must be a number without quotes` | `answer` has quotes around it, like `"answer": "1"`. | Remove the quotes: `"answer": 1`. |
| `Error: Missing field 'voice' in an input file.` | A field is missing from [questions.json](questions.json). | Add the field named in the message. Every quiz needs `language`, `voice` and `questions`, and every question needs `id`, `question`, `options` and `answer`. |
| `Error: Expecting ',' delimiter` or `Error: Expecting property name enclosed in double quotes` | [questions.json](questions.json) has a missing or extra comma, or a missing quote. The message gives the line number. | Compare that line with [the template](#a-blank-template-to-start-from): a comma between fields and between question blocks, none after the last one. |
| `Error: 'utf-8' codec can't decode byte` | The file was saved in a format other than plain text UTF-8. | Save it again as plain text, UTF-8 (in TextEdit, choose **Format > Make Plain Text** first). |
| `Error: File not found: my_quiz.json` | The program can't find your quiz file. | Check the file is in this folder and the name after `--questions` matches it exactly. |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in the host lines or your questions is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `'Harshad ' is not a voice this cookbook uses` | The voice name in [questions.json](questions.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Two questions have the id 'q1'.` | Two questions share the same `id`. | Give every question a different `id`. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice reads Hindi words like English | The questions are Hindi typed in English letters. | Write Hindi in Hindi script. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  A[questions.json] --> B[Write every<br/>host line]
  B --> C[Send each line<br/>to Timbre 3]
  C --> D[clips/*.wav]
  C --> E[manifest.json]
  D --> F[your app]
  E --> F
```

Reading it left to right:

1. **questions.json** is the file you give it.
2. **Write every host line.** The program mixes your questions with the host's ready-made lines: the welcome, each question with its options, the reveals, the reactions and the goodbyes. It then checks every tag and every question before anything is sent.
3. **Send each line to Timbre 3.** Each line goes to Gnani's service on its own, in the host's voice, and comes back as a short audio clip.
4. **clips/*.wav** Each clip is saved as its own file, named after what it is.
5. **manifest.json** lists every clip and its length.
6. **Your app** plays the clips, using the manifest to find them.

## For developers: how the code works

Everything is in one file, [make_quiz_host.py](make_quiz_host.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. (REST means one request in, one finished audio file back.) It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the clip's text, runs `make_quiz_host.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the char_count character count. |
| `AUDIO` | The output format: 24 kHz WAV, small enough for a mobile app. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that runs before anything is sent. |
| `seconds_of()` | Measures how long a clip is, for the manifest. |
| `HOST_LINES`, `LETTERS` | The host's lines in `hi-IN` and `en-IN`, and the option letters A to F. |
| `build_script()` | Turns the quiz into `{clip_id: text}` for every clip the app needs. |
| `main()` | Checks the questions and tags, renders each clip and writes `manifest.json`. |

### Step 1: Write your questions

```json questions.json
{
  "language": "hi-IN",
  "voice": "Harshad",
  "questions": [
    {
      "id": "q1",
      "question": "भारत का राष्ट्रीय पक्षी कौन सा है?",
      "options": ["तोता", "मोर", "कबूतर", "मैना"],
      "answer": 1,
      "fact": "मोर को 1963 में राष्ट्रीय पक्षी घोषित किया गया था।"
    }
  ]
}
```

`answer` is the index of the right option (counting from 0). `fact` is optional and is read after the reveal. Each question can have 2 to 6 options, and the script stops with a clear message if there are more.

### Step 2: Give the host a personality

Host lines live in one dictionary per language, with several variants for each moment so players don't hear the same reaction twice in a row. This is where the tags do their work.

```python
"lock": [
    "<slow> आपने जवाब लॉक कर दिया है। <pauses> देखते हैं...",
    "<slow> क्या ये सही जवाब है? <pauses> चलिए पता करते हैं।",
],
"correct": ["<laugh> बिल्कुल सही जवाब!", "<giggle> वाह! एकदम सही!", "<excited> सही जवाब! शानदार!"],
"wrong": ["<sigh> ओह, ये सही जवाब नहीं है।", "<whispers> इस बार नहीं। कोई बात नहीं, अगला सवाल आपका है।"],
```

Hindi and Indian English lines are included. Add a key such as `"ta-IN"` with the same structure to host in another language.

### Step 3: Read the options with breathing room

Each question clip reads the question, pauses, then reads the options with a `<pauses>` between each one so players have time to think.

```python
options = " <pauses> ".join(f"{LETTERS[i]}. {opt}" for i, opt in enumerate(q["options"]))
clips[f"{q['id']}_question"] = lines["question"].format(n=n, question=q["question"]) + " <pauses> " + options
```

### Step 4: Render the clips and write the manifest

Every request names the Timbre 3 model, set once as `MODEL` at the top of the script. 24 kHz keeps the files small for a mobile app.

```python
audio = client.synthesize(
    text, voice=quiz["voice"], model=MODEL, language=quiz["language"],
    audio_config=AUDIO, output_file=path,
)
manifest["clips"][clip_id] = {"file": f"clips/{path.name}", "seconds": round(seconds_of(audio), 2)}
```

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--questions` | `questions.json` | The quiz file |
| `--out` | `out/quiz_host` | The folder to save `clips/` and `manifest.json` in |

Defaults are found next to the script, so it runs from any folder.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Radio and audio ad variant generator**, to give the same host voice a sponsor read
- **Indic character bot**, for a host that answers in real time

<details>
<summary><strong>Full script</strong> (the whole of make_quiz_host.py, for reading on the web)</summary>

```python make_quiz_host.py
"""Render every line a quiz app's host needs, plus a manifest the app can read.

Usage:
    python3 make_quiz_host.py --questions questions.json --out out/quiz_host
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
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

        if voice not in VOICES:  # names are case-sensitive; checking here avoids a half-finished run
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

AUDIO = AudioConfig(sample_rate=24000)  # small files for a mobile app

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


def seconds_of(wav_bytes: bytes) -> float:
    with wave.open(io.BytesIO(wav_bytes)) as w:
        return w.getnframes() / w.getframerate()


# Host lines. Several variants per moment so players don't hear the same line twice in a row.
HOST_LINES = {
    "hi-IN": {
        "welcome": ["<laugh> नमस्ते दोस्तों! क्विज़ टाइम में आपका स्वागत है। <pauses> तो चलिए, शुरू करते हैं!"],
        "question": "सवाल नंबर {n}। <pauses> {question}",
        "lock": [
            "<slow> आपने जवाब लॉक कर दिया है। <pauses> देखते हैं...",
            "<slow> क्या ये सही जवाब है? <pauses> चलिए पता करते हैं।",
        ],
        "correct": ["<laugh> बिल्कुल सही जवाब!", "<giggle> वाह! एकदम सही!", "<excited> सही जवाब! शानदार!"],
        "wrong": ["<sigh> ओह, ये सही जवाब नहीं है।", "<whispers> इस बार नहीं। कोई बात नहीं, अगला सवाल आपका है।"],
        "reveal": "सही जवाब है, {letter}. {answer}। {fact}",
        "final_high": "<excited> क्या बात है! आपने {total} में से ज़्यादातर सवाल सही किए। आप तो चैंपियन हैं!",
        "final_low": "<giggle> अच्छा खेले! अगली बार और भी बेहतर होगा। फिर मिलते हैं!",
    },
    "en-IN": {
        "welcome": ["<laugh> Hello and welcome to Quiz Time! <pauses> Let's get started."],
        "question": "Question number {n}. <pauses> {question}",
        "lock": [
            "<slow> You've locked your answer. <pauses> Let's see...",
            "<slow> Is that the right answer? <pauses> Let's find out.",
        ],
        "correct": ["<laugh> That's absolutely right!", "<giggle> Spot on!", "<excited> Correct! Brilliant!"],
        "wrong": ["<sigh> Oh, that's not the one.", "<whispers> Not this time. No worries, the next one is yours."],
        "reveal": "The right answer is {letter}. {answer}. {fact}",
        "final_high": "<excited> What a game! You got most of the {total} questions right. Champion!",
        "final_low": "<giggle> Well played! You'll get even more next time. See you soon!",
    },
}
LETTERS = "ABCDEF"  # up to six options per question


def build_script(quiz: dict) -> dict[str, str]:
    """Return {clip_id: text} for every clip the app needs."""
    lines = HOST_LINES[quiz["language"]]
    clips: dict[str, str] = {}
    for kind in ("welcome", "lock", "correct", "wrong"):
        for i, text in enumerate(lines[kind]):
            clips[f"{kind}_{i}"] = text
    total = len(quiz["questions"])
    clips["final_high"] = lines["final_high"].format(total=total)
    clips["final_low"] = lines["final_low"]
    for n, q in enumerate(quiz["questions"], start=1):
        options = " <pauses> ".join(f"{LETTERS[i]}. {opt}" for i, opt in enumerate(q["options"]))
        clips[f"{q['id']}_question"] = lines["question"].format(n=n, question=q["question"]) + " <pauses> " + options
        clips[f"{q['id']}_reveal"] = lines["reveal"].format(
            letter=LETTERS[q["answer"]], answer=q["options"][q["answer"]], fact=q.get("fact", "")
        ).strip()
    return clips


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--questions", type=Path, default=HERE / "questions.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/quiz_host")
    args = parser.parse_args()

    quiz = json.loads(args.questions.read_text(encoding="utf-8"))
    if quiz["language"] not in HOST_LINES:
        raise ValueError(f"Add host lines for {quiz['language']} to HOST_LINES first.")
    seen = set()
    for q in quiz["questions"]:
        if q["id"] in seen:
            raise ValueError(f"Two questions have the id {q['id']!r}. Give every question a different id.")
        seen.add(q["id"])
        if not 2 <= len(q["options"]) <= len(LETTERS):
            raise ValueError(f"Question {q['id']} has {len(q['options'])} options; use 2 to {len(LETTERS)}.")
        if not isinstance(q["answer"], int) or isinstance(q["answer"], bool):
            raise ValueError(f"Question {q['id']}: \"answer\" must be a number without quotes, like \"answer\": 1.")
        if not 0 <= q["answer"] < len(q["options"]):
            raise ValueError(f"Question {q['id']}: \"answer\" must be the 0-based position of the right option.")
    clips = build_script(quiz)
    for text in clips.values():
        check_tags(text)

    client = TimbreClient()
    manifest = {"voice": quiz["voice"], "language": quiz["language"], "clips": {}}
    char_count = 0
    for clip_id, text in clips.items():
        path = args.out / "clips" / f"{clip_id}.wav"
        audio = client.synthesize(
            text, voice=quiz["voice"], model=MODEL, language=quiz["language"],
            audio_config=AUDIO, output_file=path,
        )
        char_count += len(text)
        manifest["clips"][clip_id] = {"file": f"clips/{path.name}", "seconds": round(seconds_of(audio), 2)}
        print(f"  {clip_id:<16} {manifest['clips'][clip_id]['seconds']:>5.1f}s")

    # The app picks a random variant per moment, e.g. any key starting with "correct_".
    (args.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(clips)} clips and manifest.json to {args.out}. Characters: {char_count}")


if __name__ == "__main__":
    run(main)
```

</details>
