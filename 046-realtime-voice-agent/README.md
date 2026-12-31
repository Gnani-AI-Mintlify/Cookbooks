# Realtime voice agent with interruption handling

> **Reading this in VS Code, Notepad or TextEdit?** You're looking at the raw text, full of symbols like `#`, `**`, `|` and `` ``` ``. In **VS Code**, press **Ctrl + Shift + V** (Mac: **Cmd + Shift + V**) to see the formatted page, with real headings, bold text, tables and clickable links. On GitHub the page is formatted automatically.

Build a voice agent that answers callers in Hindi or English while it is still writing the reply, and stops talking the moment the caller does.

> **See the result first:** the [test run in Step 4](#step-4-do-a-test-run) shows a whole call as text, with the caller interrupting three times. After [Step 5](#step-5-run-a-sample-call-for-real) you can listen to the call itself.

| | |
|---|---|
| **Time needed** | About 15 minutes the first time |
| **Difficulty** | Advanced. No coding needed to run it |
| **Language of the sample** | Hindi, written in Hindi script (देवनागरी). See [Which languages does this work with?](#which-languages-does-this-work-with) |
| **What else you need** | Nothing for the first run. Headphones and a microphone to talk to it yourself |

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
12. [Next steps](#next-steps)
13. [Common questions](#common-questions)

## What this does, in plain words

A **voice agent** is a program that talks with a caller, like the bot that answers a shop's phone. Many feel robotic because they talk over people or pause too long before answering. This one deals with both.

**You give it two things:**

| What | What's in it | Example |
|---|---|---|
| [samples/caller.wav](samples/caller.wav) | A recorded caller who interrupts on purpose, so you can try it without a microphone. | `मेरा ऑर्डर नंबर 4421 है।` ("My order number is 4421.") |
| [samples/agent_prompt.txt](samples/agent_prompt.txt) | Who the agent is, how it talks and the facts it may use. | "You are Meera, a voice assistant for Suraksha Store..." |

**What happens on every turn:**

| Step | What happens | Which Gnani service does it |
|---|---|---|
| 1 | The caller's words become text as they speak. | **Prisma**, Gnani's speech-to-text service |
| 2 | A short reply is written, a few words at a time. | **Evon**, Gnani's AI writing model |
| 3 | The first sentence is spoken while the rest is still being written. | **Timbre 3**, Gnani's text-to-speech service |

**When the caller starts talking, the agent stops at once** and drops the rest of its reply. Developers call this **barge-in**. The agent also says it is an AI in its first sentence.

**You get:**

| You get | What it is |
|---|---|
| `conversation.wav` | The whole call: the caller on the left, the agent on the right, so you can hear each interruption. |
| `latency.csv` | How long every reply took to start, and which replies were cut off. |

A second program, [playground.py](playground.py), shows interruptions on a web page ([Step 8](#step-8-optional-try-the-interruption-playground)).

## Which languages does this work with?

Prisma works out which Indian language the caller is speaking. The agent's own language and voice are settings you add to the command:

| Agent speaks | Add to the command | What to expect |
|---|---|---|
| **Hindi** | Nothing | **Recommended.** This is what the sample uses and what was tested. |
| English | `--language en-IN` | Not tested. |
| Tamil | `--language ta-IN --voice Lakshmi` | Not tested. |
| Any other Timbre language | `--language` with `hi-IN`, `en-IN`, `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `pa-IN`, `bn-IN` or `gu-IN` | Not tested. |

If you change the language, also change the first line it says ([how](#change-the-first-line-the-language-and-the-voice)).

**Why is the sample in Hindi?** Many callers to Indian businesses speak Hindi and mix in English words like "order number". The sample shows that.

## What's in this folder

| File | What it is | Do you need to change it? |
|---|---|---|
| [voice_agent.py](voice_agent.py) | **The program itself.** You run this. | No |
| [playground.py](playground.py) and [web/](web) | **The interruption playground:** a small web page ([Step 8](#step-8-optional-try-the-interruption-playground)). | No |
| [samples/agent_prompt.txt](samples/agent_prompt.txt) | **What the agent knows** and how it talks. | **Yes**, to make your own agent ([how](#change-what-the-agent-knows)) |
| [samples/caller.wav](samples/caller.wav) | **The sample caller**, 32 seconds. A Timbre 3 voice, not a real person. | No |
| [samples/caller.ref.txt](samples/caller.ref.txt) | The caller's words, used by the test run. | No |
| [gnani.py](gnani.py) | **Shared code** the program uses to talk to Prisma, Evon and Timbre. You never run it yourself. | No |
| [.env.example](.env.example) | **A template for your private API key.** You copy it to a file called `.env`. | **Yes, once** ([Step 3](#step-3-add-your-api-key)) |
| [requirements.txt](requirements.txt) | The list of Python add-ons this program needs. | No |
| [tests/](tests) and [TESTING.md](TESTING.md) | An automatic check and a checklist, for people who change the code ([how](#test-your-changes)). | No |
| `out/` | Appears after your first run. The recorded call and the timings are saved here. Test runs are kept apart, in `out/dry-run`. | No |
| `.venv/` | Appears after [Step 1](#step-1-make-a-private-python-space). Python's private copy of the add-ons. | No |

**Everything you need is in this folder.** You don't need any other folder or download besides Python, the add-ons from [Step 2](#step-2-install-the-add-ons) and your API key.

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

- **Windows:** open this folder (`046-realtime-voice-agent`) in File Explorer. Click the address bar at the top, type `powershell` and press **Enter**. A blue or black window opens, already inside this folder.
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

### 4. Later: headphones and a microphone

To talk to the agent yourself ([Step 7](#step-7-optional-talk-to-it-yourself)) you need both. Without headphones the agent hears its own voice and stops. **You don't need them for the first run.**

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

This runs the whole program with the sample files and pretend versions of Gnani's services. **Nothing is sent to Gnani**, and you don't need a key for this step. The part that makes it a test is `--dry-run` at the end. It plays the sample caller at normal speed, so it takes about 35 seconds.

**Windows:**

```powershell
python voice_agent.py --caller samples/caller.wav --dry-run
```

**Mac:**

```bash
python3 voice_agent.py --caller samples/caller.wav --dry-run
```

**You should see** the call as it happens, then a summary. The times can differ a little:

```text
LLM: evon-v3.5 at https://api.vachana.ai/v1
  agent: नमस्ते, मैं मीरा हूँ, सुरक्षा स्टोर की AI असिस्टेंट। मैं आपकी क्या मदद कर सकती हूँ?
  [barge-in] caller started speaking: agent stops
  caller: नमस्ते, मुझे अपने ऑर्डर के बारे में जानना है।
  [latency] turn 2: first audio 0.00 s after the caller stopped
  agent: ज़रूर, मैं आपकी मदद करती हूँ।
  agent: कृपया अपना ऑर्डर नंबर बताइए।
  caller: मेरा ऑर्डर नंबर 4421 है।
  [latency] turn 3: first audio 0.00 s after the caller stopped
  agent: धन्यवाद। आपका ऑर्डर 4421 कल भेज दिया गया था।
  agent: यह गुरुवार तक आपके पास पहुँच जाएगा, और आप ट्रैकिंग लिंक से इसे देख भी सकते हैं।
  [barge-in] caller started speaking: agent stops
  caller: रुकिए, मुझे बस यह जानना है कि वह कब तक पहुँचेगा?
  [latency] turn 4: first audio 0.00 s after the caller stopped
  agent: आपका ऑर्डर गुरुवार तक पहुँच जाएगा।
  caller: ठीक है, धन्यवाद।
  [latency] turn 5: first audio 0.00 s after the caller stopped
  agent: आपका दिन शुभ हो।
  agent: नमस्ते।
  [barge-in] caller started speaking: agent stops
Call ended: 5 agent turn(s), 3 barge-in(s). Files in out\dry-run\voice-agent
[dry run] 9 request(s), 320 characters, 36.0 s of audio, 4 LLM call(s)
This was a preview: nothing was sent to Gnani and the audio is silent or simulated.
Get your Gnani API key at https://app.gnani.ai/voice , then run the same command without --dry-run.
```

(On a Mac the folder is shown with `/` instead of `\`.) Each `[barge-in]` line is the caller interrupting and the agent going quiet. The replies are made up and the agent's side of `conversation.wav` is silent. **That's expected.** What matters is that it ran to the end.

### Step 5: Run a sample call for real

**Where to type this:** in the same terminal window as Steps 1 to 4. Check the line still starts with `(.venv)`. If you closed the window, open a new terminal in this folder ([how](#3-a-terminal-open-in-this-folder)) and run [Step 1b](#step-1-make-a-private-python-space) first.

**Windows:**

```powershell
python voice_agent.py --caller samples/caller.wav
```

**Mac:**

```bash
python3 voice_agent.py --caller samples/caller.wav
```

The sample caller now talks to the real agent. It takes about 35 seconds. **You should see** the same kind of lines as in the test run, with real replies and real times:

| Line | What it means |
|---|---|
| `caller:` | What Prisma heard. |
| `agent:` | What the agent said. |
| `[barge-in]` | The caller spoke over the agent, so it stopped. |
| `[latency] turn 3: first audio ...` | How long the caller waited for the reply to start. |

On our run, the usual wait was 0.61 seconds and the agent stopped about 0.1 seconds after the caller started talking. Yours depends on your internet connection, and Evon's wording changes from run to run.

### Step 6: Listen to the call

Open the `out` folder inside this folder, then `voice-agent`. You'll find:

| File | What it is | What to do with it |
|---|---|---|
| **conversation.wav** | The whole call. | Double-click to play. With headphones on, the caller is on the left and the agent on the right. |
| **latency.csv** | One row per reply: what the caller said, how long the reply took, and `True` under `interrupted` if it was cut off. | Double-click to open in Excel or any spreadsheet. |

Open it from the terminal:

**Windows:**

```powershell
explorer out\voice-agent
```

**Mac:**

```bash
open out/voice-agent
```

The next call replaces both files. To keep them, copy them somewhere else, or add `--out out/my_call` to the command.

### Step 7 (optional): Talk to it yourself

**Put your headphones on first**, or the agent will hear itself and stop.

**Windows:**

```powershell
python voice_agent.py --mic
```

**Mac:**

```bash
python3 voice_agent.py --mic
```

It greets you. Answer it, and try talking over it. Press **Ctrl + C** in the terminal to end the call. The recording and the times are saved as in Step 6.

### Step 8 (optional): Try the interruption playground

**Windows:**

```powershell
python playground.py
```

**Mac:**

```bash
python3 playground.py
```

A web page opens at `http://localhost:8780`. Press **Play a long answer**, then talk over it with headphones on, or press **Simulate an interruption**. It shows how long it took to notice you, how quickly the voice stopped, and how much of the answer was dropped. Press **Ctrl + C** in the terminal to stop.

To check it without a browser, add `--self-test`.

## Make it your own

### Change what the agent knows

Make a copy of [samples/agent_prompt.txt](samples/agent_prompt.txt) called `my_prompt.txt` in this folder, and open it in any text editor. The top says who the agent is and how it talks. The facts it may use are at the bottom.

> **Save it as plain text, UTF-8.** Notepad and VS Code do this by default. **In TextEdit (Mac), first choose Format > Make Plain Text**, or the program can't read the file.

- **Keep the line that says it is an AI.** Callers should always be told.
- **Ask for one or two short sentences per reply**, with no lists or symbols, because everything is spoken.
- **Keep the whole file short.** A long prompt makes every reply slower.

Then use it:

**Windows:**

```powershell
python voice_agent.py --mic --prompt my_prompt.txt
```

**Mac:**

```bash
python3 voice_agent.py --mic --prompt my_prompt.txt
```

### Change the first line, the language and the voice

Add any of these to the command:

| Add | What it does | Example |
|---|---|---|
| `--greeting` | The first thing the agent says. Keep the part that says it is an AI. | `--greeting "Hello, I'm Meera, the AI assistant at Suraksha Store."` |
| `--language` | The language it speaks: `hi-IN`, `en-IN`, `ta-IN`, `te-IN`, `kn-IN`, `ml-IN`, `mr-IN`, `pa-IN`, `bn-IN` or `gu-IN`. | `--language en-IN` |
| `--voice` | Its voice. | `--voice Lakshmi` |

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

You can listen to the voices in the Gnani docs at [docs.gnani.ai](https://docs.gnani.ai). For phone-style calls, pick a calm, clear voice.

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
| `Error: agent prompt file not found or empty: ...` | The file after `--prompt` is missing or has nothing in it. | Check the file name. Windows can hide the ending, so `my_prompt.txt` may really be `my_prompt.txt.txt`. |
| `Error: use --caller samples/caller.wav to simulate a call, or --mic to talk to it.` | The command doesn't say who the caller is. | Add `--caller samples/caller.wav` or `--mic`, as in [Step 5](#step-5-run-a-sample-call-for-real). |
| `error: argument --voice: invalid choice: ...` | The voice name is misspelled. | Use a name from [the 13 voices](#the-13-voices), exactly as written. |
| The agent keeps stopping by itself | It hears its own voice through your speakers. | Use headphones. |
| `Error: microphone input needs the sounddevice package. ...` | One add-on is missing. | Run [Step 1b](#step-1-make-a-private-python-space), then [Step 2](#step-2-install-the-add-ons) again. |
| The microphone hears nothing | The terminal isn't allowed to use the microphone. | **Windows:** open **Settings > Privacy & security > Microphone** and allow desktop apps. **Mac:** open **System Settings > Privacy & Security > Microphone**, turn on Terminal, then close and reopen it. |
| A message that mentions ffmpeg and "the README's Troubleshooting" (this section) | Your recording isn't a WAV file, and ffmpeg, the free tool that converts it, isn't installed. | **Windows:** run `winget install ffmpeg`. **Mac:** install [Homebrew](https://brew.sh), then run `brew install ffmpeg`. Then open a new terminal in this folder and run [Step 1b](#step-1-make-a-private-python-space). |
| `.env.txt` instead of `.env` (Windows) | Notepad added `.txt` when saving. | Run `ren .env.txt .env` in the terminal. |

## How it works, in one picture

```mermaid
flowchart LR
    C[Caller audio] -- 16 kHz frames --> P[Gnani Prisma v3.0<br/>realtime]
    P -- speech_start --> B{Agent<br/>speaking?}
    B -- yes --> STOP[Stop playback<br/>cancel reply]
    P -- transcript --> E[Gnani Evon v3.5<br/>streamed reply]
    E -- first full sentence --> T[Gnani Timbre v3.0<br/>realtime]
    T -- audio chunks --> SPK[Speaker]
    E -. next sentences .-> T
```

Reading it left to right:

1. **Caller audio** is sent to Prisma in tiny pieces, all through the call.
2. **Prisma** says when the caller starts speaking, and what they said.
3. **Agent speaking?** If it is, the playback stops and the unfinished reply is cancelled.
4. **Evon** writes the reply as a stream.
5. **Timbre** speaks each sentence as soon as it is complete, so the caller doesn't wait for the whole reply.

The same thing in time order:

```mermaid
sequenceDiagram
    participant Caller
    participant Prisma as Prisma v3.0
    participant Agent as voice_agent.py
    participant Evon as Evon v3.5
    participant Timbre as Timbre v3.0
    Caller->>Prisma: "मेरा ऑर्डर नंबर 4421 है"
    Prisma-->>Agent: transcript (t = 0)
    Agent->>Evon: history + question (stream)
    Evon-->>Agent: first tokens
    Agent->>Timbre: first sentence
    Timbre-->>Caller: first audio (latency logged)
    Caller->>Prisma: starts talking over the agent
    Prisma-->>Agent: speech_start
    Agent->>Agent: stop audio, cancel Evon and Timbre
```

## For developers: how the code works

The program is [voice_agent.py](voice_agent.py). Everything that talks to Gnani is in [gnani.py](gnani.py).

| Part | What it does |
|---|---|
| `Agent` | Holds the conversation, runs each turn, and cancels it on a barge-in. |
| `Player` | Plays the audio as it arrives and can drop what is left at once. |
| `stream_mic()`, `hold_call()` | Feed live or recorded audio to Prisma. |
| `save_call()` | Writes `conversation.wav` and `latency.csv`. |
| [playground.py](playground.py) | A small web server for the interruption demo. |
| [gnani.py](gnani.py) | The shared client. It paces requests to the plan limit, retries 429 and 5xx responses with backoff, and turns API errors into one-line messages. The same file is in cookbooks 46 to 57: if you fix it in one, copy the fix to the others. |
| `--dry-run` | Built into the client: Prisma, Evon and Timbre are simulated, so the rest of the program runs unchanged. |

### What happens on each run

1. Two WebSockets stay open for the whole call: Prisma realtime (`wss://api.vachana.ai/stt/v3/stream`, `model: prisma-v3.0`, web-mic VAD settings) and Timbre realtime (`wss://api.vachana.ai/api/v1/tts`, `model: timbre-v3.0`, raw 24 kHz PCM).
2. On a `transcript` event, `Agent.speak_turn` starts. It streams Evon (`POST /v1/chat/completions`, `model: evon-v3.5`, `stream: true`, `reasoning_effort: none` so the model answers without thinking first) in a background thread.
3. Text is cut into speakable pieces of at least 12 characters ending in `.`, `!`, `?` or `।`. Each piece is sent to Timbre as soon as it is complete, and its audio is played as it arrives.
4. On a `speech_start` event while the agent is speaking, `Player.stop` clears the audio buffer and the turn's task is cancelled. That stops the Evon stream and the Timbre request. `Agent.interrupt` also marks the reply as interrupted. The history holds each sentence from its first sound, so the last one may be there in full when only part of it was heard.
5. Each turn's timings are written to `latency.csv`. The LLM step runs on Gnani Evon v3.5 with the same key, so one key covers the whole pipeline.
6. `playground.py` serves `web/playground.html` and opens a WebSocket on the next port. The page sends microphone audio up in 1,024-byte frames and receives Timbre audio as raw PCM, which it schedules back to back. On barge-in the server cancels the reply and the page stops every scheduled chunk at once.

### How Evon is used

- **Model and endpoint.** `evon-v3.5` through the OpenAI-compatible endpoint `https://api.vachana.ai/v1`, with the same `GNANI_API_KEY`. `gnani.LLM` in `gnani.py` wraps it.
- **No thinking pause.** Evon reasons before answering by default, and those tokens count towards `max_tokens`. These calls send `reasoning_effort: "none"` so answers start straight away, which matters for voice.
- **Structured output.** This one streams plain text instead of JSON, so the first sentence can be spoken while the rest is being written.
- **Low temperature.** Extraction and scoring calls use 0 to 0.2, so the same input gives the same result.
- **Language check.** When the reply has to be in a particular language, `gnani.ensure_language` checks the script and asks Evon once to rewrite if it answered in the wrong one.
- **Where to change the prompt.** Search the script for `llm.chat`; each call's instructions are in its `system` message.

### Ideas for changing it

- **Phone calls.** Swap the microphone and speaker for your telephony stream: 8 kHz in (`sample_rate=8000`, `vad="telephony"`) and Timbre audio requested as `mulaw` at 8000 Hz. For a framework, see the Gnani plugins for Pipecat and LiveKit at docs.gnani.ai.
- **Tools.** Give Evon tool definitions (order lookup, booking) and run them between the transcript and the reply; see Tool calling at docs.gnani.ai.
- **Fewer accidental barge-ins.** Ignore `speech_start` for the first 300 ms of agent speech, or require a transcript of two or more words before stopping.
- **Shorter first response.** Lower the 12-character minimum in `SENTENCE_END` so very short openers ("ज़रूर।") are spoken straight away.

### Before you use it for real

- **Echo.** Without echo cancellation the agent hears itself through speakers. Use headphones locally, and the telephony platform's echo cancellation on calls.
- **Limits.** A realtime STT session lasts up to 15 minutes, and plans allow a set number of WebSocket sessions at once (20 on the standard plans).
- **Latency budget.** Watch `latency.csv`: most of the time to first audio is usually the LLM's first sentence. Keep prompts short and replies to one or two sentences.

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
| `--caller` | - | WAV of a caller to simulate a call (16 kHz mono works best) |
| `--mic` | off | talk to the agent through your microphone and speakers |
| `--prompt` | `samples/agent_prompt.txt` | system prompt file for the agent |
| `--language` | `hi-IN` | agent's speaking language |
| `--voice` | `Shivani` | agent's Timbre voice |
| `--greeting` | `नमस्ते, मैं मीरा हूँ, सुरक्षा स्टोर की AI असिस्टेंट। मैं आपकी क्या मदद कर सकती हूँ?` | first thing the agent says (keep the AI disclosure) |
| `--out` | `out` | output folder |
| `--dry-run` | off | simulate Prisma, the LLM and Timbre |

`python voice_agent.py --help` prints the same list.

## Privacy

Live calls are personal data under India's Digital Personal Data Protection Act. Tell callers they are speaking to an AI: keep that line in the greeting and the prompt. Check TRAI and sector rules with your compliance team before you use it on real calls. The sample voices are Timbre 3 voices, not real people.

> **Last tested:** 21 Dec 2026 with `prisma-v3.0`, `evon-v3.5` and `timbre-v3.0` on the sample files, Windows, Python 3.14. The playground was checked in a browser with the simulated interruption. Talking over it with a real microphone is still to be tried.

## Next steps

Other Gnani cookbooks that build on this one:

- **LiveKit phone agent for hotel bookings**, to put a voice agent on LiveKit
- **Telecom plan advisor with Pipecat**, for the same idea built with Pipecat
- **Support agent grounded in your docs**, to answer only from your own help articles

## Common questions

- **How does barge-in work?** When Prisma detects the caller speaking while the agent talks, playback stops and the agent's unfinished reply is cancelled.
- **How fast does it answer?** It logs the time to first audio for every turn in `latency.csv`; the run prints the median. Both also happen when you end a `--mic` call with **Ctrl+C**.
- **Which languages can it speak?** All 10 Timbre languages. Prisma hears Indian languages and code-mixed speech.
- **Does it say it is an AI?** Yes. The greeting and the system prompt both say so; keep them that way.
- **Can I use it on phone calls?** Yes, by feeding 8 kHz call audio in and asking Timbre for mulaw audio out.

<details>
<summary><strong>Full script</strong> (the whole of voice_agent.py, for reading on the web)</summary>

```python voice_agent.py
"""A realtime voice agent that stops talking the moment the caller does.

Gnani Prisma v3.0 (realtime speech-to-text) listens, an LLM writes the reply as a stream
(Gnani Evon v3.5 by default, or any OpenAI-compatible model), and Gnani Timbre v3.0
(realtime text-to-speech) speaks it sentence by sentence, so the first words play while
the rest is still being written. When the caller starts speaking over the agent, playback
stops at once and the half-finished reply is dropped (barge-in).

Every turn's latency is measured: end of the caller's speech -> transcript -> first LLM
token -> first sentence -> first audio, and saved to latency.csv.

    python voice_agent.py --caller samples/caller.wav --dry-run     # simulated caller, free
    python voice_agent.py --caller samples/caller.wav               # simulated caller, real models
    python voice_agent.py --mic                                     # talk to it (use headphones)
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import re
import threading
import time
from pathlib import Path

import numpy as np

import gnani

HERE = Path(__file__).resolve().parent
IN_RATE, OUT_RATE = 16000, 24000
SENTENCE_END = re.compile(r"(.{12,}?[.!?।]+)(\s+|$)", re.S)   # speak in pieces of at least 12 characters


class Player:
    """Plays agent audio and can stop instantly. Without speakers, it plays 'virtually' in
    wall-clock time so barge-in still works, and records everything for conversation.wav."""

    def __init__(self, live: bool):
        self.lock = threading.Lock()
        self.buffer = bytearray()
        self.t0 = time.monotonic()
        self.virtual_until = 0.0
        self.agent_track = gnani.silence(0, OUT_RATE)
        self.stream = None
        if live:
            import sounddevice as sd
            self.stream = sd.RawOutputStream(samplerate=OUT_RATE, channels=1, dtype="int16", blocksize=1200,
                                             callback=self._callback)
            self.stream.start()

    def now(self) -> float:
        return time.monotonic() - self.t0

    def _callback(self, outdata, frames, _time, _status):
        n = frames * 2
        with self.lock:
            chunk = bytes(self.buffer[:n])
            del self.buffer[:n]
        outdata[:] = chunk + b"\x00" * (n - len(chunk))

    def play(self, pcm: bytes) -> None:
        start = max(self.now(), self.virtual_until)
        samples = np.frombuffer(pcm, dtype=np.int16)
        self.agent_track = gnani.mix_at(self.agent_track, samples, start, OUT_RATE)
        self.virtual_until = start + len(samples) / OUT_RATE
        if self.stream is not None:
            with self.lock:
                self.buffer.extend(pcm)

    @property
    def speaking(self) -> bool:
        if self.stream is not None:
            with self.lock:
                return len(self.buffer) > 0
        return self.now() < self.virtual_until

    def stop(self) -> None:
        cut = self.now()
        with self.lock:
            self.buffer.clear()
        if self.virtual_until > cut:                      # drop the audio that was never heard
            self.agent_track = self.agent_track[: int(cut * OUT_RATE)]
            self.virtual_until = cut

    def close(self) -> None:
        if self.stream is not None:
            while self.speaking:
                time.sleep(0.05)
            self.stream.stop()
            self.stream.close()


def mock_reply(messages: list[dict]) -> str:
    """Dry run stand-in for the LLM, so the conversation makes sense."""
    last = messages[-1]["content"]
    if "4421" in last:
        return "धन्यवाद। आपका ऑर्डर 4421 कल भेज दिया गया था। यह गुरुवार तक आपके पास पहुँच जाएगा, और आप ट्रैकिंग लिंक से इसे देख भी सकते हैं।"
    if "कब" in last:
        return "आपका ऑर्डर गुरुवार तक पहुँच जाएगा।"
    if "धन्यवाद" in last:
        return "आपका दिन शुभ हो। नमस्ते।"
    return "ज़रूर, मैं आपकी मदद करती हूँ। कृपया अपना ऑर्डर नंबर बताइए।"


class Agent:
    def __init__(self, args, client, llm, player):
        self.args, self.client, self.llm, self.player = args, client, llm, player
        prompt = Path(args.prompt).read_text(encoding="utf-8") if Path(args.prompt).is_file() else ""
        if not prompt:
            raise gnani.GnaniError(f"Error: agent prompt file not found or empty: {args.prompt}")
        self.history = [{"role": "system", "content": prompt}]
        self.turn_task: asyncio.Task | None = None
        self.turns: list[dict] = []
        self.barge_ins = 0

    async def speak_turn(self, user_text: str | None, heard_at: float, tts) -> None:
        """One agent turn: stream the LLM, cut it into sentences, speak each as soon as it's ready."""
        stats = {"turn": len(self.turns) + 1, "caller": user_text or "(greeting)", "heard_at_s": round(heard_at, 2)}
        self.turns.append(stats)
        if user_text:
            self.history.append({"role": "user", "content": user_text})
        messages = list(self.history)
        queue: asyncio.Queue = asyncio.Queue()
        loop = asyncio.get_running_loop()
        cancelled = threading.Event()

        def pump():                                       # the LLM client is synchronous; run it in a thread
            try:
                for piece in self.llm.stream(messages, max_tokens=160):
                    if cancelled.is_set():
                        break
                    loop.call_soon_threadsafe(queue.put_nowait, piece)
            except gnani.GnaniError as exc:
                loop.call_soon_threadsafe(queue.put_nowait, exc)
            loop.call_soon_threadsafe(queue.put_nowait, None)

        threading.Thread(target=pump, daemon=True).start()
        said, pending = "", ""
        try:
            while True:
                piece = await queue.get()
                if isinstance(piece, Exception):
                    raise piece
                if piece is None:
                    sentences, pending = ([pending.strip()] if pending.strip() else []), ""
                else:
                    stats.setdefault("llm_first_token_s", round(self.player.now() - heard_at, 3))
                    pending += piece
                    sentences = []
                    while m := SENTENCE_END.match(pending):
                        sentences.append(m.group(1).strip())
                        pending = pending[m.end():]
                for sentence in sentences:
                    stats.setdefault("first_sentence_s", round(self.player.now() - heard_at, 3))
                    heard = False
                    async for pcm in tts.speak(sentence):
                        if not heard:                     # in the history from its first sound, even if it is cut off
                            heard, said = True, said + sentence + " "
                        if "first_audio_s" not in stats:
                            stats["first_audio_s"] = round(self.player.now() - heard_at, 3)
                            print(f"  [latency] turn {stats['turn']}: first audio {stats['first_audio_s']:.2f} s after the caller stopped")
                        self.player.play(pcm)
                    print(f"  agent: {sentence}")
                if piece is None:
                    break
        except asyncio.CancelledError:
            cancelled.set()
            stats["interrupted"] = True
            raise
        finally:
            if said.strip():
                self.history.append({"role": "assistant", "content": said.strip() + (" [interrupted]" if stats.get("interrupted") else "")})

    def interrupt(self) -> None:
        """Stop talking, and mark the reply as interrupted in latency.csv and in the conversation history."""
        self.player.stop()
        if self.turn_task and not self.turn_task.done():
            self.turn_task.cancel()                       # still being written: the turn marks itself as it stops
        elif self.turns:                                  # already written, but its audio was still playing
            self.turns[-1]["interrupted"] = True
            last = self.history[-1]
            if last["role"] == "assistant" and not last["content"].endswith("[interrupted]"):
                last["content"] += " [interrupted]"

    async def on_event(self, event: dict, tts) -> None:
        kind = event.get("type")
        if kind == "speech_start" and (self.player.speaking or (self.turn_task and not self.turn_task.done())):
            self.barge_ins += 1
            print("  [barge-in] caller started speaking: agent stops")
            self.interrupt()
        elif kind == "transcript" and event.get("text", "").strip():
            text = event["text"].strip()
            print(f"  caller: {text}")
            if self.turn_task and not self.turn_task.done():
                self.interrupt()
            self.turn_task = asyncio.create_task(self.speak_turn(text, self.player.now(), tts))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Realtime voice agent with barge-in: Gnani Prisma v3.0 -> LLM -> Gnani Timbre v3.0.")
    p.add_argument("--caller", help="WAV of a caller to simulate a call (16 kHz mono works best)")
    p.add_argument("--mic", action="store_true", help="talk to the agent through your microphone and speakers")
    p.add_argument("--prompt", default=str(HERE / "samples" / "agent_prompt.txt"), help="system prompt file for the agent")
    p.add_argument("--language", default="hi-IN", choices=gnani.LANGUAGES, help="agent's speaking language (default hi-IN)")
    p.add_argument("--voice", default="Shivani", choices=gnani.ALL_VOICES, help="agent's Timbre voice (default Shivani)")
    p.add_argument("--greeting", default="नमस्ते, मैं मीरा हूँ, सुरक्षा स्टोर की AI असिस्टेंट। मैं आपकी क्या मदद कर सकती हूँ?",
                   help="first thing the agent says (keep the AI disclosure)")
    p.add_argument("--out", default="out", help="output folder (default out)")
    p.add_argument("--dry-run", action="store_true", help="simulate Prisma, the LLM and Timbre")
    return p


async def run(args) -> None:
    if not args.mic and not args.caller:
        raise gnani.GnaniError("Error: use --caller samples/caller.wav to simulate a call, or --mic to talk to it.")
    if args.mic:
        try:
            import sounddevice  # noqa: F401
        except Exception:
            raise gnani.GnaniError("Error: microphone input needs the sounddevice package. Run: pip install sounddevice") from None
    client = gnani.Gnani(dry_run=args.dry_run, min_interval=0)
    llm = gnani.LLM(dry_run=args.dry_run, usage=client.usage, mock=mock_reply)
    player = Player(live=args.mic)
    agent = Agent(args, client, llm, player)
    out_dir = Path(args.out) / ("dry-run" if args.dry_run else "") / "voice-agent"
    out_dir.mkdir(parents=True, exist_ok=True)

    caller = None
    if args.caller:
        caller, _ = gnani.load_audio(args.caller, IN_RATE)
    mock = gnani.ref_text_for(args.caller) if args.caller else None
    print(f"LLM: {llm.model} at {llm.base_url}")
    try:
        await hold_call(args, client, agent, player, caller, mock)
    finally:  # also when you end the call with Ctrl+C
        if agent.turns:  # a call that never connected must not replace the last one's files
            save_call(args, client, agent, player, caller, out_dir)


async def hold_call(args, client, agent: Agent, player: Player, caller, mock) -> None:
    async with gnani.TimbreRealtime(client, voice=args.voice, language=args.language, sample_rate=OUT_RATE) as tts, \
            gnani.PrismaRealtime(client, sample_rate=IN_RATE, language=args.language, vad="web-mic",
                                 mock_text=mock, idle_timeout_s=120) as stt:
        player.t0 = time.monotonic()
        greet = asyncio.create_task(agent_greet(agent, tts))
        if args.mic:
            sender = asyncio.create_task(stream_mic(stt))
            print("Talk to the agent. Press Ctrl+C to end the call.")
        else:
            sender = asyncio.create_task(stt.stream_pcm(caller, realtime=True, tail_silence_s=4.0))
        agent.turn_task = greet
        async for event in stt.events():
            await agent.on_event(event, tts)
        await sender
        if agent.turn_task and not agent.turn_task.done():
            try:
                await agent.turn_task
            except asyncio.CancelledError:
                pass
    player.close()


def save_call(args, client, agent: Agent, player: Player, caller, out_dir: Path) -> None:
    with open(out_dir / "latency.csv", "w", newline="", encoding="utf-8") as f:
        fields = ["turn", "caller", "heard_at_s", "llm_first_token_s", "first_sentence_s", "first_audio_s", "interrupted"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for t in agent.turns:
            w.writerow({k: t.get(k, "") for k in fields})
    if caller is not None:                               # a stereo recording of the call: caller left, agent right
        left = gnani.resample(caller, IN_RATE, OUT_RATE)
        n = max(len(left), len(player.agent_track))
        stereo = np.stack([np.pad(left, (0, n - len(left))), np.pad(player.agent_track, (0, n - len(player.agent_track)))], axis=1)
        gnani.write_wav(out_dir / "conversation.wav", stereo, OUT_RATE)
    firsts = sorted(t["first_audio_s"] for t in agent.turns if "first_audio_s" in t and t["caller"] != "(greeting)")
    if firsts and not args.dry_run:
        print(f"Latency to first audio: median {firsts[len(firsts) // 2]:.2f} s over {len(firsts)} turn(s)")
    print(f"Call ended: {len(agent.turns)} agent turn(s), {agent.barge_ins} barge-in(s). Files in {out_dir}")
    gnani.print_usage(client.usage, args.dry_run)


async def agent_greet(agent: Agent, tts) -> None:
    stats, heard = {"turn": 1, "caller": "(greeting)", "heard_at_s": 0.0}, False
    agent.turns.append(stats)
    try:
        async for pcm in tts.speak(agent.args.greeting):
            heard = True
            agent.player.play(pcm)
        print(f"  agent: {agent.args.greeting}")
    except asyncio.CancelledError:
        stats["interrupted"] = True
        raise
    finally:
        if heard:
            agent.history.append({"role": "assistant", "content": agent.args.greeting + (" [interrupted]" if stats.get("interrupted") else "")})


async def stream_mic(stt) -> None:
    import sounddevice as sd
    loop = asyncio.get_running_loop()
    queue: asyncio.Queue = asyncio.Queue()
    with sd.InputStream(samplerate=IN_RATE, channels=1, dtype="int16", blocksize=512,
                        callback=lambda d, *_: loop.call_soon_threadsafe(queue.put_nowait, d[:, 0].copy())):
        while True:
            await stt.send_frames((await queue.get()).tobytes())


def main() -> None:
    asyncio.run(run(build_parser().parse_args()))


if __name__ == "__main__":
    gnani.run_main(main)
```

</details>
