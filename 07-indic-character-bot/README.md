# Indic character bot for Telegram

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Make a Telegram bot that answers with a voice note from a character speaking Hindi, Tamil, Kannada, Bengali or Marathi.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is two voice notes the bot sent, 10 seconds in all: `dadi` (a grandmother) in Hindi, then `akka` (an elder sister) in Tamil.

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Cost** | At most about ₹0.56 for each voice note the bot sends. Listing characters and tags is free. |
| **Difficulty** | Intermediate. No coding, but you set up a Telegram bot and keep a program running. |
| **Language of the sample** | Hindi and Tamil, each written in its own script. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | The free **Telegram** app on your phone or computer, and a **bot token** from Telegram ([Step 4](#step-4-get-a-telegram-bot-token)) |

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
11. [Privacy](#privacy)
12. [Cost](#cost)
13. [Next steps](#next-steps)

## What this does, in plain words

**Telegram** is a free chat app, like WhatsApp. On Telegram you can make a **bot**: an account that a program answers instead of a person.

This cookbook is that program. While it runs on your computer, anyone who chats with your bot (alone or in a group) can send a message like this:

| They type in Telegram | What it means | What they get back |
|---|---|---|
| `/say dadi एक बार की बात है, एक छोटे से गाँव में...` | `/say`, then a character's name, then the text | A **voice note** of that text, spoken in the grandmother's voice, a few seconds later |
| `/characters` | Show the characters | A list of the six characters (free) |
| `/tags` | Show the audio tags | A list of the 13 tags people can use (free) |

**The bot has six characters.** Each one has its own voice and language:

| Type this | Character | Language | Voice |
|---|---|---|---|
| `dadi` | Storyteller grandmother | Hindi | Kalpana |
| `coach` | Pep-talk coach | Hindi | Prakash |
| `akka` | Cheerful elder sister | Tamil | Lakshmi |
| `anna` | Calm elder brother | Kannada | Devansh |
| `didi` | Soft-spoken friend | Bengali | Chetana |
| `mitra` | Energetic buddy | Marathi | Riyaa |

To make the voice, the program sends the text to Gnani's text-to-speech service (called **Timbre 3**), which turns written text into spoken audio.

People can also put small **audio tags** in their message, like `<whispers>` or `<giggle>`, and the voice will whisper or giggle at that point.

**Two things to know:**

| | |
|---|---|
| **Type in the character's language** | The bot reads out exactly what you typed. It does not translate. Send Tamil text to `akka`, Hindi text to `dadi`, and so on. |
| **The bot only answers while the program is running** | If you close the terminal window, or your computer sleeps or goes offline, the bot goes quiet. |

## Which languages does this work with?

**Why these languages?** Each character speaks one Indian language, because Timbre 3 is built for Indian languages and the bot is meant for chat groups that talk in them.

**Why each language's own script and not English letters?** The voice reads exactly what was typed. When Hindi is written in Hindi script (देवनागरी), or Tamil in Tamil script (தமிழ்), every letter tells the voice exactly how the word should sound. The same words typed in English letters ("ek baar ki baat hai") can be read in more than one way, so the voice may guess wrong.

**What was tested:**

| Character | Language | What was tested |
|---|---|---|
| `dadi` | Hindi (`hi-IN`) | **Tested.** The first voice note in [sample.mp3](sample.mp3). |
| `akka` | Tamil (`ta-IN`) | **Tested.** The second voice note in [sample.mp3](sample.mp3). |
| `coach` | Hindi (`hi-IN`) | Same language as `dadi`, different voice. Not tested on its own. |
| `anna` | Kannada (`kn-IN`) | Not tested. |
| `didi` | Bengali (`bn-IN`) | Not tested. |
| `mitra` | Marathi (`mr-IN`) | Not tested. |

**What people can type, and what to expect:**

| What they type | Example | Send it to | What to expect |
|---|---|---|---|
| **Hindi, in Hindi script** | `/say dadi एक बार की बात है...` | `dadi` or `coach` | **Recommended.** This is what the sample uses and what was tested. |
| **Tamil, in Tamil script** | `/say akka <giggle> வணக்கம்!` | `akka` | **Recommended.** Tested, in the sample. |
| **Kannada, Bengali or Marathi, in its own script** | `/say mitra <laugh> अरे वा! आज तर मजाच आली!` | `anna`, `didi` or `mitra` | Should work the same way, but **not tested**. Try one voice note and listen. |
| **Hindi, typed in English letters** ("Hinglish" typing) | `/say dadi ek baar ki baat hai` | `dadi` | **Not recommended, and not tested.** Words may be read like English and sound wrong. |
| **Text in a different language from the character** | Tamil text sent to `dadi` | | **Not tested.** The character's voice is set up for its own language, so it will probably sound wrong. Pick the character that speaks that language. |

> **Tip: typing in an Indian script without that keyboard.** Use [Google Input Tools](https://www.google.com/inputtools/try/) or the keyboard for that language built into Windows, Mac or your phone. You type `ek baar` in English letters and it turns into `एक बार` as you go.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [indic_voice_bot.py](indic_voice_bot.py) | **The program itself.** You run this, and it keeps running until you stop it. The six characters are listed near the top. | Only to change the characters ([how](#change-the-characters)) |
| [.env.example](.env.example) | **A template for your two private keys:** the Gnani key and the Telegram bot token. You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key) and [Step 4](#step-4-get-a-telegram-bot-token)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs, including the one that talks to Telegram. | No |
| [sample.mp3](sample.mp3) | What the voice notes sound like, so you know what to expect. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

The bot doesn't save any files. Voice notes go straight to Telegram.

**There is no free tester file in this cookbook**, because a bot needs a live connection to Telegram. Instead, the bot has free commands you can try first ([Step 6](#step-6-try-the-free-commands-first)), and it checks every character's voice and tag when it starts, before anyone can use it.

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons), your API key and Telegram.

## Before you start (one time only)

You need four things. If you have already done the first three for another cookbook, skip to [4. Telegram](#4-telegram).

### 1. Python 3.10 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices and bills your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`07-indic-character-bot`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Telegram

**Install the Telegram app** on your phone or computer from [telegram.org](https://telegram.org) and sign in with your phone number. You'll use it to create the bot in [Step 4](#step-4-get-a-telegram-bot-token) and to talk to it.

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

Steps 1 to 5 and 8 happen in **the same terminal window** you opened in [Before you start](#3-a-terminal-open-in-this-folder). Steps 4, 6 and 7 also use the **Telegram app**.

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

This reads [requirements.txt](requirements.txt) and downloads what's listed, including `python-telegram-bot`, the add-on that talks to Telegram. It takes under a minute.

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

**3c. Paste your key** right after the `=` sign on the `GNANI_API_KEY` line, so the line looks like this (with your real key):

```text
GNANI_API_KEY=vach_abc123yourkeyhere
```

No quotes and no spaces. **Leave the editor open:** you'll paste the Telegram token into the same file in the next step.

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Get a Telegram bot token

A **bot token** is the password for your bot. Telegram gives you one when you create the bot through **@BotFather**, Telegram's official bot for making bots. **This step happens in the Telegram app**, not in the terminal.

1. **Open Telegram** and tap the search box. Type `BotFather` and open **@BotFather** (it has a blue tick). Or open [t.me/BotFather](https://t.me/BotFather).
2. Tap **Start** (or send `/start`).
3. **Send `/newbot`.**
4. BotFather asks for a **name**. This is what people see in their chat list. Send something like `Dadi Voice Bot`.
5. BotFather asks for a **username**. It must be unique and end in `bot`. Send something like `dadi_voice_2026_bot`. If it's taken, try another.
6. BotFather replies with a message that includes your **token**. It is one long line that looks like `123456789:AAH...` (numbers, a colon, then letters and numbers). The same message has a link to your bot, like `t.me/dadi_voice_2026_bot`.
7. **Copy the whole token**, from the first number to the last character.

Now **paste it into the `.env` file** that's still open from Step 3, after `TELEGRAM_BOT_TOKEN=`:

```text
GNANI_API_KEY=vach_abc123yourkeyhere
TELEGRAM_BOT_TOKEN=123456789:AAHyourtokenhere
```

No quotes and no spaces. **Save the file and close the editor.**

> **Both lines are secrets.** Anyone with the token can control your bot, so never share `.env` or post a screenshot of it. If the token ever leaks, send `/revoke` to @BotFather, pick your bot, and paste the new token into `.env`.

### Step 5: Start the bot

**Where to type this:** in the same terminal window as Steps 1 to 3. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python indic_voice_bot.py
```

**Mac:**

```bash
python3 indic_voice_bot.py
```

**You should see**, after a few seconds, a line ending in:

```text
INFO:indic-voice-bot:Bot running. Press Ctrl+C to stop.
```

You may see a few more lines starting with `INFO`. That's normal. The program now waits for messages. It looks like nothing is happening, and that's correct: **leave this window open** for as long as you want the bot to answer.

Before it says "Bot running", the program checks every character's voice and tag. If one is wrong, it stops and tells you which character to fix ([see the error table](#if-something-goes-wrong)). Nothing is charged for this check.

### Step 6: Try the free commands first

**This step happens in the Telegram app.** Open the link BotFather gave you (or search for your bot's username in Telegram), and tap **Start**. Then **send this message to your bot:**

```text
/characters
```

**You should see** the bot reply with its cast, one line each:

```text
/say dadi ... : Storyteller grandmother, Hindi
/say coach ... : Pep-talk coach, Hindi
/say akka ... : Cheerful elder sister, Tamil
...
```

Then **send:**

```text
/tags
```

It replies with the 13 audio tags people can use. **Neither command uses your Gnani credits.**

### Step 7: Get a voice note

**In Telegram,** send `/say`, then a character's name, then your text in that character's language. For example, for the grandmother in Hindi:

```text
/say dadi एक बार की बात है, एक छोटे से गाँव में...
```

Or for the Marathi buddy, with a laugh at the start:

```text
/say mitra <laugh> अरे वा! आज तर मजाच आली!
```

**A voice note comes back** in a few seconds. Tap it to play. Each one costs a little, see [Cost](#cost).

**In the terminal window,** you'll see one line for each voice note sent. It shows the sender's Telegram user number and the length of the message, never the message itself. For the `dadi` example above it looks like this (with your own user number):

```text
INFO:indic-voice-bot:voice note sent | user=123456789 | chars=51
```

That's 51 characters, not 40, because the bot added dadi's `<whispers>` tag at the start.

**To use the bot in a group,** open the group in Telegram, tap its name, choose **Add members**, and search for your bot's username.

### Step 8: Stop the bot

**Click on the terminal window and press Ctrl + C** (hold Ctrl and press C, on a Mac too). It can take a few seconds to shut down. When you see the normal prompt again, the bot has stopped and won't answer any more. Closing the terminal window also stops it.

**To start it again later,** open a terminal in this folder ([how](#3-a-terminal-open-in-this-folder)), run [Step 1b](#step-1-make-a-private-python-space) to switch on `(.venv)`, then run [Step 5](#step-5-start-the-bot) again.

> Messages people sent while the bot was stopped may be answered (and billed) when you start it again.

## Make it your own

### Change the characters

The characters are listed in [indic_voice_bot.py](indic_voice_bot.py) itself. **Open it in a text editor** (Notepad, TextEdit, VS Code), and find the block that starts with `CHARACTERS = {`:

```python
CHARACTERS = {
    "dadi":  {"voice": "Kalpana", "language": "hi-IN", "style": "<whispers>", "about": "Storyteller grandmother, Hindi"},
    "coach": {"voice": "Prakash", "language": "hi-IN", "style": "", "about": "Pep-talk coach, Hindi"},
    "akka":  {"voice": "Lakshmi", "language": "ta-IN", "style": "<giggle>", "about": "Cheerful elder sister, Tamil"},
    "anna":  {"voice": "Devansh", "language": "kn-IN", "style": "", "about": "Calm elder brother, Kannada"},
    "didi":  {"voice": "Chetana", "language": "bn-IN", "style": "<whispers>", "about": "Soft-spoken friend, Bengali"},
    "mitra": {"voice": "Riyaa", "language": "mr-IN", "style": "<laugh>", "about": "Energetic buddy, Marathi"},
}
```

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or Python can't read the file.

#### The parts of each character line

| Part | What it means | Rules |
|---|---|---|
| **The name at the start** (`"dadi"`) | What people type after `/say`. | Small letters, no spaces, in quotes. Each name must be different. |
| `voice` | Which voice reads it. | One of the [13 voices](#the-13-voices). Spelling and capital letters matter. |
| `language` | The language people should type in. | A code like `hi-IN` (Hindi), `ta-IN` (Tamil), `kn-IN` (Kannada), `bn-IN` (Bengali) or `mr-IN` (Marathi). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| `style` | A tag the character always uses, which gives it a signature sound. | One of the [13 tags](#add-feelings-with-audio-tags), like `"<whispers>"`, or `""` for none. If someone starts their message with their own tag, theirs replaces this one. |
| `about` | The one-line description that `/characters` shows. | Any short text, in quotes. |

#### Example: what one line means

The left side is exactly what's in the file. The right side (after `->`) is an explanation and is **not** part of the file.

```text
"dadi":                              -> people type /say dadi ...
{"voice": "Kalpana",                 -> read by the voice Kalpana
 "language": "hi-IN",                -> people should type Hindi
 "style": "<whispers>",              -> every message starts with a whisper, unless it starts with its own tag
 "about": "Storyteller grandmother, Hindi"},  -> shown by /characters; the comma at the end is needed
```

#### A line to copy for a new character

Copy this line, **paste it just above the closing `}`**, and change the values. This one is a Hindi-speaking news reader with no signature tag:

```python
    "reporter": {"voice": "Avinash", "language": "hi-IN", "style": "", "about": "News reader, Hindi"},
```

Keep every quote mark, colon and comma exactly as in the other lines, including the comma at the end and the spaces at the start. **Save the file, stop the bot ([Step 8](#step-8-stop-the-bot)) and start it again ([Step 5](#step-5-start-the-bot)).**

When the bot starts, it checks every voice name and style tag. If one is wrong, it stops and tells you which character to fix, before anyone can use it.

#### The 13 voices

Write the name exactly as shown, with a capital first letter. If you use a name that isn't on this list, the bot stops when it starts and shows you the list.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Try a few on your own text before you pick one.

### Change the limits

Two lines near the top of [indic_voice_bot.py](indic_voice_bot.py) keep the bill predictable:

```python
MAX_CHARS = 300  # keeps each reply short and the bill predictable
COOLDOWN_S = 10  # per user
```

| Setting | What it means | How to change it |
|---|---|---|
| `MAX_CHARS` | The longest message the bot will speak. Longer messages get a polite "please keep it under 300 characters". | Change the number. A bigger number means each voice note can cost more. |
| `COOLDOWN_S` | How many seconds each person must wait between voice notes. | Change the number. A smaller number lets people send more, and spend more. |

Change the number only (leave the `#` and the words after it), save, and restart the bot.

### Add feelings with audio tags

Put a tag in angle brackets where the voice should change: `/say akka <giggle> வணக்கம்!`. The effect lasts until the next tag or the end of the message.

**Only these 13 tags work:**

| Kind | Tags |
|---|---|
| Laughter | `<giggle>` `<laugh>` |
| Breath | `<sigh>` `<exhales>` `<sniffles>` `<yawns>` `<coughs>` `<clears throat>` |
| Voice | `<whispers>` `<shouting>` `<excited>` |
| Pace | `<slow>` |
| Silence | `<pauses>` (about half a second) |

If someone types a tag that doesn't exist, like `<dance>`, the bot replies that it doesn't know it and **charges nothing**. Tags count as characters you pay for, angle brackets included.

### Tips for a chat bot

- **The `style` tag gives each character a signature.** A user tag at the start of the message replaces it.
- **Post `/tags` in your group's pinned message.** People use tags more when they can see the list.
- **A single tag at the start,** like `<giggle>` or `<whispers>`, makes the clearest demo message for a new group.

## If something goes wrong

Find the message you see, in the terminal or in Telegram:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run `Set-ExecutionPolicy -Scope Process Bypass`, answer `Y`, then run `.venv\Scripts\activate` again. This only affects the window you have open. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `No module named 'requests'` or `No module named 'telegram'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Error: Set TELEGRAM_BOT_TOKEN in your .env file (get one from @BotFather on Telegram).` | The program can't find your bot token. | Follow [Step 4](#step-4-get-a-telegram-bot-token) and check the line starts `TELEGRAM_BOT_TOKEN=`. |
| A long error that mentions `InvalidToken` | Telegram didn't accept the token: part of it is missing, or it was revoked. | Copy the whole token again from @BotFather into `.env`, then start the bot again. |
| `Error: Character 'dadi' uses 'Kalpna', which is not a voice this cookbook uses.` | A voice name in `CHARACTERS` is misspelled. | Use a name from the [voice list](#the-13-voices), exactly as written. See [Change the characters](#change-the-characters). |
| `Error: Character 'dadi' has unknown tag(s) ['wisper'] in its style.` | A `style` tag in `CHARACTERS` is misspelled. | Use one of the [13 tags](#add-feelings-with-audio-tags), or `""` for none. |
| `Error: Missing field 'style' in an input file.` (or `'voice'`) | A character line is missing that part, or it is misspelled. | Every character needs `voice`, `language`, `style` and `about`. See [The parts of each character line](#the-parts-of-each-character-line). |
| `SyntaxError` and a line number in `indic_voice_bot.py` | A quote, comma, colon or bracket is missing or extra in a line you changed. | Compare that line with the lines above it, character by character. See [A line to copy](#a-line-to-copy-for-a-new-character). |
| The bot doesn't answer at all | The program isn't running, or you're chatting with a different bot. | Check the terminal still shows the program running ([Step 5](#step-5-start-the-bot)). Open the exact link BotFather gave you. |
| You edited a `/say` message and nothing happened | The bot answers new messages only, so an edit is never billed. | Send it again as a new message. |
| Terminal: `voice note failed ... Timbre: returned 503` | Gnani's service was busy on all 4 tries. The log shows the sender's number, the length and the reason, never the text. | Try again in a minute. |
| Telegram: `Try: /say dadi <whispers> एक बार की बात है...  (see /characters)` | The character name is wrong, or there was no text after it. | Send `/characters` to see the names, then `/say name your text`. |
| Telegram: `One moment, try again in 7s.` | Each person must wait 10 seconds between voice notes. | Wait, then send it again. To change the wait, see [Change the limits](#change-the-limits). |
| Telegram: `Please keep it under 300 characters.` | The message is longer than the limit. | Send a shorter message, or [change the limit](#change-the-limits). |
| Telegram: `I don't know dance. Send /tags for the list.` | The message has a tag that doesn't exist. | Use one of the [13 tags](#add-feelings-with-audio-tags). Nothing was charged. |
| Telegram: `Sorry, I couldn't make that voice note.` and a reason such as `Timbre API returned 401` | Gnani's service refused or failed. A `401` or `403` means the key is wrong or has expired. | For `401` or `403`, copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env` and restart the bot. Otherwise try again in a minute. |
| `Retrying (1 of 3): the API sent back empty audio` | A temporary hiccup at Gnani's end. | Nothing. The program tries again by itself. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| The voice sounds wrong or reads words like English | The message is typed in English letters, or in a different language from the character. | Type in the character's own language and script. See [Which languages does this work with?](#which-languages-does-this-work-with) |

## How it works, in one picture

```mermaid
sequenceDiagram
  participant U as Person in Telegram
  participant B as Bot (your computer)
  participant T as Timbre 3
  U->>B: /say akka <giggle> வணக்கம்!
  B->>B: check tags, length, wait time
  B->>T: text, voice, language
  T-->>B: voice note audio
  B-->>U: voice note
```

Reading it top to bottom:

1. **A person in Telegram** sends `/say`, a character name and some text.
2. **The bot checks the message** on your computer: the character exists, the message is under 300 characters, every tag is on the allowed list, and the person hasn't sent another one in the last 10 seconds. If anything is wrong, it replies with a short note and charges nothing.
3. **The bot sends the text to Timbre 3**, with that character's voice and language (and its style tag if the message doesn't start with one).
4. **Timbre 3 sends back the audio**, already in the format Telegram uses for voice notes.
5. **The bot posts the voice note** in the chat.

## For developers: how the code works

Everything is in one file, [indic_voice_bot.py](indic_voice_bot.py). The main pieces:

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio. The same block is used in the other Timbre cookbooks, so if you change it, change it there too. |
| `VOICE_NOTE`, `MAX_CHARS`, `COOLDOWN_S` | The output format (OGG Opus) and the two cost guards. |
| `ALLOWED_TAGS` | The 13 supported tags. |
| `CHARACTERS` | The cast: voice, language, default style tag and description for each character. |
| `prepare()` | Adds the character's style tag when the message has none, and lists unknown tags. |
| `reason()` | Why a voice note failed, in a few words for the log. The full error can quote the message, so only the sender sees it. |
| `characters()`, `tags()` | Reply to `/start`, `/characters` and `/tags`. Free. |
| `say()` | Handles `/say`: checks, synthesis in a thread, and the voice note reply. |
| `main()` | Reads the token, checks every character at start-up, registers the commands and starts polling Telegram. |

### Step 1: Define the cast

Each character is a voice, its language, a default tag used when the message has none, and a one-line description for `/characters`.

```python
CHARACTERS = {
    "dadi":  {"voice": "Kalpana", "language": "hi-IN", "style": "<whispers>", "about": "Storyteller grandmother, Hindi"},
    "coach": {"voice": "Prakash", "language": "hi-IN", "style": "", "about": "Pep-talk coach, Hindi"},
    "akka":  {"voice": "Lakshmi", "language": "ta-IN", "style": "<giggle>", "about": "Cheerful elder sister, Tamil"},
    "anna":  {"voice": "Devansh", "language": "kn-IN", "style": "", "about": "Calm elder brother, Kannada"},
    "didi":  {"voice": "Chetana", "language": "bn-IN", "style": "<whispers>", "about": "Soft-spoken friend, Bengali"},
    "mitra": {"voice": "Riyaa", "language": "mr-IN", "style": "<laugh>", "about": "Energetic buddy, Marathi"},
}
```

Users type in the character's language. The bot speaks the text as written and does not translate it.

### Step 2: Guard the bill

Public bots get spammed. Three small checks keep costs predictable:

```python
MAX_CHARS = 300  # keeps each reply short and the bill predictable
COOLDOWN_S = 10  # per user
```

The third check rejects unknown tags with a friendly reply. The API would strip them silently, and the user would never know why their `<dance>` did nothing.

### Step 3: Render the voice note

Telegram voice notes are OGG Opus, which Timbre can return directly. The HTTP call is blocking, so it runs in a thread to keep the bot responsive.

```python
VOICE_NOTE = AudioConfig(sample_rate=48000, encoding="oggopus", container="ogg")

audio = await asyncio.to_thread(  # the HTTP call is blocking, so keep it off the event loop
    tts.synthesize, text, voice=character["voice"],
    language=character["language"], audio_config=VOICE_NOTE,
)
await update.message.reply_voice(voice=audio)
```

### Command-line options

The bot takes no command-line options. Run it with `python indic_voice_bot.py`. Its two settings come from `.env`:

| Setting | Meaning |
|---|---|
| `GNANI_API_KEY` | Your Gnani key, used for Timbre 3 |
| `TELEGRAM_BOT_TOKEN` | Your bot's token from @BotFather |

### Bot commands

| Command | What it does | Cost |
|---|---|---|
| `/start`, `/characters` | Lists the characters | Free |
| `/tags` | Lists the audio tags | Free |
| `/say name text` | Sends a voice note of `text` in that character's voice | Billed by characters |

To port it to Discord, swap `python-telegram-bot` for `discord.py` and send the audio as a file attachment.

## Privacy

The bot logs the sender's Telegram number, the message length and, if a voice note fails, the reason. It never logs the message text. Keep it that way if you deploy it for a community, and tell users their messages are sent to Gnani's API to make the voice note.

## Cost

Every `/say` is billed on the final text, including the character's style tag (angle brackets count as characters). With the 300-character limit, the most one message can cost is about 310 characters, about ₹0.56 at ₹18 per 10,000 characters. `/characters` and `/tags` are free.

| Service | What it does here | Price |
|---|---|---|
| Timbre 3 (`timbre-v3.0`) | Speaks each `/say` message | ₹18 per 10,000 characters (₹1.80 per 1,000) |

The `dadi` example in [Step 7](#step-7-get-a-voice-note) is 51 characters, so it costs under ₹0.10. Telegram itself is free.

Rates are from [app.gnani.ai](https://app.gnani.ai) as of 25 Nov 2026 and can change, so check there before you plan a budget.

> **Last tested:** 23 Nov 2026 with `timbre-v3.0`, Python 3.14.

## Next steps

- **Port it to Discord** by swapping `python-telegram-bot` for `discord.py` and sending the audio as a file attachment.
- **Talking toy on Raspberry Pi**, another Timbre cookbook, to give one character a body

<details>
<summary><strong>Full script</strong> (the whole of indic_voice_bot.py, for reading on the web)</summary>

```python indic_voice_bot.py
"""A Telegram bot that replies with voice notes in Indic character voices.

    /characters             list the characters
    /tags                   list the audio tags you can use
    /say dadi your message  get a voice note from that character

Usage:
    python3 indic_voice_bot.py
"""

from __future__ import annotations

import asyncio
import logging
import os
import re
import time
from pathlib import Path

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, filters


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
logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)  # its request lines include the bot token in the URL
log = logging.getLogger("indic-voice-bot")

VOICE_NOTE = AudioConfig(sample_rate=48000, encoding="oggopus", container="ogg")  # Telegram voice notes are OGG/Opus
MAX_CHARS = 300  # keeps each reply short and the bill predictable
COOLDOWN_S = 10  # per user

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

# Each character is a voice, its language, and a default tag used when the message has none.
# Type the message in the character's language: the bot speaks it, it does not translate.
CHARACTERS = {
    "dadi":  {"voice": "Kalpana", "language": "hi-IN", "style": "<whispers>", "about": "Storyteller grandmother, Hindi"},
    "coach": {"voice": "Prakash", "language": "hi-IN", "style": "", "about": "Pep-talk coach, Hindi"},
    "akka":  {"voice": "Lakshmi", "language": "ta-IN", "style": "<giggle>", "about": "Cheerful elder sister, Tamil"},
    "anna":  {"voice": "Devansh", "language": "kn-IN", "style": "", "about": "Calm elder brother, Kannada"},
    "didi":  {"voice": "Chetana", "language": "bn-IN", "style": "<whispers>", "about": "Soft-spoken friend, Bengali"},
    "mitra": {"voice": "Riyaa", "language": "mr-IN", "style": "<laugh>", "about": "Energetic buddy, Marathi"},
}

tts: TimbreClient  # created in main(), so a missing key gives a clear message
last_request: dict[int, float] = {}


def prepare(character: dict, text: str) -> tuple[str, list[str]]:
    """Return the text to send and any unknown tags the user typed."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if character["style"] and not text.lstrip().startswith("<"):
        text = f"{character['style']} {text}"
    return text, unknown


def reason(err: Exception) -> str:
    """Why Timbre failed, for the log. The full error can quote the user's message, so it is never logged."""
    known = re.search(r"returned \d{3}|empty audio|Could not reach", str(err))
    return known[0] if known else "other error"


async def characters(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lines = [f"/say {name} ... : {c['about']}" for name, c in CHARACTERS.items()]
    await update.message.reply_text("\n".join(lines))


async def tags(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    listed = " ".join(f"<{t}>" for t in sorted(ALLOWED_TAGS))
    await update.message.reply_text(f"Put a tag where the delivery should change:\n{listed}")


async def say(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user.id
    if len(context.args) < 2 or context.args[0].lower() not in CHARACTERS:
        await update.message.reply_text("Try: /say dadi <whispers> एक बार की बात है...  (see /characters)")
        return
    wait = COOLDOWN_S - (time.monotonic() - last_request.get(user, float("-inf")))
    if wait > 0:
        await update.message.reply_text(f"One moment, try again in {int(wait) + 1}s.")
        return

    character = CHARACTERS[context.args[0].lower()]
    text = " ".join(context.args[1:])
    if len(text) > MAX_CHARS:
        await update.message.reply_text(f"Please keep it under {MAX_CHARS} characters.")
        return
    text, unknown = prepare(character, text)
    if unknown:
        await update.message.reply_text(f"I don't know {', '.join(unknown)}. Send /tags for the list.")
        return

    last_request[user] = time.monotonic()
    try:
        audio = await asyncio.to_thread(  # the HTTP call is blocking, so keep it off the event loop
            tts.synthesize, text, voice=character["voice"],
            language=character["language"], audio_config=VOICE_NOTE,
        )
    except TimbreError as err:
        log.warning("voice note failed | user=%s | chars=%d | Timbre: %s", user, len(text), reason(err))
        await update.message.reply_text(f"Sorry, I couldn't make that voice note.\n{err}")
        return
    await update.message.reply_voice(voice=audio)
    log.info("voice note sent | user=%s | chars=%d", user, len(text))  # log length only, never message text


def main() -> None:
    global tts
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise ValueError("Set TELEGRAM_BOT_TOKEN in your .env file (get one from @BotFather on Telegram).")
    tts = TimbreClient()
    for name, character in CHARACTERS.items():  # fail at startup, not in front of a user
        if character["voice"] not in VOICES:
            raise ValueError(f"Character '{name}' uses '{character['voice']}', which is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
        check_unknown = sorted({t for t in TAG_RE.findall(character["style"]) if t not in ALLOWED_TAGS})
        if check_unknown:
            raise ValueError(f"Character '{name}' has unknown tag(s) {check_unknown} in its style.")
    app = Application.builder().token(token).build()
    new = filters.UpdateType.MESSAGE  # new messages only: an edited /say would be billed again
    app.add_handler(CommandHandler(["start", "characters"], characters, filters=new))
    app.add_handler(CommandHandler("tags", tags, filters=new))
    app.add_handler(CommandHandler("say", say, filters=new))
    log.info("Bot running. Press Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    run(main)
```

</details>
