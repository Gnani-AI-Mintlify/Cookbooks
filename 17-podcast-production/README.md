# Podcast production pipeline

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a written two-host podcast script into a finished episode, ready to publish, with a different voice for each host, chapters, show notes and a podcast feed entry.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is the whole 72-second episode 7, made from [episode_07.txt](episode_07.txt) and [show.json](show.json), with its chapters.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Cost** | About ₹1.52 to run the sample (828 characters plus about 490 Evon tokens) |
| **Difficulty** | Beginner to make the episode, no coding needed. Putting it on a podcast feed needs a little web know-how. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | Nothing extra to make the episode. To publish it, somewhere to put the MP3 online and a podcast feed (your own website, or a podcast host). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Why is the sample in Hindi?](#why-is-the-sample-in-hindi)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Add the episode to your feed](#add-the-episode-to-your-feed)
9. [Before it airs](#before-it-airs)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Cost](#cost)
14. [Next steps](#next-steps)

## What this does, in plain words

**You give it two small text files:**

| File | What's in it | Example |
|---|---|---|
| **The episode script** | What the two hosts say this week, one line each, plus the title, the episode number and the chapter titles. | `MEERA: कबीर, आज की ट्रेन इतनी छोटी है...` |
| **The show file** | What stays the same every week: the show's name, which voice reads each host, the intro and outro the hosts say every episode, and the web addresses where your episodes will live. | MEERA is read by the voice **Shivani** |

**It then does everything a podcast editor would do:**

1. It asks **Evon** (Gnani's AI writing model) to write the show notes: a one-line summary and a short description of the episode, using only facts from your script.
2. It sends each line to Gnani's text-to-speech service (called **Timbre 3**), which reads it aloud in that host's voice.
3. It joins the lines with short pauses, adds a small chime at the start and end, and notes where each chapter begins.
4. It makes the whole episode the right loudness for podcast apps.
5. It saves an MP3 you can upload, plus the extra files a podcast feed needs.

**You get:**

| You get | What it is |
|---|---|
| **The finished episode** (MP3) | One audio file with the chapters, title and show name inside it. Upload this. |
| **A full-quality copy** (WAV) | The same episode, for your archive or an audio editor. |
| **Show notes** | A summary and a description, ready to paste on your episode page. |
| **A chapters file and a feed entry** | The extra files a podcast feed needs ([how to use them](#add-the-episode-to-your-feed)). |

The intro and outro are the same every week, so their audio is made once, saved, and **reused for free** in every later episode.

**A few words you'll see in this guide:**

| Word | What it means |
|---|---|
| **LUFS** | How podcast apps measure loudness. Apple Podcasts asks for about -16 LUFS. The program sets your episode to that, so it isn't too quiet or too loud next to other shows. |
| **ID3 tags** | Labels stored inside an MP3 file: the title, the show name, the episode number and the chapters. Podcast apps read them to show chapter titles. |
| **RSS feed** | The web file that podcast apps (Apple Podcasts, Spotify, Pocket Casts) check to find new episodes. Each episode is one `<item>` in it. The program writes that item for you. |
| **Chapters** | Let a listener skip to a part of the episode. Their app shows them as a list of titles with times. |

## Why is the sample in Hindi?

**Why Hindi?** Timbre 3 is built for Indian languages, and a chatty two-host show in Hindi shows off two clearly different Hindi voices talking to each other. So the sample is a short made-up travel show, *पटरी पर किस्से* ("Stories on the Rails"), about Darjeeling's toy train.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("Kabir, aaj ki train itni chhoti hai") can be read in more than one way, so the voice may guess wrong.

**What you can write, and what to expect:**

| What you write | Example | Set `language` in [show.json](show.json) to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `MEERA: कबीर, आज की ट्रेन इतनी छोटी है।` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **English** | `MEERA: Kabir, today's train is so small.` | `en-IN` (Indian English) | Should work, but **not tested** with this cookbook. Listen to a short test first ([how](#try-a-short-test-first)). |
| **Hindi, typed in English letters** ("Hinglish" typing) | `MEERA: Kabir, aaj ki train itni chhoti hai.` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the line in Hindi script instead (tip below). |
| **Hindi with a few English words** | `MEERA: आज की ट्रेन इतनी छोटी है।` | `hi-IN` | Write the English word in Hindi script too (ट्रेन, not "train"), as the sample does, so the whole line is read in one smooth voice. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `chhoti` in English letters and it turns into `छोटी` as you go. Paste the result into your script.

**The show notes follow the same language.** The program tells Evon to write the notes in the language of your show. It knows these codes by name: `hi-IN` (Hindi), `ta-IN` (Tamil), `te-IN` (Telugu), `kn-IN` (Kannada), `ml-IN` (Malayalam), `bn-IN` (Bengali), `mr-IN` (Marathi), `gu-IN` (Gujarati), `pa-IN` (Punjabi) and `en-IN` (English). Only Hindi has been tested. For the other languages, write the script in that language's own script, set the matching code, and try a short test first.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [produce_episode.py](produce_episode.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the program against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). | No |
| [episode_07.txt](episode_07.txt) | **This week's script:** the title, episode number, chapters and the hosts' lines. A short Hindi episode about Darjeeling's toy train. | Yes, for each new episode ([how](#write-your-own-episode)) |
| [show.json](show.json) | **The show file:** show name, host voices, intro, outro and web addresses. | Once, to set up your own show ([how](#set-up-your-own-show)) |
| [sample_notes.json](sample_notes.json) | **Ready-made show notes** for episode 7. Used for the free test, or to run without Evon. | No ([how to use it](#skip-evon-and-write-the-notes-yourself)) |
| [.env.example](.env.example) | **A template for your private API key** and the Evon settings. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the finished episode sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Each episode gets its own folder inside it, and the saved intro and outro audio goes in `out/show_clips/`. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key. You don't need any audio editing software either: the MP3 is made by the `lameenc` add-on and the tags are written by the `mutagen` add-on, both installed in Step 2.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and Evon, and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **The same key works for Evon**, as long as your account has Evon access.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`17-podcast-production`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Only to publish: a place online for your episodes

You don't need this to make the episode. To publish it, you need somewhere to put the MP3 online and a podcast feed: your own website, or a podcast host that accepts uploads or a feed. See [Add the episode to your feed](#add-the-episode-to-your-feed).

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

This reads [requirements.txt](requirements.txt) and downloads what's listed: `requests` and `python-dotenv` (to talk to Gnani and read your key), `openai` (to talk to Evon), `lameenc` (makes the MP3) and `mutagen` (writes the chapter tags). It takes under a minute.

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

No quotes and no spaces. **Leave the `LLM_BASE_URL` and `LLM_MODEL` lines as they are:** they point at Evon, and Evon uses the same Gnani key. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Test it for free

**Where to type this:** the same terminal, with `(.venv)` at the start of the line. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It uses the ready-made notes in [sample_notes.json](sample_notes.json), so Evon isn't asked either. It tells you how many characters a real run would bill.

**Windows:**

```powershell
python dry_run.py produce_episode.py --notes sample_notes.json --out out/test_episode
```

**Mac:**

```bash
python3 dry_run.py produce_episode.py --notes sample_notes.json --out out/test_episode
```

**You should see** one line per chapter and per spoken line, then a summary:

```text
  notes   दार्जिलिंग की टॉय ट्रेन 1881 से चल रही है और 1999 में यूनेस्को की विश्
     0.0s -- शुरुआत
     1.9s MEERA    5.8s  <excited> नमस्ते! आप सुन रहे हैं पटरी पर  (73 characters)
     8.2s KABIR    4.9s  मैं हूँ कबीर, और मेरे साथ हैं मीरा। चलिए  (61 characters)
    14.0s -- दो फ़ुट की पटरी
  ...
    68.8s KABIR    5.8s  अगले हफ़्ते फिर मिलेंगे, एक नए स्टेशन पर  (73 characters)
  Measuring loudness of 77 s of audio...
  Loudness -33.9 -> -16.1 LUFS (target -16), 31720 samples softened at the -1 dBFS ceiling
Saved episode_07.mp3 (01:17, 5 chapters), episode_07.chapters.json, show_notes.md and rss_item.xml to out\test_episode. Billable characters: 828
[dry run] 12 request(s), 828 billable characters
```

The files in `out/test_episode` are just beeps, because nothing was really sent. That's expected. The "Measuring loudness" step takes a few seconds, so **wait for the `Saved` line**. If you run the free test a second time, the intro and outro lines say `(reused, 0 characters)` and the count is lower: the test's beeps were saved and reused, just like a real intro would be.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python produce_episode.py
```

**Mac:**

```bash
python3 produce_episode.py
```

This takes about a minute and costs about ₹1.52. First Evon writes the show notes (the `notes` line), then each line is spoken, then the loudness is measured. **You should see:**

```text
  notes   दार्जिलिंग की टॉय ट्रेन 1881 से चल रही है, 2 फुट की पटरी पर पहाड़ों को
     0.0s -- शुरुआत
     1.9s MEERA    4.8s  <excited> नमस्ते! आप सुन रहे हैं पटरी पर  (73 characters)
     7.2s KABIR    4.8s  मैं हूँ कबीर, और मेरे साथ हैं मीरा। चलिए  (61 characters)
    12.8s -- दो फ़ुट की पटरी
    12.8s MEERA    4.6s  कबीर, आज की ट्रेन इतनी छोटी है कि लोग इस  (61 characters)
  ...
    59.7s -- अगली बार
    59.7s MEERA    4.6s  आज के लिए इतना ही। एपिसोड अच्छा लगा हो,   (72 characters)
    64.8s KABIR    5.3s  अगले हफ़्ते फिर मिलेंगे, एक नए स्टेशन पर  (73 characters)
  Measuring loudness of 72 s of audio...
  Loudness -21.9 -> -16.0 LUFS (target -16), 12934 samples softened at the -1 dBFS ceiling
  Evon: 1 call(s), 487 tokens
Saved episode_07.mp3 (01:12, 5 chapters), episode_07.chapters.json, show_notes.md and rss_item.xml to out/episode_07. Billable characters: 828
```

**How to read each line:**

| Part | Example | Meaning |
|---|---|---|
| Start time | `7.2s` | Where the line starts in the episode |
| Speaker | `KABIR` | Which host speaks |
| Length | `4.8s` | How long the line lasts |
| Text | `मैं हूँ कबीर...` | The start of what is said |
| Cost | `(61 characters)` | How many characters were billed for this line |
| `--` lines | `-- दो फ़ुट की पटरी` | Chapter titles. They are **never spoken**. |

### Step 6: Listen to your result

Open the `out` folder inside this folder, then the `episode_07` folder. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **episode_07.mp3** | The finished episode, with the chapters inside it. | Double-click to play. It should sound like [sample.mp3](sample.mp3). Upload it to your podcast host. |
| **episode_07.wav** | The same episode as a full-quality WAV file. | Keep it as your archive copy, or open it in an audio editor. |
| **episode_07.chapters.json** | The chapter list in the format podcast feeds use. | Upload it next to the MP3 ([how](#add-the-episode-to-your-feed)). |
| **show_notes.md** | The description and chapter times, as text. | Open it in Notepad or TextEdit. Paste it on your episode page or into your host's description box. |
| **rss_item.xml** | The ready-made entry for your podcast feed. | Open it in Notepad or TextEdit. Paste it into your feed ([how](#add-the-episode-to-your-feed)). |
| **notes.json** | Evon's summary and description. | Edit it and run again to change the notes ([how](#edit-the-show-notes)). |

To see the chapters, open the MP3 in a podcast app or a desktop player that shows chapters (Apple Podcasts, Pocket Casts, Overcast and most desktop players do).

### Step 7: Make your next episode

**Where to type this:** the same terminal, with `(.venv)` at the start of the line (if you closed it, reopen it and run [Step 1b](#step-1-make-a-private-python-space)).

Write next week's script as a new file in this folder, for example `episode_08.txt` (see [Write your own episode](#write-your-own-episode)), then run:

**Windows:**

```powershell
python produce_episode.py --script episode_08.txt --out out/episode_08
```

**Mac:**

```bash
python3 produce_episode.py --script episode_08.txt --out out/episode_08
```

> **Always give each episode its own `--out` folder.** The program reuses the `notes.json` it finds in that folder, so running a new script into an old episode's folder would reuse the old episode's show notes.

This time the intro and outro lines say `(reused, 0 characters)`. Their audio was saved in `out/show_clips/` the first time, so **you only pay for the new episode**. The output files are named after the script file (`episode_08.mp3` and so on).

To test the new script for free first, put `dry_run.py` before `produce_episode.py`, the same way as in [Step 4](#step-4-test-it-for-free). The free test can't ask Evon, so it borrows the sample notes (they'll be about episode 7, which is fine for a test):

**Windows:**

```powershell
python dry_run.py produce_episode.py --script episode_08.txt --notes sample_notes.json --out out/test_episode_08
```

**Mac:**

```bash
python3 dry_run.py produce_episode.py --script episode_08.txt --notes sample_notes.json --out out/test_episode_08
```

## Make it your own

### Write your own episode

Open [episode_07.txt](episode_07.txt) in any text editor (Notepad, TextEdit, VS Code), save it under a new name like `episode_08.txt`, and replace the text with your own.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The rules for every line

| Kind of line | How to write it | Example | Spoken? |
|---|---|---|---|
| **Title** | `TITLE:` then the episode title. Goes into the MP3's tags, the show notes and the feed entry. If you leave it out, the file name is used. | `TITLE: दार्जिलिंग की टॉय ट्रेन` | No |
| **Episode number** | `EPISODE:` then a plain number, digits only. Used for the track number and the feed entry. Optional. | `EPISODE: 8` | No |
| **Chapter** | `CHAPTER:` then the chapter title. Starts a new chapter, with a short pause before it. Listeners see the title in their app's chapter list. | `CHAPTER: बतासिया लूप और घूम` | No |
| **Host line** | Host's name in CAPITALS, a colon, then the words. One spoken line per line in the file. | `MEERA: फिर आता है घूम।` | **Yes** |
| **Note to yourself** | Start the line with `#`. | `# Kabir sounds amazed here` | No. Ignored. |
| **Blank line** | Leave it empty. | | No. Ignored. |

**Host names:** use CAPITALS, numbers and `_` only, with no spaces (`MEERA`, not `Meera`), and put the colon straight after the name. Every host must also be listed under `hosts` in [show.json](show.json).

**Don't write the intro and outro here.** They come from [show.json](show.json) and are added for you, each with a chapter of its own.

You can put [audio tags](#add-feelings-with-audio-tags) like `<laugh>` or `<whispers>` in a line, and the voice will do that.

#### Example: what the sample script does

The left side is exactly what's in [episode_07.txt](episode_07.txt) (lines shortened with `...`). The right side (after `->`) is an explanation and is **not** part of the file.

```text
# Original demo script written for this cookbook.   -> a note, ignored
TITLE: दार्जिलिंग की टॉय ट्रेन                         -> not spoken; the episode's title
EPISODE: 7                                         -> not spoken; episode number 7
                                                   -> (the intro from show.json plays here)
CHAPTER: दो फ़ुट की पटरी                             -> 0.9 s pause; chapter 2 starts
MEERA: कबीर, आज की ट्रेन इतनी छोटी है ...             -> Meera speaks (voice Shivani)
KABIR: <laugh> और ये खिलौना 1881 से ...              -> 0.4 s pause, then Kabir laughs and speaks
MEERA: न्यू जलपाईगुड़ी से दार्जिलिंग तक, ...            -> 0.4 s pause, then Meera
CHAPTER: बतासिया लूप और घूम                          -> 0.9 s pause; chapter 3 starts
KABIR: सबसे मज़ेदार ... <pauses> ट्रेन गोल ...           -> Kabir, with a short pause mid-line
MEERA: फिर आता है घूम, ...                           -> Meera
KABIR: <whispers> सुबह वहाँ इतना कोहरा ...              -> Kabir whispers
CHAPTER: विरासत                                    -> 0.9 s pause; chapter 4 starts
MEERA: 1999 में यूनेस्को ने ...                         -> Meera
KABIR: <sigh> सोचो, करीब एक सौ पैंतालीस ...            -> Kabir sighs, then speaks
                                                   -> (outro chapter and outro from show.json, then the chime)
```

The pauses (0.4 s between lines, 0.9 s before a chapter) and the chime are added on your computer, so they're free.

#### A blank template to start from

Copy this into a new file, then replace each part. This one is in English, so set `"language": "en-IN"` in [show.json](show.json). English has not been tested with this cookbook, so [try a short test first](#try-a-short-test-first).

```text
TITLE: The Hill Railways of India
EPISODE: 8
CHAPTER: How it started
MEERA: Kabir, this week we're going up into the hills.
KABIR: <excited> My favourite kind of train!
CHAPTER: The best part of the ride
MEERA: The line climbs through tea gardens and tiny stations.
KABIR: <whispers> And in winter, the fog is so thick you can barely see the engine.
```

#### Try a short test first

Before a full episode in a new language or with new voices, make a tiny script with one chapter and two lines, run it for real into its own `--out` folder (it costs a few paise plus the intro and outro the first time), and listen. If it sounds right, write the rest.

### Set up your own show

Open [show.json](show.json). You change this once, when you start your show:

```json
{
  "show": "पटरी पर किस्से",
  "slug": "patri-par-kisse",
  "author": "Patri Studio (demo show)",
  "language": "hi-IN",
  "hosts": {
    "MEERA": "Shivani",
    "KABIR": "Shubham"
  },
  "intro": [
    {"speaker": "MEERA", "text": "<excited> नमस्ते! आप सुन रहे हैं पटरी पर किस्से, भारत की रेल की कहानियाँ।"},
    {"speaker": "KABIR", "text": "मैं हूँ कबीर, और मेरे साथ हैं मीरा। चलिए, सफ़र शुरू करते हैं।"}
  ],
  "outro": [
    {"speaker": "MEERA", "text": "आज के लिए इतना ही। एपिसोड अच्छा लगा हो, तो किसी दोस्त के साथ शेयर कीजिए।"},
    {"speaker": "KABIR", "text": "अगले हफ़्ते फिर मिलेंगे, एक नए स्टेशन पर। <pauses> तब तक, सफ़र जारी रखिए।"}
  ],
  "intro_chapter": "शुरुआत",
  "outro_chapter": "अगली बार",
  "feed": {
    "audio_base_url": "https://example.com/patri-par-kisse/audio/",
    "chapters_base_url": "https://example.com/patri-par-kisse/chapters/"
  }
}
```

**Every setting is needed.** If one is missing, the program stops and names it.

| Setting | What it means | How to change it |
|---|---|---|
| `show` | Your show's name, as listeners see it. | Any text. |
| `slug` | A short web-friendly name with no spaces, like `my-show`. It gives each episode a permanent ID in the feed. | **Pick it once and never change it.** |
| `author` | The name shown as the show's creator. | Any text. |
| `language` | The language of the show. `hi-IN` means Hindi. | Use `en-IN` for English, or another code such as `ta-IN` (Tamil). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| `hosts` (left side) | The host names. They must match the script **exactly**, in CAPITALS. | One line per host. |
| `hosts` (right side) | The Timbre 3 voice for that host. | One of the 13 voices in the [voice list](#the-13-voices). Pick two that sound clearly different, here a female and a male voice, so listeners always know who is talking. |
| `intro`, `outro` | The lines the hosts say at the start and end of **every** episode. Each has a `speaker` (a host name) and the `text` to say. | Change a word and only that line is made again. |
| `intro_chapter`, `outro_chapter` | The chapter titles for the intro and outro, so a returning listener can skip them. | Any text. |
| `feed` | The two web addresses where you'll upload the MP3 and the chapters file. The file name is added to the end. | **Each must end with `/`.** |

Keep the commas, quotes and brackets exactly as in the example. A missing comma or quote stops the program with an `Expecting ...` message ([fix](#if-something-goes-wrong)).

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

Put a tag in angle brackets where the voice should change: `KABIR: <laugh> और ये खिलौना 1881 से चल रहा है!`. The effect lasts until the next tag or the end of the line. Tags work in the script and in the intro and outro in [show.json](show.json).

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

Tags count as characters you pay for, angle brackets included. If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**.

### Audio tag tips for podcasts

- **Hosts react to each other.** A `<laugh>` at the start of a reply, as in Kabir's "और ये खिलौना 1881 से चल रहा है!", makes two voices sound like a conversation, not two readers. That line came out 7.0 s for 74 characters, a little longer than plain lines, because the laugh takes time.
- **`<excited>` on the first intro line** sets the energy for the whole show. Because the intro is saved and reused, you choose that delivery once.
- **Use `<whispers>` or `<sigh>` once per chapter at most.** On a show people hear every week, repeated tags start to sound like a habit.
- **Leave chapter breaks to the script** (900 ms of free silence). Use `<pauses>` inside a line, before a reveal, as in "बतासिया लूप। <pauses> ट्रेन गोल घूमकर...".

### Edit the show notes

Evon's notes are saved in `notes.json` in the episode's folder (for example `out/episode_07/notes.json`). To change them, open that file in a text editor, edit the `summary` (one short sentence) and `description` (two or three sentences), save, and **run the same command again**. The program uses your version and doesn't ask Evon again.

### Skip Evon and write the notes yourself

Write your own notes file in the same shape as [sample_notes.json](sample_notes.json):

```json
{
  "summary": "One short sentence about the episode.",
  "description": "Two or three sentences for the episode page and the feed."
}
```

| Field | What it's for | Rules |
|---|---|---|
| `summary` | The one-line subtitle in podcast apps. | One short sentence. **Needed.** |
| `description` | The episode page, the feed and `show_notes.md`. | Two or three sentences. **Needed.** |

Save it in this folder, for example as `my_notes.json`, and add `--notes my_notes.json` to the run command. Evon isn't used at all:

**Windows:**

```powershell
python produce_episode.py --script episode_08.txt --notes my_notes.json --out out/episode_08
```

**Mac:**

```bash
python3 produce_episode.py --script episode_08.txt --notes my_notes.json --out out/episode_08
```

### Use another AI model instead of Evon

The program talks to Evon the same way you'd talk to OpenAI, so any AI service with an "OpenAI-compatible" connection works too. No code changes: just change these lines in your `.env` file.

```text
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=sk-yourkeyforthatprovider
LLM_REASONING_EFFORT=
```

| Setting | What to put |
|---|---|
| `LLM_BASE_URL` | The provider's OpenAI-compatible address. Evon's is `https://api.vachana.ai/v1`. |
| `LLM_MODEL` | A model name that provider offers. Evon's is `evon-v3.5`. |
| `LLM_API_KEY` | Your key for that provider. Leave it empty for Evon (your Gnani key is used). |
| `LLM_REASONING_EFFORT` | Leave it empty if the model rejects this setting. |

- **Your Gnani key only goes to Gnani.** If `LLM_BASE_URL` isn't a Gnani address and `LLM_API_KEY` is empty, the program stops and asks for `LLM_API_KEY`. A model on your own computer (a `localhost` address, such as Ollama) needs no key.
- **The prompt was tuned on Evon.** Other models were not tested with this cookbook, so read their first notes carefully.

### Change the loudness

The program aims for -16 LUFS, which is what Apple Podcasts asks for. To aim for something else, add `--lufs` and a number to the run command, for example `--lufs -14`.

### Use your own jingle

The short three-note chime at the start and end is made by the program. If you have your own jingle, a developer can replace `make_chime()` in [produce_episode.py](produce_episode.py) (see [For developers](#for-developers-how-the-code-works)).

## Add the episode to your feed

The program writes `rss_item.xml`, the entry for this episode. For the sample it looks like this:

```xml rss_item.xml
<item>
  <title>दार्जिलिंग की टॉय ट्रेन</title>
  <description>दार्जिलिंग की टॉय ट्रेन 1881 से चल रही है, न्यू जलपाईगुड़ी से दार्जिलिंग तक 88 किमी का पहाड़ी रास्ता तय करती है। ...</description>
  <itunes:subtitle>दार्जिलिंग की टॉय ट्रेन 1881 से चल रही है, 2 फुट की पटरी पर पहाड़ों को पार करती है।</itunes:subtitle>
  <enclosure url="https://example.com/patri-par-kisse/audio/episode_07.mp3" length="867289" type="audio/mpeg"/>
  <guid isPermaLink="false">patri-par-kisse-7</guid>
  <pubDate>Mon, 23 Nov 2026 07:47:11 +0000</pubDate>
  <itunes:duration>72</itunes:duration>
  <itunes:episode>7</itunes:episode>
  <itunes:explicit>false</itunes:explicit>
  <podcast:chapters url="https://example.com/patri-par-kisse/chapters/episode_07.chapters.json" type="application/json+chapters"/>
</item>
```

The real file size and length are already filled in. **To publish:**

1. **Upload** `episode_07.mp3` and `episode_07.chapters.json` to the web addresses in the `feed` part of [show.json](show.json).
2. **Paste the item** at the top of your feed's `<channel>`, newest first. The `<rss>` tag at the top of your feed must declare both prefixes: `xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"` and `xmlns:podcast="https://podcastindex.org/namespace/1.0"`.
3. **Keep the `<guid>` the same forever.** Apps use it to tell episodes apart, so a new guid makes the episode show up twice.
4. **Check the feed** with a podcast feed validator before you announce the episode.

If your podcast host makes the feed for you, just upload the MP3 there and paste `show_notes.md` into the description box. The chapters travel inside the MP3.

This cookbook was tested by producing the files and reading the tags back with `mutagen`. It was **not tested** by publishing to a live feed or to Apple Podcasts or Spotify.

## Before it airs

- **Check facts in the script yourself.** Evon's notes are told to stick to the script, but read them before you publish, especially numbers and dates.
- **Tell listeners the hosts' voices are AI-generated,** in the show description, if your market or platform requires it.
- The show and episode in this folder are made-up demo content.

## If something goes wrong

The program checks your files before it sends anything to Timbre 3, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `'requests'`, `'openai'`, `'lameenc'` or `'mutagen'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set LLM_BASE_URL, LLM_MODEL in your .env file, or pass --notes to reuse saved show notes.` | The Evon lines are missing from `.env`. | Copy the `LLM_BASE_URL` and `LLM_MODEL` lines from [.env.example](.env.example) into your `.env`. Or [skip Evon](#skip-evon-and-write-the-notes-yourself). |
| `Error: Set LLM_API_KEY in your .env file to your key for ...` | `LLM_BASE_URL` points at another AI provider, and your Gnani key is never sent there. | Put that provider's key after `LLM_API_KEY=` in `.env`, or set `LLM_BASE_URL` back to `https://api.vachana.ai/v1`. See [Use another AI model instead of Evon](#use-another-ai-model-instead-of-evon). |
| `Error from the LLM (Evon or the model in LLM_BASE_URL): ...` | Evon (or your other model) refused the request, for example because the key has no Evon access. Nothing has been spent on voices yet. | Check your key at [app.gnani.ai](https://app.gnani.ai), or [skip Evon](#skip-evon-and-write-the-notes-yourself). |
| `Error: Evon did not return show notes as JSON twice.` | Evon's answer came back in the wrong shape two times. Nothing has been spent on voices yet. | Run again, or [write the notes yourself](#skip-evon-and-write-the-notes-yourself). |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in your script or show file is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: RAHUL is not in show.json` | A host in the script is missing from `hosts` in the show file. | Add them to `hosts` in [show.json](show.json), with the same spelling in CAPITALS. |
| `Error: Cannot read line (host names must be in CAPITALS, like MEERA:)` | A line in the script doesn't start with `NAME:`. Common causes: a lowercase name (`Meera:`), a space in the name (`MEERA DEVI:`), a space before the colon (`MEERA :`), a lowercase `chapter:`, or an empty `EPISODE:`. | See [the rules for every line](#the-rules-for-every-line). Put `#` in front if it's a note. |
| `Error: invalid literal for int()` | The `EPISODE:` line isn't a plain number. | Write it as digits only, like `EPISODE: 8`. |
| `Error: show.json is missing: author.` (or another name) | A setting is missing from [show.json](show.json). | Add it back. Every setting in [Set up your own show](#set-up-your-own-show) is needed. |
| `Error: Missing field 'summary' in an input file.` | Your `--notes` file has no `summary` (or no `description`). | Add both fields, as in [Skip Evon](#skip-evon-and-write-the-notes-yourself). |
| `Error: Expecting ',' delimiter: line 7 column 5 ...` (or another `Expecting ...`) | [show.json](show.json) or your notes file has a missing comma, quote or bracket at about that line. | Open the file and compare it with the example in [Set up your own show](#set-up-your-own-show). |
| `Error: File not found: episode_08.txt` | The file name after `--script` or `--notes` is misspelled, or the file isn't in this folder. | Check the name (including `.txt` or `.json`) and that the file is saved in this folder. |
| `'Shivani ' is not a voice this cookbook uses` | A voice name in [show.json](show.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| The new episode has last week's show notes | You ran a new script into an old episode's `--out` folder, which already had a `notes.json`. | Give each episode its own folder, as in [Step 7](#step-7-make-your-next-episode). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice sounds wrong or reads Hindi words like English | The script is Hindi typed in English letters, or `language` doesn't match the script. | Write Hindi in Hindi script and check `language` in [show.json](show.json). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
    S[episode_07.txt + show.json] --> N[Evon: show notes]
    S --> T[Timbre 3: one clip per line]
    C[(show_clips: saved intro and outro)] <--> T
    T --> M[Chime, gaps, chapter times]
    M --> L[Loudness to -16 LUFS]
    L --> F[MP3 with chapters, WAV]
    F --> R[chapters.json, show_notes.md, rss_item.xml]
    R --> P[Your podcast feed]
```

Reading it left to right:

1. **The script and the show file** are the two files you give it. Before anything is sent, the program checks that every host has a voice and every tag is on the allowed list.
2. **Evon: show notes.** Evon reads the script (with the tags removed) and writes a one-line summary and a short description. This happens first, so if it fails, nothing has been spent on voices. The notes are saved as `notes.json`.
3. **Timbre 3: one clip per line.** Each line is sent on its own in that host's voice, so a `<whispers>` never carries into the other host's line.
4. **show_clips.** The intro and outro clips are saved in `out/show_clips/` the first time, and reused in every later episode for free.
5. **Chime, gaps, chapter times.** The clips are joined in order with short silences: 400 ms between lines and 900 ms before a new chapter. A short chime opens and closes the episode. The start time of each chapter is noted. All of this is done on your computer, so it's free.
6. **Loudness to -16 LUFS.** The whole episode is measured and turned up or down to the level podcast apps expect. Only the few loudest moments are gently softened so nothing distorts.
7. **MP3 with chapters, WAV.** The episode is saved as an MP3 with the title, show name and chapters inside it, plus a full-quality WAV copy.
8. **chapters.json, show_notes.md, rss_item.xml.** The extra files for your website and feed.
9. **Your podcast feed** is where you put it all so listeners' apps can find it (see [Add the episode to your feed](#add-the-episode-to-your-feed)).

## For developers: how the code works

Everything is in one file, [produce_episode.py](produce_episode.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. (REST means one request in, one finished audio file back.) It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the line, runs `produce_episode.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. It doesn't fake Evon, so pass `--notes`. |
| `RATE`, `TARGET_LUFS`, `PEAK_CEILING_DB`, `MP3_KBPS`, `GAP_MS` | Settings: 44.1 kHz, -16 LUFS, -1 dBFS peak ceiling, 96 kbps MP3, and the gap lengths. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `parse_script()` | Reads `TITLE:`, `EPISODE:`, `CHAPTER:` and `HOST:` lines from the episode script. |
| `NOTES_PROMPT`, `thinking_off()`, `llm_api_key()`, `write_notes()` | Asks Evon (or any OpenAI-compatible model) for the summary and description, as JSON. Retries once if the reply isn't JSON. |
| `to_floats()`, `to_pcm16()`, `make_chime()` | Convert between WAV bytes and samples, and make the three-note chime. |
| `k_weighting()`, `biquad()`, `integrated_lufs()`, `normalise()` | Measure loudness the ITU-R BS.1770 way and apply one gain with a soft limiter. |
| `clock()`, `write_mp3()` | Format times, and encode the MP3 with `lameenc` and write ID3 tags and chapters with `mutagen`. |
| `element()`, `rss_item()` | Build the RSS `<item>`. |
| `main()` | Validates everything, writes notes, voices and lays out the episode, then masters and saves every file. |

### Step 1: Set up the show once

The show file holds what stays the same every week: the show name, which voice each host has, the intro and outro, and your feed URLs. The episode script holds only what changes.

```json show.json
{
  "show": "पटरी पर किस्से",
  "slug": "patri-par-kisse",
  "hosts": {"MEERA": "Shivani", "KABIR": "Shubham"},
  "intro": [
    {"speaker": "MEERA", "text": "<excited> नमस्ते! आप सुन रहे हैं पटरी पर किस्से, भारत की रेल की कहानियाँ।"},
    {"speaker": "KABIR", "text": "मैं हूँ कबीर, और मेरे साथ हैं मीरा। चलिए, सफ़र शुरू करते हैं।"}
  ],
  "intro_chapter": "शुरुआत",
  "outro_chapter": "अगली बार",
  "feed": {"audio_base_url": "https://example.com/patri-par-kisse/audio/", ...}
}
```

Pick two voices that sound clearly different, here a female and a male voice from the [voice list](#the-13-voices), so listeners always know who is talking. The intro and outro each become a chapter of their own, so a returning listener can skip them.

### Step 2: Write show notes with Evon, before any audio

Writing the episode description takes time on every episode. Evon reads the script (with the audio tags removed) and returns a one-line summary for `<itunes:subtitle>` and a two or three sentence description for the feed and the episode page. It's told to use only facts from the script.

```python
NOTES_PROMPT = (
    "You write show notes for a podcast in {language}. Read the episode script and reply with JSON only, "
    'no code fence, in this shape: {{"summary": "<one short sentence, at most 15 words>", '
    '"description": "<two or three sentences for the episode page and the RSS feed>"}}. '
    "Write in {language}. Use only facts that are in the script."
)
```

The notes are written first, so if Evon fails no Timbre characters have been spent. They're saved to `notes.json`. Edit that file and re-run, and the script uses your version instead of asking again. To skip the LLM entirely, pass `--notes your_notes.json`.

### Step 3: Voice each line and reuse the intro and outro

Every line is its own request to the Timbre 3 model (`MODEL` at the top of the script), so a `<whispers>` never carries into the other host's line. Intro and outro clips are saved in `out/show_clips/` under a hash of the voice and text, and reused by every later episode:

```python
key = f"{MODEL}|{voice}|{show['language']}|{RATE}|{text}|{bool(os.getenv('TIMBRE_DRY_RUN'))}"
cached = cache_dir / f"{hashlib.sha1(key.encode()).hexdigest()[:16]}.wav"
if cached and cached.exists():
    audio, note = cached.read_bytes(), "reused, 0 characters"
```

On the live run, the intro and outro were 279 of the 828 characters. From episode 8 on you pay only for the episode itself. Change a word of the intro and only that clip is rendered again. The dry-run flag is part of the key, so beeps from a free test are never reused in a real episode.

Gaps between lines (400 ms) and before a chapter (900 ms) are added locally as silence, which costs nothing. A short three-note chime, made in code, opens and closes the episode. Replace `make_chime()` with your own jingle if you have one.

### Step 4: Bring the episode to -16 LUFS

Apple Podcasts asks for about -16 LUFS integrated loudness and peaks below -1 dBFS. Spotify and YouTube turn louder files down anyway. Timbre clips come back at different levels (the live mix measured -21.9 LUFS), so the script measures the whole episode the way ITU-R BS.1770 does (K-weighting, 400 ms blocks, absolute and relative gates) and applies one gain:

```python
for _ in range(3):
    gain = 10 ** (gain_db / 20)
    out, limited = [s * gain for s in x], 0
    if max(map(abs, out)) > ceiling:
        ...  # soft-limit only the samples above the knee
    after = integrated_lufs(out)
    if abs(after - target) <= 0.2:
        break
    gain_db += target - after
```

Only peaks that would pass the ceiling are softened. On the live run that was 12,934 samples out of 3.2 million (about 0.4%), and the result was -16.0 LUFS. An independent meter ([pyloudnorm](https://github.com/csteinmetz1/pyloudnorm)) read the same file as -16.09 LUFS with peaks at -1.05 dBFS. The meter is plain Python and takes a few seconds per minute of audio.

### Step 5: Write the MP3 with ID3 chapters

The MP3 is mono, 96 kbps and 44.1 kHz, plenty for speech. Chapters go in as ID3 `CHAP` frames plus a `CTOC` table of contents, which Apple Podcasts, Pocket Casts, Overcast and most desktop players show:

```python
tags.add(CTOC(element_id="toc", flags=CTOCFlags.TOP_LEVEL | CTOCFlags.ORDERED,
              child_element_ids=ids, sub_frames=[TIT2(encoding=3, text="Chapters")]))
for chapter_id, chapter in zip(ids, chapters):
    tags.add(CHAP(element_id=chapter_id, start_time=int(chapter["start"] * 1000), end_time=int(chapter["end"] * 1000),
                  sub_frames=[TIT2(encoding=3, text=chapter["title"])]))
tags.save(path, v2_version=3)  # ID3 v2.3 is what most podcast apps read
```

The first chapter starts at 0:00, before the chime, because podcast apps expect the first chapter there.

### Step 6: Publish with the RSS item

The script also writes a Podcasting 2.0 chapters file (for apps that read chapters from the feed, not the MP3), `show_notes.md` with clickable times for your website, and `rss_item.xml` with the real file size and duration filled in.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--script` | `episode_07.txt` | The episode script |
| `--show` | `show.json` | The show file |
| `--notes` | none | A saved notes file to use instead of asking Evon |
| `--lufs` | `-16` | The loudness target |
| `--out` | `out/episode_07` | The folder for this episode's files. The intro and outro clips go in a `show_clips` folder next to it. |

Defaults are found next to the script, so it runs from any folder.

## Cost

You pay for Timbre characters each time you make the audio, and for Evon tokens once per episode (the notes are saved in `notes.json` and reused). The sample used 828 characters (549 for the episode and 279 for the intro and outro) and 487 Evon tokens, about ₹1.52 in total. A 20-minute Hindi episode is roughly 13,000 to 15,000 characters (₹23.40 to ₹27) at about 0.08 s per character. After the first episode the intro and outro are free. Loudness, MP3 encoding, tags and the feed entry are all done on your computer, for free. [Step 4](#step-4-test-it-for-free) tells you the exact character count for your own script before you spend anything.

| Service | What it does here | Price |
|---|---|---|
| Timbre 3 (`timbre-v3.0`) | Speaks each line | ₹18 per 10,000 characters (₹1.80 per 1,000). Tags count as characters, angle brackets included. |
| Evon (`evon-v3.5`) | Writes the show notes | Per 1 million tokens: ₹14 input, ₹55 output, ₹4 cached input. A **token** is roughly a short word or part of a word. |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0` and `evon-v3.5`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Build your own audio microdramas**, for a fiction series with stems and a cue sheet
- **Listen-to-article for publishers**, to turn written posts into narrated audio with chapter markers

<details>
<summary><strong>Full script</strong> (the whole of produce_episode.py, for reading on the web)</summary>

```python produce_episode.py
"""Turn a scripted two-host podcast into a publishable episode: MP3 at -16 LUFS with ID3 chapters, show notes and an RSS item.

Usage:
    python3 produce_episode.py --script episode_07.txt --show show.json --out out/episode_07
Add --notes notes.json to reuse saved show notes and skip the LLM.
"""

from __future__ import annotations

import argparse
import array
import hashlib
import io
import json
import math
import os
import re
import wave
from datetime import datetime, timezone
from email.utils import format_datetime
from itertools import accumulate
from pathlib import Path
from xml.sax.saxutils import escape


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

RATE = 44100  # the usual podcast sample rate
AUDIO = AudioConfig(sample_rate=RATE)
TARGET_LUFS = -16.0  # what Apple Podcasts asks for; Spotify and YouTube turn louder files down anyway
PEAK_CEILING_DB = -1.0  # keep peaks below -1 dBFS so the MP3 encoder doesn't clip them
MP3_KBPS = 96  # plenty for mono speech
# Gaps are added locally as silence, which costs nothing. A <pauses> tag would be billed.
GAP_MS = {"line": 400, "chapter": 900, "chime": 350}
LANGUAGE_NAMES = {"hi-IN": "Hindi", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada", "ml-IN": "Malayalam",
                  "bn-IN": "Bengali", "mr-IN": "Marathi", "gu-IN": "Gujarati", "pa-IN": "Punjabi", "en-IN": "English"}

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


# ---------- reading the script ----------

LINE_RE = re.compile(r"^([A-Z][A-Z0-9_]*):\s*(.+)$")


def parse_script(path: Path) -> tuple[dict, list[dict]]:
    """Read TITLE:, EPISODE:, CHAPTER: markers and HOST: lines."""
    meta, items = {"title": path.stem, "episode": None}, []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = LINE_RE.match(line)
        if not match:
            raise ValueError(f"Cannot read line (host names must be in CAPITALS, like MEERA:): {line[:60]!r}")
        head, rest = match.group(1), match.group(2).strip()
        if head == "TITLE":
            meta["title"] = rest
        elif head == "EPISODE":
            meta["episode"] = int(rest)
        elif head == "CHAPTER":
            items.append({"kind": "chapter", "title": rest})
        else:
            items.append({"kind": "line", "speaker": head, "text": rest})
    return meta, items


# ---------- show notes with Evon ----------

NOTES_PROMPT = (
    "You write show notes for a podcast in {language}. Read the episode script and reply with JSON only, "
    'no code fence, in this shape: {{"summary": "<one short sentence, at most 15 words>", '
    '"description": "<two or three sentences for the episode page and the RSS feed>"}}. '
    "Write in {language}. Use only facts that are in the script."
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


def write_notes(llm, meta: dict, items: list[dict], language: str, usage: dict) -> dict:
    """Ask Evon for a one-line summary and a short description. Retries once if the reply isn't JSON."""
    script = "\n".join(
        f"[{item['title']}]" if item["kind"] == "chapter" else f"{item['speaker']}: {TAG_RE.sub('', item['text']).strip()}"
        for item in items
    )
    for _ in range(2):
        response = llm.chat.completions.create(
            model=os.environ["LLM_MODEL"],
            temperature=0.3,
            **thinking_off(),  # Evon thinks by default; a short summary does not need it
            messages=[
                {"role": "system", "content": NOTES_PROMPT.format(language=LANGUAGE_NAMES.get(language, language))},
                {"role": "user", "content": f"Episode: {meta['title']}\n\n{script}"},
            ],
        )
        if response.usage:
            usage["calls"] += 1
            usage["tokens"] += response.usage.total_tokens
        reply = response.choices[0].message.content or ""
        start, end = reply.find("{"), reply.rfind("}")
        try:
            notes = json.loads(reply[start:end + 1])
            if notes.get("summary") and notes.get("description"):
                return {"summary": notes["summary"].strip(), "description": notes["description"].strip()}
        except ValueError:
            pass
    raise ValueError("Evon did not return show notes as JSON twice. Run again, or write notes.json yourself and pass --notes.")


# ---------- audio helpers ----------

def to_floats(data: bytes) -> list[float]:
    """Timbre WAV bytes to samples between -1 and 1."""
    with wave.open(io.BytesIO(data)) as w:
        if w.getframerate() != RATE or w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"Expected 16-bit mono {RATE} Hz audio from the API, got something else.")
        frames = w.readframes(w.getnframes())
    pcm = array.array("h")
    pcm.frombytes(frames[:len(frames) - len(frames) % 2])
    return [s / 32768 for s in pcm]


def to_pcm16(samples: list[float]) -> bytes:
    return array.array("h", (max(-32768, min(32767, round(s * 32767))) for s in samples)).tobytes()


def make_chime(seconds: float = 1.6) -> list[float]:
    """A soft three-note chime, made locally. Swap in your own jingle here if you have one."""
    n = int(RATE * seconds)
    out = [0.0] * n
    for freq, start in ((523.25, 0.0), (659.25, 0.16), (783.99, 0.32)):  # C, E, G
        first = int(start * RATE)
        for i in range(n - first):
            t = i / RATE
            envelope = min(1.0, t / 0.01) * math.exp(-3.2 * t)
            out[first + i] += 0.18 * envelope * (math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(4 * math.pi * freq * t))
    return out


# ---------- loudness (ITU-R BS.1770, the standard behind LUFS) ----------

def k_weighting(rate: int) -> list[tuple[tuple[float, float, float], tuple[float, float]]]:
    """The two K-weighting filters (a high shelf, then a high-pass) for any sample rate, as libebur128 builds them."""
    k = math.tan(math.pi * 1681.974450955533 / rate)
    vh, q = 10 ** (3.999843853973347 / 20), 0.7071752369554196
    vb = vh ** 0.4996667741545416
    a0 = 1 + k / q + k * k
    shelf = (((vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0),
             (2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0))
    k, q = math.tan(math.pi * 38.13547087602444 / rate), 0.5003270373238773
    a0 = 1 + k / q + k * k
    high_pass = ((1.0, -2.0, 1.0), (2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0))
    return [shelf, high_pass]


def biquad(x: list[float], b: tuple[float, float, float], a: tuple[float, float]) -> list[float]:
    b0, b1, b2 = b
    a1, a2 = a
    y, x1, x2, y1, y2 = [0.0] * len(x), 0.0, 0.0, 0.0, 0.0
    for i, xi in enumerate(x):
        yi = b0 * xi + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, xi, y1, yi
        y[i] = yi
    return y


def integrated_lufs(x: list[float]) -> float:
    """Gated loudness over the whole episode: 400 ms blocks, -70 LUFS absolute gate, -10 LU relative gate."""
    for b, a in k_weighting(RATE):
        x = biquad(x, b, a)
    squares = list(accumulate((s * s for s in x), initial=0.0))
    block, step = int(0.4 * RATE), int(0.1 * RATE)
    powers = [(squares[i + block] - squares[i]) / block for i in range(0, len(x) - block + 1, step)]

    def lufs(power: float) -> float:
        return -0.691 + 10 * math.log10(power) if power > 0 else -math.inf

    gated = [p for p in powers if lufs(p) > -70]
    if not gated:
        raise ValueError("The episode is silent, so its loudness can't be measured.")
    relative = lufs(sum(gated) / len(gated)) - 10
    gated = [p for p in gated if lufs(p) > relative]
    return lufs(sum(gated) / len(gated))


def normalise(x: list[float], target: float) -> tuple[list[float], float, float, int]:
    """Gain to the target loudness, with a soft limiter only on peaks that would pass the ceiling.

    Limiting lowers loudness a little, so the gain is corrected and re-applied (at most 3 passes).
    """
    before = after = integrated_lufs(x)
    ceiling = 10 ** (PEAK_CEILING_DB / 20)
    knee = ceiling * 0.7
    gain_db, out, limited = target - before, x, 0
    for _ in range(3):
        gain = 10 ** (gain_db / 20)
        out, limited = [s * gain for s in x], 0
        if max(map(abs, out)) > ceiling:
            for i, s in enumerate(out):
                if abs(s) > knee:
                    out[i] = math.copysign(knee + (ceiling - knee) * math.tanh((abs(s) - knee) / (ceiling - knee)), s)
                    limited += 1
        after = integrated_lufs(out)
        if abs(after - target) <= 0.2:
            break
        gain_db += target - after
    return out, before, after, limited


# ---------- publishing files ----------

def clock(seconds: float) -> str:
    m, s = divmod(int(round(seconds)), 60)
    return f"{m // 60}:{m % 60:02d}:{s:02d}" if m >= 60 else f"{m:02d}:{s:02d}"


def write_mp3(path: Path, samples: list[float], meta: dict, show: dict, notes: dict, chapters: list[dict]) -> None:
    import lameenc
    from mutagen.id3 import CHAP, COMM, CTOC, ID3, TALB, TDRC, TIT2, TLAN, TPE1, TRCK, CTOCFlags

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(MP3_KBPS)
    encoder.set_in_sample_rate(RATE)
    encoder.set_channels(1)
    encoder.set_quality(2)  # 2 is high quality; 7 is fastest
    path.write_bytes(encoder.encode(to_pcm16(samples)) + encoder.flush())

    tags = ID3()
    tags.add(TIT2(encoding=3, text=meta["title"]))
    tags.add(TPE1(encoding=3, text=show["author"]))
    tags.add(TALB(encoding=3, text=show["show"]))
    if meta["episode"] is not None:
        tags.add(TRCK(encoding=3, text=str(meta["episode"])))
    tags.add(TDRC(encoding=3, text=datetime.now(timezone.utc).strftime("%Y-%m-%d")))
    tags.add(TLAN(encoding=3, text=show["language"].split("-")[0]))
    tags.add(COMM(encoding=3, lang="eng", desc="", text=notes["description"]))
    # ID3 chapter frames (CHAP) plus a table of contents (CTOC): Apple Podcasts, Pocket Casts,
    # Overcast and most desktop players show these as chapters.
    ids = [f"ch{i}" for i in range(len(chapters))]
    tags.add(CTOC(element_id="toc", flags=CTOCFlags.TOP_LEVEL | CTOCFlags.ORDERED,
                  child_element_ids=ids, sub_frames=[TIT2(encoding=3, text="Chapters")]))
    for chapter_id, chapter in zip(ids, chapters):
        tags.add(CHAP(element_id=chapter_id, start_time=int(chapter["start"] * 1000), end_time=int(chapter["end"] * 1000),
                      sub_frames=[TIT2(encoding=3, text=chapter["title"])]))
    tags.save(path, v2_version=3)  # ID3 v2.3 is what most podcast apps read


def element(name: str, text: str) -> str:
    return f"  <{name}>{escape(text)}</{name}>"


def rss_item(meta: dict, show: dict, notes: dict, mp3: Path, chapters_file: Path, seconds: float) -> str:
    feed = show["feed"]
    guid = f"{show['slug']}-{meta['episode'] if meta['episode'] is not None else mp3.stem}"
    lines = [
        element("title", meta["title"]),
        element("description", notes["description"]),
        element("itunes:subtitle", notes["summary"]),
        f'  <enclosure url="{escape(feed["audio_base_url"] + mp3.name)}" length="{mp3.stat().st_size}" type="audio/mpeg"/>',
        f'  <guid isPermaLink="false">{escape(guid)}</guid>',
        element("pubDate", format_datetime(datetime.now(timezone.utc))),
        element("itunes:duration", str(round(seconds))),
    ]
    if meta["episode"] is not None:
        lines.append(element("itunes:episode", str(meta["episode"])))
    lines += [
        element("itunes:explicit", "false"),
        f'  <podcast:chapters url="{escape(feed["chapters_base_url"] + chapters_file.name)}" type="application/json+chapters"/>',
    ]
    wrapper = "item"
    return "\n".join([f"<{wrapper}>", *lines, f"</{wrapper}>"]) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--script", type=Path, default=HERE / "episode_07.txt")
    parser.add_argument("--show", type=Path, default=HERE / "show.json")
    parser.add_argument("--notes", type=Path, help="reuse saved show notes, skip the LLM")
    parser.add_argument("--lufs", type=float, default=TARGET_LUFS, help="loudness target (default -16)")
    parser.add_argument("--out", type=Path, default=HERE / "out/episode_07")
    args = parser.parse_args()

    show = json.loads(args.show.read_text(encoding="utf-8"))
    missing = [f for f in ("show", "slug", "author", "language", "hosts", "intro", "outro", "intro_chapter", "outro_chapter", "feed")
               if f not in show]
    missing += [f"feed > {f}" for f in ("audio_base_url", "chapters_base_url") if f not in show.get("feed", {})]
    if missing:  # checked now: some are only used at the end, after every line is paid for
        raise ValueError(f"{args.show.name} is missing: {', '.join(missing)}.")
    for host, voice in show["hosts"].items():
        if voice not in VOICES:
            raise ValueError(f"'{voice}' ({host} in {args.show.name}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
    meta, items = parse_script(args.script)
    intro = [{"kind": "line", "cached": True, **line} for line in show["intro"]]
    outro = [{"kind": "line", "cached": True, **line} for line in show["outro"]]
    # The intro and outro are the same every week, so each gets a chapter of its own and its audio is reused.
    # The first chapter starts at 0:00, before the chime, because podcast apps expect that.
    sequence = ([{"kind": "chapter", "title": show["intro_chapter"]}, {"kind": "chime"}, *intro, *items,
                 {"kind": "chapter", "title": show["outro_chapter"]}, *outro, {"kind": "chime"}])
    for item in sequence:
        if item["kind"] == "line":
            if item["speaker"] not in show["hosts"]:
                raise ValueError(f"{item['speaker']} is not in {args.show.name}. Host names in the script and show file must match exactly, in CAPITALS.")
            check_tags(item["text"])

    # 1. Show notes first: if the LLM fails, no Timbre characters have been spent yet.
    args.out.mkdir(parents=True, exist_ok=True)
    usage = {"calls": 0, "tokens": 0}
    notes_path = args.out / "notes.json"
    if args.notes:
        notes = json.loads(args.notes.read_text(encoding="utf-8"))
    elif notes_path.exists():
        notes = json.loads(notes_path.read_text(encoding="utf-8"))
    else:
        TimbreClient()  # if GNANI_API_KEY is missing, say so first: every step needs it
        llm_key = llm_api_key()
        missing = [k for k in ("LLM_BASE_URL", "LLM_MODEL") if not os.getenv(k, "").strip()] + ([] if llm_key else ["LLM_API_KEY"])
        if missing:
            raise ValueError(f"Set {', '.join(missing)} in your .env file, or pass --notes to reuse saved show notes.")
        from openai import OpenAI  # any OpenAI-compatible endpoint serving Evon

        llm = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=llm_key)
        notes = write_notes(llm, meta, items, show["language"], usage)
    notes_path.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  notes   {notes['summary'][:70]}")

    # 2. Voice every line and lay out the episode with chapter times.
    client = TimbreClient()
    cache_dir = args.out.parent / "show_clips"  # intro and outro audio, shared by every episode
    samples: list[float] = []
    chapters: list[dict] = []
    billable, previous, any_line = 0, None, False

    def gap(ms: int) -> None:
        samples.extend([0.0] * int(RATE * ms / 1000))

    for item in sequence:
        if item["kind"] == "chime":
            if not any_line:  # opening chime, then a beat before the first voice
                samples.extend(make_chime())
                gap(GAP_MS["chime"])
            else:  # closing chime after the last line
                gap(GAP_MS["chime"])
                samples.extend(make_chime())
            previous = "chime"
            continue
        if item["kind"] == "chapter":
            if previous == "line":
                gap(GAP_MS["chapter"])
            chapters.append({"title": item["title"], "start": round(len(samples) / RATE, 2)})
            print(f"  {len(samples) / RATE:>6.1f}s -- {item['title']}")
            previous = "chapter"
            continue
        if previous == "line":
            gap(GAP_MS["line"])
        voice, text = show["hosts"][item["speaker"]], item["text"]
        cached = None
        if item.get("cached"):
            key = f"{MODEL}|{voice}|{show['language']}|{RATE}|{text}|{bool(os.getenv('TIMBRE_DRY_RUN'))}"
            cached = cache_dir / f"{hashlib.sha1(key.encode()).hexdigest()[:16]}.wav"
        if cached and cached.exists():
            audio, note = cached.read_bytes(), "reused, 0 characters"
        else:
            audio = client.synthesize(text, voice=voice, model=MODEL, language=show["language"],
                                      audio_config=AUDIO, output_file=cached)
            billable += len(text)
            note = f"{len(text)} characters"
        clip = to_floats(audio)
        print(f"  {len(samples) / RATE:>6.1f}s {item['speaker']:<7} {len(clip) / RATE:>4.1f}s  {text[:40]}  ({note})")
        samples.extend(clip)
        previous, any_line = "line", True

    total = len(samples) / RATE
    for i, chapter in enumerate(chapters):
        chapter["end"] = chapters[i + 1]["start"] if i + 1 < len(chapters) else round(total, 2)

    # 3. Loudness, then the files a podcast host needs.
    print(f"  Measuring loudness of {total:.0f} s of audio...")
    samples, before, after, limited = normalise(samples, args.lufs)
    stem = args.script.stem
    with wave.open(str(args.out / f"{stem}.wav"), "wb") as w:  # the mastered WAV, for your archive or editor
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(to_pcm16(samples))
    mp3 = args.out / f"{stem}.mp3"
    write_mp3(mp3, samples, meta, show, notes, chapters)

    chapters_file = args.out / f"{stem}.chapters.json"  # Podcasting 2.0 chapters, linked from the RSS item
    chapters_json = {"version": "1.2.0", "chapters": [{"startTime": c["start"], "title": c["title"]} for c in chapters]}
    chapters_file.write_text(json.dumps(chapters_json, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.out / "show_notes.md").write_text(
        f"# {meta['title']}\n\n{notes['description']}\n\n## Chapters\n\n"
        + "".join(f"- {clock(c['start'])} {c['title']}\n" for c in chapters),
        encoding="utf-8",
    )
    (args.out / "rss_item.xml").write_text(rss_item(meta, show, notes, mp3, chapters_file, total), encoding="utf-8")

    print(f"  Loudness {before:.1f} -> {after:.1f} LUFS (target {args.lufs:g}), "
          f"{limited} samples softened at the {PEAK_CEILING_DB:g} dBFS ceiling")
    if usage["calls"]:
        print(f"  Evon: {usage['calls']} call(s), {usage['tokens']} tokens")
    print(f"Saved {mp3.name} ({clock(total)}, {len(chapters)} chapters), {chapters_file.name}, show_notes.md "
          f"and rss_item.xml to {args.out}. Billable characters: {billable}")


if __name__ == "__main__":
    run(main)
```

</details>
