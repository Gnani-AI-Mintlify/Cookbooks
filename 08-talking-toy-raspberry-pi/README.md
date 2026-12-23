# Talking toy on Raspberry Pi

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Make the voice clips for a toy once on your laptop, then play them on a Raspberry Pi at the press of a button, with no internet.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is all seven clips this cookbook makes from [phrases.json](phrases.json), one after another, 40 seconds in all: three hellos, two stories and two goodnights. (It was made on a laptop, not recorded from a Pi.)

| | |
|---|---|
| **Time needed** | About 15 minutes for the laptop part, plus the time to wire up and set up the Pi |
| **Cost** | About ₹0.81 to make the sample's clips (451 characters), once. Playing them is free forever. |
| **Difficulty** | Intermediate. The laptop part needs no coding. The Pi part needs simple wiring and a few typed commands. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| **What else you need** | For the toy itself: a Raspberry Pi, a small speaker, three push buttons and some jumper wires ([details](#4-a-raspberry-pi-running-raspberry-pi-os)). You can do the laptop part first and get these later. |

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
11. [Safety and privacy](#safety-and-privacy)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

A **Raspberry Pi** is a small, cheap computer about the size of a credit card. You can plug a speaker and push buttons into it, which makes it a good brain for a toy.

This cookbook builds a toy with three buttons. Each button plays a Hindi phrase in a child-friendly voice:

| Button | Plays | Example phrase |
|---|---|---|
| **Button 1** | **hello**, a giggling hello | `<giggle> नमस्ते दोस्त! आज हम क्या खेलें?` ("Hello friend! What shall we play today?") |
| **Button 2** | **story**, a whispered one-line bedtime story | `<whispers> सुनो, एक राज़ की बात बताऊँ? ...` ("Listen, shall I tell you a secret? ...") |
| **Button 3** | **goodnight**, a sleepy, yawning goodnight | `<yawns> मुझे तो नींद आ रही है। ...` ("I'm getting sleepy. ...") |

Each button has two or three phrases and picks one at random, so the toy doesn't repeat itself.

**It works in two parts:**

| Part | Where | What happens | Needs internet and a key? |
|---|---|---|---|
| **1. Make the clips** (`render`) | Your laptop | The program reads the phrases from [phrases.json](phrases.json) and sends each one to Gnani's text-to-speech service (called **Timbre 3**), which turns written text into spoken audio. Each phrase is saved as a small sound file. You do this once. | **Yes** |
| **2. Play the clips** (`play`) | The Raspberry Pi | You copy those sound files to the Pi. When a child presses a button, the Pi plays one of that button's clips through a speaker. | **No.** The toy works anywhere, and your key never leaves your laptop. |

**You give it one file:**

| File | What's in it | Example |
|---|---|---|
| **The phrases file** ([phrases.json](phrases.json)) | The voice, the language, which button plays which group, and the phrases in each group. | `"hello": ["<giggle> नमस्ते दोस्त! आज हम क्या खेलें?", ...]` |

**You get:**

| You get | What it is |
|---|---|
| **A folder of clips** (`toy_audio`) | One folder per button (`hello`, `story`, `goodnight`), each with numbered clips like `00.wav`. |
| **`index.json`** | A small list inside `toy_audio` that tells the Pi which button plays which clips. |

The phrases also use small **audio tags**, like `<giggle>`, `<whispers>` and `<yawns>`, which make the voice giggle, whisper or yawn at that point.

## Why is the sample in Hindi?

**Why Hindi?** The toy is made for young children, and many children in India hear Hindi at home. Timbre 3 is built for Indian languages, so the sample is a set of short, playful Hindi phrases in a warm female voice (**Tarika**). It also shows off the audio tags that give a toy its personality: a giggle, a whisper and a yawn.

**Why Hindi script and not English letters?** The voice reads exactly what you write. When Hindi is written in Hindi script (देवनागरी), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("namaste dost") can be read in more than one way, so the voice may guess wrong.

**What you can write, and what to expect:**

| What you write | Example | Set `language` in [phrases.json](phrases.json) to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `<giggle> नमस्ते दोस्त!` | `hi-IN` | **Recommended.** This is what the sample uses and what was tested (on a laptop). |
| **English** | `<giggle> Hello, friend!` | `en-IN` (Indian English) | Should work, but **not tested** with this cookbook. Make one clip first and listen ([how](#try-a-one-phrase-test-first)). |
| **Hindi, typed in English letters** ("Hinglish" typing) | `<giggle> Namaste dost!` | `hi-IN` | **Not recommended, and not tested.** Words may be read like English and sound wrong. Retype the phrase in Hindi script instead (tip below). |
| **Hindi with a few English words** | `<giggle> चलो, गेम खेलें!` | `hi-IN` | Write the English word in Hindi script too (गेम, not "game") so the whole phrase is read in one smooth voice. Not tested. |

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `namaste` in English letters and it turns into `नमस्ते` as you go. Paste the result into your phrases file.

Other Indian languages, such as Tamil (`ta-IN`), Bengali (`bn-IN`) or Marathi (`mr-IN`), are written the same way: in that language's own script, with the matching code in `language`. These have **not been tested** with this cookbook, so make one clip first and listen.

The toy uses **one voice and one language** for all its phrases. The program does not translate: write the phrases in the language you want to hear.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [talking_toy.py](talking_toy.py) | **The program itself.** On your laptop it makes the clips (`render`). On the Pi it plays them (`play`). You copy it to the Pi too. | No |
| [dry_run.py](dry_run.py) | **The free tester.** Runs the laptop part against a pretend Gnani service, so nothing is charged ([Step 4](#step-4-test-it-for-free)). Laptop only. | No |
| [phrases.json](phrases.json) | **The phrases file:** the toy's phrases, its voice and language, and which button plays which group of phrases. | Only to change what the toy says ([how](#change-what-the-toy-says)) |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. Laptop only. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons the laptop part needs. The Pi needs none of them. | No |
| [sample.mp3](sample.mp3) | What the finished clips sound like, so you know what to expect. | No |
| `toy_audio/` | Appears after [Step 5](#step-5-make-the-clips-for-real). The finished clips, one folder per button, plus an `index.json` list. You copy this whole folder to the Pi. | No |
| `out/` | Appears after the free test in [Step 4](#step-4-test-it-for-free). Holds test files only. You can delete it. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons), your API key and, for the toy itself, the Raspberry Pi parts below.

## Before you start (one time only)

You need three things on your laptop. If you have already done this for another cookbook, skip to [point 4](#4-a-raspberry-pi-running-raspberry-pi-os).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. Only your laptop needs it, never the Pi.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`08-talking-toy-raspberry-pi`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
- **Mac:** in Finder, right-click this folder and choose **Services > New Terminal at Folder**. (If you don't see it, open the **Terminal** app, type `cd ` with a space after it, drag this folder into the window, and press **Enter**.)

**Keep this window open.** Every laptop command in this guide is typed into it.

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

For the toy itself, you also need the parts below. You can do the laptop steps first and get these later.

### 4. A Raspberry Pi running Raspberry Pi OS

Any model with GPIO pins (the row of 40 metal pins) works. Set it up with the free [Raspberry Pi Imager](https://www.raspberrypi.com/software/), which puts Raspberry Pi OS on its memory card. Raspberry Pi OS already includes Python and the two tools this toy uses: `gpiozero` (reads the buttons) and `aplay` (plays sound). **You don't install anything on the Pi.**

### 5. A small speaker

Plug it into the Pi's 3.5 mm headphone jack, or use a USB speaker or an audio add-on board. (A Raspberry Pi 5 has no headphone jack, so use USB or an add-on board there.)

### 6. Three push buttons and some jumper wires

Each button connects one GPIO pin to a ground (GND) pin. **No resistors are needed.** Using the Pi's pin numbers (pin 1 is the one with the square solder pad, nearest the memory card):

| Button | Plays | One leg to | Other leg to |
|---|---|---|---|
| 1 | hello | GPIO 17 (pin 11) | a GND pin, for example pin 9 |
| 2 | story | GPIO 27 (pin 13) | a GND pin, for example pin 14 |
| 3 | goodnight | GPIO 22 (pin 15) | a GND pin, for example pin 6 |

Search "Raspberry Pi GPIO pinout" for a picture of the pins if you need one.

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

In this cookbook, Steps 7 to 10 also have boxes headed **On the Pi:**. Those are typed into a terminal on the Raspberry Pi, not on your laptop.

## Run it, step by step

**Steps 1 to 6 happen on your laptop**, in the same terminal window you opened in [Before you start](#3-a-terminal-open-in-this-folder). **Steps 7 to 10 happen on the Raspberry Pi.**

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

**Where to type this:** in the same terminal window, with the line starting with `(.venv)`. If you closed it, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**4a. Make test clips.** This runs the laptop part against a pretend version of Gnani's service. **Nothing is sent and nothing is charged.** It tells you how many characters a real run would bill.

**Windows:**

```powershell
python dry_run.py talking_toy.py render --out out/test_toy_audio
```

**Mac:**

```bash
python3 dry_run.py talking_toy.py render --out out/test_toy_audio
```

**You should see** one line per clip, then a summary:

```text
  hello/00.wav  <giggle> नमस्ते दोस्त! आज हम क्या खेलें?
  hello/01.wav  <laugh> अरे, तुम आ गए! मैं तुम्हारा ही इंतज़ार कर
  ...
  goodnight/01.wav  <slow> आँखें बंद करो, और तारे गिनो। <whispers> एक,
Rendered 7 clips. Billable characters: 451
Copy the whole out\test_toy_audio/ folder to the Pi.
[dry run] 7 request(s), 451 billable characters
```

(On a Mac the folder is written `out/test_toy_audio/`.) The test clips in `out/test_toy_audio` are just beeps, because nothing was really sent. That's expected. **Don't copy them to the Pi.**

**4b. Try the "play" part on your laptop**, using your keyboard in place of buttons:

**Windows:**

```powershell
python talking_toy.py play --audio out/test_toy_audio --keyboard
```

**Mac:**

```bash
python3 talking_toy.py play --audio out/test_toy_audio --keyboard
```

Type `2` and press **Enter**, then `3` and **Enter**, then `q` and **Enter** to quit. **You should see** something like:

```text
Press 1 for hello, 2 for story, 3 for goodnight, q to quit.
>   (would play) out\test_toy_audio\story\01.wav
>   (would play) out\test_toy_audio\goodnight\01.wav
>
```

Your laptop doesn't have the Pi's `aplay` sound player, so it prints which clip it *would* play instead. Run it a few times and you'll see a different clip picked each time.

### Step 5: Make the clips for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python talking_toy.py render --out toy_audio
```

**Mac:**

```bash
python3 talking_toy.py render --out toy_audio
```

This takes about a minute and costs about ₹0.81. **You should see** the same seven lines as in the test, one per clip, ending with:

```text
Rendered 7 clips. Billable characters: 451
Copy the whole toy_audio/ folder to the Pi.
```

### Step 6: Listen on your laptop

Open the new `toy_audio` folder inside this folder. You'll find:

| File or folder | What it is | What to do with it |
|---|---|---|
| **hello**, **story**, **goodnight** (folders) | One folder per button, each with numbered clips like `00.wav` and `01.wav`. | Double-click any clip to hear it. Together they should sound like [sample.mp3](sample.mp3). |
| **index.json** | Tells the Pi which button plays which clips. | **Don't delete it.** The Pi needs it. |

### Step 7: Copy the files to the Pi

The Pi needs two things from this folder: **the program `talking_toy.py`** and **the whole `toy_audio` folder**. Put them together in a folder called `toy` in the Pi's home folder (`/home/your-user/toy`).

**The easy way: a USB stick.** Copy `talking_toy.py` and the `toy_audio` folder onto a USB stick. Plug it into the Pi, open the Pi's File Manager, make a new folder called `toy` in your home folder, and copy both into it.

**Over the network.** If the Pi is on the same Wi-Fi and has SSH turned on (you can tick this in Raspberry Pi Imager, or turn it on in the Pi's **Raspberry Pi Configuration > Interfaces**), type these two commands into the terminal **on your laptop** (the same commands on Windows and Mac). Replace `your-user` with your user name on the Pi, and `raspberrypi.local` with your Pi's name if you changed it. Each command asks for the Pi's password.

**7a. Make the `toy` folder on the Pi:**

```bash
ssh your-user@raspberrypi.local mkdir -p toy
```

**7b. Copy the program and the clips into it:**

```bash
scp -r toy_audio talking_toy.py your-user@raspberrypi.local:~/toy/
```

`ssh` and `scp` are built into Windows 10 and 11 and every Mac.

### Step 8: Test with the keyboard on the Pi

**Where to type this:** in a terminal **on the Pi**. Open the **Terminal** app on the Pi's desktop, or connect from your laptop with `ssh your-user@raspberrypi.local`.

**8a. Go into the toy folder:**

**On the Pi:**

```bash
cd ~/toy
```

**8b. Test the speaker without buttons:**

**On the Pi:**

```bash
python3 talking_toy.py play --audio toy_audio --keyboard
```

**You should see:**

```text
Press 1 for hello, 2 for story, 3 for goodnight, q to quit.
```

Type `1` and press **Enter**. You should hear a hello from the speaker. Type `q` and press **Enter** to quit.

### Step 9: Play with the buttons

**Where to type this:** the same Pi terminal as Step 8, still in the `toy` folder (if you opened a new one, run [Step 8a](#step-8-test-with-the-keyboard-on-the-pi) first).

**On the Pi:**

```bash
python3 talking_toy.py play --audio toy_audio
```

**You should see:**

```text
Toy ready. Press a button.
```

**Press each button:** you should hear a hello, a story or a goodnight. Press **Ctrl + C** to stop. It prints `Stopped.`

### Step 10: Make it start with the Pi

So the toy works as soon as it's switched on, with no screen or keyboard, tell the Pi to start it at every boot.

**10a. Open the Pi's start-up list:**

**On the Pi:**

```bash
crontab -e
```

The first time, it asks which editor to use. Type `1` (nano) and press **Enter**.

**10b. Add this line at the very bottom of the file:**

```text
@reboot cd ~/toy && python3 talking_toy.py play --audio toy_audio
```

Press **Ctrl + O**, then **Enter** to save, then **Ctrl + X** to close.

**10c. Restart the Pi:**

**On the Pi:**

```bash
sudo reboot
```

When it's back on, the buttons work without you doing anything.

To stop this later, run `crontab -e` again and delete that line.

## Make it your own

### Change what the toy says

Open [phrases.json](phrases.json) in any text editor (Notepad, TextEdit, VS Code).

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

#### The settings in phrases.json

| Setting | What it means | Rules |
|---|---|---|
| `language` | The language of the phrases. `hi-IN` means Hindi. | Use `en-IN` for English, or another code such as `ta-IN` (Tamil). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |
| `voice` | The voice that reads every phrase. | One of the [13 voices](#the-13-voices) below. Spelling and capital letters matter. |
| `buttons` | Matches each GPIO pin number to a group of phrases. `"17": "hello"` means the button on GPIO 17 plays a hello. | The pin number goes in quotes. With `--keyboard`, key 1 is the first button listed here, key 2 the second, and so on. |
| `phrases` | The phrases in each group. | Every group named in `buttons` must have phrases here, with the same spelling. **Always put a group's phrases in square brackets `[ ]`, even if there is only one**, each phrase in double quotes, separated by commas. |

Every phrase is made into a clip, even in a group no button plays, so delete groups you don't use.

#### Example: the sample file, explained

Here is the whole sample file. The left side is exactly what's in [phrases.json](phrases.json). The right side (after `->`) is an explanation and is **not** part of the file.

```text
{                                                    -> the file starts with {
  "language": "hi-IN",                               -> the phrases are in Hindi
  "voice": "Tarika",                                 -> every phrase is read by Tarika
  "buttons": {"17": "hello", "27": "story", "22": "goodnight"},
                                                     -> GPIO 17 plays "hello", 27 "story", 22 "goodnight"
  "phrases": {                                       -> the groups of phrases start here
    "hello": [                                       -> the "hello" group, in square brackets
      "<giggle> नमस्ते दोस्त! आज हम क्या खेलें?",           -> becomes hello/00.wav
      "<laugh> अरे, तुम आ गए! मैं तुम्हारा ...",            -> becomes hello/01.wav
      "<giggle> मुझे गुदगुदी हो रही है! फिर से दबाओ!"       -> hello/02.wav (last one: no comma after it)
    ],                                               -> end of the group, then a comma
    "story": [                                       -> the "story" group
      "<whispers> एक जंगल में ... <pauses> ...",         -> story/00.wav, with a short pause inside
      "<whispers> सुनो, एक राज़ की बात बताऊँ? ..."        -> story/01.wav
    ],
    "goodnight": [                                   -> the "goodnight" group
      "<yawns> मुझे तो नींद आ रही है। ...",               -> goodnight/00.wav
      "<slow> आँखें बंद करो, और तारे गिनो। ..."           -> goodnight/01.wav
    ]                                                -> last group: no comma after it
  }
}                                                    -> the file ends with }
```

#### A blank template to start from

Copy this into a new file called, say, `my_phrases.json`, then replace the phrases. This one is in English, so `language` is `en-IN` (English has **not been tested** with this cookbook, so make one clip first).

```json
{
  "language": "en-IN",
  "voice": "Tarika",
  "buttons": {"17": "hello", "27": "story", "22": "goodnight"},
  "phrases": {
    "hello": [
      "<giggle> Hello, friend! What shall we play today?",
      "<laugh> Oh, you're back! I was waiting for you."
    ],
    "story": [
      "<whispers> Once upon a time, a little rabbit lived in the forest. <pauses> She loved talking to the moon."
    ],
    "goodnight": [
      "<yawns> I'm getting sleepy. <whispers> Good night, sweet dreams."
    ]
  }
}
```

Keep the commas, quotes and brackets exactly as in the example. The last phrase in a group and the last group have **no comma** after them.

#### Run your own phrases file

To keep the sample and use a new file instead, save yours as, say, `my_phrases.json` in this folder. Test it for free first, the same way as in [Step 4](#step-4-test-it-for-free):

**Windows:**

```powershell
python dry_run.py talking_toy.py render --phrases my_phrases.json --out out/test_my_toy
```

**Mac:**

```bash
python3 dry_run.py talking_toy.py render --phrases my_phrases.json --out out/test_my_toy
```

Then make the real clips:

**Windows:**

```powershell
python talking_toy.py render --phrases my_phrases.json --out toy_audio
```

**Mac:**

```bash
python3 talking_toy.py render --phrases my_phrases.json --out toy_audio
```

After any change, copy the new `toy_audio` folder to the Pi again ([Step 7](#step-7-copy-the-files-to-the-pi)). Every phrase is made again, so a re-run costs the same as the first one.

#### Try a one-phrase test first

Before a full set in a new language or with a new voice, make a phrases file with just one group and one phrase, make the clip for real (it costs a few paise), and listen. If it sounds right, write the rest.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own phrases before you pick one.

### Add a fourth button

1. **Wire the new button** to a free GPIO pin (for example GPIO 23, which is pin 16) and a GND pin.
2. **In [phrases.json](phrases.json), add it to `buttons`**, like `"23": "song"`.
3. **Add a `"song": [...]` group** to `phrases`, with at least one phrase.
4. **Make the clips again** ([Step 5](#step-5-make-the-clips-for-real)) and copy them across ([Step 7](#step-7-copy-the-files-to-the-pi)).

### Add feelings with audio tags

Put a tag in angle brackets where the voice should change: `<yawns> मुझे तो नींद आ रही है।`. The effect lasts until the next tag or the end of the phrase.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is charged**.

**Tips for a toy:**

- **Tags carry a toy's personality.** `<giggle>` on hello and `<yawns>` on goodnight do more than any line of dialogue.
- **`<whispers>` makes a story feel like a secret**, which suits bedtime.
- **Avoid `<shouting>` and `<excited>` on a small speaker.** They distort and can startle young children.

## If something goes wrong

The program checks your phrases before it sends anything, so most mistakes cost nothing. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac or Pi) | A Mac and a Raspberry Pi call it `python3`. | Use the **Mac** boxes (or the **On the Pi** boxes) in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `No module named 'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Unknown audio tag(s) ['wisper']` | A tag in [phrases.json](phrases.json) is misspelled or not supported. | Fix it using the [list of 13 tags](#add-feelings-with-audio-tags). |
| `'Tarika ' is not a voice this cookbook uses` | The voice name in [phrases.json](phrases.json) is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: Expecting ',' delimiter` (or another message starting `Expecting`) | [phrases.json](phrases.json) has a typing slip, often a missing comma or quote mark. | Compare your line with the ones around it. Every phrase needs double quotes, and phrases are separated by commas. See [the example](#example-the-sample-file-explained). |
| `Error: Missing field 'voice' in an input file.` (or `'language'`, `'buttons'`, `'phrases'`) | One of the four settings is missing from your phrases file, or misspelled. | Add it back, spelled exactly as in [the settings table](#the-settings-in-phrasesjson). |
| `Error: File not found: ...my_phrases.json` | There's no phrases file with that name in this folder. | Check the spelling after `--phrases`, and that the file is saved in this folder. |
| `Error: The "hello" phrases must be a list in square brackets` | A group's phrases are written without square brackets, like `"hello": "..."`. The program stops before anything is charged. | Put the phrases in square brackets: `"hello": ["..."]`. |
| `Error: File not found: ...index.json` | `play` can't find the clips. | Make the clips first ([Step 5](#step-5-make-the-clips-for-real)), and check the folder name after `--audio`. On the Pi, run `cd ~/toy` first. |
| `Error: Missing field 'hello' in an input file.` | A group named in `buttons` has no phrases with the same name. | Make `buttons` and `phrases` use the same group names, then make the clips again. |
| `No module named 'gpiozero'` | You ran `play` without `--keyboard` on a computer that isn't a Raspberry Pi, or the Pi doesn't run Raspberry Pi OS. | On your laptop, add `--keyboard`. On a Pi, run `sudo apt install python3-gpiozero`. |
| `(would play) ...` on the Pi, and no sound | The Pi can't find `aplay`. | Run `sudo apt install alsa-utils` on the Pi. |
| No sound and no message on the Pi | The sound is going to the wrong output, or the volume is down. | Right-click the speaker icon on the Pi's desktop and choose your speaker, or run `sudo raspi-config` and pick **System Options > Audio**. Test with `aplay toy_audio/hello/00.wav`. |
| A button does nothing | It's wired to the wrong pin, or not to GND. | Check the [wiring table](#6-three-push-buttons-and-some-jumper-wires). Test the clips with `--keyboard` first to rule out the speaker. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice sounds wrong or reads Hindi words like English | The phrases are Hindi typed in English letters, or `language` doesn't match the phrases. | Write Hindi in Hindi script and check `language` in [phrases.json](phrases.json). See [Why is the sample in Hindi?](#why-is-the-sample-in-hindi) |

## How it works, in one picture

```mermaid
flowchart LR
  subgraph Laptop
    A[phrases.json] --> B[render: Timbre 3]
    B --> C[toy_audio/]
  end
  C -- copy once --> D
  subgraph Raspberry Pi, offline
    D[toy_audio/] --> E[button press]
    E --> F[random clip in that group]
    F --> G[aplay to speaker]
  end
```

Reading it left to right:

1. **phrases.json** is the file you give it: the phrases, the voice and the buttons.
2. **render: Timbre 3.** On your laptop, the program checks every tag, then sends each phrase to Gnani's service and saves the spoken clip.
3. **toy_audio/** is the folder of finished clips, with `index.json` saying which button plays which clips.
4. **Copy once.** You move that folder to the Pi. After this the Pi never needs the internet.
5. **Button press.** The Pi waits for one of the three buttons.
6. **Random clip in that group.** It picks one of that button's clips at random.
7. **aplay to speaker.** It plays the clip through the speaker.

Making the clips in advance is the point. Clips play instantly with no network, and the API key never leaves your laptop.

## For developers: how the code works

Everything is in one file, [talking_toy.py](talking_toy.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. It imports `requests` only when called, so the Pi doesn't need it. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep as long as the phrase, runs `talking_toy.py render` unchanged, logs every request to `out/dry_run_requests.json` and prints the billable character count. Laptop only. |
| `ALLOWED_TAGS`, `check_tags()` | The 13 supported tags, and a check that fails before any paid request. |
| `render()` | Laptop side: checks tags, synthesises every phrase at 22.05 kHz, writes `toy_audio/<group>/NN.wav` and `index.json`. |
| `play_clip()` | Plays a random clip with `aplay`, or prints it when `aplay` isn't there or `--dry-run` is set. |
| `play()` | Pi side: reads `index.json`, then either a keyboard loop or `gpiozero` buttons. |
| `main()` | The two subcommands, `render` and `play`. |

### Step 1: Write the phrases

Group phrases by what each button does. Several phrases per button make the toy feel less repetitive.

```json phrases.json
{
  "language": "hi-IN",
  "voice": "Tarika",
  "buttons": {"17": "hello", "27": "story", "22": "goodnight"},
  "phrases": {
    "hello": ["<giggle> नमस्ते दोस्त! आज हम क्या खेलें?", "<giggle> मुझे गुदगुदी हो रही है! फिर से दबाओ!"],
    "story": ["<whispers> सुनो, एक राज़ की बात बताऊँ? <pauses> पेड़ भी रात को सपने देखते हैं।"],
    "goodnight": ["<yawns> मुझे तो नींद आ रही है। <whispers> शुभ रात्रि, मीठे सपने।"]
  }
}
```

### Step 2: Render on your laptop

Every request names the Timbre 3 model, set once as `MODEL` at the top of the script. 22.05 kHz is plenty for a small speaker and keeps the files light.

```python
small = AudioConfig(sample_rate=22050)
client.synthesize(text, voice=toy["voice"], model=MODEL, language=toy["language"],
                  audio_config=small, output_file=path)
```

```bash
python3 talking_toy.py render --phrases phrases.json --out toy_audio
scp -r toy_audio talking_toy.py your-user@raspberrypi.local:~/toy/
```

### Step 3: Play on the Pi

Each button plays a random clip from its group through `aplay`.

```python
for pin, category in buttons.items():
    button = Button(int(pin), bounce_time=0.1)
    button.when_pressed = lambda cat=category: play_clip(audio_dir, clips[cat], dry_run)
    held.append(button)  # keep a reference so the button stays active
```

```bash
python3 talking_toy.py play --audio toy_audio
```

No buttons yet? Test from the keyboard: `python3 talking_toy.py play --audio toy_audio --keyboard`

### Command-line options

`render` (on your laptop):

| Option | Default | Meaning |
|---|---|---|
| `--phrases` | `phrases.json` | The phrases file |
| `--out` | `toy_audio` | The folder to save the clips in |

`play` (on the Pi):

| Option | Default | Meaning |
|---|---|---|
| `--audio` | `toy_audio` | The folder of clips made by `render` |
| `--keyboard` | off | Use the keys 1, 2, 3 instead of GPIO buttons |
| `--dry-run` | off | Print which clip would play instead of playing it |

Defaults are found next to the script, so it runs from any folder.

## Safety and privacy

This toy has no microphone and sends nothing anywhere. If you add a microphone or a live API call later, you'll be handling children's data, so check the privacy rules where you sell it before you ship.

## Cost

You pay once, when you make the clips on your laptop. Gnani charges ₹18 per 10,000 characters, and tags count as characters (angle brackets included). The sample's seven phrases are 451 characters, about ₹0.81. Playing the clips on the Pi is free, however many times the buttons are pressed. Adding a phrase means making the clips again ([Step 4](#step-4-test-it-for-free) tells you the exact count first).

| Service | What it does | Price |
|---|---|---|
| Timbre (`timbre-v3.0`) | Text to speech, used once on your laptop to make the clips | ₹18 per 10,000 characters (₹1.80 per 1,000) |

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14. Making the clips was tested on a laptop. Playback on a Raspberry Pi has not been tested yet.

## Next steps

Other Timbre cookbooks that build on this one:

- **Indic character bot**, for a version that talks back live
- **Audiobooks from public-domain literature**, to load the toy with longer stories
- **Smart-home announcements**, for the same render-once idea behind a caching proxy for Home Assistant

<details>
<summary><strong>Full script</strong> (the whole of talking_toy.py, for reading on the web)</summary>

```python talking_toy.py
"""A talking toy: render its phrases once on your laptop, then play them offline on a Raspberry Pi.

On your laptop (needs internet and a Gnani API key):
    python3 talking_toy.py render --phrases phrases.json --out toy_audio

On the Pi (no internet needed), after copying toy_audio/ across:
    python3 talking_toy.py play --audio toy_audio            # GPIO buttons
    python3 talking_toy.py play --audio toy_audio --keyboard # test without buttons
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import shutil
import subprocess
from pathlib import Path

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


def render(phrases_path: Path, out: Path) -> None:
    load_key()
    toy = json.loads(phrases_path.read_text(encoding="utf-8"))
    for category, lines in toy["phrases"].items():
        if not isinstance(lines, list) or not all(isinstance(text, str) for text in lines):
            raise ValueError(f'The "{category}" phrases must be a list in square brackets, '
                             f'like "{category}": ["first line", "second line"].')
        for text in lines:
            check_tags(text)

    client = TimbreClient()
    small = AudioConfig(sample_rate=22050)  # plenty for a small speaker, light on the Pi's SD card
    index, billable = {"buttons": toy["buttons"], "clips": {}}, 0
    for category, lines in toy["phrases"].items():
        for i, text in enumerate(lines):
            path = out / category / f"{i:02d}.wav"
            client.synthesize(text, voice=toy["voice"], model=MODEL, language=toy["language"],
                              audio_config=small, output_file=path)
            billable += len(text)
            index["clips"].setdefault(category, []).append(f"{category}/{path.name}")
            print(f"  {category}/{path.name}  {text[:50]}")
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Rendered {sum(len(v) for v in index['clips'].values())} clips. Billable characters: {billable}")
    print(f"Copy the whole {out}/ folder to the Pi.")


def play_clip(audio_dir: Path, clips: list[str], dry_run: bool) -> None:
    clip = audio_dir / random.choice(clips)
    if dry_run or not shutil.which("aplay"):
        print(f"  (would play) {clip}")
        return
    subprocess.run(["aplay", "-q", str(clip)], check=False)


def play(audio_dir: Path, keyboard: bool, dry_run: bool) -> None:
    index = json.loads((audio_dir / "index.json").read_text(encoding="utf-8"))
    clips, buttons = index["clips"], index["buttons"]  # buttons: {"17": "hello", ...} GPIO pin to category

    if keyboard:
        keys = {str(n): cat for n, cat in enumerate(buttons.values(), start=1)}
        print("Press " + ", ".join(f"{k} for {c}" for k, c in keys.items()) + ", q to quit.")
        while True:
            try:
                choice = input("> ").strip()
            except EOFError:  # input ended (for example piped input), so quit cleanly
                print()
                break
            if choice == "q":
                break
            if choice in keys:
                play_clip(audio_dir, clips[keys[choice]], dry_run)
        return

    from signal import pause

    from gpiozero import Button  # preinstalled on Raspberry Pi OS

    held = []
    for pin, category in buttons.items():
        button = Button(int(pin), bounce_time=0.1)
        button.when_pressed = lambda cat=category: play_clip(audio_dir, clips[cat], dry_run)
        held.append(button)  # keep a reference so the button stays active
    print("Toy ready. Press a button.")
    pause()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    r = sub.add_parser("render")
    r.add_argument("--phrases", type=Path, default=HERE / "phrases.json")
    r.add_argument("--out", type=Path, default=HERE / "toy_audio")
    p = sub.add_parser("play")
    p.add_argument("--audio", type=Path, default=HERE / "toy_audio")
    p.add_argument("--keyboard", action="store_true")
    p.add_argument("--dry-run", action="store_true", help="print instead of playing")
    args = parser.parse_args()

    if args.mode == "render":
        render(args.phrases, args.out)
    else:
        play(args.audio, args.keyboard, args.dry_run)


if __name__ == "__main__":
    run(main)
```

</details>
