# Text to speech MCP server: give Claude or Cursor an Indian voice

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

A small text to speech MCP server in Python, built on Gnani Timbre 3. It lets an AI app such as Claude, Cursor or VS Code speak aloud or save audio in Hindi, English and other Indian languages, with a daily limit you set.

> **Hear the result first:** open [sample.mp3](sample.mp3). It is 20 seconds: the lunch menu of a made-up tiffin service, first in Hindi (Kalpana), then in English (Prakash). Both were made by the server from [sample_requests.json](sample_requests.json).

| | |
|---|---|
| **Time needed** | About 20 minutes the first time |
| **Difficulty** | Intermediate. No coding, but you paste a few lines into your AI app's settings. |
| **Language of the sample** | Hindi and English. See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the sample. To talk to it: an AI app that supports MCP servers on your own computer. |

> **Not tested inside a real AI app yet.** Only test programs have used the server. The steps for each app follow that app's own guide and were not tried by hand.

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
11. [Safety and privacy](#safety-and-privacy)
12. [Next steps](#next-steps)
13. [Common questions](#common-questions)

## What this does, in plain words

An AI app can write, but on its own it usually can't speak Hindi through your speaker or save a Hindi audio file in a folder. **MCP** (Model Context Protocol) is a standard way to give it new abilities. A program that offers such abilities is called an **MCP server**, and each ability is a **tool**.

This server, `gnani-voice`, runs on your own computer. Picture Meera, who runs a made-up tiffin service in Pune. She already uses an AI app to write the day's menu. With this server she can add: *"Save that as a Hindi audio file called menu_hindi."*

**Your AI app gets four tools:**

| Tool | What it does | Uses credits? |
|---|---|---|
| `speak_aloud` | Says something on your computer's speaker, now. Nothing is saved. | Yes |
| `save_speech` | Makes a WAV audio file and tells you where it is. | Yes |
| `list_voices` | Lists the languages, the voices and how much is left today. | No |
| `stop_speaking` | Stops the voice. | No |

The voice comes from **Timbre 3**, Gnani's text-to-speech service (it turns written text into speech). **Credits** are what Gnani takes from your account for the characters it speaks.

**An AI app can make mistakes, so the server checks every request before anything is sent:**

- **It has a daily limit**, 5,000 characters to begin with. All your AI apps share it.
- **It sends wrong requests back with a reason.** If the AI writes Hindi in English letters, the answer tells it to use Hindi script, and it can correct itself.
- **It only saves inside this folder**, in `out/speech`, and never replaces a file.
- **Your key stays in this folder.** You don't paste it into the AI app.

> **Gnani also has an official MCP server,** [gnani-mcp](https://pypi.org/project/gnani-mcp/), with speech to text and more voices. Use that one if you want every feature and nothing to maintain. Use this one if you want limits, or a short program you can read and change.

## Which languages does this work with?

Timbre 3 speaks ten languages, and every voice speaks all of them. The AI app picks the language code. You just say "in Tamil".

| Language | Code | What to expect |
|---|---|---|
| Hindi, English | `hi-IN`, `en-IN` | **Recommended.** Used in the sample and tested. |
| Marathi, Bengali, Gujarati, Punjabi, Tamil, Telugu, Kannada, Malayalam | `mr-IN`, `bn-IN`, `gu-IN`, `pa-IN`, `ta-IN`, `te-IN`, `kn-IN`, `ml-IN` | **Not tested** in this cookbook. |

**Each language must be in its own script.** The server refuses Hindi in English letters (`aaj ka khana`), because the voice would say it wrongly. English words inside a Hindi sentence are fine. Only one Indian language fits in each request.

> **The AI app writes or translates the words, and it can get them wrong.** Ask someone who speaks the language to check anything you send to other people.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [speech_server.py](speech_server.py) | **The program itself:** the server, the sample run and the setup helper. | No |
| [voice_settings.json](voice_settings.json) | **Your settings:** a voice for each language, the speed and the limits. | Only if you want ([how](#change-the-voices-and-limits)) |
| [sample_requests.json](sample_requests.json) | **Six requests an AI app could make.** Two are wrong on purpose. | No |
| [dry_run.py](dry_run.py) | **The tester.** Runs the server against a pretend Gnani service, so nothing is sent ([Step 4](#step-4-do-a-test-run)). | No |
| [check_server.py](check_server.py) | Tests for developers: the rules, the limits and the connection. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [sample.mp3](sample.mp3) | What the result sounds like. | No |
| `out/` | Appears after your first run. Your audio files are in `out/speech`. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder. Put it where it can stay:** your AI app remembers the full address of the folder, so if you move it, do [Step 6](#step-6-connect-your-ai-app) again.

## Before you start (one time only)

You need Python, an API key and a terminal. If you have already done this for another cookbook, check your Python version below and go on to [How to copy the commands](#how-to-copy-the-commands-in-this-guide).

### 1. Python 3.11 or newer

Python is the language this program is written in. Most of the other cookbooks work with 3.10, but this one needs 3.11, because the MCP add-on does.

- **Windows:** download it from [python.org/downloads](https://www.python.org/downloads/). When the installer opens, **tick "Add python.exe to PATH"** at the bottom before you click **Install**.
- **Mac:** download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer.

### 2. A Gnani API key

This is a password that lets the program use Gnani's voices through your account. Sign up at [app.gnani.ai](https://app.gnani.ai) and copy your key. It starts with `vach_`. **Steps 1 to 4 work without a real key**, so you can try the test run first.

### 3. A terminal open in this folder

A **terminal** is a window where you type commands. On Windows it is called **PowerShell**; on a Mac it is called **Terminal**.

- **Windows:** open this folder (`061-text-to-speech-mcp-server`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

**You should see** `Python 3.11` or higher, for example `Python 3.14.0`. If you see an error instead, see [If something goes wrong](#if-something-goes-wrong).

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

This plays the part of an AI app and sends the six sample requests to the server, against a pretend version of Gnani's service. **Nothing is sent to Gnani, and nothing is played.**

**Windows:**

```powershell
python dry_run.py speech_server.py demo --out out/test
```

**Mac:**

```bash
python3 dry_run.py speech_server.py demo --out out/test
```

**You should see** each request and its answer. In this box, `...` stands for parts left out:

```text
The AI app sees 4 tools: speak_aloud, save_speech, list_voices, stop_speaking

AI asks:  list_voices()
Answer:   Language: the voice used when none is given
            hi-IN Hindi: Kalpana
            ...

AI asks:  save_speech(text="नमस्ते! आज के डिब्बे में है दाल तड़का, ...", language="hi-IN", file_name="menu_hindi")
Answer:   Saved ...\out\test\speech\menu_hindi.wav: 9.5 s, Hindi, voice Kalpana. 119 characters used, 4881 left today.
...
AI asks:  save_speech(text="कल का ऑर्डर आज रात नौ बजे तक बता दें।", language="hi-IN", file_name="../reminder")
Refused:  Error executing tool save_speech: '../reminder' can't be used as file_name. ...

AI asks:  speak_aloud(text="Kal ka order aaj raat nau baje tak bata dein.", language="hi-IN")
Refused:  Error executing tool speak_aloud: The Hindi text is in English letters, so the voice would say it wrongly. ...
...
6 requests, 2 refused. The audio is in out\test\speech.
[dry run] 3 request(s), 283 characters
```

**The two refusals are expected.** One request tried to save outside the folder, and one had Hindi in English letters. The audio files in the test folder are only beeps. (On a Mac the folders are shown with `/`.) If the Hindi shows as boxes, only the terminal's font is missing it.

### Step 5: Run the sample for real

**Turn your sound on.** One sentence is played. This uses 283 characters of your Gnani credits.

**Where to type this:** in the same terminal window. Check the line still starts with `(.venv)`.

**Windows:**

```powershell
python speech_server.py demo
```

**Mac:**

```bash
python3 speech_server.py demo
```

**You should see** the same six requests, with the real length of each clip:

```text
...
Answer:   Saved ...\out\speech\menu_hindi.wav: 10.3 s, Hindi, voice Kalpana. 119 characters used, 4881 left today.
...
Answer:   Saved ...\out\speech\menu_english.wav: 9.4 s, English, voice Prakash. 127 characters used, 4754 left today.
...
Answer:   Playing on the user's computer now: 3.5 s, Hindi, voice Kalpana. 37 characters used, 4717 left today.
```

**You should hear** "कल का ऑर्डर आज रात नौ बजे तक बता दें।" ("Please tell us tomorrow's order by nine tonight"). Then open the `out` folder, then `speech`, and double-click the two menu files.

If you run it again, the new files are called `menu_hindi_2.wav` and `menu_english_2.wav`.

### Step 6: Connect your AI app

This command prints the exact lines for your computer. It changes nothing by itself.

**Windows:**

```powershell
python speech_server.py setup
```

**Mac:**

```bash
python3 speech_server.py setup
```

**You should see** three parts, one for each kind of app, and `Your Gnani key was found in .env.` at the end. The first part looks like this, with your own folder in it:

```text
{
  "mcpServers": {
    "gnani-voice": {
      "command": "C:\\Users\\Meera\\Projects\\061-text-to-speech-mcp-server\\.venv\\Scripts\\python.exe",
      "args": [
        "C:\\Users\\Meera\\Projects\\061-text-to-speech-mcp-server\\speech_server.py",
        "serve"
      ]
    }
  }
}
```

The two backslashes are right: that is how this kind of file writes one. **Pick your app:**

> **Want to try the connection without using credits?** Run `python speech_server.py setup --pretend` (Mac: `python3 speech_server.py setup --pretend`) and use those lines instead. Your app then talks to the tester, which never plays anything and only saves beeps. When you want the real voice, run `setup` again without `--pretend` and replace the lines.

#### Add it to Claude Desktop

1. Open the **Claude** menu on your computer, choose **Settings**, then **Developer**, then **Edit Config**. A folder opens with the file `claude_desktop_config` in it (the ending `.json` may be hidden). Right-click it and choose **Open with**, then **Notepad** (Mac: **TextEdit**).
2. **If the file is empty or has only `{}`,** replace everything with the lines from `setup`. **If it has other text,** see [The settings file already has something in it](#the-settings-file-already-has-something-in-it).
3. Save the file. **Quit Claude completely** and open it again. Closing the window isn't enough. **Windows:** right-click the Claude icon near the clock (click the **^** arrow if you don't see it) and choose **Quit**. **Mac:** press **Cmd + Q**.

**You should see** `gnani-voice` when you click the **+** button in the chat box and choose **Connectors**.

#### Add it to Claude Code

Copy the line under `CLAUDE CODE` that starts with `claude mcp add`, paste it into the same terminal (on Windows, PowerShell, not `cmd`) and press **Enter**. If it says that `claude` is not recognized, Claude Code isn't installed on this computer. Then check it with `claude mcp list`. **You should see** `gnani-voice` with `Connected`.

#### Add it to Cursor

Cursor keeps its list in a file called `mcp.json`. These commands open it, and make it first if it isn't there:

**Windows** (choose **Yes** if Notepad asks to create the file):

```powershell
mkdir $HOME\.cursor -Force; notepad $HOME\.cursor\mcp.json
```

**Mac:**

```bash
mkdir -p ~/.cursor && touch ~/.cursor/mcp.json && open -e ~/.cursor/mcp.json
```

If the file is empty, paste the lines from `setup`. If it has other text, see [The settings file already has something in it](#the-settings-file-already-has-something-in-it). Save it and check **Settings > MCP** in Cursor.

#### Add it to VS Code

You need GitHub Copilot in VS Code. Press **Ctrl + Shift + P** (Mac: **Cmd + Shift + P**), run **MCP: Add Server**, and choose **Command (stdio)**. Paste the line under `VS CODE` as the command, and give `gnani-voice` as the name.

#### Another app

Any app that can start an MCP server on your own computer should work. It is often called a **local** or **stdio** server. Give it the `command` and the `args` from the first part. An app that only accepts a web address can't use this server.

#### The settings file already has something in it

Keep what is there. If it already has `"mcpServers"`, add only the `"gnani-voice"` part inside it: from `"gnani-voice": {` to the first `}` after the `]`. Put a comma between two servers. In this example, `...` stands for text you already have or copy from `setup`:

```json
{
  "mcpServers": {
    "another-server": { "command": "..." },
    "gnani-voice": { "command": "...", "args": ["...", "serve"] }
  }
}
```

If it has other settings but no `"mcpServers"`, add the `"mcpServers": { ... }` part next to them, also with a comma. **A missing comma is the most common mistake.** Keep a copy of the file before you change it.

### Step 7: Ask for something

Type to your AI app as usual. Start with one that uses no credits:

> Which voices does gnani-voice have?

Then try:

> Say "नमस्ते, आपका खाना तैयार है" out loud with gnani-voice.

> Write a two-line lunch menu in Hindi, show it to me, and save it as audio called menu_monday.

**The app asks before it uses a tool.** Read the words it wants to send, then allow it. The voice keeps playing while the app goes on writing. To stop it, say *"stop speaking"*.

## Make it your own

### Change the voices and limits

Open [voice_settings.json](voice_settings.json) in any text editor. After a change, **quit and reopen your AI app**, because it reads the settings when it starts the server.

| Setting | In the file | What it means |
|---|---|---|
| `voices` | `"hi-IN": "Kalpana"`, and so on | The voice for each language when you don't ask for one |
| `speed` | `1.0` | `0.8`, `1.0` or `1.2` |
| `max_characters_per_request` | `600` | The longest text in one request, up to 2,048. In Hindi, 600 characters is roughly 50 seconds. |
| `daily_character_cap` | `5000` | The most characters in one day, for all your AI apps together |

**A request that would pass the daily limit is not sent.** The count starts again at midnight and is kept in `out/used_today.json`. A request that fails still counts. If Gnani is busy, the same request is sent up to four times but counted once, so treat the limit as a guard, not as your bill. It covers this server only, not other programs that use your key.

**One Timbre 3 request takes up to 2,048 characters.** This server stops at 600 unless you raise `max_characters_per_request`.

### The 13 voices

The cookbooks use 13 of Timbre 3's 34 voices. You can say *"use Prakash's voice"* in the chat, or change the settings file. Write the name exactly as shown there, with a capital first letter.

| Voice | | Voice | |
|---|---|---|---|
| Avinash | male | Chetana | female |
| Shivani | female | Vasudha | female |
| Lakshmi | female | Harshad | male |
| Kalpana | female | Riyaa | female |
| Shubham | male | Tarika | female |
| Prakash | male | Devansh | male |
| Yashraj | male | | |

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai).

### Add feelings with audio tags

Ask for it in words: *"say it excitedly"* or *"pause before the price"*. The app can then put a tag in the text, like `<pauses>` in the sample. **Only these 13 Timbre 3 audio tags work:** `<clears throat>`, `<coughs>`, `<excited>`, `<exhales>`, `<giggle>`, `<laugh>`, `<pauses>`, `<shouting>`, `<sigh>`, `<slow>`, `<sniffles>`, `<whispers>`, `<yawns>`. A request with another tag is refused. Tags count as characters.

### Try your own requests without an AI app

Copy [sample_requests.json](sample_requests.json) to `my_requests.json` and change the words. Then test it without using credits:

**Windows:**

```powershell
python dry_run.py speech_server.py demo --requests my_requests.json --out out/my_test
```

**Mac:**

```bash
python3 dry_run.py speech_server.py demo --requests my_requests.json --out out/my_test
```

### Remove it from your AI app

Delete the `gnani-voice` part from the app's settings file and reopen the app. In Claude Code, run `claude mcp remove gnani-voice --scope user`.

## If something goes wrong

**In the terminal:**

| You see | What it means | How to fix it |
|---|---|---|
| `running scripts is disabled on this system` (Windows) | Windows blocks the activate command by default. | Run Option A or Option B from [Step 1b](#step-1-make-a-private-python-space), then run `.venv\Scripts\activate` again. If it is still blocked, your company may control this setting: type `cmd`, press **Enter**, and run `.venv\Scripts\activate` there. |
| `python is not recognized` or the Microsoft Store opens (Windows) | Python isn't installed, or "Add python.exe to PATH" wasn't ticked. | Run the Python installer again, choose **Modify**, and tick **Add Python to environment variables**. Then close and reopen the terminal. |
| `command not found: python` (Mac) | A Mac calls it `python3`. | Use the **Mac** boxes in this guide, which all say `python3`. |
| `No matching distribution found for mcp~=2.4.1` | Your Python is older than 3.11. | Install a newer one from [python.org](https://www.python.org/downloads/), delete the `.venv` folder and start again at [Step 1](#step-1-make-a-private-python-space). |
| `No module named 'mcp'`, `'pydantic'`, `'dotenv'` or `'requests'` | The add-ons aren't installed, or `(.venv)` isn't active. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| `Error: Set GNANI_API_KEY in your environment or in a .env file.` | The program can't find your key. | Check there is a file named exactly `.env` (not `.env.txt`) in this folder, with your key in it. See [Step 3](#step-3-add-your-api-key). |
| `Error: GNANI_API_KEY should start with vach_ ...` | The key was pasted with extra characters. | Open `.env` and make sure the line is `GNANI_API_KEY=vach_...` with no quotes or spaces. |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |
| `Not ready yet: ...` at the end of `setup` | The key is missing or wrong. | Do [Step 3](#step-3-add-your-api-key) again. The lines above it are still right. |
| `This command is for your AI app, which starts it by itself. ...` | You ran `serve` yourself. It waits for an app. | Press **Ctrl + C** and run `setup`. |
| `Error: ... is not a voice this cookbook uses. ...` | A voice in `voice_settings.json` is misspelled. | Use a name from [the list](#the-13-voices), exactly as written. |
| `Error: "speed" in voice_settings.json must be one of: ...`, `... must be a whole number from ...`, `... needs a "..." setting.`, `... is not a setting. ...` or `... must start with { and end with }.` | A setting has a wrong value or name, or a bracket is missing. | Compare it with [this table](#change-the-voices-and-limits). |
| `Error: "voices" in voice_settings.json needs one line for each of: ...` | A language was deleted or added. | Keep all ten languages, even if you use one. |
| `Error: Expecting ',' delimiter: line 5 column 5` | A comma or quote is missing in a `.json` file. | Look at that line and the one above it. |
| `Error: Request 2 in my_requests.json needs a "tool" name in quotes and ...` or `... needs a "requests" list with at least one request.` | A request isn't written like the sample. | Compare it with [sample_requests.json](sample_requests.json). |
| `Error: File not found: ...` | The file name is wrong. | Check the spelling, and that you are in this folder. |

**In your AI app:**

| You see | What it means | How to fix it |
|---|---|---|
| `gnani-voice` isn't there, or it failed to start | The app didn't reopen, the settings file has a mistake, or this folder was moved. | Quit the app completely and open it again. Then run `setup` again and compare. A wrong value in `voice_settings.json` also stops it: run `python speech_server.py setup` and read the last line. |
| The app answers without using the voice | It didn't pick the tool. | Name it: *"use gnani-voice to say ..."*. |
| `Set GNANI_API_KEY ...` as an answer | The server runs, but there is no key in `.env`. | Do [Step 3](#step-3-add-your-api-key). Then reopen the app. |
| `Timbre API returned 401` or `403` | The key is wrong or has expired. | Copy a fresh key from [app.gnani.ai](https://app.gnani.ai) into `.env`, and reopen the app. |
| `This needs 300 characters and 120 of today's 5000 are left. ...` | The daily limit is reached. | Wait until tomorrow, or raise `daily_character_cap` and reopen the app. |
| `The text is 900 characters and one request takes up to 600. ...` | The text is too long. | Ask for a shorter text, or raise `max_characters_per_request`. |
| `The Hindi text is in English letters ...`, `The text has Tamil letters ...`, `These letters can't be read aloud: ...` | The words and the language don't match. | Usually nothing: the app corrects it and tries again. |
| `The text has a web address. ...`, `The text has a code block. ...`, `Unknown audio tag(s): ...` or `There are no words to say in the text.` | That can't be spoken. | Usually nothing. If the app gives up, ask it to use plain sentences. |
| `'Priya' is not a voice here. ...` | The voice name is wrong. | Usually nothing. Or name one from [the list](#the-13-voices). |
| `... can't be used as file_name. ...` | The name has a folder, or letters other than English ones. | Ask for a simple name, like `menu_monday`. |
| `Today's character count can't be read. ...` | `used_today.json` is damaged, so nothing is sent. | Delete that file. The count starts again from 0. |
| `This computer has no program to play sound. ...` | Only on Linux: no sound player was found. | Install PipeWire, PulseAudio or ALSA tools, or save files instead. |
| `Sound is switched off here. ...` | The server was started with `--no-play`. | Take `--no-play` out of the app's settings file, or save files instead. |
| `Another copy of this server is busy. ...` or `The computer could not read or save a file: ...` | Another program is using the files in `out`, or the disk is full. | Wait a minute and ask again. |
| It says it is playing, but you hear nothing | The sound is off, or goes to another device. | Check the volume and the output device. Then try `save_speech` and play the file. |
| `The API returned 429 on all 4 tries ...` or `Could not reach the Timbre API: ...` | Too many requests in a short time, or no internet. | Wait a minute and ask again. |

Claude Desktop keeps what the server prints in a file called `mcp-server-gnani-voice.log`. On a Mac it is in `~/Library/Logs/Claude`. On Windows, look in `%APPDATA%\Claude\logs` or `%LOCALAPPDATA%\Claude\logs`.

## How it works, in one picture

```mermaid
flowchart LR
  A[You ask<br/>your AI app] --> B[The app picks a tool<br/>and asks you]
  B --> C[speech_server.py<br/>checks the request]
  C -->|wrong| B
  C -->|fine| D[Count it against<br/>today's limit]
  D --> E[Timbre 3 makes<br/>the audio]
  E --> F[Speaker, or a file<br/>in out/speech]
```

Reading it left to right:

1. **You ask your AI app** in your own words.
2. **The app picks a tool** and shows you what it wants to send.
3. **speech_server.py checks the request.** A wrong one goes back with the reason, so the app can correct it.
4. **Count it against today's limit** happens before anything is sent.
5. **Timbre 3 makes the audio.**
6. **Speaker, or a file.** Your app gets one line back with the length, the voice and what is left today, not the audio itself.

## For developers: how the code works

This text to speech MCP server is all in [speech_server.py](speech_server.py). It uses the official Python SDK, [mcp](https://pypi.org/project/mcp/) 2.x, over stdio. **In version 2, `FastMCP` is called `MCPServer`**, so examples written for version 1 need small changes.

| Part of the file | What it does |
|---|---|
| `timbre-client` block (top) | A small client for the Timbre 3 REST API, shared by every cookbook. If you change it, change it in the other cookbooks too. |
| `clean()`, `check_letters()`, `check_text()`, `check_file_name()` | Validate a request. Every error message is written for the model that reads it. |
| `DailyCap`, `one_at_a_time()` | Characters per day in a JSON file, behind a lock file, shared by all copies of the server |
| `AUDIO` (below the client block) | The audio format: 24 kHz WAV. `sample_rate` can also be 48000, 16000 or 8000. |
| `Player` | A background queue for the speaker, with a stop |
| `Speech` | What the tools do. It knows nothing about MCP. |
| `build_server()` | The MCP side: names, descriptions, types and annotations |
| `demo()` | Connects the SDK's own `Client` to the server inside one process |
| [dry_run.py](dry_run.py) (separate file) | Swaps `requests.post` for a fake that returns a beep of 0.08 s per character, then runs the server unchanged |

### A tool is a function with a good description

```python
@server.tool(annotations=adds, structured_output=False)
async def save_speech(text: Text, language: Lang, file_name: FileName, voice: Voice = None) -> str:
    """Make a WAV audio file of the text on the user's computer. The answer says where it is. Nothing is played."""
    return await make(text, language, voice, file_name)
```

The SDK builds the JSON Schema from the types. `Lang` is a `Literal`, so the model gets a fixed list of codes. `Text` carries the description "Write each language in its own script". **To add a tool,** write a method on `Speech` and a function like this one next to the others. Characters are counted after `check_text()` has cleaned the text, so use that for any estimate.

The annotations (`read_only_hint` and so on) are hints for the app. Some apps use them to decide when to ask the user. They protect nothing by themselves, which is why the limits are in the code.

### Errors the model can act on

`answer()` runs the work in a thread and turns a `ValueError` into a `ToolError`. The SDK sends it as a normal result with `isError` set, and the model reads the text. So each message says what to do next: "Set language to ta-IN", or "Don't try again today". An unexpected exception would only say that something failed.

### Keep the normal output clean

With stdio, the server's normal output carries the messages. One stray `print()` can break the connection. The shared client prints its "Retrying" lines to the error output, `dry_run.py` does the same with its last line, and the sound player gets no input or output of its own:

```python
process = subprocess.Popen([*self.command(), str(path)], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
```

### Don't wait for the voice

`speak_aloud` answers as soon as the clip is ready, and `Player` plays it from its own thread. A long clip then can't run into the app's time limit for a tool. `stop()` raises a round number, so clips that were waiting are skipped and later ones still play. The voice also stops when the app closes the server.

### The limit

Characters are counted before the request and are not given back if it fails, because the server can't know whether Gnani made the audio. Each AI app starts its own copy of the server, so `one_at_a_time()` locks a file while the count is read and written (`msvcrt` on Windows, `fcntl` elsewhere).

Clips are made one at a time, behind `turn`, an async lock. A request that the app cancels while it waits there is never sent or counted.

### Check it

This sends nothing. It tests the rules, two copies sharing one limit, and cancelled requests. Then it starts the server as a separate program and connects to it twice: with the SDK's client, and as plain JSON lines with MCP version 2025-06-18.

**Windows:**

```powershell
python check_server.py
```

**Mac:**

```bash
python3 check_server.py
```

**You should see** `All checks passed.` on the last line.

### Commands and options

| Command | What it does |
|---|---|
| `demo` | Sends `--requests` (default `sample_requests.json`) to the server and saves the talk in `out/demo_log.json` |
| `setup` | Prints the settings for your AI app. `--pretend` prints them for the tester. |
| `serve` | Runs the server over stdio. Your AI app starts it. |

| Option | Default | Meaning |
|---|---|---|
| `--settings` | `voice_settings.json` | Voices and limits. All three commands take it. |
| `--out` | `out` | Where audio, today's count and logs are kept. All three commands take it. |
| `--no-play` | off | `demo` and `serve` only: refuse `speak_aloud`, so nothing is ever played |

Give `--settings` or `--out` to `setup`, and it adds them to the lines it prints. Defaults are found next to the script, because an AI app starts the server from a folder of its own.

## Safety and privacy

- **The text goes to two places:** to the company behind your AI app, and to Gnani. Don't ask it to speak passwords, OTPs or other people's private details.
- **Read before you allow.** A web page or file that your AI app reads can contain hidden instructions. If the app wants to speak or save something you didn't ask for, say no.
- **Don't choose "always allow" for `speak_aloud`** in an office or a shared room. Anyone nearby hears it.
- **What stays on your computer.** `speak_aloud` uses a temporary file and deletes it after playing. `save_speech` files stay until you delete them. The sample run saves its requests in `demo_log.json`, and the tester saves the text in `dry_run_requests.json`.
- **Say that the voice is made by a computer** when you share the audio. Kalpana and Prakash are Timbre 3 voices, not real people.
- **It is for one person on one computer.** It has no sign-in, so don't put it on the internet as it is.

> **Last tested:** 31 Dec 2026 with `timbre-v3.0`, mcp 2.4.1, Python 3.14 on Windows. The two menu clips and the short sentence were made with the real Gnani service. **Not tested:** the real AI apps, how it sounds on a speaker, Mac, Linux, and languages other than Hindi and English. The Hindi was not reviewed by a native speaker.

## Next steps

Other Gnani cookbooks that go well with this one:

- **[Python SDK in 30 seconds](../071-python-sdk-quickstart)**, to call Gnani's services from your own Python code without an AI app
- **[Deploy a voice agent on the web](../100-deploy-voice-agent)**, for something other people can use, with sign-in codes and limits
- **[n8n speech to text](../069-n8n-voice-notes)**, to turn voice notes into text without writing code

## Common questions

- **What is a text to speech MCP server?** A small program that gives an AI app a tool for speaking. You ask in normal words, the app sends the text to the server, and the server makes the audio.
- **Can Claude speak Hindi with this?** It is built for that, but it has not been tried inside a real AI app yet. Connect Claude Desktop or Claude Code in [Step 6](#step-6-connect-your-ai-app) and ask for something in Hindi. The voice is Gnani Timbre 3, not Claude's.
- **Do I need to know how to code?** No. You run a few commands and paste a few lines into your AI app's settings.
- **Does it work with ChatGPT?** Only if your ChatGPT app can start a server on your own computer. This server has no web address.
- **Does it need the internet?** Yes, for each new clip. Saved files play without it.
- **Can it listen to me too?** No, it only speaks. Gnani's official [gnani-mcp](https://pypi.org/project/gnani-mcp/) also turns speech into text.
- **Can I get MP3 instead of WAV?** Not from this server. Most programs open WAV files. The audio format is the `AUDIO` line in `speech_server.py`, and `save()` sets the file ending.

<details>
<summary><strong>Full script</strong> (the whole of speech_server.py, for reading on the web)</summary>

```python speech_server.py
"""A text to speech MCP server: it lets an AI app such as Claude or Cursor speak with a Gnani voice (Timbre 3).

See what an AI app asks and what the server answers, without an AI app:
    python3 speech_server.py demo
Print the settings to paste into your AI app:
    python3 speech_server.py setup
The AI app starts the server by itself, with this command:
    python3 speech_server.py serve
"""

from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
import queue
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import wave
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field  # installed together with mcp

# Default files live next to this script, so it works from any folder. An AI app starts it from a folder of its own.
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

AUDIO = AudioConfig(sample_rate=24000)  # clear speech, and half the file size of 48 kHz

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
TAG_RE = re.compile(r"<(/?[A-Za-z](?:[^<>\n]{0,38}[^<>\s])?)>")  # not "5 < 10 and 12 > 3"

LANGUAGES = {  # code: (name, the script its letters belong to, as Unicode names it)
    "hi-IN": ("Hindi", "DEVANAGARI"),
    "en-IN": ("English", "LATIN"),
    "bn-IN": ("Bengali", "BENGALI"),
    "gu-IN": ("Gujarati", "GUJARATI"),
    "kn-IN": ("Kannada", "KANNADA"),
    "ml-IN": ("Malayalam", "MALAYALAM"),
    "mr-IN": ("Marathi", "DEVANAGARI"),
    "pa-IN": ("Punjabi", "GURMUKHI"),
    "ta-IN": ("Tamil", "TAMIL"),
    "te-IN": ("Telugu", "TELUGU"),
}
Language = Literal["hi-IN", "en-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "pa-IN", "ta-IN", "te-IN"]
MALE = {"Avinash", "Shubham", "Prakash", "Devansh", "Yashraj", "Harshad"}
MAX_REQUEST = 2048  # the most characters Timbre 3 takes in one request
MAX_RAW = 10_000  # longer text is refused before it is even cleaned
LINK_RE = re.compile(r"https?://\S+|\bwww\.\w\S*", re.I)
FILE_NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,59}")
RESERVED = {"con", "prn", "aux", "nul", *(f"{p}{n}" for p in ("com", "lpt") for n in range(1, 10))}  # Windows keeps these


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
def load_settings(path: Path) -> dict:
    settings = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(settings, dict):
        raise ValueError(f"{path.name} must start with {{ and end with }}.")
    known = {"voices", "speed", "max_characters_per_request", "daily_character_cap"}
    for key in known - settings.keys():
        raise ValueError(f"{path.name} needs a \"{key}\" setting.")
    for key in settings.keys() - known:
        raise ValueError(f"\"{key}\" in {path.name} is not a setting. Use: {', '.join(sorted(known))}.")
    if not isinstance(settings["voices"], dict) or settings["voices"].keys() != LANGUAGES.keys():
        raise ValueError(f"\"voices\" in {path.name} needs one line for each of: {', '.join(LANGUAGES)}.")
    for language, voice in settings["voices"].items():
        if voice not in VOICES:
            raise ValueError(f"'{voice}' ({language} in {path.name}) is not a voice this cookbook uses. "
                             f"Choose one of: {', '.join(VOICES)}.")
    if isinstance(settings["speed"], bool) or settings["speed"] not in SPEEDS:
        raise ValueError(f"\"speed\" in {path.name} must be one of: {', '.join(map(str, SPEEDS))}.")
    for key, high in (("max_characters_per_request", MAX_REQUEST), ("daily_character_cap", 1_000_000)):
        value = settings[key]
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= high:
            raise ValueError(f"\"{key}\" in {path.name} must be a whole number from 1 to {high}.")
    return settings


# ---------------------------------------------------------------------------
# Checks. Each message is read by the AI, which can then correct its request, so it says what to do next.
# ---------------------------------------------------------------------------
def clean(text: str) -> str:
    """Drop what an AI writes for the eye: bold marks, headings, bullets, emoji and line breaks."""
    if "```" in text:
        raise ValueError("The text has a code block. Code can't be read aloud. Say in words what it does.")
    text = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    text = text.replace("℃", "°C").replace("℉", "°F").replace("\ufe0f", "")
    text = re.sub(r"\[([^\[\]\n]{1,300})\]\([^()\s]{1,2000}\)", r"\1", text)  # [words](link) -> words
    if LINK_RE.search(text):
        raise ValueError("The text has a web address. Leave it out, or say in words what it is.")
    text = re.sub(r"^[ ]*(?:#{1,6}|[-*•])[ ]+", "", text, flags=re.M)
    # Only marks in pairs around words go, so 2**10, 5*3 and snake_case stay as they are.
    text = re.sub(r"(?<![\w*])\*\*(?=[^\s*])([^*\n]{1,300})\*\*", r"\1", text)
    text = re.sub(r"(?<![\w*])\*(?=[^\s*])([^*\n]{1,300})\*(?!\w)", r"\1", text)
    text = re.sub(r"(?<!\w)_(?=[^\s_])([^_\n]{1,300})_(?!\w)", r"\1", text)
    # Emoji go. The joiners \u200c and \u200d stay, because they change how Indian scripts are read.
    text = "".join(c for c in text if c in "\n\u200c\u200d°^"
                   or unicodedata.category(c) not in ("So", "Sk", "Cc", "Cf", "Co", "Cn"))
    stop = "।" if re.search(r"[\u0900-\u097F]", text) else "."
    lines = [line for line in (" ".join(part.split()) for part in text.split("\n")) if line]
    # A line break can't be heard, so a line without an end mark gets one. "Dal" and "Rice" don't run together.
    return " ".join([*(line if line[-1] in ".!?।:,;>" else line + stop for line in lines[:-1]), *lines[-1:]])


def check_letters(text: str, language: str) -> None:
    """The voice reads the script it's told to expect, so the letters must match the language code."""
    name, script = LANGUAGES[language]
    letters = {c for c in TAG_RE.sub("", text) if c.isalpha() and c not in "µªº" and unicodedata.category(c) != "Lm"}
    found = {unicodedata.name(c, "?").split()[0] for c in letters}
    if not found and not any(c.isdigit() for c in text):
        raise ValueError("There are no words to say in the text.")
    others = found - {script, "LATIN"}  # English words inside a Hindi sentence are fine
    if others:
        fits = [code for code, (_, s) in LANGUAGES.items() if s in others]
        if not fits:
            raise ValueError(f"These letters can't be read aloud: {', '.join(sorted(others)).title()}. "
                             f"The languages are {', '.join(n for n, _ in LANGUAGES.values())}.")
        raise ValueError(f"The text has {', '.join(sorted(others)).title()} letters, but language is {language} ({name}). "
                         f"Set language to {' or '.join(fits)}, with one language in each request.")
    if found and script not in found:
        raise ValueError(f"The {name} text is in English letters, so the voice would say it wrongly. "
                         f"Write it in {script.title()} script and send it again.")


def check_text(text: str, language: str, settings: dict) -> str:
    limit = settings["max_characters_per_request"]
    if len(text) <= MAX_RAW:
        text = clean(text)
    if len(text) > limit:
        raise ValueError(f"The text is {len(text)} characters and one request takes up to {limit}. "
                         "Shorten it, or ask the user before you send it in parts.")
    unknown = sorted({t for t in TAG_RE.findall(text) if t not in ALLOWED_TAGS})
    if unknown:
        raise ValueError(f"Unknown audio tag(s): {', '.join(unknown)}. "
                         f"Use only: {', '.join(f'<{t}>' for t in sorted(ALLOWED_TAGS))}.")
    check_letters(text, language)
    return text


def check_file_name(name: str) -> str:
    """Only a plain name, so a request can never write outside the speech folder."""
    name = name.strip().removesuffix(".wav").strip()
    if not FILE_NAME_RE.fullmatch(name) or name.lower() in RESERVED:
        raise ValueError(f"'{name[:60]}' can't be used as file_name. Give a short name in English letters, numbers, "
                         "- and _, with no folder, for example menu_hindi.")
    return name


@contextmanager
def one_at_a_time(path: Path, seconds: float = 10):
    """Hold a lock file. Each AI app starts its own copy of this server, and they must not read the count together."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+b") as file:
        if sys.platform == "win32":
            import msvcrt

            def lock(kind: int) -> None:
                file.seek(0)
                msvcrt.locking(file.fileno(), kind, 1)

            take, release = lambda: lock(msvcrt.LK_NBLCK), lambda: lock(msvcrt.LK_UNLCK)
        else:
            import fcntl

            take, release = lambda: fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB), lambda: fcntl.flock(file, fcntl.LOCK_UN)
        end = time.monotonic() + seconds
        while True:
            try:
                take()
                break
            except OSError:
                if time.monotonic() > end:
                    raise ValueError("Another copy of this server is busy. Try again in a minute.") from None
                time.sleep(0.02)
        try:
            yield
        finally:
            release()


class DailyCap:
    """Counts characters per day in a file, so every AI app that starts this server shares one limit."""

    def __init__(self, path: Path, cap: int):
        self.path, self.cap, self.lock = path, cap, path.with_suffix(".lock")

    def used(self) -> int:
        with one_at_a_time(self.lock):
            return self._read()

    def _read(self) -> int:
        if not self.path.exists():
            return 0
        try:
            saved = json.loads(self.path.read_text(encoding="utf-8"))
            return int(saved["characters"]) if saved["day"] == str(dt.date.today()) else 0
        except (ValueError, KeyError, TypeError):
            raise ValueError(f"Today's character count can't be read. The user can delete {self.path} "
                             "to start today's count again from 0.") from None

    def take(self, characters: int) -> int:
        """Count the characters before the request is sent, and return how many are left today."""
        with one_at_a_time(self.lock):
            used = self._read()
            if used + characters > self.cap:
                raise ValueError(f"This needs {characters} characters and {max(0, self.cap - used)} of today's {self.cap} are left. "
                                 "Don't try again today. Tell the user: the limit is daily_character_cap in voice_settings.json.")
            new = self.path.with_suffix(".tmp")
            new.write_text(json.dumps({"day": str(dt.date.today()), "characters": used + characters}) + "\n", encoding="utf-8")
            os.replace(new, self.path)
        return self.cap - used - characters


# ---------------------------------------------------------------------------
# The speaker of this computer
# ---------------------------------------------------------------------------
class Player:
    """Plays clips one after another in the background, so the AI app doesn't wait for the voice to finish."""

    def __init__(self, silent: bool = False) -> None:
        self.silent = silent  # a free test takes every step except the sound
        self.clips: queue.Queue[tuple[int, bytes]] = queue.Queue()
        self.round = 0  # goes up at every stop, so clips from before the stop are skipped
        self.stopped = threading.Event()
        threading.Thread(target=self._run, daemon=True).start()

    @staticmethod
    def command() -> list[str] | None:
        """The program that plays a WAV on a Mac or Linux. Windows has one built into Python."""
        names = ["afplay"] if sys.platform == "darwin" else ["pw-play", "paplay", "aplay"]
        return next(([found] for n in names if (found := shutil.which(n))), None)

    def check(self) -> None:
        if not self.silent and sys.platform != "win32" and not self.command():
            raise ValueError("This computer has no program to play sound. Use save_speech instead.")

    def play(self, audio: bytes, number: int) -> bool:
        """number is the round when the user asked. If they said stop while the clip was being made, it isn't played."""
        self.clips.put((number, audio))
        return number == self.round

    def stop(self) -> None:
        self.round += 1
        self.stopped.set()

    def wait(self) -> None:
        self.clips.join()

    def _run(self) -> None:
        while True:
            number, audio = self.clips.get()
            try:
                self.stopped.clear()
                if number == self.round and not self.silent:
                    self._play(audio)
            except Exception as err:  # one clip that can't be played must not end the voice for good
                print(f"Could not play the sound: {err}", file=sys.stderr)
            finally:
                self.clips.task_done()

    def _play(self, audio: bytes) -> None:
        with tempfile.TemporaryDirectory() as folder:  # spoken text is not kept
            path = Path(folder) / "speech.wav"
            path.write_bytes(audio)
            if sys.platform == "win32":
                import winsound

                winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
                self.stopped.wait(wav_seconds(audio) + 0.3)
                winsound.PlaySound(None, 0)  # stops it and lets go of the file
                return
            # The server's own input and output carry messages to the AI app, so the player must not touch them.
            process = subprocess.Popen([*self.command(), str(path)], stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            while process.poll() is None and not self.stopped.wait(0.1):
                pass
            process.terminate()
            process.wait()


def wav_seconds(data: bytes) -> float:
    with wave.open(io.BytesIO(data)) as w:
        return w.getnframes() / w.getframerate()


# ---------------------------------------------------------------------------
# The tools
# ---------------------------------------------------------------------------
class Speech:
    """What the tools do, without anything about MCP."""

    def __init__(self, settings: dict, out: Path, player: Player | None):
        self.settings, self.out, self.player = settings, out, player
        test = "_test" if os.getenv("TIMBRE_DRY_RUN") else ""  # a free test doesn't use up the real limit
        self.cap = DailyCap(out / f"used_today{test}.json", settings["daily_character_cap"])

    def make(self, text: str, language: str, voice: str | None, save_as: str | None, number: int = 0) -> str:
        """Speak the text, or save it if there is a name. number: see Player.play()."""
        voice = voice or self.settings["voices"][language]
        if voice not in VOICES:
            raise ValueError(f"'{voice}' is not a voice here. Choose one of: {', '.join(VOICES)}. "
                             "Or leave voice out to use the user's own choice.")
        text = check_text(text, language, self.settings)
        name = check_file_name(save_as) if save_as is not None else None
        if name is None:
            if not self.player:
                raise ValueError("Sound is switched off here. Use save_speech instead.")
            self.player.check()
        client = TimbreClient()  # stops here if there's no key, before anything is counted
        left = self.cap.take(len(text))
        audio = client.synthesize(text, voice=voice, language=language, speed=self.settings["speed"], audio_config=AUDIO)
        facts = (f"{wav_seconds(audio):.1f} s, {LANGUAGES[language][0]}, voice {voice}. "
                 f"{len(text)} characters used, {left} left today.")
        if name is not None:
            return f"Saved {self.save(name, audio)}: {facts}"
        if self.player.play(audio, number):
            return f"Playing on the user's computer now: {facts}"
        return f"Not played, because the voice was stopped while it was being made: {facts}"

    def save(self, name: str, audio: bytes) -> Path:
        """Never replace a file: menu.wav, then menu_2.wav."""
        folder = self.out / "speech"
        folder.mkdir(parents=True, exist_ok=True)
        path, number = folder / f"{name}.wav", 2
        while True:
            try:
                with open(path, "xb") as file:  # x: fails if the file exists, even if another copy made it just now
                    file.write(audio)
                return path
            except FileExistsError:
                path, number = folder / f"{name}_{number}.wav", number + 1

    def voices(self) -> str:
        lines = ["Language: the voice used when none is given"]
        lines += [f"  {code} {name}: {self.settings['voices'][code]}" for code, (name, _) in LANGUAGES.items()]
        lines += ["Any voice can speak any language.",
                  "Female voices: " + ", ".join(v for v in VOICES if v not in MALE),
                  "Male voices: " + ", ".join(v for v in VOICES if v in MALE),
                  "Audio tags: " + ", ".join(f"<{t}>" for t in sorted(ALLOWED_TAGS)),
                  f"One request: up to {self.settings['max_characters_per_request']} characters. "
                  f"Left today: {max(0, self.cap.cap - self.cap.used())} of {self.cap.cap}."]
        return "\n".join(lines)


# What the AI is told about each thing it fills in
Text = Annotated[str, Field(description="The exact words to say, as plain sentences. No markdown, links or emoji. Write each "
                                        "language in its own script: Hindi as नमस्ते, not namaste.")]
Lang = Annotated[Language, Field(description="The language the text is written in.")]
Voice = Annotated[str | None, Field(description="Leave out unless the user asks for a certain voice. See list_voices.")]
FileName = Annotated[str, Field(description="A short name in English letters, with no folder, like menu_hindi.")]


def build_server(speech: Speech):
    """The MCP side: names, descriptions and types. The AI reads these to decide which tool to use, and how."""
    import anyio
    from mcp.server.mcpserver import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
    from mcp.types import ToolAnnotations

    server = MCPServer(
        "gnani-voice",
        instructions="Speaks text with Gnani's Indian voices. Each request costs the user money, so speak only when the "
                     "user asks to hear or save something, and keep it short.",
        log_level="WARNING",
    )
    adds = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=True)

    turn = anyio.Lock()  # one clip at a time. A request the app cancels while it waits here is never sent.

    async def answer(work, *args) -> str:
        """A problem goes back to the AI as a tool error, in words it can act on. The server keeps running."""
        try:
            return await anyio.to_thread.run_sync(work, *args)
        except (ValueError, TimbreError) as err:
            raise ToolError(str(err)) from None
        except OSError as err:
            raise ToolError(f"The computer could not read or save a file: {err.strerror or err}.") from None

    async def make(*args) -> str:
        async with turn:
            return await answer(speech.make, *args)

    @server.tool(annotations=adds, structured_output=False)
    async def speak_aloud(text: Text, language: Lang, voice: Voice = None) -> str:
        """Say something out loud on the user's computer, now. Nothing is saved."""
        return await make(text, language, voice, None, speech.player.round if speech.player else 0)

    @server.tool(annotations=adds, structured_output=False)
    async def save_speech(text: Text, language: Lang, file_name: FileName, voice: Voice = None) -> str:
        """Make a WAV audio file of the text on the user's computer. The answer says where it is. Nothing is played."""
        return await make(text, language, voice, file_name)

    @server.tool(annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False), structured_output=False)
    async def list_voices() -> str:
        """List the languages, voices and audio tags, and how many characters are left today. Free."""
        return await answer(speech.voices)

    @server.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=True,
                                             open_world_hint=False), structured_output=False)
    async def stop_speaking() -> str:
        """Stop the voice that is playing, and anything waiting to play. Free."""
        if speech.player:
            speech.player.stop()
        return "Stopped."

    return server


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def serve(speech: Speech) -> None:
    if sys.stdin.isatty():
        print("This command is for your AI app, which starts it by itself. Press Ctrl+C to leave, "
              "then run the setup command to connect your app.", file=sys.stderr)
    try:
        build_server(speech).run("stdio")
    finally:
        if speech.player:
            speech.player.stop()
            speech.player.wait()  # so the temporary file is deleted


def load_requests(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    requests = data.get("requests") if isinstance(data, dict) else None
    if not isinstance(requests, list) or not requests:
        raise ValueError(f"{path.name} needs a \"requests\" list with at least one request.")
    for number, request in enumerate(requests, 1):
        if not isinstance(request, dict) or not isinstance(request.get("tool"), str) or not isinstance(request.get("arguments"), dict):
            raise ValueError(f"Request {number} in {path.name} needs a \"tool\" name in quotes and \"arguments\" inside {{ }}.")
    return requests


async def demo(speech: Speech, requests: list[dict]) -> list[dict]:
    """Play the part of the AI app: same messages, same answers, but inside this program."""
    from mcp import Client

    log = []
    async with Client(build_server(speech)) as app:
        tools = [tool.name for tool in (await app.list_tools()).tools]
        print(f"The AI app sees {len(tools)} tools: {', '.join(tools)}\n")
        for request in requests:
            result = await app.call_tool(request["tool"], request["arguments"])
            text = "\n".join(part.text for part in result.content if part.type == "text")
            asked = ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" for k, v in request["arguments"].items())
            print(f"AI asks:  {request['tool']}({asked})")
            print(f"{'Refused: ' if result.is_error else 'Answer:  '} " + text.replace("\n", "\n          ") + "\n", flush=True)
            log.append({**request, "refused": bool(result.is_error), "answer": text})
    return log


def print_setup(settings: Path, out: Path, pretend: bool) -> None:
    import mcp  # noqa: F401  # stops here, not inside the AI app, if the add-ons are missing

    script = [str(HERE / "dry_run.py")] if pretend else []
    args = [*script, str(HERE / "speech_server.py"), "serve"]
    if settings.resolve() != HERE / "voice_settings.json":
        args += ["--settings", str(settings.resolve())]
    if out.resolve() != HERE / "out":
        args += ["--out", str(out.resolve())]
    quote = (lambda s: "'" + s.replace("'", "''") + "'") if sys.platform == "win32" else shlex.quote
    print("CLAUDE DESKTOP or CURSOR: put this in the app's settings file\n")
    print(json.dumps({"mcpServers": {"gnani-voice": {"command": sys.executable, "args": args}}}, indent=2, ensure_ascii=False))
    print("\nCLAUDE CODE: run this one command in a terminal\n")
    print("claude mcp add --scope user --transport stdio gnani-voice -- " + " ".join(map(quote, [sys.executable, *args])))
    print("\nVS CODE: run MCP: Add Server, choose Command (stdio), and paste this as the command\n")
    print(" ".join(f'"{part}"' for part in [sys.executable, *args]))
    if pretend:
        print("\nThis is the free test version: the voice is only a beep, and nothing is sent to Gnani.")
        return
    load_key()
    try:
        TimbreClient()
        print("\nYour Gnani key was found in .env. It isn't shown here, and you don't paste it into the app.")
    except TimbreError as err:
        print(f"\nNot ready yet: {err}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    commands = {
        "demo": sub.add_parser("demo", help="send the sample requests to the server, like an AI app would"),
        "setup": sub.add_parser("setup", help="print the settings to paste into your AI app"),
        "serve": sub.add_parser("serve", help="run the server (your AI app does this)"),
    }
    for command in commands.values():
        command.add_argument("--settings", type=Path, default=HERE / "voice_settings.json", help="voices and limits")
        command.add_argument("--out", type=Path, default=HERE / "out", help="where audio files and today's count are kept")
    for name in ("demo", "serve"):
        commands[name].add_argument("--no-play", action="store_true", help="never use the speaker")
    commands["demo"].add_argument("--requests", type=Path, default=HERE / "sample_requests.json", help="what to ask")
    commands["setup"].add_argument("--pretend", action="store_true", help="connect a free test version that only beeps")
    args = parser.parse_args()

    settings = load_settings(args.settings)
    if args.command == "setup":
        print_setup(args.settings, args.out, args.pretend)
        return
    load_key()
    requests = load_requests(args.requests) if args.command == "demo" else []
    player = None if args.no_play else Player(silent=bool(os.getenv("TIMBRE_DRY_RUN")))
    speech = Speech(settings, args.out.resolve(), player)
    if args.command == "serve":
        serve(speech)
        return
    import asyncio

    if not os.getenv("TIMBRE_DRY_RUN"):
        TimbreClient()  # no key: stop now with one clear line
    log = asyncio.run(demo(speech, requests))
    if speech.player:
        speech.player.wait()
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "demo_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(log)} requests, {sum(e['refused'] for e in log)} refused. The audio is in {args.out / 'speech'}.")


if __name__ == "__main__":
    run(main)
```

</details>
