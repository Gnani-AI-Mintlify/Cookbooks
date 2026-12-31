# IVR voice prompts in Hindi and English

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Make the IVR voice prompts for a business phone menu from one file: greeting, "press 1 for...", wrong key, hold and closed hours. Timbre 3, Gnani's text-to-speech service, records them in Hindi and English.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 50 seconds at phone quality: the welcome, the main menu and the opening hours in Hindi, then the home visit menu and the hold message in English. All of it is made from [phone_menu.json](phone_menu.json).

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Beginner, no coding needed. You edit one settings file. |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी), and English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | A web browser, to try the menu. A phone system, only when you are ready to upload. |

> **Not tested on a real phone system.** The files match the formats that Asterisk, FreePBX, Twilio and Exotel ask for, and the menu was tried in a browser. Nothing was uploaded and no call was made. [Try it on your phone system](#put-the-recordings-on-your-phone-system) before customers hear it.

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [Put the recordings on your phone system](#put-the-recordings-on-your-phone-system)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Before callers hear it](#before-callers-hear-it)
13. [Next steps](#next-steps)
14. [Common questions](#common-questions)

## What this does, in plain words

An **IVR** is the voice that answers a business phone and says "press 1 for this, press 2 for that". (The letters stand for interactive voice response.) Each thing it says is a **prompt**: a short recording that you upload to your phone system.

The sample is for Kiran Diagnostic Centre, a made-up blood test lab in Indore. Callers choose Hindi or English, then ask for a home visit, a report, the opening hours or a person.

**You give it one small file:**

| File | What's in it | Example from the sample |
|---|---|---|
| [phone_menu.json](phone_menu.json) | Your words in each language, and where each key leads | Key `2`, "To ask about a report", goes to `reports` |

| Step | What happens | Who does it |
|---|---|---|
| 1 | The whole menu is checked for mistakes, such as two choices on one key | Your computer |
| 2 | Times, phone numbers and keys are turned into words | Your computer, with fixed rules |
| 3 | Each line is read aloud at phone quality | **Timbre 3** (it turns written text into speech) |
| 4 | Every recording is trimmed and set to the same loudness | Your computer |

**You get:**

| You get | What it is |
|---|---|
| `recordings/` | 18 WAV files (plain sound files), ready to upload |
| `preview.html` | A web page with a phone keypad. Click through the menu like a caller and hear the same files. |

This program makes the recordings. It doesn't answer or place calls: your phone system plays the files and connects people.

## Which languages does this work with?

| In [phone_menu.json](phone_menu.json) | What the caller hears first | What to expect |
|---|---|---|
| `"languages": {"hi": "1", "en": "2"}` | "हिंदी के लिए एक दबाइए। For English, press two." | **Recommended.** This is what the sample uses and what was tested. |
| `"languages": {"hi": "1"}` or `{"en": "1"}` | The welcome, then the main menu, with no language question | Checked with test beeps, **not tested** with the real voice |

Other languages won't work yet, because the rules that say times and numbers exist only for Hindi and English. A developer can [add one](#add-a-language).

You write the words in both languages yourself. Nothing is translated. **Write Hindi in Hindi script, not in English letters.** `kal` in English letters can be read in more than one way, so the program stops if a Hindi line has no Hindi script.

> **Tip: typing in Hindi script without a Hindi keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the Hindi keyboard built into Windows, Mac or your phone. You type `namaste` in English letters and it turns into `नमस्ते` as you go. Paste the result into your file.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [make_phone_prompts.py](make_phone_prompts.py) | **The program itself.** You run this. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service, so nothing is sent to Gnani ([Step 4](#step-4-do-a-test-run)). | No |
| [phone_menu.json](phone_menu.json) | **The phone menu:** words, keys, opening hours and phone number. | **Yes**, to use your own ([how](#write-your-own-menu)) |
| [preview_template.html](preview_template.html) | The empty web page that the program fills in. | No |
| [check_rules.py](check_rules.py) | Automatic checks of the rules, for developers. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the recordings sound like. | No |
| `out/` | Appears after your first run. Your recordings are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder,** besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need Python, an API key and a terminal. If you have already done this for another cookbook, go straight to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **Steps 1 to 4 work without a real key**, so you can try the test run first.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands. On Windows it is called **PowerShell**; on a Mac it is called **Terminal**.

- **Windows:** open this folder (`086-ivr-voice-prompts`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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
python dry_run.py make_phone_prompts.py
```

**Mac:**

```bash
python3 dry_run.py make_phone_prompts.py
```

**You should see** one line per recording, then a summary. In this box, `...` stands for lines left out:

```text
Menu checked: 2 menu(s), 18 recordings. Lines to make: 20 (1869 characters).
A real run would send 20 line(s), 1869 characters.
  welcome.wav             12.3s  new
  closed.wav              26.7s  new
  hi/wrong-key.wav         3.1s  new
   ...
  en/timings.wav          12.9s  new
Saved to out\phone_menu. Open preview_test.html to try the menu. Files to upload: all. Characters: 1869
[dry run] 20 request(s), 1869 characters
```

(On a Mac the folder is shown as `out/phone_menu`.) The second line is the one that counts: what a real run would send now. If you do the test again, the other counts say 0, because the beeps are already saved.

Open `preview_test.html` in that folder and you hear beeps instead of a voice, because nothing was really sent. That's expected. The beeps are in their own folder, `recordings_test`. **Don't upload that one.**

### Step 5: Run it for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first. This step uses the real key you saved in [Step 3](#step-3-add-your-api-key), and credits from your Gnani account.

**Windows:**

```powershell
python make_phone_prompts.py
```

**Mac:**

```bash
python3 make_phone_prompts.py
```

This takes under a minute. **You should see:**

```text
Menu checked: 2 menu(s), 18 recordings. Lines to make: 20 (1869 characters).
  welcome.wav             12.4s  new
  closed.wav              25.4s  new
  hi/wrong-key.wav         3.0s  new
  en/wrong-key.wav         2.6s  new
   ...
  hi/timings.wav          10.0s  new
  en/timings.wav           9.2s  new
Saved to out\phone_menu. Open preview.html to try the menu. Files to upload: all. Characters: 1869
```

The voice varies a little each time, so your lengths may differ slightly. Run it again and it says `none, nothing changed` and `Characters: 0`, because every line is already saved.

### Step 6: Try the menu like a caller

Open the `out` folder inside this folder, then `phone_menu`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| `preview.html` | A keypad, and a list of every recording | Double-click it. It opens in your browser. |
| `recordings/` | The files for your phone system | Upload them ([how](#put-the-recordings-on-your-phone-system)) |
| `pieces/` | Each line, saved separately | Keep it. A re-run takes unchanged lines from here. |

1. Press **Call**, then press keys as a caller would. While the welcome or a menu plays, you don't have to wait for it to finish. During any other message, keys do nothing.
2. In a menu, press a wrong key once, and press nothing once (the page waits 5 seconds). The third time in a row, the caller hears the goodbye. At the welcome, the welcome just plays again, and the third time the call goes on in the first language.
3. Tick **Call when we are closed**, and call again.
4. Then play the rest from the list. The page counts how many you have heard to the end.

**What you hear is the file you upload,** at the quality of a normal phone line. It sounds duller than music on your computer. A mobile call in a weak signal can sound rougher still.

## Make it your own

### Write your own menu

**1. Make your own copy of the sample menu:**

**Windows:**

```powershell
copy phone_menu.json my_menu.json
```

**Mac:**

```bash
cp phone_menu.json my_menu.json
```

**2. Open it in a text editor:**

**Windows:**

```powershell
notepad my_menu.json
```

**Mac:**

```bash
open -e my_menu.json
```

**3. Change the words between the quotes,** then save. Leave the quotes, commas and brackets as they are.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

| Part of the file | What goes in it |
|---|---|
| `voice` | One voice for every recording ([the list](#the-13-voices)) |
| `languages` | The languages, and the key that chooses each one |
| `facts` | Times, phone numbers and numbers ([why](#times-phone-numbers-and-numbers)) |
| `always` | The six recordings every phone menu needs: `welcome`, `closed`, `wrong-key`, `no-input`, `hold`, `goodbye` |
| `menus` | Each menu and its choices. **The first one is the main menu.** |
| `messages` | Things the caller listens to, such as opening hours. `then` says where the call goes next. |

This is one of the five choices in the sample's main menu:

```json
{"key": "3", "hi": "खुलने का समय जानने के लिए", "en": "For our opening hours", "go": "timings"}
```

Change a choice where it stands. The sample's main menu already has 5 choices, the most the program allows, so **a new choice there must replace an old one**. Put a comma after every choice except the last one in the menu.

**Don't write "press 3" yourself.** The program adds it, so the voice always says the key that is really set. This choice becomes "खुलने का समय जानने के लिए तीन दबाइए।" and "For our opening hours, press three."

| `go` or `then` | What happens |
|---|---|
| The name of a menu | That menu plays |
| The name of a message | That message plays, then its own `then` |
| `hold` | The hold message plays and the caller waits for a person |
| `goodbye` | The goodbye plays and the call ends |
| `repeat` (only for `go`) | The same menu plays again |

The names of menus and messages become file names, so use small English letters, digits and hyphens.

**4. Check your menu first.** This sends nothing to Gnani:

**Windows:**

```powershell
python dry_run.py make_phone_prompts.py --menu my_menu.json
```

**Mac:**

```bash
python3 dry_run.py make_phone_prompts.py --menu my_menu.json
```

**5. Make the recordings.** They are saved in `out/my_menu`:

**Windows:**

```powershell
python make_phone_prompts.py --menu my_menu.json
```

**Mac:**

```bash
python3 make_phone_prompts.py --menu my_menu.json
```

### What is checked before anything is sent

If the menu has a mistake, the program lists every problem and stops:

- two choices on the same key, or a key that no phone has
- a choice that goes to a menu or message that isn't in the file
- a menu or message that no key leads to
- a menu where the caller can never reach a person or the end of the call
- a line that is missing in one language, or is in the wrong script
- a misspelled name, such as `Voice` for `voice`
- more than 5 choices in one menu. Exotel's guide advises [4 to 5 at most](https://developer.exotel.com/docs/app-bazaar/ivr-applet-guide).

### Times, phone numbers and numbers

Put every number under `facts`, then write its name in curly brackets where it should be spoken:

```json
"facts": {
  "opens": {"time": "07:30"},
  "help_phone": {"phone": "0731 000 1234"},
  "report_hours": {"number": 24}
}
```

| You write | Hindi | English |
|---|---|---|
| `{opens}` for `07:30` | सुबह साढ़े सात बजे | seven thirty in the morning |
| `{help_phone}` for `0731 000 1234` | शून्य सात तीन एक, शून्य शून्य शून्य, एक दो तीन चार | zero seven three one, zero zero zero, one two three four |
| `{report_hours}` for `24` | चौबीस | twenty four |

- **Times** use the 24-hour clock: `20:00` is 8 in the evening. The words "morning" and "सुबह" are added for you.
- **Phone numbers** are read digit by digit, with a short pause wherever you put a space.
- **Numbers** go from 0 to 999. Write a bigger one in words, in each language: `डेढ़ हज़ार` and `one thousand five hundred`.
- **PIN codes and other codes** are read digit by digit if you call them a phone number: `"pin": {"phone": "452 001"}`.

A digit typed straight into a line stops the program. That way the voice never has to guess how to read it, and one change to `opens` updates every line that says it.

### Change one line later

Edit the line and run the same command. Only that line is sent. For example, after a change to the English hold message:

```text
Menu checked: 2 menu(s), 18 recordings. Lines to make: 1 (59 characters).
   ...
  en/hold.wav              3.5s  changed
   ...
Saved to out\my_menu. Open preview.html to try the menu. Files to upload: en/hold.wav. Characters: 59
```

**The file name, voice and loudness stay the same.** Upload that one file over the old one and leave the phone system's settings alone.

`Files to upload` covers **only the run you just did**. If you ran it more than once since your last upload, upload the files from each run, or simply all of them. A run that was stopped is remembered: the next one lists its files too.

If the words are right but a recording sounds odd, make it again. Use its name from the list:

**Windows:**

```powershell
python make_phone_prompts.py --redo hi/main-menu
```

**Mac:**

```bash
python3 make_phone_prompts.py --redo hi/main-menu
```

For your own menu, add `--menu my_menu.json`.

### Change the voice

Change `voice` in the menu file. Every recording is then made again, so the caller never hears two voices.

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). The sample uses Shivani for both languages.

### Slow down or pause with audio tags

**Audio tags** are words in angle brackets that change how a line is spoken. Two are useful on a phone: `<slow>` reads what follows slowly, and `<pauses>` adds about half a second of silence. The sample uses none.

**Timbre 3 supports these 13 audio tags, and no others:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If you make a typo like `<wisper>`, the program stops and tells you **before anything is sent**.

## Put the recordings on your phone system

Every file is a **WAV, 8000 Hz, 16-bit, mono**. That is the safe choice, because all four of these accept it:

| Phone system | What its maker says it accepts | Where the files go |
|---|---|---|
| **Asterisk** | [Its WAV reader](https://github.com/asterisk/asterisk/blob/master/formats/format_wav.c) takes only 16-bit mono at 8 or 16 kHz | A folder of their own inside the sounds folder ([how](#asterisk-use-a-folder-of-your-own)) |
| **FreePBX** | WAV. The page where you add a recording [lists all the types](https://github.com/FreePBX/recordings/blob/release/17.0/views/form.php) your system takes, and lets you tick the formats to save it in | **System Recordings**: one recording per name. Choose the language, then upload that language's file. If Hindi is not in the list, first add it under **Sound Languages**. |
| **Exotel** | ["8000 Hz Mono WAV"](https://developer.exotel.com/docs/app-bazaar/greeting-applet-guide) for the best quality, up to 5 MB a file | Upload each file in the Greeting or IVR step of your call flow |
| **Twilio** | [WAV, MP3 and others](https://www.twilio.com/docs/voice/twiml/play), converted by Twilio | Put the files on a public web address, and give each address to `<Play>` |

The largest sample file is about 0.4 MB. These pages were read on 31 Dec 2026. Formats can change, so check your own system's guide.

**If your system asks for something else,** convert a copy with the free program [ffmpeg](https://ffmpeg.org/download.html). For 8-bit "μ-law" (also written mu-law or G.711), this is the same command on Windows and Mac:

```text
ffmpeg -i hold.wav -ar 8000 -ac 1 -c:a pcm_mulaw hold-ulaw.wav
```

### Asterisk: use a folder of your own

Asterisk has its own sounds with names like `goodbye`, so **don't copy the files straight into its language folders**: that can replace them. Make a folder called `my-menu` in three places inside the sounds folder:

| Copy from `recordings` | To |
|---|---|
| `welcome.wav` and `closed.wav` | `my-menu/` |
| everything in `hi/` | `hi/my-menu/` |
| everything in `en/` | `en/my-menu/` |

In the dial plan, write `my-menu/main-menu`, without `.wav`. Asterisk picks the folder for the caller's language.

### Try it before customers do

1. **Keep a copy** of the recordings you use now.
2. **Upload to a test number or a test menu,** not the live one.
3. **Set the keys** exactly as in your menu file. The recordings only speak: your phone system decides what each key does.
4. **Set the wait to 5 seconds,** and let the menu play 3 times at most, as in the preview. On Exotel, set **Max Retries** to 2: it counts the repeats after the first play.
5. **Call from a mobile and from a landline.** Press every key in both languages, one wrong key, and nothing at all.
6. **Call outside opening hours,** and check that the number in the closed message is right.
7. **Compare the loudness** with a person speaking on the same line.

> **You changed a file but callers hear the old one?** Some systems keep a copy. Twilio does, unless your web server sends the header `Cache-Control: no-cache`, which [makes Twilio check for a new file](https://www.twilio.com/docs/voice/twiml/play) each time. When Exotel plays audio from a web address, it [needs a new file name](https://support.exotel.com/support/solutions/articles/84548-i-intend-to-play-a-dynamic-audio-message-to-my-caller-how-do-i-do-it-).

## If something goes wrong

The program checks the whole menu before it sends anything. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'` or `'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: File not found: my_menu.json` | The file name is wrong, or the file isn't in this folder. | Check the spelling, and that it isn't saved as `my_menu.json.txt`. |
| `Error: ... is a folder. After --menu, give the name of your .json file.` | You gave a folder. | Write the file name: `--menu my_menu.json`. |
| `Error: my_menu.json can't be read near line 12 (Expecting ',' delimiter). ...` | A comma, quote or bracket is missing or extra. | Look at that line and the one above. Compare them with [phone_menu.json](phone_menu.json). |
| `Error: my_menu.json is not saved as UTF-8 text, ...` | The Hindi can't be read. | In Notepad, choose **File > Save as** and set **Encoding** to **UTF-8**. |
| `Error: my_menu.json has two entries named 'timings' in the same place. ...` | Only one of them would be used. | Rename or delete one. |
| `Error: my_menu.json must start with { and end with }, ...` or `Error: "menus" must be written with { and }, ...` | The brackets around a part were changed. | Copy that part from the sample again. |
| `Error: my_menu.json: "languages" must be "hi", "en" or both, ...` | Another language, or none. | Use one of the two forms in [this table](#which-languages-does-this-work-with). |
| `Error: my_menu.json: 'Voice' is not a part of a menu file. ...` | A name at the top level is misspelled or has a capital letter. | Write it as in the message: `voice`. |
| `Error: my_menu.json has no menu. ...` | The `menus` part is missing or empty. | Add at least one menu. |
| `Error: 'Shivni' is not a voice this cookbook uses. ...` | The voice name is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. |
| `Error: my_menu.json has 3 problems. Nothing was sent.` | The menu has mistakes, listed below that line. | Fix each one using the [next table](#problems-in-the-menu). |
| `Error: --redo: there is no 'hi/man-menu'. ...` | That recording isn't in this menu. | Copy a name from the list in the message, and check you added `--menu`. |
| `Error: --out must be a folder, but ... is a file. ...` | There is already a file with that name. | Choose another name after `--out`. |
| `Error: hold.wav is open in another program. ...` (Windows) | A page or player is using the file. | Close it and run the same command. Finished lines are not sent again, and the list of files to upload is complete. |
| `Error: Timbre sent audio in an unexpected format. ...`, `Timbre sent a silent recording. ...`, `the sound is cut short` or `could not read a WAV file (...)` | One reply was not usable. | Run the same command again. |
| `Error: The saved sound for en/hold is damaged. ...` | A file in `pieces` is broken or cut short. | Add what the message says to your command: `--redo en/hold`. Only that recording is made again. |
| `Note: no longer in the menu, so you can delete them: ...` | Not an error. You removed or renamed these. | Delete the files. |
| `Retrying (1 of 3): the API returned 429` or `sent back empty audio` | Gnani's service is busy, or had a short hiccup. | Nothing. The program tries again by itself. |
| `Error: The API returned 429 on all 4 tries ...` | Too many requests in a short time, for example from another program using the same key. | Wait a minute and run the same command. Finished lines are not sent again. |
| `Error: Could not reach the Timbre API: ...` | The internet connection dropped. | Check the connection and run the same command. Finished lines are not sent again. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The page says `Could not play welcome.wav` | The page was moved away from its recordings. | Keep `preview.html` beside the `recordings` folder. |

### Problems in the menu

| The problem says | How to fix it |
|---|---|
| `key 1 is used twice` | Give each choice in that menu its own key. |
| `'12' is not a key on a phone` | Use one of `0` to `9`, `*` or `#`. |
| `it goes to 'timing', which is not a menu or a message in this file` | Check the spelling of `go`, or add that menu or message. |
| `"then" is ''. Write where the call goes next` | Add `"then": "main-menu"`, `"hold"` or `"goodbye"` to that message. |
| `no key leads here` | Add a choice that goes to it, or delete it. |
| `a caller here can never reach a person or the end of the call` | Add a choice that goes to `hold` or `goodbye`. |
| `6 choices are too many to remember` | Move some to a second menu, like `home-menu` in the sample. |
| `the "en" line is missing` | Write the line in that language too. |
| `write Hindi in Hindi script` or `there is Hindi script in the English line` | The two lines may be swapped. Hindi goes in `hi`, English in `en`. |
| `'voice' does nothing here` | Delete that name, or correct its spelling. The voice is set once, at the top of the file. |
| `there is nothing to say in '...'` | Write a word, or a fact such as `{opens}`. |
| `there is a digit in ...` | Put the number under [`facts`](#times-phone-numbers-and-numbers), or write it as a word. |
| `{opns} is not in "facts"` | Check the spelling between the curly brackets. |
| `facts, "opens": write it as {"time": "07:30"}, ...` | Copy one of the three forms in the message. |
| `leave out 'press'` | Delete "press 1" or "दबाइए" from the choice. The program adds it. |
| `unknown audio tag ['wisper']` | Use a tag from the [list of 13](#slow-down-or-pause-with-audio-tags). |
| `there is a stray <, >, { or }` | Delete it, or close the bracket. |
| `a menu is a list of choices between [ and ]` | Copy the shape of `main-menu` in the sample. |
| `'Main Menu' becomes a file name` | Write it like `main-menu`. |
| `The name 'hold' is already used` | Choose another name for your menu or message. |
| `"always" has 'timings', which is not one of ...` | Move it to `messages`. |

## How it works, in one picture

```mermaid
flowchart LR
  A[phone_menu.json] --> B[Check the<br/>whole menu]
  B --> C[Numbers and keys<br/>into words]
  C --> D[Timbre 3 reads<br/>each new line]
  D --> E[Trim and set<br/>the loudness]
  E --> F[recordings]
  F --> G[preview.html]
  F --> H[Your phone system]
```

Reading it left to right:

1. **phone_menu.json** holds the words, the keys and the facts.
2. **Check the whole menu** lists every problem and stops before anything is sent.
3. **Numbers and keys into words** uses fixed rules, not AI.
4. **Timbre 3 reads each new line** at 8 kHz. Lines that didn't change are skipped.
5. **Trim and set the loudness** makes every recording match.
6. **recordings** holds the files.
7. **preview.html** plays those same files.
8. **Your phone system** gets them when you upload them.

## For developers: how the code works

Everything is in [make_phone_prompts.py](make_phone_prompts.py) and one page, [preview_template.html](preview_template.html).

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio and fixes the WAV header. If you change it, change it in the other cookbooks too. |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep of 0.08 s per character. Logs every request to `out/dry_run_requests.json`. |
| `RATE`, `LEVEL`, `MAX_OPTIONS`, `MAX_TRIES` | The settings, just below the client. |
| `number_words()`, `phone_words()`, `time_words()`, `fact_words()` | The fixed rules for numbers. |
| `Menu` | Reads and validates the file. Collects problems in `self.problems` and raises once. |
| `Menu.check_routes()` | Walks the menu as a graph: unknown targets, unreachable entries, and entries with no route to `hold` or `goodbye`. |
| `tidy()` | Trims silence and scales the speech to `LEVEL`. |
| `Pieces` | One request per line, saved under a hash of the text and settings. |
| `write_preview()` | Puts the menu into the page as JSON. |

### Audio format

Timbre 3 returns 8 kHz, 16-bit, mono WAV itself, so there is no resampling step:

```python
RATE = 8000
AUDIO = AudioConfig(sample_rate=RATE)
```

For a system that plays wideband audio, set `RATE = 16000`. Asterisk picks its reader by file extension and expects 16 kHz files to end in `.wav16`, so rename them there. The 16 kHz output was not tested.

### One changed line, one request

- `Pieces.path()` hashes the final spoken text, the voice, the language, the model and the audio settings. Changing `opens` in `facts` changes four lines in the sample, so four are made.
- `welcome` and `closed` play before a language is chosen. Each is two pieces, Hindi then English, joined with `GAP` seconds between.
- Loudness is a fixed target, not relative to the other files, so a line made next month still matches. The 18 sample files measure between -22 and -25 LUFS.
- A file is written only if its bytes changed. That is what `Files to upload` lists.
- `save()` writes a `.part` file and swaps it in, so a stopped run leaves no half file. Before the first file is saved, all changed names go into `to_upload.txt`. It is deleted when the run finishes, so after a stop the next run still lists them.
- Each saved piece is checked for length before anything is sent.
- Under `dry_run.py` pieces start with `test_`, and the output goes to `recordings_test`. A real run can't reuse a beep.

### File names and languages

Both languages use the same name in a different folder: `hi/main-menu.wav` and `en/main-menu.wav`. Asterisk looks for a sound in the caller's language folder first and then without one, so set the channel language to `hi` or `en`, and play `my-menu/main-menu`. The shared `welcome` and `closed` have no language folder. The `my-menu` part [keeps them apart](#asterisk-use-a-folder-of-your-own) from Asterisk's own sounds.

### Add a language

Add an entry to `LANGUAGES`, with its Timbre code and the "press" sentences. Then extend `number_words()` and `time_words()`, and the script check in `Menu.lines()`. Add cases to [check_rules.py](check_rules.py).

### Text safety in the page

Words from the menu file reach the page as JSON, with `<` and `&` written as codes. The page adds them with `textContent`, so they are never read as HTML. The keypad's 5-second wait is `WAIT` in [preview_template.html](preview_template.html).

### Checks

[check_rules.py](check_rules.py) tests the spoken numbers, each menu problem, and that one edit makes one request.

**Windows:**

```powershell
python check_rules.py
```

**Mac:**

```bash
python3 check_rules.py
```

**You should see** `OK` on the last line.

### Command-line options

| Option | Default | Meaning |
|---|---|---|
| `--menu` | `phone_menu.json` | The menu file |
| `--redo` | none | One or more recordings to make again, like `hi/hold` |
| `--out` | `out/<name of the menu file>` | The folder to save everything in |

Defaults are found next to the script, so it runs from any folder.

## Before callers hear it

- **Ask a fluent speaker** of each language to listen to every recording.
- **Check the facts:** opening hours, phone numbers and what you promise, such as when a report is ready.
- **Listen to every phone number twice,** digit by digit. If a digit sounds doubled or unclear, make that recording again with `--redo`.
- **Always leave a way to reach a person.** For anything urgent or medical, say where to call.
- **The voice is made by a computer.** Shivani is a Timbre 3 voice, not a real person. The lab and its phone number are made up.

> **Last tested:** 31 Dec 2026 with `timbre-v3.0`, Python 3.14 on Windows. The 18 recordings were made live and turned back into text with Gnani's speech-to-text service, and every key, time and phone digit matched. The preview was clicked through in Microsoft Edge. **Not tested:** any real phone system, a real call, Mac, or the voices other than Shivani. The Hindi was not reviewed by a native speaker.

## Next steps

Other Gnani cookbooks that go well with this one:

- **[Manage brand pronunciation across languages](../016-brand-pronunciation)**, if the voice says your business name wrong
- **[Pharmacy refill reminder calls with Twilio](../068-twilio-refill-call)**, for a voice that places calls and understands spoken answers
- **[Clinic appointment booking by phone](../028-clinic-appointment-booking)**, to let callers speak instead of pressing keys

## Common questions

- **What are IVR voice prompts?** They are the recordings a phone menu plays: the greeting, "press 1 for...", the hold message and so on. They are also called IVR recordings or phone menu recordings.
- **What audio format do IVR prompts need?** WAV, 8000 Hz, 16-bit, mono is accepted by Asterisk, FreePBX, Exotel and Twilio. This program saves every file that way.
- **Can I change one prompt without recording the others again?** Yes. Edit the line and run the command. Only that recording is made again, with the same file name.
- **How many options should a phone menu have?** Exotel advises 4 to 5 at most. This program stops at more than 5.
- **Does this answer or make phone calls?** No. It makes the recordings and a page to try them. Your phone system plays them.
- **Does it make hold music?** No. It makes the spoken hold message. Use your phone system's own music after it.

<details>
<summary><strong>Full script</strong> (the whole of make_phone_prompts.py, for reading on the web)</summary>

```python make_phone_prompts.py
"""Make every recording a business phone menu needs, in Hindi and English, with Gnani's Timbre 3 text to speech.

Make the sample menu's recordings and a page to try them on:
    python3 make_phone_prompts.py
Make your own:
    python3 make_phone_prompts.py --menu my_menu.json
Change a line and run it again: only that recording is made again, under the same file name.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import os
import re
import time
import unicodedata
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

RATE = 8000  # what a normal phone line carries. Timbre sends 8 kHz, 16-bit, mono WAV itself, so nothing is converted
AUDIO = AudioConfig(sample_rate=RATE)
EDGE = 0.1  # seconds of quiet kept around the speech
GAP = 0.5  # seconds between Hindi and English in the two recordings that hold both
LEVEL = 3500  # every recording gets this loudness, so a line made again next month still matches
MAX_OPTIONS = 5  # Exotel's guide advises 4 to 5 choices in one menu: callers forget the first ones after that
MAX_TRIES = 3  # the preview hangs up after this many wrong or missing keys in a row

KEYS = "0123456789*#"
ALWAYS = {"welcome": "The call is answered", "closed": "Someone calls outside opening hours",
          "wrong-key": "The caller presses a key that is not in the menu", "no-input": "The caller presses nothing",
          "hold": "The caller waits for a person", "goodbye": "Just before the call ends"}
BOTH = ("welcome", "closed")  # played before the caller has chosen a language, so one file holds every language
# "press 1" or "दबाइए" in a choice. "Press enquiries" and "रक्त दबाव" are ordinary words
PRESS_RE = re.compile(r"\bpress(ing)?\s+((the|key|button|number|star|hash|zero|one|two|three|four|five|six|seven|eight|nine)\b|[0-9*#])"
                      r"|दबा(इए|इये|एँ|एं|ओ|ये|कर)", re.I)
SECTIONS = ("voice", "languages", "facts", "always", "menus", "messages")
NAME_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
FACT_RE = re.compile(r"\{([^{}]*)\}")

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


# ---------------------------------------------------------------------------
# Numbers, times and keys as words: fixed rules, so a digit is never left for the voice to guess
# ---------------------------------------------------------------------------

LANGUAGES = {  # "choose" and "press" are the lines the program writes itself, so the spoken key is always the real key
    "hi": {"code": "hi-IN", "name": "हिंदी", "choose": "हिंदी के लिए {key} दबाइए।", "press": "{say} {key} दबाइए।",
           "*": "स्टार", "#": "हैश", "+": "प्लस"},
    "en": {"code": "en-IN", "name": "English", "choose": "For English, press {key}.", "press": "{say}, press {key}.",
           "*": "star", "#": "hash", "+": "plus"},
}
HINDI_0_99 = [
    "शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ",
    "दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस",
    "बीस", "इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस",
    "तीस", "इकतीस", "बत्तीस", "तैंतीस", "चौंतीस", "पैंतीस", "छत्तीस", "सैंतीस", "अड़तीस", "उनतालीस",
    "चालीस", "इकतालीस", "बयालीस", "तैंतालीस", "चवालीस", "पैंतालीस", "छियालीस", "सैंतालीस", "अड़तालीस", "उनचास",
    "पचास", "इक्यावन", "बावन", "तिरपन", "चौवन", "पचपन", "छप्पन", "सत्तावन", "अट्ठावन", "उनसठ",
    "साठ", "इकसठ", "बासठ", "तिरसठ", "चौंसठ", "पैंसठ", "छियासठ", "सड़सठ", "अड़सठ", "उनहत्तर",
    "सत्तर", "इकहत्तर", "बहत्तर", "तिहत्तर", "चौहत्तर", "पचहत्तर", "छिहत्तर", "सतहत्तर", "अठहत्तर", "उनासी",
    "अस्सी", "इक्यासी", "बयासी", "तिरासी", "चौरासी", "पचासी", "छियासी", "सत्तासी", "अट्ठासी", "नवासी",
    "नब्बे", "इक्यानवे", "बानवे", "तिरानवे", "चौरानवे", "पचानवे", "छियानवे", "सत्तानवे", "अट्ठानवे", "निन्यानवे",
]
ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
        "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def number_words(n: int, lang: str) -> str:
    """0 to 999: 'one hundred twenty' or 'एक सौ बीस'."""
    if n >= 100:
        rest = f" {number_words(n % 100, lang)}" if n % 100 else ""
        return f"{number_words(n // 100, lang)} {'सौ' if lang == 'hi' else 'hundred'}{rest}"
    if lang == "hi":
        return HINDI_0_99[n]
    return ONES[n] if n < 20 else f"{TENS[n // 10]} {ONES[n % 10]}" if n % 10 else TENS[n // 10]


def key_words(key: str, lang: str) -> str:
    return number_words(int(key), lang) if key.isdigit() else LANGUAGES[lang][key]


def phone_words(phone: str, lang: str) -> str:
    """Digit by digit, with a short pause wherever the file has a space or a dash: '0731 000' -> 'zero seven three one, zero zero zero'."""
    groups = [" ".join(key_words(c, lang) if c.isdigit() else LANGUAGES[lang]["+"] for c in group)
              for group in re.split(r"[ -]+", phone)]
    return ", ".join(groups)


def time_words(hour: int, minute: int, lang: str) -> str:
    """'07:30' -> 'seven thirty in the morning' or 'सुबह साढ़े सात बजे'."""
    twelve, after = hour % 12 or 12, (hour + 1) % 12 or 12
    if lang == "hi":
        part = "सुबह" if 4 <= hour < 12 else "दोपहर" if 12 <= hour < 16 else "शाम" if 16 <= hour < 20 else "रात"
        if minute == 30:
            said = {1: "डेढ़", 2: "ढाई"}.get(twelve, f"साढ़े {number_words(twelve, lang)}")
        elif minute == 15:
            said = f"सवा {number_words(twelve, lang)}"
        elif minute == 45:
            said = f"पौने {number_words(after, lang)}"
        elif minute:
            return f"{part} {number_words(twelve, lang)} बजकर {number_words(minute, lang)} मिनट"
        else:
            said = number_words(twelve, lang)
        return f"{part} {said} बजे"
    if minute == 0 and twelve == 12:
        return "twelve noon" if hour else "twelve midnight"
    part = "at night" if hour < 4 or hour >= 21 else "in the morning" if hour < 12 else \
        "in the afternoon" if hour < 17 else "in the evening"
    past = "" if not minute else f" oh {number_words(minute, lang)}" if minute < 10 else f" {number_words(minute, lang)}"
    return f"{number_words(twelve, lang)}{past} {part}"


def fact_words(fact, lang: str) -> str:
    """One entry of "facts" as words. Raises ValueError if it is not a time, a phone number or a number."""
    kind, value = next(iter(fact.items())) if isinstance(fact, dict) and len(fact) == 1 else ("", None)
    if kind == "time" and isinstance(value, str) and (m := re.fullmatch(r"([01]?[0-9]|2[0-3]):([0-5][0-9])", value)):
        return time_words(int(m[1]), int(m[2]), lang)
    if kind == "phone" and isinstance(value, str) and re.fullmatch(r"\+?[0-9]+([ -]+[0-9]+)*", value):
        return phone_words(value, lang)
    if kind == "number" and type(value) is int and 0 <= value <= 999:
        return number_words(value, lang)
    raise ValueError('write it as {"time": "07:30"}, {"phone": "0731 000 1234"} or {"number": 24} (0 to 999)')


# ---------------------------------------------------------------------------
# The menu file: read it and check all of it before the first request
# ---------------------------------------------------------------------------

def read_menu(path: Path) -> dict:
    def no_twins(pairs: list) -> dict:  # JSON quietly keeps only the last of two entries with one name
        names = [name for name, _ in pairs]
        twin = next((n for n in names if names.count(n) > 1), None)
        if twin:
            raise LookupError(twin)
        return dict(pairs)

    if path.is_dir():
        raise ValueError(f"{path} is a folder. After --menu, give the name of your .json file.")
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=no_twins)
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not saved as UTF-8 text, so Hindi can't be read. Save it again as UTF-8.") from None
    except json.JSONDecodeError as err:
        raise ValueError(f"{path.name} can't be read near line {err.lineno} ({err.msg}). Look there, and on the line above, "
                         "for a missing comma, quote or bracket.") from None
    except LookupError as err:
        raise ValueError(f"{path.name} has two entries named '{err.args[0]}' in the same place. Rename or delete one.") from None
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}, like the sample phone_menu.json.")
    return data


class Menu:
    """The checked menu: what to record, and where each key leads. Every problem is collected, then shown together."""

    def __init__(self, path: Path):
        data = read_menu(path)
        self.problems: list[str] = []
        unknown = [name for name in data if name not in SECTIONS]
        if unknown:  # "Voice" would be ignored, and every line made in the wrong voice
            raise ValueError(f"{path.name}: '{unknown[0]}' is not a part of a menu file. Use these names, in small letters: "
                             f"{', '.join(SECTIONS)}.")
        self.voice = data.get("voice", "Shivani")
        if self.voice not in VOICES:
            raise ValueError(f"'{self.voice}' is not a voice this cookbook uses. Choose one of: {', '.join(VOICES)}.")
        self.languages = self.section(data, "languages")
        if not self.languages or set(self.languages) - set(LANGUAGES):
            raise ValueError(f'{path.name}: "languages" must be "hi", "en" or both, each with its key: {{"hi": "1", "en": "2"}}.')
        self.languages = {lang: str(key) for lang, key in self.languages.items()}
        self.facts = self.section(data, "facts")
        always, menus, messages = (self.section(data, name) for name in ("always", "menus", "messages"))
        if not menus:
            raise ValueError(f'{path.name} has no menu. Put at least one under "menus".')
        self.first = next(iter(menus))  # the first menu in the file is the main menu
        self.menus: dict[str, dict[str, str]] = {}
        self.then: dict[str, str] = {}
        self.recordings: list[dict] = []  # one per file: its name, when it plays, and the lines spoken in it

        self.check_keys("languages", list(self.languages.values()))
        for name, fact in self.facts.items():
            try:
                fact_words(fact, "en")
            except ValueError as err:
                self.problems.append(f'facts, "{name}": {err}.')
        for name in [*menus, *messages]:
            if not NAME_RE.fullmatch(name):
                self.problems.append(f"'{name}' becomes a file name, so use only small English letters, digits and "
                                     "hyphens, like main-menu.")
            if name in ALWAYS or name == "repeat" or (name in menus and name in messages):
                self.problems.append(f"The name '{name}' is already used. Choose another.")
        for name in [n for n in always if n not in ALWAYS]:
            self.problems.append(f'"always" has \'{name}\', which is not one of: {", ".join(ALWAYS)}. Put it under "messages".')

        for name, when in ALWAYS.items():
            self.check_names(always.get(name), name)
            lines = self.lines(always.get(name), name)
            if name == "welcome" and len(self.languages) > 1:
                lines = {lang: f"{text} {LANGUAGES[lang]['choose'].format(key=self.spoken_key(self.languages[lang], lang))}"
                         for lang, text in lines.items()}
            self.record(name, when, lines)
        for name, options in menus.items():
            self.add_menu(name, options)
        for name, message in messages.items():
            self.check_names(message, name, "then")
            self.record(name, "The caller chooses this", self.lines(message, name))
            self.then[name] = str((message if isinstance(message, dict) else {}).get("then", ""))
        self.check_routes()
        if self.problems:
            many = len(self.problems) > 1
            raise ValueError(f"{path.name} has {len(self.problems)} problem{'s' * many}. Nothing was sent.\n"
                             + "\n".join(f"  - {p}" for p in self.problems))

    def section(self, data: dict, name: str) -> dict:
        found = data.get(name, {})
        if not isinstance(found, dict):
            raise ValueError(f'"{name}" must be written with {{ and }}, like in the sample phone_menu.json.')
        return found

    def record(self, name: str, when: str, lines: dict[str, str]) -> None:
        if name in BOTH:
            self.recordings.append({"file": name, "when": when, "lines": list(lines.items())})
        else:
            self.recordings += [{"file": f"{lang}/{name}", "when": when, "lines": [(lang, text)]} for lang, text in lines.items()]

    def check_names(self, item, where: str, *others: str) -> None:
        for name in item if isinstance(item, dict) else ():
            if name not in (*LANGUAGES, *others):
                self.problems.append(f"{where}: '{name}' does nothing here. Use only {', '.join((*LANGUAGES, *others))}.")

    def lines(self, item, where: str) -> dict[str, str]:
        """The words of one entry in each language, with its facts filled in."""
        lines = {}
        for lang in self.languages:
            text = item.get(lang) if isinstance(item, dict) else None
            if not isinstance(text, str) or not text.strip():
                self.problems.append(f'{where}: the "{lang}" line is missing.')
                continue
            text = " ".join(unicodedata.normalize("NFC", text).split())
            unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
            if unknown:
                self.problems.append(f"{where} ({lang}): unknown audio tag {unknown}. Timbre drops unknown tags without telling you.")
            plain = FACT_RE.sub(" ", TAG_RE.sub(" ", text))
            if any(c.isdigit() for c in plain):
                self.problems.append(f'{where} ({lang}): there is a digit in {text[:50]!r}. Put the number under "facts" and '
                                     "write its name here, like {opens}, or write it as a word.")
            if re.search(r"[<>{}]", plain):
                self.problems.append(f"{where} ({lang}): there is a stray <, >, {{ or }} in {text[:50]!r}.")
            hindi = any("\u0900" <= c <= "\u097f" for c in plain)
            if not any(c.isalpha() for c in plain):  # a line can be only a fact, like {help_phone}
                if not FACT_RE.search(text):
                    self.problems.append(f"{where} ({lang}): there is nothing to say in {text[:50]!r}.")
            elif hindi != (lang == "hi"):
                self.problems.append(f"{where} ({lang}): " + ("write Hindi in Hindi script." if lang == "hi" else
                                                             "there is Hindi script in the English line."))
            for name in FACT_RE.findall(text):
                if name not in self.facts:
                    self.problems.append(f"{where} ({lang}): {{{name}}} is not in \"facts\".")
            lines[lang] = FACT_RE.sub(lambda m: self.fact(m[1], lang), text)
        return lines

    def fact(self, name: str, lang: str) -> str:
        try:
            return fact_words(self.facts.get(name), lang)
        except ValueError:
            return ""  # already in the list of problems

    def spoken_key(self, key, lang: str) -> str:
        return key_words(key, lang) if isinstance(key, str) and len(key) == 1 and key in KEYS else ""

    def check_keys(self, where: str, keys: list) -> None:
        for key in dict.fromkeys(map(str, keys)):
            if len(key) != 1 or key not in KEYS:
                self.problems.append(f"{where}: '{key}' is not a key on a phone. Use one of 0 to 9, * or #.")
        for key in dict.fromkeys(k for k in map(str, keys) if list(map(str, keys)).count(k) > 1):
            self.problems.append(f"{where}: key {key} is used twice. Give each choice its own key.")

    def add_menu(self, name: str, options) -> None:
        if not isinstance(options, list) or not options or not all(isinstance(o, dict) for o in options):
            self.problems.append(f"{name}: a menu is a list of choices between [ and ], each with a key.")
            self.menus[name] = {}
            return
        keys = [str(o.get("key", "")) for o in options]
        self.check_keys(name, keys)
        if len(options) > MAX_OPTIONS:
            self.problems.append(f"{name}: {len(options)} choices are too many to remember. Keep {MAX_OPTIONS} or fewer, and move "
                                 "the rest to a second menu.")
        said: dict[str, list[str]] = {lang: [] for lang in self.languages}
        for key, option in zip(keys, options):
            self.check_names(option, f"{name}, key {key}", "key", "go")
            for lang, text in self.lines(option, f"{name}, key {key}").items():
                if PRESS_RE.search(text):
                    self.problems.append(f"{name}, key {key} ({lang}): leave out 'press'. The program adds it with the right key.")
                said[lang].append(LANGUAGES[lang]["press"].format(say=text.rstrip(" ,.।"), key=self.spoken_key(key, lang)))
        self.record(name, "Main menu" if name == self.first else "The caller opens this menu",
                    {lang: " ".join(lines) for lang, lines in said.items() if lines})
        self.menus[name] = {key: str(o.get("go", "")) for key, o in zip(keys, options)}

    def check_routes(self) -> None:
        """Every choice leads somewhere, every line can be heard, and no caller gets stuck going round in circles."""
        places = {*self.menus, *self.then, "hold", "goodbye"}
        routes = {n: [to for to in go.values() if to != "repeat"] for n, go in self.menus.items()} | \
                 {n: [to] for n, to in self.then.items()}
        for name, go in self.menus.items():
            for key, to in go.items():
                if to != "repeat" and to not in places:
                    self.problems.append(f"{name}, key {key}: it goes to '{to}', which is not a menu or a message in this file.")
        for name, to in self.then.items():
            if to not in places:
                self.problems.append(f"{name}: \"then\" is '{to}'. Write where the call goes next: a menu, hold or goodbye.")
        heard, queue = set(), [self.first]
        while queue:
            name = queue.pop()
            if name not in heard:
                heard.add(name)
                queue += routes.get(name, [])
        ends = {"hold", "goodbye"}
        while more := {n for n, to in routes.items() if n not in ends and ends & set(to)}:
            ends |= more
        for name in routes:
            if name not in heard:
                self.problems.append(f"{name}: no key leads here, so no caller would hear it. Add a choice that goes to it, or delete it.")
            elif name not in ends and all(to in places for to in routes[name]):
                self.problems.append(f"{name}: a caller here can never reach a person or the end of the call. Add a choice that "
                                     "goes to hold or goodbye.")


# ---------------------------------------------------------------------------
# Audio: one saved piece per line, trimmed and at the same loudness
# ---------------------------------------------------------------------------

def read_wav(data: bytes) -> array:
    with wave.open(io.BytesIO(data), "rb") as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1 or w.getframerate() != RATE:
            raise ValueError(f"Timbre sent audio in an unexpected format. Expected 16-bit mono at {RATE} Hz. Run it again.")
        samples = array("h")
        samples.frombytes(w.readframes(w.getnframes()))
        if len(samples) != w.getnframes():
            raise EOFError("the sound is cut short")
    return samples


def to_wav(samples: array) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples.tobytes())
    return buf.getvalue()


def tidy(samples: array) -> array:
    """Cut the quiet start and end, and scale the speech to LEVEL without clipping."""
    win = RATE // 100  # 10 ms windows
    energy = [sum(s * s for s in samples[i:i + win]) / win for i in range(0, len(samples) - win + 1, win)]
    if not energy or max(energy) == 0:
        raise ValueError("Timbre sent a silent recording. Run the same command again.")
    loud = [k for k, e in enumerate(energy) if e > max(energy) * 0.001]  # about 30 dB below the loudest moment
    keep = int(EDGE * RATE)
    speech = samples[max(0, loud[0] * win - keep):(loud[-1] + 1) * win + keep]
    voiced = [e for e in energy if e > max(energy) * 0.1]
    gain = min(LEVEL / (sum(voiced) / len(voiced)) ** 0.5, 30000 / max(abs(s) for s in speech))
    return array("h", (int(s * gain) for s in speech))


def save(path: Path, data: bytes) -> None:
    """Write beside the real name, then swap, so a stopped run never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    for attempt in range(5):
        try:
            part.replace(path)
            return
        except PermissionError:  # Windows: another program has the file open
            time.sleep(0.3)
    part.unlink()
    raise ValueError(f"{path.name} is open in another program. Close the preview page or player and run the same command. "
                     "Finished lines are not sent again.")


class Pieces:
    """The saved lines. A name is made from the words and the settings, so a changed line gets a new piece."""

    def __init__(self, folder: Path, voice: str):
        self.folder, self.voice = folder, voice
        self.test = bool(os.getenv("TIMBRE_DRY_RUN"))
        self.client: TimbreClient | None = None
        self.last = 0.0

    def path(self, lang: str, text: str, test: bool | None = None) -> Path:
        prefix = "test" if (self.test if test is None else test) else "gnani"  # a real run can never reuse a test beep
        settings = [text, self.voice, lang, MODEL, AUDIO, EDGE, LEVEL]
        return self.folder / f"{prefix}_{hashlib.sha256(json.dumps(settings).encode()).hexdigest()[:12]}.wav"

    def damaged(self, lang: str, text: str) -> bool:
        try:
            return not read_wav(self.path(lang, text).read_bytes())
        except (EOFError, ValueError, wave.Error):
            return True

    def make(self, lang: str, text: str) -> None:
        self.client = self.client or TimbreClient()
        wait = self.last + 1.05 - time.monotonic()  # Timbre takes 60 requests a minute per key
        if wait > 0 and not os.getenv("TIMBRE_DRY_RUN"):
            time.sleep(wait)
        self.last = time.monotonic()
        audio = self.client.synthesize(text, voice=self.voice, language=LANGUAGES[lang]["code"], audio_config=AUDIO)
        save(self.path(lang, text), to_wav(tidy(read_wav(audio))))


def write_preview(path: Path, menu: Menu, folder: str, made: dict[str, bytes]) -> None:
    """Fill the page. It plays the same files the phone system gets. "v" makes a browser load a changed file again."""
    call = {"folder": folder, "tries": MAX_TRIES, "first": menu.first, "menus": menu.menus, "then": menu.then,
            "languages": [{"id": lang, "key": key, "name": LANGUAGES[lang]["name"]} for lang, key in menu.languages.items()],
            "files": {r["file"]: {"when": r["when"], "words": " ".join(text for _, text in r["lines"]),
                                  "v": hashlib.sha256(made[r["file"]]).hexdigest()[:8]} for r in menu.recordings}}
    # The words come from the menu file, so < and & are written as codes: they can't end the script or become HTML.
    data = json.dumps(call, ensure_ascii=False).replace("<", "\\u003c").replace("&", "\\u0026")
    page = (HERE / "preview_template.html").read_text(encoding="utf-8")
    save(path, page.replace("__TITLE__", html.escape(path.parent.name)).replace("__CALL__", data).encode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--menu", type=Path, default=HERE / "phone_menu.json", help="your menu file")
    parser.add_argument("--redo", nargs="+", default=[], metavar="FILE", help="make these again, like hi/main-menu")
    parser.add_argument("--out", type=Path, help="where to save (default: out/ and the name of the menu file)")
    args = parser.parse_args()

    menu = Menu(args.menu)
    redo = [name.replace("\\", "/").removesuffix(".wav") for name in args.redo]
    names = [r["file"] for r in menu.recordings]
    for name in redo:
        if name not in names:
            raise ValueError(f"--redo: there is no '{name}'. Choose from: {', '.join(names)}.")
    out = args.out or HERE / "out" / args.menu.stem
    if out.is_file():
        raise ValueError(f"--out must be a folder, but {out} is a file. Choose another name.")

    pieces = Pieces(out / "pieces", menu.voice)
    test = "_test" if pieces.test else ""  # beeps never go into the folder you upload from
    folder = out / f"recordings{test}"

    def to_make(test: bool) -> list[tuple[str, str]]:
        return list(dict.fromkeys(line for r in menu.recordings for line in r["lines"]
                                  if r["file"] in redo or not pieces.path(*line, test).exists()))

    todo = to_make(pieces.test)
    damaged = [r["file"] for r in menu.recordings if any(line not in todo and pieces.damaged(*line) for line in r["lines"])]
    if damaged:
        raise ValueError(f"The saved sound for {', '.join(damaged)} is damaged. Make it again: add --redo {' '.join(damaged)} "
                         "to your command. Nothing was sent.")
    characters = sum(len(text) for _, text in todo)
    print(f"Menu checked: {len(menu.menus)} menu(s), {len(names)} recordings. Lines to make: {len(todo)} ({characters} characters).")

    if pieces.test:
        real = to_make(False)
        print(f"A real run would send {len(real)} line(s), {sum(len(text) for _, text in real)} characters.")

    unfinished = out / f"to_upload{test}.txt"  # files a stopped run was saving. They count as changed until a run finishes
    waiting = unfinished.read_text(encoding="utf-8").splitlines() if unfinished.exists() else []
    changed, made = [], {}
    for r in menu.recordings:
        samples = array("h")
        for line in r["lines"]:
            if line in todo:
                pieces.make(*line)
                todo.remove(line)
            samples += (array("h", bytes(int(GAP * RATE) * 2)) if samples else samples) + read_wav(pieces.path(*line).read_bytes())
        path, made[r["file"]] = folder / f"{r['file']}.wav", to_wav(samples)
        old = path.read_bytes() if path.exists() else None
        name = path.relative_to(folder).as_posix()
        state = "new" if old is None else "changed" if old != made[r["file"]] or name in waiting else "same"
        if state != "same":
            changed.append(name)
        print(f"  {r['file'] + '.wav':<22} {len(samples) / RATE:>5.1f}s  {state}")
    if changed:
        save(unfinished, "\n".join(changed).encode("utf-8"))
    for name in changed:
        save(folder / name, made[name.removesuffix(".wav")])
    preview = out / f"preview{test}.html"
    write_preview(preview, menu, folder.name, made)

    left = sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*.wav")
                  if p.relative_to(folder).with_suffix("").as_posix() not in made)
    if left:
        print(f"Note: no longer in the menu, so you can delete them: {', '.join(left)}")
    here = Path(os.path.relpath(out)) if out.resolve().is_relative_to(Path.cwd()) else out  # a short path when it can be
    print(f"Saved to {here}. Open {preview.name} to try the menu. Files to upload: "
          f"{'all' if len(changed) == len(names) else ', '.join(changed) or 'none, nothing changed'}. Characters: {characters}")
    unfinished.unlink(missing_ok=True)


if __name__ == "__main__":
    run(main)
```

</details>
