# Add Hindi audio description to a video

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Add audio description to a video for blind and low-vision viewers. You write what is on screen, and Timbre 3, Gnani's text-to-speech service, speaks it in Hindi in the gaps between the dialogue.

> **See and hear the result first:** open [sample_described.mp4](sample_described.mp4) in your usual video player. It is a 47-second drawn film about a girl, Meera, her grandmother and an old box, with four descriptions in a man's voice. Try it once with your eyes closed. Then compare it with the film before, [sample_video.mp4](sample_video.mp4). [sample.mp3](sample.mp3) is the described sound without the picture.

![A drawing from the sample film: two hands open an old box, and inside is a blue paper boat](scenes/3_boat_in_box.png)

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | ffmpeg, a free video tool ([how to install it](#4-ffmpeg)) |

> **You write the descriptions.** No Gnani service looks at the picture. The program listens for the dialogue, tells you where the gaps are, and speaks what you wrote.

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [How a description is fitted into a gap](#how-a-description-is-fitted-into-a-gap)
3. [Which languages does this work with?](#which-languages-does-this-work-with)
4. [What's in this folder](#whats-in-this-folder)
5. [Before you start (one time only)](#before-you-start-one-time-only)
6. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
7. [Run it, step by step](#run-it-step-by-step)
8. [Make it your own](#make-it-your-own)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Before you publish](#before-you-publish)
13. [Next steps](#next-steps)
14. [Common questions](#common-questions)

## What this does, in plain words

**Audio description** is an extra voice that says what is on the screen: who comes in, what they hold, where they look. A viewer who can't see the picture can then follow the story.

The sample is made for *Suno Cinema* (सुनो means "listen"), a made-up film club in Nagpur with blind and low-vision members. In its film, Meera asks who made the paper boat. Her grandmother answers only "उन्होंने बनाई थी" ("He made it") and shows a photo on the wall. Without the picture, you can't know who "he" is. The description says it: "दादी दीवार पर टँगी दादाजी की तस्वीर दिखाती हैं।" ("Grandmother shows Grandfather's photo on the wall.")

**You give it two files:**

| File | What's in it | Example from the sample |
|---|---|---|
| [sample_video.mp4](sample_video.mp4) | The video | A film with five lines of dialogue, and rain all the way through |
| [descriptions.txt](descriptions.txt) | What to say, and when | `0:14.5   मीरा डिब्बा खोलती है। अंदर नीले काग़ज़ की एक नाव रखी है।` ("Meera opens the box. Inside is a blue paper boat.") |

**What happens to it:**

| Step | What happens | Who does it |
|---|---|---|
| 1 | It finds when people speak | **Prisma**, Gnani's speech-to-text service |
| 2 | It lists the gaps between the dialogue | Your computer |
| 3 | You watch the video and write a description for the gaps that need one | You |
| 4 | It speaks each description | **Timbre 3**, Gnani's text-to-speech service |
| 5 | It finds a place for each one, lowers the original sound under it, and saves a new video | Your computer |

**You get:**

| You get | What it is |
|---|---|
| `described.mp4` | Your video with the descriptions in its sound. The picture is not changed. Built-in subtitles and extra sound tracks are left out. |
| `report.csv` | Every description, where it was placed, and why any were left out |
| `gaps.txt` | The list of gaps, and about how many characters fit in each |

## How a description is fitted into a gap

**A description is never placed over dialogue the program knows about.** For each one, it tries these in order:

1. Start at the time you wrote.
2. Start up to 2 seconds earlier or later, if that makes it fit.
3. Speak it at the fast speed (1.2 times), and try again.
4. **Leave it out, and tell you.** You see `NOT ADDED`, the reason and what to change.

| What can happen | What the program does | The message |
|---|---|---|
| The description is too long | Leaves it out | `it takes about 6.4s even at the fast speed, and the gap has 3.4s. Shorten it to about 50 characters` |
| Someone is speaking at that time | Leaves it out | `someone is speaking. The nearest gap is 0:14.3 to 0:19.8` |
| The gap at that time is shorter than 1 second | Leaves it out | `the gap here is only 0.7s long. The nearest gap is 0:33.3 to 0:41.4` |
| Two descriptions want the same gap | The earlier one goes in. The second moves if there is room, or is left out | `the description at 0:06.0 is already in this gap. Shorten or join the two` |
| It starts too close to the next line of dialogue, or to the end | Leaves it out | `it starts too late in the gap to finish before the gap ends. Write its time as 0:25.0 or earlier`, or `only 0.5s are left in this gap. Write an earlier time` |
| No description fits anywhere | Makes no video | `None of the 3 description(s) fits in a gap, so no video was made.` |
| The video has no sound | Counts the whole video as one gap. Prisma is not asked | `This video has no sound, so the whole video is one gap.` |

**Why not just look for silence?** Films are rarely silent. The sample has rain from start to end. Prisma listens for words, so rain doesn't count as dialogue.

**Prisma can miss a quiet or unclear line.** Compare `dialogue.srt` (the list of when people speak, made by your first run) with your video before you publish ([how](#correct-the-dialogue-times)). A song with words may count as dialogue.

## Which languages does this work with?

Timbre 3 speaks the words in your file, and nothing is translated. This audio description cookbook was tested in Hindi only.

| Add this to the `add` command | What it is for | What to expect |
|---|---|---|
| Nothing (`hi-IN` is already set) | Hindi dialogue and Hindi descriptions | **Recommended.** This is what the sample uses. |
| `--language en-IN` or another code | The language of your descriptions | **Not tested** |
| `--dialogue-language ta-IN` or another code | The language people speak in the video. Use it with `gaps` too. For a mix of languages, write `hi-IN,en-IN`. | **Not tested** |

**Write Hindi in Hindi script.** The voice reads exactly what you write, and Hindi in English letters can be read in more than one way.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `naav` in English letters and it turns into `नाव` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [add_audio_description.py](add_audio_description.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [descriptions.txt](descriptions.txt) | **The descriptions** for the sample film, and their times. | **Yes**, to use your own ([how](#describe-your-own-video)) |
| [sample_video.mp4](sample_video.mp4) | The sample film, before. It was drawn for this cookbook. The people in it are Timbre 3 voices. | No |
| [sample_described.mp4](sample_described.mp4), [sample.mp3](sample.mp3) | The result: the film with descriptions, and its sound alone. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [make_sample_video.py](make_sample_video.py), [sample_video.json](sample_video.json), [scenes/](scenes) | How the sample film was made: a small program, its dialogue, and six drawings. | No |
| [sample_prisma.json](sample_prisma.json) | What Prisma heard in the sample film. The tester uses it. | No |
| [check_fitting.py](check_fitting.py) | Checks for the difficult cases, for developers. | No |
| `out/` | Appears after your first run. Your videos and lists are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, ffmpeg, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need Python, an API key, a terminal and ffmpeg. If you have already done this for another cookbook, go straight to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **Steps 1 to 4 work without a real key**, so you can try the test run first.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands. On Windows it is called **PowerShell**; on a Mac it is called **Terminal**.

- **Windows:** open this folder (`092-audio-description`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. ffmpeg

**ffmpeg** is a free tool that reads and writes video files. The program uses it to take the sound out of your video and put the new sound in.

**Windows:** in the terminal, run:

```powershell
winget install Gyan.FFmpeg
```

**Mac:** first install Homebrew, a free installer for Mac tools, by following the one-line instructions at [brew.sh](https://brew.sh). Then run:

```bash
brew install ffmpeg
```

**Then close the terminal and open a new one in this folder**, so it can find ffmpeg. Check it works (the same command on Windows and Mac):

```bash
ffmpeg -version
```

**You should see** a first line starting with `ffmpeg version`.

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

This creates a folder called `.venv` that keeps this program's add-ons (ready-made Python code it uses, listed in [requirements.txt](requirements.txt)) separate from the rest of your computer.

**1a. Create the space** (only once; it prints nothing when it works):

**Windows:**

```powershell
python -m venv .venv
```

**Mac:**

```bash
python3 -m venv .venv
```

**1b. Switch it on** (this is called "activating" it):

**Windows:** PowerShell blocks this command by default, so first run **one** of these two. If you are not sure, use Option A. If you already ran Option B before, go straight to the command that switches it on.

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

**You should see** a line starting with `Successfully installed`. A `[notice] A new release of pip is available` line after it is safe to ignore.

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

**3c. Paste your key** right after the `=` sign. The file already has a line `GNANI_API_KEY=`; when you're done it looks like this (with your real key):

```text
GNANI_API_KEY=vach_abc123yourkeyhere
```

No quotes and no spaces. No key yet? Leave it empty for now and add it before Step 5. **Save the file and close the editor**, then go back to the terminal.

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Do a test run

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent to Gnani.** There are two commands. The first lists the gaps:

**Windows:**

```powershell
python dry_run.py add_audio_description.py gaps --out out/test
```

**Mac:**

```bash
python3 dry_run.py add_audio_description.py gaps --out out/test
```

**You should see:**

```text
  Prisma is listening for dialogue ...
  Dialogue: Prisma heard 5 line(s) in 47.0s of sound
  gap  0:00.0 to 0:07.2, 7.2s, up to about 93 characters
  gap  0:14.3 to 0:19.8, 5.4s, up to about 70 characters
  gap  0:25.0 to 0:28.5, 3.5s, up to about 45 characters
  gap  0:33.3 to 0:41.4, 8.2s, up to about 106 characters
Saved 4 gap(s) to out\test\gaps.txt.
[dry run] 4 request(s), 0 characters
```

The second adds the descriptions:

**Windows:**

```powershell
python dry_run.py add_audio_description.py add --out out/test
```

**Mac:**

```bash
python3 dry_run.py add_audio_description.py add --out out/test
```

**You should see** one line per description. In this box, `...` stands for words left out:

```text
  Dialogue: 5 line(s) from out\test\dialogue.srt, not sent again
   0:01.5  0:01.5 to 0:06.8        बारिश की शाम है। एक छोटे से घर ...
   0:14.5  0:14.5 to 0:19.0        मीरा डिब्बा खोलती है। अंदर नीले ...
   0:25.0  0:25.0 to 0:28.2  fast  दादी दीवार पर टँगी दादाजी की ...
   0:33.5  0:33.5 to 0:41.3        आँगन में बारिश का पानी भरा है, ...
Saved out\test\described.mp4 with 4 of 4 descriptions. Characters: 313
[dry run] 5 request(s), 313 characters
```

(On a Mac the folders are shown as `out/test`.) The descriptions in this video are quiet beeps, because nothing was really sent. That's expected. The numbers count what a real run would send. A beep is a little longer than the real voice, so the third one needs the fast speed here.

To look at it, open the `out` folder inside this folder, then `test`, and double-click `described.mp4`.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first. This step uses the real key you saved in [Step 3](#step-3-add-your-api-key).

**Windows:**

```powershell
python add_audio_description.py add
```

**Mac:**

```bash
python3 add_audio_description.py add
```

This takes about 20 seconds. **You should see:**

```text
  Prisma is listening for dialogue ...
  Dialogue: Prisma heard 5 line(s) in 47.0s of sound
   0:01.5  0:01.5 to 0:06.4        बारिश की शाम है। एक छोटे से घर ...
   0:14.5  0:14.5 to 0:18.7        मीरा डिब्बा खोलती है। अंदर नीले ...
   0:25.0  0:25.0 to 0:28.0        दादी दीवार पर टँगी दादाजी की ...
   0:33.5  0:33.5 to 0:41.0        आँगन में बारिश का पानी भरा है, ...
Saved out\described\described.mp4 with 4 of 4 descriptions. Characters: 266
```

Each line shows the time you wrote, where the description was placed, and its words. `fast` means it was spoken at the fast speed to fit. The voice varies a little each time, so your times may differ slightly.

Run it again and it says `Characters: 0`, because nothing changed. If you edit or add descriptions, only the new and edited ones are sent.

### Step 6: Watch the described video

Open the `out` folder inside this folder, then `described`. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `described.mp4` | Your video with audio description | Double-click to play |
| `report.csv` | Each description, where it was placed, how far it moved, its speed, and the problem if it was left out | Double-click. It opens in Excel or another spreadsheet app. |
| `dialogue.srt` | When people speak, as Prisma heard it | Any text editor |
| `gaps.txt` | The list of gaps. Only the `gaps` command writes it. | Any text editor |
| `clips/`, `about.json` | The spoken descriptions, and a note about the video | You don't need them. They let a re-run skip what hasn't changed. |

**Listen once with your eyes closed.** Can you follow the story? Is anything important covered or missing?

## Make it your own

### Describe your own video

**1. Put your video in this folder.** The examples call it `my_video.mp4`. Most MP4, MOV and MKV files work. If the picture is in a format that an MP4 file can't hold, as in some WebM and AVI files, the program stops before sending anything and shows you how to convert the video. Up to about 1 hour 45 minutes.

**2. List its gaps:**

**Windows:**

```powershell
python add_audio_description.py gaps --video my_video.mp4 --out out/mine
```

**Mac:**

```bash
python3 add_audio_description.py gaps --video my_video.mp4 --out out/mine
```

**3. Open `out/mine/gaps.txt`** and save a copy as `my_descriptions.txt` in this folder. For the sample film, it starts like this:

```text
# 0:00.0 to 0:07.2, 7.2s, up to about 93 characters
0:00.0   

# 0:14.3 to 0:19.8, 5.4s, up to about 70 characters
0:14.4   
```

**4. Watch the video, and write what is on screen after a time.** Leave a time empty to say nothing there.

| Rule | Why |
|---|---|
| One description on one line: the start time, a space, the words. No end time | Each line is spoken as one piece. |
| Write the time as `minutes:seconds`, like `1:05` or `1:05.5` | For a long film, `1:02:05` (hours first) also works. |
| Change the time if the thing appears later in the gap | A description that comes too early gives away the story. |
| You can write two lines for one long gap | Each gets its own time. The program keeps 0.4 seconds between them. |
| Up to 500 characters on one line | The gap usually allows far less. |
| Lines that start with `#` are notes | They are not spoken. |

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

**5. Add them:**

**Windows:**

```powershell
python add_audio_description.py add --video my_video.mp4 --descriptions my_descriptions.txt --out out/mine
```

**Mac:**

```bash
python3 add_audio_description.py add --video my_video.mp4 --descriptions my_descriptions.txt --out out/mine
```

**6. If you see `NOT ADDED`,** change that line as the message says, save the file, and run the command again.

### Write good descriptions

- **Say what matters for the story.** You don't need to fill every gap. Describe what a viewer can't work out from the sound.
- **Say what you see, not what you think.** "मीरा मुस्कुराती है" ("Meera smiles"), not "मीरा बहुत अच्छी लड़की है" ("Meera is a very good girl").
- **Use the present tense and short sentences.** "She opens the box."
- **Read out text on the screen** if it matters, such as a letter, a sign or a date.
- **Name people the way the film does.** Don't give away a name before the film does.

If you can, ask a blind or low-vision person to listen before you publish.

### Correct the dialogue times

`dialogue.srt` says when people speak. If Prisma missed a line, or a time is wrong:

1. Open `out/mine/dialogue.srt` in a text editor.
2. Correct a time, or add a block like the ones already there: a number, the start and end time, the words, and an empty line.
3. Save it and run the `add` command again with the same `--out`. It uses your corrected file and doesn't ask Prisma again.

**Already have subtitles?** Give the program your `.srt` file, and Prisma is not used. The subtitles must cover all the dialogue:

**Windows:**

```powershell
python add_audio_description.py add --video my_video.mp4 --descriptions my_descriptions.txt --dialogue my_subtitles.srt --out out/mine
```

**Mac:**

```bash
python3 add_audio_description.py add --video my_video.mp4 --descriptions my_descriptions.txt --dialogue my_subtitles.srt --out out/mine
```

### Change the voice

Add `--voice` and a name to the `add` command. Pick a voice that sounds different from the people in the video, so viewers can tell them apart.

**Windows:**

```powershell
python add_audio_description.py add --voice Shivani --out out/shivani
```

**Mac:**

```bash
python3 add_audio_description.py add --voice Shivani --out out/shivani
```

#### The 13 voices

Timbre 3 voices in this cookbook: 7 female and 6 male. Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the program stops before sending anything and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The sample uses Harshad.

### Change how it is mixed

Add any of these to the `add` command:

- **Original sound under a description:** `--background 0.3` is the normal level. `0.1` is quieter, `1` doesn't lower it at all.
- **How far a description may move:** `--move 2` is normal, in seconds. `--move 0` keeps your exact times, so more may be left out.
- **Keep the original sound too:** `--keep-original` saves it as a second sound track. Players such as VLC let the viewer choose. Some websites keep only the first track, which is the one with descriptions.

### Audio tags

**Audio tags** are words in angle brackets that change how a line is spoken. Most audio description is read plainly, so the sample uses none. `<pauses>` adds a silence of about half a second, and `<slow>` slows the voice down.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is sent**.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'numpy'`, `'dotenv'` or `'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: ffmpeg is not installed, or this terminal can't find it. ...` | ffmpeg is missing, or the terminal was open before you installed it. | Install it ([how](#4-ffmpeg)), then **open a new terminal**. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `Prisma returned 401` (or `403`) | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `NOT ADDED, 0:25.0: ...` | That description doesn't fit. The video has the others. | Follow the message, or see [the table of reasons](#how-a-description-is-fitted-into-a-gap). |
| `Error: None of the 3 description(s) fits in a gap, so no video was made. ...` | Every description was left out. The reasons are printed above it. | Shorten them or change their times. If the video has no gaps, see [Common questions](#common-questions). |
| `There is no room for audio description between the dialogue of this video.` | No gap is 1 second or longer. | See [Common questions](#common-questions). |
| `Note: Prisma heard no words, so the whole video counts as one gap. ...` | Nobody speaks, or the language is wrong. | If people do speak, add the right `--dialogue-language`. |
| `Error: my_descriptions.txt, row 3 doesn't start with a time: ...` | The line is not a time and then the words. | Write it like `0:14.5 She opens the box.` Seconds go up to 59. |
| `Error: my_descriptions.txt, row 3 has two times: ...` | You wrote a start and an end. | Write only the start time. The length comes from the voice. |
| `Error: my_descriptions.txt, row 3 is at 3:00.0, but the video ends at 0:47.0.` | The time is after the end. | Correct the time, or check you named the right video. |
| `Error: my_descriptions.txt, row 3 has no words to say: '<pauses>'.` | There is only a tag on that line. | Add words, or delete the line. |
| `Error: my_descriptions.txt, row 3 has 599 characters. The most is 500. Split it in two.` | The line is too long. | Shorten it, or make two lines with two times. |
| `Error: my_descriptions.txt has no descriptions. ...` | All the times are still empty. | Write the words after the times and save the file. |
| `Error: Unknown audio tag(s) ['wisper'] ...` | A tag is misspelled or not supported. | Fix it using the [list of 13 tags](#audio-tags). |
| `Error: Add --descriptions and the name of the file with your descriptions for this video.` | You named your own video, but no descriptions. | Add `--descriptions my_descriptions.txt`. |
| `Error: File not found: my_video.mp4` | The file name is wrong, or the file isn't in this folder. | Check the spelling. If the name has spaces, put quotes around it. |
| `Error: my_descriptions.txt is not plain UTF-8 text. ...` | The file wasn't saved as plain UTF-8 text. | Save it again as UTF-8. In TextEdit, choose **Format > Make Plain Text** first. |
| `Error: my_video.mp4 is not a video that ffmpeg can read.` or `Error: ffmpeg could not read my_video.mp4: ...` | It has no picture, is damaged, or is another kind of file. | Check that it plays. Export it again as MP4. |
| `Error: ffmpeg could not take the sound out of my_video.mp4: ...` | The sound in the video is damaged, or the disk is full. | Export the video again as MP4, and check the free space. |
| `Error: The picture in my_video.avi can't be copied into an MP4 file. ...` | MP4 files can't hold that picture format. Nothing was sent. | Convert it first (same on Windows and Mac): `ffmpeg -i my_video.avi converted.mp4`. Then use `--video converted.mp4`. |
| `Error: ffmpeg could not write described.mp4: ...` | The disk may be full, or the video is damaged. | Read the reason in the message, and check the free space. |
| `Error: ... is a folder. Give the name of a file.` or `Error: --out must be a folder, but ... is a file. ...` | A folder and a file were mixed up. | Check the name after `--descriptions`, `--dialogue` or `--out`. |
| `Note: the new video has the picture and the first sound track. ...` | Your video has built-in subtitles or more than one sound track. | If you need them, add them back with a video editor. |
| `Error: described.mp4 is open in another program. ...` | A player or Excel is holding the old result. | Close it and run again. |
| `Error: The video is described.mp4 in the --out folder, and it would be replaced. ...` | You are adding descriptions to an earlier result. | Use the original video, or another `--out`. |
| `Error: my_subtitles.srt, row 2: can't read the time ...` or `... the end is not after the start ...` | A time in the subtitles is wrong. | Write it like `00:00:13,000 --> 00:00:16,000`. |
| `Error: my_subtitles.srt has a line at 5:00.0, but the video ends at 0:47.0. ...` | The subtitles are for another video, or a longer version. | Use the right file. If it is the right one, delete the lines after the end. |
| `Error: my_subtitles.srt has no subtitle times in it. ...` | The file is empty or not an `.srt` file. | Check the file, or leave out `--dialogue`. |
| `Error: 'Harshd' is not a voice this cookbook uses. ...` | The voice name is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: 'hindi' is not a language code. Write it like hi-IN or en-IN.` | The language is not written as a code. | Use a code from [this table](#which-languages-does-this-work-with). |
| `Error: --move 20.0 is out of range. ...` or `Error: --background 3.0 is out of range. ...` | The number is too big or too small. | Use 0 to 10 for `--move`, and 0 to 1 for `--background`. |
| `Retrying (1 of 3): Prisma returned 429` or `the API returned 429` | Gnani's service is busy, or another program is using the same key. | Nothing. The program tries again by itself. |
| `Error: Prisma returned 429 on all 4 tries. ...` or `Error: The API returned 429 on all 4 tries ...` | Too many requests in a short time. | Wait a minute and run the same command. Finished descriptions are not sent again. |
| `Error: Could not reach Prisma: ...` or `Error: Could not reach the Timbre API: ...` | There is no internet connection, or a firewall blocks it. | Check your connection and run again. |
| `Error: Prisma could not listen to my_video.mp4: ...` | Prisma could not use the sound. | Read the reason in the message. Or give subtitles with `--dialogue`. |
| `Error: Prisma is still working after 1800s. ...` | A long video, or a busy service. | Run the same command later, or add `--timeout 3600`. |
| `Error: my_video.mp4 is 130 minutes long. Prisma takes up to about 105 minutes this way. ...` | The sound is too big to send in one piece. | Split the video, or give its subtitles with `--dialogue`. |
| `Error: The saved clip ... is damaged. ...` | A file in `clips` is broken. | Delete the file it names and run again. |
| `Error: out\mine holds the result of a real run. ...` | You asked for a test run in a folder with a real result. | Use another `--out`, like `out/test`. |
| `Error: sample_video.mp4 is the sample that comes with this cookbook, so it was not replaced. ...` | `make_sample_video.py` doesn't replace the film in this folder by itself. | Add `--out out/sample_video.mp4`, or `--force` to replace it. |
| `Error: ffmpeg could not make the film: ...` or `Error: The picture 2_box.png is missing.` | `make_sample_video.py` can't use a drawing. | Check that `scenes` still has its six pictures. |
| `Note: dialogue.srt was edited after the last run, so that version is kept as ...` | You changed the file, and the program had to write a new one. | Nothing. Your version is saved under the new name. |

## How it works, in one picture

```mermaid
flowchart LR
  A[Your video] --> B[Prisma finds<br/>the dialogue]
  B --> C[The gaps]
  D[Your descriptions] --> E[Timbre 3<br/>speaks them]
  C --> F{Does it fit<br/>in a gap?}
  E --> F
  F -->|yes| G[described.mp4]
  F -->|no| H[NOT ADDED,<br/>with the reason]
```

Reading it left to right:

1. **Prisma finds the dialogue** and when each line starts and ends.
2. **The gaps** are the time between the lines.
3. **Timbre 3 speaks your descriptions**, so their real length is known.
4. **Does it fit?** The program tries your time, then up to 2 seconds around it, then the fast speed.
5. **described.mp4** has the descriptions that fit. The others are listed with a reason.

## For developers: how the code works

This Python program adds audio description to a video with Timbre 3 text-to-speech, Prisma speech-to-text and ffmpeg. Everything is in [add_audio_description.py](add_audio_description.py). It uses `requests`, `python-dotenv`, `numpy`, and `ffmpeg` and `ffprobe` as separate programs.

- **Fitting settings:** `BREATH`, `APART`, `FADE`, `MIN_GAP`, `CHARS_PER_SECOND` (only for the estimate in `gaps.txt`) and `MAX_TEXT`, just below the client block.
- **Voice:** `--voice`, with its default in `main()`.
- **Sound format:** clips must stay 16-bit mono WAV at `RATE`. The sound of the new video is set in `write_video()`.
- **Prisma:** `STT_MODEL` and `MAX_UPLOAD`, above `prisma()`.

The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. If you change it, change it in the other cookbooks too. |
| `read_descriptions()`, `read_srt()` | Read and check the text files before the first request. |
| `list_gaps()`, `add_descriptions()` | The two commands. `gaps` writes the same format that `read_descriptions()` reads, so change both together. `check_fitting.py` uses that format too. |
| `look_at()`, `check_picture()`, `take_sound()`, `write_video()` | ffprobe and ffmpeg: facts, a trial copy of the picture, sound out, sound in. The video stream is copied, not re-encoded. |
| `prisma()`, `hear_dialogue()` | One Prisma Batch job. Returns segments with a start and an end. |
| `find_dialogue()` | Chooses between `--dialogue`, an earlier run and Prisma. |
| `free_time()`, `best_start()`, `cut_out()`, `why_not()` | The fitting rules. Pure functions, no API calls. |
| `Voice` | One Timbre request per description and speed, cached in `clips/`. |
| `place_all()`, `mix()` | Give each description a place; lower the original and add the voice. |

### Finding the gaps

Prisma Batch returns timed segments. In the sample film they start about 0.4 s before the first sound of a line, and end about 0.5 s after the last. That slack keeps descriptions clear of the dialogue. `free_time()` takes out each segment plus `BREATH` (0.2 s) on both sides:

```python
for a, b in sorted(busy):
    stop = min(a - margin, end)
    if stop > at:
        free.append((at, stop))
    at = max(at, b + margin)
```

- A job that ends with `no speech detected` is not an error: the whole video is one gap.
- A video without a sound track skips Prisma.
- Segments are as good as the transcription. Speech Prisma doesn't hear is not in the list, so the program can't protect it.

### Fitting a description

The length is measured on the real audio, after `Voice.say()` trims the silence around the words. `best_start()` then picks the start nearest to the written time:

```python
starts = [min(max(want, a), b - length) for a, b in free if b - a >= length]
best = min(starts, key=lambda s: abs(s - want), default=None)
return best if best is not None and abs(best - want) <= move + 1e-6 else None
```

- Descriptions are placed in time order. `cut_out()` removes each placed one, plus `APART` (0.4 s), from the free time. An earlier description is never moved to make room for a later one.
- Timbre 3 has three speeds, so there is one retry, at 1.2. It is skipped when the clip is far too long for that to help.
- If no gap of `MIN_GAP` (1 s) is within reach, the text is not sent to Timbre.

### Mixing

The sound is decoded to a raw 48 kHz file and opened with `np.memmap`, so a long film doesn't fill the memory. Only the parts under a description change before the sound is encoded again as AAC. `mix()` matches the voice to the average loudness of the dialogue, and fades the original down over `FADE`. Surround sound is mixed down to stereo.

### Saved files and re-runs

- A clip's name is a hash of its text, voice, language, speed, model and audio settings. Clips from `dry_run.py` start with `test-`, so a real run never uses them. Clips the new result doesn't use are deleted.
- `about.json` holds a hash of the video, the dialogue language and the Prisma model. If any of them changes, `dialogue.srt` is made again. An edited one is kept under a new name.
- The old `described.mp4` and `report.csv` are deleted before new ones are made.

### Checking the difficult cases

[check_fitting.py](check_fitting.py) needs no key. It tries the rules on 3,000 random films, then makes a small video and runs the program on it for most cases in [the table of reasons](#how-a-description-is-fitted-into-a-gap), and for files with mistakes in them:

**Windows:**

```powershell
python check_fitting.py
```

**Mac:**

```bash
python3 check_fitting.py
```

### Command-line options

For both `gaps` and `add`:

| Option | Default | Meaning |
|---|---|---|
| `--video` | `sample_video.mp4` | The video |
| `--out` | `out/described` | The folder to save everything in |
| `--dialogue` | none | An `.srt` file with the dialogue times, instead of Prisma |
| `--dialogue-language` | `hi-IN` | The language spoken in the video, or up to four with commas |
| `--poll` | `10` | Seconds between checks on the Prisma job |
| `--timeout` | `1800` | Seconds to wait for Prisma |

Only for `add`:

| Option | Default | Meaning |
|---|---|---|
| `--descriptions` | `descriptions.txt` | The text file with times and descriptions. Needed with your own video |
| `--voice` | `Harshad` | One of the 13 voices |
| `--language` | `hi-IN` | The language of the descriptions |
| `--move` | `2.0` | Seconds a description may move from its time |
| `--background` | `0.3` | Level of the original sound under a description, 0 to 1 |
| `--keep-original` | off | Also keep the original sound, as a second track |

Defaults are found next to the script, so it runs from any folder. The exit code is 0 when a video was made, even if some descriptions were left out: read the `added` column of `report.csv`.

[make_sample_video.py](make_sample_video.py) makes the sample film again. It takes `--film` (default `sample_video.json`), `--out`, and `--force` to replace the film in this folder. ffmpeg makes the rain.

## Before you publish

- **Watch the whole result**, and check that no description covers dialogue or an important sound, such as a phone ringing.
- **Only use videos you made or have permission to change.**
- **Your video's sound and your descriptions are sent to Gnani** to be processed. The picture stays on your computer. Don't send a private recording without the permission of the people in it.
- **Say that the voice is made by a computer**, where your platform or audience expects it. Harshad is a Timbre 3 voice, not a real person.
- **Check the rules that apply to you.** This program doesn't check them. The web standard WCAG asks for audio description of recorded video at [level AA](https://www.w3.org/WAI/WCAG22/Understanding/audio-description-prerecorded). India's Ministry of Information and Broadcasting has guidelines for [films in cinemas](https://mib.gov.in/sites/default/files/2024-12/o.m-dated-15.03.2024-regarding-guidelines-of-accessibilty-standards-accessible.pdf) and for [streaming platforms](https://mib.gov.in/sites/default/files/2026-02/finalized-accessibility-guidelines-for-ott-platforms_0.pdf). Links checked on 30 Dec 2026. Look for the latest version before you rely on them.

> **Last tested:** 30 Dec 2026 with `timbre-v3.0`, `prisma-v3.0`, ffmpeg 9.1, Python 3.14 on Windows. **Not tested:** Mac, films longer than a minute, dialogue over loud music or songs, and dialogue in languages other than Hindi. The Hindi was not reviewed by a native speaker, and the descriptions were not tried with blind or low-vision viewers.

## Next steps

Other cookbooks that work with video and sound:

- **[Subtitles for regional creators](../022-regional-subtitles)**, to add Hindi subtitles to the same video for deaf and hard-of-hearing viewers
- **[SRT to timed voiceover](../004-srt-to-voiceover)**, to replace the speech in a video instead of adding to it
- **[Edit a podcast from its transcript](../091-edit-podcast-from-transcript)**, to cut words out of a recording

## Common questions

- **What is audio description?** An extra voice that says what is on the screen, in the gaps between dialogue, for viewers who are blind or have low vision.
- **Can AI write the audio description for me?** Not with this cookbook. You write it, Gnani's Prisma finds the dialogue, and Timbre 3 speaks your words. Neither looks at the picture.
- **What if my video has no gaps?** Then this program can't help, and it says so. The usual answer is "extended" audio description, which pauses the picture while the description is spoken. This program doesn't do that.
- **Which languages and lengths does it work with?** Hindi is tested, and other language codes can be set but are not tested. The video can be up to about 1 hour 45 minutes, though films longer than a minute were not tested.
- **Does it change the picture?** No. The picture is copied as it is, and the sound is changed. Built-in subtitles and extra sound tracks are not copied.
- **Can viewers switch the description off?** Only in players that offer a choice of sound track, and only if you used `--keep-original`. On most websites, upload the described video as a second video.

<details>
<summary><strong>Full script</strong> (the whole of add_audio_description.py, for reading on the web)</summary>

```python add_audio_description.py
"""Add audio description to a video: a voice that says what is on screen, placed in the gaps between the dialogue.

Prisma (speech-to-text) finds where people speak. Timbre 3 (text-to-speech) speaks the descriptions you wrote.

List the gaps in a video, and how much fits in each:
    python3 add_audio_description.py gaps --video sample_video.mp4
Add your descriptions:
    python3 add_audio_description.py add --video sample_video.mp4 --descriptions descriptions.txt --out out/described
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

import numpy as np

# Default files live next to this script, so it works from any folder.
HERE = Path(__file__).resolve().parent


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

RATE = 48000  # the usual sample rate for video
AUDIO = AudioConfig(sample_rate=RATE)
BREATH = 0.2  # seconds kept free between dialogue and a description
APART = 0.4  # seconds kept free between two descriptions
FADE = 0.2  # seconds the original sound takes to go down and come back up. Not longer than BREATH
MIN_GAP = 1.0  # seconds; nothing useful can be said in less
CHARS_PER_SECOND = 13  # about how much Hindi Timbre 3 speaks in a second at normal speed
MAX_TEXT = 500  # characters in one description
FAST = SPEEDS[-1]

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
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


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


def is_test_run() -> bool:
    return bool(os.getenv("TIMBRE_DRY_RUN"))


def clock(seconds: float) -> str:
    """83.42 -> 1:23.4, the way times are written in descriptions.txt."""
    tenths = round(seconds * 10)
    return f"{tenths // 600}:{tenths % 600 // 10:02d}.{tenths % 10}"


def shown(path: Path) -> Path:
    """The path as seen from the folder you are in, so messages stay readable."""
    path = path.resolve()
    return path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path


# ---------------------------------------------------------------------------
# Reading the two text files: descriptions.txt, and subtitles (.srt) that say when people speak
# ---------------------------------------------------------------------------

DESCRIPTION_RE = re.compile(r"^(?:(\d+):)?(\d+):(\d{1,2}(?:\.\d+)?)(?:\s+(.*))?$")
SRT_TIME = r"(\d+):(\d+):(\d+)[,.](\d+)"
SRT_RE = re.compile(SRT_TIME + r"\s*-->\s*" + SRT_TIME)
# A line that was meant as a time. If "->" were taken for words, a description could land on that line of dialogue.
SRT_ALMOST = re.compile(r"-->|\d+:\d+:\d+[,.]\d|^\s*\d+:\d+\S*\s*\S{1,3}\s*\d+:\d+")
TIME_RANGE = re.compile(r"^(?:[-–—]+>?|to\s)\s*\d+:\d")


def read_lines(path: Path) -> list[str]:
    if path.is_dir():
        raise ValueError(f"{path} is a folder. Give the name of a file.")
    try:
        return path.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not plain UTF-8 text. Save it again as UTF-8.") from None


def read_descriptions(path: Path, video_seconds: float) -> list[dict]:
    """[{"want": seconds, "text": ...}] in time order. A time with nothing after it is a gap left empty on purpose."""
    found = []
    for row, line in enumerate(read_lines(path), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = DESCRIPTION_RE.match(line)
        if not match or float(match[3]) >= 60:
            raise ValueError(f"{path.name}, row {row} doesn't start with a time: {line[:40]!r}. "
                             "Write minutes:seconds, a space, then the description, like 0:14.5 She opens the box.")
        want, text = int(match[1] or 0) * 3600 + int(match[2]) * 60 + float(match[3]), (match[4] or "").strip()
        if TIME_RANGE.match(text):
            raise ValueError(f"{path.name}, row {row} has two times: {line[:40]!r}. Write only the start, like 0:14.5 She opens the box.")
        text = text.lstrip("-–— ")  # "0:14.5 - She opens" is a natural way to write it
        if not text:
            continue
        check_tags(text)
        if not any(c.isalnum() for c in TAG_RE.sub("", text)):
            raise ValueError(f"{path.name}, row {row} has no words to say: {text!r}.")
        if len(text) > MAX_TEXT:
            raise ValueError(f"{path.name}, row {row} has {len(text)} characters. The most is {MAX_TEXT}. Split it in two.")
        if want >= video_seconds:
            raise ValueError(f"{path.name}, row {row} is at {clock(want)}, but the video ends at {clock(video_seconds)}.")
        found.append({"want": want, "text": text})
    if not found:
        raise ValueError(f"{path.name} has no descriptions. Write what is on screen after the times, and save the file.")
    return sorted(found, key=lambda d: d["want"])


def read_srt(path: Path) -> list[dict]:
    """[{"start", "end", "text"}] in seconds. Raises an error if a time can't be read, so no line of dialogue is missed."""
    lines = []
    for row, line in enumerate(read_lines(path), 1):
        match = SRT_RE.search(line)
        if match:
            h1, m1, s1, f1, h2, m2, s2, f2 = match.groups()
            start = int(h1) * 3600 + int(m1) * 60 + int(s1) + float(f"0.{f1}")
            end = int(h2) * 3600 + int(m2) * 60 + int(s2) + float(f"0.{f2}")
            if end <= start:
                raise ValueError(f"{path.name}, row {row}: the end is not after the start: {line.strip()!r}.")
            lines.append({"start": start, "end": end, "text": ""})
        elif SRT_ALMOST.search(line):
            raise ValueError(f"{path.name}, row {row}: can't read the time {line.strip()!r}. Write it like 00:00:13,000 --> 00:00:16,000.")
        elif lines and line.strip() and not line.strip().isdigit():
            lines[-1]["text"] = f"{lines[-1]['text']} {line.strip()}".strip()
    return lines


def write_srt(path: Path, lines: list[dict]) -> None:
    def stamp(seconds: float) -> str:
        ms = round(seconds * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    save_text(path, "".join(f"{n}\n{stamp(d['start'])} --> {stamp(d['end'])}\n{d['text']}\n\n" for n, d in enumerate(lines, 1)))


# ---------------------------------------------------------------------------
# ffmpeg: look at the video, take its sound out, put the new sound in
# ---------------------------------------------------------------------------

def ffmpeg(command: list, doing: str) -> str:
    done = subprocess.run([str(c) for c in command], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        raise ValueError(f"ffmpeg could not {doing}: {(done.stderr.strip().splitlines() or ['no reason given'])[-1]}")
    return done.stdout


def look_at(video: Path) -> dict:
    """Length in seconds, and the number of sound channels (0 for a video without sound)."""
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise ValueError("ffmpeg is not installed, or this terminal can't find it. Install it, then open a new terminal.")
    if not video.is_file():
        raise ValueError(f"File not found: {video}")
    facts = json.loads(ffmpeg(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,channels:format=duration",
                               "-of", "json", video], f"read {video.name}"))
    kinds = [s.get("codec_type") for s in facts.get("streams", [])]
    if "video" not in kinds or not facts.get("format", {}).get("duration"):
        raise ValueError(f"{video.name} is not a video that ffmpeg can read.")
    sound = next((s for s in facts["streams"] if s["codec_type"] == "audio"), {})
    return {"seconds": float(facts["format"]["duration"]), "channels": min(2, sound.get("channels", 0)),
            "subtitles": kinds.count("subtitle"), "sounds": kinds.count("audio")}


def check_picture(video: Path) -> None:
    """Try to put the first second of the picture in an MP4, so a format that can't go in is noticed before anything is sent."""
    with tempfile.TemporaryDirectory() as folder:
        try:
            ffmpeg(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", video, "-map", "0:v:0", "-t", "1", "-c", "copy",
                    Path(folder) / "try.mp4"], "copy the picture")
        except ValueError:
            raise ValueError(f"The picture in {video.name} can't be copied into an MP4 file. Convert the video first: "
                             f'ffmpeg -i "{video.name}" converted.mp4') from None


def take_sound(video: Path, facts: dict, raw: Path) -> np.ndarray:
    """The sound as (frames, channels) of 16-bit samples, kept in a file so a long film doesn't fill the memory."""
    frames, channels = round(facts["seconds"] * RATE), facts["channels"] or 1
    if facts["channels"]:  # a sound track that starts late or ends early is filled up with silence
        ffmpeg(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", video, "-map", "0:a:0", "-ac", channels, "-ar", RATE,
                "-af", f"aresample=async=1:first_pts=0,apad=whole_dur={facts['seconds']}", "-f", "s16le", raw],
               f"take the sound out of {video.name}")
        return np.memmap(raw, dtype="<i2", mode="r+")[:raw.stat().st_size // (2 * channels) * channels].reshape(-1, channels)
    return np.memmap(raw, dtype="<i2", mode="w+", shape=(frames, channels))


def write_video(video: Path, raw: Path, channels: int, both: bool, out: Path) -> None:
    """The same pictures, not re-compressed, with the described sound. both also keeps the original sound as track 2."""
    part = out.with_name("unfinished.mp4")
    command = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", video, "-f", "s16le", "-ar", RATE, "-ac", channels, "-i", raw,
               "-map", "0:v:0", "-map", "1:a:0"] + (["-map", "0:a:0"] if both else [])
    # 96 kbps per channel. At 192 kbps, ffmpeg can stall on a one-channel track that is mostly silence.
    command += ["-c:v", "copy", "-c:a", "aac", "-b:a", f"{96 * channels}k", "-metadata:s:a:0", "title=Audio description",
                "-metadata:s:a:0", "handler_name=Audio description", "-disposition:a:0", "default"]
    if both:
        command += ["-metadata:s:a:1", "title=Original", "-metadata:s:a:1", "handler_name=Original", "-disposition:a:1", "0"]
    try:
        ffmpeg([*command, "-movflags", "+faststart", part], "write described.mp4")
        part.replace(out)
    finally:
        part.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# Prisma Batch: when do people speak? It listens for words, so rain or music without singing is not taken for dialogue
# ---------------------------------------------------------------------------

BATCH_URL = "https://api.vachana.ai/stt/v3/batch/jobs"
STT_MODEL = "prisma-v3.0"
MAX_UPLOAD = 9_500_000  # bytes; Prisma Batch takes up to 10 MB in a direct upload
DONE = {"COMPLETED", "PARTIAL_FAILURE", "FAILED", "START_FAILED", "CANCELLED"}
LAST_CALL = [0.0]


def prisma(method: str, url: str, key: str | None, **kwargs) -> dict:
    """One Batch API call, retried when Prisma is busy."""
    import requests

    headers = {"X-API-Key-ID": key} if key else {}  # the transcript link is pre-signed: no key
    for attempt in range(1, TRIES + 1):
        wait = LAST_CALL[0] + 1.1 - time.monotonic()  # about 1 request per second per key
        if wait > 0 and not is_test_run():
            time.sleep(wait)
        LAST_CALL[0] = time.monotonic()
        try:
            response = getattr(requests, method)(url, headers=headers, timeout=120, **kwargs)
        except requests.RequestException as err:
            raise ValueError(f"Could not reach Prisma: {err.__class__.__name__}. Check your internet connection.") from None
        if response.status_code in (200, 201, 202):
            return response.json()
        if response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"Prisma returned {response.status_code} on all {TRIES} tries. Try again in a minute.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): Prisma returned {response.status_code}. Waiting {5 * attempt}s.", file=sys.stderr)
        time.sleep(5 * attempt)


def hear_dialogue(video: Path, facts: dict, language: str, key: str, poll: float, timeout: float) -> list[dict]:
    """Send the sound to Prisma. Returns every piece of speech with its start and end."""
    kbps = min(24, int(MAX_UPLOAD * 8 / facts["seconds"] / 1000))  # plenty for speech, and small to upload
    if kbps < 12:
        raise ValueError(f"{video.name} is {facts['seconds'] / 60:.0f} minutes long. Prisma takes up to about 105 minutes this way. "
                         "Split the video, or give its subtitles with --dialogue.")
    with tempfile.TemporaryDirectory() as folder:
        sound = Path(folder) / "sound.ogg"
        ffmpeg(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", video, "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                "-af", "aresample=async=1:first_pts=0", "-c:a", "libopus", "-b:a", f"{kbps}k", sound], f"take the sound out of {video.name}")
        config = {"model": STT_MODEL, "language_code": language, "format": "transcribe"}
        job_id = prisma("post", BATCH_URL, key, files=[("config", (None, json.dumps(config), "application/json")),
                                                       ("files", ("sound.ogg", sound.read_bytes()))])["job_id"]
    prisma("post", f"{BATCH_URL}/{job_id}/start", key)  # a job does nothing until it is started
    print("  Prisma is listening for dialogue ...", flush=True)
    began = time.monotonic()
    while (status := prisma("get", f"{BATCH_URL}/{job_id}", key)["status"]) not in DONE:
        if time.monotonic() - began > timeout:
            raise ValueError(f"Prisma is still working after {timeout:.0f}s. Run the same command again later, or add --timeout 3600.")
        time.sleep(poll)
    files = prisma("get", f"{BATCH_URL}/{job_id}/files", key)["data"]
    if not files or files[0]["status"] != "COMPLETED":
        reason = str((files[0].get("error_message") if files else None) or status)
        if "no speech" in reason.lower():  # Prisma reports a video with only music or noise as a failed job
            return []
        raise ValueError(f"Prisma could not listen to {video.name}: {reason}")
    heard = prisma("get", files[0]["transcript_url"], None).get("segments") or []
    return [{"start": s["start_time"], "end": s["end_time"], "text": " ".join(s["text"].split())} for s in heard]


def check_fits(lines: list[dict], name: str, seconds: float) -> None:
    """Subtitles of another video, or of a longer cut, would say the wrong things about when people speak."""
    late = next((d for d in lines if d["start"] >= seconds), None)
    if late:
        raise ValueError(f"{name} has a line at {clock(late['start'])}, but the video ends at {clock(seconds)}. Use the subtitles "
                         "of this video. If they are, delete the lines after the end.")


def find_dialogue(args, facts: dict) -> list[dict]:
    """When people speak: from --dialogue, from an earlier run on the same video, or from Prisma."""
    args.out.mkdir(parents=True, exist_ok=True)
    note, srt = args.out / "about.json", args.out / "dialogue.srt"
    with open(args.video, "rb") as f:
        digest = hashlib.sha256()
        while block := f.read(1 << 20):
            digest.update(block)
    about = {"video_sha256": digest.hexdigest(), "language": args.dialogue_language, "model": STT_MODEL, "test_run": is_test_run()}
    old = json.loads(note.read_text(encoding="utf-8")) if note.exists() else {}
    if is_test_run() and old and not old["test_run"]:
        raise ValueError(f"{shown(args.out)} holds the result of a real run. Give the test its own folder, like --out out/test.")
    if args.dialogue:
        lines = read_srt(args.dialogue)
        if not lines:
            raise ValueError(f"{args.dialogue.name} has no subtitle times in it. If nobody speaks in the video, leave out --dialogue.")
        check_fits(lines, args.dialogue.name, facts["seconds"])
        note.write_text(json.dumps({"test_run": is_test_run()}), encoding="utf-8")  # so these times are never taken for Prisma's
        write_srt(srt, lines)
        print(f"  Dialogue: {len(lines)} subtitle(s) from {args.dialogue.name}")
        return lines
    if old == about and srt.exists():
        lines = read_srt(srt)
        check_fits(lines, srt.name, facts["seconds"])
        print(f"  Dialogue: {len(lines)} line(s) from {shown(srt)}, not sent again")
        return lines
    if facts["channels"]:
        lines = hear_dialogue(args.video, facts, args.dialogue_language, TimbreClient().api_key, args.poll, args.timeout)
        print(f"  Dialogue: Prisma heard {len(lines)} line(s) in {facts['seconds']:.1f}s of sound")
        if not lines:
            print("  Note: Prisma heard no words, so the whole video counts as one gap. If people do speak in it, "
                  "check --dialogue-language.")
    else:
        lines = []
        print("  This video has no sound, so the whole video is one gap.")
    write_srt(srt, lines)
    note.write_text(json.dumps(about, indent=2), encoding="utf-8")
    return lines


# ---------------------------------------------------------------------------
# Fitting: find the gaps, and a place in them for every description. No API calls here
# ---------------------------------------------------------------------------

Span = tuple[float, float]


def free_time(busy: list[Span], end: float, margin: float) -> list[Span]:
    """What is left of 0..end after taking out every busy span and a margin on both sides of it."""
    free, at = [], 0.0
    for a, b in sorted(busy):
        stop = min(a - margin, end)
        if stop > at:
            free.append((at, stop))
        at = max(at, b + margin)
    return free + ([(at, end)] if end > at else [])


def cut_out(free: list[Span], start: float, end: float) -> list[Span]:
    """The free time without start..end and the pause around it."""
    a, b = start - APART, end + APART
    return [s for x, y in free for s in ((x, min(y, a)), (max(x, b), y)) if s[1] > s[0]]


def room_near(free: list[Span], want: float, move: float) -> float:
    """The longest description that could start at most `move` seconds before or after `want`."""
    return max((b - max(a, want - move) for a, b in free if a <= want + move and b > want - move), default=0.0)


def best_start(free: list[Span], want: float, length: float, move: float) -> float | None:
    """The start closest to `want` where `length` seconds fit inside one gap, or None."""
    starts = [min(max(want, a), b - length) for a, b in free if b - a >= length]
    best = min(starts, key=lambda s: abs(s - want), default=None)
    return best if best is not None and abs(best - want) <= move + 1e-6 else None


def why_not(item: dict, gaps: list[Span], needs: float, move: float, placed: list[dict]) -> str:
    """One plain sentence for a description that was left out: what is in the way, and what to change."""
    room = room_near(gaps, item["want"], move)
    if room < MIN_GAP:
        here = next((g for g in gaps if g[0] <= item["want"] <= g[1]), None)
        if here and here[1] - here[0] >= MIN_GAP:
            return f"only {here[1] - item['want']:.1f}s are left in this gap. Write an earlier time"
        near = min((g for g in gaps if g[1] - g[0] >= MIN_GAP),
                   key=lambda g: max(g[0] - item["want"], item["want"] - g[1], 0), default=None)
        return (f"the gap here is only {here[1] - here[0]:.1f}s long" if here else "someone is speaking") + (f". The nearest gap is {clock(near[0])} to {clock(near[1])}" if near else
                                        ", and there is no gap in this video")
    if best_start(gaps, item["want"], needs, move) is not None and placed:
        other = min(placed, key=lambda p: abs(p["start"] - item["want"]))
        return f"the description at {clock(other['start'])} is already in this gap. Shorten or join the two"
    later = [b - needs for a, b in gaps if b - a >= needs and a <= item["want"] < b]
    if later and later[0] < item["want"] - move:
        return f"it starts too late in the gap to finish before the gap ends. Write its time as {clock(later[0])} or earlier"
    fits = int(len(item["text"]) * room / needs * 0.95)
    return f"it takes about {needs:.1f}s even at the fast speed, and the gap has {room:.1f}s. Shorten it to about {fits} characters"


# ---------------------------------------------------------------------------
# The voice: Timbre 3 clips, without the silence around the words
# ---------------------------------------------------------------------------

def energies(samples: np.ndarray) -> np.ndarray:
    """Mean energy of every 10 ms, over all channels."""
    hop = RATE // 100
    whole = samples[:len(samples) // hop * hop].astype(np.float64) / 32768
    return (whole ** 2).reshape(-1, hop * samples.shape[1]).mean(axis=1) if len(whole) else np.zeros(1)


def speech_level(samples: np.ndarray) -> float:
    """Average loudness of the voice, leaving out the pauses. 0 if there is only silence."""
    level = energies(samples)
    loud = level[level > np.percentile(level, 95) / 100]
    return float(np.sqrt(loud.mean())) if len(loud) else 0.0


class Voice:
    """Speaks descriptions. A clip's file name comes from its text and settings, so only new text is sent to Timbre."""

    def __init__(self, folder: Path, voice: str, language: str):
        self.client, self.folder, self.voice, self.language = TimbreClient(), folder, voice, language
        self.characters, self.used = 0, set()

    def say(self, text: str, speed: float) -> np.ndarray:
        about = json.dumps([MODEL, text, self.voice, self.language, speed, AUDIO], ensure_ascii=False, sort_keys=True)
        name = ("test-" if is_test_run() else "") + hashlib.sha256(about.encode("utf-8")).hexdigest()[:12] + ".wav"
        path = self.folder / name  # beeps from a test run have their own names, so a real run never uses them
        if not path.exists():
            audio = self.client.synthesize(text, voice=self.voice, language=self.language, speed=speed, audio_config=AUDIO)
            self.folder.mkdir(parents=True, exist_ok=True)
            path.with_suffix(".part").write_bytes(audio)
            path.with_suffix(".part").replace(path)  # so a half-written clip is never kept
            self.characters += len(text)
        self.used.add(name)
        try:
            with wave.open(str(path)) as w:
                if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (RATE, 1, 2):
                    raise wave.Error("unexpected format")
                samples = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        except (wave.Error, EOFError):
            raise ValueError(f"The saved clip {shown(path)} is damaged. Delete it and run again.") from None
        level = energies(samples[:, None])
        loud = np.flatnonzero(level > level.max() / 10000)  # 40 dB below the loudest moment is silence
        hop, keep = RATE // 100, 5  # keep 50 ms, so soft first and last sounds are not cut
        return samples[max(0, loud[0] - keep) * hop:(loud[-1] + 1 + keep) * hop] if len(loud) else samples

    def clean_up(self) -> None:
        """Delete clips of an earlier run that this result doesn't use."""
        for path in self.folder.glob("*.wav"):
            if re.fullmatch(r"(test-)?[0-9a-f]{12}\.wav", path.name) and path.name not in self.used:
                path.unlink()


def place_all(items: list[dict], gaps: list[Span], voice: Voice, move: float) -> None:
    """Give every item a "start" and a "clip", or a "problem". Earlier descriptions choose first."""
    free, placed = gaps, []
    for item in items:
        if room_near(gaps, item["want"], move) < MIN_GAP:  # hopeless, so it is not sent to Timbre
            item["problem"] = why_not(item, gaps, 0.0, move, placed)
            print(f"  {clock(item['want']):>7}  NOT ADDED        {item['text']}")
            continue
        for speed in (1.0, FAST):
            clip = voice.say(item["text"], speed)
            length = len(clip) / RATE
            start = best_start(free, item["want"], length, move)
            if start is not None:
                item.update(start=start, end=start + length, speed=speed, clip=clip)
                free = cut_out(free, start, start + length)
                placed.append(item)
                print(f"  {clock(item['want']):>7}  {clock(start)} to {clock(start + length)}"
                      f"{'  fast' if speed == FAST else '      '}  {item['text']}")
                break
            # At 1.2 a clip is usually 1/1.2 as long, but it varies. The 0.85 leaves room for a clip that turns out shorter.
            if speed == 1.0 and length / FAST * 0.85 > room_near(free, item["want"], move):
                length /= FAST  # far too long for the fast speed to help, so don't ask for it
                break
        if "start" not in item:
            item["problem"] = why_not(item, gaps, length, move, placed)
            print(f"  {clock(item['want']):>7}  NOT ADDED        {item['text']}")


def mix(sound: np.ndarray, items: list[dict], lines: list[dict], background: float) -> None:
    """Lower the original sound under each description and add the voice, as loud as the dialogue. Changes `sound`."""
    dialogue = [sound[int(d["start"] * RATE):int(d["end"] * RATE)] for d in lines[:40]]
    target = speech_level(np.concatenate(dialogue)) if dialogue else 0.0
    target = min(max(target, 0.05), 0.2)  # no dialogue, or very quiet or loud dialogue: stay in a comfortable range
    fade = round(FADE * RATE)
    for item in items:
        voice = item["clip"].astype(np.float64)
        voice *= min(target / max(speech_level(item["clip"][:, None]), 1e-4), 30000 / max(np.abs(voice).max(), 1))
        at = round(item["start"] * RATE)
        a, b = max(0, at - fade), min(len(sound), at + len(voice) + fade)
        lower = np.interp(np.arange(a, b), [at - fade, at, at + len(voice), at + len(voice) + fade], [1, background, background, 1])
        piece = sound[a:b] * lower[:, None]
        piece[at - a:at - a + len(voice)] += voice[:len(sound) - at, None]
        sound[a:b] = np.clip(np.rint(piece), -32768, 32767)


# ---------------------------------------------------------------------------
# The two commands
# ---------------------------------------------------------------------------

def list_gaps(args) -> None:
    facts = look_at(args.video)
    check_picture(args.video)  # now, because a converted video would have to be listened to again
    lines = find_dialogue(args, facts)
    gaps = [g for g in free_time([(d["start"], d["end"]) for d in lines], facts["seconds"], BREATH) if g[1] - g[0] >= MIN_GAP]
    text = ("# The gaps between dialogue. Watch the video, and write what is on screen after a time. Leave a time empty to say nothing.\n"
            "# Change a time if the thing appears later in the gap. Lines that start with # are notes.\n\n")
    for a, b in gaps:
        size = f"{clock(a)} to {clock(b)}, {b - a:.1f}s, up to about {int((b - a) * CHARS_PER_SECOND)} characters"
        text += f"# {size}\n{clock(a + 0.05)}   \n\n"
        print(f"  gap  {size}")
    save_text(args.out / "gaps.txt", text)
    print(f"Saved {len(gaps)} gap(s) to {shown(args.out / 'gaps.txt')}."
          + ("" if gaps else " There is no room for audio description between the dialogue of this video."))


def add_descriptions(args) -> None:
    if args.voice not in VOICES:
        raise ValueError(f"'{args.voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not 0 <= args.move <= 10:
        raise ValueError(f"--move {args.move} is out of range. Use a number of seconds from 0 to 10.")
    if not 0 <= args.background <= 1:
        raise ValueError(f"--background {args.background} is out of range. Use a number from 0 (silent) to 1 (not lowered).")
    result, report = args.out / "described.mp4", args.out / "report.csv"
    if args.video.resolve() == result.resolve():
        raise ValueError("The video is described.mp4 in the --out folder, and it would be replaced. Choose another --out.")
    facts = look_at(args.video)
    check_picture(args.video)
    items = read_descriptions(args.descriptions, facts["seconds"])
    voice = Voice(args.out / "clips", args.voice, args.language)  # also checks that the key looks right
    lines = find_dialogue(args, facts)
    try:
        for old in (result, report):  # a result of an earlier run must never be mistaken for this one
            old.unlink(missing_ok=True)
    except PermissionError as err:
        raise ValueError(f"{Path(err.filename).name} is open in another program. Close it and run again.") from None

    gaps = free_time([(d["start"], d["end"]) for d in lines], facts["seconds"], BREATH)
    place_all(items, gaps, voice, args.move)
    voice.clean_up()
    added, left_out = [i for i in items if "start" in i], [i for i in items if "problem" in i]
    with open(report, "w", newline="", encoding="utf-8-sig") as f:  # the -sig lets Excel show Hindi
        writer = csv.writer(f)
        writer.writerow(["written_time", "added", "start", "end", "moved_s", "speed", "text", "problem"])
        for i in items:
            place = [clock(i["start"]), clock(i["end"]), round(i["start"] - i["want"], 1), i["speed"]] if "start" in i else [""] * 4
            writer.writerow([clock(i["want"]), "yes" if "start" in i else "NO", *place, i["text"], i.get("problem", "")])
    if added:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:  # Windows keeps a mapped file locked for a moment
            raw = Path(folder) / "sound.raw"
            sound = take_sound(args.video, facts, raw)
            mix(sound, added, lines, args.background)
            channels = sound.shape[1]
            del sound  # closes the file, which writes the last changes to it
            write_video(args.video, raw, channels, args.keep_original and bool(facts["channels"]), result)
    for item in left_out:
        print(f"NOT ADDED, {clock(item['want'])}: {item['problem']}.")
    if not added:
        raise ValueError(f"None of the {len(items)} description(s) fits in a gap, so no video was made. Nothing is ever placed over dialogue.")
    if facts["subtitles"] or facts["sounds"] > 1:
        print("Note: the new video has the picture and the first sound track. Other sound tracks and built-in subtitles are left out.")
    print(f"Saved {shown(result)} with {len(added)} of {len(items)} descriptions. Characters: {voice.characters}")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi into a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name, text in (("gaps", "list the gaps between the dialogue"), ("add", "speak your descriptions and add them to the video")):
        p = sub.add_parser(name, help=text)
        p.add_argument("--video", type=Path, help="your video (default: sample_video.mp4)")
        p.add_argument("--out", type=Path, default=HERE / "out/described")
        p.add_argument("--dialogue", type=Path, help="subtitles (.srt) that say when people speak, instead of asking Prisma")
        p.add_argument("--dialogue-language", default="hi-IN", help="the language spoken in the video; for a mix, like hi-IN,en-IN")
        p.add_argument("--poll", type=float, default=10, help="seconds between checks on Prisma")
        p.add_argument("--timeout", type=float, default=1800, help="seconds to wait for Prisma")
    p.add_argument("--descriptions", type=Path, help="what to say, and when (default: descriptions.txt)")
    p.add_argument("--voice", default="Harshad", help="one of the 13 voices")
    p.add_argument("--language", default="hi-IN", help="the language of the descriptions")
    p.add_argument("--move", type=float, default=2.0, help="seconds a description may move from its time to fit")
    p.add_argument("--background", type=float, default=0.3, help="how loud the original sound stays under a description, 0 to 1")
    p.add_argument("--keep-original", action="store_true", help="also keep the original sound, as a second track")
    args = parser.parse_args()

    for code in [*args.dialogue_language.split(","), getattr(args, "language", "hi-IN")]:  # Prisma takes up to 4 languages
        if not LANGUAGE_RE.match(code):
            raise ValueError(f"'{code}' is not a language code. Write it like hi-IN or en-IN.")
    if args.out.is_file():
        raise ValueError(f"--out must be a folder, but {args.out} is a file. Choose another name.")
    if args.command == "add" and not args.descriptions:
        if args.video and args.video.resolve() != HERE / "sample_video.mp4":
            raise ValueError("Add --descriptions and the name of the file with your descriptions for this video.")
        args.descriptions = HERE / "descriptions.txt"
    args.video = args.video or HERE / "sample_video.mp4"
    list_gaps(args) if args.command == "gaps" else add_descriptions(args)


if __name__ == "__main__":
    run(main)
```

</details>
