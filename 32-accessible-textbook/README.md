# Accessible textbook chapters for visually impaired students

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a textbook chapter into audio a blind student can move through by heading, the way a sighted student flips pages, with tables and equations read out properly instead of as a jumble of symbols.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 53 seconds from a Class 8 science chapter in Hindi: the heading "8.2 दाब", the equation P = F/A read as "पी बराबर एफ़ बटा ए", a paragraph with the unit 1 Pa = 1 N/m² said in words, the worked example "पी बराबर 20 न्यूटन बटा 0.08 वर्ग मीटर बराबर 250 पास्कल", and the start of a table read row by row. All of it is made from [chapter.md](chapter.md).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | About ₹2.40 to voice the sample chapter (1,324 characters). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Intermediate. No coding, but you type the chapter in Markdown, a simple text format, with maths between `$` signs. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. To listen on a phone: a free player that opens playlists, such as VLC. |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Share it with students](#share-it-with-students)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Accessibility](#accessibility)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

It is built for a resource room at a government school in Bhopal, where a special educator, Meena Joshi, prepares textbook chapters for Class 8 students who are blind or have low vision. Very few textbooks in Indian languages come in an accessible format. When a phone's screen reader reads one aloud, tables come out as a stream of numbers and an equation like P = F/A comes out as letters and slashes.

A **talking book** fixes this. It is not one long recording: every heading, paragraph, table and equation is its own short audio file (a **clip**), so a student can skip ahead, go back one paragraph, or jump straight to "8.2 दाब". The idea comes from **DAISY**, the worldwide standard for talking books.

**You give it one file:**

| File | What's in it | Example |
|---|---|---|
| **The chapter** ([chapter.md](chapter.md)) | The chapter typed in Markdown: `#` before headings, tables with `\|`, maths between `$` signs, and a description of every picture. | `## 8.2 दाब` and `$$P = \frac{F}{A}$$` |

**It works in two steps:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1. **Prepare** | Turns the chapter into exactly the words the student will hear. Tables are read row by row with each column's name, maths is said in words, pictures are read from their description. Saved in `spoken.json`, for a teacher to read and correct. | None. This step is free and nothing is sent. |
| 2. **Render** | Voices every line of `spoken.json` and builds the talking book around the clips. | **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech) |

**Maths is read by fixed rules, not guessed.** The program knows how Hindi-medium teachers say fractions, powers, roots and units, so `$1\ \text{Pa} = 1\ \text{N/m}^2$` always becomes "1 पास्कल बराबर 1 न्यूटन प्रति वर्ग मीटर", and every number stays exactly as printed. If the chapter has a symbol the program doesn't know, it stops and tells you, before anything is charged.

**You get:**

| You get | What it is |
|---|---|
| **One clip per part** (`audio/`) | `001_heading.wav`, `006_equation.wav`, `012_table.wav` and so on, in reading order. |
| **A playlist per heading** (`sections/`) | `03_8-2.m3u8` plays "8.2 दाब" and everything under it, including example 8.1. In any music player, **next track** skips one paragraph. |
| **A playlist for the whole chapter** (`chapter.m3u8`) | Every clip in order. |
| **A navigation page** (`ncc.html`) | The chapter as a web page with real headings, so a screen reader can jump from heading to heading, and each part's audio right under it. DAISY books use a file of the same name for the same job. |
| **A navigation file for apps** (`navigation.json`) | Every heading, page and clip with its start time, for a developer building a reading app. |

A clip is made once and kept, so when you fix one line, only that line is voiced again.

## Which languages does this work with?

The words come from two places: **your chapter**, and **the program's fixed words** around it (like "सारणी", "पंक्ति 1", "पृष्ठ 113" and the words for maths, like "बराबर" and "वर्ग मीटर"). Both must be in the same language. The program has fixed words for two languages:

| Run prepare with | Fixed words | Write your chapter in | What to expect |
|---|---|---|---|
| `--language hi-IN` (the default) | Hindi | **Hindi, in Hindi script**, with maths between `$` signs | **Recommended.** This is what the sample uses and what was tested. |
| `--language en-IN` | Indian English | **English** | The English words are built in ("equals", "square metre", "Row 1") but have **not been tested** with a real run. Listen to a short test first. |
| Anything else, like `ta-IN` | None yet | | The program stops with `Language ta-IN has no fixed words yet.` before anything is charged. You can add them ([how](#add-another-language)). **Not tested.** |

**Why is the sample in Hindi?** Hindi-medium schools have the fewest accessible textbooks, and Timbre 3 is built for Indian languages. So the sample is a short, made-up Class 8 science chapter on force and pressure, with a formula, a worked example, a picture and a table.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("bal aur daab") can be read in more than one way, so the voice may guess wrong. **Hindi typed in English letters is not recommended, and not tested.** Maths is the one exception: write it in the usual symbols between `$` signs, and the program says it in Hindi.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `daab` in English letters and it turns into `दाब` as you go. Paste the result into your chapter.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_talking_book.py](make_talking_book.py) | **The program itself.** You run this. It also holds the fixed words, including how maths is said, in Hindi and English. | No, unless you want to add a symbol, a unit or a language ([how](#how-to-write-maths)) |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [chapter.md](chapter.md) | **The chapter:** a short Class 8 science chapter in Hindi, "बल और दाब" (force and pressure), with headings, a formula, a worked example, a picture description, a table and a list. | **Yes**, to use your own ([how](#write-your-own-chapter)) |
| [ncc_template.html](ncc_template.html) | The look of the navigation page: large text, high contrast, a dark mode and a clear focus outline. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. `spoken.json`, the clips, playlists and navigation files are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`32-accessible-textbook`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Where to type this:** in the same terminal, with the line starting `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**4a. Prepare the spoken text.** This step never sends anything, so it is always free. The test goes into `out/test_book`, so it doesn't mix with the real run.

**Windows:**

```powershell
python make_talking_book.py prepare --out out/test_book
```

**Mac:**

```bash
python3 make_talking_book.py prepare --out out/test_book
```

**You should see** one line per part of the chapter, then a summary:

```text
Chapter chapter.md: 14 blocks.
  b01  heading 1  अध्याय 8: बल और दाब
  b02  heading 2  8.1 बल क्या है?
  b03  paragraph  किसी वस्तु को धकेलना या खींचना बल कहलाता है। बल से रुकी हुई वस
  ...
  b06  equation   पी बराबर एफ़ बटा ए।
  ...
  b12  table      सारणी 8.1: एक ही ईंट, अलग-अलग फलक नीचे। इसमें 4 स्तंभ और 3 पंक
  b13  heading 3  याद रखें
  b14  list       बल जितना ज़्यादा, दाब उतना ज़्यादा। जिस क्षेत्रफल पर बल लगे, व
Saved spoken.json to out\test_book: 14 clips to make, 4 with maths, about 1324 billable characters.
Next: read out\test_book\spoken.json, then run render.
```

(On a Mac the folder is shown as `out/test_book`.)

**4b. Test making the audio.**

**Windows:**

```powershell
python dry_run.py make_talking_book.py render --spoken out/test_book/spoken.json
```

**Mac:**

```bash
python3 dry_run.py make_talking_book.py render --spoken out/test_book/spoken.json
```

**You should see** one line per clip with its length, then a summary:

```text
  01  heading     2.3s  अध्याय 8: बल और दाब
  02  heading     2.9s  8.1 बल क्या है?
  03  paragraph  13.8s  किसी वस्तु को धकेलना या खींचना बल कहलाता है। बल से रुकी हु
  ...
  12  table      32.7s  सारणी 8.1: एक ही ईंट, अलग-अलग फलक नीचे। इसमें 4 स्तंभ और 3
  13  heading     1.4s  याद रखें
  14  list        7.8s  बल जितना ज़्यादा, दाब उतना ज़्यादा। जिस क्षेत्रफल पर बल लग
Saved 14 clips, 5 section playlists, chapter.m3u8, ncc.html and navigation.json to out\test_book (1.9 min). Billable characters: 1324
[dry run] 14 request(s), 1324 billable characters
```

The clips in `out/test_book/audio` are just beeps, as long as the real speech would roughly be. **That's expected.** The playlists and `ncc.html` are real, so you can already open `ncc.html` and move around it.

### Step 5: Run the sample chapter for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**5a. Prepare** (free):

**Windows:**

```powershell
python make_talking_book.py prepare
```

**Mac:**

```bash
python3 make_talking_book.py prepare
```

**You should see** the same 14 lines as in Step 4a, ending with `Saved spoken.json to out\book`.

**5b. Read what the student will hear.** Open `out/book/spoken.json` in a text editor (VS Code is best for Hindi). Every `"text"` is exactly what will be spoken. For the sample, you don't need to change anything. With your own chapter, this is where you fix a reading ([how](#fix-a-line-before-it-is-voiced)).

**5c. Render the talking book:**

**Windows:**

```powershell
python make_talking_book.py render
```

**Mac:**

```bash
python3 make_talking_book.py render
```

This takes about 30 seconds and costs about ₹2.40. **You should see:**

```text
  01  heading     3.7s  अध्याय 8: बल और दाब
  02  heading     5.3s  8.1 बल क्या है?
  03  paragraph  14.0s  किसी वस्तु को धकेलना या खींचना बल कहलाता है। बल से रुकी हु
  04  heading     3.0s  8.2 दाब
  05  paragraph  11.4s  किसी सतह के हर एक वर्ग मीटर पर लगने वाले बल को दाब कहते है
  06  equation    3.9s  पी बराबर एफ़ बटा ए।
  07  paragraph  12.3s  यहाँ पी दाब है, एफ़ बल है और ए वह क्षेत्रफल है जिस पर बल ल
  08  figure      9.6s  चित्र: एक ही ईंट तीन तरह से रखी है: लेटी हुई, करवट पर और ख
  09  heading     4.8s  उदाहरण 8.1
  10  paragraph  11.5s  20 न्यूटन भार की एक ईंट अपने सबसे बड़े फलक पर लेटी है। इस 
  11  equation    8.9s  पी बराबर 20 न्यूटन बटा 0.08 वर्ग मीटर बराबर 250 पास्कल।
  12  table      49.9s  सारणी 8.1: एक ही ईंट, अलग-अलग फलक नीचे। इसमें 4 स्तंभ और 3
  13  heading     2.7s  याद रखें
  14  list        8.4s  बल जितना ज़्यादा, दाब उतना ज़्यादा। जिस क्षेत्रफल पर बल लग
Saved 14 clips, 5 section playlists, chapter.m3u8, ncc.html and navigation.json to out\book (2.5 min). Billable characters: 1324
```

**How to read a line:** `11  equation  8.9s  पी बराबर ...` is clip number 11, an equation, 8.9 seconds long (including half a second of silence at the end), followed by the start of what is said.

The headings "8.1" and "उदाहरण 8.1" are longer than their words because a new printed page starts there, so they begin with "पृष्ठ 112" and "पृष्ठ 113". Timbre reads "0.08" as "शून्य दशमलव शून्य आठ" and the section number "8.1" as "आठ दशमलव एक". The table is the longest clip, at 50 seconds, because every value is read with its column's name: thorough, but slow to sit through. That is why it is a clip of its own, so a student can skip it or come back to it.

### Step 6: Listen and move around

Open the `out` folder inside this folder, then the `book` folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `ncc.html` | **The navigation page.** Headings, the text of every part, and a play button under each. | Double-click to open it in a web browser. With a screen reader (NVDA, JAWS, VoiceOver or TalkBack), press **H** to jump from heading to heading. |
| `chapter.m3u8` | The whole chapter as a playlist. | Open it in VLC (free) or another player that opens playlists. **Next** and **previous** move one part at a time. |
| `sections/` | One playlist per heading, such as `03_8-2.m3u8` for "8.2 दाब" and everything under it. Each render deletes the playlists the last one made (they are listed in `navigation.json`), so none is left from a heading you renamed or removed. A playlist you made or copied yourself stays. | The same way as `chapter.m3u8`. |
| `audio/` | The 14 clips, numbered in reading order. `manifest.json` in here remembers what each clip says, so unchanged clips aren't made again. Clips you no longer need stay here until you delete them. | Double-click a clip to play it. |
| `spoken.json` | The words of every clip, from Step 5a. | Any text editor. It looks best in VS Code. |
| `navigation.json` | Every heading, page and clip with its start time. | For developers ([Share it with students](#share-it-with-students)). |

Here is part of `sections/03_8-2.m3u8`. A player shows the words after the comma as the track name, and a screen reader reads them out:

```text
#EXTM3U
#PLAYLIST:8.2 दाब
#EXTINF:3,शीर्षक: 8.2 दाब
../audio/004_heading.wav
#EXTINF:11,अनुच्छेद: किसी सतह के हर एक वर्ग मीटर पर लगने वाले बल को दाब कहते हैं।
../audio/005_paragraph.wav
#EXTINF:4,समीकरण: पी बराबर एफ़ बटा ए।
../audio/006_equation.wav
...
```

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7 (optional): Fix a line and voice only that line

Open `out/book/spoken.json`, change one `"text"` (for example `"याद रखें"` to `"याद रखिए"`), save, and run [Step 5c](#step-5-run-the-sample-chapter-for-real) again. Only the clip you changed is sent to Gnani. The others are reused from `out/book/audio`. Running render again with nothing changed costs 0 characters.

## Make it your own

### Write your own chapter

Make a copy of [chapter.md](chapter.md), give it a name like `my_chapter.md`, and open it in any text editor (Notepad, TextEdit, VS Code). Replace the sample text with your own chapter.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### What you write, and what the student hears

| In the chapter | Write it like this | The student hears |
|---|---|---|
| **A heading** | `#` for the chapter title, `##` for a section, `###` for a part of a section, then a space and the heading | The heading, as its own clip. Each heading gets a playlist. **At least one heading is needed.** |
| **A paragraph** | Plain lines of text, with an empty line before the next paragraph | The paragraph, as one clip. `**bold**` and `*italics*` are read as plain words. |
| **A list** | Each item on its own line, starting with `- ` (or `1. `) | All the items in one clip, each ending with a pause. |
| **Maths in a sentence** | Between single dollar signs: `यहाँ $P$ दाब है` | The maths in words, inside the sentence ([how to write maths](#how-to-write-maths)). |
| **An equation on its own line** | Between double dollar signs, on its own line: `$$P = \frac{F}{A}$$` | The equation in words, a little slower, as its own clip. |
| **A table** | Rows with `\|` between cells, a line like `\|---\|---\|` under the header row | The caption, the number of columns and rows, then each row with every value after its column's name. |
| **A table caption** | A line starting with `सारणी` right above the table: `सारणी 8.1: ...` | Read at the start of the table clip. |
| **A picture** | `![what the picture shows](picture.png)` on its own line | "चित्र:" and your description. **The description between `[` and `]` is needed**, because the student can't see the picture. The picture file itself isn't needed. |
| **A new printed page** | `<!-- page 113 -->` on its own line, where page 113 starts | "पृष्ठ 113" at the start of the next clip, so the student can follow "open page 113" in class. It's also marked on the navigation page. |

#### Example: the start of the sample, explained

The left side is exactly what's in [chapter.md](chapter.md). The right side (after `->`) is an explanation and is **not** part of the file.

```text
# अध्याय 8: बल और दाब                   -> the chapter title, clip 1
                                          -> an empty line between parts
<!-- page 112 -->                         -> page 112 starts here: "पृष्ठ 112" is said first in clip 2
                                          ->
## 8.1 बल क्या है?                         -> a section heading, clip 2, with its own playlist
                                          ->
किसी वस्तु को धकेलना या खींचना **बल** ...      -> a paragraph, clip 3 ("बल" is read normally)
                                          ->
$$P = \frac{F}{A}$$                       -> an equation, read "पी बराबर एफ़ बटा ए"
```

#### How to write maths

Write maths the way most maths tools do (it's called **LaTeX**). The program says it in the words a Hindi-medium teacher uses:

| You write | The student hears |
|---|---|
| `$P = \frac{F}{A}$` | पी बराबर एफ़ बटा ए |
| `$P = \frac{20\ \text{N}}{0.08\ \text{m}^2}$` | पी बराबर 20 न्यूटन बटा 0.08 वर्ग मीटर |
| `$1\ \text{Pa} = 1\ \text{N/m}^2$` | 1 पास्कल बराबर 1 न्यूटन प्रति वर्ग मीटर |
| `$x^2 + y^2 = r^2$` | एक्स का वर्ग धन वाई का वर्ग बराबर आर का वर्ग |
| `$10^{5}$` | 10 की घात 5 |
| `$v_1 - v_2$` | वी 1 ऋण वी 2 |
| `$2 \times (a + b)$` | 2 गुणा कोष्ठक खुला ए धन बी कोष्ठक बंद |
| `$\frac{a + b}{2}$` | भिन्न शुरू, ए धन बी, बटा, 2, भिन्न ख़त्म |
| `$\sqrt{x^2 + 9}$` | वर्गमूल शुरू, एक्स का वर्ग धन 9, वर्गमूल ख़त्म |
| `$\text{दाब} = \frac{\text{बल}}{\text{क्षेत्रफल}}$` | दाब बराबर बल बटा क्षेत्रफल |

The rules:

- **Put units in `\text{ }`**, like `20\ \text{N}`. Without it, `N` is read as the letter "एन". `\ ` (a backslash and a space) just keeps a gap on the printed page; nothing is said for it.
- **Units in ordinary sentences are said in full too.** After a number, `5cm`, `5 सेमी` and `5 से.मी.` all become "5 सेंटीमीटर", so the voice never spells out a short form as "से-मी". The same goes for mm, km, m, kg, g, mL, Hz, Pa and °C and their Hindi short forms (मिमी, किमी, मी, किग्रा, ग्रा, मिली, ली). Add more to `"unit_short"` in `WORDS`.
- **A fraction, root or power with more than one item inside, or a fraction or root with something right beside it,** is read with a clear start and end ("भिन्न शुरू ... भिन्न ख़त्म"), so the student knows exactly where it stops. That is how `\frac{1}{2}mv^2` and `\frac{1}{2mv^2}` sound different.
- **Numbers are kept as digits.** Timbre says "0.08" as "शून्य दशमलव शून्य आठ".
- **Capital and small letters sound the same** (`m` and `M` are both "एम"). If both appear in one formula, say which is which in the sentence around it.
- **Symbols the program doesn't know yet** (like `<` or `\beta`) stop prepare with a message naming the symbol, before anything is charged. Add them to `"maths"` in `WORDS` near the top of [make_talking_book.py](make_talking_book.py): for example `"<": "से कम"`. Units go in `"units"` the same way, like `"lbs": "पाउंड"`.

#### A blank template to start from

Copy this into a new file and replace each part in capitals:

```markdown
# CHAPTER NUMBER AND TITLE

<!-- page PAGE NUMBER -->

## SECTION NUMBER AND HEADING

YOUR PARAGRAPH.

$$YOUR EQUATION$$

![WHAT THE PICTURE SHOWS, FOR A STUDENT WHO CAN'T SEE IT](picture.png)

सारणी NUMBER: YOUR CAPTION

| COLUMN 1 | COLUMN 2 |
|---|---|
| VALUE | VALUE |
```

**Keep the table's shape exactly like the example:** a `|` at the start and end of every row, the same number of cells in every row, and the `|---|---|` line under the header row. If you break this, the program stops with a message that names the line to look at.

#### Check your chapter for free

Prepare never sends anything, so it is always free. Run it on your chapter, with the test going into its own folder:

**Windows:**

```powershell
python make_talking_book.py prepare --chapter my_chapter.md --out out/my_book
```

**Mac:**

```bash
python3 make_talking_book.py prepare --chapter my_chapter.md --out out/my_book
```

This checks every heading, table, picture, symbol and tag, and prints the billable characters. Then check the audio side for free:

**Windows:**

```powershell
python dry_run.py make_talking_book.py render --spoken out/my_book/spoken.json
```

**Mac:**

```bash
python3 dry_run.py make_talking_book.py render --spoken out/my_book/spoken.json
```

When you're happy, run the same render command without `dry_run.py`.

### Fix a line before it is voiced

`out/<your book>/spoken.json` holds one entry per clip. Read every `"text"` before you render: **it is exactly what the student will hear.**

```json
{
  "id": "b11",
  "kind": "equation",
  "text": "<slow> पी बराबर 20 न्यूटन बटा 0.08 वर्ग मीटर बराबर 250 पास्कल।"
},
```

| Field | What it means | Can you change it? |
|---|---|---|
| `id` | The part's number, in reading order. | No |
| `kind` | `heading`, `paragraph`, `list`, `table`, `equation` or `figure`. Shown as the track name. | No |
| `level` | Headings only: 1 for `#`, 2 for `##`, 3 for `###`. | No |
| `page` | The printed page that starts here. Said before the text. | Yes, or remove the line |
| `text` | What is spoken. | **Yes.** Keep the quotes around it. Don't leave `$`, `\` or `\|` in it. |

If you run prepare again on the same folder, it writes a new `spoken.json` without your changes. The old one is kept as `spoken_DATE-TIME.json`, so you can copy your changes back. Fix the chapter itself too if you'll reuse it.

### Change the voice or speed

Add `--voice` to the render command to pick another voice, and `--speed` to make it slower (`0.8`) or faster (`1.2`). For example:

**Windows:**

```powershell
python make_talking_book.py render --voice Kalpana --speed 0.8
```

**Mac:**

```bash
python3 make_talking_book.py render --voice Kalpana --speed 0.8
```

All clips are made again, because each one changes. Many blind students who use screen readers every day prefer fast speech; the speed buttons in VLC or a phone player let each student choose, without making the clips again.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Use one voice for a whole book, so students get used to it.

### Add feelings with audio tags

The program already puts `<slow>` in front of every equation. You can add tags in your chapter or in `spoken.json` too, like `<pauses>` before the answer to a question. The effect lasts until the next tag or the end of the clip.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<slw>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included. A textbook rarely needs more than `<slow>` and `<pauses>`.

### Add another language

Near the top of [make_talking_book.py](make_talking_book.py) is `WORDS`, with a block for `hi-IN` and one for `en-IN`. To add, say, Marathi: copy the whole `hi-IN` block, rename it `mr-IN`, and translate every value, keeping the words in curly brackets (like `{rows}`) as they are. The maths words (`"maths"`, `"frac"`, `"units"` and so on) matter most: ask a teacher of that language how they say each one. Then run prepare with `--language mr-IN`. **Not tested.**

### Tips for a talking textbook

- **Give every picture a real description.** Say what a sighted student would notice: "खड़ी ईंट का सबसे छोटा फलक ज़मीन को छूता है", not "ईंट का चित्र". The program won't run without one.
- **Name table columns so they read well before a number.** "बल, न्यूटन में: 20" is clear when heard. "बल (N): 20" is read as "बल एन 20".
- **Keep tables small.** Each value is read with its column's name, so a 3-row, 4-column table takes about 50 seconds. Split a large table, or describe its pattern in a sentence above it.
- **Add the printed page numbers.** Students in a mixed class need to find "page 113" when the teacher says it.
- **Have a teacher check every equation in spoken.json once,** especially symbols that mean different things in different subjects. The words are fixed, so a reading that is right once stays right.

## Share it with students

- **On a phone:** copy the whole `out/book` folder to the phone (by cable, or as a zip on WhatsApp or Google Drive). Open `chapter.m3u8` or a section's playlist in VLC (free on Android and iPhone). The track names are read out by TalkBack or VoiceOver.
- **On a computer:** open `ncc.html` in any browser. With NVDA (free), press **H** for the next heading and **Shift + H** for the previous one, and **Enter** on a play button.
- **On a school website:** upload the whole folder. `ncc.html` then works as a page students can open from any device.
- **In your own app:** `navigation.json` lists every section with its level, title, playlist, start time and clips, and every printed page with the clip where it starts. Build a player with "next heading", "previous paragraph" and "go to page" buttons from it:

```javascript
const nav = await (await fetch("navigation.json")).json();
const page113 = nav.pages.find(p => p.page === "113");          // {page: "113", clip: "b09", start: ...}
const clip = nav.clips.find(c => c.id === page113.clip);
new Audio(clip.file).play();
```

- **For a full DAISY or EPUB 3 talking book,** which dedicated DAISY players can open, use the free tools from the [DAISY Consortium](https://daisy.org). The clips and `spoken.json` from this cookbook give you the audio and the text to start from.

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
| `Error: File not found: ...my_chapter.md` | The chapter isn't where the command says. | Check the file name, and that the file is in this folder. |
| `Error: File not found: ...out\book\spoken.json` | Render can't find the spoken text. | Run prepare first ([Step 5a](#step-5-run-the-sample-chapter-for-real)), or give the right folder with `--spoken`. |
| `Error: my_chapter.md has no headings. ...` | The chapter has no line starting with `#`. | Add headings, like `# अध्याय 1` and `## 1.1 ...`. See [Write your own chapter](#write-your-own-chapter). |
| `Error: The picture on line 17 of my_chapter.md has no description. ...` | A picture's `[ ]` is empty. | Write what the picture shows between `[` and `]`. |
| `Error: The table on line 29 of my_chapter.md needs a header row, a line like \|---\|---\| under it, ...` | The table is missing its `\|---\|` line, or has no rows of values. | Compare it with the [blank template](#a-blank-template-to-start-from). |
| `Error: Row 3 of the table on line 29 of my_chapter.md has 3 cells, but the header has 4. ...` | A row has a cell too few or too many. | Count the `\|` signs in that row. An empty cell is `\| \|`, and is read as "खाली". |
| `Error: The equation that starts on line 13 of my_chapter.md has no closing $$.` | An equation's closing `$$` is missing. | Add `$$` at the end of the equation, before the next empty line. |
| `Error: Line 9 of my_chapter.md: the maths $a < b$ uses '<', which has no spoken words yet. ...` | A symbol, command (like `\beta`) or unit (like `lbs`) isn't in the program's maths words. | Write it another way, or add it to `"maths"` or `"units"` in `WORDS` ([how](#how-to-write-maths)). |
| `Error: Line 9 of my_chapter.md: the maths $\frac{a}{b$ has a { with no matching }.` | A `{` or `(` isn't closed, or a `}` or `)` was never opened. | Count the brackets in that maths. |
| `Error: Line 9 of my_chapter.md has an empty pair of $ signs.` | `$$` appears inside a sentence, or `$ $` has nothing in it. | Remove the empty pair, or put the maths between them. |
| `Error: Language ta-IN has no fixed words yet. ...` | `--language` isn't `hi-IN` or `en-IN`. | Use one of those, or [add the language](#add-another-language). |
| `Error: 'Shivanii' (--voice) is not a voice this cookbook uses. Choose one of: ...` | The voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: --speed must be 0.8, 1.0 or 1.2.` | Timbre 3 has only these three speeds. | Pick one of them. |
| `Error: b06 in spoken.json still has $, \ or \| in its text. ...` | An edited line in `spoken.json` still has maths or table symbols. | Write it out in words ([how](#fix-a-line-before-it-is-voiced)). |
| `Error: b04 in spoken.json has no text to speak.` | A `"text"` in `spoken.json` is empty. | Put the words back, or run prepare again. |
| `Error: Expecting ',' delimiter: line 9 column 25 ...` (or another `Expecting ...` message) | `spoken.json` has a punctuation mistake near that line after an edit: a missing quote or comma. | Compare that line with the [example](#fix-a-line-before-it-is-voiced), or run prepare again to start fresh. |
| `Error: Missing field 'language' in an input file. ...` | A name the program needs was deleted from `spoken.json`. | Run prepare again to start fresh. |
| `Error: Unknown audio tag(s) ['slw'] ...` | A tag in the chapter or `spoken.json` is misspelled or not supported. | Use only the [13 tags](#add-feelings-with-audio-tags). |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The Hindi sounds wrong, or is read like English | The chapter is Hindi typed in English letters, or a symbol is outside the `$` signs. | Write Hindi in Hindi script and put all maths between `$` signs. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  A[chapter.md] --> B[split into headings,<br/>paragraphs, tables,<br/>equations, pictures]
  B --> C[tables row by row,<br/>maths in words,<br/>by fixed rules]
  C --> D[spoken.json<br/>a teacher reads it]
  D --> E[Timbre 3<br/>one clip per part]
  E --> F[playlist per heading<br/>chapter.m3u8]
  E --> G[ncc.html<br/>navigation.json]
```

Reading it left to right:

1. **chapter.md** is the chapter you typed.
2. **Split into headings, paragraphs, tables, equations, pictures.** Each becomes one part, in reading order, with the printed page it starts on.
3. **Tables row by row, maths in words, by fixed rules.** Each table value is read after its column's name, each piece of maths in the words a teacher uses, each picture from its description.
4. **spoken.json, a teacher reads it.** Every word the student will hear, in one file to check and correct. Nothing has been sent or charged yet.
5. **Timbre 3, one clip per part.** Only new or changed text is sent.
6. **Playlist per heading, chapter.m3u8.** Each heading's playlist covers everything under it, down to the next heading of the same level.
7. **ncc.html, navigation.json.** A page a screen reader can move around by heading, and the same structure for apps.

## For developers: how the code works

Everything is in one file, [make_talking_book.py](make_talking_book.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the text. Runs `make_talking_book.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `WORDS` | Per language: the fixed words (table, row, page, labels) and the maths vocabulary. |
| `MathsReader`, `say_maths()` | A small recursive reader for school LaTeX: numbers, letters, operators, `\frac`, `\sqrt`, `^`, `_`, brackets, Greek letters and `\text{}` units. |
| `parse_chapter()` | Markdown into blocks: heading, paragraph, list, table (with caption), equation, figure, and page markers. |
| `clean_inline()`, `spoken_text()`, `with_page()` | The words for each block, with inline maths swapped in and the page said first. |
| `prepare()` | Writes `spoken.json`. Sends nothing. |
| `render_clip()`, `split_long()` | Voices one block, splitting text over 800 characters at sentence ends, and skips text already in `audio/manifest.json`. |
| `remove_old_playlists()` | Deletes the section playlists that the last render listed in `navigation.json`. Other files in `sections/` stay. |
| `load_spoken()`, `render()`, `m3u8()`, `write_ncc()` | Check `spoken.json`, make the clips, then the playlists, `navigation.json` and `ncc.html`. |
| `main()` | The two commands and their options. |

### The chapter format

Plain Markdown, so teachers can write it in any editor, and LaTeX maths, which is what most maths tools and many digitised textbooks already use. The sample chapter is made up, not taken from a published textbook:

```markdown chapter.md
## 8.2 दाब

किसी सतह के हर एक वर्ग मीटर पर लगने वाले बल को **दाब** कहते हैं। ...

$$P = \frac{F}{A}$$

यहाँ $P$ दाब है, $F$ बल है और $A$ वह क्षेत्रफल है जिस पर बल लगता है। ...
```

- `<!-- page 113 -->` is an HTML comment, so it is invisible when the Markdown is shown as a page, but `parse_chapter()` attaches the page to the next block.
- A paragraph starting with the language's word for table (`सारणी`) directly above a table becomes its caption.
- An image with an empty alt text is an error, not a warning: a missing description is the most common accessibility failure in digitised books.

### Maths by fixed rules

`MathsReader` tokenises the LaTeX and walks it recursively. `\text{...}` is pulled out before tokenising so its spaces survive, and a unit's power goes on the last unit, which is how "N/m²" becomes "न्यूटन प्रति वर्ग मीटर":

```python
elif unit and n_text in ("2", "3"):  # m^2 is "square metre": the power goes on the last unit
    key = "unit_squared" if n_text == "2" else "unit_cubed"
    words = words[:-1] + [self.w[key].format(u=words[-1])]
```

- **Deterministic on purpose.** A language model can make maths sound natural, but it can also write 250 as "दो सौ पचास", drop a number, or carry words in from the sentence around it. For a student who writes the equation down from what they hear, the same reading every time matters more.
- **Fractions and roots with more than one term** use `frac_long` and `sqrt_long` ("भिन्न शुरू ... भिन्न ख़त्म"), following the start/end markers that maths-speech standards such as MathSpeak use. Simple ones stay short ("एफ़ बटा ए").
- **Anything unknown raises `ValueError`** with the line number and the symbol, at prepare time, so nothing is paid for a book that would read a symbol out wrong.
- Timbre reads digits itself: "0.08" comes out as "शून्य दशमलव शून्य आठ", "250" as "दो सौ पचास", and the section number "8.1" as "आठ दशमलव एक".

### Tables

Each value is read with its column header, the way a screen reader announces a table cell:

```text
सारणी 8.1: एक ही ईंट, अलग-अलग फलक नीचे। इसमें 4 स्तंभ और 3 पंक्तियाँ हैं। पंक्ति 1। ईंट कैसे रखी है: लेटी हुई;
बल, न्यूटन में: 20; क्षेत्रफल, वर्ग मीटर में: 0.08; दाब, पास्कल में: 250। पंक्ति 2। ...
```

The 4-by-3 sample table is 49.9 s of audio. That is the price of being unambiguous, and the reason a table is always its own clip.

### Playlists and navigation

A heading's section runs until the next heading of the same or a higher level, so `03_8-2.m3u8` includes example 8.1 and its table. Track names come from the clip's label and text, with the label left out when the text already starts with it ("चित्र: ..."). `ncc.html` borrows the DAISY 2.02 idea of a navigation centre (`ncc:` meta tags, `h1` to `h6` headings, `page-normal` page markers) but is not a conformant DAISY book: there are no SMIL files.

### Clips made once

`audio/manifest.json` maps each clip file to the exact text, voice, language and speed it was made with. `render_clip()` skips a clip whose entry matches, and a block added above shifts every number after it. So before anything is voiced, `reuse_moved_clips()` finds the clips that only moved, reads them all, then writes them under their new numbers:

```python
for path, (audio, entry) in moved.items():
    path.write_bytes(audio)
    manifest[path.name] = entry
```

The manifest is written in a `finally`, so a run that stops halfway keeps what it has already paid for.

You get:

- `out/book/spoken.json`: what each clip says, for a teacher to check.
- `out/book/audio/`: one 24 kHz WAV per block, plus `manifest.json`.
- `out/book/sections/*.m3u8` and `out/book/chapter.m3u8`: playlists with track names.
- `out/book/ncc.html`: the navigation page.
- `out/book/navigation.json`: sections, pages and clips with start times.

### Commands and options

The program has two commands. Type the command name right after `make_talking_book.py`.

`prepare`: turn the chapter into `spoken.json`. Free; nothing is sent.

| Option | Default | Meaning |
|---|---|---|
| `--chapter` | `chapter.md` | The chapter, in Markdown |
| `--language` | `hi-IN` | The chapter's language: `hi-IN` or `en-IN`, or one you add to `WORDS` |
| `--out` | `out/book` | Where to save `spoken.json` |

`render`: voice `spoken.json` with Timbre 3 and build the playlists and navigation files.

| Option | Default | Meaning |
|---|---|---|
| `--spoken` | `out/book/spoken.json` | The checked spoken text |
| `--out` | the folder `spoken.json` is in | Where to save the talking book |
| `--voice` | `Shivani` | One of the 13 voices |
| `--speed` | normal | 0.8, 1.0 or 1.2 |
| `--template` | `ncc_template.html` | The look of the navigation page |

Defaults are found next to the script, so it runs from any folder.

## Accessibility

- **Test with the students who will use it.** A blind reader on NVDA, JAWS, VoiceOver or TalkBack will notice things no checklist does: a track name that is too long, a table that needs a summary first, a speed that is too slow.
- **This is not a certified DAISY or EPUB book.** It follows the DAISY idea (navigation by heading and page, every part on its own), but dedicated DAISY players need a conformant book ([Share it with students](#share-it-with-students)).
- **Have a subject teacher check every reading of maths and every picture description** before a book goes to students. The voice says what `spoken.json` says.
- **Copyright:** check with your school or organisation before converting a published textbook. Indian copyright law has an exception for making accessible copies for people with disabilities, but how it applies to you is a question for them, not this guide.
- The sample voice is a Timbre 3 voice, and the sample chapter is made up.

## Cost

Gnani charges ₹18 per 10,000 characters, and tags count as characters (angle brackets included). The sample chapter is 1,324 characters, so it costs about ₹2.40 and makes 2.5 minutes of audio. Prepare is always free. Rendering again with nothing changed costs nothing, and after a fix only the changed clips are paid for. A longer chapter scales with its text: if your chapter comes to 30,000 characters, that is about ₹54. Tables cost more per line than they look, because every value is read with its column's name. [Step 4](#step-4-test-it-for-free) tells you the exact count for your own chapter before you spend anything.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 30 Nov 2026 with `timbre-v3.0`, Python 3.14. The sample chapter is made up, not from a published textbook.

## Next steps

Other Timbre cookbooks that build on this one:

- **Listen-to-article for publishers**, for one continuous recording with chapter markers instead of separate clips
- **Brand pronunciation management**, to control how Timbre says subject terms and names that come out wrong
- **Reading fluency assessment for schools**, to hear students read aloud in class

<details>
<summary><strong>Full script</strong> (the whole of make_talking_book.py, for reading on the web)</summary>

```python make_talking_book.py
"""Turn a textbook chapter (Markdown) into audio a blind student can move through by heading, with tables and maths read out properly.

Two steps, so a teacher reads every spoken line before anything is voiced:
    python3 make_talking_book.py prepare --chapter chapter.md --out out/book
    python3 make_talking_book.py render  --spoken out/book/spoken.json --voice Shivani

prepare is free: it turns tables into row-by-row speech and maths into words, by fixed rules.
render voices the checked text with Timbre 3: one clip per heading, paragraph, table, equation and
picture, a playlist per heading, and a navigation page (ncc.html) in the spirit of a DAISY talking book.
"""

from __future__ import annotations

import argparse
import html
import io
import json
import os
import re
import time
import wave
from datetime import datetime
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

AUDIO = AudioConfig(sample_rate=24000)  # speech only; small enough to copy a whole book to a phone
MAX_CHARS = 800  # longer blocks are split at sentence ends and joined back into one clip
TAIL_MS = {"heading": 800, "other": 500}  # silence after each clip, added locally, so it costs nothing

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


# The fixed words the program adds around the chapter's own text, and how it says maths, per language.
# To add a language, copy the hi-IN block, translate every value and keep the {names} as they are.
WORDS = {
    "hi-IN": {
        "stop": "।", "table": "सारणी", "figure": "चित्र", "page": "पृष्ठ",
        "size": "इसमें {cols} स्तंभ और {rows} पंक्तियाँ हैं।", "size_one": "इसमें {cols} स्तंभ और 1 पंक्ति है।",
        "row": "पंक्ति {n}।", "empty": "खाली",
        "labels": {"heading": "शीर्षक", "paragraph": "अनुच्छेद", "list": "सूची", "table": "सारणी",
                   "equation": "समीकरण", "figure": "चित्र"},
        "chapter": "पूरा अध्याय", "playlist": "इस भाग की प्लेलिस्ट",
        "how": "हर शीर्षक पर जाने के लिए अपने स्क्रीन रीडर में H दबाएँ। हर हिस्से के नीचे उसकी आवाज़ है।",
        "maths": {
            "=": "बराबर", "+": "धन", "-": "ऋण", "×": "गुणा", "\\times": "गुणा", "\\cdot": "गुणा",
            "÷": "भाग", "\\div": "भाग", "/": "बटा", ",": ",", "(": "कोष्ठक खुला", ")": "कोष्ठक बंद",
            "\\pi": "पाई", "\\Delta": "डेल्टा", "\\theta": "थीटा", "\\alpha": "अल्फ़ा", "\\lambda": "लैम्डा",
            "\\rho": "रो", "\\mu": "म्यू", "\\%": "प्रतिशत", "\\degree": "डिग्री",
        },
        "frac": "{top} बटा {bottom}", "frac_long": "भिन्न शुरू, {top}, बटा, {bottom}, भिन्न ख़त्म",
        "sqrt": "{x} का वर्गमूल", "sqrt_long": "वर्गमूल शुरू, {x}, वर्गमूल ख़त्म",
        "squared": "{x} का वर्ग", "cubed": "{x} का घन",
        "power": "{x} की घात {n}", "power_long": "{x} की घात शुरू, {n}, घात ख़त्म",
        "sub": "{x} {n}", "sub_long": "{x} पादांक शुरू, {n}, पादांक ख़त्म",
        "unit_squared": "वर्ग {u}", "unit_cubed": "घन {u}", "per": "प्रति",
        "letters": {"A": "ए", "B": "बी", "C": "सी", "D": "डी", "E": "ई", "F": "एफ़", "G": "जी", "H": "एच",
                    "I": "आई", "J": "जे", "K": "के", "L": "एल", "M": "एम", "N": "एन", "O": "ओ", "P": "पी",
                    "Q": "क्यू", "R": "आर", "S": "एस", "T": "टी", "U": "यू", "V": "वी", "W": "डब्ल्यू",
                    "X": "एक्स", "Y": "वाई", "Z": "ज़ेड"},
        "units": {"N": "न्यूटन", "Pa": "पास्कल", "m": "मीटर", "cm": "सेंटीमीटर", "mm": "मिलीमीटर",
                  "km": "किलोमीटर", "kg": "किलोग्राम", "g": "ग्राम", "s": "सेकंड", "h": "घंटा", "J": "जूल",
                  "W": "वाट", "L": "लीटर", "mL": "मिलीलीटर", "V": "वोल्ट", "A": "एम्पियर", "Ω": "ओम",
                  "°C": "डिग्री सेल्सियस", "K": "केल्विन", "Hz": "हर्ट्ज़"},
        # Short forms Hindi textbooks use in sentences. Read as written, सेमी sounds like "se-mi".
        "unit_short": {"सेमी": "सेंटीमीटर", "से.मी.": "सेंटीमीटर", "मिमी": "मिलीमीटर", "मि.मी.": "मिलीमीटर",
                       "किमी": "किलोमीटर", "कि.मी.": "किलोमीटर", "मी": "मीटर", "मी.": "मीटर",
                       "किग्रा": "किलोग्राम", "कि.ग्रा.": "किलोग्राम", "ग्रा": "ग्राम", "ग्रा.": "ग्राम",
                       "मिली": "मिलीलीटर", "ली": "लीटर", "ली.": "लीटर"},
    },
    "en-IN": {
        "stop": ".", "table": "Table", "figure": "Figure", "page": "Page",
        "size": "It has {cols} columns and {rows} rows.", "size_one": "It has {cols} columns and 1 row.",
        "row": "Row {n}.", "empty": "empty",
        "labels": {"heading": "Heading", "paragraph": "Paragraph", "list": "List", "table": "Table",
                   "equation": "Equation", "figure": "Figure"},
        "chapter": "Whole chapter", "playlist": "Playlist for this part",
        "how": "Press H in your screen reader to move from heading to heading. Each part has its audio below it.",
        "maths": {
            "=": "equals", "+": "plus", "-": "minus", "×": "times", "\\times": "times", "\\cdot": "times",
            "÷": "divided by", "\\div": "divided by", "/": "over", ",": ",", "(": "open bracket",
            ")": "close bracket", "\\pi": "pi", "\\Delta": "delta", "\\theta": "theta", "\\alpha": "alpha",
            "\\lambda": "lambda", "\\rho": "rho", "\\mu": "mu", "\\%": "percent", "\\degree": "degrees",
        },
        "frac": "{top} over {bottom}", "frac_long": "start fraction, {top}, over, {bottom}, end fraction",
        "sqrt": "the square root of {x}", "sqrt_long": "start root, {x}, end root",
        "squared": "{x} squared", "cubed": "{x} cubed", "power": "{x} to the power {n}",
        "power_long": "{x} to the power, start, {n}, end power",
        "sub": "{x} {n}", "sub_long": "{x} subscript, start, {n}, end subscript",
        "unit_squared": "square {u}", "unit_cubed": "cubic {u}", "per": "per",
        "letters": {c: c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"},
        "units": {"N": "newton", "Pa": "pascal", "m": "metre", "cm": "centimetre", "mm": "millimetre",
                  "km": "kilometre", "kg": "kilogram", "g": "gram", "s": "second", "h": "hour",
                  "J": "joule", "W": "watt", "L": "litre", "mL": "millilitre", "V": "volt",
                  "A": "ampere", "Ω": "ohm", "°C": "degree Celsius", "K": "kelvin", "Hz": "hertz"},
    },
}
KINDS = ("heading", "paragraph", "list", "table", "equation", "figure")


def words_for(language: str) -> dict:
    if language not in WORDS:
        raise ValueError(f"Language {language} has no fixed words yet. Add a block for it to WORDS "
                         f"at the top of make_talking_book.py. Ready now: {', '.join(WORDS)}.")
    return WORDS[language]


# ---------------------------------------------------------------------------
# Maths into words, by fixed rules, so the same equation always sounds the same
# ---------------------------------------------------------------------------

TEXT_RE = re.compile(r"\\(?:text|mathrm)\s*\{([^{}]*)\}")
MATHS_TOKEN = re.compile(r"\x01\d+\x01|\d{1,3}(?:,\d{2,3})*,\d{3}(?![\d,])(?:\.\d+)?|\d+(?:\.\d+)?|\\[A-Za-z]+|\\.|[A-Za-z]|[^\x00-\x7F\s×÷Ω°]+|\S")
SKIP = {"\\ ", "\\,", "\\;", "\\!", "\\quad", "\\left", "\\right"}  # spacing and sizing: nothing to say


class MathsReader:
    """Reads school maths written in LaTeX (the text between $ signs) aloud, word by word.

    Covers numbers, letters, + - = × ÷, fractions, powers, subscripts, square roots, brackets,
    a few Greek letters and units written as \\text{N/m}^2. Anything else stops with a clear error.
    """

    def __init__(self, source: str, words: dict, where: str):
        self.texts: list[str] = []

        def hold(match) -> str:  # \text{...} is taken out whole, so the spaces inside it are kept
            self.texts.append(match.group(1))
            return f" \x01{len(self.texts) - 1}\x01 "

        self.tokens = [t for t in MATHS_TOKEN.findall(TEXT_RE.sub(hold, source)) if t not in SKIP]
        self.pos, self.w, self.source, self.where = 0, words, source, where

    def fail(self, why: str) -> ValueError:
        return ValueError(f"{self.where}: the maths ${self.source}$ {why}")

    def peek(self) -> str | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self) -> str:
        if self.pos >= len(self.tokens):
            raise self.fail("ends too early. Check its { } brackets.")
        self.pos += 1
        return self.tokens[self.pos - 1]

    def read(self) -> str:
        words = self.expr(None)
        return " ".join(w for w in words if w)

    def expr(self, until: str | None) -> list[str]:
        out: list[str] = []
        while self.peek() is not None and self.peek() != until:
            out += self.with_powers(*self.atom())
        if until and self.peek() is None:
            raise self.fail(f"has a {'{' if until == '}' else '('} with no matching {until}.")
        if until:
            self.take()
        return out

    def compound(self, words: list[str]) -> bool:
        """True if a fraction's top or bottom, a root or a power holds more than one item, like a + b, 2gh or v^2.
        A number with its unit, like 20 newton or 0.08 square metre, is one item."""
        names = list(self.w["units"].values())
        units = {self.w["per"], *names, *(self.w[k].format(u=u) for k in ("unit_squared", "unit_cubed") for u in names)}
        rest = words[1:] if words and words[0][0].isdigit() else words
        if all(word in units for word in rest):
            return False
        return len(words) > 1 or " " in words[0]

    def beside(self, start: int) -> bool:
        """True if the item that began at token start has another item right next to it, as in \\frac{1}{2}m or g\\sqrt{h}."""
        def is_item(t: str | None) -> bool:
            return t is not None and not t.startswith("\x01") and (t.isalnum() or t[0].isdigit() or t[0] == "\\" and
                                                                   t not in ("\\times", "\\cdot", "\\div", "\\%"))
        before = self.tokens[start - 1] if start else None
        return is_item(self.peek()) or self.peek() in ("(", "{", "^") or is_item(before) or before in (")", "}")

    def wrap(self, key: str, start: int, **parts: list[str]) -> str:
        """\\frac and \\sqrt. With more than one item inside, or an item right beside it, the start and end are
        said too, so the student knows exactly where the fraction or root begins and ends."""
        long = self.beside(start) or any(self.compound(p) for p in parts.values())
        return self.w[key + ("_long" if long else "")].format(**{k: " ".join(v) for k, v in parts.items()})

    def group(self) -> list[str]:
        """One argument, as after \\frac or ^: {...} or a single item."""
        if self.peek() == "{":
            self.take()
            return self.expr("}")
        return self.with_powers(*self.atom())

    def atom(self) -> tuple[list[str], list[str]]:
        """Words for the next item, and the unit words if it is a unit (so a power can say "square metre")."""
        start, t = self.pos, self.take()
        w = self.w
        if t == "{":
            return self.expr("}"), []
        if t in ("}", ")"):
            raise self.fail(f"has a {t} with no matching {'{' if t == '}' else '('}.")
        if t == "(":  # the whole bracket is one item, so (a + b)^2 squares all of it
            return [w["maths"]["("], *self.expr(")"), w["maths"][")"]], []
        if t[0].isdigit():
            return [t], []
        if t.startswith("\x01"):
            return self.units(self.texts[int(t.strip("\x01"))])
        if t == "\\frac":
            top, bottom = self.group(), self.group()
            return [self.wrap("frac", start, top=top, bottom=bottom)], []
        if t == "\\sqrt":
            return [self.wrap("sqrt", start, x=self.group())], []
        if t in ("\\text", "\\mathrm"):
            raise self.fail(f"has {t} without {{ }} around its words.")
        if t in w["maths"]:
            return [w["maths"][t]], []
        if len(t) == 1 and t.upper() in w["letters"]:
            return [w["letters"][t.upper()]], []
        if t.startswith("\\"):
            raise self.fail(f"uses {t}, which has no spoken words yet. Add it to \"maths\" in WORDS at the top "
                            "of make_talking_book.py, or write it another way.")
        if not t.isascii():  # a word in the chapter's own script, such as \text{दाब}: say it as written
            return [t], []
        raise self.fail(f"uses {t!r}, which has no spoken words yet. Add it to \"maths\" in WORDS at the top "
                        "of make_talking_book.py.")

    def units(self, raw: str) -> tuple[list[str], list[str]]:
        """\\text{N/m} becomes newton per metre. Words in the chapter's own script are said as written."""
        if not re.search(r"[A-Za-z°Ω]", raw):  # \text{दाब} or \text{ और }: plain words
            return [raw.strip()], []
        parts = [p.strip() for p in raw.split("/")]
        unknown = [p for p in parts if p not in self.w["units"]]
        if unknown:
            raise self.fail(f"uses the unit {unknown[0]!r}, which has no spoken words yet. Add it to \"units\" "
                            "in WORDS at the top of make_talking_book.py.")
        words = []
        for k, p in enumerate(parts):
            words += ([self.w["per"]] if k else []) + [self.w["units"][p]]
        return words, words

    def with_powers(self, words: list[str], unit: list[str]) -> list[str]:
        while self.peek() in ("^", "_"):
            op = self.take()
            n_words = self.group()
            n_text, long = " ".join(n_words), "_long" if self.compound(n_words) else ""
            if op == "_":
                words = [self.w["sub" + long].format(x=" ".join(words), n=n_text)]
            elif unit and n_text in ("2", "3"):  # m^2 is "square metre": the power goes on the last unit
                key = "unit_squared" if n_text == "2" else "unit_cubed"
                words = words[:-1] + [self.w[key].format(u=words[-1])]
                unit = []
            else:
                key = {"2": "squared", "3": "cubed"}.get(n_text)
                words = [self.w[key].format(x=" ".join(words)) if key
                         else self.w["power" + long].format(x=" ".join(words), n=n_text)]
                unit = []
        return words


def say_maths(source: str, words: dict, where: str) -> str:
    return MathsReader(source, words, where).read()


# ---------------------------------------------------------------------------
# Reading the chapter: Markdown into blocks
# ---------------------------------------------------------------------------

INLINE_MATHS = re.compile(r"(?<![$\\])\$(?!\$)([^$\n]+?)\$(?!\$)")
PAGE_RE = re.compile(r"^<!--\s*page\s+(\S+)\s*-->$", re.I)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
IMAGE_RE = re.compile(r"^!\[(.*)\]\(([^)]*)\)$")
LIST_RE = re.compile(r"^([-*+]|\d+[.)])\s+(.+)$")


def table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def parse_chapter(path: Path, words: dict) -> list[dict]:
    """Blocks in reading order: heading, paragraph, list, table, equation and figure."""
    blocks: list[dict] = []
    para: list[str] = []
    items: list[str] = []
    page = None
    lines = path.read_text(encoding="utf-8").splitlines()

    def add(block: dict) -> None:
        nonlocal page
        if page is not None:
            block["page"] = page
            page = None
        blocks.append(block)

    def flush(n: int) -> None:
        if para:
            add({"kind": "paragraph", "source": " ".join(para), "line": n - len(para)})
            para.clear()
        if items:
            add({"kind": "list", "source": list(items), "line": n - len(items)})
            items.clear()

    i, in_code = 0, False
    while i < len(lines):
        n, line = i + 1, lines[i].strip()
        i += 1
        if line.startswith("```"):
            flush(n)
            in_code = not in_code
            continue
        if in_code:
            continue
        if not line:
            flush(n)
        elif match := PAGE_RE.match(line):
            flush(n)
            page = match.group(1)
        elif line.startswith("$$"):
            flush(n)
            body = line[2:]
            while len(body.rstrip()) < 2 or not body.rstrip().endswith("$$"):
                if i >= len(lines) or not lines[i].strip():  # an equation never spans a blank line
                    raise ValueError(f"The equation that starts on line {n} of {path.name} has no closing $$.")
                body += " " + lines[i].strip()
                i += 1
            body = body.rstrip()[:-2].strip()
            if not body:
                raise ValueError(f"The equation on line {n} of {path.name} is empty.")
            add({"kind": "equation", "source": body, "line": n})
        elif match := HEADING_RE.match(line):
            flush(n)
            add({"kind": "heading", "level": len(match.group(1)), "source": match.group(2), "line": n})
        elif line.startswith("|"):
            flush(n)
            rows = [line]
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            if len(rows) < 3 or not re.fullmatch(r"[|:\-\s]+", rows[1]):
                raise ValueError(f"The table on line {n} of {path.name} needs a header row, a line like "
                                 "|---|---| under it, and at least one row of values.")
            header, body = table_cells(rows[0]), [table_cells(r) for r in rows[2:]]
            for k, row in enumerate(body):
                if len(row) != len(header):
                    raise ValueError(f"Row {k + 1} of the table on line {n} of {path.name} has {len(row)} "
                                     f"cells, but the header has {len(header)}. Every row needs the same number of |.")
            caption = None
            last = blocks[-1] if blocks else None
            if last and last["kind"] == "paragraph" and last["source"].startswith(words["table"]) and "page" not in last:
                caption = blocks.pop()["source"]  # "सारणी 8.1: ..." right above the table is its caption
            add({"kind": "table", "source": {"caption": caption, "header": header, "rows": body}, "line": n})
        elif match := IMAGE_RE.match(line):
            flush(n)
            if not match.group(1).strip():
                raise ValueError(f"The picture on line {n} of {path.name} has no description. Write what it shows "
                                 "between [ and ], for a student who can't see it.")
            add({"kind": "figure", "source": match.group(1).strip(), "line": n})
        elif match := LIST_RE.match(line):
            if para:
                flush(n)
            items.append(match.group(2))
        else:
            if items:
                flush(n)
            para.append(line.lstrip("> ").strip())
    flush(len(lines) + 1)
    if not any(b["kind"] == "heading" for b in blocks):
        raise ValueError(f"{path.name} has no headings. Start each part with # or ## so students can move between them.")
    return blocks


def clean_inline(text: str, words: dict, where: str) -> str:
    """Markdown to plain words, with each piece of maths between $ signs said in words."""
    found: list[str] = []

    def hold(match) -> str:
        maths = match.group(1).strip()
        if not maths:
            raise ValueError(f"{where} has an empty pair of $ signs.")
        found.append(say_maths(maths, words, where))
        return f"\x00{len(found) - 1}\x00"

    text = INLINE_MATHS.sub(hold, text)  # set maths aside first, so x_1 is not taken for italics
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)  # pictures inside a line: keep the description
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)  # links: keep the link text
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"(\*\*|__|\*|_)(.+?)\1", r"\2", text)  # bold and italics
    text = expand_units(text, words)  # before the maths goes back, so only the sentence's own words change
    text = re.sub(r"\x00(\d+)\x00", lambda m: found[int(m.group(1))], text)
    return re.sub(r"\s+", " ", text).strip()


PROSE_UNITS = ("cm", "mm", "km", "kg", "mL", "Hz", "Pa", "°C", "m", "g")  # safe to expand after a number


def expand_units(text: str, words: dict) -> str:
    """'5cm' or '5 सेमी' in a sentence becomes '5 सेंटीमीटर', so the voice never spells out a short form."""
    table = {u: words["units"][u] for u in PROSE_UNITS} | {"ml": words["units"]["mL"]} | words.get("unit_short", {})
    keys = "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True))
    return re.sub(rf"(\d)\s?({keys})(?![\w\u0900-\u0963\u0966-\u097f])", lambda m: f"{m[1]} {table[m[2]]}", text)


def end_with_stop(text: str, words: dict) -> str:
    return text if text[-1:] in ".!?।:;" else text + words["stop"]


def spoken_text(block: dict, words: dict, chapter: str) -> str:
    """What the student hears for one block."""
    kind, source = block["kind"], block["source"]
    where = f"Line {block['line']} of {chapter}"
    say = lambda text: clean_inline(text, words, where)  # noqa: E731
    if kind == "equation":
        text = f"<slow> {end_with_stop(say_maths(source, words, where), words)}"  # maths is easier to follow slower
    elif kind == "list":
        text = " ".join(end_with_stop(say(item), words) for item in source)
    elif kind == "figure":
        text = f"{words['figure']}: {end_with_stop(say(source), words)}"
    elif kind == "table":
        header = [say(h) for h in source["header"]]
        rows = source["rows"]
        parts = [end_with_stop(say(source["caption"]), words)] if source["caption"] else [f"{words['table']}."]
        parts.append((words["size_one"] if len(rows) == 1 else words["size"]).format(cols=len(header), rows=len(rows)))
        for n, row in enumerate(rows, start=1):  # every value with its column name, as a screen reader does
            cells = [f"{h}: {say(c) or words['empty']}" for h, c in zip(header, row)]
            parts.append(f"{words['row'].format(n=n)} {'; '.join(cells)}{words['stop']}")
        text = " ".join(parts)
    else:
        text = say(source)
    check_tags(text)
    return text


def with_page(block: dict, words: dict) -> str:
    """The text to send to Timbre. A new printed page is said first, so the student can follow "open page 113"."""
    if block.get("page"):
        return f"{words['page']} {block['page']}{words['stop']} {block['text']}"
    return block["text"]


# ---------------------------------------------------------------------------
# prepare: the chapter into spoken.json, for a teacher to read (free, nothing is sent)
# ---------------------------------------------------------------------------

def prepare(args) -> None:
    words = words_for(args.language)
    blocks = parse_chapter(args.chapter, words)
    out_blocks, maths_count = [], 0
    print(f"Chapter {args.chapter.name}: {len(blocks)} blocks.")
    for n, block in enumerate(blocks, start=1):
        entry = {"id": f"b{n:02d}", "kind": block["kind"]}
        if block["kind"] == "heading":
            entry["level"] = block["level"]
        if "page" in block:
            entry["page"] = block["page"]
        entry["text"] = spoken_text(block, words, args.chapter.name)
        maths_count += block["kind"] == "equation" or bool(INLINE_MATHS.search(json.dumps(block["source"], ensure_ascii=False)))
        out_blocks.append(entry)
        kind = f"{block['kind']} {block['level']}" if block["kind"] == "heading" else block["kind"]
        print(f"  {entry['id']}  {kind:<10} {TAG_RE.sub('', entry['text']).strip()[:62]}")

    title = next(b["text"] for b in out_blocks if b["kind"] == "heading")
    spoken = {"_note": "Read every \"text\": it is exactly what the student will hear. Fix a line by editing its "
                       "text, keeping the quotes, then run render.",
              "chapter": args.chapter.name, "title": title, "language": args.language, "blocks": out_blocks}
    args.out.mkdir(parents=True, exist_ok=True)
    path, text = args.out / "spoken.json", json.dumps(spoken, ensure_ascii=False, indent=2)
    if path.exists() and path.read_text(encoding="utf-8") != text:  # a teacher may have corrected it: keep that copy
        kept = path.with_name(f"spoken_{datetime.now():%Y%m%d-%H%M%S-%f}.json")
        path.replace(kept)
        print(f"Note: the spoken.json already there was different. It is kept as {kept.name}, with any corrections you made.")
    path.write_text(text, encoding="utf-8")
    chars = sum(len(with_page(b, words)) for b in out_blocks)
    print(f"Saved spoken.json to {args.out}: {len(out_blocks)} clips to make, {maths_count} with maths, "
          f"about {chars} billable characters.")
    print(f"Next: read {args.out / 'spoken.json'}, then run render.")


# ---------------------------------------------------------------------------
# Audio helpers
# ---------------------------------------------------------------------------

def read_wav(data: bytes):
    with wave.open(io.BytesIO(data)) as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    if not frames and len(data) > 44:  # some streamed WAVs carry a zero data size
        frames = data[44:]
    return params, frames


def write_wav(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames)


def seconds_of(path: Path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


SENTENCE_END = re.compile(r"(?<=[.!?।])\s+")


def split_long(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Split at sentence ends and carry the active tag into the next chunk."""
    if len(text) <= max_chars:
        return [text]
    chunks, current = [], ""
    for sentence in SENTENCE_END.split(text):
        if current and len(current) + len(sentence) + 1 > max_chars:
            chunks.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    carried, active = [], None
    for chunk in chunks:
        first = TAG_RE.match(chunk.lstrip())
        if active and not (first and first.group(1) != "pauses"):
            chunk = f"<{active}> {chunk}"
        carried.append(chunk)
        delivery = [t for t in TAG_RE.findall(chunk) if t != "pauses"]
        if delivery:
            active = delivery[-1]
    return carried


def clip_entry(block: dict, voice: str, language: str, speed: float | None) -> dict:
    """Everything that decides how a clip sounds. The same entry means the saved clip can be used again."""
    return {"text": with_page(block, WORDS[language]), "voice": voice, "language": language, "speed": speed}


def render_clip(client: TimbreClient, manifest: dict, path: Path, block: dict, voice: str,
                language: str, speed: float | None) -> int:
    """Voice one block into one clip. Returns billable characters: 0 if this text was already voiced."""
    entry = clip_entry(block, voice, language, speed)
    old = manifest.get(path.name, {})
    if {k: old.get(k) for k in entry} == entry and path.exists():
        return 0
    for name, other in manifest.items():  # a paragraph added above shifts the numbers: reuse, don't pay again
        if name != path.name and {k: other.get(k) for k in entry} == entry and (path.parent / name).exists():
            path.write_bytes((path.parent / name).read_bytes())
            manifest[path.name] = entry
            return 0
    params, frames, billable = None, [], 0
    for chunk in split_long(entry["text"]):
        audio = client.synthesize(chunk, voice=voice, model=MODEL, language=language, speed=speed, audio_config=AUDIO)
        billable += len(chunk)
        p, f = read_wav(audio)
        params = params or p
        frames.append(f)
    ms = TAIL_MS["heading" if block["kind"] == "heading" else "other"]
    frames.append(b"\x00" * int(params.framerate * ms / 1000) * params.sampwidth * params.nchannels)
    write_wav(path, params, b"".join(frames))
    manifest[path.name] = entry
    return billable


def reuse_moved_clips(manifest: dict, wanted: dict[Path, dict]) -> None:
    """A paragraph added above shifts every number after it. Copy each clip that only moved to its new place,
    reading them all before any is overwritten, so only the new paragraph is paid for."""
    fields = ("text", "voice", "language", "speed")
    have = {json.dumps({k: old.get(k) for k in fields}): name for name, old in manifest.items()}
    moved = {}
    for path, entry in wanted.items():
        name = have.get(json.dumps({k: entry[k] for k in fields}))
        now = {k: manifest.get(path.name, {}).get(k) for k in fields}
        if name and (now != entry or not path.exists()) and (path.parent / name).exists():
            moved[path] = ((path.parent / name).read_bytes(), entry)
    for path, (audio, entry) in moved.items():
        path.write_bytes(audio)
        manifest[path.name] = entry


# ---------------------------------------------------------------------------
# render: clips, playlists and the navigation files
# ---------------------------------------------------------------------------

def load_spoken(path: Path) -> dict:
    """Read spoken.json and check every block before the first paid request."""
    spoken = json.loads(path.read_text(encoding="utf-8"))
    words_for(spoken["language"])
    blocks = spoken["blocks"]
    if not blocks:
        raise ValueError(f"{path.name} has no blocks. Run prepare first.")
    ids = [b["id"] for b in blocks]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Block ids in {path.name} must be unique.")
    for b in blocks:
        if b["kind"] not in KINDS:
            raise ValueError(f"{b['id']} in {path.name} has kind {b['kind']!r}. Use one of: {', '.join(KINDS)}.")
        if b["kind"] == "heading" and b.get("level") not in range(1, 7):
            raise ValueError(f"{b['id']} in {path.name} is a heading, so it needs a level from 1 to 6.")
        if not TAG_RE.sub("", b["text"]).strip():
            raise ValueError(f"{b['id']} in {path.name} has no text to speak.")
        if re.search(r"[\\$|]", b["text"]):
            raise ValueError(f"{b['id']} in {path.name} still has $, \\ or | in its text. "
                             "Write the maths or table out in words.")
        check_tags(b["text"])
    if not any(b["kind"] == "heading" for b in blocks):
        raise ValueError(f"{path.name} has no headings, so there is nothing to move between.")
    return spoken


def el(name: str, body: str = "", **attrs) -> str:
    """One HTML element. Built from parts so the sample-tag check never mistakes HTML for audio tags."""
    attr = "".join(f' {k.rstrip("_").replace("_", "-")}="{html.escape(str(v))}"' for k, v in attrs.items())
    return f"<{name}{attr}>{body}</{name}>"


def slug(text: str) -> str:
    """ASCII part of a heading for a file name: "8.1 बल क्या है?" becomes "8-1"."""
    return "-".join(re.findall(r"[0-9A-Za-z]+", text)).lower()[:30]


def track_name(clip: dict, length: int) -> str:
    """What a player or screen reader announces for a clip: "समीकरण: पी बराबर ...". No label twice."""
    text = clip["display"]
    if not text.startswith(clip["label"]):
        text = f"{clip['label']}: {text}"
    return text[:length]


def m3u8(title: str, clips: list[dict], prefix: str) -> str:
    lines = ["#EXTM3U", f"#PLAYLIST:{title}"]
    for c in clips:
        lines += [f"#EXTINF:{round(c['seconds'])},{track_name(c, 70)}", prefix + c["file"]]
    return "\n".join(lines) + "\n"


def remove_old_playlists(out: Path) -> None:
    """Delete the section playlists of the last render: their names are old, but the clips they play are new.

    Only the ones navigation.json lists are deleted, so a playlist you made or copied yourself stays."""
    try:
        sections = json.loads((out / "navigation.json").read_text(encoding="utf-8"))["sections"]
    except (FileNotFoundError, ValueError, KeyError, TypeError):
        return  # no earlier render, or not our file: leave everything
    for section in sections:
        (out / "sections" / Path(section["playlist"]).name).unlink(missing_ok=True)


def render(args) -> None:
    spoken = load_spoken(args.spoken)
    check_voice(args.voice, "--voice")
    if args.speed is not None and args.speed not in SPEEDS:
        raise ValueError("--speed must be 0.8, 1.0 or 1.2.")
    out = args.out or args.spoken.parent
    language, words, blocks = spoken["language"], WORDS[spoken["language"]], spoken["blocks"]

    client = TimbreClient()
    audio_dir = out / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = audio_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    clips, billable, cursor = [], 0, 0.0
    paths = [audio_dir / f"{n:03d}_{block['kind']}.wav" for n, block in enumerate(blocks, start=1)]
    try:
        reuse_moved_clips(manifest, {p: clip_entry(b, args.voice, language, args.speed) for p, b in zip(paths, blocks)})
        for n, (path, block) in enumerate(zip(paths, blocks), start=1):
            billable += render_clip(client, manifest, path, block, args.voice, language, args.speed)
            secs = seconds_of(path)
            clip = {"id": block["id"], "kind": block["kind"], "file": f"audio/{path.name}", "start": round(cursor, 2),
                    "seconds": round(secs, 2), "display": TAG_RE.sub("", block["text"]).strip(),
                    "label": words["labels"][block["kind"]], "level": block.get("level"), "page": block.get("page")}
            clips.append(clip)
            cursor += secs
            print(f"  {n:02d}  {block['kind']:<9} {secs:5.1f}s  {clip['display'][:58]}")
    finally:  # keep what was voiced, so a re-run after an error doesn't pay again
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # A heading's part runs until the next heading at the same or a higher level, so 8.2 includes example 8.1.
    sections, playlists = [], {}
    (out / "sections").mkdir(exist_ok=True)
    for k, clip in enumerate(clips):
        if clip["kind"] != "heading":
            continue
        end = next((j for j in range(k + 1, len(clips))
                    if clips[j]["kind"] == "heading" and clips[j]["level"] <= clip["level"]), len(clips))
        part = clips[k:end]
        name = f"{len(sections) + 1:02d}{'_' + slug(clip['display']) if slug(clip['display']) else ''}.m3u8"
        playlists[name] = m3u8(clip["display"], part, "../")
        sections.append({"id": clip["id"], "level": clip["level"], "title": clip["display"],
                         "playlist": f"sections/{name}", "start": clip["start"],
                         "seconds": round(sum(c["seconds"] for c in part), 1), "clips": [c["id"] for c in part]})
    remove_old_playlists(out)  # before navigation.json is written, because it lists them
    (out / "chapter.m3u8").write_text(m3u8(spoken["title"], clips, ""), encoding="utf-8")

    pages = [{"page": c["page"], "clip": c["id"], "start": c["start"]} for c in clips if c["page"]]
    nav = {"title": spoken["title"], "language": language, "voice": args.voice, "speed": args.speed,
           "total_seconds": round(cursor, 1), "sections": sections, "pages": pages,
           "clips": [{k: v for k, v in c.items() if k not in ("label", "display") and v is not None}
                     | {"text": c["display"]} for c in clips]}
    (out / "navigation.json").write_text(json.dumps(nav, ensure_ascii=False, indent=2), encoding="utf-8")
    for name, text in playlists.items():
        (out / "sections" / name).write_text(text, encoding="utf-8")
    write_ncc(out / "ncc.html", args.template, spoken, clips, sections, words, cursor)
    print(f"Saved {len(clips)} clips, {len(sections)} section playlists, chapter.m3u8, ncc.html and "
          f"navigation.json to {out} ({cursor / 60:.1f} min). Billable characters: {billable}")


def write_ncc(path: Path, template: Path, spoken: dict, clips: list[dict], sections: list[dict],
              words: dict, total: float) -> None:
    """The navigation page: real h1 to h6 headings a screen reader can jump between, each part's audio under it."""
    from string import Template

    playlist = {s["id"]: s["playlist"] for s in sections}
    body = []
    for c in clips:
        if c["page"]:
            body.append(el("p", html.escape(f"{words['page']} {c['page']}"), class_="page-normal", id=f"page-{c['page']}"))
        audio = el("audio", "", controls="controls", preload="none", src=c["file"], aria_label=track_name(c, 90))
        if c["kind"] == "heading":
            body.append(el(f"h{c['level']}", html.escape(c["display"]), id=c["id"]))
            body.append(el("p", audio + " " + el("a", html.escape(words["playlist"]), href=playlist[c["id"]]), class_="clip"))
        else:
            body.append(el("div", el("p", html.escape(c["display"])) + audio, class_=f"clip {c['kind']}", id=c["id"]))
    fields = {"lang": spoken["language"].split("-")[0], "title": html.escape(spoken["title"]),
              "how": html.escape(words["how"]), "chapter": html.escape(words["chapter"]),
              "depth": max(s["level"] for s in sections), "pages": len([c for c in clips if c["page"]]),
              "total_time": time.strftime("%H:%M:%S", time.gmtime(round(total))), "body": "\n".join(body)}
    path.write_text(Template(template.read_text(encoding="utf-8")).substitute(fields), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="turn the chapter into spoken.json for a teacher to read (free)")
    p.add_argument("--chapter", type=Path, default=HERE / "chapter.md")
    p.add_argument("--language", default="hi-IN", help="language of the chapter: hi-IN or en-IN")
    p.add_argument("--out", type=Path, default=HERE / "out/book")
    r = sub.add_parser("render", help="voice spoken.json into clips, playlists and navigation files")
    r.add_argument("--spoken", type=Path, default=HERE / "out/book/spoken.json")
    r.add_argument("--out", type=Path, help="where to save the audio book (default: the folder spoken.json is in)")
    r.add_argument("--voice", default="Shivani")
    r.add_argument("--speed", type=float, help="0.8, 1.0 or 1.2; leave out for normal speed")
    r.add_argument("--template", type=Path, default=HERE / "ncc_template.html")
    args = parser.parse_args()
    {"prepare": prepare, "render": render}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
