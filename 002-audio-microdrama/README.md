# Build your own audio microdramas

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a short drama script into a finished audio episode that ends on a cliffhanger, plus a separate audio file for every line and a timing sheet for your editor.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is all of episode 3 (45 seconds), made from the script in [episode_03.txt](episode_03.txt).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). English works too. See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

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
11. [Next steps](#next-steps)

## What this does, in plain words

A **microdrama** is a short audio serial: a few minutes per episode, a recap at the start, and a cliffhanger at the end so listeners want the next one.

**You give it two small text files:**

| File | What's in it | Example |
|---|---|---|
| **The episode script** | Every line of dialogue, each starting with who speaks. A few **marker lines** say where the recap, each scene and the cliffhanger begin. | `PRIYA: अर्जुन, धीरे बोलो।` |
| **The cast list** | Which voice plays which character. | PRIYA is played by the voice **Lakshmi** |

It sends each line to Gnani's text-to-speech service (called **Timbre 3**), gets back the spoken audio, and **gives you three things:**

| You get | What it is |
|---|---|
| **The full episode** | One audio file you can play, with all lines and pauses in order. |
| **A stem for every line** | A *stem* is one line of dialogue saved as its own audio file. An editor can add music and sound effects around the stems without making any voice again. |
| **A cue sheet** (`cues.csv`) | A small table that says when each line starts and ends in the episode, in seconds. It opens in Excel or Google Sheets. |

You can also put small **audio tags** in the script, like `<whispers>` or `<sniffles>`, and the voice will whisper or sniffle at that point.

## Why is the sample in Hindi?

**Why Hindi?** Short audio serials are a popular format with Hindi-speaking listeners, and Timbre 3 is built for Indian languages. So the sample is a small Hindi mystery, *हवेली का राज़* ("The Secret of the Mansion"), written the way such a show would be. It also shows off the Hindi voices and the audio tags (whispers, sniffles, a nervous giggle).

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("Arjun, dheere bolo") can be read in more than one way, so the voice may guess wrong.

**What you can write, and what to expect:**

| What you write | Example | Set `language` in [cast.json](cast.json) to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `PRIYA: अर्जुन, धीरे बोलो।` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested. |
| **English** | `PRIYA: Arjun, speak softly.` | `en-IN` (Indian English) | Works. The sample has only been tested in Hindi, so listen to a short test first ([how](#try-a-two-line-test-first)). |
| **Hindi, typed in English letters** ("Hinglish" typing) | `PRIYA: Arjun, dheere bolo.` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the line in Hindi script instead (tip below). |
| **Hindi with a few English words** | `ARJUN: मेरा फ़ोन कहाँ है?` | `hi-IN` | Write the English word in Hindi script too (फ़ोन, not "phone") so the whole line is read in one smooth voice. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `dheere` in English letters and it turns into `धीरे` as you go. Paste the result into your script.

Other Indian languages, such as Tamil (`ta-IN`), Bengali (`bn-IN`) or Marathi (`mr-IN`), are written the same way: in that language's own script, with the matching code in `language`. These have not been tested with this cookbook either, so try a short test first.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_episode.py](make_episode.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [episode_03.txt](episode_03.txt) | **The episode script.** A short Hindi mystery about a letter found in an old mansion. | Only to make your own episode ([how](#write-your-own-episode)) |
| [cast.json](cast.json) | **The cast list:** which voice plays which character, the language, and the target episode length. | Only to change voices or language ([how](#change-the-voices-the-language-and-the-target-length)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the finished episode sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. Your episode, stems and cue sheet are saved here. | No |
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

- **Windows:** open this folder (`002-audio-microdrama`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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
python dry_run.py make_episode.py --out out/test_episode
```

**Mac:**

```bash
python3 dry_run.py make_episode.py --out out/test_episode
```

**You should see** each line with the second it starts at, then a summary:

```text
     0.0s NARRATOR  पिछले एपिसोड में, अर्जुन और प्रिया को हवेली क
     8.1s PRIYA     <whispers> अर्जुन, धीरे बोलो। मामाजी अभी जाग
  ...
    38.4s MAMAJI    <slow> वो चिट्ठी मुझे दे दो, अर्जुन। <pauses>

हवेली का राज़, एपिसोड 3: 0.8 min, 9 lines, 485 characters
[dry run] 9 request(s), 485 characters
```

The files in `out/test_episode` are just beeps, because nothing was really sent. That's expected. The timings are close to a real run but not exact.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python make_episode.py
```

**Mac:**

```bash
python3 make_episode.py
```

This takes about a minute. **You should see** one line per line of dialogue as it's spoken, with the second it starts at in the episode, then a summary:

```text
     0.0s NARRATOR  पिछले एपिसोड में, अर्जुन और प्रिया को हवेली क
     6.1s PRIYA     <whispers> अर्जुन, धीरे बोलो। मामाजी अभी जाग
  ...
हवेली का राज़, एपिसोड 3: 0.7 min, 9 lines, 485 characters
```

### Step 6: Listen to your result

Open the `out` folder inside this folder, then the `episode_03` folder. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **episode.wav** | The full episode. | Double-click to play. It should sound like [sample.mp3](sample.mp3). |
| **stems** (folder) | One file per line, numbered in order, like `001_NARRATOR.wav` and `002_PRIYA.wav`. | Give these to an editor who wants to add music or sound effects. If you shorten the script and run again into the same folder, clips that no longer belong are deleted, so this folder always matches `cues.csv`. Files you add under other names stay. |
| **cues.csv** | The cue sheet: one row per line. | Double-click to open in Excel, or upload it to Google Sheets. |

**Running again into the same folder replaces `episode.wav`, the stems and `cues.csv`.** If you have edited one of them, save it under another name first, or use another `--out` folder.

A row of `cues.csv` looks like this:

| cue | section | scene_note | speaker | start | end | stem | text |
|---|---|---|---|---|---|---|---|
| 2 | SCENE | रात, हवेली का आँगन | PRIYA | 6.06 | 8.98 | 002_PRIYA.wav | `<whispers>` अर्जुन... |

- **start** and **end** are seconds from the beginning of `episode.wav`.
- **scene_note** is the scene description from the script, so the editor knows where each line happens.

> If the Hindi text in `cues.csv` looks like strange symbols in Excel, open the file in Notepad or Google Sheets instead. The file itself is fine.

## Make it your own

### Write your own episode

Open [episode_03.txt](episode_03.txt) in any text editor (Notepad, TextEdit, VS Code) and replace the text with your own.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The rules for every line

| Kind of line | How to write it | Example | Spoken? |
|---|---|---|---|
| **Dialogue** | Speaker's name in CAPITALS, a colon, then the words. One line of dialogue per line. | `PRIYA: अर्जुन, धीरे बोलो।` | **Yes** |
| **Title** | `TITLE:` then the episode name. | `TITLE: हवेली का राज़, एपिसोड 3` | No. Printed at the end of the run. |
| **Marker** | `RECAP`, `SCENE: note` or `CLIFFHANGER` on a line of its own. [Explained below.](#marker-lines-split-the-episode-into-parts) | `SCENE: रात, हवेली का आँगन` | No. Adds a pause. |
| **Note to yourself** | Start the line with `#`. | `# Arjun sounds scared here` | No. Ignored. |
| **Blank line** | Leave it empty. | | No. Ignored. |

**Speaker names:** use CAPITALS, numbers and `_` only, with no spaces (`MAMAJI` or `MAMA_JI`, not `Mama Ji`), and put the colon straight after the name with no space before it. Every speaker must also be listed in [cast.json](cast.json).

#### Marker lines split the episode into parts

Markers are like chapter headings for the listener's ear. They are **never spoken**. Each one adds a pause, so the listener can hear that the story has moved on. All three are optional.

| Marker | What it means | Pause before it | Where it usually goes |
|---|---|---|---|
| `RECAP` | The "previously on..." part starts here. | 1.5 seconds (none if it's the very first line) | At the top, before the narrator's recap |
| `SCENE: note` | A new scene starts here. The **note** after the colon describes the place or time, for example `रात, हवेली का आँगन` ("night, the mansion courtyard"). The note is not spoken. It goes into the cue sheet for your editor. | 1.5 seconds | Before each new place or moment |
| `CLIFFHANGER` | The final, tense moment starts here. | 1.2 seconds | Just before the last line or two |

Some smaller pauses are added automatically, with no marker needed:

- **0.45 seconds** between two lines of dialogue.
- **2.5 seconds of silence** at the very end of every episode.

All pauses are added on your computer.

#### Example: what the sample script sounds like

Here is the whole sample script, with what the listener hears on each line. The left side is exactly what's in [episode_03.txt](episode_03.txt). The right side (after `->`) is an explanation and is **not** part of the file.

```text
TITLE: हवेली का राज़, एपिसोड 3          -> not spoken; printed at the end
RECAP                                   -> recap starts (first line, so no pause)
NARRATOR: पिछले एपिसोड में, ...            -> narrator speaks the recap
SCENE: रात, हवेली का आँगन                 -> 1.5 s silence; note goes to the cue sheet
PRIYA: <whispers> अर्जुन, धीरे बोलो। ...    -> Priya whispers
ARJUN: <whispers> इस चिट्ठी पर ...          -> 0.45 s pause, then Arjun whispers
PRIYA: <sniffles> इसमें माँ का नाम ...       -> 0.45 s pause, then Priya
ARJUN: <sigh> यही तो समझ नहीं आ रहा।      -> 0.45 s pause, then Arjun
SCENE: सीढ़ियों पर कदमों की आहट            -> 1.5 s silence; new scene ("footsteps on the stairs")
MAMAJI: इतनी रात को यहाँ ...               -> Mamaji speaks
ARJUN: क... कुछ नहीं मामाजी, ...          -> 0.45 s pause, then Arjun
MAMAJI: <giggle> पानी? ...                -> 0.45 s pause, then Mamaji
CLIFFHANGER                             -> 1.2 s silence
MAMAJI: <slow> वो चिट्ठी मुझे दे दो, ...     -> Mamaji's final line
                                        -> 2.5 s silence, episode ends
```

#### A blank template to start from

Copy this into a new file, then replace each part. This one is in English, so set `"language": "en-IN"` in [cast.json](cast.json) and list these speaker names there (see [Change the voices](#change-the-voices-the-language-and-the-target-length)).

```text
TITLE: The Lighthouse, Episode 1
# Recap: what happened last time
RECAP
NARRATOR: Last time, Meera found a key hidden under the lighthouse steps.

# Scene 1
SCENE: evening, the lighthouse door
MEERA: <whispers> It fits. Kabir, it actually fits.
KABIR: <exhales> Then open it. Slowly.

# Scene 2
SCENE: inside, the dark stairway
MEERA: <coughs> It smells like nobody has been here in years.
KABIR: Someone has. Look, fresh footprints.

# The final moment
CLIFFHANGER
STRANGER: <slow> You shouldn't have come back, Meera.
```

The `#` lines are notes to yourself. Delete them or keep them, they're never spoken.

#### Run your own script

To keep the sample and use a new file instead, save your script as, say, `episode_04.txt` in this folder and run:

**Windows:**

```powershell
python make_episode.py --script episode_04.txt --out out/episode_04
```

**Mac:**

```bash
python3 make_episode.py --script episode_04.txt --out out/episode_04
```

Your episode is saved in `out/episode_04`.

To test your script first, put `dry_run.py` before `make_episode.py`, the same way as in [Step 4](#step-4-do-a-test-run):

**Windows:**

```powershell
python dry_run.py make_episode.py --script episode_04.txt --out out/test_episode_04
```

**Mac:**

```bash
python3 dry_run.py make_episode.py --script episode_04.txt --out out/test_episode_04
```

#### Try a two-line test first

Before a full episode in a new language or with new voices, make a tiny script with just two lines, run it for real, and listen. If it sounds right, write the rest.

### Change the voices, the language and the target length

Open [cast.json](cast.json):

```json
{
  "language": "hi-IN",
  "target_minutes": [0.5, 6],
  "voices": {
    "NARRATOR": "Vasudha",
    "ARJUN": "Shubham",
    "PRIYA": "Lakshmi",
    "MAMAJI": "Prakash"
  }
}
```

| Setting | What it means | How to change it |
|---|---|---|
| `language` | The language your script is written in. `hi-IN` means Hindi. | Use `en-IN` for English, or another code such as `ta-IN` (Tamil). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| `target_minutes` | The shortest and longest you want an episode to be, in minutes. If an episode falls outside it, the program still saves it but prints a note. | Change the two numbers, or delete the line if you don't need it. |
| `voices` (left side) | The speaker names. They must match the script **exactly**, in CAPITALS. | Add one line per character. |
| `voices` (right side) | The Timbre 3 voice for that character. | Use one of the 13 voices in the [voice list](#the-13-voices) below. Spelling and capital letters matter. |

For the English template above, `voices` would list `NARRATOR`, `MEERA`, `KABIR` and `STRANGER`. Keep the commas between lines and the quotes around every name, exactly as in the example.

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

Put a tag in angle brackets where the voice should change: `PRIYA: <whispers> अर्जुन, धीरे बोलो।`. The effect lasts until the next tag or the end of the line.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is sent**.

### Audio tag tips for microdramas

- **Breath tags** (`<sigh>`, `<sniffles>`, `<coughs>`) make dialogue feel overheard. They work best at the start of a line.
- **To make a character sound caught out,** write the stammer into the line itself ("क... कुछ नहीं") and add a `<sigh>` or `<coughs>` before it. Use it once per scene.
- **End on `<pauses>`** inside the last line (it adds roughly half a second), then let the program's 2.5 second silence at the end do the rest. Silence is what makes listeners tap "next episode".
- **Keep the recap narrator untagged and steady** so the drama starts when the scene does.

### Save as MP3

The program saves WAV files. To make an MP3, install the free tool [ffmpeg](https://ffmpeg.org/download.html), then run (the same command on Windows and Mac):

```bash
ffmpeg -i out/episode_03/episode.wav -b:a 128k out/episode_03/episode.mp3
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
| `Error: Unknown audio tag(s) ['wisper']` | A tag in your script is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: PRIYA is not in cast.json` | A speaker in the script is missing from the cast list. | Add them to [cast.json](cast.json), with the same spelling in CAPITALS. |
| `Error: Cannot read line (speaker names must be in CAPITALS, like ARJUN:)` | A line in the script is not dialogue, a marker, a title or a note. Common causes: a lowercase name (`Priya:`), a space in the name (`MAMA JI:`), a space before the colon (`PRIYA :`), or a lowercase marker (`scene:`). | See [the rules for every line](#the-rules-for-every-line). Put `#` in front if it's a note. |
| `'Lakshmi ' is not a voice this cookbook uses` | A voice name in [cast.json](cast.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `The script has no lines.` | The script has markers but no dialogue lines. | Add at least one `SPEAKER: ...` line. |
| `Note: outside the target length of 0.5 to 6 minutes.` | Not an error. The episode was saved, but it is shorter or longer than `target_minutes` in [cast.json](cast.json). | Change the script, or change `target_minutes`. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice sounds wrong or reads Hindi words like English | The script is Hindi typed in English letters, or `language` doesn't match the script. | Write Hindi in Hindi script and check `language` in [cast.json](cast.json). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  A[episode_03.txt<br/>the script] --> C[Check every line]
  B[cast.json<br/>the voices] --> C
  C --> D[Send each line<br/>to Timbre 3]
  D --> E[stems/<br/>one file per line]
  D --> F[Join the lines with pauses<br/>and keep a clock]
  F --> G[episode.wav]
  F --> H[cues.csv]
```

Reading it left to right:

1. **The script and the cast list** are the two files you give it.
2. **Check every line.** Before anything is sent, the program makes sure every speaker has a voice and every tag is on the allowed list. If anything is wrong, it stops here and tells you what to fix.
3. **Send each line to Timbre 3.** Each line of dialogue goes to Gnani's service on its own, with that character's voice, and comes back as a short audio clip.
4. **stems/** Each clip is saved straight away as its own numbered file.
5. **Join the lines with pauses and keep a clock.** The clips are joined in order, with short pauses between lines and longer ones between parts. The program counts the seconds as it goes, so it knows where every line starts and ends.
6. **episode.wav** is the whole episode, with 2.5 seconds of silence at the end.
7. **cues.csv** is the timing sheet built from that clock, one row per line.

## For developers: how the code works

Everything is in one file, [make_episode.py](make_episode.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. (REST means one request in, one finished audio file back.) It retries empty audio and fixes the WAV header. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the line, runs `make_episode.py` unchanged, logs every request to `out/dry_run_requests.json` and prints the char_count character count. |
| `AUDIO`, `GAP_MS` | The output format (44.1 kHz WAV) and the length of each kind of pause, in milliseconds. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that runs before anything is sent. |
| `read_wav()`, `silence()`, `seconds()`, `write_wav()` | Small helpers to read a clip, make silence, measure length and save a WAV. |
| `parse_script()` | Reads the title, section markers and `SPEAKER:` lines from the script file. |
| `remove_old_stems()` | Deletes this program's own clips from an earlier, longer script. |
| `main()` | Validates everything, then renders each line, saves stems, builds the timeline and writes `episode.wav` and `cues.csv`. |

### Step 1: Cast the episode

```json cast.json
{
  "language": "hi-IN",
  "target_minutes": [0.5, 6],
  "voices": {
    "NARRATOR": "Vasudha",
    "ARJUN": "Shubham",
    "PRIYA": "Lakshmi",
    "MAMAJI": "Prakash"
  }
}
```

Set `target_minutes` to your format. The script warns when an episode falls outside it.

### Step 2: Validate the script

Every speaker must be in the cast and every tag must be in the supported list. Unknown tags are stripped by the API without an error, so the script stops before the first request if it finds one.

### Step 3: Render each line and save a stem

Every request names the Timbre 3 model, set once as `MODEL` at the top of the script.

```python
audio = client.synthesize(
    item["text"],
    voice=cast["voices"][item["speaker"]],
    model=MODEL,
    language=cast["language"],
    audio_config=AUDIO,
)
...
stem = args.out / "stems" / f"{len(cues) + 1:03d}_{item['speaker']}.wav"
write_wav(stem, params, frames)  # separate stems let an editor add music and SFX
```

### Step 4: Build the timeline and the cue sheet

The script tracks a running clock as it joins lines and section gaps, and writes one row per line.

```text cues.csv
cue,section,scene_note,speaker,start,end,stem,text
2,SCENE,"रात, हवेली का आँगन",PRIYA,6.06,8.98,002_PRIYA.wav,<whispers> अर्जुन...
```

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--script` | `episode_03.txt` | The episode script |
| `--cast` | `cast.json` | The cast list |
| `--out` | `out/episode_03` | The folder to save `episode.wav`, `cues.csv` and `stems/` in |

Defaults are found next to the script, so it runs from any folder.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14.

## Next steps

Other Timbre cookbooks that build on this one:

- **Audiobooks from public-domain literature**, for long-form narration
- **Game localisation pipeline**, to take the same cast into more languages
- **Podcast production pipeline**, for a two-host show with chapters, -16 LUFS loudness and an RSS item

<details>
<summary><strong>Full script</strong> (the whole of make_episode.py, for reading on the web)</summary>

```python make_episode.py
"""Turn a microdrama episode script into a finished episode, line stems and a cue sheet.

Usage:
    python3 make_episode.py --script episode_03.txt --cast cast.json --out out/episode_03
"""

from __future__ import annotations

import argparse
import csv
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

AUDIO = AudioConfig(sample_rate=44100)
GAP_MS = {"line": 450, "section": 1500, "before_cliffhanger": 1200, "tail": 2500}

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


def read_wav(data: bytes):
    with wave.open(io.BytesIO(data)) as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    if not frames and len(data) > 44:  # some streamed WAVs carry a zero data size
        frames = data[44:]
    return params, frames


def silence(params, ms: int) -> bytes:
    return b"\x00" * int(params.framerate * ms / 1000) * params.sampwidth * params.nchannels


def seconds(params, frames: bytes) -> float:
    return len(frames) / (params.framerate * params.sampwidth * params.nchannels)


def write_wav(path: Path, params, frames: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(params.framerate)
        w.writeframes(frames)


SECTIONS = {"RECAP", "SCENE", "CLIFFHANGER"}
LINE_RE = re.compile(r"^([A-Z][A-Z0-9_]*):\s*(.+)$")


def parse_script(path: Path) -> tuple[str, list[dict]]:
    """Read TITLE:, section markers (RECAP, SCENE: note, CLIFFHANGER) and SPEAKER: lines."""
    title, section, note, lines = "Untitled", "SCENE", "", []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        head, _, rest = line.partition(":")
        if head == "TITLE":
            title = rest.strip()
        elif head in SECTIONS:
            section, note = head, rest.strip()
            lines.append({"kind": "section", "section": section, "note": note})
        elif match := LINE_RE.match(line):
            lines.append(
                {"kind": "line", "section": section, "note": note,
                 "speaker": match.group(1), "text": match.group(2)}
            )
        else:
            raise ValueError(f"Cannot read line (speaker names must be in CAPITALS, like ARJUN:): {line[:60]!r}")
    return title, lines


def remove_old_stems(out: Path, cast: dict, new: set[str]) -> None:
    """Delete line clips left by a longer or older script, so stems/ matches cues.csv.

    Only names this program gives its own clips are touched: those listed in the last cues.csv, or a number and a cast name."""
    ours = set()
    if (out / "cues.csv").exists():
        with open(out / "cues.csv", newline="", encoding="utf-8-sig", errors="replace") as f:
            ours = {row.get("stem") for row in csv.DictReader(f)}
    for path in (out / "stems").glob("*.wav"):
        number, _, speaker = path.stem.partition("_")
        made_here = path.name in ours or (re.fullmatch(r"\d{3,}", number) and speaker in cast["voices"])
        if made_here and path.name not in new:
            path.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--script", type=Path, default=HERE / "episode_03.txt")
    parser.add_argument("--cast", type=Path, default=HERE / "cast.json")
    parser.add_argument("--out", type=Path, default=HERE / "out/episode_03")
    args = parser.parse_args()

    cast = json.loads(args.cast.read_text(encoding="utf-8"))
    title, items = parse_script(args.script)
    for speaker, voice in cast["voices"].items():
        if voice not in VOICES:  # otherwise a typo only shows up at that speaker's first line, after earlier lines are sent
            raise ValueError(f"'{voice}' ({speaker} in {args.cast.name}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
    for item in items:
        if item["kind"] == "line":
            if item["speaker"] not in cast["voices"]:
                raise ValueError(f"{item['speaker']} is not in {args.cast.name}. Speaker names in the script and cast file must match exactly, in CAPITALS.")
            check_tags(item["text"])

    client = TimbreClient()
    params, timeline, cues, char_count = None, [], [], 0
    cursor = 0.0  # seconds from the start of the episode

    def add_silence(ms: int) -> None:
        nonlocal cursor
        if params:
            timeline.append(silence(params, ms))
            cursor += ms / 1000

    for i, item in enumerate(items):
        if item["kind"] == "section":
            if timeline:
                gap = "before_cliffhanger" if item["section"] == "CLIFFHANGER" else "section"
                add_silence(GAP_MS[gap])
            continue
        audio = client.synthesize(
            item["text"],
            voice=cast["voices"][item["speaker"]],
            model=MODEL,
            language=cast["language"],
            audio_config=AUDIO,
        )
        char_count += len(item["text"])
        p, frames = read_wav(audio)
        if params is None:
            params = p
        elif timeline and items[i - 1]["kind"] == "line":
            add_silence(GAP_MS["line"])

        stem = args.out / "stems" / f"{len(cues) + 1:03d}_{item['speaker']}.wav"
        write_wav(stem, params, frames)  # separate stems let an editor add music and SFX
        length = seconds(params, frames)
        cues.append({
            "cue": len(cues) + 1, "section": item["section"], "scene_note": item["note"],
            "speaker": item["speaker"], "start": round(cursor, 2),
            "end": round(cursor + length, 2), "stem": stem.name, "text": item["text"],
        })
        timeline.append(frames)
        cursor += length
        print(f"  {cues[-1]['start']:>6.1f}s {item['speaker']:<9} {item['text'][:45]}")

    if params is None:
        raise SystemExit("The script has no lines.")
    add_silence(GAP_MS["tail"])  # hold the silence after the cliffhanger
    write_wav(args.out / "episode.wav", params, b"".join(timeline))

    remove_old_stems(args.out, cast, {cue["stem"] for cue in cues})
    with open(args.out / "cues.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(cues[0]))
        writer.writeheader()
        writer.writerows(cues)

    minutes = cursor / 60
    target = cast.get("target_minutes")
    print(f"\n{title}: {minutes:.1f} min, {len(cues)} lines, {char_count} characters")
    if target and not target[0] <= minutes <= target[1]:
        print(f"Note: outside the target length of {target[0]} to {target[1]} minutes.")


if __name__ == "__main__":
    run(main)
```

</details>
