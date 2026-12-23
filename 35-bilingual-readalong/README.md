# Make a Hindi and English read-along storybook with Gnani Timbre 3

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a children's picture book into Hindi and English audio with Gnani's Timbre 3 text-to-speech, page by page. Timings light up each word on screen as it is read.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 44 seconds: pages 1, 2 and 4 of the sample story "मीरा की पतंग" (Meera's Kite), each read first in Hindi and then in English. You hear Meera's red kite, the wind taking it "up, and up, and up!", and Meera laughing when her brother Sonu gets it down with a long stick. All of it is made from [story.json](story.json).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹1.04 to voice the sample story (579 characters). The test in [Step 4](#step-4-test-it-for-free) is free. |
| **Difficulty** | Beginner, no coding needed. You type the story into a settings file. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी), and Indian English, page by page. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser, to watch the words light up in the preview page. Every computer has one. |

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
12. [Children's content](#childrens-content)
13. [Cost](#cost)
14. [Next steps](#next-steps)
15. [FAQ](#faq)

## What this does, in plain words

It is built for a community library in Jabalpur that runs an after-school reading club for children aged 5 to 8. Most of the children speak Hindi at home and are learning to read in both Hindi and English at school. A volunteer, Farah Siddiqui, is building a small **read-along app**: the child sees a page of a storybook, presses play, hears it read aloud, and each word lights up as it is spoken, so the child can follow along with a finger. A button switches the same page between Hindi and English.

The app needs two things for every page: **the audio**, and **the timings**, which say exactly when each word starts and ends, so the app knows which word to light up. This program makes both.

**You give it one file:**

| File | What's in it | Example |
|---|---|---|
| **The story** ([story.json](story.json)) | The title, the two languages, the storyteller's voice, the reading speed, and the text of every page in both languages. | `"hi-IN": "मीरा के पास एक लाल पतंग थी।"` and `"en-IN": "Meera had a red kite."` |

It sends every sentence to **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech), and joins the sentences of each page into one audio file per language.

**The words light up from measured sentence times.** Timbre gives back audio, not timings. So the program voices each sentence on its own and measures exactly where the speech starts and ends. Inside a sentence, it shares the time between the words by their length, and moves each comma onto the real pause it hears in the audio. Sentences are therefore always exact, and words are a close estimate. That is how most read-along books work: a child follows the sentence, and the lit word guides the eye.

**You get:**

| You get | What it is |
|---|---|
| **One audio file per page, per language** (`hi-IN/page_01.wav`, `en-IN/page_01.wav` and so on) | The page read aloud, slowly and clearly, with a short pause between sentences. |
| **The timings** (`timings.json`) | For every page and language: the text, and when each sentence and each word starts and ends, in seconds. This is the file the app reads. |
| **A preview page** (`readalong.html`) | Open it in a web browser to read the book the way a child would: press play and watch each word light up, switch between हिंदी and English, turn the pages, or tap a word to hear it again. |

You make the audio once and ship it inside the app, so it works without the internet, and nobody pays again each time a child reads.

## Which languages does this work with?

All the words come from **your story file**. You write every page in each language yourself (or a teacher does), so a child never hears a machine translation. The program has no fixed words of its own, so any language Timbre 3 speaks can be used. The full list of Timbre 3 languages is in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai); only Hindi with English has been tested here:

| Put in `"languages"` in [story.json](story.json) | Write the pages in | What to expect |
|---|---|---|
| `["hi-IN", "en-IN"]` | **Hindi in Hindi script**, and **English** | **Recommended.** This is what the sample uses and what was tested. |
| Another home language and English, like `["mr-IN", "en-IN"]` or `["ta-IN", "en-IN"]` | That language **in its own script**, and English | Should work the same way, but **not tested**. Sentences must end with `.` `!` `?` `।` or `॥` so the program can find them. Listen to one page first ([how](#try-a-one-page-test-first)). |
| One language only, like `["hi-IN"]` | That language | A plain read-along in one language. **Not tested.** |
| Three languages, like `["hi-IN", "mr-IN", "en-IN"]` | Each in its own script | The preview gets three buttons. **Not tested.** |

**Why is the sample in Hindi and English?** Most children in Hindi-speaking states learn to read in Hindi and English at the same time. Hearing the same page in both, with the words lit up, helps a child connect the sounds to the letters in each script. Timbre 3 is built for Indian languages, so the same storyteller voice can read both.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("Meera ke paas ek laal patang thi") can be read in more than one way, so the voice may guess wrong. And the child needs to see the real Hindi letters light up, not English ones. **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `patang` in English letters and it turns into `पतंग` as you go. Paste the result into your story.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_readalong.py](make_readalong.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [story.json](story.json) | **The story:** "मीरा की पतंग" (Meera's Kite), four short pages in Hindi and English, the storyteller's voice and the reading speed. The story is made up for this cookbook. | **Yes**, to use your own ([how](#write-your-own-story)) |
| [readalong_template.html](readalong_template.html) | The look of the preview page: big text, a yellow highlight, page and language buttons. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The page audio, `timings.json` and `readalong.html` are saved here. | No |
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

- **Windows:** open this folder (`35-bilingual-readalong`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**Windows:**

```powershell
python dry_run.py make_readalong.py --out out/test_book
```

**Mac:**

```bash
python3 dry_run.py make_readalong.py --out out/test_book
```

**You should see** one line per page and language, with its sentences, words and length, then a summary:

```text
  p1   hi-IN  2 sentence(s)  15 words   6.3s  मीरा के पास एक लाल पतंग थी। वह हर शाम छत पर
  p1   en-IN  2 sentence(s)  13 words   6.7s  Meera had a red kite. Every evening, she fle
  p2   hi-IN  2 sentence(s)  11 words   6.0s  एक दिन तेज़ हवा चली। पतंग ऊपर, और ऊपर उड़ गई
  ...
  p4   en-IN  3 sentence(s)  16 words  10.3s  Her little brother Sonu brought a long stick
Saved 4 page(s) in 2 language(s), timings.json and readalong.html to out\test_book (62 s of audio). Billable characters: 579
[dry run] 20 request(s), 579 billable characters
```

On a Mac the folder is shown as `out/test_book`, with `/` instead of `\`. The page audio in `out/test_book` is just beeps, because nothing was really sent, and the words in the preview light up evenly through each beep. That's expected. A real run is a little shorter, because the real voice is quicker than the pretend one. The text at the end of each line is cut short so it fits on one line.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python make_readalong.py
```

**Mac:**

```bash
python3 make_readalong.py
```

This takes about 15 seconds and costs about ₹1.04. **You should see:**

```text
  p1   hi-IN  2 sentence(s)  15 words   6.0s  मीरा के पास एक लाल पतंग थी। वह हर शाम छत पर
  p1   en-IN  2 sentence(s)  13 words   5.5s  Meera had a red kite. Every evening, she fle
  p2   hi-IN  2 sentence(s)  11 words   5.0s  एक दिन तेज़ हवा चली। पतंग ऊपर, और ऊपर उड़ गई
  p2   en-IN  2 sentence(s)  14 words   6.9s  One day, a strong wind came. The kite went u
  p3   hi-IN  3 sentence(s)  15 words   7.3s  फिर धागा टूट गया। पतंग नीम के पेड़ पर अटक गई
  p3   en-IN  3 sentence(s)  15 words   7.5s  Then the string broke. The kite got stuck in
  p4   hi-IN  3 sentence(s)  16 words   8.4s  उसका छोटा भाई सोनू एक लंबी डंडी लाया। दोनों
  p4   en-IN  3 sentence(s)  16 words   8.9s  Her little brother Sonu brought a long stick
Saved 4 page(s) in 2 language(s), timings.json and readalong.html to out\book (56 s of audio). Billable characters: 579
```

Each line shows the page's `id` from [story.json](story.json), the language, how many sentences (each voiced on its own) and words it has, the length of its audio, and the start of its text.

The story is read at normal speed. For a child who is just starting to read, try `0.8` ([how](#change-the-voice-or-speed)). The English pages are about as long as the Hindi ones, so a child switching languages hears the same pace. If you run it again without changing the story, it costs nothing: every sentence already voiced is kept and reused.

### Step 6: Read along in your browser

Open the `out` folder inside this folder, then the `book` folder. If you only did the free test in Step 4, open `test_book` instead: it has the same files, with beeps in place of the voice. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **readalong.html** | The preview page. | Double-click it. It opens in your web browser. Press **Play** and watch the words light up. Use **हिंदी** and **English** to switch languages, the arrows to turn pages, and tap any word to hear just that word. |
| **hi-IN** and **en-IN** (folders) | One WAV file per page, like `page_01.wav`. | Double-click to play. |
| **timings.json** | When every sentence and word starts and ends. Give it to your app developer with the two audio folders. | Any text editor. It looks best in VS Code. |
| **sentences** (folder) | Each sentence as its own clip, and a list of what was voiced. The program keeps these so a re-run doesn't pay again. | You don't need to open it. |

This is the first sentence of page 1 in `timings.json` (times are in seconds from the start of the page's audio):

```text
"text": "मीरा के पास एक लाल पतंग थी।",
"start": 0.44,
"end": 2.21,
"words": [
  {"text": "मीरा", "start": 0.44, "end": 0.75},
  {"text": "के", "start": 0.75, "end": 0.96},
  {"text": "पास", "start": 0.96, "end": 1.22},
  {"text": "एक", "start": 1.22, "end": 1.43},
  {"text": "लाल", "start": 1.43, "end": 1.69},
  {"text": "पतंग", "start": 1.69, "end": 2.0},
  {"text": "थी।", "start": 2.0, "end": 2.21}
]
```

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

> **The preview plays the WAV files next to it.** If you move `readalong.html`, move the `hi-IN` and `en-IN` folders with it.

## Make it your own

### Write your own story

Open [story.json](story.json) in any text editor (Notepad, TextEdit, VS Code) and replace the pages with your own.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The settings at the top

| Setting | What it means | Example from the sample |
|---|---|---|
| `title` | **Needed.** The book's title in each language. Shown at the top of the preview. Not spoken. | `"hi-IN": "मीरा की पतंग"` |
| `languages` | **Needed.** The languages of the book, in the order of the buttons. The first one is shown first. | `["hi-IN", "en-IN"]` |
| `labels` | Optional. What the language buttons say. Leave it out to show the codes. | `"hi-IN": "हिंदी"` |
| `voices` | **Needed.** The storyteller's voice for each language. One of the [13 voices](#the-13-voices). | `"hi-IN": "Shivani"` |
| `speed` | Optional. How fast the story is read: `0.8` (slower), `1.0` (normal) or `1.2` (faster). Leave it out for normal speed. | `1.0` |
| `pages` | **Needed.** The pages, inside `[` and `]`. | One `{ ... }` block per page |

Each page block has:

| Field | What it means | Rules |
|---|---|---|
| `id` | A short name for the page, like `p1`. | **Each page needs a different one.** Used in the sentence file names, so no spaces. The audio files are numbered by the page's place in the list (`page_01.wav`). |
| `hi-IN`, `en-IN` (one per language) | The words printed on that page, in that language. | Every page needs text in **every** language in `languages`. End every sentence with `.` `!` `?` `।` or `॥`. |

#### Example: what page 2 becomes

The left side is exactly what's in [story.json](story.json) (page 2 only). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{
  "id": "p2",                                                 -> the page's name; this is page_02.wav
  "hi-IN": "एक दिन तेज़ हवा चली। <excited> पतंग ऊपर, और ऊपर उड़ गई!",   -> 2 sentences, voiced one by one
  "en-IN": "One day, a strong wind came. <excited> The kite went up, and up, and up!"
}                                                             -> <excited> is heard, never shown
```

The child sees "One day, a strong wind came. The kite went up, and up, and up!" with no tag in it. The voice reads the second sentence with excitement, and the highlight waits on each comma while the voice pauses.

#### A blank template to start from

Copy this into a new file, then replace each part in capitals.

```json
{
  "title": {
    "hi-IN": "YOUR TITLE IN HINDI",
    "en-IN": "YOUR TITLE IN ENGLISH"
  },
  "languages": ["hi-IN", "en-IN"],
  "labels": {"hi-IN": "हिंदी", "en-IN": "English"},
  "voices": {"hi-IN": "Shivani", "en-IN": "Shivani"},
  "speed": 1.0,
  "pages": [
    {
      "id": "p1",
      "hi-IN": "PAGE 1 IN HINDI. ONE OR TWO SHORT SENTENCES।",
      "en-IN": "PAGE 1 IN ENGLISH. ONE OR TWO SHORT SENTENCES."
    },
    {
      "id": "p2",
      "hi-IN": "PAGE 2 IN HINDI।",
      "en-IN": "PAGE 2 IN ENGLISH."
    }
  ]
}
```

To add a page, copy one whole `{ ... }` page block, put a comma after the previous block's `}`, and change the values. **Keep the punctuation exactly like the example:** quotes around every value, a comma between fields and between page blocks, and no comma after the last one. **A missing comma is the most common mistake.**

#### Check your story for free

Save your story as, say, `my_story.json` in this folder. Then test it, the same way as in [Step 4](#step-4-test-it-for-free):

**Windows:**

```powershell
python dry_run.py make_readalong.py --story my_story.json --out out/test_my_story
```

**Mac:**

```bash
python3 dry_run.py make_readalong.py --story my_story.json --out out/test_my_story
```

The last line tells you how many characters a real run would bill. Open `out/test_my_story/readalong.html` to check every page and both languages look right.

#### Try a one-page test first

With a new language or a new voice, voice one page in one language first and listen. `--pages` and `--languages` choose which:

**Windows:**

```powershell
python make_readalong.py --story my_story.json --pages p1 --languages hi-IN --out out/my_story
```

**Mac:**

```bash
python3 make_readalong.py --story my_story.json --pages p1 --languages hi-IN --out out/my_story
```

If it sounds right, run the whole book into the same `--out` folder. Page 1 isn't paid for twice.

#### Run your own story

**Windows:**

```powershell
python make_readalong.py --story my_story.json --out out/my_story
```

**Mac:**

```bash
python3 make_readalong.py --story my_story.json --out out/my_story
```

Your book is saved in `out/my_story`.

### Change the voice or speed

Change `voices` in [story.json](story.json) to another name from this list. You can give each language its own voice, but **one storyteller for both** sounds like the same person reading to the child in two languages, which is what the sample does.

#### The 13 voices

This cookbook uses 13 of Timbre 3's 34 voices: 7 female (Shivani, Lakshmi, Kalpana, Chetana, Vasudha, Riyaa, Tarika) and 6 male (Avinash, Shubham, Prakash, Yashraj, Harshad, Devansh). Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). For young children, pick a warm voice and try one page at `0.8` before you voice a whole book.

`speed` can be `0.8`, `1.0` or `1.2`; Timbre 3 has nothing in between. For children just starting to read, use `0.8`. For confident readers, leave it out. A new speed voices every sentence again, so it is paid for again.

### Add feelings with audio tags

Put a tag just before the words it belongs to, like `<sigh> मीरा उदास हो गई।` (Meera felt sad). Tags are heard but never shown on screen, and never lit up. The effect lasts until the next tag or the end of the sentence.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**. Tags count as characters you pay for, angle brackets included.

### Tips for a read-along book

- **Keep sentences short.** Each sentence is lit up as a whole and voiced on its own, so short sentences give the child more places to rest. The sample's longest is 8 words.
- **Write the same story, not a word-for-word copy.** "मीरा उदास हो गई" and "Meera felt sad" say the same thing in each language's natural way. A child learns more from natural sentences than from a literal translation.
- **Commas are where the highlight waits.** The program moves each comma onto the pause it hears in the audio. In the sample, all five English commas landed on a real pause. The Hindi comma in "पतंग ऊपर, और ऊपर" has no pause in the audio, so the words around it are estimated by length instead.
- **A sound tag takes time with no word.** `<sigh>` and `<giggle>` are heard before the first word lights up. After `<sigh>` there is a clear silence, so the highlight starts on "Meera" right after it. A `<giggle>` is a run of short bursts, so the first word after it can light up a moment early. Watch those pages in the preview.
- **Use few tags.** One per page at most. A storyteller who sighs and giggles on every page is tiring to listen to.
- **Check the highlight in the preview before you ship.** Play every page in both languages. If a word lights up a little early or late, that is the estimate; the sentence always starts and ends on time.

## Use it in your app

This part is for whoever builds the read-along app. Copy the language folders (`hi-IN/`, `en-IN/`) and `timings.json` into the app. Each page in `timings.json` has, for each language, its `audio` file and a list of `sentences`, each with `start`, `end` and `words`. While the audio plays, light up the word whose `start` and `end` hold the current time:

```javascript
const page = book.pages[index][lang];      // book = the contents of timings.json
audio.src = page.audio;
const words = page.sentences.flatMap((s) => s.words);

function tick() {
  const t = audio.currentTime;
  words.forEach((w, i) => wordEls[i].classList.toggle("now", t >= w.start && t < w.end));
  if (!audio.paused) requestAnimationFrame(tick);
}
audio.onplay = () => requestAnimationFrame(tick);
```

To play just one word when the child taps it, set `audio.currentTime = w.start`, play, and pause when `currentTime` reaches `w.end`. [readalong_template.html](readalong_template.html) does all of this in about 60 lines, so it is a working example to copy from. The WAV files are 24 kHz mono. To make them smaller for a phone app, convert them to MP3 or AAC: the timings stay the same.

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
| `Error: Missing field 'id' in an input file.` | A setting or page field is missing from your story. Nothing was charged. | Add the field named in the message. The story needs `title`, `languages`, `voices` and `pages`, and every page needs an `id`. See [the settings](#the-settings-at-the-top). |
| `Error: Expecting ',' delimiter: line 23 column 7` | Your story has a missing or extra comma, or a missing quote. The message gives the line number. | Compare that line with [the template](#a-blank-template-to-start-from): a comma between fields and between page blocks, none after the last one. |
| `Error: 'utf-8' codec can't decode byte` | The file was saved in a format other than plain text UTF-8. | Save it again as plain text, UTF-8 (in TextEdit, choose **Format > Make Plain Text** first). |
| `Error: File not found: my_story.json` | The program can't find your story file. | Check the file is in this folder and the name after `--story` matches it exactly. |
| `Error: 'Shivanii' (voices, en-IN) is not a voice this cookbook uses.` | A voice name is misspelled. Nothing was charged. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: "voices" in story.json has no voice for en-IN.` | A language in `languages` has no voice. | Add a line like `"en-IN": "Shivani"` inside `voices`. |
| `Error: "title" in story.json has no title in en-IN.` | The title is missing in one language. | Add it inside `title`. |
| `Error: 'hindi' in "languages" is not a language code.` | Languages must be written as codes. | Write `"hi-IN"`, `"en-IN"`, `"mr-IN"` and so on. |
| `Error: "languages" in story.json lists the same language twice.` | A language appears twice. | Remove the second one. |
| `Error: Page p3 has no en-IN text. Every page needs text in every language listed in "languages".` | A page is missing one of its languages, or its text is empty. Nothing was charged. | Write that page in every language listed in `languages`. |
| `Error: story.json has no pages.` | The `pages` list is empty. Nothing was charged. | Add at least one page block inside `[` and `]`. See [the template](#a-blank-template-to-start-from). |
| `Error: Unknown audio tag(s) ['sad']` | A tag is misspelled or not supported. Nothing was charged. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: Page p3 (hi-IN) has a sentence with only a tag in it: '<laugh>'.` | A tag is after the last full stop of a page, so it has no words of its own. | Put the tag just before the words it belongs to: `<laugh> मीरा हँस पड़ी।` |
| `Error: Page p1 (hi-IN) has a sentence of 450 characters.` | A sentence is too long for one request, usually because a full stop is missing. | Split it into shorter sentences, each ending with `.` `!` `?` `।` or `॥`. |
| `Error: "speed" in story.json must be 0.8, 1.0 or 1.2` | `speed` is another number or in quotes. | Use one of the three, without quotes, or remove the line. |
| `Error: Two pages have the id 'p3'.` | Two pages share an `id`. Nothing was charged. | Give every page a different `id`. |
| `Error: --pages p9 is not in story.json. Choose from: p1, p2, p3, p4.` or the same for `--languages` | The page or language after `--pages` or `--languages` isn't in your story. | Use one the message lists, separated by commas, like `--pages p1,p2`. |
| `Error: File not found: ...readalong_template.html` | The preview's template was moved or deleted. | Put [readalong_template.html](readalong_template.html) back in this folder. |
| `Error: readalong_template.html has no /*READALONG_DATA*/null line, so the story can't be put in it.` | The preview template was edited and lost the line the story goes into. | Put back the line `/*READALONG_DATA*/null` where it was, or get a fresh [readalong_template.html](readalong_template.html). |
| `Error: Timbre sent audio in an unexpected format. Expected 16-bit mono WAV.` | The code was changed to ask for a different audio format. | Keep `AudioConfig` at its defaults (16-bit mono WAV); change only `sample_rate`. |
| `Error: p1_1.wav is 48000 Hz but the page is 24000 Hz. Delete ...sentences and run again.` | The sample rate was changed after some sentences were already voiced. | Delete the `sentences` folder inside your `--out` folder and run again. Those sentences are voiced again and paid for again. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The preview opens but nothing plays | The audio folders aren't next to `readalong.html`. | Keep `readalong.html`, `hi-IN/` and `en-IN/` in the same folder. |
| The voice reads Hindi words like English | The page is Hindi typed in English letters. | Write Hindi in Hindi script. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
flowchart LR
  A[story.json] --> B[Check every page,<br/>split into sentences]
  B --> C[Timbre 3 voices<br/>each sentence]
  C --> D[Measure where<br/>the speech is]
  D --> E[Join into one<br/>file per page]
  D --> F[Time every<br/>sentence and word]
  E --> G[hi-IN/ and en-IN/<br/>page audio]
  F --> H[timings.json]
  G --> I[readalong.html]
  H --> I
```

Everything is checked before anything is spent. Each page is cut into sentences at `.` `!` `?` `।` and `॥`, and every sentence is voiced on its own, so its start and end can be measured.

## For developers: how the code works

Everything is in one file, [make_readalong.py](make_readalong.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. (REST means one request in, one finished audio file back.) It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the sentence's text, runs `make_readalong.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. |
| `AUDIO`, `LEAD`, `GAP`, `TAIL`, `EDGE` | 24 kHz WAV, and the silences added locally around and between sentences (free, because they aren't sent to Timbre). |
| `ALLOWED_TAGS`, `check_tags()`, `check_voice()` | The 13 supported tags and the 13 voices, checked before any paid request. |
| `load_story()` | Reads `story.json` and checks languages, voices, titles, speed, page ids, every page's text and every sentence. |
| `sentences_of()`, `display_words()` | Splits a page at `.` `!` `?` `।` `॥`, and gives the words a child sees (no tags). |
| `quiet_windows()`, `speech_bounds()`, `pauses_in()` | Energy in 10 ms windows, relative to the clip's own peak: where the speech starts and ends, and the silences of 0.1 s or more inside it. |
| `word_times()` | Shares a sentence's measured time between its words, then moves commas and tags onto real pauses. |
| `voice_sentence()` | One Timbre request per sentence, skipped when the same text, voice, language and speed was already voiced. |
| `make_page()` | Voices a page's sentences, trims each to its speech, joins them with even gaps, writes the page WAV and returns its timings. |
| `write_page_html()` | Puts `timings.json` into [readalong_template.html](readalong_template.html), so the preview opens from the folder with no server. |
| `main()` | Runs every page in every language and writes `timings.json` and `readalong.html`. |

### The story format

```json story.json
{
  "title": {"hi-IN": "मीरा की पतंग", "en-IN": "Meera's Kite"},
  "languages": ["hi-IN", "en-IN"],
  "labels": {"hi-IN": "हिंदी", "en-IN": "English"},
  "voices": {"hi-IN": "Shivani", "en-IN": "Shivani"},
  "speed": 1.0,
  "pages": [
    {"id": "p1",
     "hi-IN": "मीरा के पास एक लाल पतंग थी। वह हर शाम छत पर पतंग उड़ाती थी।",
     "en-IN": "Meera had a red kite. Every evening, she flew it from the roof."}
  ]
}
```

Page text is keyed by language code, so adding a language is one more key per page plus an entry in `languages`, `voices` and `title`. Validation runs over the whole book before `TimbreClient()` is created, so a typo on page 30 costs nothing.

### One request per sentence

Timbre 3's REST API takes one POST per clip and answers with the audio. This is the request the `timbre-client` block sends for each sentence:

```python
import os, requests

response = requests.post(
    "https://api.vachana.ai/api/v1/tts/inference",
    headers={"X-API-Key-ID": os.environ["GNANI_API_KEY"], "Content-Type": "application/json"},
    json={
        "text": "मीरा के पास एक लाल पतंग थी।",
        "model": "timbre-v3.0",
        "voice": "Shivani",
        "language": "hi-IN",
        "speed": 1.0,  # optional: 0.8, 1.0 or 1.2
        "audio_config": {"sample_rate": 24000, "encoding": "linear_pcm", "num_channels": 1,
                         "sample_width": 2, "container": "wav"},
    },
    timeout=60,
)
open("sentence.wav", "wb").write(response.content)  # 16-bit mono WAV
```

The audio comes back with no timestamps. Voicing a page as one request would give only the page's length. Voicing each sentence separately gives a measured start and end for every sentence, at the same character cost (only the spaces between sentences are saved). Each clip is trimmed to its speech with `EDGE` (40 ms) of quiet kept on each side, then joined with fixed silences:

```python
first, last = speech_bounds(samples, rate)
start = len(joined) / rate
joined += samples[first:last]
end = len(joined) / rate
# The highlight follows the speech, not the EDGE of quiet kept around it.
spoken_start, spoken_end = min(start + EDGE, end), max(start, end - EDGE)
pauses = [(start + a, start + b) for a, b in pauses_in(samples[first:last], rate)]
```

Fixed gaps (0.4 s lead, 0.5 s between sentences, 0.8 s tail) give every page the same rhythm, whatever leading silence or breath Timbre puts in a clip.

### Word timings: by length, then snapped to pauses

`word_times()` gives each word a weight of its letters plus `WORD_EXTRA` (2), a comma `COMMA_PAUSE` (4), and each tag a weight from `TAG_WEIGHT` (a `<laugh>` 8, a `<sigh>` 6, voice tags like `<excited>` 0). That first guess is then corrected with the audio: each comma or tag is moved onto a silence found by `pauses_in()` within `MAX_SHIFT` (0.6 s), and words are shared out again between those fixed points.

```python
# The longest silence nearby wins: a "k" or "p" also makes a short gap, but a comma's pause is longer.
near = [(-round(b - a, 2), abs((a + b) / 2 - guess[i]), j) for j, (a, b) in enumerate(pauses)
        if j > used and abs((a + b) / 2 - guess[i]) <= MAX_SHIFT]
if near:
    used = min(near)[2]
    anchors[i] = pauses[used]
```

- Stop consonants (k, p, t) make gaps of about 0.1 s inside words, so the nearest silence is often the wrong one. Picking the longest one in the window, and keeping anchors in order (`j > used`), puts "The kite went up, and up, and up!" on its two real comma pauses.
- In the sample, all five English commas land on real pauses. Timbre doesn't always pause at a Hindi comma ("पतंग ऊपर, और ऊपर"), and then the estimate by length stands.
- For true word-level alignment, a forced aligner can run on the page WAVs and the text. The sentence boundaries here make that easier, because each sentence can be aligned alone.

### Clips made once

`out/<book>/sentences/manifest.json` records the text, voice, language and speed behind every sentence clip. A re-run only voices sentences that changed, and a sentence that appears on two pages (a refrain the child hears again and again) is copied instead of voiced again. Timings are always recomputed, so changing `GAP` or the weights is free. Page WAVs are 24 kHz, 16-bit mono; the sample rate is the `AUDIO` line in the script.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--story` | `story.json` | The story file |
| `--out` | `out/book` | The folder to save the book in |
| `--languages` | all in the story | Only these languages, comma-separated, like `hi-IN` |
| `--pages` | all in the story | Only these page ids, comma-separated, like `p1,p2` |
| `--template` | `readalong_template.html` | The look of the preview page |

Defaults are found next to the script, so it runs from any folder.

## Children's content

- **Have every page checked by a teacher who speaks each language** before it reaches children. The program reads exactly what is written, and doesn't check grammar, spelling or whether a story suits the age group.
- **Write each language yourself.** This cookbook has no AI translation on purpose: a children's book should say what a person chose to say.
- **Use stories you have the rights to.** The sample story is made up for this cookbook. For a published book, ask the publisher first.
- **No child's voice or data is involved.** The program only voices your text, and the app plays files on the device. The storyteller is a Timbre 3 voice, not a real person.

## Cost

Gnani Timbre 3 text-to-speech costs ₹18 per 10,000 characters (₹0.0018 per character), and tags count as characters (angle brackets included). The sample story, four pages in Hindi and English, is 579 characters, so it costs about ₹1.04 and makes 56 seconds of audio. You pay once per book, not each time a child reads it. Running again with nothing changed costs nothing, and after a fix only the changed sentences are paid for. A typical 16-page picture book with two or three short sentences a page comes to roughly 2,300 characters in two languages, about ₹4.14. [Step 4](#step-4-test-it-for-free) tells you the exact count for your own story before you spend anything.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 2 Dec 2026 with `timbre-v3.0`, Python 3.14. The story is made up, and the storyteller is a Timbre 3 voice.

## Next steps

Other Timbre cookbooks that build on this one:

- **Accessible textbook chapters for visually impaired students**, to turn school chapters into audio a student can move through by heading
- **Reading fluency assessment for schools**, to hear the same children read aloud and measure their reading speed
- **Audiobooks from public-domain Indian literature**, for longer stories with a different voice for each character

## FAQ

- **How much does it cost?** The 579-character sample costs about ₹1.04: Gnani Timbre 3 charges ₹18 per 10,000 characters, and tags count as characters.
- **Do I need to code?** No. You write the story in `story.json` with a text editor and paste the commands.
- **Which languages work?** Hindi in Hindi script with Indian English is tested. Other Timbre 3 languages, like Marathi or Tamil, should work but are not tested.
- **How are the words timed?** Timbre 3 returns no timestamps, so each sentence is voiced on its own and measured. Sentence times are exact; word times are a close estimate by word length.
- **Which voices are female?** Shivani, Lakshmi, Kalpana, Chetana, Vasudha, Riyaa and Tarika.
- **Does the app need the internet?** No. You make the audio once and ship it inside the app.

<details>
<summary><strong>Full script</strong> (the whole of make_readalong.py, for reading on the web)</summary>

```python make_readalong.py
"""Voice a children's storybook page by page in two languages with Timbre 3, plus highlight timings for a read-along app.

Run it on the sample story:
    python3 make_readalong.py --story story.json --out out/book
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech, and small enough for a phone app to ship a whole book
LEAD, GAP, TAIL = 0.4, 0.5, 0.8  # seconds of silence before the first sentence, between sentences, after the last
EDGE = 0.04  # seconds kept on each side of a sentence's speech, so no sound is clipped
MAX_SENTENCE = 400  # characters; a children's book sentence is far shorter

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

# How long a tag takes, in the same units as a word's letters (see word_times). Sounds and pauses take
# time but have no word to highlight; voice and pace tags change how the next words sound, not how long.
TAG_WEIGHT = {"giggle": 6, "laugh": 8, "sigh": 6, "exhales": 6, "sniffles": 6, "yawns": 8, "coughs": 6, "clears throat": 8,
              "pauses": 6, "whispers": 0, "shouting": 0, "excited": 0, "slow": 0}
WORD_EXTRA = 2  # every word costs a little time on top of its letters (the start and end of the word)
COMMA_PAUSE = 4  # a comma, semicolon or colon after a word is a short breath
MIN_PAUSE = 0.1  # seconds of silence inside a sentence that count as a real pause
MAX_SHIFT = 0.6  # seconds a comma or tag may move to sit on the real pause nearest to it
PUNCT = ".,!?;:।॥\"'“”‘’()[]-–—…"
SENTENCE_END = re.compile(r"(?<=[.!?।॥])\s+")
TOKEN_RE = re.compile(r"<[^<>\n]+>|[^\s<>]+")
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")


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
# Reading the story: pages, sentences and words
# ---------------------------------------------------------------------------

def sentences_of(text: str) -> list[str]:
    return [s.strip() for s in SENTENCE_END.split(text.strip()) if s.strip()]


def display_words(sentence: str) -> list[str]:
    """The words a child sees on the page: everything except the audio tags."""
    return [t for t in TOKEN_RE.findall(sentence) if not t.startswith("<")]


def load_story(path: Path, only_languages: list[str] | None, only_pages: list[str] | None) -> dict:
    """Read story.json and check everything before the first paid request."""
    story = json.loads(path.read_text(encoding="utf-8"))
    languages = story["languages"]
    if not isinstance(languages, list) or not languages:
        raise ValueError(f'"languages" in {path.name} must be a list, like ["hi-IN", "en-IN"].')
    if len(set(languages)) != len(languages):
        raise ValueError(f'"languages" in {path.name} lists the same language twice.')
    for lang in languages:
        if not isinstance(lang, str) or not LANGUAGE_RE.match(lang):
            raise ValueError(f'{lang!r} in "languages" is not a language code. Write it like "hi-IN" or "en-IN".')
        if lang not in story["voices"]:
            raise ValueError(f'"voices" in {path.name} has no voice for {lang}. Add a line like "{lang}": "Shivani".')
        check_voice(story["voices"][lang], f"voices, {lang}")
        if lang not in story["title"]:
            raise ValueError(f'"title" in {path.name} has no title in {lang}.')
    speed = story.get("speed")
    if speed is not None and (isinstance(speed, bool) or not isinstance(speed, (int, float))
                              or speed not in SPEEDS):
        raise ValueError(f'"speed" in {path.name} must be 0.8, 1.0 or 1.2, without quotes, '
                         "or left out for normal speed.")

    pages = story["pages"]
    if not pages:
        raise ValueError(f"{path.name} has no pages.")
    ids = [p["id"] for p in pages]
    for page_id in ids:
        if ids.count(page_id) > 1:
            raise ValueError(f"Two pages have the id {page_id!r}. Give every page a different id.")
    for page in pages:
        for lang in languages:
            text = page.get(lang)
            if not isinstance(text, str) or not text.strip():
                raise ValueError(f"Page {page['id']} has no {lang} text. Every page needs text in every language "
                                 f"listed in \"languages\".")
            check_tags(text)
            for sentence in sentences_of(text):
                if not display_words(sentence):
                    raise ValueError(f"Page {page['id']} ({lang}) has a sentence with only a tag in it: "
                                     f"{sentence!r}. Put each tag just before the words it belongs to.")
                if len(sentence) > MAX_SENTENCE:
                    raise ValueError(f"Page {page['id']} ({lang}) has a sentence of {len(sentence)} characters. "
                                     f"Split it into shorter sentences (up to {MAX_SENTENCE}).")

    for name, chosen, allowed in (("--languages", only_languages, languages), ("--pages", only_pages, ids)):
        unknown = [x for x in chosen or [] if x not in allowed]
        if unknown:
            raise ValueError(f"{name} {', '.join(unknown)} is not in {path.name}. Choose from: {', '.join(allowed)}.")
    story["render_languages"] = [lang for lang in languages if not only_languages or lang in only_languages]
    story["render_pages"] = [p for p in pages if not only_pages or p["id"] in only_pages]
    return story


# ---------------------------------------------------------------------------
# Audio: measure where the speech is, then join sentences into one page
# ---------------------------------------------------------------------------

def read_samples(data: bytes) -> tuple[array, int]:
    with wave.open(io.BytesIO(data)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError("Timbre sent audio in an unexpected format. Expected 16-bit mono WAV.")
        rate, frames = w.getframerate(), w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames[:len(frames) - len(frames) % 2])
    return samples, rate


def quiet_windows(samples: array, rate: int) -> list[bool]:
    """One True or False per 10 ms: is it quiet? "Quiet" is relative to the clip's own loudest moment."""
    win = max(1, rate // 100)
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples), win)]
    floor = max(energy, default=0) * 0.004  # about 24 dB below the peak, so soft breath counts as quiet
    return [e <= floor for e in energy]


def speech_bounds(samples: array, rate: int) -> tuple[int, int]:
    """First and last sample of speech, with EDGE seconds of quiet kept on each side."""
    loud = [k for k, q in enumerate(quiet_windows(samples, rate)) if not q]
    if not loud:
        return 0, len(samples)
    win, keep = max(1, rate // 100), int(EDGE * rate)
    return max(0, loud[0] * win - keep), min(len(samples), (loud[-1] + 1) * win + keep)


def pauses_in(samples: array, rate: int) -> list[tuple[float, float]]:
    """Silences of MIN_PAUSE or more inside a sentence, in seconds from its start."""
    quiet, found, run = quiet_windows(samples, rate), [], 0
    for k, q in enumerate(quiet + [False]):
        if q:
            run += 1
            continue
        if run >= MIN_PAUSE * 100 and k - run > 0 and k < len(quiet):  # not the quiet at either edge
            found.append(((k - run) / 100, k / 100))
        run = 0
    return found


def word_times(sentence: str, start: float, end: float, pauses: list[tuple[float, float]]) -> list[dict]:
    """Share the sentence's measured time between its words.

    Timbre returns audio without word timings, so this is an estimate. First, by length: longer
    words get more time, a comma adds a short pause, and a sound tag such as <giggle> takes time
    with no word to highlight. Then each comma or tag is moved onto the real silence nearest to it
    (from pauses_in), and the words are shared out again between those fixed points.
    """
    pieces: list[tuple[str | None, float]] = []  # (word, weight); None is time with no word
    for token in TOKEN_RE.findall(sentence):
        if token.startswith("<"):
            pieces.append((None, TAG_WEIGHT.get(token.strip("<>"), 0)))
            continue
        pieces.append((token, len(token.strip(PUNCT)) + WORD_EXTRA))
        if token.rstrip("\"'”’)").endswith((",", ";", ":")):
            pieces.append((None, COMMA_PAUSE))

    total, cursor, guess = sum(w for _, w in pieces) or 1, start, []
    for _, weight in pieces:
        guess.append((cursor + (end - start) * weight / total / 2))  # the middle of each piece
        cursor += (end - start) * weight / total

    anchors, used = {}, -1  # piece number -> the real silence it sits on, kept in order
    for i, (word, weight) in enumerate(pieces):
        if word is not None or not weight:
            continue
        # The longest silence nearby wins: a "k" or "p" also makes a short gap, but a comma's pause is longer.
        near = [(-round(b - a, 2), abs((a + b) / 2 - guess[i]), j) for j, (a, b) in enumerate(pauses)
                if j > used and abs((a + b) / 2 - guess[i]) <= MAX_SHIFT]
        if near:
            used = min(near)[2]
            anchors[i] = pauses[used]

    words, seg_start, first = [], start, 0
    for stop in [*sorted(anchors), len(pieces)]:
        seg_end = anchors[stop][0] if stop in anchors else end
        chunk = pieces[first:stop]
        cursor, weights = seg_start, sum(w for _, w in chunk) or 1
        for word, weight in chunk:
            length = (seg_end - seg_start) * weight / weights
            if word is not None:
                words.append({"text": word, "start": round(cursor, 2), "end": round(cursor + length, 2)})
            cursor += length
        if stop in anchors:
            seg_start = anchors[stop][1]
        first = stop + 1
    return words


def silence(seconds: float, rate: int) -> array:
    return array("h", bytes(2 * int(seconds * rate)))


def write_wav(path: Path, samples: array, rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


# ---------------------------------------------------------------------------
# Timbre: one request per sentence, so every sentence's start and end is measured
# ---------------------------------------------------------------------------

def voice_sentence(client: TimbreClient, manifest: dict, path: Path, text: str, voice: str,
                   language: str, speed: float | None) -> int:
    """Voice one sentence into one clip. Returns billable characters: 0 if this text was already voiced."""
    entry = {"text": text, "voice": voice, "language": language, "speed": speed}
    key = f"{path.parent.name}/{path.name}"
    old = manifest.get(key, {})
    if {k: old.get(k) for k in entry} == entry and path.exists():
        return 0
    for name, other in manifest.items():  # the same sentence on another page: reuse it, don't pay again
        if name != key and {k: other.get(k) for k in entry} == entry and (path.parent.parent / name).exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((path.parent.parent / name).read_bytes())
            manifest[key] = entry
            return 0
    client.synthesize(text, voice=voice, model=MODEL, language=language, speed=speed,
                      audio_config=AUDIO, output_file=path)
    manifest[key] = entry
    return len(text)


def make_page(page: dict, number: int, language: str, story: dict, client: TimbreClient, manifest: dict,
              out: Path) -> tuple[dict, int]:
    """Voice a page's sentences, join them into one WAV, and work out the highlight timings."""
    billable, joined, rate, sentences = 0, array("h"), None, []
    for n, sentence in enumerate(sentences_of(page[language]), start=1):
        path = out / "sentences" / language / f"{page['id']}_{n}.wav"
        billable += voice_sentence(client, manifest, path, sentence, story["voices"][language], language,
                                   story.get("speed"))
        samples, clip_rate = read_samples(path.read_bytes())
        if rate is None:
            rate = clip_rate
            joined += silence(LEAD, rate)
        elif clip_rate != rate:
            raise ValueError(f"{path.name} is {clip_rate} Hz but the page is {rate} Hz. Delete {out / 'sentences'} "
                             "and run again.")
        else:
            joined += silence(GAP, rate)
        first, last = speech_bounds(samples, rate)
        start = len(joined) / rate
        joined += samples[first:last]
        end = len(joined) / rate
        # The highlight follows the speech, not the EDGE of quiet kept around it.
        spoken_start, spoken_end = min(start + EDGE, end), max(start, end - EDGE)
        pauses = [(start + a, start + b) for a, b in pauses_in(samples[first:last], rate)]
        sentences.append({"text": TAG_RE.sub("", sentence).strip().replace("  ", " "),
                          "start": round(spoken_start, 2), "end": round(spoken_end, 2),
                          "words": word_times(sentence, spoken_start, spoken_end, pauses)})
    joined += silence(TAIL, rate)
    audio = f"{language}/page_{number:02d}.wav"
    write_wav(out / audio, joined, rate)
    result = {"audio": audio, "seconds": round(len(joined) / rate, 2),
              "text": " ".join(s["text"] for s in sentences), "sentences": sentences}
    return result, billable


def write_page_html(path: Path, template: Path, book: dict) -> None:
    """The preview page: the data goes into the template's script, so it opens straight from the folder."""
    data = json.dumps(book, ensure_ascii=False).replace("</", "<\\/")  # never close the script tag early
    html = template.read_text(encoding="utf-8")
    if "/*READALONG_DATA*/null" not in html:
        raise ValueError(f"{template.name} has no /*READALONG_DATA*/null line, so the story can't be put in it.")
    path.write_text(html.replace("/*READALONG_DATA*/null", data), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--story", type=Path, default=HERE / "story.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/book")
    parser.add_argument("--languages", help="only these languages, comma-separated, like hi-IN (default: all)")
    parser.add_argument("--pages", help="only these page ids, comma-separated, like p1,p2 (default: all)")
    parser.add_argument("--template", type=Path, default=HERE / "readalong_template.html")
    args = parser.parse_args()

    split = lambda value: [x.strip() for x in value.split(",") if x.strip()] if value else None  # noqa: E731
    story = load_story(args.story, split(args.languages), split(args.pages))
    if not args.template.exists():
        raise FileNotFoundError(2, "No such file", str(args.template))

    client = TimbreClient()
    out = args.out
    manifest_path = out / "sentences" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    languages = story["render_languages"]
    book = {"title": {lang: story["title"][lang] for lang in languages},
            "languages": languages,
            "labels": {lang: story.get("labels", {}).get(lang, lang) for lang in languages},
            "voices": {lang: story["voices"][lang] for lang in languages},
            "speed": story.get("speed"),
            "note": "Times are seconds from the start of each page's audio. Sentence times are measured "
                    "from the audio; word times are estimated inside each sentence.",
            "pages": []}
    billable, total = 0, 0.0
    try:
        for page in story["render_pages"]:
            number = story["pages"].index(page) + 1
            entry = {"id": page["id"], "page": number}
            for lang in languages:
                result, chars = make_page(page, number, lang, story, client, manifest, out)
                entry[lang] = result
                billable += chars
                total += result["seconds"]
                n_words = sum(len(s["words"]) for s in result["sentences"])
                print(f"  {page['id']:<4} {lang:<6} {len(result['sentences'])} sentence(s) {n_words:>3} words "
                      f"{result['seconds']:>5.1f}s  {result['text'][:44]}")
            book["pages"].append(entry)
    finally:  # keep what was voiced, so a re-run after an error doesn't pay again
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    (out / "timings.json").write_text(json.dumps(book, ensure_ascii=False, indent=2), encoding="utf-8")
    write_page_html(out / "readalong.html", args.template, book)
    try:
        shown = os.path.relpath(out)  # short and readable when the folder is under this one
    except ValueError:  # on another drive (Windows)
        shown = str(out)
    if shown.startswith(".."):
        shown = str(out)
    print(f"Saved {len(book['pages'])} page(s) in {len(languages)} language(s), timings.json and readalong.html "
          f"to {shown} ({total:.0f} s of audio). Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
```

</details>
