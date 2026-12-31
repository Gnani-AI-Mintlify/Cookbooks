# Cross-language dubbing

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Turn a video or recording in one Indian language into another, with every line spoken in the time the original took.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows the five lines of the sample and when each one starts. After [Step 5](#step-5-dub-the-sample-for-real) you can listen to it in English.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Advanced. No coding needed to run it |
| **Language of the sample** | Hindi, dubbed into English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. ffmpeg (free) for video files and for squeezing long lines to fit |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [If something goes wrong](#if-something-goes-wrong)
9. [How it works, in one picture](#how-it-works-in-one-picture)
10. [For developers: how the code works](#for-developers-how-the-code-works)
11. [Consent and privacy](#consent-and-privacy)
12. [Next steps](#next-steps)
13. [Common questions](#common-questions)

## What this does, in plain words

**Dubbing** means replacing the voice in a recording with the same words in another language. The hard part is timing: a translated line is often longer than the original. This program translates to fit, and speeds the voice up a little if it still runs over.

**You give it one thing:** a recording or a video. The sample, [samples/explainer.wav](samples/explainer.wav), is a 31-second Hindi lesson on how plants make food.

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | The recording becomes text, line by line, with the start and end of each line and who said it. | **Prisma**, Gnani's speech-to-text service |
| 2 | All the lines are translated together, each with a length limit. Lines that are too long are sent back to be shortened. | **Evon**, Gnani's AI writing model |
| 3 | Each line is spoken, with a different voice for each speaker. | **Timbre 3**, Gnani's text-to-speech service |
| 4 | The new voice is placed over the original, which stays very quiet underneath so music isn't lost. | None. It happens on your computer |

**You get:**

| You get | What it is |
|---|---|
| `explainer_en-IN.wav` | The dubbed audio. |
| `explainer_en-IN.srt` | Subtitles in the new language. |
| An `.mp4` | The dubbed video, when you start from a video. |

## Which languages does this work with?

The program works out the original language. You choose the new one with `--to`:

| From | To | What to expect |
|---|---|---|
| **Hindi** | **English** (`--to en-IN`) | **Recommended.** This is what the sample uses and what was tested. |
| Hindi | Tamil (`--to ta-IN`) | Tested with the sample. |
| Any language Prisma hears | `hi-IN`, `en-IN`, `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `pa-IN`, `bn-IN` or `gu-IN` | Not tested. |

**Always have a native speaker check the result** before you publish it.

**Why is the sample in Hindi?** A lot of Indian teaching video is made in Hindi first, and then needed in other languages.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [dub.py](dub.py) | **The program itself.** You run this. | No |
| [samples/explainer.wav](samples/explainer.wav) | **The sample recording**, 31 seconds. A Timbre 3 voice, not a real person. | No. Use your own instead ([how](#dub-your-own-video-or-recording)) |
| [samples/explainer.ref.txt](samples/explainer.ref.txt) | The sample's words, used by the test run. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. The dubbed audio, subtitles and video are saved here. Test runs are kept apart, in `out/dry-run`. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key. Videos also need ffmpeg ([how](#4-later-ffmpeg)).

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key, with LLM access

This is a password that lets the program use Gnani's services through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

Your key needs **LLM access**, so it can use Evon. If you're not sure, the program tells you on the first real run (see [If something goes wrong](#if-something-goes-wrong)). The test run in [Step 4](#step-4-do-a-test-run) doesn't need a key at all.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`050-cross-language-dubbing`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Later: ffmpeg

A free tool for audio and video. You need it to dub a video, and to squeeze a line that is still a little too long. **You don't need it for the first run.**

- **Windows:** run `winget install ffmpeg` in the terminal.
- **Mac:** install [Homebrew](https://brew.sh), then run `brew install ffmpeg`.

Afterwards, close the terminal, open a new one in this folder, and run [Step 1b](#step-1-make-a-private-python-space) again.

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

This reads [requirements.txt](requirements.txt) and downloads what's listed. It takes about a minute.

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

No quotes and no spaces. The lines that start with `#` are notes and advanced settings. **Leave them as they are.** Evon uses the same Gnani key, so there is nothing else to fill in. **Save the file and close the editor.**

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.
>
> **Skipped this step?** The first real run asks for your key, checks it and saves it in `.env` for you. Nothing shows while you paste, which is normal.

### Step 4: Do a test run

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. The timing and the subtitle file are made for real.

**Windows:**

```powershell
python dub.py samples/explainer.wav --to en-IN --dry-run
```

**Mac:**

```bash
python3 dub.py samples/explainer.wav --to en-IN --dry-run
```

**You should see** five lines, each with its start time:

```text
  (text is in hi-IN script, not en-IN; speaking it as hi-IN)
  (text is in hi-IN script, not en-IN; speaking it as hi-IN)
  (text is in hi-IN script, not en-IN; speaking it as hi-IN)
  (text is in hi-IN script, not en-IN; speaking it as hi-IN)
  (text is in hi-IN script, not en-IN; speaking it as hi-IN)
  transcribing: COMPLETED
  5 segments from hi-IN to en-IN
  [  0.0s] (preview line 0) आज हम प्रकाश संश्लेषण
  [  5.7s] (preview line 1) इसके लिए उन्हें सूरज
  [ 11.7s] (preview line 2) पत्तियों में क्लोरोफिल नाम
  [ 18.0s] (preview line 3) जड़ें मिट्टी से पानी
  [ 23.1s] (preview line 4) पत्तियों की सतह पर
Done: 5 of 5 lines fit their original time. Files in out\dry-run\dubbing: explainer_en-IN.wav, explainer_en-IN.srt
[dry run] 7 request(s), 190 characters, 31.2 s of audio, 1 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) The lines are the original words marked `(preview line ...)`, not a translation, and the dubbed audio has no new voice in it. **That's expected.**

### Step 5: Dub the sample for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python dub.py samples/explainer.wav --to en-IN
```

**Mac:**

```bash
python3 dub.py samples/explainer.wav --to en-IN
```

It sends the recording to Prisma as a job, which can wait in Gnani's queue for a few minutes, so leave it running. **You should see** the five lines in English with their start times, then how many fit their original time. On our run all five did. Evon's wording changes a little from run to run.

### Step 6: Listen to the dubbed version

Open the `out` folder inside this folder, then `dubbing`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **explainer_en-IN.wav** | The lesson in English, with the Hindi very quiet underneath. | Double-click to play. |
| **explainer_en-IN.srt** | English subtitles with times. | Open in any text editor, or add it to your video player. |

Open it from the terminal:

**Windows:**

```powershell
explorer out\dubbing
```

**Mac:**

```bash
open out/dubbing
```

### Step 7 (optional): Dub the sample into Tamil

**Windows:**

```powershell
python dub.py samples/explainer.wav --to ta-IN
```

**Mac:**

```bash
python3 dub.py samples/explainer.wav --to ta-IN
```

The files are called `explainer_ta-IN.wav` and `explainer_ta-IN.srt`.

## Make it your own

### Dub your own video or recording

1. **Copy the file into this folder.** Rename it `my_video.mp4`, or keep its name and change the command.
2. **For a video, install ffmpeg first** ([how](#4-later-ffmpeg)).
3. **Run it** with the language you want:

**Windows:**

```powershell
python dub.py my_video.mp4 --to te-IN
```

**Mac:**

```bash
python3 dub.py my_video.mp4 --to te-IN
```

You get `my_video_te-IN.mp4`. A recording can be up to about 40 minutes with ffmpeg, or about 5 minutes without it. Split anything over about 20 minutes into parts, because longer ones aren't tested.

### Settings you can add

| Add | What it does | Example |
|---|---|---|
| `--glossary` | Keeps names and terms the way you want them. | `--glossary "Gnani=Gnani, EMI=EMI, UPI=UPI"` |
| `--voices` | The voices for speaker 1, speaker 2 and so on. | `--voices "Devansh,Lakshmi"` |
| `--original-volume` | How loud the original stays, from 0 (gone) to 1. | `--original-volume 0` |
| `--from` | The original language, if the program guesses wrongly. | `--from hi-IN` |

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Match the voice to the speaker.

### Use the speaker's own voice

1. **Get the speaker's written consent.** This is a must.
2. **Cut a clean clip** of 10 to 30 seconds with only that person speaking, and save it as `my_clip.wav` in this folder.
3. **Run it:**

**Windows:**

```powershell
python dub.py my_video.mp4 --to te-IN --clone-voice my_clip.wav --i-have-consent
```

**Mac:**

```bash
python3 dub.py my_video.mp4 --to te-IN --clone-voice my_clip.wav --i-have-consent
```

## If something goes wrong

The program checks your files before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'numpy'`, `No module named 'requests'` or another `No module named ...` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `error: externally-managed-environment` (Mac) | `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `can't open file ... No such file or directory` | The terminal is in a different folder. | Open the terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) again. |
| `[notice] A new release of pip is available` | Nothing is wrong. | Ignore it. |
| `SSL: CERTIFICATE_VERIFY_FAILED` (Mac) | Python can't make secure connections yet. | Open **Finder > Applications**, then the Python folder, and double-click **Install Certificates.command**. Then run the command again. |
| `Error: GNANI_API_KEY is not set. ...` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Paste your key here and press Enter` | There is no key in `.env` yet, so the program is asking for it. | Paste your key and press **Enter**. Nothing shows as you paste. Or press **Ctrl + C** and do [Step 3](#step-3-add-your-api-key). |
| `Sorry, Gnani says this key is not valid ...` | The key was mistyped, or only part of it was copied. | Copy the whole key again from [app.gnani.ai](https://app.gnani.ai). |
| `Error: the Gnani API returned 401 ...` or `403` | The key is wrong or no longer active, or it has no access to this service. The rest of the line says which. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`, or ask Gnani to turn the service on. |
| `Error: the Gnani API returned 429 ...` | Too many requests at once. The program already tried again by itself. | Wait a minute and run the same command. |
| `Error: Evon returned 403. ...` (or `401`) | Your key has no access to Evon, or is no longer active. The rest of the line says which. | Ask Gnani to turn on LLM access for your key, or copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: the LLM call failed (...)` | Evon could not answer, or an advanced `LLM_` line in `.env` is wrong. | Wait a minute and run it again. If you changed an `LLM_` line, put it back as in [.env.example](.env.example). |
| `Error: the LLM did not return valid JSON. ...` | Evon's answer was cut short or badly formed. | Run the same command again. |
| A message that you could not reach the Gnani API | Your internet is off, or a company network is blocking the connection. | Check your connection, VPN or office proxy, then run it again. |
| `Error: file not found ...` | The file name is misspelled, or the file is in another folder. | Check the name and that the file is in this folder. |
| `Error: cloning a voice needs the speaker's consent ...` | You used `--clone-voice` without confirming consent. | Get the speaker's written consent, then add `--i-have-consent`. |
| `Error: unknown voice in --voices ...` | A voice name is misspelled. | Use names from [the 13 voices](#the-13-voices), with commas between them. |
| `CHECK line 5: Evon left ... in another script` | A word stayed in another language's letters after two more tries, so it may be said wrongly. | Listen to that line, or run the command again. |
| `Error: Evon did not translate line(s) ...` | Evon left out one or more lines. | Run the same command again. |
| `Error: transcription failed (...)` | Prisma could not read the recording. It is usually silent or damaged. | Play the file to check it. |
| `Error: this recording is over about 5 minutes, too big to send ...` | It needs ffmpeg to make it smaller, and ffmpeg isn't installed. | Install [ffmpeg](#4-later-ffmpeg), or cut the recording into parts under 5 minutes. |
| `Error: this recording is over about 40 minutes ...` | It is too long to send. | Cut it into parts and dub each one. |
| A message that ffmpeg is needed or not installed, or that says "see the README's Troubleshooting" (this section) | Videos, and recordings that aren't WAV files, need ffmpeg. | Install it ([how](#4-later-ffmpeg)). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
    V[Video or audio<br/>Hindi] --> P[Gnani Prisma v3.0 Batch<br/>timed segments]
    P -- segments +<br/>character limits --> E[Gnani Evon v3.5<br/>translate to fit]
    E -- too long? --> E
    E -- lines --> T[Gnani Timbre v3.0<br/>or cloned voice]
    T -- placed at original time --> M[Mix over original<br/>at 12% volume]
    M --> O[Dubbed .wav, .srt<br/>and .mp4]
```

Reading it left to right:

1. **Video or audio** is your file. The sound is taken out of a video first.
2. **Prisma** returns each line with its start, its end and its speaker.
3. **Evon** translates every line to a length limit. The arrow back to itself is a line that was too long.
4. **Timbre** speaks each line, or a cloned voice does if you have consent.
5. **Mix over original** puts each line where the original started.
6. **Dubbed .wav, .srt and .mp4** are your results.

## For developers: how the code works

The program is [dub.py](dub.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `budget()` | The character limit for a line, from its length in seconds. |
| `translate()` | Translates all lines in one request and sends back the ones that are too long or in the wrong script. |
| `small_mp3()` | Makes a long recording small enough to send. |
| `main()` | Runs the steps, fits each line to its time and mixes the result. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. For a video, the audio track is pulled out with ffmpeg and saved as a 16 kHz WAV. Prisma takes files up to 10 MB, so audio over about 5 minutes is then made into a 32 kbps MP3 (about 40 minutes fit). An audio file under 9.5 MB is sent as it is. It goes to Prisma v3.0 Batch with `with_diarization`.
2. Each segment's character limit is its length times about 13 to 15 characters a second, plus 10%.
3. `translate` sends all segments to Evon (`evon-v3.5`) in one JSON request with their limits. Any line more than 15% over, or with a word left in another Indian script, is sent back once. If a word is still in another script, that line is sent back one last time with the word named; if that fails too, a `CHECK line` message tells you.
4. Each line is spoken by Timbre (`timbre-v3.0`) in its speaker's voice. If it's longer than the slot, it is spoken again at speed 1.2, then stretched up to 1.25 times with ffmpeg if still long. With `--clone-voice`, the embedding comes from `POST /api/v1/tts/voice-clone/embeddings` and lines are spoken with it.
5. Lines are placed at their original start time (or just after the previous line if it ran long) over the original audio at 12% volume. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** All lines are translated in one JSON request with a character limit each, so the model sees the whole conversation; over-long lines go back once to be shortened.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **Cleaner background.** Run a music and vocals separation tool first and use only the music stem as the bed, so the original voice isn't heard underneath.
- **Lip-sync friendliness.** Lower the 1.1 factor in `budget()` so lines come out shorter than the original.
- **Many languages at once.** Loop over `--to` values and reuse the transcription and timing.
- **Review step.** Write the translated lines to a CSV, let a reviewer edit it, then render from the CSV.

### Before you use it for real

- **Consent.** Cloning needs `--i-have-consent`; keep the written consent with the project.
- **Review.** Have a native speaker check translations for brand terms and tone before publishing.
- **Long videos.** The upload limit stops recordings over about 40 minutes. Before that, all lines are translated in one request, which has not been tested on long videos, so for videos over about 20 minutes split them into parts.

### Test your changes

This copies the folder to a temporary place, runs the sample there as a test run, and prints `PASS` or `FAIL`. Nothing is sent to Gnani:

**Windows:**

```powershell
python tests/test_smoke.py
```

**Mac:**

```bash
python3 tests/test_smoke.py
```

Add `--live` to run it for real with your key. [TESTING.md](TESTING.md) lists what to check by hand.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `media` | required | video (MP4, needs ffmpeg) or audio file in the original language |
| `--to` | - | language to dub into, e.g. en-IN, ta-IN |
| `--from` | `indic-auto` | original language (default: detect) |
| `--voices` | `Devansh,Lakshmi,Prakash,Chetana` | Timbre voices for speaker 1, 2, ... (comma-separated) |
| `--clone-voice` | - | 5 to 30 s clean clip of the original speaker, to dub in their own voice |
| `--i-have-consent` | off | confirm the speaker agreed to having their voice cloned |
| `--glossary` | - | terms to keep or translate a set way, e.g. "Gnani=Gnani, EMI=EMI" |
| `--original-volume` | `0.12` | how loud the original stays underneath, 0 to 1 |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, Evon and Timbre |

`python dub.py --help` prints the same list.

## Consent and privacy

**Cloning a voice needs the speaker's written consent.** A voiceprint is personal data under India's Digital Personal Data Protection Act, so keep the consent with the project. Without `--i-have-consent`, the program refuses to clone. Only dub videos you have the right to change. The sample voices are Timbre 3 voices, not real people.

> **Last tested:** 21 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` on the sample files, Windows, Python 3.14. The sample was dubbed into English and Tamil.

## Next steps

Other Gnani cookbooks that build on this one:

- **SRT to timed voiceover**, if you already have translated subtitles
- **Subtitles for regional creators**, if you only need subtitles
- **Brand voice with voice cloning**, for a consent process around a cloned voice

## Common questions

- **Will the dubbed lines match the original timing?** Each line is translated to a length limit and sped up if needed; the run prints how many fit.
- **Can it use the original speaker's voice?** Yes, with `--clone-voice` and the speaker's written consent.
- **Which languages can I dub between?** From any language Prisma hears to any of Timbre's 10 languages.
- **Do I get subtitles?** Yes, an `.srt` in the new language, timed to the dubbed lines.
- **Do I need ffmpeg?** Only for video files and for stretching long lines. Audio-only WAV works without it.

<details>
<summary><strong>Full script</strong> (the whole of dub.py, for reading on the web)</summary>

```python dub.py
"""Cross-language dubbing: turn a video or recording in one Indian language into another.

  1. Gnani Prisma v3.0 Batch transcribes the original into timed segments, with speakers.
  2. Gnani Evon v3.5 translates each segment under a length limit worked out from how long
     the segment is, so the dubbed line fits the same time. Lines that come back too long
     are sent back once to be shortened.
  3. Gnani Timbre v3.0 speaks each line (or a consented cloned voice, with --clone-voice),
     at a faster speed if needed, and it is placed at the original segment's time.
  4. The original audio stays underneath at low volume, and you get dubbed audio, subtitles
     in the new language and, for videos (with ffmpeg), a dubbed MP4.

    python dub.py samples/explainer.wav --to en-IN --dry-run
    python dub.py samples/explainer.wav --to en-IN
    python dub.py my-video.mp4 --to ta-IN
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

import gnani

SAMPLE_RATE = 24000
MAX_UPLOAD = int(9.5 * 1024 * 1024)            # Prisma takes files up to 10 MB; stay a little under
CHARS_PER_SECOND = {"en-IN": 15.0}            # rough speaking rate at speed 1.0; others use 13
LANG_NAMES = {"hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
              "ml-IN": "Malayalam", "mr-IN": "Marathi", "pa-IN": "Punjabi", "bn-IN": "Bengali", "gu-IN": "Gujarati"}
VOICES = ["Devansh", "Lakshmi", "Prakash", "Chetana"]


def budget(seconds: float, lang: str) -> int:
    return max(10, int(seconds * CHARS_PER_SECOND.get(lang, 13.0) * 1.1))


def mock_translate(messages: list[dict]) -> str:
    data = json.loads(messages[-1]["content"].split("\n", 1)[1])
    return json.dumps({"lines": [{"id": d["id"], "text": f"(preview line {d['id']}) " + " ".join(d["text"].split()[:4])}
                                 for d in data]}, ensure_ascii=False)


def in_target_script(text: str, target: str) -> bool:
    """True if a translated line is written in the target language's script (English: Latin letters)."""
    script = gnani.main_script(text)
    return script is None or script == gnani._LANG_SCRIPT.get(target, script)


def stray_words(text: str, target: str) -> list[str]:
    """Words left in another Indian script, such as Hindi letters in a Telugu line. English words are fine."""
    want = gnani._LANG_SCRIPT.get(target)

    def stray(word: str) -> bool:
        scripts = {gnani._brahmic(ch)[0] for ch in word if ch not in "।॥"}
        return bool(scripts - {None, want})
    return [w for w in text.split() if stray(w)]


def translate(llm: gnani.LLM, segments: list[dict], target: str, glossary: str) -> dict[int, str]:
    """One call for all lines (context helps), then a second pass for lines over budget or not translated."""
    name = LANG_NAMES[target]
    system = (f"You translate video dialogue from any language into natural spoken {name} for dubbing. "
              f"Every line you return must be in {name}, never in the original language. Each line has a character "
              "limit so it fits the same time on screen: stay under it, shortening if needed, but keep the meaning. "
              "Keep names and technical terms. Write numbers the way they are spoken. "
              f"{('Glossary: ' + glossary + '. ') if glossary else ''}"
              'Return JSON: {"lines": [{"id": n, "text": "..."}]}')

    def ask(lines: list[dict], extra: str = "") -> dict[int, str]:
        reply = llm.chat_json([{"role": "system", "content": system + extra},
                               {"role": "user", "content": f"Translate these lines into {name}:\n"
                                                           + json.dumps(lines, ensure_ascii=False)}],
                              max_tokens=4000, temperature=0.2)
        return {int(l["id"]): str(l.get("text", "")).strip() for l in reply.get("lines", []) if "id" in l}

    out = ask([{"id": s["id"], "text": s["text"], "max_chars": s["budget"]} for s in segments])
    redo = [s for s in segments if len(out.get(s["id"], "")) > s["budget"] * 1.15
            or (not llm.dry_run and (not in_target_script(out.get(s["id"], ""), target)
                                     or stray_words(out.get(s["id"], ""), target)))]
    if redo:  # from the original text, so a line Evon left untranslated gets translated this time
        out.update(ask([{"id": s["id"], "text": s["text"], "max_chars": s["budget"]} for s in redo],
                       f" Last time some lines came back too long or not in {name}. Translate each into {name} "
                       "and keep it under its limit."))
    for s in segments if not llm.dry_run else []:  # one line at a time, naming the words that were left behind
        words = stray_words(out.get(s["id"], ""), target)
        if words:
            try:
                fixed = ask([{"id": s["id"], "text": out[s["id"]], "max_chars": s["budget"]}],
                            f" This line is already in {name} except for these words: {', '.join(words)}. Replace each with the "
                            f"{name} word, or spell it in {name} letters. Change nothing else.").get(s["id"], "")
            except gnani.GnaniError:  # the line can be used as it is, so don't lose the whole dub over it
                fixed = ""
            if fixed and in_target_script(fixed, target) and len(stray_words(fixed, target)) < len(words):
                out[s["id"]] = fixed
            words = stray_words(out[s["id"]], target)
        if words:
            print(f"  CHECK line {s['id'] + 1}: Evon left {', '.join(words)} in another script. Correct it before you publish.")
    still = [s["id"] for s in segments if not llm.dry_run and not in_target_script(out.get(s["id"], ""), target)]
    if still:
        raise gnani.GnaniError(f"Error: Evon did not translate line(s) {still} into {name}. Run it again, "
                               "or check LLM_MODEL in .env.")
    return out


def srt_time(s: float) -> str:
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Dub a video or recording into another Indian language with Gnani Prisma, Evon and Timbre.")
    p.add_argument("media", help="video (MP4, needs ffmpeg) or audio file in the original language")
    p.add_argument("--to", required=True, choices=gnani.LANGUAGES, help="language to dub into, e.g. en-IN, ta-IN")
    p.add_argument("--from", dest="source", default="indic-auto", help="original language (default: detect)")
    p.add_argument("--voices", default=",".join(VOICES), help="Timbre voices for speaker 1, 2, ... (comma-separated)")
    p.add_argument("--clone-voice", help="5 to 30 s clean clip of the original speaker, to dub in their own voice")
    p.add_argument("--i-have-consent", action="store_true", help="confirm the speaker agreed to having their voice cloned")
    p.add_argument("--glossary", default="", help='terms to keep or translate a set way, e.g. "Gnani=Gnani, EMI=EMI"')
    p.add_argument("--original-volume", type=float, default=0.12, help="how loud the original stays underneath, 0 to 1 (default 0.12)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, Evon and Timbre")
    return p


def small_mp3(wav: Path) -> Path:
    """Prisma takes files up to 10 MB: about 5 minutes of 16 kHz WAV, or about 40 minutes of this MP3."""
    if not gnani.have_ffmpeg():
        raise gnani.GnaniError("Error: this recording is over about 5 minutes, too big to send to Prisma as a WAV. Install "
                               "ffmpeg (see the README's Troubleshooting) so dub.py can make it smaller, or cut it into "
                               "parts under 5 minutes.")
    mp3 = wav.with_suffix(".mp3")
    done = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-ac", "1", "-b:a", "32k", str(mp3)],
                          capture_output=True, text=True)
    if done.returncode:
        raise gnani.GnaniError(f"Error: ffmpeg could not make an MP3 of {wav.name}: {done.stderr.strip()[:200]}")
    if mp3.stat().st_size > MAX_UPLOAD:
        raise gnani.GnaniError("Error: this recording is over about 40 minutes, too long for one Prisma upload (10 MB). "
                               "Cut it into parts and dub each part.")
    return mp3


def main() -> None:
    args = build_parser().parse_args()
    media = Path(args.media)
    if not media.is_file():
        raise gnani.GnaniError(f"Error: file not found: {media}")
    if args.clone_voice and not args.i_have_consent:
        raise gnani.GnaniError("Error: cloning a voice needs the speaker's consent. Get it in writing, then add --i-have-consent.")
    voices = [v.strip() for v in args.voices.split(",") if v.strip()]
    if any(v not in gnani.ALL_VOICES for v in voices):
        raise gnani.GnaniError(f"Error: unknown voice in --voices. Choose from: {', '.join(gnani.ALL_VOICES)}.")
    is_video = media.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm")
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "dubbing"
    out_dir.mkdir(parents=True, exist_ok=True)
    original, _ = gnani.load_audio(media, SAMPLE_RATE)              # video audio is read with ffmpeg
    client = gnani.Gnani(dry_run=args.dry_run)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_translate)

    upload = media
    if is_video or media.stat().st_size > MAX_UPLOAD:       # send a small 16 kHz WAV, not the whole video
        upload = out_dir / f"{media.stem}_audio.wav"
        gnani.write_wav(upload, gnani.resample(original, SAMPLE_RATE, 16000), 16000)
        if upload.stat().st_size > MAX_UPLOAD:                     # over about 5 minutes: make an MP3 of it
            upload = small_mp3(upload)
        ref = gnani.ref_text_for(media)
        if ref:
            upload.with_name(upload.stem + ".ref.txt").write_text(ref, encoding="utf-8")
    job = client.batch_submit(files=[upload], config=client.batch_config(language=args.source, diarize=True, num_speakers=2))
    client.batch_wait(job, on_progress=lambda s: print(f"  transcribing: {s.get('status')}"))
    results, failed = client.batch_results(job)
    if not results:
        raise gnani.GnaniError(f"Error: transcription failed ({failed[0].get('error_message') if failed else 'no detail'}).")
    segments = []
    for i, seg in enumerate(sorted(results[0].get("segments", []), key=lambda s: s.get("start_time", 0))):
        start, end = float(seg.get("start_time", 0)), float(seg.get("end_time", 0))
        speaker = gnani.speaker_index(seg)          # Prisma counts speakers from 1; None = silence
        if speaker is not None and end > start:
            segments.append({"id": i, "start": start, "end": end, "speaker": speaker,
                             "text": seg["text"].strip(), "budget": budget(end - start, args.to)})
    print(f"  {len(segments)} segments from {results[0].get('language_code')} to {args.to}")
    lines = translate(llm, segments, args.to, args.glossary)

    embedding = client.clone_embedding(args.clone_voice) if args.clone_voice else None
    track = gnani.silence(len(original) / SAMPLE_RATE, SAMPLE_RATE)
    cursor, srt, fitted, overflow = 0.0, [], 0, 0
    for s in segments:
        text = lines.get(s["id"], "").strip()
        if not text:
            continue
        slot = s["end"] - s["start"]
        if embedding:
            clip = client.tts_cloned(text, embedding, SAMPLE_RATE)
        else:
            voice = voices[s["speaker"] % len(voices)]
            clip = client.tts_pcm(text, voice, args.to, 1.0, SAMPLE_RATE)
            if len(clip) / SAMPLE_RATE > slot * 1.05:
                clip = client.tts_pcm(text, voice, args.to, 1.2, SAMPLE_RATE)
        dur = len(clip) / SAMPLE_RATE
        if dur > slot * 1.05 and gnani.have_ffmpeg():
            clip = gnani.ffmpeg_tempo(clip, SAMPLE_RATE, min(1.25, dur / slot))
            dur = len(clip) / SAMPLE_RATE
        start = max(s["start"], cursor)
        fitted += dur <= slot * 1.05
        overflow += dur > slot * 1.05
        track = gnani.mix_at(track, clip, start, SAMPLE_RATE)
        cursor = start + dur + 0.05
        srt.append(f"{len(srt) + 1}\n{srt_time(start)} --> {srt_time(start + dur)}\n{text}\n")
        print(f"  [{s['start']:5.1f}s] {text}")

    bed = original.astype(np.float32) * args.original_volume
    n = max(len(track), len(bed))
    mix = np.pad(track.astype(np.float32), (0, n - len(track))) + np.pad(bed, (0, n - len(bed)))
    dubbed = np.clip(mix, -32768, 32767).astype(np.int16)
    stem = f"{media.stem}_{args.to}"
    gnani.write_wav(out_dir / f"{stem}.wav", dubbed, SAMPLE_RATE)
    (out_dir / f"{stem}.srt").write_text("\n".join(srt), encoding="utf-8")
    made = [f"{stem}.wav", f"{stem}.srt"]
    if is_video:
        if gnani.have_ffmpeg():
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(media.resolve()), "-i", f"{stem}.wav",
                                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", f"{stem}.mp4"],
                               cwd=out_dir, capture_output=True, text=True)
            made.append(f"{stem}.mp4" if r.returncode == 0 else "video skipped (ffmpeg error)")
        else:
            made.append("video skipped: ffmpeg not installed")
    print(f"Done: {fitted} of {fitted + overflow} lines fit their original time. Files in {out_dir}: {', '.join(made)}")
    gnani.print_usage(client.usage, args.dry_run)


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
