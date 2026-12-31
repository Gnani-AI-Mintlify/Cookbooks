# Edit a podcast from its transcript

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Edit a podcast from its transcript with Gnani's Prisma speech-to-text: turn your recording into text, delete the words or lines you don't want, run one command, and get the audio back without them.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 43 seconds, with two before-and-after pairs. The first pair cuts Rohan's phone call, the word "basically" and Nisha's question about the microphone. The second cuts "and honestly" and a repeated "we learnt".

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Indian English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the sample. To use an MP3 or a phone recording, [ffmpeg](https://ffmpeg.org/download.html) (free). |

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [What it can and can't cut](#what-it-can-and-cant-cut)
3. [Which languages does this work with?](#which-languages-does-this-work-with)
4. [What's in this folder](#whats-in-this-folder)
5. [Before you start (one time only)](#before-you-start-one-time-only)
6. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
7. [Run it, step by step](#run-it-step-by-step)
8. [Make it your own](#make-it-your-own)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Privacy](#privacy)
13. [Questions people ask](#questions-people-ask)
14. [Next steps](#next-steps)

## What this does, in plain words

Nisha hosts a made-up podcast, *Small Shop Stories*. In this episode her guest Rohan talks about his bakery. His phone rings, she asks if the microphone is on, and he starts one sentence twice.

**You give it:** a recording you already have. (To make a podcast from a written script, see cookbook 17.)

| Step | Who does it | What happens |
|---|---|---|
| 1. Write down | **Prisma**, Gnani's speech-to-text service (it turns speech into written text) | The program splits the recording at its pauses. Prisma writes down each piece, and each becomes one line of text. |
| 2. Delete | **You** | You open the text file and delete words or whole lines. |
| 3. Cut | **The program** | The same words are cut out of the sound. |
| 4. Check | **Prisma again** | Prisma listens to each place where two pieces were joined. The program compares what it hears with the text you kept. |

**You get:**

| You get | What it is |
|---|---|
| `transcript.txt` | The text you edit. |
| `edited.wav` | Your recording without the parts you deleted. |
| `joins/` | A few seconds around each cut, so you can listen to just those. |
| `cut_list.csv` | Every cut: where it was, what went, and what Prisma heard afterwards. Opens in Excel. |

**Your recording is never changed.** The program only reads it, and saves the result as a new file. The voices you keep are your own recording, not an AI copy.

## What it can and can't cut

| You delete | What happens |
|---|---|
| **A whole line** | Always works. A line normally starts and ends at a pause, so the cut falls in silence. After more than 27 seconds of talk without a pause, a line is split at the quietest moment instead, so listen to that join. |
| **Words inside a line** | Works when the program can find where one word ends and the next begins. **If it can't, it stops, names the words and writes no audio.** You then delete a little more, or put the words back. |
| **Part of a word** | Not possible. |

**Why isn't every word possible?** Prisma tells you what was said, but not when each word was said. So the program looks for a quiet moment between the two words, and asks Prisma to listen to the sound before it and after it. It cuts there only if both sides have the right words. In "learnt to", people say one "t" for both words, so there is no place to cut.

**It also can't:**

- **Add, change or move words.** It can only cut. If you type a new word, it stops and tells you which one.
- **Remove an "um" that isn't in the transcript.** Prisma leaves some of them out: in a short trial it wrote down one "um" and skipped an "uh" and an "umm". A skipped one stays in the sound, and there is nothing in the text to delete.
- **Separate two people talking at once.** Cutting one cuts both.
- **Find pauses under music.** Edit the voice recording before you add music.

## Which languages does this work with?

| Your podcast is in | Add to the `transcribe` command | What to expect |
|---|---|---|
| Indian English | Nothing, or `--language en-IN` | **Recommended.** This is what the sample uses and what was tested. |
| Hindi | `--language hi-IN` | Tested once, on a 10-second recording with one line cut and two words cut inside another. |
| Another language Prisma knows, such as Tamil (`ta-IN`) or Marathi (`mr-IN`) | Its code, from the [list of languages](https://docs.gnani.ai/api/STT/languages) | **Not tested.** |

**Was it tested on real people?** No. The practice recording uses Timbre 3 voices (Timbre 3 is Gnani's text-to-speech service) with a little hiss added. Real speech has more overlaps and noise, so expect more words it can't cut and more joins to listen to.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [edit_podcast.py](edit_podcast.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [sample_podcast.wav](sample_podcast.wav) | **The practice recording:** 47 seconds, with mistakes to cut. Nisha and Rohan are Timbre 3 voices, not real people. | No. Use your own instead ([how](#use-your-own-recording)) |
| [sample_edit.txt](sample_edit.txt) | The practice transcript with the mistakes already deleted, for the test run. | No |
| [sample_prisma.json](sample_prisma.json) | What Prisma heard on a real run, saved so the test run can replay it. | No |
| [sample_podcast.json](sample_podcast.json) | The words of the practice recording. | Only to make a different one ([how](#make-a-different-practice-recording)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like. | No |
| `out/` | Appears after your first run. The transcript and the edited audio are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's services through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. The test run in [Step 4](#step-4-do-a-test-run) doesn't need it.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`091-edit-podcast-from-transcript`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**Windows:** PowerShell blocks this command by default, so first run **one** of these two. If you already ran Option B before, go straight to the command that switches it on.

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

**You should see** a line starting with `Successfully installed`. A `[notice]` about a new version of pip may follow it. You can ignore it.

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

This does the whole edit against a pretend version of Gnani's service on your own computer. **Nothing is sent to Gnani.**

**4a. Write the transcript:**

**Windows:**

```powershell
python dry_run.py edit_podcast.py transcribe --out out/test
```

**Mac:**

```bash
python3 dry_run.py edit_podcast.py transcribe --out out/test
```

**You should see** the practice recording as text. Each line has a number and the time it starts:

```text
  sample_podcast.wav: 00:47 long, 24000 Hz, 1 channel(s)
  [  1 00:00] Welcome to small shop stories.
  [  2 00:02] I'm Nisa
  ...
  [ 21 00:45] And thank you for listening
Saved 21 lines to out\test\transcript.txt. Prisma audio: 43.3 s.
[dry run] 21 request(s), 0 characters
```

The `[dry run]` line counts messages to the pretend service. Nothing was sent to Gnani, and no credit was used.

**4b. Cut the audio,** using a transcript that is already edited for you ([sample_edit.txt](sample_edit.txt)):

**Windows:**

```powershell
python dry_run.py edit_podcast.py cut --transcript sample_edit.txt --out out/test
```

**Mac:**

```bash
python3 dry_run.py edit_podcast.py cut --transcript sample_edit.txt --out out/test
```

**You should see** five cuts:

```text
  cut  1  line 8-9    00:13   4.45s  ok      Sorry, can we stop for a second? / My phone is ringing
  cut  2  line 10     00:20   0.64s  listen  basically
  ...
  Listen to joins/join_02.wav (line 10): the words run together here
Saved out\test\edited.wav: 00:47 is now 00:37. 5 cut(s), 4 checked ok. Prisma audio: 38.3 s.
[dry run] 12 request(s), 0 characters
```

The pretend service replays what Prisma heard on a real run. `listen` means "play this cut yourself", and it is expected here. A join is the place where two kept pieces meet.

The cutting is real, so you can already hear the result: open the `out` folder, then `test`, and double-click `edited.wav`. (On a Mac the folders are shown with `/`.) If you run Step 4 twice, the second run says `0 request(s)`, because the answers are already saved.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**5a. Write the transcript.** This takes about 30 seconds:

**Windows:**

```powershell
python edit_podcast.py transcribe
```

**Mac:**

```bash
python3 edit_podcast.py transcribe
```

**You should see** the same kind of list as in Step 4a. It is saved as `transcript.txt` in the `out` folder.

**5b. Open the transcript:**

**Windows:**

```powershell
notepad out\transcript.txt
```

**Mac:**

```bash
open -e out/transcript.txt
```

**Now delete what you don't want to hear:**

- Delete the **whole lines** 8, 9, 11, 12 and 14 (the phone, the microphone and "And honestly").
- In line 10, delete the word `basically`.
- In line 16, delete the words `we learnt`, so it says `[16 00:33] After that`. When someone starts a sentence twice, cut the first try.

**Leave the `[number time]` at the start of every line you keep. Save the file and close the editor.** Don't correct the spelling: "Nisa" in line 2 is a slip by Prisma. The transcript is only for finding things, so it doesn't matter.

**5c. Cut the audio.** This takes about 20 seconds:

**Windows:**

```powershell
python edit_podcast.py cut
```

**Mac:**

```bash
python3 edit_podcast.py cut
```

**You should see:**

```text
  cut  1  line 8-9    00:13   4.45s  ok      Sorry, can we stop for a second? / My phone is ringing
  cut  2  line 10     00:20   0.64s  listen  basically
  cut  3  line 11-12  00:22   3.31s  ok      Wait / Is this microphone even on?
  cut  4  line 14     00:29   1.11s  ok      And honestly.
  cut  5  line 16     00:33   0.71s  ok      we learnt.
  Listen to joins/join_02.wav (line 10): the words run together here
Saved out\edited.wav: 00:47 is now 00:37. 5 cut(s), 4 checked ok. Prisma audio: 38.3 s.
```

**How to read a line:** the lines that were cut, when it was in the recording, how much sound went, the check, and the words.

| Check | What it means |
|---|---|
| `ok` | Prisma heard the words you kept around this cut, and none that you deleted. |
| `listen` | Play this one yourself. The `Listen to` line under the list says why: Prisma heard something different, or the two words run together with no silence between them. |

### Step 6: Listen to your result

Open the `out` folder inside this folder. You'll find:

| File | What to do with it |
|---|---|
| `edited.wav` | Double-click to play. This is your edited podcast. |
| `joins/` | Double-click each `join_01.wav`, `join_02.wav` and so on. Each one plays about 2 seconds before a cut and 2 seconds after it. |
| `cut_list.csv` | Open it in Excel. It has one row per cut. |
| `transcript.txt` | Your edited text. Keep it if you may want to edit again. |
| `work.json` | The program's own notes. Leave it there: thanks to it, nothing is sent to Prisma twice. |

**Listen to every join before you publish.** Prisma checks the words. It can't tell you if a breath sounds odd or if the soft end of a word is missing.

**Want to change something?** Edit `transcript.txt` again and run Step 5c again. Every run starts from your original recording, so cuts don't pile up. To start over with the full text, run Step 5a again. Your edited text is kept under a new name, such as `transcript_20261230-161500.txt`.

## Make it your own

### Use your own recording

1. **Get a 16-bit WAV file.** Most recording programs can export one. If you have an MP3, an M4A or a video, turn it into one with ffmpeg (the same command on Windows and Mac):

   ```text
   ffmpeg -i my_podcast.m4a -c:a pcm_s16le my_podcast.wav
   ```

2. **Put it in this folder** and write its transcript:

   **Windows:**

   ```powershell
   python edit_podcast.py transcribe --audio my_podcast.wav --out out/my_podcast
   ```

   **Mac:**

   ```bash
   python3 edit_podcast.py transcribe --audio my_podcast.wav --out out/my_podcast
   ```

3. **Edit** `out/my_podcast/transcript.txt` as in Step 5b.
4. **Cut**, with the same recording and the same folder:

   **Windows:**

   ```powershell
   python edit_podcast.py cut --audio my_podcast.wav --out out/my_podcast
   ```

   **Mac:**

   ```bash
   python3 edit_podcast.py cut --audio my_podcast.wav --out out/my_podcast
   ```

| Good to know | |
|---|---|
| **Quality** | Mono or stereo, at any sample rate. The edited file has the same quality as yours. |
| **Length** | An hour of talk is over 1,000 lines. Prisma writes down about one line a second, so allow 20 to 40 minutes. If it stops halfway, run the same command again and it carries on. |
| **Try a short piece first** | `ffmpeg -i my_podcast.wav -t 120 -c:a pcm_s16le short.wav` saves the first 2 minutes. |
| **Use one folder per recording** | Give each one its own `--out`. |

### Get shorter or longer lines

A new line starts after 0.35 seconds of quiet. To get shorter lines, which are easier to cut whole, lower it with `--pause 0.2`. If sentences are chopped into too many lines, raise it with `--pause 0.6`. Add it to the `transcribe` command.

### When it says a cut would clip a word

The message names the words. Try these, in this order:

1. **Delete one more word** next to them, so the cut moves to a different gap.
2. **For a repeat, delete both copies** if you can do without the words. When the same words come twice in one line, the program always cuts the first copy, whichever one you delete.
3. **Delete the whole line**, or put the words back.

### Make a different practice recording

You only need this to change what Nisha and Rohan say. Edit [sample_podcast.json](sample_podcast.json), then run:

**Windows:**

```powershell
python edit_podcast.py make-sample --out out/my_sample.wav
```

**Mac:**

```bash
python3 edit_podcast.py make-sample --out out/my_sample.wav
```

Each line has `who` speaks, the `text`, and the `gap` of quiet after it, in seconds. The voices are set at the top, under `voices`: Nisha is Shivani and Rohan is Avinash. You can use any name in the `VOICES` list near the top of `edit_podcast.py`. The sample is 564 characters.

The test run and `sample_edit.txt` only fit the recording that comes with this cookbook. For your new one, run `transcribe` and `cut` for real, with `--audio out/my_sample.wav` and its own `--out` folder.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'numpy'`, `'dotenv'` or `'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Prisma returned 401: ...` or `403` | Prisma did not accept the key. | Check the key in `.env`, or copy a fresh one from [app.gnani.ai](https://app.gnani.ai). |
| `Retrying (1 of 3): Prisma returned 429. Waiting 2s.` | Prisma takes about one request a second, and something else is using your key too. | Nothing. The program tries again by itself. |
| `Error: Prisma returned 429 on all 4 tries. Try again in a minute. What was done so far is saved.` (or `503`, or `Could not reach Prisma`) | Prisma was busy, or your internet dropped. | Wait a minute and run the same command again. It carries on from where it stopped. |
| `Error: 1 cut(s) would clip a word, so no audio was written: ...` | Two words run into each other, so there is no clean place to cut. | See [When it says a cut would clip a word](#when-it-says-a-cut-would-clip-a-word). |
| `Error: transcript.txt, line [10]: 'big' was added or changed. This program can only cut. ...` | You typed a new word, or corrected one. | Put the line back as the message shows it, then only delete. |
| `Error: transcript.txt, line [10]: words were moved or repeated. ...` | The words are in a different order. | Same as above. |
| `Error: transcript.txt, line [2]: words were added: ...` | You typed words on a line where none were heard. | Put `(no words heard)` back, or delete the row. |
| `Error: transcript.txt, row 9 has no [number time] at the start: ...` | The `[5 00:08]` part was deleted, or a row was split in two. | Put it back, or delete the whole row. |
| `Error: transcript.txt, row 9: there is no line [50] in this recording. ...` | A number was changed. | Put the right number back. |
| `Error: transcript.txt, row 27: line [3] is repeated or was moved. ...` | A row was copied or moved. | Keep the rows in their order. The program can't move audio. |
| `Error: Nothing was deleted in transcript.txt, so there is nothing to cut. ...` | The file wasn't saved, or nothing was deleted. | Save it in the editor and run it again. |
| `Error: Every line in transcript.txt was deleted, so there would be no audio left.` | No lines are left. | Run `transcribe` again for a fresh copy. |
| `Error: The transcript in out came from a test run. Run the transcribe command again, then edit the new transcript.` | The test run's pretend answers are in that folder. | Run `transcribe` for real with the same `--out`, then `cut`. |
| `Error: out holds the answers of a real run. Give the test its own folder, for example --out out/test.` | A test run would replace answers you paid for. | Add `--out out/test` to the test command. |
| `Error: There is no transcript in out yet. Run the transcribe command first, with the same --out.` | `cut` looked in a folder with no transcript. | Use the same `--out` in both commands. |
| `Error: The transcript was not finished. Run the transcribe command again. ...` | `transcribe` stopped halfway. | Run it again. |
| `Error: b.wav is not the recording this transcript was made from (a.wav). ...` | The recording is a different one, or it changed since. | Pass the right file with `--audio`, or run `transcribe` again. |
| `Error: The recording is edited.wav in the --out folder, and it would be replaced. Pass another --out.` | You are editing an edited file again. | Add another folder, like `--out out/round2`, to both commands. |
| `Error: my_podcast.mp3 is not a .wav file. Convert it first: ...` | The program reads WAV files only. | Run the ffmpeg command in the message. |
| `Error: my_podcast.wav is 24-bit. Convert it to 16-bit: ...` (or `could not be read. Convert it to a 16-bit WAV: ...`) | It is another kind of WAV, or another kind of file with a `.wav` name. | Run the ffmpeg command in the message. |
| `Error: No pauses found: the recording is silent, or has music or steady noise all the way through. ...` | There is nothing to tell speech from quiet. | Use the voice recording from before music was added. |
| `Error: The recording is empty or shorter than 1 second.` | There is almost no sound in the file. | Check that you exported the right file. |
| `Error: Prisma heard no words in my_podcast.wav. ...` | The language is wrong, or nobody speaks. | Set `--language`, for example `hi-IN`. |
| `Error: --pause 9.0 is out of range. Use a number of seconds from 0.15 to 3.` | `--pause` is too big or too small. | Try `--pause 0.35`. |
| `Error: File not found: my_podcast.wav` | The name or the folder is wrong. | Check that the recording is in this folder. |
| `PermissionError` or `Permission denied` for `cut_list.csv` or `edited.wav` | The file is open in Excel or a player. | Close it and run `cut` again. |
| `Error: sample_podcast.wav is the sample that comes with this cookbook, so it was not replaced. ...` | You ran `make-sample` without `--out`. Nothing was sent. | Add `--out out/my_sample.wav`. To replace it on purpose, add `--force`. |
| `Error: 'Asha' has no voice. Add them under "voices" in sample_podcast.json.` | A speaker in `lines` isn't in the list of voices. | Add the name and a voice. |
| `Error: 'Shivni' (Nisha) is not a voice this cookbook uses. Choose one of: ...` | A voice is misspelled. | Copy a name from the message. |
| `Error: Unknown audio tag(s) ['pause'] in ...` | A word in `<...>` isn't a tag Timbre 3 knows. | Use `<pauses>`, or take it out. |
| `Expecting ',' delimiter` or another `Expecting ...` message | [sample_podcast.json](sample_podcast.json) has a missing or extra comma or quote. The line is in the message. | Fix that line. A comma goes between items, but not after the last one. |
| `Error: Missing field 'who' in an input file. ...` | A line in that file has no `who` or `text`. | Add it. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[your recording] --> B[find the pauses]
  B --> C[Prisma:<br/>words of<br/>each line]
  C --> D[transcript.txt]
  D --> E[you delete<br/>words or lines]
  E --> F[find where<br/>to cut]
  F -- between lines --> G[middle of<br/>the pause]
  F -- between words --> H[quiet gap,<br/>checked by Prisma<br/>on both sides]
  H -- no clean gap --> E
  G --> I[join what is left]
  H --> I
  I --> J[Prisma listens<br/>to each join]
  J --> K[edited.wav]
```

Reading it left to right:

1. **Find the pauses.** The program measures how loud the recording is, 200 times a second. A quiet stretch of 0.35 seconds ends a line.
2. **Prisma** writes down each line.
3. **You delete** words or lines in `transcript.txt`.
4. **Find where to cut.** For a whole line, that is the middle of the pauses around it. For words, it is a gap that Prisma has checked from both sides.
5. **Join what is left.** Each side of a join fades for 8 thousandths of a second, so it doesn't click.
6. **Prisma listens to each join,** and the program compares the words with your text.

## For developers: how the code works

Everything is in one file, [edit_podcast.py](edit_podcast.py). Prisma is called in `transcribe()` and Timbre 3 in `TimbreClient.synthesize()`. Tuning values are in capitals above the code that uses them, such as `PAD_S`, `GAP_DB` and `SAMPLE_RATE`. The main pieces:

| Part of the file | What it does |
|---|---|
| `gnani-key`, `timbre-client`, `timbre-tags`, `keep-edits` blocks | Shared by every cookbook: reading the key, the Timbre 3 client (used by `make-sample` only), the allowed tags, and `save_text()`, which keeps a copy of a file someone edited. |
| `read_recording()`, `loudness()`, `find_lines()` | Read the WAV and split it at its pauses. |
| `transcribe()`, `Listener` | One Prisma REST request, with retries. `Listener.hear()` asks what is said in some parts of the recording and keeps every answer. |
| `join()`, `parts_left()` | Copy the kept parts one after the other, with fades. |
| `deleted_runs()`, `read_edits()` | Work out what was deleted, and refuse anything else. |
| `quiet_gaps()`, `small_dips()`, `find_gap()` | Find the place between two words. |
| `plan_cuts()`, `check_joins()`, `cut_audio()` | All the cuts, the check of each join, and the output files. |
| `write_transcript()`, `cut_audio()`, `make_sample()` | The functions behind the `transcribe`, `cut` and `make-sample` commands. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that replays `sample_prisma.json`. `python dry_run.py selftest` checks the edit rules and that kept sound is unchanged. |

### Timing: what Prisma returns

Prisma v3.0 has no word times. [Batch](https://docs.gnani.ai/api/STTBatch/Get_Job_Files) returns `start_time` and `end_time` for each segment, and [REST](https://docs.gnani.ai/api/STT/speech-to-text) returns only text (docs read on 30 Dec 2026). A segment is too coarse for removing a word, so the program makes its own segments: `find_lines()` cuts the recording at pauses, and one REST request per piece gives its words. The time of each piece is then known to 5 ms.

A piece longer than 27 s is split at its quietest moment, because one REST request takes up to 30 s. A piece ends 80 ms after the loudness drops, so soft word endings stay with their line.

### Find the gap between two words

`find_gap(listener, line, k)` returns the sample between word `k-1` and word `k`:

```python
before = listener.hear([(line["start"], at)])
if matches(before, words[:k], -1):
    if matches(listener.hear([(at, line["end"])]), words[k:], 0):
        return at, tight
    continue
```

1. Guess the position from the length of the words.
2. Take the nearest gap that is 15 dB quieter than the speech (`GAP_DB`), with a preference for long gaps. The silence inside a "t" or a "k" is short.
3. Listen to the line up to that gap. Too few words means the cut is too early, too many means too late, so the search narrows.
4. When the words before the gap match, listen to the rest. Both sides must match, and the word next to the cut has the strictest test.
5. After six quiet gaps (`MAX_TRIES`), try small dips of 3 dB (`DIP_DB`). In "basically no" the sound never stops. A cut like that is marked `tight` and always gets `listen`.

If nothing passes, `plan_cuts()` collects the words and stops before any audio is written. A file with only some of the cuts could be published by mistake.

**What the check can miss.** Speech-to-text repairs what it hears, so a word with a faint missing ending can still pass. That is why the program writes `joins/`.

### Read the edits

`deleted_runs()` finds the fewest runs of deleted words that turn the old line into the new one. If two answers are equal, it deletes the earlier words: for "we learnt we learnt to" with one "we learnt" left, the first try goes. Capitals and punctuation are ignored, so `So we` for `So, um, we` is fine. If no answer exists, a word was added, changed or moved, and `read_edits()` refuses the file.

### Nothing is sent twice

Each clip is named after its position in the recording, such as `clip_450600-498120.wav`. `work.json` keeps the answer for every clip, with a SHA-256 of the recording. The same clip is never sent again for the same recording and language, so a run that stopped carries on, and a second `cut` sends only what is new. Answers from a test run are marked `test_run`, and a real run never uses them.

### Commands and options

The program has three commands.

`transcribe`: write the transcript you will edit.

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `sample_podcast.wav` | Your recording, a 16-bit WAV |
| `--out` | `out` | Folder for the transcript and `work.json` |
| `--language` | `en-IN` | The language spoken |
| `--pause` | `0.35` | Seconds of quiet that start a new line, from 0.15 to 3 |

`cut`: cut what you deleted out of the audio.

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `sample_podcast.wav` | The same recording |
| `--out` | `out` | The same folder. `edited.wav`, `cut_list.csv` and `joins/` are replaced on each run |
| `--transcript` | `transcript.txt` in `--out` | The edited transcript |

`make-sample`: voice the practice recording with Timbre 3.

| Option | Default | Meaning |
|---|---|---|
| `--script` | `sample_podcast.json` | Who says what, in which voice |
| `--out` | `sample_podcast.wav` | Where to save it. If the sample is already there, the program stops instead of replacing it |
| `--force` | off | Replace the sample that comes with this cookbook |

Defaults are found next to the script, so it runs from any folder.

## Privacy

Your recording is sent to Gnani's Prisma service in short pieces. Everything it hears is saved on your computer in `work.json`, **including the words you cut**, and `cut_list.csv` lists them too. If you cut something private, share only `edited.wav`, not the `out` folder.

Tell your guests that the recording will be edited, and don't cut an answer in a way that changes what they meant.

> **Last tested:** 30 Dec 2026 with `prisma-v3.0` and `timbre-v3.0`, Python 3.14. Tested on recordings voiced by Timbre 3, not on real people.

## Questions people ask

**Can I edit a podcast by editing its transcript?** Yes. Delete words or lines in `transcript.txt`, run the `cut` command, and the same parts are gone from the audio.

**Does it change my original recording?** No. The result is a new file, `edited.wav`.

**Does it use an AI copy of my voice?** No. It only cuts your recording. It can't say new words.

**Can it remove filler words like "um" from a podcast?** Only the ones Gnani's Prisma speech-to-text writes down. It leaves some out, and those stay in the audio.

**Can I use an MP3?** Convert it to a WAV first, with the ffmpeg command in [Use your own recording](#use-your-own-recording).

## Next steps

Other Gnani cookbooks that go well with this one:

- **Podcast production pipeline** (17), to make an episode from a written script, with music and chapters
- **Transcripts for hour-long hybrid meetings** (21), to get a transcript that says who spoke
- **Anonymise recorded calls for sharing** (45), to replace names and numbers in a recording instead of cutting them

<details>
<summary><strong>Full script</strong> (the whole of edit_podcast.py, for reading on the web)</summary>

```python edit_podcast.py
"""Edit a podcast from its transcript: delete words or lines in the text, and get the audio back without them.

Uses Prisma (speech-to-text) to write the transcript and to check every cut.

Make the practice recording again (Timbre 3 voices; it comes with this cookbook):
    python3 edit_podcast.py make-sample --out out/sample_podcast.wav
Write the transcript:
    python3 edit_podcast.py transcribe --audio sample_podcast.wav --out out
Delete what you don't want in out/transcript.txt, save it, then cut the audio:
    python3 edit_podcast.py cut --audio sample_podcast.wav --out out
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import time
import unicodedata
import wave
from difflib import SequenceMatcher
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


# ---------------------------------------------------------------------------
# Reading the recording, and finding the pauses in it
# ---------------------------------------------------------------------------

HOP_S = 0.005  # loudness is measured every 5 ms
MAX_CLIP_S = 28  # one Prisma request takes up to 30 s
PAD_S = 0.08  # soft starts and endings of words are quieter than the threshold, so keep a little around each line
FADE_S = 0.008  # each side of a join fades for 8 ms, so it doesn't click


def read_recording(path: Path) -> tuple[np.ndarray, int]:
    """The samples as (frames, channels), and the sample rate. The file is only ever read."""
    if path.suffix.lower() != ".wav":
        raise ValueError(f"{path.name} is not a .wav file. Convert it first: ffmpeg -i {path.name} -c:a pcm_s16le {path.stem}.wav")
    try:
        with wave.open(str(path)) as w:
            if w.getsampwidth() != 2:
                raise ValueError(f"{path.name} is {8 * w.getsampwidth()}-bit. Convert it to 16-bit: "
                                 f"ffmpeg -i {path.name} -c:a pcm_s16le {path.stem}_16bit.wav")
            rate, channels, data = w.getframerate(), w.getnchannels(), w.readframes(w.getnframes())
    except (wave.Error, EOFError):
        raise ValueError(f"{path.name} could not be read. Convert it to a 16-bit WAV: "
                         f"ffmpeg -i {path.name} -c:a pcm_s16le {path.stem}_16bit.wav") from None
    samples = np.frombuffer(data, dtype="<i2")
    return samples[:len(samples) - len(samples) % channels].reshape(-1, channels), rate


def loudness(samples: np.ndarray, rate: int) -> np.ndarray:
    """Loudness in dB (0 is the loudest possible) for every 5 ms, over all channels."""
    hop = round(rate * HOP_S)
    frames = len(samples) // hop
    level = np.empty(frames)
    for i in range(0, frames, 20000):  # a piece at a time, so a long recording doesn't fill the memory
        block = samples[i * hop:min(frames, i + 20000) * hop].astype(np.float64) / 32768
        level[i:i + 20000] = (block ** 2).reshape(-1, hop * samples.shape[1]).mean(axis=1)
    return 10 * np.log10(level + 1e-8)


def smooth(db: np.ndarray, frames: int) -> np.ndarray:
    return np.convolve(np.pad(db, frames // 2, mode="edge"), np.ones(frames) / frames, mode="valid")[:len(db)]


def find_lines(samples: np.ndarray, rate: int, pause_s: float) -> list[dict]:
    """Split the recording at its pauses. Each line has its start and end, and the points halfway into the pauses around it."""
    hop = round(rate * HOP_S)
    if len(samples) < rate:
        raise ValueError("The recording is empty or shorter than 1 second.")
    db = smooth(loudness(samples, rate), 5)
    quiet, loud = np.percentile(db, 5), np.percentile(db, 95)
    if loud < -55 or loud - quiet < 12:  # nothing stands out: silence, or music and noise all the way through
        raise ValueError("No pauses found: the recording is silent, or has music or steady noise all the way through. "
                         "Use the recording from before music was added.")
    speaking = db > quiet + 0.35 * (loud - quiet)
    edges = np.flatnonzero(np.diff(np.concatenate(([0], speaking.astype(np.int8), [0]))))
    spans: list[list[int]] = []
    for start, end in zip(edges[0::2], edges[1::2]):
        if spans and (start - spans[-1][1]) * HOP_S < pause_s:
            spans[-1][1] = int(end)
        else:
            spans.append([int(start), int(end)])
    spans = [s for s in spans if (s[1] - s[0]) * HOP_S >= 0.08]  # shorter than any word: a click
    pieces = []
    for start, end in spans:  # someone who talks for 28 s without a pause: split at the quietest moment
        while (end - start) * HOP_S > MAX_CLIP_S - 1:
            low, high = start + int(15 / HOP_S), start + int((MAX_CLIP_S - 1) / HOP_S)
            split = low + int(np.argmin(db[low:high]))
            pieces.append((start, split))
            start = split
        pieces.append((start, end))
    lines, pad = [], round(PAD_S * rate)
    for n, (start, end) in enumerate(pieces):
        before = 0 if n == 0 else (pieces[n - 1][1] + start) * hop // 2
        after = len(samples) if n == len(pieces) - 1 else (end + pieces[n + 1][0]) * hop // 2
        lines.append({"line": n + 1, "start": max(before, start * hop - pad), "end": min(after, end * hop + pad),
                      "from": before, "to": after})  # from/to: what goes when the whole line is cut
    return lines


def short(path: Path) -> Path:
    """The path as seen from the folder you are in, so messages stay readable."""
    return path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path


def stamp(seconds: float) -> str:
    h, rest = divmod(int(seconds), 3600)
    return f"{h}:{rest // 60:02d}:{rest % 60:02d}" if h else f"{rest // 60:02d}:{rest % 60:02d}"


# ---------------------------------------------------------------------------
# Prisma: one REST request per clip. Every answer is saved, so running again doesn't send a clip twice
# ---------------------------------------------------------------------------

STT_URL = "https://api.vachana.ai/stt/v3"
STT_MODEL = "prisma-v3.0"
LAST_PRISMA = [0.0]


def wav_bytes(samples: np.ndarray, rate: int) -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as w:
        w.setnchannels(samples.shape[1])
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.astype("<i2").tobytes())
    return buffer.getvalue()


def transcribe(name: str, audio: bytes, language: str, key: str) -> str:
    """The words in one clip, as they were said ("verbatim": numbers come back as words)."""
    import requests

    form = {"model": STT_MODEL, "language_code": language, "format": "verbatim"}
    for attempt in range(1, TRIES + 1):
        wait = LAST_PRISMA[0] + 1.1 - time.monotonic()  # Prisma allows about 1 request per second per key
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        LAST_PRISMA[0] = time.monotonic()
        try:
            response = requests.post(STT_URL, headers={"X-API-Key-ID": key},
                                     files={"audio_file": (name, audio, "audio/wav")}, data=form, timeout=60)
            problem = "" if response.status_code == 200 else f"Prisma returned {response.status_code}"
        except requests.RequestException as err:  # a dropped connection: send the clip again
            response, problem = None, f"Could not reach Prisma ({err.__class__.__name__})"
        if not problem:
            return (response.json().get("transcript") or "").strip()
        if response is not None and response.status_code != 429 and response.status_code < 500:
            hint = " Check GNANI_API_KEY." if response.status_code in (401, 403) else ""
            raise ValueError(f"Prisma returned {response.status_code}: {response.text[:200]}{hint}")
        if attempt == TRIES:
            raise ValueError(f"{problem} on all {TRIES} tries. Try again in a minute. What was done so far is saved.")
        print(f"  Retrying ({attempt} of {TRIES - 1}): {problem}. Waiting {2 * attempt}s.")
        time.sleep(2 * attempt)


class Listener:
    """Asks Prisma what is said in parts of the recording, and keeps every answer in work.json."""

    def __init__(self, samples: np.ndarray, rate: int, work: dict, path: Path):
        self.samples, self.rate, self.work, self.path = samples, rate, work, path
        self.key = TimbreClient().api_key  # checks that the key looks right before anything is sent
        self.seconds = 0.0

    def hear(self, parts: list[tuple[int, int]]) -> str:
        """What is heard when these parts of the recording are played one after the other."""
        name = "clip_" + "_".join(f"{a}-{b}" for a, b in parts) + ".wav"
        if len(name) > 100:
            name = f"clip_{hashlib.sha256(name.encode()).hexdigest()[:24]}.wav"
        if name not in self.work["heard"]:
            sound = join(self.samples, parts, self.rate).mean(axis=1, keepdims=True)  # one channel is enough to listen
            quiet = np.zeros((round(0.2 * self.rate), 1))
            self.work["heard"][name] = transcribe(name, wav_bytes(np.concatenate([quiet, sound, quiet]), self.rate),
                                                  self.work["language"], self.key)
            self.seconds += len(sound) / self.rate + 0.4
            self.save()
        return self.work["heard"][name]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.work, ensure_ascii=False, indent=1), encoding="utf-8")


def join(samples: np.ndarray, parts: list[tuple[int, int]], rate: int) -> np.ndarray:
    """Copy these parts one after the other. Samples are unchanged, except a short fade on each side of a join."""
    fade, out = round(FADE_S * rate), []
    for a, b in parts:
        piece = samples[a:b].copy()
        n = min(fade, len(piece) // 2)
        ramp = (np.arange(n) / max(1, n))[:, None]
        if a > 0:
            piece[:n] = np.rint(piece[:n] * ramp)
        if b < len(samples):
            piece[len(piece) - n:] = np.rint(piece[len(piece) - n:] * ramp[::-1])
        out.append(piece)
    return np.concatenate(out)


# ---------------------------------------------------------------------------
# The transcript: write it, read it back, and work out what was deleted
# ---------------------------------------------------------------------------

LINE_RE = re.compile(r"^\s*\[(\d+)\s+[\d:]+\]\s*(.*)$")
NO_WORDS = "(no words heard)"
HELP = ("# Delete words, or whole lines, that you don't want to hear. Then save this file and run: edit_podcast.py cut\n"
        "# Only delete. Don't add, change or move words. Leave the [number time] at the start of the lines you keep.\n"
        "# Lines that start with # are notes. They are ignored.\n\n")


def norm(word: str) -> str:
    """A word without capitals, apostrophes and punctuation. Marks inside a word stay: they are part of Hindi letters."""
    word = unicodedata.normalize("NFC", word).casefold().replace("’", "").replace("'", "")
    return re.sub(r"^[^\w]+|[^\w\u0900-\u0dff]+$|[।॥]+$", "", word)


def split_words(text: str) -> list[str]:
    return [w for w in text.split() if norm(w)]


def deleted_runs(old: list[str], new: list[str]) -> list[tuple[int, int]] | None:
    """Which runs of old words are missing from new, or None if new is not just old with words deleted.

    "we learnt we learnt to" -> "we learnt to" can be read two ways. The answer has the fewest cuts, and
    of a repeated phrase it cuts the first one, because the second try is usually the good one.
    """
    a, b = [norm(w) for w in old], [norm(w) for w in new]
    n, m, never = len(a), len(b), len(a) + 2
    # best[i][j][d]: fewest cuts for a[i:] against b[j:], where d says whether word i-1 was deleted
    best = [[[never, never] for _ in range(m + 1)] for _ in range(n + 1)]
    best[n][m] = [0, 0]
    for i in range(n - 1, -1, -1):
        for j in range(m, -1, -1):
            for d in (0, 1):
                keep = best[i + 1][j + 1][0] if j < m and a[i] == b[j] else never
                best[i][j][d] = min(keep, best[i + 1][j][1] + (1 - d))
    if best[0][0][0] >= never:
        return None
    runs, i, j, d = [], 0, 0, 0
    while i < n:
        if best[i][j][d] == best[i + 1][j][1] + (1 - d):  # when both are as good, delete the earlier word
            if d:
                runs[-1][1] = i + 1
            else:
                runs.append([i, i + 1])
            i, d = i + 1, 1
        else:
            i, j, d = i + 1, j + 1, 0
    return [tuple(r) for r in runs]


def read_edits(path: Path, lines: list[dict]) -> dict[int, list[tuple[int, int]] | None]:
    """{line number: runs of deleted words}, with None for a line that goes completely. Stops at anything but a deletion."""
    known, seen, edits = {ln["line"]: ln for ln in lines}, [], {}
    for row, text in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not text.strip() or text.lstrip().startswith("#"):
            continue
        found = LINE_RE.match(text)
        if not found:
            raise ValueError(f"{path.name}, row {row} has no [number time] at the start: {text.strip()[:50]!r}. "
                             "Put it back, or delete the whole row.")
        number, new = int(found[1]), found[2].strip()
        if number not in known:
            raise ValueError(f"{path.name}, row {row}: there is no line [{number}] in this recording. Only delete, don't add.")
        if seen and number <= seen[-1]:
            raise ValueError(f"{path.name}, row {row}: line [{number}] is repeated or was moved. "
                             "This program can cut lines, not move or copy them.")
        seen.append(number)
        old = split_words(known[number]["text"])
        if not old:  # a cough or a laugh: kept as long as the line is there
            if new and new != NO_WORDS:
                raise ValueError(f"{path.name}, line [{number}]: words were added: {new[:50]!r}. "
                                 "This program can only cut. It can't add or change words.")
            if not new:
                edits[number] = None
            continue
        runs = deleted_runs(old, split_words(new))
        if runs is None:
            pool = [norm(w) for w in old]
            odd = next((w for w in split_words(new) if norm(w) not in pool), None)
            what = f"{odd!r} was added or changed" if odd else "words were moved or repeated"
            raise ValueError(f"{path.name}, line [{number}]: {what}. This program can only cut. It can't add, change "
                             f"or move words. The line was: {known[number]['text'][:120]!r}")
        if runs == [(0, len(old))]:
            edits[number] = None
        elif runs:
            edits[number] = runs
    edits.update({n: None for n in known if n not in seen})
    if not edits:
        raise ValueError(f"Nothing was deleted in {path.name}, so there is nothing to cut. Delete some words, save the file, and run this again.")
    if len(edits) == len(known) and not any(edits.values()):
        raise ValueError(f"Every line in {path.name} was deleted, so there would be no audio left.")
    return edits


# ---------------------------------------------------------------------------
# Cutting between two words. Prisma gives no word times, so find a quiet gap and listen to both sides of it
# ---------------------------------------------------------------------------

GAP_DB = 15  # a quiet gap is at least this much quieter than the speech in that line
DIP_DB = 3  # words that run together may only have a small dip between them
MAX_TRIES = 6  # places to listen to for one cut point, first among the quiet gaps and then among the small dips


def alike(a: str, b: str) -> bool:
    return a == b or SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.75  # "learnt" and "learned", but not "basic" and "basically"


def matches(heard: str, want: list[str], edge: int) -> bool:
    """True if the clip has the wanted words. edge is the word next to the cut (0 or -1): that one has to be right."""
    got, want = [norm(w) for w in split_words(heard)], [norm(w) for w in want]
    if not got or not alike(got[edge], want[edge]):
        return False
    # Looser for the rest: Prisma may write "learned" in a short clip and "learnt" in the whole line.
    return SequenceMatcher(None, "".join(got), "".join(want), autojunk=False).ratio() >= 0.75


def quiet_gaps(samples: np.ndarray, rate: int, line: dict) -> list[tuple[int, float]]:
    """The dips in loudness inside a line: (middle of the dip, how long it is in seconds)."""
    hop, clip = round(rate * HOP_S), samples[line["start"]:line["end"]]
    db = smooth(loudness(clip, rate), 3)
    quiet = db < np.percentile(db, 80) - GAP_DB
    edges = np.flatnonzero(np.diff(np.concatenate(([0], quiet.astype(np.int8), [0]))))
    gaps = []
    for start, end in zip(edges[0::2], edges[1::2]):
        if start == 0 or end >= len(db):
            continue  # the pause around the line, not a gap inside it
        low = db[start:end].min()
        middle = start + int(np.mean(np.flatnonzero(db[start:end] <= low + 3)))
        gaps.append((line["start"] + middle * hop + hop // 2, (end - start) * HOP_S))
    return gaps


def small_dips(samples: np.ndarray, rate: int, line: dict) -> list[tuple[int, float]]:
    """Places inside a line that are a little quieter than the sound just before and just after them."""
    hop = round(rate * HOP_S)
    db, near, dips = smooth(loudness(samples[line["start"]:line["end"]], rate), 3), 12, []
    for i in range(near, len(db) - near):
        around = db[i - near:i + near + 1]
        if db[i] == around[near - 6:near + 7].min() and min(around[:near].max(), around[near + 1:].max()) - db[i] >= DIP_DB:
            dips.append((line["start"] + i * hop + hop // 2, 0.0))
    return dips


def find_gap(listener: Listener, line: dict, k: int) -> tuple[int, bool] | None:
    """(sample, tight) between word k-1 and word k of a line, or None if every place would clip a word.

    tight is True when the words run together and the cut is at a small dip, not in a quiet gap.
    """
    words = split_words(line["text"])
    if k in (0, len(words)):
        return line["start"] if k == 0 else line["end"], False
    weight = np.cumsum([0] + [len(norm(w)) + 2 for w in words])  # longer words take longer to say
    span = line["end"] - line["start"]
    guess = line["start"] + span * weight[k] / weight[-1]
    low, high = line["start"], line["end"]
    for find, tight in ((quiet_gaps, False), (small_dips, True)):
        gaps = find(listener.samples, listener.rate, line)
        for _ in range(MAX_TRIES):
            gaps = [g for g in gaps if low < g[0] < high]
            if not gaps:
                break
            # The nearest gap to the guess, with a preference for long ones: a real gap between words is
            # usually longer than the moment of silence inside a "t" or a "k".
            at, length = min(gaps, key=lambda g: abs(g[0] - guess) / listener.rate - 2 * min(g[1], 0.15))
            gaps.remove((at, length))
            before = listener.hear([(line["start"], at)])
            if matches(before, words[:k], -1):
                if matches(listener.hear([(at, line["end"])]), words[k:], 0):
                    return at, tight
                continue
            heard = split_words(before)
            half_said = len(heard) == k and norm(words[k - 1]).startswith(norm(heard[-1])[:3])  # "basic" for "basically"
            if len(heard) < k or half_said:
                low = at
            elif len(heard) > k:
                high = at
            guess = at + span * (weight[k] - weight[min(len(heard), len(words))]) / weight[-1]
    return None


# ---------------------------------------------------------------------------
# The commands
# ---------------------------------------------------------------------------

def fingerprint(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else hashlib.sha256(f.read()).hexdigest()


def is_test_run() -> bool:
    return bool(os.getenv("TIMBRE_DRY_RUN"))


def write_transcript(args) -> None:
    if not 0.15 <= args.pause <= 3:
        raise ValueError(f"--pause {args.pause} is out of range. Use a number of seconds from 0.15 to 3.")
    samples, rate = read_recording(args.audio)
    print(f"  {args.audio.name}: {stamp(len(samples) / rate)} long, {rate} Hz, {samples.shape[1]} channel(s)")
    lines = find_lines(samples, rate, args.pause)
    path = args.out / "work.json"
    about = {"recording": args.audio.name, "sha256": fingerprint(args.audio), "rate": rate, "language": args.language,
             "test_run": is_test_run()}  # so pretend answers from dry_run.py are never used in a real run
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if old and is_test_run() and not old.get("test_run"):
        raise ValueError(f"{short(args.out)} holds the answers of a real run. Give the test its own folder, for example --out out/test.")
    same = all(old.get(k) == v for k, v in about.items() if k != "recording")
    listener = Listener(samples, rate, {**about, "lines": [], "heard": old["heard"] if same else {}}, path)
    for ln in lines:
        ln["text"] = " ".join(listener.hear([(ln["start"], ln["end"])]).split())
        print(f"  [{ln['line']:>3} {stamp(ln['start'] / rate)}] {ln['text'] or NO_WORDS}")
    if not any(ln["text"] for ln in lines):
        raise ValueError(f"Prisma heard no words in {args.audio.name}. Check the recording, and that --language is right.")
    listener.work["lines"] = lines
    listener.save()
    text = HELP + "".join(f"[{ln['line']} {stamp(ln['start'] / rate)}] {ln['text'] or NO_WORDS}\n" for ln in lines)
    save_text(args.out / "transcript.txt", text)
    print(f"Saved {len(lines)} lines to {short(args.out / 'transcript.txt')}. Prisma audio: {listener.seconds:.1f} s.")


def plan_cuts(listener: Listener, edits: dict, lines: list[dict]) -> list[dict]:
    """Where to cut, in samples. Stops if any cut can't be made between two words, so no audio is ever half edited."""
    cuts, stuck = [], []
    for ln in lines:
        if ln["line"] not in edits:
            continue
        runs, words = edits[ln["line"]], split_words(ln["text"])
        if runs is None:
            cuts.append({"lines": [ln["line"]], "a": ln["from"], "b": ln["to"], "what": ln["text"] or NO_WORDS})
            continue
        for i, j in runs:
            first = find_gap(listener, ln, i)
            last = find_gap(listener, ln, j) if first else None
            what = " ".join(words[i:j])
            if not first or not last or last[0] <= first[0]:
                k = j if first else i
                stuck.append(f"[{ln['line']}] {what!r} (no clean gap between {words[k - 1]!r} and {words[min(k, len(words) - 1)]!r})")
            else:
                cuts.append({"lines": [ln["line"]], "a": first[0], "b": last[0], "what": what, "tight": first[1] or last[1]})
    if stuck:
        raise ValueError(f"{len(stuck)} cut(s) would clip a word, so no audio was written: {'; '.join(stuck)}. "
                         "In transcript.txt, put those words back, or delete the word next to them too, or the whole line.")
    merged: list[dict] = []
    for cut in cuts:  # lines deleted one after the other leave one join, so they are one cut
        if merged and merged[-1]["b"] == cut["a"]:
            merged[-1] = {**merged[-1], "lines": merged[-1]["lines"] + cut["lines"], "b": cut["b"],
                          "what": f"{merged[-1]['what']} / {cut['what']}"}
        else:
            merged.append(cut)
    return merged


def parts_left(cuts: list[dict], start: int, end: int) -> list[tuple[int, int]]:
    """The parts of start..end that stay."""
    parts, at = [], start
    for a, b in sorted((c["a"], c["b"]) for c in cuts):
        if b <= at or a >= end:
            continue
        if a > at:
            parts.append((at, a))
        at = max(at, b)
    return parts + ([(at, end)] if at < end else [])


def check_joins(listener: Listener, cuts: list[dict], edits: dict, lines: list[dict]) -> None:
    """Listen to the lines on both sides of each join. Adds 'check' and 'heard' to each cut."""
    kept = [ln for ln in lines if edits.get(ln["line"], ()) is not None]
    limit = MAX_CLIP_S * listener.rate
    for cut in cuts:
        near = [ln for ln in kept if ln["line"] in cut["lines"]]
        if not near:  # a whole line went: listen to the last line before it and the first one after it
            near = [ln for ln in kept if ln["line"] < cut["lines"][0]][-1:] + [ln for ln in kept if ln["line"] > cut["lines"][-1]][:1]
        parts = parts_left(cuts, near[0]["start"], near[-1]["end"])
        clips = [(near, parts)] if sum(b - a for a, b in parts) <= limit else \
                [([ln], parts_left(cuts, ln["start"], ln["end"])) for ln in near]
        want, heard = [], []
        for some, clip in clips:
            for ln in some:
                words, gone = split_words(ln["text"]), edits.get(ln["line"]) or []
                want += [w for n, w in enumerate(words) if not any(i <= n < j for i, j in gone)]
            heard.append(listener.hear(clip))
        missing, extra = compare(want, split_words(" ".join(heard)))
        cut["heard"] = " ".join(heard)
        doubts = [f"{label} {' '.join(ws)!r}" for label, ws in (("not heard", missing), ("also heard", extra)) if ws]
        if cut.get("tight"):
            doubts.append("the words run together here")
        cut["check"] = "listen: " + "; ".join(doubts) if doubts else "ok"


def compare(want: list[str], got: list[str]) -> tuple[list[str], list[str]]:
    """(words that should be there and aren't, words that are there and shouldn't be)"""
    a, b = [norm(w) for w in want], [norm(w) for w in got]
    missing, extra = [], []
    for op, i1, i2, j1, j2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal" and not alike("".join(a[i1:i2]), "".join(b[j1:j2])):  # "bake house" is "bakehouse"
            missing += want[i1:i2]
            extra += got[j1:j2]
    return missing, extra


def cut_audio(args) -> None:
    work_path, transcript = args.out / "work.json", args.transcript or args.out / "transcript.txt"
    if not work_path.exists():
        raise ValueError(f"There is no transcript in {short(args.out)} yet. Run the transcribe command first, with the same --out.")
    work = json.loads(work_path.read_text(encoding="utf-8"))
    result = args.out / "edited.wav"
    if args.audio.resolve() == result.resolve():
        raise ValueError("The recording is edited.wav in the --out folder, and it would be replaced. Pass another --out.")
    if is_test_run() and not work.get("test_run"):
        raise ValueError(f"{short(args.out)} holds the answers of a real run. Give the test its own folder, for example --out out/test.")
    if work.get("test_run") and not is_test_run():
        raise ValueError(f"The transcript in {short(args.out)} came from a test run. Run the transcribe command again, then edit the new transcript.")
    samples, rate = read_recording(args.audio)
    if fingerprint(args.audio) != work["sha256"]:
        raise ValueError(f"{args.audio.name} is not the recording this transcript was made from ({work['recording']}). "
                         "Pass that recording with --audio, or run transcribe again.")
    lines = work["lines"]
    if not lines:
        raise ValueError("The transcript was not finished. Run the transcribe command again. It carries on from where it stopped.")
    edits = read_edits(transcript, lines)
    listener = Listener(samples, rate, work, work_path)
    cuts = plan_cuts(listener, edits, lines)
    parts = parts_left(cuts, 0, len(samples))
    check_joins(listener, cuts, edits, lines)

    args.out.mkdir(parents=True, exist_ok=True)
    result.write_bytes(wav_bytes(join(samples, parts, rate), rate))
    joins = args.out / "joins"
    joins.mkdir(exist_ok=True)
    for old in joins.glob("join_*.wav"):
        old.unlink()  # from the last run, when the cuts may have been different
    rows = []
    for n, cut in enumerate(cuts, 1):
        where = str(cut["lines"][0]) if len(cut["lines"]) == 1 else f"{cut['lines'][0]}-{cut['lines'][-1]}"
        near = parts_left(cuts, max(0, cut["a"] - 2 * rate), min(len(samples), cut["b"] + 2 * rate))
        (joins / f"join_{n:02d}.wav").write_bytes(wav_bytes(join(samples, near, rate), rate))
        seconds = (cut["b"] - cut["a"]) / rate
        print(f"  cut {n:>2}  line {where:<6} {stamp(cut['a'] / rate)}  {seconds:>5.2f}s  {cut['check'].split(':')[0]:<6}  {cut['what'][:60]}")
        rows.append([n, where, f"{cut['a'] / rate:.3f}", f"{cut['b'] / rate:.3f}", f"{seconds:.3f}", cut["what"], cut["check"], cut["heard"]])
    with open(args.out / "cut_list.csv", "w", encoding="utf-8-sig", newline="") as f:  # utf-8-sig: Excel shows Hindi correctly
        csv.writer(f).writerows([["cut", "lines", "from_s", "to_s", "seconds", "words_removed", "check", "heard_after_the_cut"], *rows])
    for cut in cuts:
        if cut["check"] != "ok":
            print(f"  Listen to joins/join_{cuts.index(cut) + 1:02d}.wav (line {cut['lines'][0]}): {cut['check'][8:]}")
    left = sum(b - a for a, b in parts) / rate
    print(f"Saved {short(result)}: {stamp(len(samples) / rate)} is now {stamp(left)}. {len(cuts)} cut(s), "
          f"{sum(c['check'] == 'ok' for c in cuts)} checked ok. Prisma audio: {listener.seconds:.1f} s.")


SAMPLE_RATE = 24000  # keeps the practice recording small. Your own recording keeps its own rate


def make_sample(args) -> None:
    """Voice sample_podcast.json into one recording, with pauses and a little room hiss, as a microphone would record it."""
    default = HERE / "sample_podcast.wav"
    keep_sample(args.out, default, args.force)
    show = json.loads(args.script.read_text(encoding="utf-8"))
    for ln in show["lines"]:
        check_tags(ln["text"])
        if ln["who"] not in show["voices"]:
            raise ValueError(f"{ln['who']!r} has no voice. Add them under \"voices\" in {args.script.name}.")
        if show["voices"][ln["who"]] not in VOICES:
            raise ValueError(f"'{show['voices'][ln['who']]}' ({ln['who']}) is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    client, sound, chars = TimbreClient(), [np.zeros(SAMPLE_RATE // 2)], 0
    for ln in show["lines"]:
        audio = client.synthesize(ln["text"], voice=show["voices"][ln["who"]], language=show["language"],
                                  audio_config=AudioConfig(sample_rate=SAMPLE_RATE))
        with wave.open(io.BytesIO(audio)) as w:
            clip = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        chars += len(ln["text"])
        sound += [clip, np.zeros(round(ln.get("gap", 0.6) * SAMPLE_RATE))]
        print(f"  {ln['who']:<8} {len(clip) / SAMPLE_RATE:>5.1f}s  {ln['text']}")
    whole = np.concatenate(sound)
    whole = whole + np.random.default_rng(91).normal(0, 20, len(whole))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(wav_bytes(np.clip(np.rint(whole), -32768, 32767)[:, None], SAMPLE_RATE))
    print(f"Saved {short(args.out)}: {len(whole) / SAMPLE_RATE:.1f} s. Characters: {chars}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("transcribe", help="write the transcript you will edit")
    t.add_argument("--audio", type=Path, default=HERE / "sample_podcast.wav", help="your recording, a 16-bit WAV")
    t.add_argument("--out", type=Path, default=HERE / "out", help="folder for the transcript")
    t.add_argument("--language", default="en-IN", help="the language spoken, for example en-IN or hi-IN")
    t.add_argument("--pause", type=float, default=0.35, help="seconds of quiet that start a new line")
    c = sub.add_parser("cut", help="cut what you deleted out of the audio")
    c.add_argument("--audio", type=Path, default=HERE / "sample_podcast.wav", help="the same recording")
    c.add_argument("--out", type=Path, default=HERE / "out", help="the same folder as for transcribe")
    c.add_argument("--transcript", type=Path, help="the edited transcript (default: transcript.txt in --out)")
    m = sub.add_parser("make-sample", help="voice the practice recording with Timbre 3")
    m.add_argument("--script", type=Path, default=HERE / "sample_podcast.json")
    m.add_argument("--out", type=Path, default=HERE / "sample_podcast.wav")
    m.add_argument("--force", action="store_true", help="replace the recording that comes with this cookbook")
    args = parser.parse_args()
    {"transcribe": write_transcript, "cut": cut_audio, "make-sample": make_sample}[args.command](args)


if __name__ == "__main__":
    run(main)
```

</details>
