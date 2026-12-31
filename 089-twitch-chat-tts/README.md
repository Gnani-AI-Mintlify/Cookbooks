# Twitch chat text to speech in Hindi, Hinglish and English

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Add Twitch chat text to speech to your stream with Gnani Timbre 3: Hindi, Hinglish and English messages are read aloud through an OBS browser source. Links are taken out, spam and blocked words are skipped, and a daily limit protects your credits.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 39 seconds: eight messages from the made-up chat in [sample_chat.json](sample_chat.json).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Difficulty** | Intermediate. No coding. You copy and paste commands, and add one address to OBS. |
| **Language of the sample** | Hindi, Hinglish and English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the sample, not even a Twitch account. [OBS Studio](https://obsproject.com) (free) to play it on stream, and a Twitch account to read your own chat. |

> **What was not tested:** the reader for real live Twitch chat ([Step 8](#step-8-optional-read-your-own-twitch-chat)) was tested only against a pretend Twitch on the same computer, never the real one. The overlay page was tested in a web browser, not inside OBS. Try both before you go live.

## Contents

1. [What this does, in plain words](#what-this-does-in-plain-words)
2. [Which languages does this work with?](#which-languages-does-this-work-with)
3. [What's in this folder](#whats-in-this-folder)
4. [Before you start (one time only)](#before-you-start-one-time-only)
5. [How to copy the commands in this guide](#how-to-copy-the-commands-in-this-guide)
6. [Run it, step by step](#run-it-step-by-step)
7. [Make it your own](#make-it-your-own)
8. [What the filters can't do](#what-the-filters-cant-do)
9. [If something goes wrong](#if-something-goes-wrong)
10. [How it works, in one picture](#how-it-works-in-one-picture)
11. [For developers: how the code works](#for-developers-how-the-code-works)
12. [Twitch rules and privacy](#twitch-rules-and-privacy)
13. [Next steps](#next-steps)
14. [Common questions](#common-questions)

## What this does, in plain words

It is built for a streamer like Ira, a made-up gamer in Indore. Her viewers type in Hindi, in English and in Hinglish (Hindi typed in English letters). She can't read chat in the middle of a fight, so the stream reads it to her.

**You give it two files:**

| File | What's in it | Example |
|---|---|---|
| **The chat** ([sample_chat.json](sample_chat.json)) | A saved chat of 22 messages, so you can try everything without Twitch. On a real stream, your live chat takes its place. | `"text": "bhai aaj ka stream bahut mast chal raha hai"` |
| **The rules** ([chat_rules.json](chat_rules.json)) | The voices, the blocked words and every limit. | `"daily_character_cap": 5000` |

**Anyone can type in a public chat, and every message read aloud uses your Gnani credits.** So each message goes through these checks first:

| What a viewer sends | What happens |
|---|---|
| A blocked word, also when disguised (`l0ser`, `l.o.s.e.r`, `looooser`) or in their name | Skipped |
| A link | The link is taken out and the rest is read |
| Emotes and emoji | Taken out. A message with nothing else is skipped |
| `GG GG GG GG GG GG`, `hahahahaha`, `!!!!!!` | Shortened to `GG GG`, `haha`, `!` |
| A phone number, or any number of 7 or more digits | Taken out, so it isn't said on stream |
| A very long message | Cut at 120 characters |
| The same message again within a minute | Skipped |
| A second message from the same viewer within 15 seconds | Skipped |
| Many messages at once | Four wait their turn, the rest are skipped |
| A message a moderator deletes | Skipped if it is waiting, stopped if it is playing |

**You get:** a clip of each message, one joined file and a log (a list of what was read and what was skipped) for the sample, and a small page that OBS plays on your stream.

The voice comes from **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech). The checks run on your own computer, without AI.

## Which languages does this work with?

It reads Hindi, Hinglish and English, and picks the language of each message by itself.

| Viewers type | Example | What to expect |
|---|---|---|
| **Hindi** in Hindi script | `भाई क्या शॉट था!` | **Tested.** Read with the Hindi voice. |
| **Hinglish**, Hindi in English letters | `kal phir khelo yaar` | **Tested** with everyday chat words, and the words come out right. An unusual spelling can still be said wrong. |
| **English** | `What sensitivity do you play on?` | **Tested.** Read with the English voice. |
| Any other script, like Tamil or Bengali | `வணக்கம்` | Skipped. |

A message counts as Hinglish when at least one word in five is on a list of common Hindi words, like `bhai`, `hai` and `yaar`. A Hinglish message with none of them is read as English. Developers can [add words to the list](#settings-in-the-code).

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [speak_chat.py](speak_chat.py) | **The program itself.** You run this. | No |
| [chat_rules.json](chat_rules.json) | **The rules:** voices, blocked words and limits. | **Yes**, before a real stream ([how](#change-the-rules)) |
| [sample_chat.json](sample_chat.json) | **The made-up chat.** Every name has a hyphen, which Twitch names can't have, so none is a real viewer. | No |
| [overlay.html](overlay.html) | **The page OBS shows and plays.** | Only to change how it looks ([how](#change-how-the-message-box-looks)) |
| [twitch_live.py](twitch_live.py) | The part that reads your live Twitch chat. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the program against a pretend Gnani service ([Step 4](#step-4-do-a-test-run)). | No |
| [check_rules.py](check_rules.py) | Tests for developers: filters, limits, page and a pretend Twitch. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like, so you know what to expect. | No |
| `out/` | Appears after your first run. The clips and the log are saved here. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

## Before you start (one time only)

You need three things. If you have already done this for another cookbook, skip to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.11 or newer

Python is the language this program is written in.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands.

- **Windows:** open this folder (`089-twitch-chat-tts`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

No quotes and no spaces. **Save the file and close the editor.** Leave `TWITCH_CLIENT_ID` empty for now. It is only for [Step 8](#step-8-optional-read-your-own-twitch-chat).

> **Mac:** files that start with a dot are hidden. Press **Cmd + Shift + .** in Finder to see them.

### Step 4: Do a test run

This runs the whole program against a pretend version of Gnani's service. **Nothing is sent to Gnani.** It tells you how many characters a real run would use.

**Windows:**

```powershell
python dry_run.py speak_chat.py speak --out out/test
```

**Mac:**

```bash
python3 dry_run.py speak_chat.py speak --out out/test
```

**You should see** one line per message, then a summary (`...` marks lines left out here):

```text
  kachori-knight     Hindi     4.2s  भाई क्या शॉट था! एकदम मक्खन
  lassi-lancer       Hinglish  5.3s  bhai aaj ka stream bahut mast chal raha hai  [emote removed]
  clip-helper        skipped         ignored viewer
  monsoon-mage       English   4.1s  What sensitivity do you play on?
  papad-pilot        skipped         bot command
  growth-guru-99     skipped         blocked word
  jalebi-jet         Hinglish  4.6s  yaar ye wala clip dekho kya save tha  [link removed]
  ...
  bhel-baron         skipped         deleted by a moderator
  kulfi-kid          skipped         same viewer too soon
  barfi-bolt         skipped         queue full
  ...
Spoke 12 of 22 messages. Saved chat.wav (61 s), chat_log.json and 12 clips to out\test. Characters: 667. Used today: 667 of 5000.
[dry run] 12 request(s), 667 characters
```

(On a Mac the folder is shown as `out/test`.) The audio files in `out/test` are just beeps. **That's expected.** If your terminal shows the Hindi as boxes, that's fine too.

### Step 5: Speak the sample chat for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python speak_chat.py speak
```

**Mac:**

```bash
python3 speak_chat.py speak
```

This needs your real key in `.env`. It takes about 15 seconds and uses 667 characters. **You should see** the same lines as in Step 4, with real lengths:

```text
  kachori-knight     Hindi     5.4s  भाई क्या शॉट था! एकदम मक्खन
  lassi-lancer       Hinglish  5.0s  bhai aaj ka stream bahut mast chal raha hai  [emote removed]
  ...
  samosa-sniper      English   7.9s  In the last round you had the high ground and two smokes left, so why did you rush the bridge instead of waiting for  [cut short]
  ...
Spoke 12 of 22 messages. Saved chat.wav (59 s), chat_log.json and 12 clips to C:\...\089-twitch-chat-tts\out. Characters: 667. Used today: 667 of 5000.
```

**How to read a line:** the viewer, the language (or `skipped`), the length of the clip, and what was read (or why not). Square brackets show what the filters changed. The seventh message ends in mid-sentence, because it was cut at 120 characters.

### Step 6: Listen to your result

Open the `out` folder inside this folder. You'll find:

| File | What it is | How to open it |
|---|---|---|
| **chat.wav** | Every message that was read, in order. | **Double-click to play.** |
| **clips** (folder) | One file per message, like `01_m01.wav`. | Double-click any clip. |
| **chat_log.json** | Every message: what was typed, what was said, and why the skipped ones were skipped. | Any text editor. |
| **characters_today.json** | How many characters you have used today, for the [daily cap](#set-the-daily-cap). | Leave it as it is. |

> If the Hindi text looks like strange symbols in Notepad, open the file in VS Code instead. The file itself is fine.

### Step 7: Play it on stream with OBS

This plays the sample chat through a small page on your own computer. OBS calls such a page a **browser source**. No Twitch account is needed yet.

**7a. Start the program.** It waits until the page is open, and sends nothing to Gnani before that:

**Windows:**

```powershell
python speak_chat.py show
```

**Mac:**

```bash
python3 speak_chat.py show
```

**You should see:**

```text
Overlay page: http://127.0.0.1:8089  (put this address in an OBS browser source, or open it in your browser)
Nothing is sent to Gnani until that page is open. Press Ctrl+C to stop.
```

**7b. Try it in your web browser first.** Open `http://127.0.0.1:8089`. If a **Click to start the voice** button appears, click it: browsers want a click before a page may play sound. Each message shows in a box while it is read. The sample takes about a minute and a half, uses 667 characters, and then the program stops by itself.

**7c. Add it to OBS.** Close the browser page, run the command from 7a again, then in OBS:

1. Under **Sources**, click **+** and choose **Browser**.
2. Set **URL** to `http://127.0.0.1:8089`, **Width** to 800 and **Height** to 300.
3. Tick **Control audio via OBS**, so the voice gets its own volume slider. Click **OK**.
4. **Can't hear it yourself?** Open **Advanced Audio Properties** and set the source to **Monitor and Output**.

> **Open the page in one place only.** Each open page plays the voice, so OBS and a browser together play it twice.

To stop at any time, click the terminal and press **Ctrl + C**.

### Step 8 (optional): Read your own Twitch chat

> **Not tested with the real Twitch.** This step follows Twitch's developer docs and passes tests against a pretend Twitch. Try it off stream first, and tell us through this repository's GitHub Issues if Twitch answers differently.

This reads the chat of **the channel you sign in with**, and can't post, ban or change anything.

**8a. Get a Client ID.** This tells Twitch which program is asking. It is free, and it isn't a password. Twitch asks for two-factor sign-in on your account first.

1. Open [dev.twitch.tv/console](https://dev.twitch.tv/console), sign in and choose **Register Your Application**.
2. Give it any name nobody else has used. Set **OAuth Redirect URL** to `http://localhost`, and pick the category closest to a chat bot.
3. Set **Client Type** to **Public**. This matters: the program has no secret to send.
4. Create it, open it, and copy the **Client ID**.

**8b. Put it in `.env`**, the file from [Step 3](#step-3-add-your-api-key), after `TWITCH_CLIENT_ID=`. Save the file.

**8c. Set your own blocked words** in [chat_rules.json](chat_rules.json) ([how](#change-the-rules)). The sample list has only four.

**8d. Start it:**

**Windows:**

```powershell
python speak_chat.py show --live
```

**Mac:**

```bash
python3 speak_chat.py show --live
```

**You should see** an address and a short code. Open the address, check that the code matches, and allow it on Twitch's page. The terminal then shows `Signed in as` with your channel name, and the overlay address from Step 7. Messages are read only while that page is open.

You allow it again each time you start the program, because the sign-in is never saved on your computer.

## Make it your own

### Change the rules

Open [chat_rules.json](chat_rules.json) in any text editor (Notepad, TextEdit, VS Code). Every setting is **needed**.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

| Setting | What it means | In the sample |
|---|---|---|
| `voices` | The voice for Hindi and Hinglish (`hi-IN`) and for English (`en-IN`). Pick from [the 13 voices](#the-13-voices). | `Riyaa`, `Harshad` |
| `say` | The words around each message. `{name}` is the viewer and `{text}` the message. Use just `"{text}"` to leave names out and use fewer characters. | `"{name} says: {text}"` |
| `only_after` | Read only messages that start with this command, like `"!bolo"`. Empty reads every message. | `""` |
| `ignore_viewers` | Names never read, like your bots. | `["clip-helper", ...]` |
| `blocked_words` | Words and phrases that make a message be skipped. Write each form: `loser` does not block `losers`. | `["loser", ...]` |
| `extra_emotes` | Emotes from add-ons like BetterTTV, which reach the program as ordinary words. | `["KEKW", "monkaS"]` |
| `max_message_characters` | The longest message that is read, from 20 to 500. | `120` |
| `same_viewer_wait_seconds` | How long one viewer waits before being read again. | `15` |
| `repeat_window_seconds` | How long the same message is not read again. | `60` |
| `max_waiting` | How many messages may wait their turn. | `4` |
| `max_wait_seconds` | A message that has waited longer than this is dropped, because the moment has passed. | `30` |
| `hold_seconds` | How long each message is held back, so a moderator can delete it first. | `2` |
| `daily_character_cap` | The most characters sent to Gnani in one day. | `5000` |

**A missing comma is the most common mistake.** Put a comma after every line except the last one before a `}`.

**On a busy stream, set `only_after`.** With `"only_after": "!bolo"`, only `!bolo nice shot` is read, and viewers choose when to be heard.

### Check one message

This shows what the filters do to a message. It sends nothing and needs no key, so use it to try out your blocked words:

**Windows:**

```powershell
python speak_chat.py check "GG GG GG GG bhai https://clips.example/a"
```

**Mac:**

```bash
python3 speak_chat.py check "GG GG GG GG bhai https://clips.example/a"
```

**You should see:**

```text
Would say, in Hinglish with Riyaa's voice (32 characters):
  test viewer का मैसेज: GG GG bhai
Changed: link removed, repeats shortened
```

Add `--viewer some_name` to test a viewer's name.

### Set the daily cap

`daily_character_cap` is the limit that protects your credits. The program counts the characters of each message **before** it sends it, names included, and stops sending when the next message would go over. Closing and starting the program doesn't reset the count. It starts again at midnight.

An average message in the sample is 56 characters, so the cap of 5,000 is about 90 messages a day. To see the cap at work, use a small one for a single test run:

**Windows:**

```powershell
python dry_run.py speak_chat.py speak --cap 200 --out out/test_cap
```

**Mac:**

```bash
python3 dry_run.py speak_chat.py speak --cap 200 --out out/test_cap
```

The first three messages are read, and the later ones show `daily character cap reached`, except any that are short enough to still fit.

> **The cap covers this program on this computer only.** Other programs that use the same key are not counted.

### The 13 voices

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). Pick voices that are easy to tell apart from your own.

### Add a feeling with Timbre 3 audio tags

You can put a tag in your own `say` lines, like `"<excited> {name} says: {text}"`. **Only these 13 tags work:** `<clears throat>`, `<coughs>`, `<excited>`, `<exhales>`, `<giggle>`, `<laugh>`, `<pauses>`, `<shouting>`, `<sigh>`, `<slow>`, `<sniffles>`, `<whispers>`, `<yawns>`. Tags count as characters. A tag typed by a viewer is always taken out, so nobody in chat can make the voice shout.

### Change how the message box looks

Open [overlay.html](overlay.html) in a text editor. The colours, size and font are in the `<style>` part at the top. To hide the text and keep only the voice, change `#box.on { opacity: 1; }` to `#box.on { opacity: 0; }`.

## What the filters can't do

- **They don't understand meaning.** Only the words on your list are blocked. An insult in ordinary words, or a new spelling, is read aloud. Keep Twitch's own AutoMod and your moderators on: the program is an extra layer, not a replacement.
- **They can skip a harmless message.** Repeated letters count as one, so blocking `loser` also blocks `looser`.
- **A group can still fill the queue.** Many accounts sending different messages use your cap up faster. The cap still holds, but then nothing more is read that day. During a raid, set `only_after`, or press **Ctrl + C**.
- **Chat can be read late.** Each message waits 2 seconds for the moderators, then for the messages ahead of it.

## If something goes wrong

The program checks your files before it sends anything, so most mistakes are caught early. Find the message you see:

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No module named 'dotenv'`, `'requests'` or `'websockets'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai). |
| `Error: Set TWITCH_CLIENT_ID in your .env file to read your live chat. ...` | `--live` needs a Client ID from Twitch. | Do [Step 8a and 8b](#step-8-optional-read-your-own-twitch-chat), or leave out `--live` for the sample. |
| `Error: Twitch did not accept TWITCH_CLIENT_ID (400: ...). ...` | The Client ID is wrong, or the app isn't set to **Public**. | Copy the ID again from [dev.twitch.tv/console](https://dev.twitch.tv/console) and check **Client Type**. |
| `Error: Twitch did not finish the sign-in: ...` or `Error: Nobody allowed the sign-in in time. Start again.` | The sign-in was refused, or the code ran out. | Start the program again and allow it within a few minutes. |
| `Error: The Twitch sign-in stopped: ...` | Your computer could not reach Twitch. | Check your internet connection and start again. |
| `Error: The Twitch sign-in does not include user:read:chat. ...` | The permission to read chat was not given. | Start again and choose **Authorize** on Twitch's page. |
| `Error: Twitch ended the sign-in. ...` or `Error: Twitch stopped sending chat (...). ...` | The permission was removed, for example in your Twitch settings. | Start the program again and allow it again. |
| `Error: Twitch would not send channel.chat.message (403: ...).` | Twitch refused to send the chat. | The part in brackets says why. Start again, signed in with the channel's own account. |
| `Twitch chat: ... Connecting again in 1 s. ...` | The connection dropped. | Nothing. It connects again by itself. Messages sent in between are missed. |
| `Error: Port 8089 is already in use. ...` | Another copy is still running. | Close it, or add `--port 8090` and use that number in the page address too. |
| The page opens but there is no sound | The browser is waiting for a click, or OBS isn't playing the source to you. | Click **Click to start the voice**, or see point 4 in [Step 7c](#step-7-play-it-on-stream-with-obs). |
| Every message plays twice | The page is open in two places. | Keep it open only in OBS. |
| `Today's cap of 5000 characters is reached, ...` | The [daily cap](#set-the-daily-cap) did its job. | Raise `daily_character_cap`, or wait until midnight. |
| `Error: --cap must be 1 or more.` | `--cap` was 0 or below. | Give a whole number like `--cap 200`. |
| `Error: ...characters_today.json can't be read, so today's character count is unknown. Delete that file to start today's count again from 0.` | The file with today's count is damaged. The program stops, because it can't tell how much is left. | Delete that file. Today's count starts again from 0. |
| `Error: chat_rules.json needs a 'max_waiting' setting.` | A setting is missing. | Add the one it names. See [Change the rules](#change-the-rules). |
| `Error: Extra data: line 1 column ...` or `Error: chat_rules.json must start with { and end with }.` | The outer `{` and `}` are missing. | Compare with the file that came with this cookbook. |
| `Error: "max_waiting" in chat_rules.json must be a whole number from 1 to 50.` | A limit is out of range, or has quotes around it. | Write it like `"max_waiting": 4`. |
| `Error: "blocked_words" in chat_rules.json must be a list of words, like ["..."].` | The square brackets are missing, or one item is empty. | Write it like `["loser", "pagal"]`, or `[]` for none. |
| `Error: "only_after" in chat_rules.json must be text: ...` | `only_after` is not in quotes. | Use `""` or a command like `"!bolo"`. |
| `Error: "voices" in chat_rules.json needs a hi-IN and an en-IN line inside { }.` (or `"say"`) | The setting lost its curly brackets. | Compare it with the file that came with this cookbook. |
| `Error: 'Riya' (hi-IN in chat_rules.json) is not a voice this cookbook uses. ...` | A voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| `Error: The hi-IN line under "say" in chat_rules.json must contain {text}.` or `... may only use {name} and {text}.` | A `say` line lost its `{text}`, or has another word in curly brackets. | Write it like `"{name} says: {text}"`. |
| `Error: Unknown audio tag(s) [...]` | A tag in a `say` line is misspelled. | Use one of [the 13 tags](#add-a-feeling-with-timbre-3-audio-tags). |
| `Error: sample_chat.json needs an "events" list with at least one message.` | Your saved chat file has no `events`. | Copy the shape of [sample_chat.json](sample_chat.json). |
| `Error: Event 3 in sample_chat.json: "at" must be a number of seconds, not earlier than the one before it.` | A time goes backwards, or is in quotes. | Put the messages in time order, with `"at": 12`. |
| `Error: Event 3 in sample_chat.json: "id", "viewer" and "text" must be text in quotes.` | One of the three is empty or has no quotes. | Fix the entry it names. |
| `Error: Event 3 in sample_chat.json must be inside { }, like the ones in sample_chat.json.` | The curly brackets are missing. | Compare it with the entries around it. |
| `Error: Event 3 in sample_chat.json deletes 'm99', which is not an earlier message.` | A `delete` names a message that has not come yet. | Use the `id` of a message above it. |
| `Error: Message ids in sample_chat.json must be unique: m01 is used twice.` | Two messages have the same `id`. | Give each its own. |
| `Error: Missing field 'at' in an input file. ...` | A message in the saved chat has no `at`, `id`, `viewer` or `text`. | Add the field it names. |
| `Error: Expecting ',' delimiter: line 9 column 3 ...` (or another `Expecting ...`) | A comma or quote is missing near that line. | Compare the line with the ones around it. |
| `Error: 'utf-8' codec can't decode byte ...` | The file was not saved as plain text UTF-8. | Save it again as UTF-8 (in TextEdit, **Format > Make Plain Text** first). |
| `Error: File not found: ...` | A file named in the command isn't there. | Check the name, and that the file is in this folder. |
| `Error: 01_m01.wav is not 24000 Hz 16-bit mono. ...` | A clip came back in another format, so the clips can't be joined. | Run the command again. If you changed `RATE` or `AUDIO` in `speak_chat.py`, change it back. |
| `failed` next to a message (live chat only) | Gnani could not make that one clip. The next message carries on. After three in a row the program stops. | Nothing, for one message. If it stops, wait a minute and start again. |
| `Error: ... on all 4 tries` in [Step 5](#step-5-speak-the-sample-chat-for-real) | Gnani could not make a clip, and a saved chat stops at the first one. | Wait a minute and run the command again. It starts from the first message. |
| `Retrying (1 of 3): ...` | Gnani was busy, or sent empty audio. `429` means another program is using the same key at that moment. | Nothing. The program tries again by itself. On stream, don't use the same key elsewhere. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
  A[Twitch chat, or<br/>the saved chat] --> B{filters}
  B -- blocked --> X[skipped,<br/>with the reason]
  B -- fine --> C[short queue]
  C --> D{under the<br/>daily cap?}
  D -- no --> X
  D -- yes --> E[Timbre 3<br/>speaks it]
  E --> F[overlay page<br/>in OBS]
  F -- when it ends --> C
```

Reading it left to right:

1. **Twitch chat, or the saved chat** gives one message at a time.
2. **Filters** clean the message, or skip it and say why.
3. **Short queue**: up to four messages wait, each for at least 2 seconds, so a moderator can delete one.
4. **Under the daily cap?** The characters are counted before anything is sent.
5. **Timbre 3 speaks it** in the voice for its language.
6. **Overlay page in OBS** plays it. Only when it ends is the next message made, so nothing is paid for that nobody will hear.

## For developers: how the code works

[speak_chat.py](speak_chat.py) has the filters, queue, cap, overlay server and commands. [twitch_live.py](twitch_live.py) has everything about Twitch and is imported only for `--live`. The web server is Python's own `http.server`, so there is no framework to install. Voices, limits and blocked words are in `chat_rules.json` ([Change the rules](#change-the-rules)).

A saved chat is `{"events": [...]}`. Each event is `{"at": seconds, "id": "...", "viewer": "...", "text": "..."}`, with `"emotes": [...]` if it has any, or `{"at": seconds, "delete": "<earlier id>"}`. To read another format, change `load_chat()` to return that list.

| Part | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. It retries empty audio, 429 and 5xx, and fixes the WAV header. |
| `load_rules()`, `load_chat()` | Read and check both files before anything is sent. |
| `Cleaner`, `squash()`, `squashed_words()` | One message in, `(name, text, notes)` out, or `Skip` with the reason. |
| `pick_language()` | Hindi script, then the share of words in `HINGLISH_WORDS`, else English. |
| `DailyCap` | Reserves characters before a request and keeps the count in `out/characters_today.json`. |
| `ChatQueue` | Cooldowns, repeats, queue limit, hold time, deletions. Takes the time as an argument, so tests need no waiting. |
| `speak()` | Plays the saved chat through `ChatQueue` on a pretend clock and writes the files. |
| `Overlay` | Serves `overlay.html`, `/events` (server-sent events) and `/clip/<n>` on `127.0.0.1`. |
| `LiveReader` | One thread reads the source, the main thread speaks. Used by `show`, for both sources. |
| `log_in()`, `Login`, `read_chat()` in `twitch_live.py` | Device code sign-in, token refresh, and chat events over EventSub WebSocket. |
| [dry_run.py](dry_run.py) | Swaps `requests.post` for a fake that returns a beep, and prints the character count. Also works with `show`. |
| [check_rules.py](check_rules.py) | Tests, including a pretend Twitch on a real local WebSocket. No key or internet. |

Run the tests after any change (about 5 seconds):

**Windows:**

```powershell
python check_rules.py
```

**Mac:**

```bash
python3 check_rules.py
```

**You should see** `ok` on six lines, then `All checks passed.`

### Order of the filters

Blocked words are looked for in the text **as typed**, before links, emotes or tags are removed, and once more at the end. So `l<b>oser`, `l.o.s.e.r`, accents and invisible characters are still caught. **It is not perfect:** `lo-ser`, or a blocked word joined to another word, gets through, so keep a moderator. `squash()` gives every disguise one key:

```python
word = re.sub(r"[^\w\u0900-\u097F]|[_\u093C।॥]", "", fold(word).translate(LOOKALIKES).lower())
return re.sub(r"(.)\1+", r"\1", word)
```

- Whole words are compared, so `closer` passes when `loser` is blocked. Names have no spaces, so they are searched inside.
- Letters outside Latin and Devanagari skip the message, which also stops look-alike Cyrillic letters.
- `<` and `>` never reach Timbre from chat, so a viewer can't use audio tags.

### Spending is limited in four places

1. `LiveReader.handle()` keeps no message while no page is open.
2. `ChatQueue` holds at most `max_waiting` messages.
3. `LiveReader.speak()` waits for the clip to end before it asks for the next one, so speech time limits the rate whatever chat does.
4. `DailyCap.take()` runs before each request:

```python
if self.used + characters > self.cap:
    return False
```

A request that fails still counts. The cap counts each message once, even when the client block retries it. In `show`, a 401 or 403, or three failed messages in a row, ends the program. In `speak`, any failed request does.

### The overlay is written for untrusted text

Chat text goes into the page with `textContent`, never `innerHTML`, under a Content-Security-Policy that loads nothing from elsewhere. The server listens on `127.0.0.1` only and refuses other `Host` names, so a web page you visit can't read your chat through it. The page connects to `/events` only once its audio is allowed to play.

### Live Twitch chat

`read_chat()` yields dicts in the shape `LiveReader.handle()` takes:

```python
{"id": "...", "viewer": "...", "viewer_id": "...", "text": "..."}  # a message, emotes already removed
{"delete": "<message id>"}, {"clear_viewer": "<user id>"}, {"clear": True}  # moderator actions
```

To read another chat, such as YouTube Live, write a generator that yields the same dicts and pass it to `reader.run()` in `show()`.

- **Sign-in:** the device code flow with a Public client, which needs no client secret. The scope is `user:read:chat` only. Tokens stay in memory, are checked every hour, and are refreshed after a 401. A refresh token works once.
- **Subscriptions:** `channel.chat.message`, `channel.chat.message_delete`, `channel.chat.clear_user_messages` and `channel.chat.clear`, all version 1, with the signed-in user as both `broadcaster_user_id` and `user_id`.
- **Connection:** a repeated `message_id` is dropped, `session_reconnect` is followed only to `wss://*.twitch.tv`, and silence past the keepalive time means a new connection. Twitch doesn't send again what was missed.
- **Shared chat:** messages from another channel (`source_broadcaster_user_id`) are ignored, because your moderators can't delete them there.

### Speed

A short message took 0.7 to 1.9 seconds from request to finished audio in the sample run. With the 2-second hold, a message starts about 3 to 4 seconds after it is typed when nothing is ahead of it. Timbre takes one request at a time per key, so use a separate key for other programs.

### Settings in the code

| Constant | Default | What it controls |
|---|---|---|
| `RATE` | `24000` | Sample rate of every clip |
| `CLIP_GAP` | `0.6` | Seconds of quiet between messages |
| `CLIPS_KEPT` | `20` | Clips kept in memory for the page |
| `MAX_WORD` | `25` | A longer word is dropped as keyboard mashing |
| `HINGLISH_WORDS` | about 110 words | Words that mark a message as Hinglish. Add only words that aren't also English. |
| `CHECK_EVERY`, `MAX_BACKOFF` in `twitch_live.py` | `3600`, `60` | Seconds between sign-in checks, and the longest wait before connecting again |

### Commands and options

| Command | What it does |
|---|---|
| `speak` | Speaks a saved chat and writes the files |
| `show` | Plays a chat through the overlay page |
| `check "text"` | Shows what the filters do to one message. No key needed |

| Option | For | Default | Meaning |
|---|---|---|---|
| `--out` | `speak` | `out` | Where to save the clips and the log |
| `--chat` | `speak`, `show` | `sample_chat.json` | The saved chat |
| `--cap` | `speak`, `show` | from the rules file | A daily cap for this run |
| `--live` | `show` | off | Read your own Twitch chat |
| `--port` | `show` | `8089` | Port of the overlay page |
| `--viewer` | `check` | `test_viewer` | The viewer's name to test |
| `--rules` | all | `chat_rules.json` | The rules file |

Defaults are found next to the script, so it runs from any folder.

## Twitch rules and privacy

> **Checked on 30 Dec 2026.** The Twitch facts here come from Twitch's developer docs, read as search extracts, because the pages could not be opened directly by our tools. Twitch changes its rules, so open the links before you rely on them.

| What Twitch says | Where |
|---|---|
| New chat programs should read chat through EventSub. The older IRC way still works, with limits. | [Chat overview](https://dev.twitch.tv/docs/chat/), [Migrating from IRC](https://dev.twitch.tv/docs/chat/irc-migration/) |
| Reading chat needs the `user:read:chat` permission, and the token must belong to the account named as `user_id`. | [Chat events](https://dev.twitch.tv/docs/eventsub/reference/chat/) |
| A program has 10 seconds after the welcome message to ask for events, and missed events are not sent again. | [WebSocket events](https://dev.twitch.tv/docs/eventsub/handling-websocket-events/) |
| The device code sign-in works without a secret when the app is Public. | [Getting tokens](https://dev.twitch.tv/docs/authentication/getting-tokens-oauth/) |
| Programs must check the sign-in when they start and every hour. | [Validating tokens](https://dev.twitch.tv/docs/authentication/validate-tokens/) |
| Chat logs may be kept only as long as the service needs them, not to profile viewers, and must be deleted when a viewer asks. | [Developer Agreement](https://legal.twitch.com/legal/developer-agreement/) |

- **Live chat is not saved.** `show` keeps messages and clips in memory and writes only the daily character count. The terminal does show them, so keep that window off your stream.
- **The text of each message that is read, with the viewer's name, is sent to Gnani** to be spoken. Tell your viewers, for example in a panel under your stream. Use `"{text}"` in `say` to leave names out.
- No lawyer has reviewed this. The sample viewers are made up, and the voices are Timbre 3 voices, not real people.

> **Last tested:** 30 Dec 2026 with `timbre-v3.0`, Python 3.14. Tested live: the sample chat with `speak`, and with `show` in a web browser. Not tested: the real Twitch, and OBS itself.

## Next steps

Other Gnani cookbooks that build on this one:

- **Live Hindi cricket commentary**, for a second voice that calls the action from a live feed
- **Low-latency narration server**, to start playing before the whole clip is ready
- **Indic character bot for Telegram**, for a character that answers instead of only reading

## Common questions

- **How do I get text to speech for Twitch chat in Hindi?** Run this program with `show --live` and add its page to OBS as a browser source. It reads Hindi, Hinglish and English messages with Gnani Timbre 3 voices. Live reading is not tested with the real Twitch yet.
- **Can it read Hinglish typed in English letters?** Yes. A message like `kal phir khelo yaar` is spoken with a Hindi voice and Hindi sounds.
- **Can viewers use up my credits?** Not past the daily cap, which is 5,000 characters in the sample. A message that would go over it is not sent, and the count starts again at midnight.
- **Do I need a Twitch account to try it?** No. The sample chat works without one.
- **Do I need to know how to code?** No. You copy and paste the commands, and change settings in one file.
- **Does it work with YouTube Live?** Not as it is. A developer can add another chat source ([how](#live-twitch-chat)).

<details>
<summary><strong>Full script</strong> (the whole of speak_chat.py, for reading on the web)</summary>

```python speak_chat.py
"""Read Twitch chat aloud in Hindi, Hinglish and English with Gnani Timbre 3, with spam filters and a daily character cap.

Speak the sample chat and save it as audio files:
    python3 speak_chat.py speak

Play it on stream, through a browser source in OBS (sample chat, then your own channel):
    python3 speak_chat.py show
    python3 speak_chat.py show --live

See what the filters do to one message, without speaking it:
    python3 speak_chat.py check "GG GG GG GG bhai"

The voices, limits and blocked words are in chat_rules.json. Reading your live chat is in twitch_live.py.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import threading
import time
import unicodedata
import wave
from collections import deque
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

RATE = 24000  # Hz: clear on stream, and half the size of 48000
AUDIO = AudioConfig(sample_rate=RATE)
CLIP_GAP = 0.6  # seconds of quiet between two messages
CLIPS_KEPT = 20  # finished clips kept in memory for the overlay page; live chat is never written to disk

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
TAG_RE = re.compile(r"<([^<>\n]{0,40})>")


def check_tags(text: str) -> None:
    """Fail fast on tags the API would silently drop."""
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(
            f"Unknown audio tag(s) {unknown} in {text[:60]!r}. "
            "The API strips unknown tags without an error, so fix them first."
        )


# ---------------------------------------------------------------------------
# The rules file, checked before anything is sent
# ---------------------------------------------------------------------------
LANGUAGES = ("hi-IN", "en-IN")
NUMBER_RULES = {  # name: (lowest, highest)
    "max_message_characters": (20, 500),  # a Twitch message is at most 500 characters
    "same_viewer_wait_seconds": (0, 3600),
    "repeat_window_seconds": (0, 3600),
    "max_waiting": (1, 50),
    "max_wait_seconds": (5, 600),
    "hold_seconds": (0, 30),
    "daily_character_cap": (1, 1_000_000),
}


def load_rules(path: Path) -> dict:
    rules = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rules, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}.")
    for key in ("voices", "say", "only_after", "ignore_viewers", "blocked_words", "extra_emotes", *NUMBER_RULES):
        if key not in rules:
            raise ValueError(f"{path.name} needs a '{key}' setting.")
    for key in ("voices", "say"):
        if not isinstance(rules[key], dict):
            raise ValueError(f"\"{key}\" in {path.name} needs a hi-IN and an en-IN line inside {{ }}.")
    for language in LANGUAGES:
        voice = rules["voices"].get(language)
        if voice not in VOICES:
            raise ValueError(f"'{voice}' ({language} in {path.name}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
        line = rules["say"].get(language)
        if not isinstance(line, str) or "{text}" not in line:
            raise ValueError(f"The {language} line under \"say\" in {path.name} must contain {{text}}.")
        if re.search(r"[{}]", line.replace("{text}", "").replace("{name}", "")):
            raise ValueError(f"The {language} line under \"say\" in {path.name} may only use {{name}} and {{text}}.")
        check_tags(line)  # your own tags are fine here, like "<excited> {name}: {text}"
    for key, (low, high) in NUMBER_RULES.items():
        value = rules[key]
        if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
            raise ValueError(f"\"{key}\" in {path.name} must be a whole number from {low} to {high}.")
    for key in ("ignore_viewers", "blocked_words", "extra_emotes"):
        if not isinstance(rules[key], list) or not all(isinstance(w, str) and w.strip() for w in rules[key]):
            raise ValueError(f"\"{key}\" in {path.name} must be a list of words, like [\"...\"].")
    if not isinstance(rules["only_after"], str):
        raise ValueError(f"\"only_after\" in {path.name} must be text: \"\" to read every message, or a command like \"!bolo\".")
    return rules


def load_chat(path: Path) -> list[dict]:
    """A saved chat: messages, and the moments a moderator deleted one, in time order."""
    chat = json.loads(path.read_text(encoding="utf-8"))
    events = chat.get("events") if isinstance(chat, dict) else None
    if not isinstance(events, list) or not events:
        raise ValueError(f"{path.name} needs an \"events\" list with at least one message.")
    seen, last = set(), 0.0
    for number, event in enumerate(events, 1):
        if not isinstance(event, dict):
            raise ValueError(f"Event {number} in {path.name} must be inside {{ }}, like the ones in sample_chat.json.")
        at = event["at"]
        if isinstance(at, bool) or not isinstance(at, (int, float)) or at < last:
            raise ValueError(f"Event {number} in {path.name}: \"at\" must be a number of seconds, not earlier than the one before it.")
        last = at
        if "delete" in event:
            if event["delete"] not in seen:
                raise ValueError(f"Event {number} in {path.name} deletes '{event['delete']}', which is not an earlier message.")
            continue
        if not all(isinstance(event[key], str) and event[key].strip() for key in ("id", "viewer", "text")):
            raise ValueError(f"Event {number} in {path.name}: \"id\", \"viewer\" and \"text\" must be text in quotes.")
        if event["id"] in seen:
            raise ValueError(f"Message ids in {path.name} must be unique: {event['id']} is used twice.")
        seen.add(event["id"])
    return events


# ---------------------------------------------------------------------------
# Cleaning one message. Chat is written by strangers, so nothing in it is trusted.
# ---------------------------------------------------------------------------
LINK_RE = re.compile(r"(?:https?://|www\.)\S+|\b[\w-]+(?:\.[\w-]+)*\.(?:com|net|org|in|tv|gg|io|co|me|ly|be|xyz|app|link|shop|site|online|live|info|example)\b(?:/\S*)?", re.I)
LONG_NUMBER_RE = re.compile(r"(?<!\w)\+?\d(?:[\s().-]{0,2}\d){6,}(?!\w)")  # phone, card and account numbers
MAX_WORD = 25  # a longer "word" is keyboard mashing
LETTER_OK = re.compile(r"[A-Za-z\u00C0-\u024F\u0900-\u097F]")  # Latin and Hindi script
LOOKALIKES = str.maketrans("013457@$!|", "oieastasii")

# Hindi words that are not also English words, as people type them in English letters.
HINGLISH_WORDS = frozenset("""
aaj aap aapka aapke aapki abhi accha acha achha agar aise aisa apna apne apni arey arre aur bahut bhai bhaiya bhi bohot
bol bolo chal chalo chahiye dekh dekha dekho dhanyavaad dikhao diya dono gaya gaye gayi haan hai hain hoga hogi hum
isko itna jaldi jeet jeeta jeete kaha kahan kaise kaisa kar karna karo karte kab kal khel khelo khelte khatam kitna kitne kiya
koi kuch kya kyu kyun lagta liya maja matlab maza mazaa mera mere meri mujhe nahi nahin namaste nahi phir pyaar raha rahe
rahi rha sab sabko sahi samajh shukriya tera tere teri thoda tujhe tum tumhara tumhari wah waah wala wale wali woh yaar yahan yeh zyada
""".split())


def fold(text: str) -> str:
    """No accents or marks drawn over Latin letters ('lóser', 'lo̶ser'). Hindi vowel signs stay."""
    text = unicodedata.normalize("NFD", text)
    return "".join(c for c in text if unicodedata.category(c) not in ("Mn", "Me") or "\u0900" <= c <= "\u097F")


def squash(word: str) -> str:
    """One key for the ways a word is disguised: 'L0ooser' and 'loser' give the same key."""
    word = re.sub(r"[^\w\u0900-\u097F]|[_\u093C।॥]", "", fold(word).translate(LOOKALIKES).lower())  # \w leaves out vowel signs like ी
    return re.sub(r"(.)\1+", r"\1", word)


def squashed_words(text: str, trim: bool = True) -> list[str]:
    """The words of a message as keys. Single letters in a row are joined, so 'l.o.s.e.r' is one word.
    trim drops digits and signs around a word: 'loser!' and 'loser99' are 'loser', but '$illy' needs trim=False."""
    words, letters = [], ""
    for part in re.split(r"[^\w\u0900-\u097F@$!|]+|[_।॥]", fold(text)):
        if trim:
            part = part.strip("0123456789०१२३४५६७८९@$!|") or part
        key = squash(part)
        if len(key) == 1 and len(part) == 1:
            letters += key
            continue
        if letters:
            words.append(squash(letters))
            letters = ""
        if key:
            words.append(key)
    return [*words, squash(letters)] if letters else words


def plain(text: str) -> str:
    """Fancy letters to ordinary ones, and no invisible characters."""
    text = unicodedata.normalize("NFKC", text)
    return "".join(c for c in text if c in "\n\t\u200d" or unicodedata.category(c) not in ("Cc", "Cf", "Co", "Cn"))


class Skip(Exception):
    """This message is not read aloud. The text says why."""


class Cleaner:
    """Turns one chat message into text that is safe to speak, or raises Skip."""

    def __init__(self, rules: dict):
        self.rules = rules
        self.blocked = [squashed_words(plain(w).replace("\u200d", "")) for w in rules["blocked_words"]]
        self.ignored = {v.strip().lower() for v in rules["ignore_viewers"]}
        self.emotes = set(rules["extra_emotes"])

    def is_blocked(self, text: str) -> bool:
        for version in {text, text.replace("\u200d", "")}:  # an invisible joiner can split a word or glue two together
            for trim in (True, False):
                words = squashed_words(version, trim)
                if any(words[i:i + len(b)] == b for b in self.blocked if b for i in range(len(words) - len(b) + 1)):
                    return True
        return False

    def viewer_name(self, viewer: str) -> str:
        """'kachori_knight99' is said as 'kachori knight'."""
        viewer = plain(viewer)
        joined = squash(viewer)
        if any("".join(b) in joined for b in self.blocked if b):  # names have no spaces, so look inside them too
            raise Skip("blocked word in the name")
        name = re.sub(r"(?<=[a-z])(?=[A-Z])|[\W\d_]+", " ", viewer).split()
        return " ".join(name)[:25].strip() or "viewer"

    def clean(self, viewer: str, text: str, emotes: list[str]) -> tuple[str, str, list[str]]:
        """(name, text to speak, what was changed)"""
        notes, text = [], plain(text).strip()
        if viewer.strip().lower() in self.ignored:
            raise Skip("ignored viewer")
        only_after = self.rules["only_after"].strip()
        if only_after:
            if text.split(maxsplit=1)[:1] != [only_after]:
                raise Skip(f"does not start with {only_after}")
            text = text[len(only_after):].strip()
        elif text.startswith("!"):
            raise Skip("bot command")
        # Blocked words are looked for in the message as typed, before anything is taken out of it.
        if self.is_blocked(text) or self.is_blocked(TAG_RE.sub("", text)):
            raise Skip("blocked word")
        name = self.viewer_name(viewer)

        def drop(pattern: re.Pattern, what: str) -> None:
            nonlocal text
            shorter = pattern.sub(" ", text)
            if shorter != text:
                text = shorter
                notes.append(f"{what} removed")

        drop(LINK_RE, "link")
        emote_names = {*emotes, *self.emotes}
        words = [w for w in text.split() if w not in emote_names]
        if len(words) < len(text.split()):
            text = " ".join(words)
            notes.append("emote removed")
        drop(TAG_RE, "tag")  # a viewer must not be able to make the voice shout with <shouting>
        drop(LONG_NUMBER_RE, "long number")
        # Emoji, symbols and stray brackets go. Letters, vowel signs, digits and sentence marks stay.
        text = "".join(c if unicodedata.category(c)[0] in "LMN" or c in " .,?!'%:-।\u200d" else " " for c in text)
        letters = [c for c in text if c.isalpha()]
        if any(not LETTER_OK.match(c) for c in letters):
            raise Skip("letters from another script")

        before = " ".join(text.split())
        text = re.sub(r"(.)\1{2,}", r"\1\1", before)  # sooooo -> soo
        text = re.sub(r"([.,?!:।-])(?:\s*[.,?!:।-])+", r"\1", text)  # !!?! -> !
        text = re.sub(r"\b(.{2,12}?)\1{2,}\b", r"\1\1", text)  # hahahahaha -> haha
        text = re.sub(r"(?<!\S)(\S+(?: \S+){0,3})(?: \1(?!\S)){2,}", r"\1 \1", text, flags=re.I)  # GG GG GG GG -> GG GG
        if len(text) < len(before) - 3:
            notes.append("repeats shortened")
        words = [w for w in text.split() if len(w) <= MAX_WORD]
        # A word in capitals can be spelled out letter by letter, so only short ones (GG, OP) keep them.
        text = " ".join(w.lower() if w.isupper() and len(re.sub(r"\W", "", w)) > 3 else w for w in words).strip(" ,:-")
        if not any(c.isalnum() for c in text):
            raise Skip("nothing left to say" + (f" ({', '.join(notes)})" if notes else ""))
        if self.is_blocked(text):  # a word that only appears once the padding is gone
            raise Skip("blocked word")
        limit = self.rules["max_message_characters"]
        if len(text) > limit:
            cut = text[:limit + 1].rsplit(" ", 1)[0][:limit].rstrip(" ,:-")
            text = cut
            notes.append("cut short")
        return name, text, notes


def pick_language(text: str) -> tuple[str, str]:
    """(language code for Timbre 3, label for people). Hinglish is spoken with the Hindi code."""
    if re.search(r"[\u0900-\u097F]", text):
        return "hi-IN", "Hindi"
    words = re.findall(r"[a-z]+", text.lower())
    hindi = sum(w in HINGLISH_WORDS for w in words)
    if words and hindi / len(words) >= 0.2:
        return "hi-IN", "Hinglish"
    return "en-IN", "English"


# ---------------------------------------------------------------------------
# The daily cap: counted before a request is sent, and kept on disk so a restart can't reset it
# ---------------------------------------------------------------------------
class DailyCap:
    def __init__(self, path: Path | None, cap: int, today=dt.date.today):
        self.path, self.cap, self.today = path, cap, today
        self.day, self.used = str(today()), 0
        try:
            self.used = self.saved()
        except (ValueError, KeyError, TypeError):
            raise ValueError(f"{path} can't be read, so today's character count is unknown. "
                             "Delete that file to start today's count again from 0.") from None

    def saved(self) -> int:
        """Today's count in the file. Another copy of this program may have added to it."""
        if not self.path or not self.path.exists():
            return 0
        saved = json.loads(self.path.read_text(encoding="utf-8"))
        return int(saved["characters"]) if saved["day"] == self.day else 0

    def take(self, characters: int) -> bool:
        """Reserve characters for one request, or say no."""
        if str(self.today()) != self.day:  # a stream that runs past midnight
            self.day, self.used = str(self.today()), 0
        try:
            self.used = max(self.used, self.saved())
        except (OSError, ValueError, KeyError, TypeError):
            pass  # another copy is writing the file right now: go on with our own count
        if self.used + characters > self.cap:
            return False
        self.used += characters
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps({"day": self.day, "characters": self.used}) + "\n", encoding="utf-8")
        return True


# ---------------------------------------------------------------------------
# The queue: who is read, in what order, and who is too late
# ---------------------------------------------------------------------------
class ChatQueue:
    """Takes messages in, gives back the next one to speak. Every time is in seconds on one clock."""

    def __init__(self, rules: dict, report):
        self.rules, self.report, self.cleaner = rules, report, Cleaner(rules)
        self.waiting: deque[dict] = deque()
        self.last_by_viewer: dict[str, float] = {}
        self.recent: dict[str, float] = {}

    def add(self, message: dict, now: float) -> None:
        """message: id, viewer, text, and optionally emotes (a list of names) and viewer_id"""
        rules = self.rules
        who = message.get("viewer_id") or message["viewer"].lower()
        self.last_by_viewer = {k: t for k, t in self.last_by_viewer.items() if now - t < rules["same_viewer_wait_seconds"]}
        self.recent = {k: t for k, t in self.recent.items() if now - t < rules["repeat_window_seconds"]}
        try:
            name, text, notes = self.cleaner.clean(message["viewer"], message["text"], message.get("emotes") or [])
            same = " ".join(squashed_words(text)) or text
            if same in self.recent:
                raise Skip("same message again")
            if who in self.last_by_viewer:
                raise Skip("same viewer too soon")
            if len(self.waiting) >= rules["max_waiting"]:
                raise Skip("queue full")
        except Skip as why:
            self.report(message, "skipped", str(why))
            return
        self.last_by_viewer[who] = self.recent[same] = now
        language, label = pick_language(text)
        self.waiting.append({"message": message, "who": who, "name": name, "text": text, "notes": notes, "language": language,
                             "label": label, "at": now, "spoken": rules["say"][language].replace("{name}", name).replace("{text}", text)})

    def delete(self, now: float, message_id: str = "", viewer_id: str = "", everything: bool = False) -> None:
        """A moderator deleted one message, one viewer's messages, or the whole chat."""
        keep: deque[dict] = deque()
        for item in self.waiting:
            if everything or item["message"]["id"] == message_id or (viewer_id and item["who"] == viewer_id):
                self.report(item["message"], "skipped", "deleted by a moderator")
            else:
                keep.append(item)
        self.waiting = keep

    def ready_at(self) -> float | None:
        """When the next message may be spoken: hold_seconds gives a moderator time to delete it."""
        return self.waiting[0]["at"] + self.rules["hold_seconds"] if self.waiting else None

    def next(self, now: float) -> dict | None:
        while self.waiting and self.ready_at() <= now:
            item = self.waiting.popleft()
            if now - item["at"] <= self.rules["max_wait_seconds"]:
                return item
            self.report(item["message"], "skipped", "waited too long")
        return None


def print_line(message: dict, status: str, detail: str, seconds: float | None = None) -> None:
    length = f"{seconds:4.1f}s" if seconds is not None else "     "
    viewer = re.sub(r"[^\w-]", "", plain(message["viewer"]))[:18]  # no control codes from chat in the terminal
    print(f"  {viewer:<18} {status:<8} {length}  {detail}", flush=True)


def wav_seconds(data: bytes) -> float:
    import io

    with wave.open(io.BytesIO(data)) as w:
        return w.getnframes() / w.getframerate()


# ---------------------------------------------------------------------------
# speak: a saved chat to audio files
# ---------------------------------------------------------------------------
def speak(args, rules: dict, events: list[dict], cap: DailyCap, client: TimbreClient) -> None:
    """Play the saved chat through the queue on a pretend clock, as if each clip was being heard on stream."""
    log: list[dict] = []

    def report(message: dict, status: str, detail: str, **more) -> None:
        log.append({"id": message["id"], "viewer": message["viewer"], "typed": message["text"], "status": status,
                    "reason": detail, **more})
        print_line(message, status, detail)

    queue, pending, free_at, clips = ChatQueue(rules, report), deque(events), 0.0, []
    while pending or queue.waiting:
        ready = queue.ready_at()
        start = max(free_at, ready) if ready is not None else None
        if pending and (start is None or pending[0]["at"] <= start):
            event = pending.popleft()
            if "delete" in event:
                queue.delete(event["at"], message_id=event["delete"])
            else:
                queue.add(event, event["at"])
            continue
        item = queue.next(start)
        if item is None:
            continue
        if not cap.take(len(item["spoken"])):
            report(item["message"], "skipped", "daily character cap reached")
            continue
        name = f"{len(clips) + 1:02d}_{re.sub(r'[^A-Za-z0-9_-]', '', item['message']['id'])}.wav"
        audio = client.synthesize(item["spoken"], voice=rules["voices"][item["language"]], language=item["language"],
                                  audio_config=AUDIO, output_file=args.out / "clips" / name)
        seconds = wav_seconds(audio)
        clips.append(args.out / "clips" / name)
        log.append({"id": item["message"]["id"], "viewer": item["message"]["viewer"], "typed": item["message"]["text"],
                    "status": "spoken", "language": item["label"], "said": item["spoken"], "changes": item["notes"],
                    "clip": f"clips/{name}", "seconds": round(seconds, 2), "waited_seconds": round(start - item["at"], 1)})
        print_line(item["message"], item["label"], item["text"] + (f"  [{', '.join(item['notes'])}]" if item["notes"] else ""), seconds)
        free_at = start + seconds + CLIP_GAP

    args.out.mkdir(parents=True, exist_ok=True)
    for old in (args.out / "clips").glob("[0-9][0-9]_*.wav"):  # clips of an earlier run, or beeps of a test run
        if old not in clips:
            old.unlink()
    if not clips:
        (args.out / "chat.wav").unlink(missing_ok=True)
    total = join_clips(clips, args.out / "chat.wav") if clips else 0.0
    (args.out / "chat_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    characters = sum(len(e["said"]) for e in log if e["status"] == "spoken")
    print(f"Spoke {len(clips)} of {len(log)} messages. Saved {'chat.wav (' + format(total, '.0f') + ' s), ' if clips else ''}"
          f"chat_log.json and {len(clips)} clips to {args.out}. Characters: {characters}. "
          f"Used today: {cap.used} of {cap.cap}.")


def join_clips(clips: list[Path], out: Path) -> float:
    frames = 0
    with wave.open(str(out), "wb") as joined:
        joined.setnchannels(1)
        joined.setsampwidth(2)
        joined.setframerate(RATE)
        for clip in clips:
            with wave.open(str(clip)) as w:
                if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (RATE, 1, 2):
                    raise ValueError(f"{clip.name} is not {RATE} Hz 16-bit mono. Run the command again.")
                joined.writeframes(w.readframes(w.getnframes()))
                frames += w.getnframes()
            joined.writeframes(b"\0\0" * int(RATE * CLIP_GAP))
            frames += int(RATE * CLIP_GAP)
    return frames / RATE


# ---------------------------------------------------------------------------
# show: a page on this computer that OBS loads as a browser source
# ---------------------------------------------------------------------------
class Overlay:
    """A small web server for overlay.html. Pages listen on /events and fetch each clip from /clip/1, /clip/2 and so on."""

    def __init__(self, port: int):
        import queue
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

        self.pages: list[queue.Queue] = []
        self.clips: dict[int, bytes] = {}
        self.lock, self.count = threading.Lock(), 0
        overlay = self
        html = (HERE / "overlay.html").read_bytes()

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def reply(self, status: int, kind: str = "text/plain", body: bytes = b"") -> None:
                self.send_response(status)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):  # noqa: N802
                port = self.server.server_address[1]
                # A web page elsewhere can point its own name at 127.0.0.1. Its requests carry that name, so refuse them.
                if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
                    return self.reply(403)
                if self.path == "/":
                    return self.reply(200, "text/html; charset=utf-8", html)
                if self.path == "/events":
                    return self.events()
                number = re.fullmatch(r"/clip/(\d{1,9})", self.path)
                clip = overlay.clips.get(int(number.group(1))) if number else None
                return self.reply(200, "audio/wav", clip) if clip else self.reply(404)

            def events(self) -> None:
                mine: queue.Queue = queue.Queue()
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                with overlay.lock:
                    overlay.pages.append(mine)
                try:
                    while True:
                        try:
                            data = mine.get(timeout=2)
                        except queue.Empty:
                            data = None  # a comment line every 2 s shows whether the page is still there
                        self.wfile.write(b": still here\n\n" if data is None else f"data: {json.dumps(data, ensure_ascii=False)}\n\n".encode())
                        self.wfile.flush()
                except OSError:
                    pass  # the page was closed
                finally:
                    with overlay.lock:
                        overlay.pages.remove(mine)

        class Server(ThreadingHTTPServer):
            daemon_threads = True
            allow_reuse_address = os.name != "nt"  # on Windows this would let two copies share one port

        try:
            self.server = Server(("127.0.0.1", port), Handler)
        except OSError:
            raise ValueError(f"Port {port} is already in use. Close the other copy of this program, or add --port {port + 1}.") from None
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def open_pages(self) -> int:
        with self.lock:
            return len(self.pages)

    def send(self, data: dict) -> None:
        with self.lock:
            for page in self.pages:
                page.put(data)

    def play(self, name: str, text: str, audio: bytes) -> int:
        self.count += 1
        self.clips[self.count] = audio
        self.clips.pop(self.count - CLIPS_KEPT, None)
        self.send({"play": self.count, "name": name, "text": text})
        return self.count

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


class LiveReader:
    """Feeds messages from a chat source into the queue, and speaks them one at a time through the overlay."""

    def __init__(self, rules: dict, cap: DailyCap, client: TimbreClient, overlay: Overlay, clock=time.monotonic):
        self.rules, self.cap, self.client, self.overlay, self.clock = rules, cap, client, overlay, clock
        self.queue, self.lock = ChatQueue(rules, print_line), threading.Lock()
        self.now_playing: dict | None = None
        self.stop_clip, self.source_done, self.source_error = threading.Event(), threading.Event(), None
        self.spoken = self.characters = self.failures = 0
        self.cap_said = False

    def handle(self, event: dict) -> None:
        """One event from a source: a message, or {"delete": id}, {"clear_viewer": id} or {"clear": True}."""
        with self.lock:
            now, playing = self.clock(), self.now_playing
            if "text" in event:
                if self.overlay.open_pages():
                    self.queue.add(event, now)
                return  # with no page open nobody can hear it, so it isn't kept
            message_id, viewer_id, everything = event.get("delete", ""), event.get("clear_viewer", ""), bool(event.get("clear"))
            self.queue.delete(now, message_id, viewer_id, everything)
            if playing and (everything or playing["message"]["id"] == message_id or (viewer_id and playing["who"] == viewer_id)):
                self.stop_clip.set()

    def run_source(self, source) -> None:
        try:
            for event in source:
                self.handle(event)
        except Exception as err:  # reported by run() on the main thread
            self.source_error = err
        finally:
            self.source_done.set()

    def run(self, source) -> None:
        threading.Thread(target=self.run_source, args=(source,), daemon=True).start()
        while True:
            if self.source_error:
                raise self.source_error
            with self.lock:
                item = self.queue.next(self.clock()) if self.overlay.open_pages() else None
                self.now_playing = item
                self.stop_clip.clear()
                finished = self.source_done.is_set() and not self.queue.waiting and item is None
            if finished:
                return
            if item is None:
                time.sleep(0.05)
                continue
            self.speak(item)

    def speak(self, item: dict) -> None:
        if not self.cap.take(len(item["spoken"])):
            print_line(item["message"], "skipped", "daily character cap reached")
            if not self.cap_said:
                self.cap_said = True
                print(f"  Today's cap of {self.cap.cap} characters is reached, so nothing more is sent to Gnani today. "
                      "To raise it, change daily_character_cap in chat_rules.json.", flush=True)
            return
        self.characters += len(item["spoken"])
        try:
            audio = self.client.synthesize(item["spoken"], voice=self.rules["voices"][item["language"]],
                                           language=item["language"], audio_config=AUDIO)
        except TimbreError as err:
            self.failures += 1
            if self.failures >= 3 or re.search(r"returned 40[13]", str(err)):
                raise  # a wrong key, or three messages in a row: stop instead of trying all night
            print_line(item["message"], "failed", str(err)[:120])
            return
        self.failures = 0
        if self.stop_clip.is_set():
            print_line(item["message"], "skipped", "deleted by a moderator")
            return
        seconds = wav_seconds(audio)
        number = self.overlay.play(item["name"], item["text"], audio)
        self.spoken += 1
        print_line(item["message"], item["label"], item["text"], seconds)
        # Wait until the clip has been heard before paying for the next one.
        if self.stop_clip.wait(seconds + CLIP_GAP):
            self.overlay.send({"stop": number})
            print_line(item["message"], "stopped", "deleted by a moderator")


def replay(events: list[dict], overlay: Overlay):
    """The saved chat in real time, starting when the overlay page opens."""
    while not overlay.open_pages():
        time.sleep(0.1)
    start = time.monotonic()
    for event in events:
        time.sleep(max(0.0, start + event["at"] - time.monotonic()))
        yield event


def show(args, rules: dict, events: list[dict], cap: DailyCap, client: TimbreClient) -> None:
    login = None
    if args.live:
        import twitch_live

        login = twitch_live.log_in()
    overlay = Overlay(args.port)
    print(f"Overlay page: {overlay.url}  (put this address in an OBS browser source, or open it in your browser)")
    print("Nothing is sent to Gnani until that page is open. Press Ctrl+C to stop.", flush=True)
    reader = LiveReader(rules, cap, client, overlay)
    try:
        reader.run(twitch_live.read_chat(login) if args.live else replay(events, overlay))
        print("The sample chat is finished.")
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        overlay.close()
        print(f"Spoke {reader.spoken} messages. Characters: {reader.characters}. Used today: {cap.used} of {cap.cap}.")


def check(rules: dict, viewer: str, text: str) -> None:
    try:
        name, said, notes = Cleaner(rules).clean(viewer, text, [])
    except Skip as why:
        print(f"Skipped: {why}")
        return
    language, label = pick_language(said)
    spoken = rules["say"][language].replace("{name}", name).replace("{text}", said)
    print(f"Would say, in {label} with {rules['voices'][language]}'s voice ({len(spoken)} characters):\n  {spoken}")
    if notes:
        print(f"Changed: {', '.join(notes)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("speak", help="speak a saved chat and save the audio files")
    s.add_argument("--out", type=Path, default=HERE / "out", help="where to save the clips and the log")
    w = sub.add_parser("show", help="play a chat through a page that OBS can load")
    w.add_argument("--live", action="store_true", help="read your own Twitch channel's chat instead of the saved one")
    w.add_argument("--port", type=int, default=8089, help="port of the overlay page on this computer")
    for p in (s, w):
        p.add_argument("--chat", type=Path, default=HERE / "sample_chat.json", help="the saved chat")
        p.add_argument("--cap", type=int, help="a daily character cap for this run, instead of the one in the rules file")
    c = sub.add_parser("check", help="show what the filters do to one message, without speaking it")
    c.add_argument("text", help="the message, in quotes")
    c.add_argument("--viewer", default="test_viewer", help="the viewer's name")
    for p in (s, w, c):
        p.add_argument("--rules", type=Path, default=HERE / "chat_rules.json", help="voices, limits and blocked words")
    args = parser.parse_args()

    rules = load_rules(args.rules)
    if args.command == "check":
        return check(rules, args.viewer, args.text)
    if args.cap is not None and args.cap < 1:
        raise ValueError("--cap must be 1 or more.")
    events = [] if args.command == "show" and args.live else load_chat(args.chat)
    client = TimbreClient()
    # A test run starts from 0 and saves no count, so beeps don't use up the real day's cap.
    count_file = None if os.getenv("TIMBRE_DRY_RUN") else HERE / "out/characters_today.json"
    cap = DailyCap(count_file, args.cap or rules["daily_character_cap"])
    (speak if args.command == "speak" else show)(args, rules, events, cap, client)


if __name__ == "__main__":
    run(main)
```

</details>
