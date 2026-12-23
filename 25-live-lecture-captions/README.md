# Live lecture captions

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Show what a teacher is saying as large live text on a projector or TV, with the chapter's subject words highlighted.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the first 47 seconds of the sample Hindi physics lecture on refraction that this cookbook captions, read by the voice Kalpana over classroom fan noise.

| | |
|---|---|
| **Time needed** | About 25 minutes the first time |
| **Cost** | About ₹0.49 to caption the sample (88.5 seconds of audio) |
| **Difficulty** | Intermediate. You run one command, but you also use a web page, a second screen, and settings files for your own classes. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी), with English subject words mixed in. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | A web browser. A projector or TV is optional ([how](#4-a-web-browser-and-a-projector-or-tv-if-you-want-one)). **No microphone:** the sample uses a ready-made recording. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Use it in a real classroom](#use-it-in-a-real-classroom)
9. [Prisma tips for lecture captions](#prisma-tips-for-lecture-captions)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Accessibility](#accessibility)
14. [Privacy](#privacy)
15. [Cost](#cost)
16. [Next steps](#next-steps)

## What this does, in plain words

Students who are deaf or hard of hearing, students who don't speak the language of instruction at home, and anyone sitting near a noisy ceiling fan can follow what the teacher says if it is **written on a screen as they speak**.

This program does that. It sends the classroom sound to Gnani's live speech-to-text service (called **Prisma realtime**) as it happens, and gets back the words a moment after each sentence. It shows them on a web page made for a projector: big white text on black, the newest line at the bottom, and the chapter's subject words in yellow.

**You give it:**

| What | What's in it | Example |
|---|---|---|
| **A lecture recording** | The teacher speaking. A sample is included. | [sample_lecture.wav](sample_lecture.wav) (88 seconds, Hindi) |
| **The chapter settings** | The title on the screen, the language, a one-line English description, and the subject words to expect. | [class.json](class.json) |
| **The syllabus** (once per chapter, optional) | Your chapter outline. Evon picks the subject words out of it. | [syllabus.md](syllabus.md) |

Subject words like अपवर्तनांक or स्नेल का नियम are what a speech-to-text service usually gets wrong. So, once per chapter, the program asks **Evon**, Gnani's AI writing model, to pick those words out of your syllabus. Prisma is then told to expect them. These expected words are called **keyterms**.

A Prisma connection lasts at most 15 minutes, and a class period is longer. The program **quietly opens a new connection in a pause every 14 minutes**, so the captions never stop.

**You get:**

| You get | What it is |
|---|---|
| **The captions page** | Live captions in your web browser, ready for a projector. |
| **lecture.srt** | The standard subtitle file type, to put on the class recording. |
| **lecture_notes.md** | Notes for students: which subject words came up and when, and the whole lecture written out. |

There's **no live microphone** in this cookbook. Instead you use a recording, which the program plays to Prisma at normal speaking speed, exactly as a microphone would. The sample lecture was made with Gnani's text-to-speech service (called **Timbre 3**), so no real class is recorded. See [Use it in a real classroom](#use-it-in-a-real-classroom) for what a live microphone needs.

## Why is the sample in Hindi?

**Why Hindi?** Many schools in India teach in Hindi medium, and Timbre 3 and Prisma are built for Indian languages. So the sample is a Class 10 science period on refraction, taught in Hindi the way a real teacher would: with English names for some terms ("अपवर्तनांक, यानी refractive index").

**Why Hindi script and not English letters?** The voice that read the sample lecture reads exactly what is written. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. Prisma also writes Hindi captions in Hindi script, so the keyterms in [class.json](class.json) are in Hindi script too, plus a list of the English names.

**What was tested.** The sample lecture was captioned for real in Hindi (`hi-IN`). English terms the teacher said came back in English letters (`refraction`, `Snell का नियम`), and numbers came back as digits (`1.5`, `1.33`).

**What the class can be taught in, and what to expect:**

| Language of the class | Set `language` in [class.json](class.json) to | What to expect |
|---|---|---|
| **Hindi** (with some English terms) | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **English** | `en-IN` (Indian English) | **Not tested** with this cookbook. |
| **Another Indian language**, such as Tamil or Marathi | `ta-IN`, `mr-IN` and so on | **Not tested** with this cookbook. Use the same code with `--language` when you [make the keyterms](#step-7-optional-turn-your-syllabus-into-keyterms), and keep the English terms list: it helps in every language. |

**Use one language code only.** The live service expects one language per class.

**One thing must be in English letters:** the `topic` in [class.json](class.json). It is sent in a way that can't carry Hindi letters, and the program stops with a clear message if it finds any. Titles, keyterms and the syllabus can be in any script.

**If you remake the sample lecture** with [lecture.json](lecture.json), write Hindi in Hindi script (tested). Hindi typed in English letters ("namaste bachchon") is **not recommended and not tested**, because the voice may read it like English. The sample keeps a few English terms in English letters inside Hindi sentences (`refraction`, `refractive index`), and that worked.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `apvartan` in English letters and it turns into `अपवर्तन` as you go.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [lecture_captions.py](lecture_captions.py) | **The program itself.** You run this. It has three commands: `caption` (show live captions), `keyterms` (read the syllabus) and `make-lecture` (make the sample lecture). | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [captions.html](captions.html) | **The captions page** the projector shows. The program serves it to your web browser. | No |
| [class.json](class.json) | **The settings for one chapter:** the title on the screen, the language, a short English description, and the subject words (keyterms). Made from the syllabus by Evon, then yours to edit. | Yes, for each chapter ([how](#edit-the-chapter-settings)) |
| [syllabus.md](syllabus.md) | A sample syllabus: a Class 10 science chapter outline, in Hindi with some English terms in brackets. | Only to use your own syllabus ([how](#step-7-optional-turn-your-syllabus-into-keyterms)) |
| [sample_lecture.wav](sample_lecture.wav) | **The sample lecture recording** the program captions (88 seconds, Hindi, with fan noise). | No |
| [lecture.json](lecture.json) | The words of the sample lecture, the voice that reads it, and the pause between paragraphs. Only used by `make-lecture`. | Only to make a different sample ([how](#change-the-sample-lecture)) |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | The start of the sample lecture, so you can hear it. | No |
| `out/` | Appears after your first run. The SRT file, the notes and a list of every caption are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need four things. If you have already done the first three for another cookbook, read [point 4](#4-a-web-browser-and-a-projector-or-tv-if-you-want-one), then skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.11 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

Only the `keyterms` step needs **Evon access** (LLM access). The sample already has its keyterms, so you can caption it without Evon. The key stays in the program; the captions page never sees it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`25-live-lecture-captions`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every command in this guide is typed into it.

> **Mac only:** keep this folder somewhere like a `Projects` folder in your home folder, not in Downloads, Desktop or Documents. macOS can block Python from reading files in those three.

### 4. A web browser, and a projector or TV if you want one

The captions page opens in your normal web browser (Chrome, Edge, Firefox or Safari). **You can try everything on your laptop screen alone first.** To show it to a room:

| What to do | Windows | Mac |
|---|---|---|
| **Connect the screen** | Plug the laptop into the projector or TV with its cable. | Same. |
| **Choose how to show it** | Press **Windows key + P** and choose **Duplicate** (the same picture on both) or **Extend** (the projector becomes a second screen; drag the browser window onto it). | Open **System Settings > Displays** and choose to mirror or extend. |
| **Fill the screen** | Click on the captions page and press **F11**. Press it again to leave. | Click on the captions page and press **Ctrl + Cmd + F**. Press it again to leave. |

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

This captions the sample lecture against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.**

**Windows:**

```powershell
python dry_run.py lecture_captions.py caption --no-browser --session-minutes 0.5 --out out/test_captions
```

**Mac:**

```bash
python3 dry_run.py lecture_captions.py caption --no-browser --session-minutes 0.5 --out out/test_captions
```

| Part of the command | Why it's there |
|---|---|
| `--no-browser` | Skips the captions page for this test. |
| `--session-minutes 0.5` | Opens a new Prisma connection every half minute instead of every 14, so you can see the hand-over happen in the short sample. |
| `--out out/test_captions` | Keeps the test files apart from your real ones. |

It takes about 90 seconds, because it plays the whole lecture at normal speed. **You should see:**

```text
Streaming sample_lecture.wav (87.5 s at 16000 Hz) to prisma-v3.0 in real time, with 68 keyterms:
  00:01.2  +0.8s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  00:05.9  +0.8s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  00:32.1  -- session 2 took over in a pause (session 1 closing)
  00:20.5  +0.8s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
  ...
  01:04.0  -- session 3 took over in a pause (session 2 closing)
  ...
  01:17.0  +0.8s  यह ड्राई रन का नमूना ट्रांसक्रिप्ट है।
Saved 8 captions to out\test_captions\captions.jsonl, out\test_captions\lecture.srt, out\test_captions\lecture_notes.md.
Caption delay after the teacher paused: median 0.8 s, max 0.8 s. Audio streamed to Prisma: 88.5 s in 3 session(s)
[dry run] 4 request(s), 0 billable characters, 88.5 s of audio streamed to Prisma
```

(On a Mac the paths show with `/` instead of `\`.)

Every caption is the same made-up sentence ("this is a sample dry-run transcript"). That's expected: the pretend service doesn't really listen. The test only checks that everything on your computer is set up right. `88.5 s of audio streamed` tells you what a real run would send.

The `keyterms` step can't be tested for free, because the pretend service can't stand in for Evon.

### Step 5: Show live captions for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python lecture_captions.py caption --session-minutes 0.5
```

**Mac:**

```bash
python3 lecture_captions.py caption --session-minutes 0.5
```

This costs about ₹0.49. Your web browser opens the captions page at `http://127.0.0.1:8765`. (That address means "this computer"; nothing is on the internet.) The page says "Waiting for the class to start..." for a moment, then captions appear as the lecture plays, in real time, for about 90 seconds. `--session-minutes 0.5` makes the hand-over happen twice in the short sample so you can see it; **in class, leave it out**.

**You should see** each caption in the terminal too: when it was said, how long after the teacher's pause it appeared, and the words. From a real run:

```text
Captions page: http://127.0.0.1:8765
Streaming sample_lecture.wav (87.5 s at 16000 Hz) to prisma-v3.0 in real time, with 68 keyterms:
  00:01.0  +1.0s  नमस्ते बच्चों।
  00:02.9  +1.3s  आज हम 10th कक्षा के विज्ञान का अध्याय 10 आगे बढ़ाएंगे: प्रकाश, परावर्तन तथा अपवर्तन। पिछली बार हमने परावर्तन पढ़ा था, आज अपवर्तन की बात करेंगे।
  00:32.1  -- session 2 took over in a pause (session 1 closing)
  00:17.1  +0.4s  जब प्रकाश की किरण हवा से काँच में जाती हैं, तो वो अपनी दिशा बदल लेती हैं। इसी को अपवर्तन कहते हैं। अंग्रेज़ी में refraction ऐसा इसलिए होता है, क्योंकि अलग-अलग माध्यम में प्रकाश की चाल अलग होती है।
  00:33.5  +1.4s  अब ये परिभाषा लिख लीजिए: किसी माध्यम का अपवर्तनांक, यानी refractive index। निर्वात में प्रकाश की चाल और उस माध्यम में प्रकाश की चाल का अनुपात होता है।
  00:47.8  +1.5s  निर्वात में प्रकाश की चाल 3.10^8 मीटर प्रति सेकंड है। काँच का अपवर्तनांक लगभग 1.5 होता है और पानी का 1.33।
  01:04.0  -- session 3 took over in a pause (session 2 closing)
  01:02.1  +0.8s  अपवर्तन के 2 नियम हैं।
  01:03.1  +1.4s  दूसरे नियम को Snell का नियम कहते हैं। आपत्तन कोण की जा और अपवर्तन कोण की जा का अनुपात एक स्थिरांक होता है।
  01:14.3  +1.3s  घर पर एक मज़ेदार प्रयोग कीजिए। पानी से भरे glass में एक pencil डालिए, pencil मुड़ी हुई दिखेगी। यहीं अपवर्तन है। कल हम उत्तल lens और focus दूरी पढ़ेंगे।
Saved 8 captions to out/captions.jsonl, out/lecture.srt, out/lecture_notes.md.
Caption delay after the teacher paused: median 1.3 s, max 1.5 s. Audio streamed to Prisma: 88.5 s in 3 session(s)
The captions page stays open until you press Ctrl+C.
```

Captions appear **about a second after the teacher pauses**: 0.8 seconds of that is the silence Prisma waits for, to be sure the sentence has ended. The first hand-over came in the gap between two paragraphs. The second came in the short pause after "अपवर्तन के दो नियम हैं।", so that sentence became a caption of its own: nothing was lost. Captions from a closing connection can print just after the hand-over line, which is why the times above aren't in order; the page and the files sort them.

**Using the captions page.** The buttons at the top:

| Button | What it does |
|---|---|
| **A−** and **A+** | Make the text smaller or bigger. |
| **Light / dark** | Switches between white text on black and black text on white. |
| **Show all** | Lets you scroll back through the whole lecture. Press **Live view** to go back. |

Text size and light or dark are remembered in that browser. Someone who opens the page late still gets every caption so far. When the lecture ends, the top of the page says "Class ended. Use 'Show all' to scroll back."

**When you're done,** click the terminal and press **Ctrl + C** (on Windows and Mac). It prints `Closed the captions page.` and the page stops working. You can close the browser tab.

### Step 6: Read the files from after class

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **lecture.srt** | Subtitles for the class recording. Captions never overlap, and short ones stay up long enough to read. | Any text editor, or load it in a video player such as VLC with the recording. |
| **lecture_notes.md** | Notes for students: the subject words that came up with the times they were said, then the whole lecture. | Any text editor (Notepad, TextEdit, VS Code). |
| `captions.jsonl` | Every caption, one per line, with its start, end, delay and connection number, for other programs. | You don't need it. |

`lecture_notes.md` from the real run starts like this:

```markdown
## Syllabus terms in this lecture

- **अपवर्तनांक**: 00:33.5, 00:47.8
- **refraction**: 00:17.1
- **refractive index**: 00:33.5
```

### Step 7 (optional): Turn your syllabus into keyterms

The sample already has [class.json](class.json), so you only need this for a new chapter. It sends your syllabus to Evon once, and Evon lists the subject words in two forms: in the class language's own script, and in English, because teachers in India switch between them ("अपवर्तनांक, यानी refractive index"). It also writes a one-line English description of the class (the `topic`). It costs about 1,100 Evon tokens, well under ₹0.10.

**Where to type this:** the same terminal, with `(.venv)` at the start of the line. This step **can't be tested for free**.

**7a. Make the keyterms.** Save the result to a new file, so the sample `class.json` that comes with this cookbook stays as it is:

**Windows:**

```powershell
python lecture_captions.py keyterms --title "कक्षा 10 विज्ञान · प्रकाश: अपवर्तन" --out out/class.json
```

**Mac:**

```bash
python3 lecture_captions.py keyterms --title "कक्षा 10 विज्ञान · प्रकाश: अपवर्तन" --out out/class.json
```

**You should see** the terms in groups of six, the topic, and a summary. From a real run:

```text
  परावर्तन · परावर्तन के नियम · आपतन कोण · परावर्तन कोण · अभिलंब · गोलीय दर्पण
  ...
  स्नेल का नियम · अपवर्तनांक · निरपेक्ष अपवर्तनांक · सापेक्ष अपवर्तनांक · प्रकाशिक सघन माध्यम · प्रकाशिक विरल माध्यम
  ...
  magnification · refraction · speed in vacuum · laws of refraction · Snell's law · refractive index
  ...
  power of a lens · dioptre
Topic: This class covers reflection and refraction of light, including laws, spherical mirrors, lenses, and refractive indices.
Saved 68 keyterms to class.json. Evon: 1 call, 1132 tokens
```

That run made the sample `class.json`. Yours names the file you gave `--out`.

> **The program keeps `class.json` safe.** If you leave out `--out`, it stops before it sends anything and says `class.json is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`. Running the command again with the same `--out` file replaces Evon's keyterms in that file, but keeps your `title` and `extra_keyterms`.

**Read the new file before class: it's yours to edit** ([how](#edit-the-chapter-settings)).

**7b. Caption with it:**

**Windows:**

```powershell
python lecture_captions.py caption --context out/class.json
```

**Mac:**

```bash
python3 lecture_captions.py caption --context out/class.json
```

**For your own syllabus,** save it as a text or Markdown file in this folder, for example `my_syllabus.md` ([what to put in it](#write-your-own-syllabus)), then make its keyterms:

**Windows:**

```powershell
python lecture_captions.py keyterms --syllabus my_syllabus.md --title "Class 9 Maths: Polynomials" --out out/polynomials.json
```

**Mac:**

```bash
python3 lecture_captions.py keyterms --syllabus my_syllabus.md --title "Class 9 Maths: Polynomials" --out out/polynomials.json
```

And caption your own recording with them:

**Windows:**

```powershell
python lecture_captions.py caption --audio my_lecture.wav --context out/polynomials.json --out out/polynomials
```

**Mac:**

```bash
python3 lecture_captions.py caption --audio my_lecture.wav --context out/polynomials.json --out out/polynomials
```

If the class is taught in another language, add `--language` to the `keyterms` command, for example `--language ta-IN` for Tamil or `--language mr-IN` for Marathi (not tested).

### Step 8 (optional): Make a new sample lecture

The folder already has `sample_lecture.wav`, so you only need this if you change [lecture.json](lecture.json). `make-lecture` has Timbre 3 read the lecture as the teacher, at 16 kHz (the sound quality a clip-on or USB microphone sends), leaves 1.5 seconds between paragraphs for writing on the board, and adds steady fan noise under everything. A real class recording has students' voices in it, so a made-up one is safer to test with.

**Where to type this:** the same terminal, with `(.venv)` at the start of the line.

**8a. Test it for free first.** This writes a beep file to `out/test_lecture.wav`, so your real `sample_lecture.wav` is not touched:

**Windows:**

```powershell
python dry_run.py lecture_captions.py make-lecture --out out/test_lecture.wav
```

**Mac:**

```bash
python3 dry_run.py lecture_captions.py make-lecture --out out/test_lecture.wav
```

**You should see** one line per paragraph (where it starts in the recording, how long it is, and its first words), then a summary:

```text
    1.0s  13.4s  नमस्ते बच्चों। <pauses> आज हम दसवीं कक्षा के विज्ञान का अध्य
   15.9s  15.5s  जब प्रकाश की किरण हवा से काँच में जाती है, तो वह अपनी दिशा ब
  ...
   72.8s  13.4s  <excited> घर पर एक मज़ेदार प्रयोग कीजिए! <pauses> पानी से भर
Saved out\test_lecture.wav (87.8 s, 16 kHz mono, voice Kalpana). Billable characters: 972
[dry run] 6 request(s), 972 billable characters
```

**8b. Make it for real.** This costs 972 characters, about ₹1.75. Save it under a new name, so the `sample_lecture.wav` that comes with this cookbook stays as it is:

**Windows:**

```powershell
python lecture_captions.py make-lecture --out out/sample_lecture.wav
```

**Mac:**

```bash
python3 lecture_captions.py make-lecture --out out/sample_lecture.wav
```

From the real run that made the sample (yours names the file you gave `--out`):

```text
    1.0s  14.5s  नमस्ते बच्चों। <pauses> आज हम दसवीं कक्षा के विज्ञान का अध्य
   17.0s  14.9s  जब प्रकाश की किरण हवा से काँच में जाती है, तो वह अपनी दिशा ब
  ...
   74.3s  11.8s  <excited> घर पर एक मज़ेदार प्रयोग कीजिए! <pauses> पानी से भर
Saved sample_lecture.wav (87.5 s, 16 kHz mono, voice Kalpana). Billable characters: 972
```

> **The program keeps `sample_lecture.wav` safe.** If you leave out `--out`, it stops before it sends anything and says `sample_lecture.wav is the sample that comes with this cookbook, so it was not replaced`. To replace the sample on purpose, add `--force`.

**8c. Caption your new lecture:**

**Windows:**

```powershell
python lecture_captions.py caption --audio out/sample_lecture.wav --out out/new_lecture
```

**Mac:**

```bash
python3 lecture_captions.py caption --audio out/sample_lecture.wav --out out/new_lecture
```

## Make it your own

### Edit the chapter settings

Open [class.json](class.json) in any text editor (Notepad, TextEdit, VS Code). The left side is what's in the file (shortened with `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "title": "कक्षा 10 विज्ञान · प्रकाश: अपवर्तन",               -> shown at the top of the page and the notes
  "language": "hi-IN",                                      -> the language the class is taught in
  "topic": "This class covers reflection and ...",          -> one or two sentences, in English letters
  "keyterms": ["परावर्तन", "परावर्तन के नियम", ...],           -> Evon's list of subject words
  "extra_keyterms": [],                                     -> your own list, never overwritten
  "source": "syllabus.md"                                   -> only a note
}
```

| Setting | What it means | Rules |
|---|---|---|
| `title` | Shown at the top of the captions page and the notes. | Any script. |
| `language` | The language the class is taught in. `hi-IN` means Hindi. | **One** language code only. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| `topic` | One or two sentences about the class. It helps Prisma guess unclear words. | **English letters only**: it is sent in a way that can't carry Hindi letters. |
| `keyterms` | Evon's list of subject words. Delete everyday words Evon kept (पानी, glass): they don't need help, and a long list can pull other words towards them. | Each term 1 to 4 words, at most 40 characters. Longer ones and repeats are skipped. |
| `extra_keyterms` | Your own list, which the `keyterms` step never overwrites. Put anything the syllabus doesn't name here: your own name, the school, a term you always use, such as ज्या (sine). | Same as `keyterms`. Up to 200 words in total are used, yours first. |
| `source` | The syllabus file it was made from. | Only a note. |

Every word in `keyterms` and `extra_keyterms` is also **highlighted in yellow** on the captions page.

**Rules for the file:** keep the curly and square brackets, the quotes around every name and value, and the commas between items (but not after the last item in a list).

#### A blank template to start from

You can also write a chapter file by hand, with no Evon at all. Copy this into a new file such as `chapter_polynomials.json` in this folder, then replace each part:

```json
{
  "title": "Class 9 Maths: Polynomials",
  "language": "hi-IN",
  "topic": "This class introduces polynomials: terms, coefficients, degree, zeroes of a polynomial and the remainder theorem.",
  "keyterms": ["बहुपद", "गुणांक", "घात", "शून्यक", "शेषफल प्रमेय", "polynomial", "coefficient", "degree", "remainder theorem"],
  "extra_keyterms": []
}
```

Then caption with it by passing `--context chapter_polynomials.json` to `caption`. **To keep one file per chapter,** save copies like `chapter_11.json` and pass `--context chapter_11.json`.

To test a chapter file for free (with the sample recording):

**Windows:**

```powershell
python dry_run.py lecture_captions.py caption --no-browser --context chapter_polynomials.json --out out/test_polynomials
```

**Mac:**

```bash
python3 dry_run.py lecture_captions.py caption --no-browser --context chapter_polynomials.json --out out/test_polynomials
```

The first line says how many keyterms it found (`with 9 keyterms` for the template).

### Write your own syllabus

The `keyterms` step reads any text or Markdown file. Evon picks out the terms itself, so there is no fixed format, but this layout (from [syllabus.md](syllabus.md)) works well:

```text
# कक्षा 10 विज्ञान: अध्याय 10, प्रकाश: परावर्तन तथा अपवर्तन        -> first line: used as the title if you don't pass --title
Hindi medium. ...                                               -> a note about the class
## भाग 2: अपवर्तन (आज का पाठ)                                     -> one heading per part of the chapter
- अपवर्तनांक (refractive index), निरपेक्ष अपवर्तनांक, ...            -> the terms, with English names in brackets
```

**Tips:** put English names in brackets after the term, because Evon is told to include every English term it finds in brackets. Leave out everyday objects and formulas written with symbols; Evon skips those.

### Caption your own recording

Pass any WAV recording with `--audio`:

**Windows:**

```powershell
python lecture_captions.py caption --audio my_lecture.wav --out out/my_lecture
```

**Mac:**

```bash
python3 lecture_captions.py caption --audio my_lecture.wav --out out/my_lecture
```

| Rule | Details |
|---|---|
| **File type** | WAV, 16-bit |
| **Sound quality** | 8,000, 16,000, 44,100 or 48,000 Hz |
| **Channels** | Mono or stereo (stereo is mixed to mono) |

If you have another type of file, the free tool [ffmpeg](https://ffmpeg.org/download.html) converts it (the same command on Windows and Mac):

```bash
ffmpeg -i my_lecture.m4a -ac 1 -ar 16000 -sample_fmt s16 my_lecture.wav
```

To test your recording for free first:

**Windows:**

```powershell
python dry_run.py lecture_captions.py caption --no-browser --audio my_lecture.wav --out out/test_my_lecture
```

**Mac:**

```bash
python3 dry_run.py lecture_captions.py caption --no-browser --audio my_lecture.wav --out out/test_my_lecture
```

The last line tells you how many seconds of audio a real run would send ([cost](#cost)).

### Change how captions are cut

Two settings decide where one caption ends and the next begins:

| Setting | What it means | Default | Allowed |
|---|---|---|---|
| `--silence-ms` | How long the teacher must be quiet before a caption is shown, in thousandths of a second. Try `600` for a fast-paced teacher (captions come sooner but may split sentences), and `1000` for one who pauses a lot mid-thought. | `800` | 100 to 2000 |
| `--max-speech-s` | The longest caption, in seconds of speech, when the teacher doesn't pause at all. | `15` | 5 to 120 |

**Windows:**

```powershell
python lecture_captions.py caption --silence-ms 1000
```

**Mac:**

```bash
python3 lecture_captions.py caption --silence-ms 1000
```

### Let students open the captions on their phones

Add `--host 0.0.0.0`. The program then prints an address like `http://192.168.1.20:8765`, which anyone on the same Wi-Fi can open on their phone and set their own text size. **Read [Privacy](#privacy) first.**

**Windows:**

```powershell
python lecture_captions.py caption --host 0.0.0.0
```

**Mac:**

```bash
python3 lecture_captions.py caption --host 0.0.0.0
```

The first time, Windows may ask whether to let Python through the firewall. Allow it on **private networks** only.

If another program already uses port 8765, pick another number with `--port 8766`.

### Change the sample lecture

Open [lecture.json](lecture.json). The left side is what's in the file (shortened with `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "language": "hi-IN",                                     -> the language code
  "voice": "Kalpana",                                      -> the teacher's voice
  "gap_s": 1.5,                                            -> seconds of silence between paragraphs
  "paragraphs": [
    "नमस्ते बच्चों। <pauses> आज हम दसवीं कक्षा ...",            -> one stretch of speech
    "<slow> अब यह परिभाषा लिख लीजिए। <pauses> ...",           -> a dictated definition, read slowly
    ...
  ]
}
```

| Setting | What it means | Rules |
|---|---|---|
| `language` | The language code, like `hi-IN`. | One code. |
| `voice` | The teacher's voice. | One of [the 13 voices](#the-13-voices). |
| `gap_s` | The silence between paragraphs, in seconds (the teacher writing on the board). | A number, no quotes. Default `1.5`. |
| `paragraphs` | The list of things the teacher says. Each paragraph is one stretch of speech. | Write each in its own script. You can add [audio tags](#audio-tags). |

The tags in the sample are there to test the captions. `<slow>` with a `<pauses>` is the teacher dictating a definition, which is exactly where a caption must not split mid-sentence. The numbers (3 × 10⁸, 1.5, 1.33) check that values come back as digits. `--noise-db` sets how loud the fan noise is (default `-45`; closer to 0 is louder).

Then follow [Step 8](#step-8-optional-make-a-new-sample-lecture).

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own text before you pick one.

#### Audio tags

Put a tag in angle brackets where the way of speaking should change. The effect lasts until the next tag or the end of the paragraph. Tags count as characters you pay for, angle brackets included.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<pause>`, the program stops and tells you **before anything is charged**.

## Use it in a real classroom

- **Microphone.** A clip-on (lapel) or headset microphone on the teacher gives the cleanest captions; a laptop's built-in microphone at the front of the room picks up the whole class. A developer can capture it at 16 or 48 kHz and send 1,024-byte frames as they arrive, in place of the file reader in `stream_lecture()`; everything after it stays the same. This was tested with a recording played in real time, **not a live microphone**.
- **Students' questions are not captioned well** from a teacher's lapel mic. If students' questions matter, the teacher can repeat each question before answering, which is good classroom practice anyway.
- **Another language of instruction?** Use `--language` in [Step 7](#step-7-optional-turn-your-syllabus-into-keyterms) and `language` in `class.json` (for example `ta-IN` or `mr-IN`), and keep the English terms list: it helps in every language. Not tested.
- **Lectures over 14 minutes** need nothing extra: the hand-over happens on its own, and a connection stays open for up to 10 minutes of silence while the board is being written on.

## Prisma tips for lecture captions

- **Keyterms help most when they match how the teacher says the term.** The sample came back with "Snell का नियम" and "उत्तल lens": the teacher said the Hindi words, but Prisma wrote the English half in Latin script. Both forms are in `class.json`, so either way the term is highlighted on screen.
- **Add the terms your syllabus leaves out.** ज्या (sine) isn't in the syllabus, and the sample captioned it as जा. Put words like that in `extra_keyterms` after the first class of a chapter; read `lecture_notes.md` to spot them.
- **Use one language code.** The realtime service expects one language; `hi-IN` still captioned the English terms in this lecture in Latin script.
- **Spoken maths is the hard part.** "तीन गुणा दस की घात आठ" came back as `3.10^8`. For formulas, the board is still the record; the captions carry the words around them.
- **Try `--silence-ms 600`** for a fast-paced teacher (captions come sooner but may split sentences), and **1,000** for one who pauses a lot mid-thought.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes cost nothing. Find the message you see:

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
| `Error: Expecting ',' delimiter` or `Expecting property name enclosed in double quotes` | A comma, quote or bracket is missing or extra in `class.json`, your chapter file or [lecture.json](lecture.json). | Compare it with the [blank template](#a-blank-template-to-start-from). No comma after the last item in a list. |
| `Error: my_lecture.wav must be 16-bit PCM at one of (8000, 16000, 44100, 48000) Hz` | The recording is in a format Prisma can't take live. | Convert it with ffmpeg ([how](#caption-your-own-recording)). |
| `Error: could not read a WAV file (...). Use a 16-bit PCM .wav file.` | The recording isn't a real WAV file, for example an MP3 or M4A renamed to `.wav`. | Convert it with ffmpeg ([how](#caption-your-own-recording)). |
| `Error: Missing field 'X' in an input file. Check that file for a missing or misspelled name.` | A name the program needs is missing from `class.json` (or your `--context` file) or [lecture.json](lecture.json), or is misspelled. | Compare your file with [Edit the chapter settings](#edit-the-chapter-settings) or [Change the sample lecture](#change-the-sample-lecture). |
| `Error: class.json is the sample that comes with this cookbook, so it was not replaced. ...` (Step 7), or the same for `sample_lecture.wav` (Step 8) | You ran `keyterms` or `make-lecture` without `--out`, and the sample is already there. Nothing was sent or charged. | Add `--out out/class.json` or `--out out/sample_lecture.wav` ([Step 7](#step-7-optional-turn-your-syllabus-into-keyterms), [Step 8](#step-8-optional-make-a-new-sample-lecture)). To replace the sample on purpose, add `--force`. |
| `Error: 'topic' is sent as a connection header, so write it in English letters.` | `topic` in `class.json` has Hindi or other non-English letters. | Rewrite `topic` in English. |
| `Error: --silence-ms must be between 100 and 2000.` (or `--max-speech-s`, `--session-minutes`) | A setting is outside the allowed range. | Use a number in the range the message gives. |
| Fewer keyterms than you wrote (`with 9 keyterms`) | A term was longer than 4 words or 40 characters, or a repeat, so it was skipped. | Shorten it. |
| `Error: Prisma refused session 1 with HTTP 401. Check GNANI_API_KEY.` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Could not open Prisma session 1: ...` or `Error: Prisma closed session 2: ...` | The live connection to Prisma failed or dropped. | Check your internet connection and run the same command again. |
| `Error: Prisma did not accept session 1: ...` or `(session 1) Prisma: ...` | Prisma refused a setting. The rest of the line says why. | Read the message; it usually names the setting to fix in `class.json`. |
| `(session 1) closed early: ...` | An old connection closed while handing over. | Usually nothing. Check the captions around that time in `lecture_notes.md`. |
| `Error: [Errno 48] Address already in use` (Mac), or on Windows the page shows captions from an earlier run | The captions page from an earlier run is still open in another terminal, or another program uses port 8765. Windows gives no message in this case. | Press **Ctrl + C** in the other terminal, or add `--port 8766`. |
| The browser doesn't open | Some computers don't let programs open a browser. | Open `http://127.0.0.1:8765` in your browser yourself while the lecture plays. |
| The captions page won't load or stops updating | The program has stopped, so the page has nothing to show. | Run [Step 5](#step-5-show-live-captions-for-real) again. The page only works while the terminal is running. |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file.` (Step 7) | The Evon lines are missing from `.env`. | Copy the `LLM_` lines from [.env.example](.env.example) into `.env`. |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` (Step 7) | `LLM_BASE_URL` points to another AI provider, which needs its own key. | Put that provider's key after `LLM_API_KEY=`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. |
| `Error: Evon returned 403. Your key needs LLM access.` (Step 7) | Your key can't use Evon. | Ask Gnani to turn on LLM access, or write the chapter file by hand ([template](#a-blank-template-to-start-from)). |
| `Error: Evon returned 403. The key is wrong or no longer active. ...` (or `401`) | The key was mistyped, deleted or switched off. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`. |
| `Error: Evon is busy ... on all 4 tries. Try again in a minute.` (Step 7) | Evon stayed busy. | Wait a minute and run the same command again. |
| `Error: Evon did not reply with JSON` or `Error: Evon did not return keyterms and a topic. Run the command again.` (Step 7) | Evon's answer couldn't be used. | Run the same command again. |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` (Step 7) | Evon, or the AI service in `LLM_BASE_URL`, refused the request. The rest of the line says why. | Check `GNANI_API_KEY`, or `LLM_API_KEY` and `LLM_BASE_URL`, in `.env`. |
| `Error: Unknown audio tag(s) ['pause']` (Step 8) | A tag in [lecture.json](lecture.json) is misspelled. | Use one of the [13 tags](#audio-tags). |
| `Error: 'Kalpna' is not a voice this cookbook uses.` (Step 8) | The voice name in [lecture.json](lecture.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Timbre API returned 401` or `403` (Step 8) | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): the API sent back empty audio` (Step 8) | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |

## How it works, in one picture

```mermaid
flowchart LR
  A[syllabus.md] --> B[Evon: keyterms + topic]
  B --> C[class.json]
  D[lecture.json] --> E[Timbre 3 at 16 kHz]
  E --> F[sample_lecture.wav]
  C --> G[Prisma realtime<br/>monologue VAD]
  F --> G
  G --> H[projector page<br/>127.0.0.1:8765]
  G --> I[lecture.srt<br/>lecture_notes.md]
```

Reading it left to right:

1. **syllabus.md** is your chapter outline.
2. **Evon: keyterms + topic.** Once per chapter, Evon picks out the subject words and writes a one-line English description.
3. **class.json** holds those words and the chapter's settings. You can edit it.
4. **lecture.json** is the words of the sample lecture.
5. **Timbre 3 at 16 kHz.** Timbre 3 reads the sample lecture aloud as the teacher, once.
6. **sample_lecture.wav** is that recording. In a real class, this is the live microphone instead.
7. **Prisma realtime, monologue VAD.** The recording is played to Prisma at normal speed, with the keyterms. VAD (voice activity detection) is how Prisma decides when the teacher has started and stopped speaking. "Monologue" settings suit one person talking for a long time with short pauses. Every 14 minutes, a new connection takes over in a pause.
8. **Projector page.** Each caption appears on the page at `127.0.0.1:8765` (this computer) about a second after the teacher pauses.
9. **lecture.srt and lecture_notes.md.** After the lecture, the subtitles and the student notes are saved in `out/`.

The syllabus step runs once per chapter. During class only Prisma runs.

## For developers: how the code works

Everything is in one file, [lecture_captions.py](lecture_captions.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake Timbre that returns a beep as long as the text, and `websockets.connect` for a fake Prisma realtime stream with a simple loudness-based VAD that answers each segment with a fixed Hindi transcript. Runs `lecture_captions.py` unchanged (including the session hand-over), logs every request to `out/dry_run_requests.json` and prints the billable characters and streamed seconds. Evon is not faked, so `keyterms` can't be dry-run. |
| `KEYTERMS_SYSTEM`, `ask_evon()`, `clean_terms()`, `make_keyterms()` | The `keyterms` command: ask Evon for two term lists and a topic, clean them, and update `class.json`. |
| `CLASSROOM`, `make_lecture()` | The `make-lecture` command: voice the paragraphs at 16 kHz and add fan noise. |
| `gnani_key()`, `read_mono()`, `all_keyterms()`, `stream_headers()` | Check the key, read the recording as mono, and build the Prisma connection settings. |
| `CaptionBoard` | Holds every caption so the page and the files can read them. |
| `stream_lecture()` | Streams the audio at real-time pace and hands over to a new session before 15 minutes. |
| `serve()` | The small web server for the captions page (Server-Sent Events). |
| `write_outputs()` | Writes `captions.jsonl`, `lecture.srt` and `lecture_notes.md`. |
| `caption()`, `main()` | The `caption` command, and the command line. |

### Step 1: Turn the syllabus into keyterms

Subject words are what a general speech model gets wrong: अपवर्तनांक, स्नेल का नियम, फोकस दूरी. Prisma takes up to 200 `keyterms` to favour, and your syllabus already lists them. [syllabus.md](syllabus.md) is a Class 10 science chapter outline, written in Hindi with some English terms in brackets.

Teachers in India switch between languages for technical terms ("अपवर्तनांक, यानी refractive index"), so Evon is asked for two lists, the Hindi terms in Devanagari and the English names in Latin letters, plus a one-line English `topic`:

```python
native, english = reply.get("keyterms"), reply.get("english_keyterms")
terms = clean_terms((native if isinstance(native, list) else []) + (english if isinstance(english, list) else []),
                    MAX_TERMS)
# The topic goes in a WebSocket header, and headers carry plain ASCII only.
topic = re.sub(r"\s+", " ", str(reply.get("topic", "")).encode("ascii", "ignore").decode()).strip()[:300]
```

The result is [class.json](class.json). Read it before class: it's yours to edit. Delete everyday words Evon kept (पानी, glass), and put anything the syllabus doesn't name in `extra_keyterms`. Running `keyterms` again on the same `--out` file replaces Evon's list but keeps your `extra_keyterms` and `title`. With the default `--out`, `keyterms` refuses to replace the shipped `class.json` unless you add `--force`.

### Step 2: Make a test lecture with Timbre 3

You need a lecture recording to test with, and a real class recording has students' voices in it. `make-lecture` has Timbre 3 read [lecture.json](lecture.json) as the teacher, straight at 16 kHz (`AudioConfig(sample_rate=16000)`), the rate a lapel or USB microphone streams at. It leaves 1.5 s between paragraphs for writing on the board and adds steady fan noise under everything.

The tags are there to test the captions: `<slow>` with a `<pauses>` is the teacher dictating a definition, which is exactly where a caption must not split mid-sentence, and the numbers (3 × 10⁸, 1.5, 1.33) check that values come back as digits. This folder already includes `sample_lecture.wav`, so you can skip this step.

### Step 3: Stream with monologue VAD settings

A phone call (as in the **Live call captions for agents** cookbook) is short turns between two people. A lecture is one person talking for 40 minutes, pausing mid-sentence to think or write. Prisma's VAD headers decide where a caption ends, so they follow the monologue preset:

```python
"x-vad-threshold": "0.5",          # a clean mic close to the mouth: catch a soft voice
"x-min-silence-ms": str(vad["silence_ms"]),  # hold a sentence through the teacher's short pauses
"x-max-speech-s": str(vad["max_speech_s"]),  # a teacher who never stops still gets captions every few seconds
"x-min-segment-ms": "250",         # a chalk tap or a desk knock never becomes a caption
"x-idle-timeout-sec": "600",       # the teacher may write on the board for minutes
```

- **`x-min-silence-ms` 800** (`--silence-ms`): the dictated definition, with its pause after "लिख लीजिए", came through as one caption.
- **`x-max-speech-s` 15** (`--max-speech-s`): without it, a teacher who talks for a minute without a breath gets no caption for that minute. 15 s keeps the screen moving without cutting every sentence. The monologue preset in the docs uses 30; a projector can't wait that long.
- **`format: transcribe`**: numbers come back as digits, which students can copy: `1.5`, `1.33`, `10`.

### Step 4: Hand over to a new session before 15 minutes

A Prisma realtime session ends at 15 minutes, and a period is 40. The script opens the next session 20 s before `--session-minutes` (default 14), keeps it waiting, and switches at the first pause of at least 0.3 s after the limit. The old session gets a `commit`, so whatever it was holding is captioned, and closes a few seconds later. No audio is lost and nothing waits for a handshake.

```python
if pending is not None and pending.done() and age >= session_s and (
        quiet_s >= SWITCH_QUIET_S or age >= session_s + FORCE_SWITCH_S):
    old, ws = ws, pending.result()
    number, session_start, pending = number + 1, at, None
    retiring.append(asyncio.create_task(retire(old)))
```

### Step 5: Put the captions on the projector

The script runs a small web server on `127.0.0.1` using only the standard library. [captions.html](captions.html) listens with Server-Sent Events and is built for the front of a room: white text on black, 44 px by default, the newest caption bright at the bottom and older ones dimmed above it. Syllabus terms are highlighted, so a student who missed a word can copy it into their notes.

The buttons change the text size and switch between light and dark (remembered in that browser), and **Show all** lets you scroll back through the lecture. A student who opens the page late gets every caption so far. With `--host 0.0.0.0`, students on the same Wi-Fi can open the page on their phones and set their own text size; see [Privacy](#privacy) first.

### Step 6: Save an SRT and notes after class

When the lecture ends, three files are written to `out/`:

- `captions.jsonl`: one caption per line with its start, end, delay and session.
- `lecture.srt`: subtitles for the class recording. Cues never overlap, and short ones stay up long enough to read.
- `lecture_notes.md`: the syllabus terms that came up, with the times they were said, then the full transcript.

Each caption's start is the first loud frame of its speech and its end is the last, measured from the audio itself, so the SRT lines up with the recording. In the live run, Prisma's own transcription took 125 to 491 ms per caption.

### Command-line options

[lecture_captions.py](lecture_captions.py) has three commands. `caption` options:

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `sample_lecture.wav` | 16-bit WAV (stereo is mixed down) |
| `--context` | `class.json` | JSON with title, language, topic, keyterms and extra_keyterms |
| `--silence-ms` | `800` | Quiet time that ends a caption (lower is faster, but splits sentences) |
| `--max-speech-s` | `15.0` | Longest caption, in seconds of speech, when the teacher doesn't pause |
| `--session-minutes` | `14.0` | Start a fresh Prisma session after this long (each session ends at 15 minutes) |
| `--browser` / `--no-browser` | `--browser` | Serve the captions page and open it in the browser |
| `--host` | `127.0.0.1` | `0.0.0.0` lets phones on the same Wi-Fi open the page |
| `--port` | `8765` | The captions page's port |
| `--out` | `out` | Where to save the SRT, notes and captions list |

`keyterms` options:

| Option | Default | Meaning |
|---|---|---|
| `--syllabus` | `syllabus.md` | The syllabus to read |
| `--language` | `hi-IN` | The language the class is taught in |
| `--title` | (keeps the current one, or the syllabus's first line) | Title shown on the captions screen |
| `--out` | `class.json` | Where to save the keyterms. If `class.json` is already there, the program stops instead of replacing it, so pass a new file |
| `--force` | off | Replace the sample that comes with this cookbook |

`make-lecture` options:

| Option | Default | Meaning |
|---|---|---|
| `--lecture` | `lecture.json` | The sample lecture's words and voice |
| `--out` | `sample_lecture.wav` | Where to save the recording. If `sample_lecture.wav` is already there, the program stops instead of replacing it, so pass a new file |
| `--force` | off | Replace the sample that comes with this cookbook |
| `--noise-db` | `-45.0` | Room noise level in dBFS (louder is closer to 0) |

Defaults are found next to the script, so it runs from any folder.

## Accessibility

Live captions help, but they don't replace a sign language interpreter for a student who uses one, or the student's right to ask for one. Keep the screen where everyone can see both it and the board. Tell students the captions are machine-made and can get a word wrong. Share `lecture.srt` with the class recording, and send `lecture_notes.md` after class to anyone who asks.

## Privacy

The captions page can only be opened on this computer (`127.0.0.1`) unless you pass `--host 0.0.0.0`. Then anyone on the same Wi-Fi can open it, so use it only on the school's own network. Captions include whatever the microphone hears, students' names included. Tell the class the lecture is being captioned, follow your institution's recording policy, and decide how long `out/` is kept.

## Cost

You pay for three things:

- **Prisma: the audio listened to, per lecture.** One microphone is one stream, so a 40-minute period is about 40 minutes of audio, however many connections it takes. The sample sent 88.5 seconds. At ₹20 per hour of audio, the sample cost about ₹0.49 and a 40-minute period about ₹13.33.
- **Evon: once per chapter.** Building keyterms from the sample syllabus took 1 request and 1,132 tokens (small pieces of words). A school year of 15 chapters is about 15 requests.
- **Timbre 3: once, for the test lecture.** `make-lecture` used 972 characters. You don't need it for real classes.

[Step 4](#step-4-test-it-for-free) is free, and tells you how many seconds a real run would send.

| Service | What it's used for here | Price |
|---|---|---|
| **Prisma realtime** (`prisma-v3.0`) | The live captions | ₹20 per hour of audio (about ₹0.33 a minute) |
| **Evon** (`evon-v3.5`) | Keyterms from the syllabus, once per chapter | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input |
| **Timbre 3** (`timbre-v3.0`) | Only for making the sample lecture | ₹18 per 10,000 characters (₹1.80 per 1,000) |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 24 Nov 2026 with `prisma-v3.0` (realtime), `evon-v3.5` and `timbre-v3.0`, Python 3.14. Tested on a recorded lecture played in real time, not on a live classroom microphone.

## Next steps

Other Timbre cookbooks that build on this one:

- **Live call captions for agents**, for two speakers on an 8 kHz phone line instead of one teacher
- **Subtitles for regional creators**, to turn a recorded class into subtitles that follow reading-speed rules

<details>
<summary><strong>Full script</strong> (the whole of lecture_captions.py, for reading on the web)</summary>

```python lecture_captions.py
"""Live lecture captions: stream a classroom microphone to Prisma with monologue settings and syllabus keyterms, shown on a projector.

Turn the syllabus into keyterms and a topic once per chapter (Evon):
    python3 lecture_captions.py keyterms --syllabus syllabus.md --out class.json

Make a sample lecture to test with (Timbre 3 reads it as the teacher):
    python3 lecture_captions.py make-lecture --lecture lecture.json --out sample_lecture.wav

Caption it live, as if the class were happening now (opens http://127.0.0.1:8765):
    python3 lecture_captions.py caption --audio sample_lecture.wav --context class.json --out out
"""

from __future__ import annotations

import argparse
import asyncio
import io
import json
import os
import random
import re
import socket
import statistics
import threading
import time
import wave
import webbrowser
from array import array
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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


def clock(seconds: float) -> str:
    return f"{int(seconds // 60):02d}:{seconds % 60:04.1f}"


# ---------------------------------------------------------------------------
# keyterms: Evon reads the syllabus and lists the terms the teacher will say
# ---------------------------------------------------------------------------

EVON_TRIES = 4
MAX_TERMS = 100  # Prisma accepts up to 200; a chapter in two languages needs a few dozen

KEYTERMS_SYSTEM = (
    "You prepare live captions for a school or college class taught in {language}. From the syllabus the user "
    "sends, list the technical terms the teacher is likely to say aloud: concepts, laws, quantities, units, "
    "instruments and named people. Teachers in India mix languages, so give two lists. 'keyterms': each term in "
    "the class language, in its own script. 'english_keyterms': the English name of each term that a teacher "
    "would also say in English (for example refractive index, focal length, Snell's law), in Latin letters; "
    "include every English term the syllabus shows in brackets. Leave out everyday objects and words (water, "
    "glass, pencil), numbers, and formulas written with symbols. At most {max_terms} terms in all, each 1 to 4 "
    "words. Also write 'topic': one or two plain English sentences, ASCII only, at most 300 characters, saying "
    'what the class covers. Reply with JSON only: {{"topic": "...", "keyterms": ["..."], "english_keyterms": ["..."]}}'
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
                **thinking_off(),  # Evon thinks by default; picking terms doesn't need it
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
            raise ValueError(f"Evon returned {err.status_code}.{hint}") from None
    usage["calls"] += 1
    usage["tokens"] += getattr(response.usage, "total_tokens", 0) or 0
    reply = response.choices[0].message.content or ""
    try:
        parsed, _ = json.JSONDecoder().raw_decode(reply, max(reply.find("{"), 0))
    except ValueError:
        raise ValueError(f"Evon did not reply with JSON: {reply[:120]!r}") from None
    return parsed if isinstance(parsed, dict) else {}


def clean_terms(terms, limit: int) -> list[str]:
    """Strings only, 1 to 4 words, no duplicates (ignoring case), at most `limit`."""
    seen, out = set(), []
    for term in terms if isinstance(terms, list) else []:
        term = re.sub(r"\s+", " ", str(term)).strip(" .,;:")
        if not term or len(term) > 40 or len(term.split()) > 4 or term.casefold() in seen:
            continue
        seen.add(term.casefold())
        out.append(term)
    return out[:limit]


def make_keyterms(syllabus: Path, out: Path, language: str, title: str | None) -> None:
    missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()]
    if missing:
        raise ValueError(f"Set {', '.join(missing)} in your .env file.")
    import logging

    from openai import OpenAI

    logging.getLogger("httpx").setLevel(logging.WARNING)  # don't log request URLs
    llm_key = llm_api_key()
    llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)
    usage = {"calls": 0, "tokens": 0}

    text = syllabus.read_text(encoding="utf-8")
    reply = ask_evon(llm, usage, KEYTERMS_SYSTEM.format(language=language, max_terms=MAX_TERMS), text)
    native, english = reply.get("keyterms"), reply.get("english_keyterms")
    terms = clean_terms((native if isinstance(native, list) else []) + (english if isinstance(english, list) else []),
                        MAX_TERMS)
    # The topic goes in a WebSocket header, and headers carry plain ASCII only.
    topic = re.sub(r"\s+", " ", str(reply.get("topic", "")).encode("ascii", "ignore").decode()).strip()[:300]
    if not terms or not topic:
        raise ValueError("Evon did not return keyterms and a topic. Run the command again.")

    # Keep what the teacher added by hand (title, extra_keyterms); replace only Evon's part.
    context = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    first_line = next((ln.lstrip("# ").strip() for ln in text.splitlines() if ln.strip()), syllabus.stem)
    context.update({
        "title": title or context.get("title") or first_line,
        "language": language,
        "topic": topic,
        "keyterms": terms,
        "extra_keyterms": context.get("extra_keyterms", []),
        "source": syllabus.name,
    })
    out.write_text(json.dumps(context, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for i in range(0, len(terms), 6):
        print("  " + " · ".join(terms[i:i + 6]))
    print(f"Topic: {topic}")
    print(f"Saved {len(terms)} keyterms to {out}. Evon: {usage['calls']} call, {usage['tokens']} tokens")


# ---------------------------------------------------------------------------
# make-lecture: Timbre 3 reads a sample lecture into a 16 kHz classroom recording
# ---------------------------------------------------------------------------

CLASSROOM = AudioConfig(sample_rate=16000)  # wideband: what a lapel or USB mic is streamed at


def make_lecture(lecture_path: Path, out: Path, noise_db: float) -> None:
    lecture = json.loads(lecture_path.read_text(encoding="utf-8"))
    paragraphs, voice, language = lecture["paragraphs"], lecture["voice"], lecture["language"]
    for text in paragraphs:
        check_tags(text)
    if voice not in VOICES:  # check before the first paid request, not halfway through
        raise ValueError(f"'{voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")

    client = TimbreClient()
    rate = CLASSROOM["sample_rate"]
    track, billable = array("h", bytes(2 * rate)), 0  # one second before the teacher starts
    for text in paragraphs:
        audio = client.synthesize(text, voice=voice, model=MODEL, language=language, audio_config=CLASSROOM)
        billable += len(text)
        with wave.open(io.BytesIO(audio)) as w:
            if w.getframerate() != rate or w.getsampwidth() != 2:
                raise ValueError(f"Expected {rate} Hz 16-bit audio, got {w.getframerate()} Hz.")
            clip = array("h", w.readframes(w.getnframes()))
        print(f"  {len(track) / rate:5.1f}s  {len(clip) / rate:4.1f}s  {text[:60]}")
        track.extend(clip)
        track.extend(array("h", bytes(2 * int(lecture.get("gap_s", 1.5) * rate))))  # writing on the board

    # A ceiling fan and the room: steady low noise under the voice, so the VAD has something real to ignore.
    rng, sigma = random.Random(45), 32768 * 10 ** (noise_db / 20)
    track = array("h", (max(-32768, min(32767, s + int(rng.gauss(0, sigma)))) for s in track))
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(track.tobytes())
    print(f"Saved {out} ({len(track) / rate:.1f} s, {rate // 1000} kHz mono, voice {voice}). "
          f"Billable characters: {billable}")


# ---------------------------------------------------------------------------
# caption: Prisma realtime with monologue VAD settings, a new session every 14 minutes
# ---------------------------------------------------------------------------

STT_STREAM_URL = "wss://api.vachana.ai/stt/v3/stream"
STT_MODEL = "prisma-v3.0"
FRAME_SAMPLES = 512  # Prisma wants 1,024-byte frames: 512 samples of 16-bit mono PCM
STREAM_RATES = (8000, 16000, 44100, 48000)
TAIL_S = 4.0  # after a session's last frame, how long to wait for its last captions
PREOPEN_S = 20.0  # open the next session this long before the switch, so no audio waits for a handshake
SWITCH_QUIET_S = 0.3  # switch sessions in a pause at least this long, not mid-word
FORCE_SWITCH_S = 30.0  # ...but no later than this after the limit (sessions end at 15 minutes)


def gnani_key() -> str:
    key = os.getenv("GNANI_API_KEY", "").strip().strip("\"'").strip()
    if not key:
        raise ValueError("Set GNANI_API_KEY in your environment or in a .env file.")
    if not os.getenv("TIMBRE_DRY_RUN") and (not key.startswith("vach_") or any(c.isspace() for c in key)):
        raise ValueError("GNANI_API_KEY should start with vach_ and have no spaces or extra characters.")
    return key


def read_mono(path: Path) -> tuple[int, bytes]:
    """A classroom recording as one mono PCM stream (stereo is mixed down)."""
    with wave.open(str(path)) as w:
        rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        samples = array("h", w.readframes(w.getnframes()))
    if width != 2 or rate not in STREAM_RATES:
        raise ValueError(f"{path.name} must be 16-bit PCM at one of {STREAM_RATES} Hz "
                         f"(it is {8 * width}-bit, {rate} Hz).")
    if channels > 1:
        samples = array("h", (sum(samples[i:i + channels]) // channels for i in range(0, len(samples), channels)))
    return rate, samples.tobytes()


def all_keyterms(context: dict) -> list[str]:
    return clean_terms(list(context.get("extra_keyterms", [])) + list(context.get("keyterms", [])), 200)


def stream_headers(rate: int, context: dict, vad: dict) -> dict:
    headers = {
        "x-api-key-id": gnani_key(),
        "model": STT_MODEL,
        "language_code": context.get("language", "hi-IN"),
        "format": "transcribe",            # numbers as digits: 1.5 and 3 × 10^8 read faster than words
        "x-sample-rate": str(rate),
        # The monologue preset, tuned for one teacher on a lapel or desk mic:
        "x-vad-threshold": "0.5",          # a clean mic close to the mouth: catch a soft voice
        "x-min-silence-ms": str(vad["silence_ms"]),  # hold a sentence through the teacher's short pauses
        "x-max-speech-s": str(vad["max_speech_s"]),  # a teacher who never stops still gets captions every few seconds
        "x-min-segment-ms": "250",         # a chalk tap or a desk knock never becomes a caption
        "x-idle-timeout-sec": "600",       # the teacher may write on the board for minutes
    }
    terms = all_keyterms(context)
    if terms:
        headers["keyterms"] = json.dumps(terms)  # JSON with non-ASCII escaped, as the docs ask
    if context.get("topic"):
        if not context["topic"].isascii():
            raise ValueError("'topic' is sent as a connection header, so write it in English letters.")
        headers["topic"] = context["topic"]
    return headers


class CaptionBoard:
    """Captions shared between the streaming code and the browser page."""

    def __init__(self) -> None:
        self.items: list[dict] = []
        self.status = "Connecting..."
        self.changed = threading.Condition()

    def add(self, item: dict) -> None:
        with self.changed:
            self.items.append(item)
            self.changed.notify_all()

    def set_status(self, text: str) -> None:
        with self.changed:
            self.status = text
            self.changed.notify_all()


def loud_frames(audio: bytes, frame_bytes: int) -> list[bool]:
    """Mark each frame as speech or not: well above the room's own background noise."""
    levels = []
    for i in range(0, len(audio), frame_bytes):
        frame = array("h", audio[i:i + frame_bytes])
        levels.append((sum(s * s for s in frame) / max(1, len(frame))) ** 0.5)
    floor = sorted(levels)[len(levels) // 10] if levels else 0  # the quietest tenth is the room
    return [level > max(4 * floor, 300) for level in levels]


def speech_end_before(loud: list[bool], at_s: float, frame_s: float) -> float:
    """Lecture time (s) when the last loud frame at or before at_s ended."""
    i = min(int(at_s / frame_s), len(loud) - 1)
    while i >= 0 and not loud[i]:
        i -= 1
    return (i + 1) * frame_s if i >= 0 else max(at_s, 0.0)


def speech_start_after(loud: list[bool], at_s: float, frame_s: float, end_s: float) -> float:
    """Lecture time (s) of the first loud frame from at_s on: where the caption's speech really starts."""
    i = max(0, int(at_s / frame_s))
    while i < len(loud) and not loud[i] and (i + 1) * frame_s < end_s:
        i += 1
    return i * frame_s


async def open_session(number: int, headers: dict):
    import websockets.exceptions

    try:
        ws = await websockets.connect(STT_STREAM_URL, additional_headers=headers, open_timeout=15, max_size=2**20)
    except websockets.exceptions.InvalidStatus as err:
        code = err.response.status_code
        hint = " Check GNANI_API_KEY." if code in (401, 403) else ""
        raise ValueError(f"Prisma refused session {number} with HTTP {code}.{hint}") from None
    except (websockets.exceptions.WebSocketException, TimeoutError, OSError) as err:
        raise ValueError(f"Could not open Prisma session {number}: {err}") from None
    hello = json.loads(await ws.recv())
    if hello.get("type") != "connected":
        await ws.close()
        raise ValueError(f"Prisma did not accept session {number}: {hello.get('message', hello)}")
    return ws


async def receive(ws, number: int, clock_now, loud: list[bool], frame_s: float, vad: dict,
                  board: CaptionBoard) -> None:
    """Turn each transcript from one session into a timed caption."""
    import websockets.exceptions

    try:
        async for raw in ws:
            if isinstance(raw, bytes):
                continue
            msg = json.loads(raw)
            if msg.get("type") == "error":
                print(f"  (session {number}) Prisma: {msg.get('message')}")
                continue
            text = msg.get("text", "").strip() if msg.get("type") == "transcript" else ""
            if not text:
                continue
            heard = clock_now()  # position in the lecture, in seconds
            seconds = (msg.get("audio_duration_ms") or 0) / 1000
            if seconds >= vad["max_speech_s"] - 0.2:
                # Cut by x-max-speech-s while the teacher kept talking: the segment ended just
                # before Prisma started transcribing it.
                end = heard - (msg.get("latency") or 0) / 1000
            else:
                # Closed by silence: the teacher stopped at the last loud frame before that silence.
                end = speech_end_before(loud, heard - vad["silence_ms"] / 1000, frame_s)
            item = {
                # Prisma's segment length can include quiet before the speech, so start at the first loud frame.
                "start_s": round(speech_start_after(loud, max(0.0, end - seconds), frame_s, end), 2),
                "end_s": round(end, 2),
                "text": text,
                "delay_s": round(heard - end, 2),
                "prisma_latency_ms": msg.get("latency"),
                "session": number,
            }
            board.add(item)
            print(f"  {clock(item['start_s'])}  +{item['delay_s']:.1f}s  {text}")
    except websockets.exceptions.ConnectionClosedError as err:
        print(f"  (session {number}) closed early: {err}")


async def stream_lecture(pcm: bytes, rate: int, headers: dict, vad: dict, session_s: float,
                         board: CaptionBoard) -> tuple[float, int]:
    """Send the lecture at real-time pace; hand over to a fresh session in a pause before the 15-minute cap."""
    import websockets.exceptions

    loop = asyncio.get_running_loop()
    frame_s, frame_bytes = FRAME_SAMPLES / rate, 2 * FRAME_SAMPLES
    audio = pcm + bytes(2 * rate)  # one second of silence, so the last sentence is closed
    audio += bytes(-len(audio) % frame_bytes)
    loud = loud_frames(audio, frame_bytes)
    t0 = 0.0
    clock_now = lambda: loop.time() - t0  # noqa: E731

    number = 1
    ws = await open_session(number, headers)
    receivers = [asyncio.create_task(receive(ws, number, clock_now, loud, frame_s, vad, board))]
    retiring: list[asyncio.Task] = []
    pending, session_start, quiet_s = None, 0.0, 0.0

    async def retire(old) -> None:
        await old.send(json.dumps({"type": "commit"}))  # close the segment it was holding
        await asyncio.sleep(TAIL_S)
        await old.close()

    t0 = loop.time() + 0.2
    board.set_status("Live")
    try:
        for index in range(len(audio) // frame_bytes):
            at = index * frame_s
            age = at - session_start
            quiet_s = 0.0 if loud[index] else quiet_s + frame_s
            if pending is None and age >= session_s - PREOPEN_S:
                pending = asyncio.create_task(open_session(number + 1, headers))
            if pending is not None and pending.done() and age >= session_s and (
                    quiet_s >= SWITCH_QUIET_S or age >= session_s + FORCE_SWITCH_S):
                old, ws = ws, pending.result()
                number, session_start, pending = number + 1, at, None
                retiring.append(asyncio.create_task(retire(old)))
                receivers.append(asyncio.create_task(receive(ws, number, clock_now, loud, frame_s, vad, board)))
                print(f"  {clock(at)}  -- session {number} took over in a pause (session {number - 1} closing)")
                board.set_status(f"Live (session {number})")
            delay = t0 + at - loop.time()
            if delay > 0:  # real-time cadence, scheduled from the start so it never drifts
                await asyncio.sleep(delay)
            await ws.send(audio[index * frame_bytes:(index + 1) * frame_bytes])
        if pending is not None:  # opened for a switch the lecture ended before
            await (await pending).close()
        await retire(ws)
        await asyncio.gather(*retiring, *receivers)
    except websockets.exceptions.ConnectionClosed as err:
        raise ValueError(f"Prisma closed session {number}: {err}") from None
    return len(audio) / 2 / rate, number


PAGE = HERE / "captions.html"  # the projector screen: plain HTML, edit it freely


def lan_address() -> str:
    """This machine's address on the classroom Wi-Fi (no packets are sent)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def serve(board: CaptionBoard, config: dict, host: str, port: int) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:  # keep the terminal for captions
            pass

        def do_GET(self) -> None:
            if self.path == "/":
                body = PAGE.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if self.path != "/events":
                self.send_error(404)
                return
            # Server-Sent Events: one long response the page reads line by line. A student who
            # opens the page late gets every caption so far.
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            sent, last_status = 0, None
            try:
                self.wfile.write(f"event: config\ndata: {json.dumps(config, ensure_ascii=False)}\n\n".encode())
                while True:
                    with board.changed:
                        if sent == len(board.items) and board.status == last_status:
                            board.changed.wait(timeout=10)
                        new, status = board.items[sent:], board.status
                    for item in new:
                        data = {**item, "clock": clock(item["start_s"])}
                        self.wfile.write(f"event: caption\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode())
                    sent += len(new)
                    if status != last_status:
                        last_status = status
                        self.wfile.write(f"event: status\ndata: {json.dumps(status)}\n\n".encode())
                    self.wfile.write(b": keep-alive\n\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                return  # the page was closed

    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def srt_time(seconds: float) -> str:
    ms = round(seconds * 1000)
    return f"{ms // 3_600_000:02d}:{ms // 60_000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_outputs(board: CaptionBoard, context: dict, out: Path, source: Path) -> list[Path]:
    """captions.jsonl (raw), lecture.srt (for the recording) and lecture_notes.md (for students)."""
    out.mkdir(parents=True, exist_ok=True)
    items = sorted(board.items, key=lambda c: c["start_s"])
    jsonl = out / "captions.jsonl"
    jsonl.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in items), encoding="utf-8")

    # SRT for the class recording: no overlaps, and each caption stays up long enough to read.
    srt, cues = out / "lecture.srt", []
    for i, c in enumerate(items):
        start = max(c["start_s"], cues[-1][1] if cues else 0.0)
        end = max(c["end_s"], start + min(6.0, 1.0 + 0.05 * len(c["text"])))
        if i + 1 < len(items):
            end = min(end, max(items[i + 1]["start_s"] - 0.05, start + 0.5))
        cues.append((start, end, c["text"]))
    srt.write_text("".join(f"{n}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n\n" for n, (a, b, t) in enumerate(cues, 1)),
                   encoding="utf-8")

    # Notes: the whole lecture to read again, and which syllabus terms came up and when.
    terms, heard = all_keyterms(context), []
    for term in terms:
        hits = [c for c in items if term.casefold() in c["text"].casefold()]
        if hits:
            heard.append(f"- **{term}**: {', '.join(clock(c['start_s']) for c in hits)}")
    notes = out / "lecture_notes.md"
    lines = [f"# {context.get('title', source.stem)}", "", f"Captioned from `{source.name}`.", "",
             "## Syllabus terms in this lecture", "", *(heard or ["- none"]), "",
             "## Transcript", ""]
    lines += [f"**{clock(c['start_s'])}** {c['text']}  " for c in items]
    notes.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return [jsonl, srt, notes]


def caption(audio: Path, context_path: Path | None, out: Path, vad: dict, session_min: float,
            browser: bool, host: str, port: int) -> None:
    import websockets  # noqa: F401  (fail here, before anything starts, if it is not installed)

    context = json.loads(context_path.read_text(encoding="utf-8")) if context_path else {}
    rate, pcm = read_mono(audio)
    headers = stream_headers(rate, context, vad)
    board = CaptionBoard()
    config = {"title": context.get("title", "Lecture captions"), "keyterms": all_keyterms(context)}

    server = None
    if browser:
        server = serve(board, config, host, port)
        url = f"http://127.0.0.1:{port}"
        print(f"Captions page: {url}")
        if host != "127.0.0.1":
            print(f"Students on the same Wi-Fi can open http://{lan_address()}:{port} on their phones.")
        webbrowser.open(url)

    print(f"Streaming {audio.name} ({len(pcm) / 2 / rate:.1f} s at {rate} Hz) to {STT_MODEL} in real time, "
          f"with {len(config['keyterms'])} keyterms:")
    seconds, sessions = asyncio.run(stream_lecture(pcm, rate, headers, vad, session_min * 60, board))
    board.set_status("Class ended. Use 'Show all' to scroll back.")

    paths = write_outputs(board, context, out, audio)
    delays = [c["delay_s"] for c in board.items]
    summary = f"median {statistics.median(delays):.1f} s, max {max(delays):.1f} s" if delays else "no captions"
    print(f"Saved {len(board.items)} captions to {', '.join(str(p) for p in paths)}.")
    print(f"Caption delay after the teacher paused: {summary}. "
          f"Audio streamed to Prisma: {seconds:.1f} s in {sessions} session(s)")
    if server is not None and not os.getenv("TIMBRE_DRY_RUN"):
        print("The captions page stays open until you press Ctrl+C.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nClosed the captions page.")
        server.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    k = sub.add_parser("keyterms", help="Evon: turn a syllabus into keyterms and a topic")
    k.add_argument("--syllabus", type=Path, default=HERE / "syllabus.md")
    k.add_argument("--language", default="hi-IN", help="the language the class is taught in")
    k.add_argument("--title", default=None, help="title shown on the captions screen")
    k.add_argument("--out", type=Path, default=HERE / "class.json")
    k.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    m = sub.add_parser("make-lecture", help="Timbre 3: render the sample lecture")
    m.add_argument("--lecture", type=Path, default=HERE / "lecture.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_lecture.wav")
    m.add_argument("--force", action="store_true", help="replace the sample that comes with this cookbook")
    m.add_argument("--noise-db", type=float, default=-45.0, help="room noise level in dBFS (louder is closer to 0)")
    c = sub.add_parser("caption", help="Prisma: stream a lecture and show live captions")
    c.add_argument("--audio", type=Path, default=HERE / "sample_lecture.wav", help="16-bit WAV (stereo is mixed down)")
    c.add_argument("--context", type=Path, default=HERE / "class.json",
                   help="JSON with title, language, topic, keyterms and extra_keyterms")
    c.add_argument("--silence-ms", type=int, default=800,
                   help="quiet time that ends a caption (lower is faster, but splits sentences)")
    c.add_argument("--max-speech-s", type=float, default=15.0,
                   help="longest caption, in seconds of speech, when the teacher doesn't pause")
    c.add_argument("--session-minutes", type=float, default=14.0,
                   help="start a fresh Prisma session after this long (each session ends at 15 minutes)")
    c.add_argument("--browser", action=argparse.BooleanOptionalAction, default=True)
    c.add_argument("--host", default="127.0.0.1", help="0.0.0.0 lets phones on the same Wi-Fi open the page")
    c.add_argument("--port", type=int, default=8765)
    c.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()

    if args.mode == "keyterms":
        keep_sample(args.out, HERE / "class.json", args.force)
        make_keyterms(args.syllabus, args.out, args.language, args.title)
    elif args.mode == "make-lecture":
        keep_sample(args.out, HERE / "sample_lecture.wav", args.force)
        make_lecture(args.lecture, args.out, args.noise_db)
    else:
        if not 100 <= args.silence_ms <= 2000:
            raise ValueError("--silence-ms must be between 100 and 2000.")
        if not 5 <= args.max_speech_s <= 120:
            raise ValueError("--max-speech-s must be between 5 and 120.")
        if not 0.5 <= args.session_minutes <= 14.5:
            raise ValueError("--session-minutes must be between 0.5 and 14.5.")
        vad = {"silence_ms": args.silence_ms, "max_speech_s": args.max_speech_s}
        caption(args.audio, args.context, args.out, vad, args.session_minutes, args.browser, args.host, args.port)


if __name__ == "__main__":
    run(main)
```

</details>
