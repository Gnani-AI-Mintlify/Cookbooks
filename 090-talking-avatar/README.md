# Make a talking avatar that speaks Hindi

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Make a talking avatar with Python: a cartoon character that speaks your Hindi script, with a moving mouth. The voice comes from Timbre 3, Gnani's text-to-speech service. You get a web page and a video.

> **See the result first:** open [sample.mp4](sample.mp4). It is 34 seconds: Tara Didi, a cartoon presenter, says hello and explains in Hindi why the sky is blue. [sample.mp3](sample.mp3) is the same voice without the picture. Both are made from [script.txt](script.txt).

![Tara Didi, a cartoon woman with a plait, drawn six times with a different mouth shape each time: closed, small, open, wide, round and pucker](mouths.png)

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Beginner, no coding needed |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser. For the video file you also need ffmpeg, which is free ([how to install it](#4-ffmpeg-only-for-the-video)). |

> **This is a cartoon, not a photorealistic avatar.** It does not make a real-looking person, and it does not animate a photo. The mouth movement is a good estimate, not exact lip-sync. See [How well the mouth matches](#how-well-the-mouth-matches).

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [How well the mouth matches](#how-well-the-mouth-matches)
3. [Which languages does this work with?](#which-languages-does-this-work-with)
4. [What's in this folder](#whats-in-this-folder)
5. [Before you start (one time only)](#before-you-start-one-time-only)
6. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
7. [Run it, step by step](#run-it-step-by-step)
8. [Make it your own](#make-it-your-own)
9. [Put it on a website](#put-it-on-a-website)
10. [If something goes wrong](#if-something-goes-wrong)
11. [How it works, in one picture](#how-it-works-in-one-picture)
12. [For developers: how the code works](#for-developers-how-the-code-works)
13. [Before you publish](#before-you-publish)
14. [Next steps](#next-steps)
15. [Common questions](#common-questions)

## What this does, in plain words

A **talking avatar** is a character on a screen that speaks words you wrote. This one is a drawing. It suits short explainers, school lessons, help pages and welcome messages.

The sample is made for *Jigyasa Club* (जिज्ञासा means "curiosity"), a made-up science club for children in Bhopal. The club wants a friendly presenter for its short lessons, without filming anyone.

**You give it one small file:**

| File | What's in it | Example from the sample |
|---|---|---|
| [script.txt](script.txt) | The words the character says, as plain text | `आज का सवाल है, आसमान नीला क्यों दिखता है?` ("Today's question: why does the sky look blue?") |

**What happens to it:**

| Step | What happens | Who does it |
|---|---|---|
| 1 | Each sentence is read aloud | **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech) |
| 2 | The program finds where the voice speaks and where it is silent | Your computer |
| 3 | It reads the spelling of each word and picks a mouth shape for each sound | Your computer |
| 4 | It puts the voice and the drawings together | Your computer |

**You get:**

| You get | What it is |
|---|---|
| `avatar.html` | A web page with the talking character. Everything is inside this one file, so you can send it to someone. |
| `avatar.mp4` | The same thing as a video, if ffmpeg is installed |
| `voice.wav` | Only the voice |

There is no camera, no video-making website and no special graphics card. Only the script is sent out, to Gnani, to be read aloud.

## How well the mouth matches

Timbre 3 sends back sound. It does not say when each word starts. So the program works out the mouth in two ways and combines them:

- **From the sound: when to move.** The mouth shuts when the voice stops and moves again when it starts.
- **From the spelling: which shape to show.** Hindi is written almost as it sounds. आ opens the mouth wide, ई stretches it, ऊ makes it small and round, and म, प and ब shut the lips.

**What to expect:**

| Moment | How close it is |
|---|---|
| The start and end of each sentence, and pauses at commas | Matches the sound closely. In the sample, the mouth is shut in 98 out of 100 silent moments. |
| The shape for each sound inside a sentence | **An estimate.** Many shapes land on time. Some are up to about a fifth of a second early or late. |

This looks natural for a cartoon. It is **not** true lip-sync, and someone reading lips could not follow it. There are only six mouth shapes. The eyes blink, but the head and hands don't move.

You can check it yourself. The web page has a **Check the mouth against the sound** panel that shows both together ([Step 6](#step-6-watch-your-avatar)).

## Which languages does this work with?

The words come only from your script. Timbre 3 reads them aloud, and nothing is translated.

| Add this to the command | Write your script in | What to expect |
|---|---|---|
| Nothing (`hi-IN` is already set) | **Hindi, in Hindi script** | **Recommended.** This is what the sample uses and what was tested, with one female and one male voice. |
| `--language mr-IN`, `bn-IN`, `ta-IN` or another Indian language | That language, in its own script | **Not tested.** The mouth shapes come from that script's own vowel signs. Urdu script doesn't work: the program stops with `has a sentence with no words in it`. |
| `--language en-IN` | English | **Not tested.** English spelling is a poor guide to sound, so the mouth shapes are a rougher guess. |

**Why is the sample in Hindi?** Hindi spelling follows the sound closely, so it is a good guide for the mouth.

**Why Hindi script and not English letters?** The voice reads exactly what you write. The same words typed in English letters ("aasman neela") can be read in more than one way, so the voice may guess wrong. **Hindi typed in English letters is not recommended, and not tested.**

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `neela` in English letters and it turns into `नीला` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_avatar.py](make_avatar.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [script.txt](script.txt) | **The words:** what Tara Didi says. | **Yes**, to use your own ([how](#write-your-own-script)) |
| [character/](character) | **The drawings:** nine pictures of Tara Didi, and `tara.svg`, the drawing they came from. She was drawn for this cookbook and is not a real person. | Only to use your own character ([how](#use-your-own-character)) |
| [avatar_template.html](avatar_template.html) | The empty web page that the program fills in. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp4](sample.mp4), [sample.mp3](sample.mp3) | What the result looks and sounds like. | No |
| [mouths.png](mouths.png) | The picture of the six mouth shapes at the top of this page. | No |
| `out/` | Appears after your first run. Your web page, video and voice are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons), your API key, and ffmpeg if you want the video.

## Before you start (one time only)

You need Python, an API key and a terminal. ffmpeg is only for the video. If you have already done this for another cookbook, go straight to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **Steps 1 to 4 work without a real key**, so you can try the test run first.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands. On Windows it is called **PowerShell**; on a Mac it is called **Terminal**.

- **Windows:** open this folder (`090-talking-avatar`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. ffmpeg (only for the video)

**ffmpeg** is a free tool that makes video files. **You can skip it.** Without it you still get the web page with the talking character.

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

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent to Gnani.** It tells you how many characters a real run would use.

**Windows:**

```powershell
python dry_run.py make_avatar.py --out out/test_avatar
```

**Mac:**

```bash
python3 dry_run.py make_avatar.py --out out/test_avatar
```

**You should see** one line per sentence, then a summary. In this box, `...` stands for lines left out:

```text
   1   1.0s  नमस्ते बच्चो!
   2   1.4s  मैं हूँ तारा दीदी।
   ...
  10   2.5s  फिर मिलेंगे, एक नए सवाल के साथ।
Saved avatar.html, avatar.mp4 and voice.wav to out\test_avatar. Length: 35.1s. Characters: 378
[dry run] 10 request(s), 378 characters
```

(On a Mac the folder is shown as `out/test_avatar`. Without ffmpeg, the list has no `avatar.mp4`, and a note says so.)

The character in `out/test_avatar` beeps instead of speaking, because nothing was really sent. That's expected. To see it, open the `out` folder, then `test_avatar`, double-click `avatar.html` and click **Play**.

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first. This step uses the real key you saved in [Step 3](#step-3-add-your-api-key).

**Windows:**

```powershell
python make_avatar.py
```

**Mac:**

```bash
python3 make_avatar.py
```

This takes about 15 seconds. **You should see:**

```text
   1   1.4s  नमस्ते बच्चो!
   2   1.4s  मैं हूँ तारा दीदी।
   3   3.4s  आज का सवाल है, आसमान नीला क्यों दिखता है?
   4   4.6s  सूरज की रोशनी सफ़ेद लगती है, पर उसमें सात रंग छिपे होते हैं।
   ...
  10   3.0s  फिर मिलेंगे, एक नए सवाल के साथ।
Saved avatar.html, avatar.mp4 and voice.wav to out\avatar. Length: 33.8s. Characters: 378
```

Each line shows the sentence number, how long the voice took to say it, and the words. The voice varies a little each time, so your lengths may differ slightly.

Run it again and it says `Characters: 0`, because nothing changed. If you edit, add or move sentences, only the new and edited ones are sent.

### Step 6: Watch your avatar

Open the `out` folder inside this folder, then `avatar`. You'll find:

| File | What it is | How to open it |
|---|---|---|
| `avatar.html` | The talking character as a web page, with the words below it | Double-click it. It opens in your browser. Then click **Play**. |
| `avatar.mp4` | The same character as a square video, 1080 × 1080 (only with ffmpeg) | Double-click to play |
| `voice.wav` | Only the voice | Double-click to play |
| `timings.json` | The mouth shape at every moment, for developers | You don't need it |
| `clips/` | Each sentence as its own sound file | You don't need it. It lets a re-run skip sentences that haven't changed. |

**To check the mouth,** click **Check the mouth against the sound** under the Play button. Tall bars are loud sound, and no bar is silence. The colour of each bar is the mouth shape. In every gap, the mouth should be shut.

## Make it your own

### Write your own script

1. Make a new file called `my_script.txt` in this folder, in any text editor (Notepad, TextEdit, VS Code).
2. Write what the character should say.
3. Run the command below.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

| Rule | Why |
|---|---|
| End each sentence with `।`, `.`, `?` or `!` and a space, or start a new line | Each sentence is read separately, with a short pause between them. |
| Up to 300 characters in a sentence | Short sentences sound better, and the mouth stays closer to the voice. |
| Up to 3,000 characters in the whole script | That is about four and a half minutes. Longer scripts make a very large web page. |
| Put commas where a speaker would pause | The program uses commas to match words to pauses. |
| Write numbers as words: `सात`, not `7` | The program guesses the mouth from the spelling, and a digit has none. It treats each digit as its Hindi name, so `25` moves like "दो पाँच". |

**Windows:**

```powershell
python make_avatar.py --script my_script.txt --out out/mine
```

**Mac:**

```bash
python3 make_avatar.py --script my_script.txt --out out/mine
```

To check your script first without sending anything:

**Windows:**

```powershell
python dry_run.py make_avatar.py --script my_script.txt --out out/test_mine
```

**Mac:**

```bash
python3 dry_run.py make_avatar.py --script my_script.txt --out out/test_mine
```

### Change the voice

Add `--voice` and a name. This also works together with `--script`:

**Windows:**

```powershell
python make_avatar.py --voice Shivani --out out/shivani
```

**Mac:**

```bash
python3 make_avatar.py --voice Shivani --out out/shivani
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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The sample uses Riyaa. Pick a voice that suits your drawing.

### Change the background or the speed

- **Background:** add `--background "#cde7f0"`. The code is a `#` and six characters, each `0` to `9` or `a` to `f` (a "hex colour"). Search for "colour picker" to find one. Keep the quotes.
- **Speed:** add `--speed 0.8` for slower or `--speed 1.2` for faster. Normal is `1.0`. Only these three work.

### Use your own character

The character is nine pictures laid on top of each other. Make your own nine, and the program uses them instead.

| File name | What to draw |
|---|---|
| `body.png` | Everything except the eyes and mouth |
| `eyes_open.png` | Only the open eyes |
| `eyes_closed.png` | Only the closed eyes, for blinking |
| `mouth_closed.png` | Only the mouth, lips together |
| `mouth_small.png` | Slightly open, for अ |
| `mouth_open.png` | Wide open, for आ |
| `mouth_wide.png` | Stretched sideways, for इ, ई and ए |
| `mouth_round.png` | Round, for ओ |
| `mouth_pucker.png` | Small and round, for उ and ऊ |

1. **Draw the whole character** in any drawing app with layers, such as Inkscape or Krita (both free). Put each row of the table on its own layer.
2. **Save each layer as its own PNG picture** with a see-through background. Save the full page each time, not just the drawn part. All nine must be the same size, or the mouth lands in the wrong place.
3. **Put the nine files in a folder**, such as `my_character`, inside this folder.
4. **Run it:**

**Windows:**

```powershell
python make_avatar.py --character my_character --out out/my_character
```

**Mac:**

```bash
python3 make_avatar.py --character my_character --out out/my_character
```

To change only Tara Didi's colours, open [character/tara.svg](character/tara.svg) in Inkscape. It has the same nine parts, with the same names. Change the colours, save each part as a PNG as in point 2, and run the command above. The program reads only the PNG files, not `tara.svg`.

**Can I use a photo?** This program can't animate a photo. **Don't draw a real person, or someone else's cartoon character, without permission.**

### Add feelings with audio tags

**Audio tags** are words in angle brackets that change how a line is spoken. The sample uses `<excited>` before "है न मज़ेदार बात?" ("Isn't that fun?"), and `<pauses>` for a short silence. The effect lasts until the next tag or the end of the sentence. Tags are never shown on the page.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is sent**.

**Laughs and coughs have no spelling**, so the mouth moves as if they were part of the next word. Use them rarely.

## Put it on a website

`avatar.html` is one file of about 2.4 MB. Put it on your website like any other page. To show it inside a page you already have, use this HTML:

```html
<iframe src="avatar.html" title="Tara Didi explains why the sky is blue" width="600" height="820"></iframe>
```

- **The visitor must click Play.** Browsers don't let a page start sound by itself.
- **On social media,** upload `avatar.mp4`. It is square, which suits a feed post.
- **Your API key is not in the page.** The voice was already made, so visitors never contact Gnani.

This avatar speaks a script you wrote earlier. It doesn't listen or answer questions.

## If something goes wrong

The program checks your script and drawings before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Note: ffmpeg is not installed, so there is no video. The web page works without it.` | Not an error. You have the web page and the voice. | If you want the video, install ffmpeg ([how](#4-ffmpeg-only-for-the-video)), **open a new terminal** and run again. |
| `Error: ffmpeg could not make avatar.mp4: ...` | ffmpeg stopped. The message gives its reason. The web page and the voice are saved. | Close the video if it is open in a player, then run again. Or add `--no-video`. |
| `Error: script.txt is empty. ...` | There are no words in the file. | Write your script in it and save it. |
| `Error: script.txt has a sentence with no words in it: '<pauses>'. ...` | A tag stands alone on a line or between two full stops. | Put the tag just before the words it belongs to. |
| `Error: script.txt has a sentence of 419 characters. ...` | One sentence is too long. | Split it with a full stop (`।`), or start a new line. |
| `Error: script.txt has 4399 characters. The most is 3000, ...` | The script is too long. | Split it into two files and run each one. |
| `Error: Unknown audio tag(s) ['wisper'] ...` | A tag is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `Error: File not found: my_script.txt` | The file name is wrong, or the file isn't in this folder. | Check the spelling, and that it isn't saved as `my_script.txt.txt`. |
| `Error: 'utf-8' codec can't decode byte ...` | The script wasn't saved as plain UTF-8 text. | Save it again as UTF-8. In TextEdit, choose **Format > Make Plain Text** first. |
| `Error: 'Riya' is not a voice this cookbook uses. ...` | The voice name is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: 'hindi' is not a language code. Write it like hi-IN or en-IN.` | The language is not written as a code. | Use a code from [this table](#which-languages-does-this-work-with). |
| `Error: 'red' is not a colour. ...` | The background isn't a hex colour. | Write it as `"#ffd9a0"`, with the quotes. |
| `error: argument --speed: invalid choice: '1.1'` | Timbre 3 has three speeds. | Use `0.8`, `1.0` or `1.2`. |
| `Error: The character folder my_character has no mouth_open.png. ...` | A drawing is missing or named differently, or the folder name is wrong. | Compare your file names with [this table](#use-your-own-character). |
| `Error: mouth_open.png is not a PNG picture. ...` | It is another kind of picture, renamed. | Open it in your drawing app and export it as PNG. |
| `Error: eyes_open.png is 500 x 500 but body.png is 1080 x 1080. ...` | The drawings have different sizes. | Export every layer as the full page. |
| `Error: The saved sound file ... is damaged. ...` | A file in `clips` is empty or broken. | Delete the `clips` folder it names and run again. All sentences are sent again. |
| `Error: Timbre sent audio in an unexpected format. ...` | The sound is not 16-bit mono. | Delete the `clips` folder and run again. |
| `Note: avatar.mp4 in this folder is from an earlier run. ...` | This run made no video, so the old one is still there. | Run again with ffmpeg installed and without `--no-video`, or ignore the old video. |
| `Retrying (1 of 3): the API returned 429` or `sent back empty audio` | Gnani's service is busy, or had a short hiccup. | Nothing. The program tries again by itself. |
| `Error: The API returned 429 on all 4 tries ...` | Too many requests in a short time, for example from another program using the same key. | Wait a minute and run the same command. Finished sentences are not sent again. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The mouth moves too early or too late in one sentence | The timing inside a sentence is an estimate. | Add a comma where the voice pauses, or split the sentence. See [How well the mouth matches](#how-well-the-mouth-matches). |

## How it works, in one picture

```mermaid
flowchart LR
  A[script.txt] --> B[Timbre 3 reads<br/>each sentence]
  A --> C[Spelling gives<br/>mouth shapes]
  B --> D[Loudness gives<br/>speech and pauses]
  C --> E[Shapes placed<br/>on the sound]
  D --> E
  F[Nine drawings] --> G[avatar.html<br/>and avatar.mp4]
  E --> G
```

Reading it left to right:

1. **script.txt** holds the words.
2. **Timbre 3 reads each sentence** and sends back the sound.
3. **Spelling gives mouth shapes**, in the order they are said.
4. **Loudness gives speech and pauses**: where the voice is, and where it stops.
5. **Shapes placed on the sound**: the shapes are spread over the speech, and the mouth is shut in the pauses.
6. **Nine drawings** are shown or hidden, 25 times a second.
7. **avatar.html and avatar.mp4** use the same timings, so they look the same.

## For developers: how the code works

Everything is in [make_avatar.py](make_avatar.py) and one page, [avatar_template.html](avatar_template.html). It uses the Python standard library plus `requests` and `python-dotenv`. The settings (`AUDIO`, `FPS`, the pauses and the limits) are constants near the top, below the client block. The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. If you change it, change it in the other cookbooks too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep of 0.08 s per character. Logs every request to `out/dry_run_requests.json`. ffmpeg is not faked. |
| `load_script()`, `load_character()`, `check_tags()` | Validate all input before the first request. PNG sizes are read from the file headers. |
| `word_units()`, `units_of()` | Turn spelling into a list of mouth shapes with relative lengths. |
| `loudness()`, `stretches()` | Energy per 10 ms, and the stretches of speech between silences. |
| `split_units()`, `time_units()` | Share the words out between those stretches, then time each shape. |
| `mouth_frames()`, `blink_frames()` | One mouth and one pair of eyes per video frame. |
| `voice_sentences()` | One request per sentence, cached in `clips/` under a name made from the text, voice, language, speed and audio settings. |
| `animate()` | Trims and joins the clips in whole frames, so sound and picture can't drift apart. |
| `write_page()`, `write_video()` | Fill the template; run ffmpeg. |

### From spelling to mouth shapes

`word_units()` walks the letters of a word. A consonant carries an unwritten short "a" (the schwa) unless a vowel sign or virama follows. The schwa is dropped at the end of a word and between two spoken vowels, as in speech: समझना becomes *samajhna*.

```python
elif kind == "C" and char in LIPS:
    units.append({"shape": "closed", "weight": 0.8})
elif kind == "C":  # other consonants happen inside the mouth: the lips are already in the next vowel's shape
    after = sounds[i + 1] if i + 1 < len(sounds) else None
    units.append({"shape": VOWELS.get(after[1], "small") if after else "small", "weight": 0.8})
else:
    units.append({"shape": VOWELS[char], "weight": 0.6 if char in SHORT_VOWELS else 1.2})
```

- Other Indian scripts use the same table: `to_devanagari()` relies on Unicode giving the eight blocks from Bengali to Malayalam the same letter order.
- Schwa deletion is a simple rule, and it is wrong for some words and for languages that keep the schwa. An extra "small" shape is hard to see.

### Placing the shapes on the sound

Timbre's REST response has no word timings. Three things pin the estimate to the audio:

1. **Sentences.** Each sentence is its own request, so its start and end are measured.
2. **Pauses.** `split_units()` puts each silence of 0.18 s or more at the end of a word, close to where the text should be by then. A comma or `<pauses>` nearby wins.
3. **Lips.** For प, फ, ब, भ and म, `time_units()` moves the closed mouth onto the quietest moment between the neighbouring sounds.

Between those points, shapes share the time by weight. `mouth_frames()` then lets the loudness override the spelling: silence longer than 0.12 s is always closed, and quiet sound turns "open" and "round" into "small".

**How the accuracy was measured.** Front vowels (ई, ए) carry more energy at 1.7 to 3 kHz, and back vowels (ऊ, ओ) at 0.5 to 1.3 kHz. The predicted shapes were compared with that ratio in the sound at different time shifts:

- On the sample the match is best at a shift of zero (correlation 0.62). With shapes taken from another part of the clip, it is about zero.
- For single sentences, the best shift is usually between 0 and 0.16 s. The program doesn't run this check.
- The six weights and `LAST` were chosen by this measure, on Hindi with the voices Riyaa and Prakash. Re-check them for another language.

For exact timing, use a forced aligner (a tool that matches known words to a recording), and replace `time_units()` with its output.

### The page

`avatar.html` holds the drawings and the WAV as data URIs. The nine images are stacked, and `draw()` shows three of them. It reads the frame number from the audio clock, so a slow computer skips frames instead of falling behind:

```javascript
const frame = Math.min(last, Math.floor(t * AVATAR.fps));
```

### The video

ffmpeg reads two lists of still images, one for the mouth and one for the eyes, and lays them over the body:

```text
ffconcat version 1.0
file '.../character/mouth_closed.png'
duration 0.76
file '.../character/mouth_small.png'
duration 0.16
```

ffmpeg's image reader works in steps of 1/25 s, so `FPS` is 25 and every change falls on a frame. If you change `FPS`, add `option framerate` lines to the lists. `FPS` must also divide the 24,000 Hz sample rate. If you change the rate in `AUDIO`, keep 16-bit mono WAV and a rate that divides by both 25 and 100.

You get, in `out/avatar`:

- `avatar.html`: about 2.4 MB for 34 seconds. The sound takes about 64 KB a second.
- `avatar.mp4`: 1080 × 1080 (the size of your drawings), 25 frames a second, H.264 and AAC
- `voice.wav`: 24 kHz mono
- `timings.json`: `fps`, one mouth shape and one eye state per frame, and the start and end of each sentence. Use it to drive a character in a game engine or another player.
- `clips/`: one WAV per sentence, and `manifest.json`

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--script` | `script.txt` | The text file with the words |
| `--voice` | `Riyaa` | One of the 13 voices |
| `--language` | `hi-IN` | The language of the script |
| `--speed` | `1.0` | `0.8`, `1.0` or `1.2` |
| `--character` | `character` | The folder with the nine drawings |
| `--background` | `#ffd9a0` | The background colour |
| `--out` | `out/avatar` | The folder to save everything in |
| `--video` / `--no-video` | `--video` | `--no-video` makes only the web page and the voice |

Defaults are found next to the script, so it runs from any folder.

## Before you publish

- **Say that the voice is made by a computer**, where your platform or audience expects it. Riyaa is a Timbre 3 voice, not a real person.
- **Don't use a real person's face or name** for the character without their written permission.
- **Add captions to the video** if people will watch without sound. The web page already shows the words.
- **Check your facts.** The character says exactly what you write.

> **Last tested:** 30 Dec 2026 with `timbre-v3.0`, ffmpeg 9.1, Python 3.14 on Windows. The page was checked in a Chromium browser. **Not tested:** Mac, Safari, Firefox, phones, and languages other than Hindi. The Hindi was not reviewed by a native speaker.

## Next steps

Other Timbre cookbooks that build on this one:

- **Shorts and Reels voiceover factory**, for vertical videos of exactly 30 or 60 seconds with captions
- **Bilingual read-along storybook**, to light up each word on a page as it is read
- **Low-latency narration server**, when the voice must start almost at once for text you don't know in advance

## Common questions

- **Is this a realistic AI avatar?** No. It is a cartoon made of nine drawings. It doesn't create a real-looking person or animate a photo.
- **Is the lip-sync exact?** No. The mouth follows the voice's starts, stops and pauses closely. The shapes inside a sentence are estimated from the spelling and can be up to about a fifth of a second off.
- **Do I need to code?** No. You write the words in a text file and paste the commands.
- **Do I need a fast computer?** No. Everything except the voice runs on an ordinary computer, with no graphics card. The 34-second sample takes about 15 seconds to make.
- **Can I use my own character?** Yes. Draw nine PNG pictures of the same size. See [Use your own character](#use-your-own-character).
- **Can it talk live with a visitor?** No. It speaks a script you wrote earlier.

<details>
<summary><strong>Full script</strong> (the whole of make_avatar.py, for reading on the web)</summary>

```python make_avatar.py
"""Make a talking avatar: a drawn character that speaks a script in a Timbre 3 voice, as a web page and a video.

Run it on the sample script:
    python3 make_avatar.py --script script.txt --out out/avatar
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech, and half the size of 48 kHz inside the web page
FPS = 25  # ffmpeg reads a list of still images at 25 a second, so every mouth change falls exactly on a frame
LEAD, GAP, TAIL = 0.6, 0.35, 1.0  # seconds of quiet before the first sentence, between sentences and at the end
EDGE = 0.04  # seconds kept on each side of a sentence, so soft first and last sounds are not cut
QUIET = 0.004  # sound energy below this share of the sentence's loudest moment (about 24 dB down) is silence
SHORT_QUIET = 0.12  # a "k" or "t" also makes a short gap; only a longer one closes the mouth
PAUSE = 0.18  # a silence this long is a real pause between two words
LAST = 0.6  # the last sound before a pause fades out early, so its shape gets this share of its usual time
SOFT = 0.06  # below this share of the loudest moment, a wide-open mouth is drawn half open
MAX_SENTENCE, MAX_SCRIPT = 300, 3000  # characters; a longer script makes a very large page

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
SENTENCE_END = re.compile(r"(?<=[.!?।॥])\s+|\n+")
LANGUAGE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")
COLOUR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
MOUTHS = ("closed", "small", "open", "wide", "round", "pucker")
LAYERS = ("body", "eyes_open", "eyes_closed", *(f"mouth_{m}" for m in MOUTHS))


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


# ---------------------------------------------------------------------------
# Reading the script and the drawings: check everything before the first request
# ---------------------------------------------------------------------------

def load_script(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8-sig").strip()
    if not text:
        raise ValueError(f"{path.name} is empty. Write what the character should say in it.")
    check_tags(text)
    if len(text) > MAX_SCRIPT:
        raise ValueError(f"{path.name} has {len(text)} characters. The most is {MAX_SCRIPT}, about four and a half "
                         "minutes. Split it into two scripts.")
    sentences = [s.strip() for s in SENTENCE_END.split(text) if s.strip()]
    for sentence in sentences:
        if not any(unit["shape"] for unit in units_of(sentence)):
            raise ValueError(f"{path.name} has a sentence with no words in it: {sentence!r}. "
                             "Put each tag just before the words it belongs to.")
        if len(sentence) > MAX_SENTENCE:
            raise ValueError(f"{path.name} has a sentence of {len(sentence)} characters. Split it into shorter "
                             f"sentences (up to {MAX_SENTENCE}).")
    return sentences


def load_character(folder: Path) -> tuple[dict[str, Path], tuple[int, int]]:
    """The nine drawings, all the same size, so they can be laid on top of each other."""
    files = {name: folder / f"{name}.png" for name in LAYERS}
    missing = [p.name for p in files.values() if not p.is_file()]
    if missing:
        raise ValueError(f"The character folder {folder.name} has no {', '.join(missing)}. It needs these nine "
                         f"drawings: {', '.join(p.name for p in files.values())}.")
    size = None
    for path in files.values():
        head = path.read_bytes()[:24]
        if head[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"{path.name} is not a PNG picture. Export it again as PNG.")
        this = struct.unpack(">II", head[16:24])
        size = size or this
        if this != size:
            raise ValueError(f"{path.name} is {this[0]} x {this[1]} but body.png is {size[0]} x {size[1]}. "
                             "All nine drawings must be the same size.")
    return files, size


# ---------------------------------------------------------------------------
# From spelling to mouth shapes. Hindi is written almost as it sounds, so the letters say which shape comes next.
# ---------------------------------------------------------------------------

VOWELS = {**dict.fromkeys("अऋृ", "small"), **dict.fromkeys("आाऑॉऒॊ", "open"),
          **dict.fromkeys("इिईीएेऎॆऐैऍॅ", "wide"), **dict.fromkeys("ओोऔौ", "round"), **dict.fromkeys("उुऊू", "pucker")}
SHORT_VOWELS = "अऋृइिउु"
LIPS = "पफबभम"  # the lips touch for these, the easiest moment for a viewer to notice
VIRAMA, NUKTA = "्", "़"
LATIN = {**dict.fromkeys("a", "open"), **dict.fromkeys("eiy", "wide"), "o": "round", **dict.fromkeys("uw", "pucker"),
         **dict.fromkeys("bmp", "closed")}
DIGITS = dict(zip("0123456789", "शून्य एक दो तीन चार पाँच छह सात आठ नौ".split()))


def to_devanagari(char: str) -> str:
    """Bengali, Tamil, Telugu and the other Indian scripts sit in Unicode in the same order as Devanagari."""
    code = ord(char)
    return chr(0x900 + (code - 0x900) % 0x80) if 0x980 <= code <= 0xD7F else char


def word_units(word: str) -> list[dict]:
    """One word as a list of {"shape", "weight"}: how the mouth looks, and for how long compared with the rest."""
    sounds: list[list] = []  # [kind, letter]: "C" a consonant, "V" a written vowel, "a" the unwritten short a
    units = []
    for char in map(to_devanagari, "".join(DIGITS.get(c, c) for c in word.lower())):
        if "क" <= char <= "ह" or "क़" <= char <= "य़":
            sounds += [["C", char], ["a", "अ"]]
        elif char == NUKTA and len(sounds) > 1:
            sounds[-2][1] = "f" if sounds[-2][1] == "फ" else sounds[-2][1]  # फ़ is said with the lips apart
        elif char == VIRAMA and sounds and sounds[-1][0] == "a":
            sounds.pop()
        elif char in VOWELS:
            if sounds and sounds[-1][0] == "a" and not "अ" <= char <= "औ":  # a vowel sign replaces the short a
                sounds.pop()
            sounds.append(["V", char])
        elif char in LATIN or "a" <= char <= "z":
            sounds.append(["L", char])
    # Hindi drops the short a at the end of a word, and in the middle between two spoken vowels (समझना: samajhna).
    kinds = [s[0] for s in sounds]
    if kinds.count("a") + kinds.count("V") > 1 and kinds[-1] == "a":
        sounds.pop()
    for i in range(len(sounds) - 3, 1, -1):
        around = [s[0] for s in sounds[i - 2:i + 3]]
        if around[0] in "aV" and around[1:4] == ["C", "a", "C"] and around[4:] and around[4] in "aV":
            del sounds[i]
    for i, (kind, char) in enumerate(sounds):
        if kind == "L":
            units.append({"shape": LATIN.get(char, "small"), "weight": 1.0})
        elif kind == "C" and char in LIPS:
            units.append({"shape": "closed", "weight": 0.8})
        elif kind == "C":  # other consonants happen inside the mouth: the lips are already in the next vowel's shape
            after = sounds[i + 1] if i + 1 < len(sounds) else None
            units.append({"shape": VOWELS.get(after[1], "small") if after else "small", "weight": 0.8})
        else:
            units.append({"shape": VOWELS[char], "weight": 0.6 if char in SHORT_VOWELS else 1.2})
    return units


def units_of(sentence: str) -> list[dict]:
    """The mouth shapes of a sentence in order. "word" numbers the words; "stop" marks a likely pause after a word."""
    units: list[dict] = []
    number = 0
    for token in re.findall(r"<[^<>\n]+>|[^\s<>]+", sentence):
        shapes = [] if token.startswith("<") else word_units(token)
        if shapes:
            units += [{**u, "word": number, "stop": False} for u in shapes]
            number += 1
        if units and (token == "<pauses>" or token.rstrip("\"'”’)")[-1:] in ",;:-–—"):
            units[-1]["stop"] = True
    return units


# ---------------------------------------------------------------------------
# From sound to timing: where the voice is, where it pauses, and where the lips must be shut
# ---------------------------------------------------------------------------

def read_samples(data: bytes) -> tuple[array, int]:
    with wave.open(io.BytesIO(data)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError("Timbre sent audio in an unexpected format. Expected 16-bit mono WAV.")
        rate, frames = w.getframerate(), w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames[:len(frames) - len(frames) % 2])
    return samples, rate


def loudness(samples: array, rate: int) -> list[float]:
    """Energy of every 10 ms, as a share of the loudest 10 ms."""
    win = rate // 100
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples), win)]
    peak = max(energy, default=0) or 1
    return [e / peak for e in energy]


def stretches(levels: list[float], shortest: float) -> list[tuple[float, float]]:
    """(start, end) of every stretch of speech. Silences shorter than `shortest` seconds don't split it."""
    found: list[list[int]] = []
    for i, level in enumerate(levels):
        if level > QUIET:
            if found and i - found[-1][1] < shortest * 100:
                found[-1][1] = i + 1
            else:
                found.append([i, i + 1])
    return [(a / 100, b / 100) for a, b in found if b - a >= 3]  # a click shorter than 30 ms is not speech


def split_units(units: list[dict], speech: list[tuple[float, float]]) -> list[list[dict]]:
    """Share the words out between the stretches of speech.

    Timbre returns audio without word timings, so this is an estimate: at each pause, pick the end of the
    word that should have been reached by then. A comma nearby wins, because voices pause at commas.
    """
    groups = []
    for n, (start, end) in enumerate(speech[:-1]):
        ends = [i + 1 for i in range(len(units) - 1) if units[i]["word"] != units[i + 1]["word"]]
        if not ends:
            break
        total = sum(u["weight"] for u in units)
        share = (end - start) / sum(b - a for a, b in speech[n:])

        def miss(cut: int) -> float:
            reached = sum(u["weight"] for u in units[:cut]) / total
            return abs(reached - share) - (0.15 if units[cut - 1]["stop"] else 0)

        cut = min(ends, key=miss)
        groups.append(units[:cut])
        units = units[cut:]
    return [*groups, units]


def time_units(units: list[dict], levels: list[float]) -> list[dict]:
    """Give every mouth shape of one sentence a start and an end, in seconds from the start of its audio."""
    speech = stretches(levels, PAUSE) or [(0.0, len(levels) / 100)]
    groups = split_units(units, speech)
    speech = [*speech[:len(groups) - 1], (speech[len(groups) - 1][0], speech[-1][1])]  # fewer words than pauses
    timed = []
    for group, (start, end) in zip(groups, speech):
        last = max(i for i, u in enumerate(group) if u["shape"] != "closed" or i == 0)
        group = [{**u, "weight": u["weight"] * LAST} if i >= last else u for i, u in enumerate(group)]
        scale = (end - start) / sum(u["weight"] for u in group)
        cursor, placed = start, []
        for unit in group:
            placed.append({"shape": unit["shape"], "start": cursor, "end": cursor + unit["weight"] * scale})
            cursor = placed[-1]["end"]
        # प, ब and म shut the lips, which makes a dip in the sound. Move each one onto the quietest moment nearby.
        for before, lips, after in zip(placed, placed[1:], placed[2:]):
            if lips["shape"] != "closed":
                continue
            half = (lips["end"] - lips["start"]) / 2
            low, high = (before["start"] + before["end"]) / 2 + half, (after["start"] + after["end"]) / 2 - half
            spots = range(round(low * 100), round(high * 100) + 1)
            if spots:
                middle = min(spots, key=lambda i: sum(levels[max(0, i - 2):i + 3])) / 100
                lips["start"], lips["end"] = middle - half, middle + half
                before["end"], after["start"] = lips["start"], lips["end"]
        timed += placed
    return timed


def mouth_frames(timed: list[dict], levels: list[float], count: int) -> list[str]:
    """The mouth shape of every video frame of one sentence: the spelling picks it, the loudness can override it."""
    speech = stretches(levels, SHORT_QUIET)
    frames = []
    for f in range(count):
        t = (f + 0.5) / FPS
        if not any(a <= t < b for a, b in speech):
            frames.append("closed")
            continue
        shape = next((u["shape"] for u in timed if t < u["end"]), "small")
        here = levels[int(f * 100 / FPS):int((f + 1) * 100 / FPS)]
        if shape in ("open", "round") and max(here, default=0) < SOFT:
            shape = "small"
        frames.append(shape)
    for f in range(1, count - 1):  # one frame of an open shape is a flicker, but lips can meet that briefly
        if frames[f] != "closed" and frames[f - 1] != frames[f] != frames[f + 1]:
            frames[f] = frames[f + 1] if frames[f + 1] != "closed" else frames[f - 1]
    return frames


def blink_frames(count: int) -> list[str]:
    """Open eyes, with a short blink every 2.6 to 4.4 seconds. The same every run, so a re-run gives the same video."""
    eyes, nxt, step = ["open"] * count, int(1.8 * FPS), 0
    while nxt < count - 4:
        eyes[nxt:nxt + 4] = ["closed"] * 4
        nxt += int((3.4, 2.6, 4.4, 3.0)[step % 4] * FPS)
        step += 1
    return eyes


# ---------------------------------------------------------------------------
# Voice and layout: one Timbre request per sentence, joined with short gaps
# ---------------------------------------------------------------------------

def voice_sentences(client: TimbreClient, sentences: list[str], voice: str, language: str, speed: float,
                    folder: Path) -> tuple[list[tuple[array, int]], int]:
    """Voice every sentence. Only new or changed ones are sent. Returns the clips and the characters sent."""
    manifest_path = folder / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    clips, char_count = [], 0
    try:
        for n, sentence in enumerate(sentences, start=1):
            entry = {"text": sentence, "voice": voice, "language": language, "speed": speed, "audio": AUDIO}
            key = json.dumps(entry, ensure_ascii=False, sort_keys=True).encode("utf-8")
            path = folder / f"{hashlib.sha256(key).hexdigest()[:12]}.wav"  # named by content, so moving a sentence is free
            old = manifest.get(path.name)
            # dry_run.py saves beeps. A real run must never keep them
            if not old or not path.exists() or (old.get("test_run") and not os.getenv("TIMBRE_DRY_RUN")):
                client.synthesize(sentence, voice=voice, language=language, speed=speed, audio_config=AUDIO,
                                  output_file=path)
                manifest[path.name] = {**entry, "test_run": True} if os.getenv("TIMBRE_DRY_RUN") else entry
                char_count += len(sentence)
            try:
                samples, rate = read_samples(path.read_bytes())
            except (wave.Error, EOFError):
                raise ValueError(f"The saved sound file {path.name} is damaged. Delete the clips folder in "
                                 f"{folder.parent} and run again.") from None
            clips.append((samples, rate))
            print(f"  {n:>2}  {len(samples) / rate:>4.1f}s  {TAG_RE.sub('', sentence).strip()}")
    finally:  # keep what was voiced, so a re-run after an error doesn't repeat work
        folder.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return clips, char_count


def animate(sentences: list[str], clips: list[tuple[array, int]]) -> dict:
    """Join the clips into one track and work out the mouth, eyes and loudness of every video frame."""
    rate = clips[0][1]
    per_frame = rate // FPS
    joined = array("h", bytes(2 * per_frame * round(LEAD * FPS)))
    mouth, levels_out = ["closed"] * round(LEAD * FPS), [0.0] * round(LEAD * FPS)
    lines = []
    for n, (sentence, (samples, _)) in enumerate(zip(sentences, clips)):
        speech = stretches(loudness(samples, rate), PAUSE)
        if speech:  # cut the silence Timbre leaves around a sentence
            samples = samples[int(max(0, speech[0][0] - EDGE) * rate):int((speech[-1][1] + EDGE) * rate)]
        samples = samples + array("h", bytes(2 * (-len(samples) % per_frame)))  # whole frames, so nothing drifts
        levels, count = loudness(samples, rate), len(samples) // per_frame
        shapes = mouth_frames(time_units(units_of(sentence), levels), levels, count)
        lines.append({"text": " ".join(TAG_RE.sub(" ", sentence).split()), "start": len(mouth) / FPS,
                      "end": (len(mouth) + count) / FPS})
        joined += samples
        mouth += shapes
        levels_out += [round(max(levels[f * 100 // FPS:(f + 1) * 100 // FPS]) ** 0.5, 3) for f in range(count)]
        quiet = round((TAIL if n == len(clips) - 1 else GAP) * FPS)
        joined += array("h", bytes(2 * per_frame * quiet))
        mouth += ["closed"] * quiet
        levels_out += [0.0] * quiet
    return {"samples": joined, "rate": rate, "mouth": mouth, "eyes": blink_frames(len(mouth)),
            "levels": levels_out, "sentences": lines}


# ---------------------------------------------------------------------------
# The web page and the video
# ---------------------------------------------------------------------------

def data_uri(path: Path, kind: str) -> str:
    return f"data:{kind};base64," + base64.b64encode(path.read_bytes()).decode()


def write_page(path: Path, show: dict, files: dict[str, Path], size: tuple[int, int], wav: Path, language: str,
               colour: str) -> None:
    """One file with the drawings, the voice and the timings inside, so it can be sent to anyone as it is."""
    data = {"fps": FPS, "language": language, "background": colour, "size": size, "mouth": show["mouth"], "eyes": show["eyes"],
            "levels": show["levels"], "sentences": show["sentences"],
            "images": {name: data_uri(p, "image/png") for name, p in files.items()},
            "audio": data_uri(wav, "audio/wav")}
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")  # a script could contain "</script>"
    page = (HERE / "avatar_template.html").read_text(encoding="utf-8")
    path.write_text(page.replace("/*AVATAR_DATA*/null", text), encoding="utf-8")


def write_image_list(path: Path, track: list[str], prefix: str, files: dict[str, Path]) -> None:
    """ffmpeg's list format: which drawing to show, and for how long."""
    lines, start = ["ffconcat version 1.0"], 0
    for f in range(1, len(track) + 1):
        if f == len(track) or track[f] != track[start]:
            name = files[prefix + track[start]].resolve().as_posix().replace("'", "'\\''")
            lines += [f"file '{name}'", f"duration {(f - start) / FPS:.2f}"]
            start = f
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_video(out: Path, show: dict, files: dict[str, Path], size: tuple[int, int], colour: str) -> None:
    """Background, body, mouth and eyes on top of each other, plus the voice. H.264 needs an even width and height."""
    write_image_list(out / "mouth.txt", show["mouth"], "mouth_", files)
    write_image_list(out / "eyes.txt", show["eyes"], "eyes_", files)
    seconds = len(show["mouth"]) / FPS
    made = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y",
         "-f", "lavfi", "-i", f"color=c=0x{colour[1:]}:s={size[0] // 2 * 2}x{size[1] // 2 * 2}:r={FPS}:d={seconds}",
         "-i", str(files["body"].resolve()),
         "-f", "concat", "-safe", "0", "-i", "mouth.txt", "-f", "concat", "-safe", "0", "-i", "eyes.txt",
         "-i", "voice.wav",
         "-filter_complex", "[0][1]overlay[a];[a][2]overlay[b];[b][3]overlay,format=yuv420p[v]",
         "-map", "[v]", "-map", "4:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-t", str(seconds), "-movflags", "+faststart", "avatar.mp4"],
        cwd=out, capture_output=True, text=True, errors="replace")
    if made.returncode:
        reason = (made.stderr.strip().splitlines() or ["no reason given"])[-1]
        raise ValueError(f"ffmpeg could not make avatar.mp4: {reason}. The web page and the voice are saved. "
                         "Add --no-video to skip the video.")
    for name in ("mouth.txt", "eyes.txt"):
        (out / name).unlink()


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows can't print Hindi into a file or a pipe without this
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--script", type=Path, default=HERE / "script.txt", help="what the character says")
    parser.add_argument("--voice", default="Riyaa", help="one of the 13 voices")
    parser.add_argument("--language", default="hi-IN", help="the language of the script, like hi-IN")
    parser.add_argument("--speed", type=float, choices=SPEEDS, default=1.0)
    parser.add_argument("--character", type=Path, default=HERE / "character", help="the folder with the nine drawings")
    parser.add_argument("--background", default="#ffd9a0", help='a colour like "#ffd9a0"')
    parser.add_argument("--out", type=Path, default=HERE / "out/avatar")
    parser.add_argument("--video", action=argparse.BooleanOptionalAction, default=True,
                        help="--no-video makes only the web page and the voice")
    args = parser.parse_args()

    if args.voice not in VOICES:
        raise ValueError(f"'{args.voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
    if not LANGUAGE_RE.match(args.language):
        raise ValueError(f"'{args.language}' is not a language code. Write it like hi-IN or en-IN.")
    if not COLOUR_RE.match(args.background):
        raise ValueError(f"'{args.background}' is not a colour. Write it in quotes like \"#ffd9a0\" "
                         "(a # and six characters, 0 to 9 or a to f).")
    sentences = load_script(args.script)
    files, size = load_character(args.character)
    client = TimbreClient()

    clips, char_count = voice_sentences(client, sentences, args.voice, args.language, args.speed, args.out / "clips")
    show = animate(sentences, clips)
    voice = args.out / "voice.wav"
    with wave.open(str(voice), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(show["rate"])
        w.writeframes(show["samples"].tobytes())
    write_page(args.out / "avatar.html", show, files, size, voice, args.language, args.background)
    (args.out / "timings.json").write_text(json.dumps(
        {k: show[k] for k in ("sentences", "mouth", "eyes")} | {"fps": FPS}, ensure_ascii=False), encoding="utf-8")
    made = "avatar.html"
    if args.video and shutil.which("ffmpeg"):
        write_video(args.out, show, files, size, args.background)
        made += ", avatar.mp4"
    elif args.video:
        print("Note: ffmpeg is not installed, so there is no video. The web page works without it.", file=sys.stderr)
    if "avatar.mp4" not in made and (args.out / "avatar.mp4").exists():
        print("Note: avatar.mp4 in this folder is from an earlier run. It does not match the new web page.", file=sys.stderr)
    try:
        shown = os.path.relpath(args.out)  # short and readable when the folder is under this one
    except ValueError:  # on another drive (Windows)
        shown = str(args.out)
    print(f"Saved {made} and voice.wav to {shown if not shown.startswith('..') else args.out}. "
          f"Length: {len(show['mouth']) / FPS:.1f}s. Characters: {char_count}")


if __name__ == "__main__":
    run(main)
```

</details>
